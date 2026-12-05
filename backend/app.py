import os, secrets, hashlib
from uuid import UUID
from decimal import Decimal, ROUND_HALF_UP
from datetime import timedelta,time
from typing import Literal
import psycopg
from psycopg.rows import dict_row
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError,InvalidHashError
from fastapi import FastAPI,Depends,HTTPException,Response
from fastapi.security import HTTPBearer
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel,Field,ConfigDict,AwareDatetime,SecretStr

app=FastAPI(title="RentGo development API",version="0.1")
auth=HTTPBearer()
hasher=PasswordHasher()
dummy=hasher.hash(secrets.token_urlsafe())
def digest(s): return hashlib.sha256(s.encode()).hexdigest()
def require(ok,msg="Forbidden",code=403):
    if not ok: raise HTTPException(code,msg)
def db():
    with psycopg.connect(os.environ['DATABASE_URL'],row_factory=dict_row) as c:
        c.execute("SET LOCAL search_path=rentgo,public")
        yield c
@app.exception_handler(RequestValidationError)
async def invalid(request,exc):
    return JSONResponse({'detail':'Invalid request fields'},422)
@app.exception_handler(psycopg.Error)
async def conflict(request,exc):
    if exc.sqlstate and exc.sqlstate[:2] in ('23','P0','40'):
        return JSONResponse({'detail':'Conflict or unavailable request'},409)
    return JSONResponse({'detail':'Database unavailable'},503)
class Body(BaseModel):
    model_config=ConfigDict(extra='forbid')
class Credentials(Body):
    phone:str=Field(pattern=r'^\+[1-9][0-9]{7,14}$')
    password:SecretStr=Field(min_length=12,max_length=128)
class Signup(Credentials):
    name:str=Field(min_length=1,max_length=100)
def roles(c,i):
    return [r['role'] for r in c.execute('SELECT role FROM membership WHERE person=%s',(i,))]
def user(token=Depends(auth),c=Depends(db)):
    row=c.execute('SELECT id,display_name,phone FROM account JOIN session_token ON person=id WHERE digest=%s AND expires>now() AND NOT locked FOR SHARE OF account',(digest(token.credentials),)).fetchone()
    require(row,'Sign in again',401)
    return dict(row,roles=roles(c,row['id']))
@app.post('/api/auth/register',status_code=201)
def register(x:Signup,c=Depends(db)):
    require(x.name.strip(),'Name required',422)
    i=c.execute('INSERT INTO account(phone,password_hash,display_name) VALUES(%s,%s,%s) RETURNING id',(x.phone,hasher.hash(x.password.get_secret_value()),x.name.strip())).fetchone()['id']
    c.execute("INSERT INTO membership(person,role) VALUES(%s,'customer')",(i,))
    return {'id':i}
@app.post('/api/auth/login')
def login(x:Credentials,response:Response,c=Depends(db)):
    operations.limit('login'+x.phone)
    r=c.execute('SELECT id,password_hash,locked FROM account WHERE phone=%s',(x.phone,)).fetchone()
    try: hasher.verify(r['password_hash'] if r else dummy,x.password.get_secret_value())
    except (VerificationError,InvalidHashError): raise HTTPException(401,'Invalid credentials')
    require(r and not r['locked'],'Invalid credentials',401)
    token=secrets.token_urlsafe(32)
    c.execute('INSERT INTO session_token(digest,person) VALUES(%s,%s)',(digest(token),r['id']))
    response.headers['Cache-Control']='no-store'
    return dict(access_token=token,token_type='bearer',expires_in=43200)
@app.post('/api/auth/logout')
def logout(token=Depends(auth),c=Depends(db)):
    c.execute('DELETE FROM session_token WHERE digest=%s',(digest(token.credentials),))
    return {'signed_out':True}
@app.get('/api/me')
def me(u=Depends(user)): return u
@app.put('/api/admin/owners/{person}')
def grant(person:UUID,u=Depends(user),c=Depends(db)):
    require('admin' in u['roles'])
    c.execute("INSERT INTO membership VALUES(%s,'owner',%s) ON CONFLICT DO NOTHING",(person,u['id']))
    return roles(c,person)
class Window(Body):
    weekday:int=Field(ge=1,le=7)
    kind:Literal['pickup','return']
    opens:time
    closes:time
class Listing(Body):
    name:str=Field(min_length=1,max_length=120)
    category:Literal['car','motorcycle','bicycle']
    location:str=Field(min_length=1,max_length=200)
    rate:Decimal=Field(gt=0,max_digits=12,decimal_places=2)
    percent:Decimal=Field(ge=0,le=100,decimal_places=2)
    hours:list[Window]=Field(min_length=2,max_length=56)
@app.post('/api/vehicles',status_code=201)
def submit(x:Listing,u=Depends(user),c=Depends(db)):
    require('owner' in u['roles'])
    require({w.kind for w in x.hours}=={'pickup','return'},'Both schedules required',422)
    v=c.execute("INSERT INTO vehicle(owner_id,name,category,location,rate,listing) VALUES(%s,%s,%s,%s,%s,'pending') RETURNING id",(u['id'],x.name,x.category,x.location,x.rate)).fetchone()['id']
    for w in x.hours:
        c.execute('INSERT INTO hours VALUES(%s,%s,%s,%s,%s)',(v,w.weekday,w.kind,w.opens,w.closes))
    c.execute('INSERT INTO fee_policy(vehicle_id,percent) VALUES(%s,%s)',(v,x.percent))
    return {'id':v}
