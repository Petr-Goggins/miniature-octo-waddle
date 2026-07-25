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