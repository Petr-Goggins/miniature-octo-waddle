from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ....core.database import get_db
from ....core.dependencies import get_current_user
from ....models.user import User
from ....services.notifications import send_email_notification
from ....core.config import settings
from decimal import Decimal

router = APIRouter()

@router.post("/")
def withdraw(amount: Decimal, address: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
 if current_user.balance_usdt < amount:
     raise HTTPException(400, "Insufficient balance")
 current_user.balance_usdt -= amount
 db.commit()
 send_email_notification(
     settings.ADMIN_EMAIL,
     "Запрос на вывод",
     f"Пользователь {current_user.email} запросил вывод {amount} USDT на адрес {address}"
 )
 return {"status": "withdrawal requested", "amount": amount, "address": address}