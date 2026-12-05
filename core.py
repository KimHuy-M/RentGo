from contextlib import closing
import sqlite3, uuid, os
from datetime import datetime, timezone, timedelta
KH = timezone(timedelta(hours=7))
DB = os.getenv("RENTGO_DB","demo.db")
def init():
    with closing(sqlite3.connect(DB)) as c, c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS vehicle(id INTEGER PRIMARY KEY,name TEXT,rate INTEGER,published INTEGER);
        INSERT OR IGNORE INTO vehicle VALUES(1,'Honda Click',1200,0),(2,'Toyota Prius',3500,0),(3,'City bicycle',450,0);
        CREATE TABLE IF NOT EXISTS rental(ref TEXT PRIMARY KEY,vehicle INTEGER,start INTEGER,finish INTEGER,total INTEGER,status TEXT,paid INTEGER DEFAULT 0);
        CREATE TRIGGER IF NOT EXISTS protect BEFORE INSERT ON rental
        WHEN EXISTS(SELECT 1 FROM rental WHERE vehicle=new.vehicle AND status IN ('ST-01','ST-02','ST-03') AND start<new.finish AND finish>new.start)
        BEGIN SELECT RAISE(ABORT,'Already reserved for this interval'); END;
        """)
def quote(start,finish,rate,now):
    if any(t.tzinfo is None or t.astimezone(KH).minute%30 or t.second or t.microsecond for t in (start,finish)):
        raise ValueError('Choose half-hour slots')
    if not timedelta(hours=1)<=start-now<=timedelta(days=30):
        raise ValueError('Pickup must be 1 hour to 30 days ahead')
    duration=finish-start
    if not timedelta(days=1)<=duration<=timedelta(days=30):
        raise ValueError('Choose a rental of 1 to 30 days')
    return ((int(duration.total_seconds())+86399)//86400)*rate
def local(s):
    t=datetime.fromisoformat(s)
    if t.tzinfo: raise ValueError('Enter Cambodia local time')
    return t.replace(tzinfo=KH)
def run(action='list',now=None,**d):
    with closing(sqlite3.connect(DB,timeout=10)) as c, c:
        c.row_factory=sqlite3.Row
        c.execute('BEGIN IMMEDIATE')
        now=now or datetime.now(KH)
        if action=='approve':
            c.execute('UPDATE vehicle SET published=1 WHERE id=?',(d['vehicle'],))
        elif action=='reserve':
            v=c.execute('SELECT * FROM vehicle WHERE id=? AND published=1',(d['vehicle'],)).fetchone()
            if not v: raise ValueError('Listing needs approval')
            a,b=map(local,(d['start'],d['finish']))
            total=quote(a,b,v['rate'],now)
            c.execute("INSERT INTO rental(ref,vehicle,start,finish,total,status) VALUES(?,?,?,?,?,'ST-01')",(uuid.uuid4().hex,v['id'],int(a.timestamp()),int(b.timestamp()),total))
        elif action in ('pickup','return'):
            old,new=('ST-01','ST-03') if action=='pickup' else ('ST-03','ST-04')
            if d.get('confirmed') is not True: raise ValueError('Confirm physical handover and ID custody')
            paid=d['cents']
            if type(paid)!=int or paid<0: raise ValueError('Invalid Cash amount')
            if not c.execute('UPDATE rental SET status=?,paid=paid+? WHERE ref=? AND status=? AND paid+?<=total',(new,paid,d['ref'],old,paid)).rowcount:
                raise ValueError('Check booking stage and Cash amount')
        elif action!='list': raise ValueError('Unknown action')
        return {k:[dict(r) for r in c.execute('SELECT * FROM '+k)] for k in ('vehicle','rental')}
def request(data):
    return run(data.get('action','list'),**{k:v for k,v in data.items() if k in ('vehicle','start','finish','confirmed','cents','ref')})
