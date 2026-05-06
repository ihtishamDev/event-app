from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserLogin, Token, GoogleLogin, FacebookLogin, TwitterLogin
from app.utils.auth import hash_password, verify_password, create_access_token
from app.utils.oauth import verify_google_token, verify_facebook_token, verify_twitter_token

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
