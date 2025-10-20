"""
Profile Management API Router
CRUD operations for permission profiles/templates
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from app.utils.database import get_db
from app.models.auth import Profile, Permission, ProfilePermission, UserProfile

router = APIRouter(prefix="/api/profiles", tags=["profiles"])


# ==================== Pydantic Schemas ====================

class PermissionInfo(BaseModel):
    id: int
    name: str
    category: str
    description: Optional[str] = None
    
    class Config:
        from_attributes = True


class ProfileBase(BaseModel):
    name: str
    description: Optional[str] = None


class ProfileCreate(ProfileBase):
    is_admin: bool = False
    permission_ids: List[int] = []


class ProfileUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    permission_ids: Optional[List[int]] = None


class ProfileResponse(ProfileBase):
    id: int
    is_system: bool
    is_admin: bool
    permission_count: int = 0
    user_count: int = 0
    
    class Config:
        from_attributes = True


class ProfileDetailResponse(ProfileResponse):
    permissions: List[PermissionInfo] = []


# ==================== Profile CRUD Endpoints ====================

@router.get("/", response_model=List[ProfileResponse])
async def list_profiles(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """Get list of all profiles with permission and user counts"""
    result = await db.execute(
        select(Profile).offset(skip).limit(limit)
    )
    profiles = result.scalars().all()
    
    profile_responses = []
    for profile in profiles:
        # Count permissions
        result = await db.execute(
            select(func.count(ProfilePermission.id))
            .where(ProfilePermission.profile_id == profile.id)
        )
        perm_count = result.scalar()
        
        # Count users
        result = await db.execute(
            select(func.count(UserProfile.id))
            .where(UserProfile.profile_id == profile.id)
        )
        user_count = result.scalar()
        
        profile_responses.append(ProfileResponse(
            id=profile.id,
            name=profile.name,
            description=profile.description,
            is_system=profile.is_system,
            is_admin=profile.is_admin,
            permission_count=perm_count,
            user_count=user_count
        ))
    
    return profile_responses


@router.get("/{profile_id}", response_model=ProfileDetailResponse)
async def get_profile(profile_id: int, db: AsyncSession = Depends(get_db)):
    """Get a specific profile with all its permissions"""
    result = await db.execute(
        select(Profile).where(Profile.id == profile_id)
    )
    profile = result.scalar_one_or_none()
    
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Profile with id {profile_id} not found"
        )
    
    # Get permissions for this profile
    result = await db.execute(
        select(Permission)
        .join(ProfilePermission)
        .where(ProfilePermission.profile_id == profile_id)
        .order_by(Permission.category, Permission.name)
    )
    permissions = result.scalars().all()
    
    # Count users
    result = await db.execute(
        select(func.count(UserProfile.id))
        .where(UserProfile.profile_id == profile.id)
    )
    user_count = result.scalar()
    
    return ProfileDetailResponse(
        id=profile.id,
        name=profile.name,
        description=profile.description,
        is_system=profile.is_system,
        is_admin=profile.is_admin,
        permission_count=len(permissions),
        user_count=user_count,
        permissions=[PermissionInfo.from_orm(perm) for perm in permissions]
    )


@router.post("/", response_model=ProfileResponse, status_code=status.HTTP_201_CREATED)
async def create_profile(
    profile_data: ProfileCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new profile"""
    # Check if name already exists
    result = await db.execute(
        select(Profile).where(Profile.name == profile_data.name)
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Profile name already exists"
        )
    
    # Create profile
    new_profile = Profile(
        name=profile_data.name,
        description=profile_data.description,
        is_system=False,  # User-created profiles are not system profiles
        is_admin=profile_data.is_admin
    )
    
    db.add(new_profile)
    await db.flush()  # Get the profile ID
    
    # Assign permissions
    for perm_id in profile_data.permission_ids:
        # Verify permission exists
        result = await db.execute(
            select(Permission).where(Permission.id == perm_id)
        )
        if not result.scalar_one_or_none():
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Permission with id {perm_id} not found"
            )
        
        profile_perm = ProfilePermission(
            profile_id=new_profile.id,
            permission_id=perm_id
        )
        db.add(profile_perm)
    
    await db.commit()
    await db.refresh(new_profile)
    
    return ProfileResponse(
        id=new_profile.id,
        name=new_profile.name,
        description=new_profile.description,
        is_system=new_profile.is_system,
        is_admin=new_profile.is_admin,
        permission_count=len(profile_data.permission_ids),
        user_count=0
    )


