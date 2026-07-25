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