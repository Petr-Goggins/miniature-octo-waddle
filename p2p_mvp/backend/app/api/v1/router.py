from fastapi import APIRouter
from .endpoints import auth, users, offers, trades, withdraw

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(offers.router, prefix="/offers", tags=["offers"])
api_router.include_router(trades.router, prefix="/trades", tags=["trades"])
api_router.include_router(withdraw.router, prefix="/withdraw", tags=["withdraw"])