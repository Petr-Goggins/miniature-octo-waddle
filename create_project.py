import os
import json

# Здесь будет полная структура проекта
# Я представлю её в виде словаря: путь_к_файлу -> содержимое
FILES = {
    # === КОРНЕВЫЕ ФАЙЛЫ ===
    "docker-compose.yml": """
version: '3.8'
services:
  db:
    image: postgres:15
    environment:
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password
      POSTGRES_DB: p2p
    volumes:
      - pgdata:/var/lib/postgresql/data
    ports:
      - "5432:5432"
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    depends_on:
      - db
    environment:
      DATABASE_URL: postgresql://user:password@db:5432/p2p
      SECRET_KEY: your-secret-key
    volumes:
      - ./backend:/app
  frontend:
    build: ./frontend
    ports:
      - "3000:80"
    depends_on:
      - backend
volumes:
  pgdata:
""",
    "README.md": """
# P2P Биржа MVP

## Запуск с Docker Compose

1. Создайте файл `backend/.env` на основе `backend/.env.example` и заполните переменные.
2. Выполните команду:3. Откройте http://localhost:3000 для фронтенда.
4. API доступно по адресу http://localhost:8000/docs.
""",

 # === БЭКЕНД ===
 "backend/requirements.txt": """
fastapi==0.104.1
uvicorn[standard]==0.24.0
sqlalchemy==2.0.23
psycopg2-binary==2.9.9
python-dotenv==1.0.0
passlib[bcrypt]==1.7.4
python-jose[cryptography]==3.3.0
pydantic[email]==2.5.0
pydantic-settings==2.1.0
slowapi==0.1.9
aiosmtplib==2.0.2
httpx==0.25.1
""",
 "backend/.env.example": """
DATABASE_URL=postgresql://user:password@db:5432/p2p
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
ADMIN_EMAIL=admin@example.com
""",
 "backend/Dockerfile": """
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
""",
 "backend/app/__init__.py": "",
 "backend/app/main.py": """
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api.v1.router import api_router
from .core.database import engine, Base
from .tasks.scheduler import cancel_expired_trades
import threading
import time

app = FastAPI(title="P2P MVP", version="1.0.0")

app.add_middleware(
 CORSMiddleware,
 allow_origins=["*"],
 allow_credentials=True,
 allow_methods=["*"],
 allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)
app.include_router(api_router, prefix="/api/v1")

def background_task():
 while True:
     time.sleep(60)
     cancel_expired_trades()

threading.Thread(target=background_task, daemon=True).start()

@app.get("/")
def root():
 return {"message": "P2P MVP is running"}
""",
 "backend/app/core/__init__.py": "",
 "backend/app/core/config.py": """
from pydantic_settings import BaseSettings
from pydantic import EmailStr

class Settings(BaseSettings):
 DATABASE_URL: str
 SECRET_KEY: str
 ALGORITHM: str = "HS256"
 ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
 REFRESH_TOKEN_EXPIRE_DAYS: int = 7
 SMTP_HOST: str
 SMTP_PORT: int
 SMTP_USER: str
 SMTP_PASSWORD: str
 ADMIN_EMAIL: EmailStr

 class Config:
     env_file = ".env"

settings = Settings()
""",
 "backend/app/core/database.py": """
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from .config import settings

engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
 db = SessionLocal()
 try:
     yield db
 finally:
     db.close()
""",
 "backend/app/core/security.py": """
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
""",
 "backend/app/core/dependencies.py": """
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
""",
 "backend/app/models/__init__.py": """
from .user import User
from .offer import Offer
from .trade import Trade
""",
 "backend/app/models/user.py": """
from sqlalchemy import Column, Integer, String, Numeric, DateTime, Boolean
from sqlalchemy.sql import func
from ..core.database import Base

class User(Base):
 __tablename__ = "users"
 id = Column(Integer, primary_key=True, index=True)
 email = Column(String(255), unique=True, index=True, nullable=False)
 password_hash = Column(String(255), nullable=False)
 full_name = Column(String(100), nullable=True)
 balance_usdt = Column(Numeric(18, 8), default=0)
 withdrawal_address = Column(String(100), nullable=True)
 is_active = Column(Boolean, default=True)
 created_at = Column(DateTime, server_default=func.now())
""",
 "backend/app/models/offer.py": """
from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey, Enum, Text
from sqlalchemy.orm import relationship
from ..core.database import Base
import enum

class OfferStatus(str, enum.Enum):
 ACTIVE = "active"
 PAUSED = "paused"
 FILLED = "filled"
 EXPIRED = "expired"

class Offer(Base):
 __tablename__ = "offers"
 id = Column(Integer, primary_key=True, index=True)
 seller_id = Column(Integer, ForeignKey("users.id"), nullable=False)
 crypto_currency = Column(String(10), default="USDT")
 fiat_currency = Column(String(3), nullable=False)
 price = Column(Numeric(18, 8), nullable=False)
 min_amount = Column(Numeric(18, 8), nullable=False)
 max_amount = Column(Numeric(18, 8), nullable=False)
 available_amount = Column(Numeric(18, 8), nullable=False)
 payment_details = Column(Text, nullable=False)
 status = Column(Enum(OfferStatus), default=OfferStatus.ACTIVE)
 created_at = Column(DateTime, server_default=func.now())
 expires_at = Column(DateTime, nullable=True)

 seller = relationship("User", foreign_keys=[seller_id])
""",
 "backend/app/models/trade.py": """
from sqlalchemy import Column, Integer, Numeric, DateTime, ForeignKey, Enum, Text
from sqlalchemy.orm import relationship
from ..core.database import Base
import enum

class TradeStatus(str, enum.Enum):
 PENDING_PAYMENT = "pending_payment"
 PAID = "paid"
 COMPLETED = "completed"
 CANCELLED = "cancelled"
 DISPUTED = "disputed"
 EXPIRED = "expired"

class Trade(Base):
 __tablename__ = "trades"
 id = Column(Integer, primary_key=True, index=True)
 offer_id = Column(Integer, ForeignKey("offers.id"), nullable=False)
 buyer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
 seller_id = Column(Integer, ForeignKey("users.id"), nullable=False)
 crypto_amount = Column(Numeric(18, 8), nullable=False)
 fiat_amount = Column(Numeric(18, 8), nullable=False)
 status = Column(Enum(TradeStatus), default=TradeStatus.PENDING_PAYMENT)
 payment_deadline = Column(DateTime, nullable=False)
 buyer_confirmed_at = Column(DateTime, nullable=True)
 seller_confirmed_at = Column(DateTime, nullable=True)
 completed_at = Column(DateTime, nullable=True)
 dispute_message = Column(Text, nullable=True)
 created_at = Column(DateTime, server_default=func.now())

 offer = relationship("Offer")
 buyer = relationship("User", foreign_keys=[buyer_id])
 seller = relationship("User", foreign_keys=[seller_id])
""",
 "backend/app/schemas/__init__.py": """
from .user import UserCreate, UserOut, UserLogin, Token
from .offer import OfferCreate, OfferOut, OfferList
from .trade import TradeCreate, TradeOut
""",
 "backend/app/schemas/user.py": """
from pydantic import BaseModel, EmailStr

class UserCreate(BaseModel):
 email: EmailStr
 password: str
 full_name: str | None = None

class UserOut(BaseModel):
 id: int
 email: EmailStr
 full_name: str | None
 balance_usdt: float
 withdrawal_address: str | None

class UserLogin(BaseModel):
 email: EmailStr
 password: str

class Token(BaseModel):
 access_token: str
 refresh_token: str
 token_type: str = "bearer"
""",
 "backend/app/schemas/offer.py": """
from pydantic import BaseModel
from decimal import Decimal
from datetime import datetime

class OfferCreate(BaseModel):
 fiat_currency: str
 price: Decimal
 min_amount: Decimal
 max_amount: Decimal
 available_amount: Decimal
 payment_details: str

class OfferOut(BaseModel):
 id: int
 seller_id: int
 crypto_currency: str
 fiat_currency: str
 price: Decimal
 min_amount: Decimal
 max_amount: Decimal
 available_amount: Decimal
 payment_details: str
 status: str
 created_at: datetime

class OfferList(OfferOut):
 seller_email: str
""",
 "backend/app/schemas/trade.py": """
from pydantic import BaseModel
from decimal import Decimal
from datetime import datetime
from typing import Optional

class TradeCreate(BaseModel):
 offer_id: int
 crypto_amount: Decimal

class TradeOut(BaseModel):
 id: int
 offer_id: int
 buyer_id: int
 seller_id: int
 crypto_amount: Decimal
 fiat_amount: Decimal
 status: str
 payment_deadline: datetime
 buyer_confirmed_at: Optional[datetime]
 seller_confirmed_at: Optional[datetime]
 completed_at: Optional[datetime]
 dispute_message: Optional[str]
 buyer_email: Optional[str] = None
 seller_email: Optional[str] = None
 payment_details: Optional[str] = None
""",
 "backend/app/api/__init__.py": "",
 "backend/app/api/v1/__init__.py": "",
 "backend/app/api/v1/router.py": """
from fastapi import APIRouter
from .endpoints import auth, users, offers, trades, withdraw

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(offers.router, prefix="/offers", tags=["offers"])
api_router.include_router(trades.router, prefix="/trades", tags=["trades"])
api_router.include_router(withdraw.router, prefix="/withdraw", tags=["withdraw"])
""",
 "backend/app/api/v1/endpoints/__init__.py": "",
 "backend/app/api/v1/endpoints/auth.py": """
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
""",
 "backend/app/api/v1/endpoints/users.py": """
from fastapi import APIRouter, Depends
from ....core.dependencies import get_current_user
from ....models.user import User
from ....schemas.user import UserOut

router = APIRouter()

@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
 return current_user
""",
 "backend/app/api/v1/endpoints/offers.py": """
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ....core.database import get_db
from ....core.dependencies import get_current_user
from ....models.user import User
from ....models.offer import Offer, OfferStatus
from ....schemas.offer import OfferCreate, OfferOut, OfferList
from datetime import datetime, timedelta

router = APIRouter()

@router.post("/", response_model=OfferOut)
def create_offer(offer_data: OfferCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
 if current_user.balance_usdt < offer_data.available_amount:
     raise HTTPException(status_code=400, detail="Insufficient balance")
 new_offer = Offer(
     seller_id=current_user.id,
     fiat_currency=offer_data.fiat_currency,
     price=offer_data.price,
     min_amount=offer_data.min_amount,
     max_amount=offer_data.max_amount,
     available_amount=offer_data.available_amount,
     payment_details=offer_data.payment_details,
     expires_at=datetime.utcnow() + timedelta(days=7)
 )
 db.add(new_offer)
 db.commit()
 db.refresh(new_offer)
 return new_offer

@router.get("/", response_model=list[OfferList])
def list_offers(
 fiat_currency: str | None = None,
 min_price: float | None = None,
 max_price: float | None = None,
 db: Session = Depends(get_db),
 current_user: User = Depends(get_current_user)
):
 query = db.query(Offer).filter(Offer.status == OfferStatus.ACTIVE)
 if fiat_currency:
     query = query.filter(Offer.fiat_currency == fiat_currency)
 if min_price:
     query = query.filter(Offer.price >= min_price)
 if max_price:
     query = query.filter(Offer.price <= max_price)
 offers = query.all()
 result = []
 for offer in offers:
     seller = db.query(User).filter(User.id == offer.seller_id).first()
     result.append({
         **offer.__dict__,
         "seller_email": seller.email if seller else None
     })
 return result
""",
 "backend/app/api/v1/endpoints/trades.py": """
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ....core.database import get_db
from ....core.dependencies import get_current_user
from ....models.user import User
from ....models.offer import Offer
from ....models.trade import Trade, TradeStatus
from ....schemas.trade import TradeCreate, TradeOut
from ....services.trade_flow import create_trade_logic, release_crypto_logic
from ....services.notifications import send_email_notification
from ....core.config import settings
from datetime import datetime

router = APIRouter()

@router.post("/", response_model=TradeOut)
def create_trade(trade_data: TradeCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
 return create_trade_logic(db, trade_data, current_user)

@router.post("/{trade_id}/confirm-payment")
def confirm_payment(trade_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
 trade = db.query(Trade).filter(Trade.id == trade_id).first()
 if not trade:
     raise HTTPException(404, "Trade not found")
 if trade.buyer_id != current_user.id:
     raise HTTPException(403, "Not your trade")
 if trade.status != TradeStatus.PENDING_PAYMENT:
     raise HTTPException(400, "Invalid status")
 if datetime.utcnow() > trade.payment_deadline:
     raise HTTPException(400, "Payment deadline passed")
 trade.status = TradeStatus.PAID
 trade.buyer_confirmed_at = datetime.utcnow()
 db.commit()
 seller = db.query(User).filter(User.id == trade.seller_id).first()
 send_email_notification(settings.ADMIN_EMAIL, "Покупатель подтвердил оплату", f"Сделка #{trade.id}")
 return {"status": "payment confirmed"}

@router.post("/{trade_id}/release")
def release_crypto(trade_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
 trade = db.query(Trade).filter(Trade.id == trade_id).first()
 if not trade:
     raise HTTPException(404, "Trade not found")
 if trade.seller_id != current_user.id:
     raise HTTPException(403, "Not your trade")
 if trade.status != TradeStatus.PAID:
     raise HTTPException(400, "Payment not confirmed yet")
 return release_crypto_logic(db, trade)

@router.get("/{trade_id}", response_model=TradeOut)
def get_trade(trade_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
 trade = db.query(Trade).filter(Trade.id == trade_id).first()
 if not trade:
     raise HTTPException(404, "Trade not found")
 if trade.buyer_id != current_user.id and trade.seller_id != current_user.id:
     raise HTTPException(403, "Not your trade")
 buyer = db.query(User).filter(User.id == trade.buyer_id).first()
 seller = db.query(User).filter(User.id == trade.seller_id).first()
 offer = db.query(Offer).filter(Offer.id == trade.offer_id).first()
 result = trade.__dict__
 result["buyer_email"] = buyer.email if buyer else None
 result["seller_email"] = seller.email if seller else None
 result["payment_details"] = offer.payment_details if offer else None
 return result
""",
 "backend/app/api/v1/endpoints/withdraw.py": """
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ....core.database import get_db
from ....core.dependencies import get_current_user
from ....models.user import User
from ....services.notifications import send_email_notification
from ....core.config import settings
from decimal import Decimal

router = APIRouter()

@router.post("/")
def withdraw(amount: Decimal, address: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
 if current_user.balance_usdt < amount:
     raise HTTPException(400, "Insufficient balance")
 current_user.balance_usdt -= amount
 db.commit()
 send_email_notification(
     settings.ADMIN_EMAIL,
     "Запрос на вывод",
     f"Пользователь {current_user.email} запросил вывод {amount} USDT на адрес {address}"
 )
 return {"status": "withdrawal requested", "amount": amount, "address": address}
""",
 "backend/app/services/__init__.py": "",
 "backend/app/services/balance.py": """
from sqlalchemy.orm import Session
from ..models.user import User
from decimal import Decimal

def add_balance(db: Session, user_id: int, amount: Decimal):
 user = db.query(User).filter(User.id == user_id).first()
 if not user:
     return False
 user.balance_usdt += amount
 db.commit()
 return True

def subtract_balance(db: Session, user_id: int, amount: Decimal):
 user = db.query(User).filter(User.id == user_id).first()
 if not user or user.balance_usdt < amount:
     return False
 user.balance_usdt -= amount
 db.commit()
 return True
""",
 "backend/app/services/trade_flow.py": """
from sqlalchemy.orm import Session
from fastapi import HTTPException
from ..models.trade import Trade, TradeStatus
from ..models.offer import Offer, OfferStatus
from ..models.user import User
from ..schemas.trade import TradeCreate
from datetime import datetime, timedelta

def create_trade_logic(db: Session, trade_data: TradeCreate, buyer: User):
 offer = db.query(Offer).filter(Offer.id == trade_data.offer_id, Offer.status == OfferStatus.ACTIVE).first()
 if not offer:
     raise HTTPException(404, "Offer not available")
 if offer.seller_id == buyer.id:
     raise HTTPException(400, "Cannot buy your own offer")
 if trade_data.crypto_amount < offer.min_amount or trade_data.crypto_amount > offer.max_amount:
     raise HTTPException(400, "Amount out of range")
 if trade_data.crypto_amount > offer.available_amount:
     raise HTTPException(400, "Not enough crypto available")
 fiat_amount = trade_data.crypto_amount * offer.price
 new_trade = Trade(
     offer_id=offer.id,
     buyer_id=buyer.id,
     seller_id=offer.seller_id,
     crypto_amount=trade_data.crypto_amount,
     fiat_amount=fiat_amount,
     payment_deadline=datetime.utcnow() + timedelta(minutes=30),
     status=TradeStatus.PENDING_PAYMENT
 )
 offer.available_amount -= trade_data.crypto_amount
 if offer.available_amount <= 0:
     offer.status = OfferStatus.FILLED
 db.add(new_trade)
 db.commit()
 db.refresh(new_trade)
 return new_trade

def release_crypto_logic(db: Session, trade: Trade):
 seller = db.query(User).filter(User.id == trade.seller_id).first()
 buyer = db.query(User).filter(User.id == trade.buyer_id).first()
 if seller.balance_usdt < trade.crypto_amount:
     raise HTTPException(400, "Seller balance insufficient")
 seller.balance_usdt -= trade.crypto_amount
 buyer.balance_usdt += trade.crypto_amount
 trade.status = TradeStatus.COMPLETED
 trade.seller_confirmed_at = datetime.utcnow()
 trade.completed_at = datetime.utcnow()
 db.commit()
 return trade

def cancel_trade(db: Session, trade: Trade):
 if trade.status != TradeStatus.PENDING_PAYMENT:
     return
 offer = trade.offer
 offer.available_amount += trade.crypto_amount
 if offer.status == OfferStatus.FILLED:
     offer.status = OfferStatus.ACTIVE
 trade.status = TradeStatus.EXPIRED
 db.commit()
""",
 "backend/app/services/notifications.py": """
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from ..core.config import settings

def send_email_notification(to_email: str, subject: str, body: str):
 try:
     msg = MIMEMultipart()
     msg['From'] = settings.SMTP_USER
     msg['To'] = to_email
     msg['Subject'] = subject
     msg.attach(MIMEText(body, 'plain'))
     server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT)
     server.starttls()
     server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
     server.send_message(msg)
     server.quit()
 except Exception as e:
     print(f"Email error: {e}")
""",
 "backend/app/services/blockchain.py": """
def send_usdt(to_address: str, amount: float) -> str:
 return "0x" + "0" * 64
""",
 "backend/app/tasks/__init__.py": "",
 "backend/app/tasks/scheduler.py": """
from sqlalchemy.orm import Session
from ..core.database import SessionLocal
from ..models.trade import Trade, TradeStatus
from ..services.trade_flow import cancel_trade
from datetime import datetime

def cancel_expired_trades():
 db = SessionLocal()
 expired = db.query(Trade).filter(
     Trade.status == TradeStatus.PENDING_PAYMENT,
     Trade.payment_deadline < datetime.utcnow()
 ).all()
 for trade in expired:
     cancel_trade(db, trade)
 db.close()
""",

 # === ФРОНТЕНД ===
 "frontend/package.json": """
{
"name": "p2p-frontend",
"version": "0.1.0",
"private": true,
"dependencies": {
 "@reduxjs/toolkit": "^1.9.7",
 "axios": "^1.6.0",
 "react": "^18.2.0",
 "react-dom": "^18.2.0",
 "react-redux": "^8.1.3",
 "react-router-dom": "^6.20.0",
 "typescript": "^5.0.0"
},
"scripts": {
 "start": "react-scripts start",
 "build": "react-scripts build"
},
"devDependencies": {
 "@types/react": "^18.2.0",
 "@types/react-dom": "^18.2.0",
 "react-scripts": "5.0.1"
}
}
""",
 "frontend/tsconfig.json": """
{
"compilerOptions": {
 "target": "es5",
 "lib": ["dom", "dom.iterable", "esnext"],
 "allowJs": true,
 "skipLibCheck": true,
 "esModuleInterop": true,
 "allowSyntheticDefaultImports": true,
 "strict": true,
 "forceConsistentCasingInFileNames": true,
 "noFallthroughCasesInSwitch": true,
 "module": "esnext",
 "moduleResolution": "node",
 "resolveJsonModule": true,
 "isolatedModules": true,
 "noEmit": true,
 "jsx": "react-jsx"
},
"include": ["src"]
}
""",
 "frontend/Dockerfile": """
FROM node:18-alpine as build
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/build /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
""",
 "frontend/public/index.html": """
<!DOCTYPE html>
<html lang="ru">
<head>
 <meta charset="utf-8" />
 <meta name="viewport" content="width=device-width, initial-scale=1" />
 <title>P2P Биржа</title>
</head>
<body>
 <div id="root"></div>
</body>
</html>
""",
 "frontend/src/api/index.ts": """
import axios from 'axios';

const api = axios.create({
baseURL: process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1',
headers: { 'Content-Type': 'application/json' },
});

api.interceptors.request.use((config) => {
const token = localStorage.getItem('access_token');
if (token) {
 config.headers.Authorization = `Bearer ${token}`;
}
return config;
});

export default api;
""",
 "frontend/src/store/index.ts": """
import { configureStore } from '@reduxjs/toolkit';
import authReducer from './slices/authSlice';
import offersReducer from './slices/offersSlice';
import tradesReducer from './slices/tradesSlice';

export const store = configureStore({
reducer: {
 auth: authReducer,
 offers: offersReducer,
 trades: tradesReducer,
},
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;
""",
 "frontend/src/store/slices/authSlice.ts": """
import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../../api';

interface AuthState {
user: any | null;
token: string | null;
loading: boolean;
error: string | null;
}

const initialState: AuthState = {
user: null,
token: localStorage.getItem('access_token'),
loading: false,
error: null,
};

export const login = createAsyncThunk('auth/login', async ({ email, password }: { email: string; password: string }) => {
const response = await api.post('/auth/login', { email, password });
return response.data;
});

export const register = createAsyncThunk('auth/register', async (userData: any) => {
const response = await api.post('/auth/register', userData);
return response.data;
});

export const fetchMe = createAsyncThunk('auth/fetchMe', async () => {
const response = await api.get('/users/me');
return response.data;
});

const authSlice = createSlice({
name: 'auth',
initialState,
reducers: {
 logout(state) {
   state.user = null;
   state.token = null;
   localStorage.removeItem('access_token');
 },
},
extraReducers: (builder) => {
 builder
   .addCase(login.fulfilled, (state, action) => {
     state.token = action.payload.access_token;
     state.loading = false;
     localStorage.setItem('access_token', action.payload.access_token);
   })
   .addCase(login.pending, (state) => { state.loading = true; })
   .addCase(login.rejected, (state, action) => { state.loading = false; state.error = action.error.message || 'Login failed'; })
   .addCase(fetchMe.fulfilled, (state, action) => {
     state.user = action.payload;
     state.loading = false;
   })
   .addCase(fetchMe.pending, (state) => { state.loading = true; })
   .addCase(fetchMe.rejected, (state) => { state.loading = false; })
   .addCase(register.fulfilled, (state) => {});
},
});

export const { logout } = authSlice.actions;
export default authSlice.reducer;
""",
 "frontend/src/store/slices/offersSlice.ts": """
import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../../api';

export const fetchOffers = createAsyncThunk('offers/fetch', async () => {
const response = await api.get('/offers');
return response.data;
});

export const createOffer = createAsyncThunk('offers/create', async (offerData: any) => {
const response = await api.post('/offers', offerData);
return response.data;
});

const offersSlice = createSlice({
name: 'offers',
initialState: { offers: [], loading: false, error: null },
reducers: {},
extraReducers: (builder) => {
 builder
   .addCase(fetchOffers.pending, (state) => { state.loading = true; })
   .addCase(fetchOffers.fulfilled, (state, action) => {
     state.loading = false;
     state.offers = action.payload;
   })
   .addCase(fetchOffers.rejected, (state, action) => {
     state.loading = false;
     state.error = action.error.message;
   })
   .addCase(createOffer.fulfilled, (state, action) => {
     state.offers.push(action.payload);
   });
},
});

export default offersSlice.reducer;
""",
 "frontend/src/store/slices/tradesSlice.ts": """
import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../../api';

export const createTrade = createAsyncThunk('trades/create', async ({ offerId, amount }: { offerId: number; amount: number }) => {
const response = await api.post('/trades', { offer_id: offerId, crypto_amount: amount });
return response.data;
});

export const fetchTrade = createAsyncThunk('trades/fetch', async (tradeId: number) => {
const response = await api.get(`/trades/${tradeId}`);
return response.data;
});

export const confirmPayment = createAsyncThunk('trades/confirmPayment', async (tradeId: number) => {
const response = await api.post(`/trades/${tradeId}/confirm-payment`);
return response.data;
});

export const releaseCrypto = createAsyncThunk('trades/release', async (tradeId: number) => {
const response = await api.post(`/trades/${tradeId}/release`);
return response.data;
});

const tradesSlice = createSlice({
name: 'trades',
initialState: { currentTrade: null, loading: false, error: null },
reducers: {},
extraReducers: (builder) => {
 builder
   .addCase(createTrade.pending, (state) => { state.loading = true; })
   .addCase(createTrade.fulfilled, (state, action) => {
     state.loading = false;
     state.currentTrade = action.payload;
   })
   .addCase(createTrade.rejected, (state, action) => {
     state.loading = false;
     state.error = action.error.message;
   })
   .addCase(fetchTrade.fulfilled, (state, action) => {
     state.currentTrade = action.payload;
   })
   .addCase(confirmPayment.fulfilled, (state) => {
     if (state.currentTrade) state.currentTrade.status = 'paid';
   })
   .addCase(releaseCrypto.fulfilled, (state) => {
     if (state.currentTrade) state.currentTrade.status = 'completed';
   });
},
});

export default tradesSlice.reducer;
""",
 "frontend/src/components/OfferList.tsx": """
import React from 'react';
import { Link } from 'react-router-dom';

const OfferList = ({ offers }) => {
if (!offers || !offers.length) return <p>Нет активных офферов</p>;
return (
 <div>
   {offers.map((offer) => (
     <div key={offer.id} style={{ border: '1px solid #ccc', margin: '10px', padding: '10px' }}>
       <p>Продавец: {offer.seller_email}</p>
       <p>Цена: {offer.price} {offer.fiat_currency} за USDT</p>
       <p>Доступно: {offer.available_amount} USDT</p>
       <Link to={`/trade/new?offerId=${offer.id}`}>
         <button>Купить</button>
       </Link>
     </div>
   ))}
 </div>
);
};

export default OfferList;
""",
 "frontend/src/components/TradeSteps.tsx": """
import React from 'react';

const steps = ['Ожидание оплаты', 'Оплачено', 'Завершено'];

const TradeSteps = ({ status, isBuyer, isSeller, onConfirmPayment, onRelease }) => {
const active = status === 'pending_payment' ? 0 : status === 'paid' ? 1 : status === 'completed' ? 2 : -1;

return (
 <div>
   <div style={{ display: 'flex', justifyContent: 'space-around', margin: '20px 0' }}>
     {steps.map((label, idx) => (
       <div key={idx} style={{ fontWeight: idx === active ? 'bold' : 'normal' }}>{label}</div>
     ))}
   </div>
   {status === 'pending_payment' && isBuyer && (
     <button onClick={onConfirmPayment}>Я оплатил</button>
   )}
   {status === 'paid' && isSeller && (
     <button onClick={onRelease}>Подтвердить получение</button>
   )}
   {status === 'completed' && <p>✅ Сделка завершена!</p>}
 </div>
);
};

export default TradeSteps;
""",
 "frontend/src/pages/Home.tsx": """
import React, { useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { fetchOffers } from '../store/slices/offersSlice';
import OfferList from '../components/OfferList';

const Home = () => {
const dispatch = useDispatch();
const { offers, loading } = useSelector((state: any) => state.offers);

useEffect(() => {
 dispatch(fetchOffers());
}, [dispatch]);

return (
 <div>
   <h1>P2P Обмен</h1>
   {loading ? <p>Загрузка...</p> : <OfferList offers={offers} />}
 </div>
);
};

export default Home;
""",
 "frontend/src/pages/TradePage.tsx": """
import React, { useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { useDispatch, useSelector } from 'react-redux';
import { fetchTrade, confirmPayment, releaseCrypto } from '../store/slices/tradesSlice';
import TradeSteps from '../components/TradeSteps';

const TradePage = () => {
const { id } = useParams<{ id: string }>();
const dispatch = useDispatch();
const trade = useSelector((state: any) => state.trades.currentTrade);
const user = useSelector((state: any) => state.auth.user);

useEffect(() => {
 if (id) dispatch(fetchTrade(parseInt(id)));
}, [id, dispatch]);

if (!trade) return <p>Загрузка...</p>;

const isBuyer = user?.id === trade.buyer_id;
const isSeller = user?.id === trade.seller_id;

const handleConfirm = () => dispatch(confirmPayment(parseInt(id!)));
const handleRelease = () => dispatch(releaseCrypto(parseInt(id!)));

return (
 <div>
   <h2>Сделка #{trade.id}</h2>
   <TradeSteps status={trade.status} isBuyer={isBuyer} isSeller={isSeller} onConfirmPayment={handleConfirm} onRelease={handleRelease} />
   <div>
     <p>Сумма: {trade.crypto_amount} USDT</p>
     <p>Стоимость: {trade.fiat_amount} {trade.fiat_currency}</p>
     {trade.payment_details && <p>Реквизиты продавца: {trade.payment_details}</p>}
   </div>
 </div>
);
};

export default TradePage;
""",
 "frontend/src/App.tsx": """
import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { useSelector } from 'react-redux';
import Login from './pages/Login';
import Register from './pages/Register';
import Home from './pages/Home';
import TradePage from './pages/TradePage';

const PrivateRoute = ({ children }: { children: JSX.Element }) => {
const token = useSelector((state: any) => state.auth.token);
return token ? children : <Navigate to="/login" />;
};

function App() {
return (
 <BrowserRouter>
   <Routes>
     <Route path="/login" element={<Login />} />
     <Route path="/register" element={<Register />} />
     <Route path="/" element={<PrivateRoute><Home /></PrivateRoute>} />
     <Route path="/trade/:id" element={<PrivateRoute><TradePage /></PrivateRoute>} />
   </Routes>
 </BrowserRouter>
);
}

export default App;
""",
 "frontend/src/index.tsx": """
import React from 'react';
import ReactDOM from 'react-dom/client';
import { Provider } from 'react-redux';
import { store } from './store';
import App from './App';

const root = ReactDOM.createRoot(document.getElementById('root') as HTMLElement);
root.render(
<Provider store={store}>
 <App />
</Provider>
);
""",
 "frontend/src/pages/Login.tsx": """
import React, { useState } from 'react';
import { useDispatch } from 'react-redux';
import { login } from '../store/slices/authSlice';
import { useNavigate } from 'react-router-dom';

const Login = () => {
const [email, setEmail] = useState('');
const [password, setPassword] = useState('');
const dispatch = useDispatch();
const navigate = useNavigate();

const handleSubmit = async (e: React.FormEvent) => {
 e.preventDefault();
 await dispatch(login({ email, password }) as any);
 navigate('/');
};

return (
 <form onSubmit={handleSubmit}>
   <h2>Вход</h2>
   <input type="email" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} required />
   <input type="password" placeholder="Пароль" value={password} onChange={(e) => setPassword(e.target.value)} required />
   <button type="submit">Войти</button>
 </form>
);
};

export default Login;
""",
 "frontend/src/pages/Register.tsx": """
import React, { useState } from 'react';
import { useDispatch } from 'react-redux';
import { register } from '../store/slices/authSlice';
import { useNavigate } from 'react-router-dom';

const Register = () => {
const [email, setEmail] = useState('');
const [password, setPassword] = useState('');
const [fullName, setFullName] = useState('');
const dispatch = useDispatch();
const navigate = useNavigate();

const handleSubmit = async (e: React.FormEvent) => {
 e.preventDefault();
 await dispatch(register({ email, password, full_name: fullName }) as any);
 navigate('/login');
};

return (
 <form onSubmit={handleSubmit}>
   <h2>Регистрация</h2>
   <input type="text" placeholder="Имя" value={fullName} onChange={(e) => setFullName(e.target.value)} />
   <input type="email" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} required />
   <input type="password" placeholder="Пароль" value={password} onChange={(e) => setPassword(e.target.value)} required />
   <button type="submit">Зарегистрироваться</button>
 </form>
);
};

export default Register;
""",
}

def create_project():
 base_dir = "p2p_mvp"
 for filepath, content in FILES.items():
     full_path = os.path.join(base_dir, filepath)
     os.makedirs(os.path.dirname(full_path), exist_ok=True)
     with open(full_path, "w", encoding="utf-8") as f:
         f.write(content.strip())
     print(f"Created: {full_path}")

if __name__ == "__main__":
 create_project()
 print("\n✅ Проект успешно создан в папке p2p_mvp")
 print("📁 Перейдите в неё и запустите docker-compose up -d")