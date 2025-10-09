"""
User Management API Router
CRUD operations for users, roles, and permissions
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, EmailStr
from passlib.context import CryptContext

from app.utils.database import get_db
from app.models.auth import User, Role, Permission, UserPermission, RolePermission

router = APIRouter(prefix="/api/users", tags=["users"])
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# Schemas
class UserBase(BaseModel):
    username: str
    email: str | None = None
    full_name: str | None = None
    role_id: int
    is_active: bool = True


class UserCreate(UserBase):
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: str | None = None
    full_name: str | None = None
    role_id: int
    is_active: bool
    is_locked: bool
    failed_login_attempts: int
    role_name: str | None = None
    
    class Config:
        from_attributes = True


class RoleResponse(BaseModel):
    id: int
    name: str
    description: str | None = None
    permission_count: int = 0
    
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
        select(User).options(selectinload(User.role)).offset(skip).limit(limit)
    )
    users = result.scalars().all()
    return [
        UserResponse(
            id=user.id,
            username=user.username,
            email=user.email,
            full_name=user.full_name,
            role_id=user.role_id,
            is_active=user.is_active,
            is_locked=user.is_locked,
            failed_login_attempts=user.failed_login_attempts,
            role_name=user.role.name if user.role else None
        )
        for user in users
    ]


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(User).where(User.id == user_id).options(selectinload(User.role))
    )
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User {user_id} not found")
    
    return UserResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        role_id=user.role_id,
        is_active=user.is_active,
        is_locked=user.is_locked,
        failed_login_attempts=user.failed_login_attempts,
        role_name=user.role.name if user.role else None
    )


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    # Check if username exists
    result = await db.execute(select(User).where(User.username == user_data.username))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username exists")
    
    # Get role
    result = await db.execute(select(Role).where(Role.id == user_data.role_id))
    role = result.scalar_one_or_none()
    if not role:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")
    
    # Create user
    new_user = User(
        username=user_data.username,
        email=user_data.email,
        full_name=user_data.full_name,
        password_hash=hash_password(user_data.password),
        role_id=user_data.role_id,
        is_active=user_data.is_active
    )
    
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    
    return UserResponse(
        id=new_user.id,
        username=new_user.username,
        email=new_user.email,
        full_name=new_user.full_name,
        role_id=new_user.role_id,
        is_active=new_user.is_active,
        is_locked=new_user.is_locked,
        failed_login_attempts=new_user.failed_login_attempts,
        role_name=role.name
    )


@router.get("/roles/", response_model=List[RoleResponse])
async def list_roles(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Role))
    roles = result.scalars().all()
    role_responses = []
    
    for role in roles:
        perm_count_result = await db.execute(
            select(func.count(RolePermission.id)).where(RolePermission.role_id == role.id)
        )
        role_responses.append(RoleResponse(
            id=role.id,
            name=role.name,
            description=role.description,
            permission_count=perm_count_result.scalar()
        ))
    
    return role_responses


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
