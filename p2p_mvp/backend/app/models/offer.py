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