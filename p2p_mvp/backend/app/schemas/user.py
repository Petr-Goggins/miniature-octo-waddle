from pydantic import BaseModel, EmailStr

class UserCreate(BaseModel):
 email: EmailStr
 password: str
 full_name: str | None = None

class UserOut(BaseModel):
 id: int
 email: EmailStr
 full_name: str | None
 balance_usdt: float
 withdrawal_address: str | None

class UserLogin(BaseModel):
 email: EmailStr
 password: str

class Token(BaseModel):
 access_token: str
 refresh_token: str
 token_type: str = "bearer"