from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from sqlalchemy.orm import Session
from contextlib import asynccontextmanager
from jose import jwt
from pydantic import BaseModel
from datetime import datetime
from .scanner import scan_url
from .db import Base, engine, SessionLocal
from .auth import hash_pwd, verify_pwd, create_token, SECRET_KEY, ALGORITHM
from . import models
import json

class ScanResponse(BaseModel):
    id: int
    user_id: int
    url: str
    date: datetime
    result: str

    model_config = {
        'from_attributes': True
    }

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*']
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl='login')

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

    user = db.query(models.User).filter(models.User.username == payload['sub']).first()

    if not user:
        raise HTTPException(status_code=401, detail='User not found')

    return user


@app.get('/', response_class=HTMLResponse)
async def root():
    res = ''
    with open('frontend/index.html', 'r') as template:
        for line in template:
            res += line
    return res

@app.post('/register')
def register(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user_exists = db.query(models.User).filter(models.User.username == form.username).first()

    if user_exists:
        raise HTTPException(status_code=400, detail='Username is taken')
    
    
    user = models.User(
        username = form.username,
        password_hash = hash_pwd(form.password)
    )

    db.add(user)
    db.commit()
    return {'message': 'user created'}

@app.post('/login')
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == form.username).first()
    
    if not user or not verify_pwd(form.password, user.password_hash):
        raise HTTPException(status_code=401, detail='invalid credentials')
    
    token = create_token({'sub': user.username})

    return {'access_token': token, 'token_type': 'bearer'}

@app.get('/scan')
async def scan(url: str, user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    res = await scan_url(url)

    scan = models.Scan(
        user_id = user.id,
        url = url,
        result = json.dumps(res)
    )

    db.add(scan)
    db.commit()
    
    return res

@app.get('/history', response_model=list[ScanResponse])
def history(user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    scans = db.query(models.Scan).filter(models.Scan.user_id == user.id).all()
    return scans