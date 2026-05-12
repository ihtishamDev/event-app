from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserLogin, Token, GoogleLogin, FacebookLogin, TwitterLogin
from app.utils.auth import hash_password, verify_password, create_access_token , get_current_user
from app.utils.oauth import verify_google_token, verify_facebook_token, verify_twitter_token
from fastapi.security import OAuth2PasswordRequestForm

# for forget password
from datetime import datetime, timedelta, timezone
from app.schemas.user import (
    ForgotPasswordRequest, VerifyOTPRequest, ResetPasswordRequest
)
from app.utils.email import generate_otp, send_otp_email

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/signup", response_model=Token, status_code=201)
async def signup(data: UserCreate, db: AsyncSession = Depends(get_db)):
    # Check duplicate email
    result = await db.execute(select(User).where(User.email == data.email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        full_name=data.full_name,
        email=data.email,
        phone_number=data.phone_number,
        password_hash=hash_password(data.password),
        provider="email"
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    token = create_access_token({"sub": str(user.id), "email": user.email})
    return {"access_token": token}

@router.post("/login", response_model=Token)
async def login(data: UserLogin, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == data.email))
    user = result.scalar_one_or_none()

    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"sub": str(user.id), "email": user.email})
    return {"access_token": token}


@router.post("/google-login", response_model=Token, status_code=201)
async def google_login(data: GoogleLogin, db: AsyncSession = Depends(get_db)):
    """
    Google OAuth login/signup
    Frontend sends Google OAuth token
    """
    user_info = await verify_google_token(data.token)
    if not user_info:
        raise HTTPException(status_code=401, detail="Invalid Google token")

    email = user_info.get("email")
    
    # Check if user exists
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    if user:
        # User exists, return token
        token = create_access_token({"sub": str(user.id), "email": user.email})
        return {"access_token": token}
    else:
        # Create new user
        new_user = User(
            full_name=user_info.get("full_name", ""),
            email=email,
            password_hash=None,  # No password for OAuth users
            provider="google"
        )
        db.add(new_user)
        await db.commit()
        await db.refresh(new_user)

        token = create_access_token({"sub": str(new_user.id), "email": new_user.email})
        return {"access_token": token}


@router.post("/facebook-login", response_model=Token, status_code=201)
async def facebook_login(data: FacebookLogin, db: AsyncSession = Depends(get_db)):
    """
    Facebook OAuth login/signup
    Frontend sends Facebook OAuth token
    """
    user_info = await verify_facebook_token(data.token)
    if not user_info:
        raise HTTPException(status_code=401, detail="Invalid Facebook token")

    email = user_info.get("email")
    
    # Check if user exists
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    if user:
        # User exists, return token
        token = create_access_token({"sub": str(user.id), "email": user.email})
        return {"access_token": token}
    else:
        # Create new user
        new_user = User(
            full_name=user_info.get("full_name", ""),
            email=email,
            password_hash=None,  # No password for OAuth users
            provider="facebook"
        )
        db.add(new_user)
        await db.commit()
        await db.refresh(new_user)

        token = create_access_token({"sub": str(new_user.id), "email": new_user.email})
        return {"access_token": token}


@router.post("/twitter-login", response_model=Token, status_code=201)
async def twitter_login(data: TwitterLogin, db: AsyncSession = Depends(get_db)):
    """
    Twitter OAuth login/signup
    Frontend sends Twitter OAuth token
    """
    user_info = await verify_twitter_token(data.token)
    if not user_info:
        raise HTTPException(status_code=401, detail="Invalid Twitter token")

    email = user_info.get("email")
    
    # Check if user exists
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    if user:
        # User exists, return token
        token = create_access_token({"sub": str(user.id), "email": user.email})
        return {"access_token": token}
    else:
        # Create new user
        new_user = User(
            full_name=user_info.get("full_name", ""),
            email=email,
            password_hash=None,  # No password for OAuth users
            provider="twitter"
        )
        db.add(new_user)
        await db.commit()
        await db.refresh(new_user)

        token = create_access_token({"sub": str(new_user.id), "email": new_user.email})
        return {"access_token": token}


