"""Delete all profiles from the database"""
import asyncio
import sys
from sqlalchemy import text

sys.path.insert(0, ".")

from app.utils.database import AsyncSessionLocal, init_db


async def delete_all_profiles():
    """Delete all profiles from database"""
    await init_db()
    
    async with AsyncSessionLocal() as session:
        # Delete profile permissions first (foreign key constraint)
        result1 = await session.execute(text("DELETE FROM profile_permissions"))
        print(f"Deleted {result1.rowcount} profile permission associations")
        
        # Delete user profile assignments
        result2 = await session.execute(text("DELETE FROM user_profiles"))
        print(f"Deleted {result2.rowcount} user profile assignments")
        
        # Delete profiles
        result3 = await session.execute(text("DELETE FROM profiles"))
        print(f"Deleted {result3.rowcount} profiles")
        
        await session.commit()
        print("✅ All profiles deleted successfully")


if __name__ == "__main__":
    asyncio.run(delete_all_profiles())
