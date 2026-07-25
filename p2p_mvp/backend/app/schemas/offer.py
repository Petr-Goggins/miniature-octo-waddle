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