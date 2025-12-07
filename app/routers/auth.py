"""
Authentication Router
Handles login, logout, and session management
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Response, Request, Form
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from passlib.context import CryptContext
from datetime import datetime, timedelta
from jose import jwt, JWTError

from app.utils.database import get_db
from app.models.auth import User, Profile, UserProfile
from app.utils.settings import settings
import os

router = APIRouter(prefix="/api/auth", tags=["authentication"])
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Configuration
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-this-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 480  # 8 hours


# Schemas
class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    success: bool
    message: str
    user: Optional[dict] = None
    token: Optional[str] = None


class UserResponse(BaseModel):
    id: int
    username: str
    email: Optional[str]
    full_name: Optional[str]
    profile_id: Optional[int]
    profile_name: Optional[str]
    is_admin: bool
    permissions: list[str] = []


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    # Truncate password to 72 bytes to comply with bcrypt limitations
    if isinstance(plain_password, str):
        plain_password = plain_password.encode('utf-8')[:72].decode('utf-8', errors='ignore')
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict) -> str:
    """Create a JWT access token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def decode_token(token: str) -> Optional[dict]:
    """Decode and verify a JWT token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except JWTError:
        return None


@router.get("/dev-mode-status")
async def dev_mode_status():
    """Check if development mode is enabled"""
    return {"dev_mode": settings.dev_mode}


@router.post("/dev-login", response_model=LoginResponse)
async def dev_login(
    response: Response,
    db: AsyncSession = Depends(get_db)
):
    """
    Development mode auto-login - bypasses authentication
    Only works when DEV_MODE is enabled
    """
    if not settings.dev_mode:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Development mode is not enabled"
        )
    
    # Find user by dev_user_email
    result = await db.execute(
        select(User).where(User.email == settings.dev_user_email)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        # Try to find first admin user as fallback
        result = await db.execute(
            select(User).where(User.is_admin == True).limit(1)
        )
        user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Dev user not found: {settings.dev_user_email}"
        )
    
    # Update last login
    user.last_login = datetime.utcnow()
    await db.commit()
    
    # Get user's primary profile
    profile_result = await db.execute(
        select(Profile)
        .join(UserProfile, UserProfile.profile_id == Profile.id)
        .where(UserProfile.user_id == user.id)
        .where(UserProfile.is_primary == True)
    )
    profile = profile_result.scalar_one_or_none()
    
    # Create access token
    token_data = {
        "sub": str(user.id),
        "username": user.username,
        "is_admin": user.is_admin,
        "dev_mode": True
    }
    access_token = create_access_token(token_data)
    
    # Set token in cookie
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        samesite="lax"
    )
    
    return LoginResponse(
        success=True,
        message=f"Dev mode auto-login as {user.username}",
        user={
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name,
            "profile_id": profile.id if profile else None,
            "profile_name": profile.name if profile else None,
            "is_admin": user.is_admin
        },
        token=access_token
    )


@router.post("/login", response_model=LoginResponse)
async def login(
    response: Response,
    username: str = Form(...),
    password: str = Form(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Authenticate user and create session
    """
    # Find user by username
    result = await db.execute(
        select(User).where(User.username == username)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )
    
    # Check if user is locked
    if user.is_locked:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is locked. Please contact an administrator."
        )
    
    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive. Please contact an administrator."
        )
    
    # Verify password (skip in dev mode)
    if settings.dev_mode:
        # In dev mode, accept any password
        pass
    elif not verify_password(password, user.password_hash):
        # Increment failed login attempts
        user.failed_login_attempts += 1
        if user.failed_login_attempts >= 5:
            user.is_locked = True
        await db.commit()
        
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )
    
    # Reset failed login attempts on successful login
    user.failed_login_attempts = 0
    user.last_login = datetime.utcnow()
    await db.commit()
    
    # Get user's primary profile for display (optional - user.is_admin is what matters)
    profile_result = await db.execute(
        select(Profile)
        .join(UserProfile, UserProfile.profile_id == Profile.id)
        .where(UserProfile.user_id == user.id)
        .where(UserProfile.is_primary == True)
    )
    profile = profile_result.scalar_one_or_none()
    
    # Create access token - use user.is_admin directly
    token_data = {
        "sub": str(user.id),
        "username": user.username,
        "is_admin": user.is_admin  # Use the is_admin flag from User model
    }
    access_token = create_access_token(token_data)
    
    # Set token in cookie
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        samesite="lax"
    )
    
    return LoginResponse(
        success=True,
        message="Login successful",
        user={
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name,
            "profile_id": profile.id if profile else None,
            "profile_name": profile.name if profile else None,
            "is_admin": profile.is_admin if profile else False
        },
        token=access_token
    )


@router.post("/logout")
async def logout(response: Response):
    """
    Logout user by clearing session cookie
    """
    response.delete_cookie("access_token")
    return {"success": True, "message": "Logged out successfully"}


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """
    Get current authenticated user information
    """
    # Get token from cookie
    token = request.cookies.get("access_token")
    
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    # Decode token
    payload = decode_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    
    user_id = int(payload.get("sub"))
    
    # Get user from database
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    # Get user's primary profile for display
    profile_result = await db.execute(
        select(Profile)
        .join(UserProfile, UserProfile.profile_id == Profile.id)
        .where(UserProfile.user_id == user.id)
        .where(UserProfile.is_primary == True)
    )
    profile = profile_result.scalar_one_or_none()
    
    # Get user's permissions from their profile
    permissions = []
    if profile:
        from app.models.auth import Permission, ProfilePermission
        perm_result = await db.execute(
            select(Permission.name)
            .join(ProfilePermission, ProfilePermission.permission_id == Permission.id)
            .where(ProfilePermission.profile_id == profile.id)
        )
        permissions = [row[0] for row in perm_result.all()]
    
    return UserResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        profile_id=profile.id if profile else None,
        profile_name=profile.name if profile else None,
        is_admin=user.is_admin,  # Use user.is_admin from User model
        permissions=permissions
    )
