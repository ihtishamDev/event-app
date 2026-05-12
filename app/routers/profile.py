import os
import uuid
from pathlib import Path
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession
from PIL import Image

from app.database import get_db
from app.models import User
from app.utils.auth import get_current_user

router = APIRouter(prefix="/profile", tags=["Profile"])

UPLOAD_DIR = Path("uploads/avatars")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


# 1️⃣ GET /profile/me  →  fetch user info
@router.get("/me")
async def get_my_profile(
    request: Request,
    current_user: User = Depends(get_current_user)
):
    
    # Build full URL for avatar
    avatar_full_url = None
    if current_user.avatar_url:
        avatar_full_url = f"{request.base_url}{current_user.avatar_url}"

    return {
        "id": current_user.id,
        "full_name": current_user.full_name,
        "email": current_user.email,
        # "phone": current_user.phone,
        "avatar_url": avatar_full_url,
    }


# ============================================
# 2️⃣ POST /profile/upload-avatar  →  upload pic
# ============================================
@router.post("/upload-avatar")
async def upload_avatar(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Upload or replace the user's profile picture."""

    # ----- Validate file extension -----
    ext = file.filename.split(".")[-1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    # ----- Validate file size -----
    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="File too large. Max 5MB allowed."
        )

    # ----- Delete old avatar if exists -----
    if current_user.avatar_url:
        old_path = Path(current_user.avatar_url)
        if old_path.exists():
            old_path.unlink()

    # ----- Generate unique filename -----
    unique_name = f"user_{current_user.id}_{uuid.uuid4().hex[:8]}.{ext}"
    file_path = UPLOAD_DIR / unique_name

    # ----- Save & resize image -----
    with open(file_path, "wb") as f:
        f.write(contents)

    # Resize to 400x400 (optional but recommended)
    try:
        img = Image.open(file_path)
        img.thumbnail((400, 400))
        img.save(file_path)
    except Exception:
        pass  # if resize fails, keep original

    # ----- Save URL in DB -----
    relative_url = f"uploads/avatars/{unique_name}"
    current_user.avatar_url = relative_url
    await db.commit()
    await db.refresh(current_user)

    return {
        "message": "Avatar uploaded successfully",
        "avatar_url": relative_url,
    }


# ============================================
# 3️⃣ DELETE /profile/avatar  →  remove pic (optional)
# ============================================
@router.delete("/avatar")
async def delete_avatar(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Remove user's profile picture."""
    if not current_user.avatar_url:
        raise HTTPException(status_code=404, detail="No avatar to delete")

    old_path = Path(current_user.avatar_url)
    if old_path.exists():
        old_path.unlink()

    current_user.avatar_url = None
    await db.commit()
    return {"message": "Avatar removed"}