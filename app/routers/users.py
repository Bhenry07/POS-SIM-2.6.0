"""
User Management API Router
CRUD operations for users, profiles, and permissions
"""

import re
from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy import select, func, delete, desc
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, EmailStr, validator
from passlib.context import CryptContext

from app.utils.database import get_db
from app.models.auth import User, Profile, Permission, UserPermission, UserProfile, ProfilePermission, AuditLog
from app.routers.auth import decode_token

router = APIRouter(prefix="/api/users", tags=["users"])
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# Schemas
class UserBase(BaseModel):
    username: str
    email: str | None = None
    full_name: str | None = None
    profile_id: int  # Changed from role_id to profile_id
    is_active: bool = True
    is_locked: bool = False


class UserCreate(UserBase):
    password: str


class UserUpdate(UserBase):
    password: str | None = None  # Optional password for updates


class UserResponse(BaseModel):
    id: int
    username: str
    email: str | None = None
    full_name: str | None = None
    profile_id: int  # Changed from role_id to profile_id
    is_active: bool
    is_locked: bool
    failed_login_attempts: int
    profile_name: str | None = None  # Changed from role_name to profile_name
    
    class Config:
        from_attributes = True


class ProfileResponse(BaseModel):
    id: int
    name: str
    description: str | None = None
    permission_count: int = 0
    is_admin: bool = False
    
    class Config:
        from_attributes = True


class PermissionResponse(BaseModel):
    id: int
    name: str
    category: str
    description: str | None = None
    
    class Config:
        from_attributes = True


# New schemas for user profile endpoints
class UserProfileResponse(BaseModel):
    """User profile information response"""
    id: int
    username: str
    email: Optional[str]
    full_name: Optional[str]
    profile_id: Optional[int]
    profile_name: Optional[str]
    is_admin: bool
    is_active: bool
    is_locked: bool
    created_at: datetime
    last_login: Optional[datetime]
    last_password_change: Optional[datetime]


class UpdateProfileRequest(BaseModel):
    """Request to update user profile"""
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    
    @validator('full_name')
    def validate_full_name(cls, v):
        if v is not None and len(v.strip()) == 0:
            raise ValueError('Full name cannot be empty')
        return v.strip() if v else None


class ChangePasswordRequest(BaseModel):
    """Request to change user password"""
    current_password: str
    new_password: str
    confirm_password: str
    
    @validator('confirm_password')
    def passwords_match(cls, v, values):
        if 'new_password' in values and v != values['new_password']:
            raise ValueError('Passwords do not match')
        return v


class ActivityItem(BaseModel):
    """Single activity log item"""
    id: int
    action: str
    resource_type: Optional[str]
    resource_id: Optional[str]
    timestamp: datetime
    status: str
    ip_address: Optional[str]


class ActivityResponse(BaseModel):
    """User activity history response"""
    activity: list[ActivityItem]


def hash_password(password: str) -> str:
    """Hash a password, truncating to 72 bytes to comply with bcrypt limitations"""
    # Truncate password to 72 bytes to comply with bcrypt limitations
    if isinstance(password, str):
        password = password.encode('utf-8')[:72].decode('utf-8', errors='ignore')
    return pwd_context.hash(password)


def get_current_user_id(request: Request) -> int:
    """
    Extract and validate current user ID from JWT token
    Raises HTTPException if not authenticated
    """
    token = request.cookies.get("access_token")
    
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    payload = decode_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    
    return int(payload.get("sub"))


