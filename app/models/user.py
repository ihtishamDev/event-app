from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    phone_number = Column(String, unique=True, nullable=True)
    password_hash = Column(String, nullable=True) 
    provider = Column(String, default="email")       # email / google / facebook / twitter
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    avatar_url = Column(String, nullable=True)   



     # ✅ New OTP fields
    otp_code = Column(String, nullable=True)           # stores 6-digit code
    otp_expires_at = Column(DateTime, nullable=True)
    otp_verified = Column(Boolean, default=False)      # was OTP verified?