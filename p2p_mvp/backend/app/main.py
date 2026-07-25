from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api.v1.router import api_router
from .core.database import engine, Base
from .tasks.scheduler import cancel_expired_trades
import threading
import time

app = FastAPI(title="P2P MVP", version="1.0.0")

app.add_middleware(
 CORSMiddleware,
 allow_origins=["*"],
 allow_credentials=True,
 allow_methods=["*"],
 allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)
app.include_router(api_router, prefix="/api/v1")

def background_task():
 while True:
     time.sleep(60)
     cancel_expired_trades()

threading.Thread(target=background_task, daemon=True).start()

@app.get("/")
def root():
 return {"message": "P2P MVP is running"}