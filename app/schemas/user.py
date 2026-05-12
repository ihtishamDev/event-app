from pydantic import BaseModel, EmailStr
from typing import Optional

class UserCreate(BaseModel):
    full_name: str
    email: EmailStr
    phone_number: Optional[str] = None
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class GoogleLogin(BaseModel):
    token: str  # Google OAuth token from frontend

class FacebookLogin(BaseModel):
    token: str  # Facebook OAuth token from frontend

class TwitterLogin(BaseModel):
    token: str  # Twitter OAuth token from frontend

class UserOut(BaseModel):
    id: int
    full_name: str
    email: str
    phone_number: Optional[str]
    provider: str

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

# ✅ Forgot Password schemas
class ForgotPasswordRequest(BaseModel):
    email: EmailStr                    # Step 1: user sends email

class VerifyOTPRequest(BaseModel):
    email: EmailStr                    # Step 2: user sends email + OTP
    otp: str

class ResetPasswordRequest(BaseModel):
    email: EmailStr                    # Step 3: user sends new password
    otp: str                           # OTP re-confirmed for security
    new_password: str
    confirm_password: str