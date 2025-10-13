"""
Script to create user 'bhenry' with password 'Marchadmin1!'
Run this script to add the user to the database.
"""

import asyncio
from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select
from datetime import datetime

from app.models.auth import User, Profile, UserProfile
from app.utils.database import Base

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Database configuration
DATABASE_URL = "sqlite+aiosqlite:///./data/pos_sim.db"


async def create_user():
    """Create the bhenry user"""
    # Create async engine
    engine = create_async_engine(DATABASE_URL, echo=True)
    
    # Create async session
    async_session = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    
    async with async_session() as session:
        try:
            # Check if user already exists
            result = await session.execute(
                select(User).where(User.username == "bhenry")
            )
            existing_user = result.scalar_one_or_none()
            
            if existing_user:
                print("❌ User 'bhenry' already exists!")
                print(f"   ID: {existing_user.id}")
                print(f"   Email: {existing_user.email}")
                print(f"   Full Name: {existing_user.full_name}")
                print(f"   Is Admin: {existing_user.is_admin}")
                print(f"   Is Active: {existing_user.is_active}")
                return
            
            # Get Administrator profile (assuming it exists and is profile_id = 1)
            result = await session.execute(
                select(Profile).where(Profile.name == "Administrator")
            )
            admin_profile = result.scalar_one_or_none()
            
            if not admin_profile:
                print("⚠️  Administrator profile not found. Creating user without profile.")
                profile_id = None
            else:
                profile_id = admin_profile.id
                print(f"✅ Found Administrator profile (ID: {admin_profile.id})")
            
            # Hash the password
            hashed_password = pwd_context.hash("Marchadmin1!")
            
            # Create new user
            new_user = User(
                username="bhenry",
                email="bhenry@example.com",
                full_name="Brandon Henry",
                hashed_password=hashed_password,
                is_admin=True,  # Making this user an admin
                is_active=True,
                is_locked=False,
                failed_login_attempts=0,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            
            session.add(new_user)
            await session.flush()  # Flush to get the user ID
            
            # If we have a profile, create the user-profile relationship
            if profile_id:
                user_profile = UserProfile(
                    user_id=new_user.id,
                    profile_id=profile_id,
                    is_primary=True
                )
                session.add(user_profile)
            
            # Commit the transaction
            await session.commit()
            
            print("✅ User 'bhenry' created successfully!")
            print(f"   ID: {new_user.id}")
            print(f"   Username: {new_user.username}")
            print(f"   Email: {new_user.email}")
            print(f"   Full Name: {new_user.full_name}")
            print(f"   Password: Marchadmin1!")
            print(f"   Is Admin: {new_user.is_admin}")
            print(f"   Profile: {'Administrator' if profile_id else 'None'}")
            print(f"   Is Active: {new_user.is_active}")
            
        except Exception as e:
            await session.rollback()
            print(f"❌ Error creating user: {e}")
            raise
        finally:
            await engine.dispose()


if __name__ == "__main__":
    print("Creating user 'bhenry'...")
    print("=" * 60)
    asyncio.run(create_user())
    print("=" * 60)
    print("Done!")
