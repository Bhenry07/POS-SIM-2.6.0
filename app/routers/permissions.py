"""
Permissions API Router
Provides endpoints for managing and retrieving permissions
"""

from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional

from app.utils.database import get_db
from app.models.auth import Permission

router = APIRouter(prefix="/api", tags=["permissions"])


# ==================== Pydantic Schemas ====================

class PermissionInfo(BaseModel):
    id: int
    name: str
    category: str
    description: Optional[str] = None
    
    class Config:
        from_attributes = True


# ==================== Endpoints ====================

@router.get("/permissions", response_model=List[PermissionInfo])
async def get_all_permissions(
    db: AsyncSession = Depends(get_db)
):
    """
    Get all available permissions in the system.
    Used by frontend for permission selection UI.
    """
    result = await db.execute(
        select(Permission).order_by(Permission.category, Permission.name)
    )
    permissions = result.scalars().all()
    
    return [PermissionInfo.from_orm(perm) for perm in permissions]