from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ....core.database import get_db
from ....core.security import verify_password, get_password_hash, create_access_token, create_refresh_token
from ....models.user import User
from ....schemas.user import UserCreate, UserLogin, Token, UserOut

router = APIRouter()

@router.post("/register", response_model=UserOut)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
 existing = db.query(User).filter(User.email == user_data.email).first()
 if existing:
     raise HTTPException(status_code=400, detail="Email already registered")
 hashed = get_password_hash(user_data.password)
 new_user = User(email=user_data.email, password_hash=hashed, full_name=user_data.full_name)
 db.add(new_user)
 db.commit()
 db.refresh(new_user)
 return new_user

@router.post("/login", response_model=Token)
def login(login_data: UserLogin, db: Session = Depends(get_db)):
 user = db.query(User).filter(User.email == login_data.email).first()
 if not user or not verify_password(login_data.password, user.password_hash):
     raise HTTPException(status_code=401, detail="Invalid credentials")
 access_token = create_access_token(data={"sub": str(user.id)})
 refresh_token = create_refresh_token(data={"sub": str(user.id)})
 return {"access_token": access_token, "refresh_token": refresh_token}