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