@router.put("/{profile_id}", response_model=ProfileResponse)
async def update_profile(
    profile_id: int,
    profile_data: ProfileUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update an existing profile"""
    # Get profile
    result = await db.execute(
        select(Profile).where(Profile.id == profile_id)
    )
    profile = result.scalar_one_or_none()
    
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Profile with id {profile_id} not found"
        )
    
    # Can't modify system profiles (except permissions)
    if profile.is_system and (profile_data.name is not None or profile_data.description is not None):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot modify system profile name or description. Only permissions can be updated."
        )
    
    # Update fields
    if profile_data.name is not None:
        # Check if new name already exists
        result = await db.execute(
            select(Profile).where(Profile.name == profile_data.name, Profile.id != profile_id)
        )
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Profile name already exists"
            )
        profile.name = profile_data.name
    
    if profile_data.description is not None:
        profile.description = profile_data.description
    
    # Update permissions if provided
    if profile_data.permission_ids is not None:
        # Delete existing permissions
        await db.execute(
            ProfilePermission.__table__.delete().where(
                ProfilePermission.profile_id == profile_id
            )
        )
        
        # Add new permissions
        for perm_id in profile_data.permission_ids:
            # Verify permission exists
            result = await db.execute(
                select(Permission).where(Permission.id == perm_id)
            )
            if not result.scalar_one_or_none():
                await db.rollback()
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Permission with id {perm_id} not found"
                )
            
            profile_perm = ProfilePermission(
                profile_id=profile.id,
                permission_id=perm_id
            )
            db.add(profile_perm)
    
    await db.commit()
    await db.refresh(profile)
    
    # Count permissions and users
    result = await db.execute(
        select(func.count(ProfilePermission.id))
        .where(ProfilePermission.profile_id == profile.id)
    )
    perm_count = result.scalar()
    
    result = await db.execute(
        select(func.count(UserProfile.id))
        .where(UserProfile.profile_id == profile.id)
    )
    user_count = result.scalar()
    
    return ProfileResponse(
        id=profile.id,
        name=profile.name,
        description=profile.description,
        is_system=profile.is_system,
        permission_count=perm_count,
        user_count=user_count
    )


@router.delete("/{profile_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_profile(profile_id: int, db: AsyncSession = Depends(get_db)):
    """Delete a profile"""
    # Get profile
    result = await db.execute(
        select(Profile).where(Profile.id == profile_id)
    )
    profile = result.scalar_one_or_none()
    
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Profile with id {profile_id} not found"
        )
    
    # Can't delete system profiles
    if profile.is_system:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot delete system profiles"
        )
    
    # Can't delete administrator profiles - safeguard
    if profile.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator profiles cannot be removed"
        )
    
    # Check if profile is assigned to any users
    result = await db.execute(
        select(func.count(UserProfile.id))
        .where(UserProfile.profile_id == profile_id)
    )
    user_count = result.scalar()
    
    if user_count > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot delete profile: it is assigned to {user_count} user(s). Remove profile from users first."
        )
    
    await db.delete(profile)
    await db.commit()


@router.post("/{profile_id}/clone", response_model=ProfileResponse)
async def clone_profile(
    profile_id: int,
    new_name: str,
    db: AsyncSession = Depends(get_db)
):
    """Clone an existing profile with a new name"""
    # Get source profile with permissions
    result = await db.execute(
        select(Profile).where(Profile.id == profile_id)
    )
    source_profile = result.scalar_one_or_none()
    
    if not source_profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Profile with id {profile_id} not found"
        )
    
    # Check if new name already exists
    result = await db.execute(
        select(Profile).where(Profile.name == new_name)
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Profile name already exists"
        )
    
    # Get source permissions
    result = await db.execute(
        select(ProfilePermission.permission_id)
        .where(ProfilePermission.profile_id == profile_id)
    )
    permission_ids = [row[0] for row in result.all()]
    
    # Create new profile
    new_profile = Profile(
        name=new_name,
        description=f"Cloned from: {source_profile.name}",
        is_system=False
    )
    
    db.add(new_profile)
    await db.flush()
    
    # Copy permissions
    for perm_id in permission_ids:
        profile_perm = ProfilePermission(
            profile_id=new_profile.id,
            permission_id=perm_id
        )
        db.add(profile_perm)
    
    await db.commit()
    await db.refresh(new_profile)
    
    return ProfileResponse(
        id=new_profile.id,
        name=new_profile.name,
        description=new_profile.description,
        is_system=new_profile.is_system,
        permission_count=len(permission_ids),
        user_count=0
    )


# ==================== Permission Management ====================

@router.get("/{profile_id}/permissions", response_model=List[PermissionInfo])
async def get_profile_permissions(profile_id: int, db: AsyncSession = Depends(get_db)):
    """Get all permissions for a profile"""
    # Verify profile exists
    result = await db.execute(
        select(Profile).where(Profile.id == profile_id)
    )
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Profile with id {profile_id} not found"
        )
    
    # Get permissions
    result = await db.execute(
        select(Permission)
        .join(ProfilePermission)
        .where(ProfilePermission.profile_id == profile_id)
        .order_by(Permission.category, Permission.name)
    )
    permissions = result.scalars().all()
    
    return [PermissionInfo.from_orm(perm) for perm in permissions]
