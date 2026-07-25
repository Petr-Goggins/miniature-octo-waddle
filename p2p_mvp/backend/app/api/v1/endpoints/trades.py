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