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