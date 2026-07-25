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