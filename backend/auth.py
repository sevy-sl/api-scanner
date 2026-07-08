from pwdlib import PasswordHash
from jose import jwt
from dotenv import load_dotenv
from datetime import datetime, timezone, timedelta
import os

load_dotenv()

SECRET_KEY = os.getenv('SECRET_KEY')

if not SECRET_KEY:
	raise RuntimeError('SECRET_KEY environment variable is not set')

ALGORITHM = 'HS256'


password_hash = PasswordHash.recommended()

def hash_pwd(pwd: str) -> str:
    return password_hash.hash(pwd)

def verify_pwd(pwd: str, hashed: str) -> bool:
    return password_hash.verify(pwd, hashed)

def create_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=60)
    to_encode.update({'exp': expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)