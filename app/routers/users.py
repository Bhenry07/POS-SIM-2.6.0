"""
User Management API Router
CRUD operations for users, profiles, and permissions
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, func, delete
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, EmailStr
from passlib.context import CryptContext

from app.utils.database import get_db
from app.models.auth import User, Profile, Permission, UserPermission, UserProfile, ProfilePermission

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


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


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
