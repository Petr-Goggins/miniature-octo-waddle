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