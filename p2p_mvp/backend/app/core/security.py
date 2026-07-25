from passlib.context import CryptContext
from jose import jwt
from datetime import datetime, timedelta
from .config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password, hashed_password):
 return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
 return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: timedelta = None):
 to_encode = data.copy()
 if expires_delta:
     expire = datetime.utcnow() + expires_delta
 else:
     expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
 to_encode.update({"exp": expire})
 return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def create_refresh_token(data: dict):
 expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
 to_encode = data.copy()
 to_encode.update({"exp": expire, "type": "refresh"})
 return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def decode_token(token: str):
 try:
     return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
 except:
     return None