from fastapi import FastAPI,HTTPException
from fastapi.responses import FileResponse
import core,sqlite3
core.init()
app=FastAPI(title='RentGo local demonstration')
@app.get('/')
def home(): return FileResponse('index.html')
@app.post('/demo')
def demo(data:dict):
    try: return core.request(data)
    except (ValueError,TypeError,KeyError,sqlite3.Error) as e: raise HTTPException(400,str(e))
