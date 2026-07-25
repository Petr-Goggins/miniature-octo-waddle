from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from .database import get_db
from .security import decode_token
from ..models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
 payload = decode_token(token)
 if not payload:
     raise HTTPException(status_code=401, detail="Invalid token")
 user_id = payload.get("sub")
 if not user_id:
     raise HTTPException(status_code=401, detail="Invalid token")
 user = db.query(User).filter(User.id == int(user_id)).first()
 if not user:
     raise HTTPException(status_code=401, detail="User not found")
 return user