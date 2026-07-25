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