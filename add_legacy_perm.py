"""
Quick script to add legacy_access permission to Administrator profile
"""

import asyncio
from sqlalchemy import select
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.models.auth import Profile, Permission, ProfilePermission

DATABASE_URL = "sqlite+aiosqlite:///./data/pos_sim.db"


async def add_legacy_permission():
    """Add legacy_access permission to Administrator profile"""
    engine = create_async_engine(DATABASE_URL)
    async_session = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    
    async with async_session() as session:
        # Get Administrator profile
        result = await session.execute(
            select(Profile).where(Profile.name == 'Administrator')
        )
        profile = result.scalar_one_or_none()
        
        # Get legacy_access permission
        result = await session.execute(
            select(Permission).where(Permission.name == 'legacy_access')
        )
        permission = result.scalar_one_or_none()
        
        if not profile:
            print("❌ Administrator profile not found!")
            return
        
        if not permission:
            print("❌ legacy_access permission not found!")
            return
        
        # Check if already assigned
        result = await session.execute(
            select(ProfilePermission).where(
                ProfilePermission.profile_id == profile.id,
                ProfilePermission.permission_id == permission.id
            )
        )
        existing = result.scalar_one_or_none()
        
        if existing:
            print("⚠️  legacy_access permission already assigned to Administrator profile")
            return
        
        # Assign permission
        profile_permission = ProfilePermission(
            profile_id=profile.id,
            permission_id=permission.id
        )
        session.add(profile_permission)
        await session.commit()
        
        print("✅ Successfully added legacy_access permission to Administrator profile")


if __name__ == "__main__":
    asyncio.run(add_legacy_permission())
