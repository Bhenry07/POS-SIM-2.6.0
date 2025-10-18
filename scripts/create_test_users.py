"""
Create test users for permission system testing

Creates two test users:
1. admin_test - Administrator Profile (full access)
2. user_test - Standard User Profile (read-only)

Run after seed_profiles.py to ensure profiles exist
"""

import asyncio
import sys
from sqlalchemy import select
from passlib.context import CryptContext

sys.path.insert(0, ".")

from app.utils.database import AsyncSessionLocal
from app.models.auth import User, Profile, UserProfile

# Initialize password context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


TEST_USERS = [
    {
        "username": "admin_test",
        "email": "admin@test.local",
        "full_name": "Test Administrator",
        "password": "Admin123!",
        "profile_name": "Administrator Profile",
        "is_admin": True
    },
    {
        "username": "user_test",
        "email": "user@test.local",
        "full_name": "Test Standard User",
        "password": "User123!",
        "profile_name": "Standard User Profile",
        "is_admin": False
    }
]


async def create_test_users():
    """Create test users with assigned profiles"""
    
    async with AsyncSessionLocal() as session:
        print("\n🔐 Creating Test Users for Permission System\n")
        print("=" * 60)
        
        for user_data in TEST_USERS:
            # Check if user already exists
            result = await session.execute(
                select(User).where(User.username == user_data["username"])
            )
            existing_user = result.scalar_one_or_none()
            
            if existing_user:
                print(f"\n⚠️  User '{user_data['username']}' already exists - skipping")
                continue
            
            # Find the profile
            result = await session.execute(
                select(Profile).where(Profile.name == user_data["profile_name"])
            )
            profile = result.scalar_one_or_none()
            
            if not profile:
                print(f"\n❌ Profile '{user_data['profile_name']}' not found!")
                print(f"   Run: python scripts/seed_profiles.py")
                continue
            
            # Create user
            new_user = User(
                username=user_data["username"],
                email=user_data["email"],
                full_name=user_data["full_name"],
                password_hash=pwd_context.hash(user_data["password"]),
                is_active=True,
                is_admin=user_data["is_admin"]
            )
            
            session.add(new_user)
            await session.flush()  # Get the user ID
            
            # Assign profile to user
            user_profile = UserProfile(
                user_id=new_user.id,
                profile_id=profile.id
            )
            session.add(user_profile)
            
            await session.commit()
            
            print(f"\n✅ Created User: {user_data['username']}")
            print(f"   Email: {user_data['email']}")
            print(f"   Password: {user_data['password']}")
            print(f"   Profile: {user_data['profile_name']}")
            print(f"   Admin: {user_data['is_admin']}")
        
        print("\n" + "=" * 60)
        print("\n✅ Test users created successfully!")
        print("\n📝 Login Credentials:")
        print("-" * 60)
        for user_data in TEST_USERS:
            print(f"\n{user_data['full_name']}:")
            print(f"  Username: {user_data['username']}")
            print(f"  Password: {user_data['password']}")
            print(f"  Profile:  {user_data['profile_name']}")
        
        print("\n" + "=" * 60)
        print("\n🧪 Testing Instructions:")
        print("-" * 60)
        print("1. Login as 'admin_test' - Should have full access to all endpoints")
        print("2. Login as 'user_test' - Should only have read-only access")
        print("3. Try to create/edit/delete with 'user_test' - Should get 403 Forbidden")
        print("\n💡 Test with curl or Postman:")
        print("   POST http://127.0.0.1:8090/api/auth/login")
        print('   Body: {"username": "admin_test", "password": "Admin123!"}')
        print("\n")


async def list_test_users():
    """List all test users and their profiles"""
    
    async with AsyncSessionLocal() as session:
        print("\n📋 Current Test Users:\n")
        print("=" * 80)
        
        for user_data in TEST_USERS:
            result = await session.execute(
                select(User).where(User.username == user_data["username"])
            )
            user = result.scalar_one_or_none()
            
            if user:
                # Get user's profiles
                result = await session.execute(
                    select(Profile)
                    .join(UserProfile)
                    .where(UserProfile.user_id == user.id)
                )
                profiles = result.scalars().all()
                
                print(f"\nUser: {user.username}")
                print(f"  Email: {user.email}")
                print(f"  Full Name: {user.full_name}")
                print(f"  Active: {user.is_active}")
                print(f"  Admin: {user.is_admin}")
                print(f"  Profiles: {', '.join(p.name for p in profiles)}")
                print(f"  Created: {user.created_at}")
            else:
                print(f"\n❌ User '{user_data['username']}' not found")
        
        print("\n" + "=" * 80 + "\n")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--list":
        asyncio.run(list_test_users())
    else:
        asyncio.run(create_test_users())