# STEP 1: User sends email → we send OTP
@router.post("/forgot-password", status_code=200)
async def forgot_password(data: ForgotPasswordRequest, db: AsyncSession = Depends(get_db)):
    
    # Find user by email
    result = await db.execute(select(User).where(User.email == data.email))
    user = result.scalar_one_or_none()

    # Security tip: always return same message — don't reveal if email exists
    if not user:
        return {"message": "If this email exists, a code has been sent."}

    # Block OAuth users — they have no password to reset
    if user.provider != "email":
        raise HTTPException(
            status_code=400,
            detail=f"This account uses {user.provider} login. No password to reset."
        )

    # Generate OTP and set expiry (10 minutes from now)
    otp = generate_otp()
    user.otp_code = otp
    user.otp_expires_at = datetime.utcnow() + timedelta(minutes=10)
    user.otp_verified = False

    await db.commit()

    # Send email
    await send_otp_email(user.email, otp)

    return {"message": "If this email exists, a code has been sent."}


# STEP 2: User sends email + OTP to verify
@router.post("/verify-otp", status_code=200)
async def verify_otp(data: VerifyOTPRequest, db: AsyncSession = Depends(get_db)):

    result = await db.execute(select(User).where(User.email == data.email))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if not user.otp_code:
        raise HTTPException(
            status_code=400,
            detail="No OTP requested. Please request a new one."
        )

    if not user.otp_expires_at:
        raise HTTPException(
            status_code=400,
            detail="OTP expiry missing."
        )

    print("Stored OTP:", user.otp_code)
    print("User OTP:", data.otp)
    print("Expiry:", user.otp_expires_at)
    print("Now:", datetime.utcnow())

    # Check expiry
    if datetime.utcnow() > user.otp_expires_at:                         
        raise HTTPException(
            status_code=400,
            detail="OTP has expired. Please request a new one."
        )

    # Check OTP match
    if user.otp_code != data.otp:
        raise HTTPException(
            status_code=400,
            detail="Incorrect OTP code."
        )

    user.otp_verified = True

    await db.commit()

    return {"message": "OTP verified successfully"}

# STEP 3: For Forget password 
@router.post("/reset-password", status_code=200)
async def reset_password(data: ResetPasswordRequest, db: AsyncSession = Depends(get_db)):
    
    result = await db.execute(select(User).where(User.email == data.email))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Must have gone through OTP verification first
    if not user.otp_verified:
        raise HTTPException(status_code=400, detail="OTP not verified. Please verify OTP first.")

    # Double-check OTP is still valid (not expired between step 2 and 3)
    if not user.otp_code or datetime.utcnow() > user.otp_expires_at:
        raise HTTPException(status_code=400, detail="Session expired. Please start over.")

    # Confirm OTP code still matches (security: prevent session hijack)
    if user.otp_code != data.otp:
        raise HTTPException(status_code=400, detail="Invalid OTP.")

    # Check passwords match
    if data.new_password != data.confirm_password:
        raise HTTPException(status_code=400, detail="Passwords do not match.")

    # Check password length
    if len(data.new_password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters.")

    # ✅ All good — update password and clear OTP
    user.password_hash = hash_password(data.new_password)
    user.otp_code = None
    user.otp_expires_at = None
    user.otp_verified = False

    await db.commit()

    return {"message": "Password reset successful. You can now log in."}

@router.post("/logout")
async def logout(current_user: User = Depends(get_current_user)):
    """
    Logout the current user.
    Since JWT is stateless, frontend deletes the token.
    This endpoint just confirms the action.
    """
    return {
        "message": f"Goodbye {current_user.full_name}! Logged out successfully.",
        "instruction": "Please delete the token from your client."
    }
