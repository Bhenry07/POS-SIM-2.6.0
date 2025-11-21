"""
Authentication Utilities and Dependencies
Helper functions for authentication and permission checking
"""

from typing import Optional, List
from fastapi import Depends, HTTPException, status, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from jose import jwt, JWTError

from app.utils.database import get_db
from app.models.auth import User, Profile, UserProfile, ProfilePermission, Permission
from app.utils.settings import settings
import os


# Get SECRET_KEY from environment with fallback for development
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-this-in-production")
ALGORITHM = "HS256"


def decode_token(token: str) -> Optional[dict]:
    """Decode and verify a JWT token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except JWTError:
        return None


async def get_current_user(
    request: Request,
    db: AsyncSession = Depends(get_db)
) -> User:
    """
    Dependency to get the current authenticated user
    Raises HTTP 401 if not authenticated
    Dev mode bypass: If dev_mode is enabled, returns a mock admin user
    """
    # Dev mode bypass - return mock admin user
    if settings.dev_mode:
        # Create a mock user object for dev mode
        mock_user = User(
            id=999999,
            username="dev_admin",
            email="dev@localhost",
            is_active=True,
            is_locked=False,
            is_admin=True
        )
        return mock_user
    
    # Get token from cookie
    token = request.cookies.get("access_token")
    
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    # Decode token
    payload = decode_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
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
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    
    if user.is_locked:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is locked"
        )
    
    return user


async def get_user_permissions(
    user_id: int,
    db: AsyncSession
) -> List[str]:
    """
    Get all permission names for a user based on their profile
    Returns list of permission names (e.g., ['view_users', 'edit_catalog'])
    Dev mode: Returns all permissions
    """
    # Dev mode bypass - grant all permissions
    if settings.dev_mode or user_id == 999999:  # 999999 is dev_admin mock ID
        all_perms_result = await db.execute(select(Permission.name))
        return [perm for perm in all_perms_result.scalars().all()]
    
    # Check if user is admin
    profile_result = await db.execute(
        select(Profile)
        .join(UserProfile, UserProfile.profile_id == Profile.id)
        .where(UserProfile.user_id == user_id)
        .where(UserProfile.is_primary == True)
    )
    profile = profile_result.scalar_one_or_none()
    
    # Admins have all permissions
    if profile and profile.is_admin:
        all_perms_result = await db.execute(select(Permission.name))
        return [perm for perm in all_perms_result.scalars().all()]
    
    # Get profile permissions
    if not profile:
        return []
    
    perms_result = await db.execute(
        select(Permission.name)
        .join(ProfilePermission, ProfilePermission.permission_id == Permission.id)
        .where(ProfilePermission.profile_id == profile.id)
    )
    
    return [perm for perm in perms_result.scalars().all()]


async def check_permission(
    permission_name: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> bool:
    """
    Check if the current user has a specific permission
    Raises HTTP 403 if permission is denied
    """
    permissions = await get_user_permissions(user.id, db)
    
    if permission_name not in permissions:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Permission denied: {permission_name} required"
        )
    
    return True


class PermissionChecker:
    """
    Dependency class to check for specific permissions
    Usage: Depends(PermissionChecker("view_users"))
    """
    def __init__(self, required_permission: str):
        self.required_permission = required_permission
    
    async def __call__(
        self,
        user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db)
    ):
        # Dev mode bypass - always allow
        if settings.dev_mode or user.id == 999999:
            return user
        
        permissions = await get_user_permissions(user.id, db)
        
        if self.required_permission not in permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: {self.required_permission} required"
            )
        
        return user


async def get_optional_current_user(
    request: Request,
    db: AsyncSession = Depends(get_db)
) -> Optional[User]:
    """
    Get current user if authenticated, None otherwise
    Does not raise exceptions - useful for optional auth
    """
    try:
        return await get_current_user(request, db)
    except HTTPException:
        return None