def validate_password_strength(password: str) -> tuple[bool, list[str]]:
    """
    Validate password meets strength requirements
    Returns: (is_valid, list_of_errors)
    
    Requirements:
    - At least 8 characters
    - At least one uppercase letter
    - At least one lowercase letter
    - At least one number
    - At least one special character
    """
    errors = []
    
    if len(password) < 8:
        errors.append("Password must be at least 8 characters")
    
    if not re.search(r'[A-Z]', password):
        errors.append("Password must contain at least one uppercase letter")
    
    if not re.search(r'[a-z]', password):
        errors.append("Password must contain at least one lowercase letter")
    
    if not re.search(r'\d', password):
        errors.append("Password must contain at least one number")
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>_\-+=\[\]\\;/`~]', password):
        errors.append("Password must contain at least one special character")
    
    return (len(errors) == 0, errors)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)


@router.get("/", response_model=List[UserResponse])
async def list_users(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(User).options(selectinload(User.profiles)).offset(skip).limit(limit)
    )
    users = result.scalars().all()
    
    user_responses = []
    for user in users:
        # Get primary profile (first one, or could use a specific flag)
        primary_profile = None
        profile_name = None
        profile_id = None
        
        if user.profiles:
            # Get profile from user_profiles relationship
            result = await db.execute(
                select(UserProfile).where(UserProfile.user_id == user.id).limit(1)
            )
            user_profile = result.scalar_one_or_none()
            
            if user_profile:
                result = await db.execute(
                    select(Profile).where(Profile.id == user_profile.profile_id)
                )
                primary_profile = result.scalar_one_or_none()
                
                if primary_profile:
                    profile_name = primary_profile.name
                    profile_id = primary_profile.id
        
        user_responses.append(UserResponse(
            id=user.id,
            username=user.username,
            email=user.email,
            full_name=user.full_name,
            profile_id=profile_id or 0,  # Default to 0 if no profile
            is_active=user.is_active,
            is_locked=user.is_locked,
            failed_login_attempts=user.failed_login_attempts,
            profile_name=profile_name
        ))
    
    return user_responses


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(User).where(User.id == user_id).options(selectinload(User.profiles))
    )
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User {user_id} not found")
    
    # Get primary profile
    profile_name = None
    profile_id = None
    
    result = await db.execute(
        select(UserProfile).where(UserProfile.user_id == user.id).limit(1)
    )
    user_profile = result.scalar_one_or_none()
    
    if user_profile:
        result = await db.execute(
            select(Profile).where(Profile.id == user_profile.profile_id)
        )
        primary_profile = result.scalar_one_or_none()
        
        if primary_profile:
            profile_name = primary_profile.name
            profile_id = primary_profile.id
    
    return UserResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        profile_id=profile_id or 0,
        is_active=user.is_active,
        is_locked=user.is_locked,
        failed_login_attempts=user.failed_login_attempts,
        profile_name=profile_name
    )


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    # Check if username exists
    result = await db.execute(select(User).where(User.username == user_data.username))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username exists")
    
    # Get profile
    result = await db.execute(select(Profile).where(Profile.id == user_data.profile_id))
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found")
    
    # Create user with profile-based system
    new_user = User(
        username=user_data.username,
        email=user_data.email,
        full_name=user_data.full_name,
        password_hash=hash_password(user_data.password),
        is_admin=profile.is_admin,  # Set admin status based on profile
        is_active=user_data.is_active
    )
    
    db.add(new_user)
    await db.flush()  # Get the user ID
    
    # Link user to profile
    user_profile = UserProfile(
        user_id=new_user.id,
        profile_id=profile.id,
        is_primary=True
    )
    db.add(user_profile)
    
    await db.commit()
    await db.refresh(new_user)
    
    return UserResponse(
        id=new_user.id,
        username=new_user.username,
        email=new_user.email,
        full_name=new_user.full_name,
        profile_id=profile.id,
        is_active=new_user.is_active,
        is_locked=new_user.is_locked,
        failed_login_attempts=new_user.failed_login_attempts,
        profile_name=profile.name
    )


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update an existing user and their profile assignment."""
    
    # Fetch the existing user
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail=f"User with id {user_id} not found")
    
    # Validate that the profile exists
    profile_result = await db.execute(select(Profile).where(Profile.id == user_data.profile_id))
    profile = profile_result.scalar_one_or_none()
    
    if not profile:
        raise HTTPException(status_code=400, detail=f"Profile with id {user_data.profile_id} not found")
    
    # Update user fields
    user.username = user_data.username
    user.email = user_data.email
    user.full_name = user_data.full_name
    user.is_active = user_data.is_active
    user.is_locked = user_data.is_locked
    
    # Update password if provided
    if user_data.password:
        user.password_hash = hash_password(user_data.password)
    
    # Update profile assignment via user_profiles junction table
    # First, remove existing profile assignments
    await db.execute(delete(UserProfile).where(UserProfile.user_id == user_id))
    
    # Create new profile assignment
    user_profile = UserProfile(
        user_id=user_id,
        profile_id=user_data.profile_id,
        is_primary=True
    )
    db.add(user_profile)
    
    # Commit changes
    await db.commit()
    await db.refresh(user)
    
    return UserResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        profile_id=profile.id,
        is_active=user.is_active,
        is_locked=user.is_locked,
        failed_login_attempts=user.failed_login_attempts,
        profile_name=profile.name
    )


@router.get("/profiles/", response_model=List[ProfileResponse])
async def list_profiles(db: AsyncSession = Depends(get_db)):
    """List all available profiles"""
    result = await db.execute(select(Profile))
    profiles = result.scalars().all()
    profile_responses = []
    
    for profile in profiles:
        # Count permissions for this profile
        perm_count_result = await db.execute(
            select(func.count(ProfilePermission.id)).where(ProfilePermission.profile_id == profile.id)
        )
        profile_responses.append(ProfileResponse(
            id=profile.id,
            name=profile.name,
            description=profile.description,
            permission_count=perm_count_result.scalar(),
            is_admin=profile.is_admin
        ))
    
    return profile_responses


# Keep /roles/ endpoint for backward compatibility (maps to profiles)
@router.get("/roles/", response_model=List[ProfileResponse])
async def list_roles(db: AsyncSession = Depends(get_db)):
    """Legacy endpoint - redirects to profiles"""
    return await list_profiles(db)


@router.get("/permissions/", response_model=List[PermissionResponse])
async def list_permissions(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Permission).order_by(Permission.category, Permission.name))
    permissions = result.scalars().all()
    return [
        PermissionResponse(
            id=perm.id,
            name=perm.name,
            category=perm.category,
            description=perm.description
        )
        for perm in permissions
    ]


# ============================================================================
# User Profile Endpoints (for logged-in user to manage their own profile)
# ============================================================================

@router.get("/me/profile", response_model=UserProfileResponse)
async def get_user_profile(
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """
    Get current authenticated user's profile information
    
    Returns:
        UserProfileResponse: Complete user profile data
        
    Raises:
        401: If not authenticated or user not found
    """
    user_id = get_current_user_id(request)
    
    # Get user from database
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    # Get user's primary profile
    profile_result = await db.execute(
        select(Profile)
        .join(UserProfile, UserProfile.profile_id == Profile.id)
        .where(UserProfile.user_id == user.id)
        .where(UserProfile.is_primary == True)
    )
    profile = profile_result.scalar_one_or_none()
    
    return UserProfileResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        profile_id=profile.id if profile else None,
        profile_name=profile.name if profile else None,
        is_admin=user.is_admin,
        is_active=user.is_active,
        is_locked=user.is_locked,
        created_at=user.created_at,
        last_login=user.last_login,
        last_password_change=user.last_password_change
    )


@router.put("/me/profile")
async def update_user_profile(
    request: Request,
    profile_data: UpdateProfileRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Update current user's profile (email and full_name)
    
    Args:
        profile_data: Updated profile information
        
    Returns:
        JSON response with success status and updated user data
        
    Raises:
        400: If email format is invalid
        409: If email already exists
        401: If not authenticated
    """
    user_id = get_current_user_id(request)
    
    # Get user from database
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    # Check if email is being changed and if it already exists
    if profile_data.email and profile_data.email != user.email:
        email_check = await db.execute(
            select(User).where(User.email == profile_data.email)
        )
        if email_check.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email address already in use"
            )
        user.email = profile_data.email
    
    # Update full name if provided
    if profile_data.full_name is not None:
        user.full_name = profile_data.full_name
    
    # Update timestamp
    user.updated_at = datetime.utcnow()
    
    # Commit changes
    await db.commit()
    await db.refresh(user)
    
    # Get profile for response
    profile_result = await db.execute(
        select(Profile)
        .join(UserProfile, UserProfile.profile_id == Profile.id)
        .where(UserProfile.user_id == user.id)
        .where(UserProfile.is_primary == True)
    )
    profile = profile_result.scalar_one_or_none()
    
    return {
        "success": True,
        "message": "Profile updated successfully",
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name,
            "profile_id": profile.id if profile else None,
            "profile_name": profile.name if profile else None,
            "is_admin": user.is_admin
        }
    }


@router.put("/me/password")
async def change_password(
    request: Request,
    password_data: ChangePasswordRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Change current user's password
    
    Args:
        password_data: Current password and new password
        
    Returns:
        JSON response with success status
        
    Raises:
        400: If passwords don't match or don't meet requirements
        401: If current password is incorrect or not authenticated
    """
    user_id = get_current_user_id(request)
    
    # Get user from database
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    # Verify current password
    if not verify_password(password_data.current_password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Current password is incorrect"
        )
    
    # Validate new password strength
    is_valid, errors = validate_password_strength(password_data.new_password)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"message": "Password does not meet requirements", "errors": errors}
        )
    
    # Check if new password is same as current
    if verify_password(password_data.new_password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be different from current password"
        )
    
    # Update password
    user.password_hash = hash_password(password_data.new_password)
    user.last_password_change = datetime.utcnow()
    user.updated_at = datetime.utcnow()
    
    # Commit changes
    await db.commit()
    
    return {
        "success": True,
        "message": "Password changed successfully"
    }


@router.get("/me/activity", response_model=ActivityResponse)
async def get_user_activity(
    request: Request,
    limit: int = 10,
    db: AsyncSession = Depends(get_db)
):
    """
    Get current user's recent activity from audit logs
    
    Args:
        limit: Maximum number of activities to return (default: 10, max: 50)
        
    Returns:
        ActivityResponse: List of recent activity items
        
    Raises:
        401: If not authenticated
    """
    user_id = get_current_user_id(request)
    
    # Validate limit
    if limit < 1:
        limit = 10
    if limit > 50:
        limit = 50
    
    # Query audit logs for this user
    result = await db.execute(
        select(AuditLog)
        .where(AuditLog.user_id == user_id)
        .order_by(desc(AuditLog.timestamp))
        .limit(limit)
    )
    logs = result.scalars().all()
    
    # Format activity items
    activity = [
        ActivityItem(
            id=log.id,
            action=log.action,
            resource_type=log.resource_type,
            resource_id=log.resource_id,
            timestamp=log.timestamp,
            status=log.status,
            ip_address=log.ip_address
        )
        for log in logs
    ]
    
    return ActivityResponse(activity=activity)