@app.get('/api/vehicles')
def listings(u=Depends(user),c=Depends(db)):
    return c.execute("SELECT v.*,f.percent FROM vehicle v JOIN fee_policy f ON f.vehicle_id=v.id WHERE (v.listing='published' AND v.operational='available' AND f.state='approved') OR v.owner_id=%s OR %s",(u['id'],'admin' in u['roles'])).fetchall()
@app.post('/api/admin/vehicles/{v}/approve')
def approve(v:UUID,u=Depends(user),c=Depends(db)):
    require('admin' in u['roles'])
    require(c.execute("UPDATE vehicle SET listing='published' WHERE id=%s AND listing='pending' AND owner_id<>%s",(v,u['id'])).rowcount,'Cannot approve',409)
    require(c.execute("UPDATE fee_policy SET state='approved',reviewer=%s,reviewed_at=now() WHERE vehicle_id=%s AND state='pending'",(u['id'],v)).rowcount==1,'Missing policy',409)
    c.execute("INSERT INTO listing_review(vehicle_id,admin_id,decision) VALUES(%s,%s,'approved')",(v,u['id']))
    return {'listing':'published'}
class Reservation(Body):
    vehicle:UUID
    pickup:AwareDatetime
    dropoff:AwareDatetime
@app.post('/api/bookings',status_code=201)
def reserve(x:Reservation,u=Depends(user),c=Depends(db)):
    return c.execute('SELECT reserve(%s,%s,%s,%s) AS id',(u['id'],x.vehicle,x.pickup,x.dropoff)).fetchone()
@app.get('/api/bookings')
def bookings(u=Depends(user),c=Depends(db)):
    return c.execute('SELECT b.*,r.net_due FROM booking b JOIN vehicle v ON v.id=b.vehicle_id LEFT JOIN rental_balance r ON r.id=b.id WHERE b.customer=%s OR v.owner_id=%s OR %s ORDER BY b.created_at DESC',(u['id'],u['id'],'admin' in u['roles'])).fetchall()
def booking(c,i):
    b=c.execute('SELECT b.*,v.owner_id,statement_timestamp() AS clock FROM booking b JOIN vehicle v ON v.id=b.vehicle_id WHERE b.id=%s FOR UPDATE OF b',(i,)).fetchone()
    require(b,'Unknown booking',404)
    return b
def transition(c,b,u,status,kind,reason=None):
    c.execute('UPDATE booking SET status=%s WHERE id=%s',(status,b['id']))
    c.execute('INSERT INTO booking_event(booking_id,actor,kind,reason) VALUES(%s,%s,%s,%s)',(b['id'],u['id'],kind,reason))
    for recipient in {b['customer'],b['owner_id']}:
        c.execute('INSERT INTO notification(recipient,body,link) VALUES(%s,%s,%s)',(recipient,kind+' '+status,'/bookings/'+str(b['id'])))
    return {'status':status}
@app.post('/api/bookings/{i}/cancel')
def cancel(i:UUID,u=Depends(user),c=Depends(db)):
    b=booking(c,i)
    require(b['customer']==u['id'])
    require(b['status']=='ST-01' and b['clock']<operations.deadline(b),'Cancellation unavailable',409)
    fee=(b['total']*b['fee_percent']/100).quantize(Decimal('.01'),rounding=ROUND_HALF_UP)
    c.execute('INSERT INTO cancellation(booking_id,fee,state) VALUES(%s,%s,%s)',(i,fee,'pending' if fee else 'free'))
    return dict(transition(c,b,u,'ST-02' if fee else 'ST-05','Cancellation requested'),fee=str(fee))
class Settlement(Body):
    action:Literal['paid','waived','withdrawn']
    evidence:str=Field(min_length=1)
@app.post('/api/bookings/{i}/settle')
def settle(i:UUID,x:Settlement,u=Depends(user),c=Depends(db)):
    b=booking(c,i)
    require(b['owner_id']==u['id'] and 'owner' in u['roles'])
    require(b['status']=='ST-02' and x.evidence.strip() and b['clock']<b['pickup']+timedelta(minutes=b['grace_minutes']),'Settlement unavailable',409)
    r=c.execute("UPDATE cancellation SET state=%s,reason=%s,settled_at=now() WHERE booking_id=%s AND state='pending' RETURNING fee",(x.action,x.evidence,i)).fetchone()
    require(r,'Missing fee',409)
    if x.action=='paid': c.execute("INSERT INTO ledger(booking_id,actor,kind,amount) VALUES(%s,%s,'fee_received',%s)",(i,u['id'],r['fee']))
    return transition(c,b,u,'ST-01' if x.action=='withdrawn' else 'ST-05',x.action,x.evidence)
@app.get('/api/notifications')
def inbox(u=Depends(user),c=Depends(db)):
    return c.execute('SELECT * FROM notification WHERE recipient=%s ORDER BY id DESC',(u['id'],)).fetchall()

from backend import operations
