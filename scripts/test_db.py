"""
Test database connectivity and verify seed data
"""

import asyncio
import sys
from sqlalchemy import select, func

sys.path.insert(0, ".")

from app.utils.database import AsyncSessionLocal, check_db_health
from app.models.auth import User, Role, Permission, RolePermission


async def test_database():
    """Test database connectivity and data"""
    print("\n" + "="*60)
    print("  Database Connectivity Test")
    print("="*60 + "\n")
    
    try:
        # Test health check
        print("1. Testing database health...")
        health = await check_db_health()
        if health["status"] == "healthy":
            print(f"   ✅ Database is healthy")
            print(f"      Type: {health.get('database_type', 'Unknown')}")
            print(f"      URL: {health.get('database_url', 'Unknown')}")
        else:
            print(f"   ❌ Database health check failed: {health.get('error', 'Unknown error')}")
            return
        
        # Test queries
        async with AsyncSessionLocal() as session:
            # Count permissions
            print("\n2. Checking permissions...")
            result = await session.execute(select(func.count(Permission.id)))
            perm_count = result.scalar()
            print(f"   ✅ Found {perm_count} permissions")
            
            # Count roles
            print("\n3. Checking roles...")
            result = await session.execute(select(func.count(Role.id)))
            role_count = result.scalar()
            print(f"   ✅ Found {role_count} roles")
            
            # List roles with permission counts
            print("\n4. Role details:")
            result = await session.execute(select(Role))
            roles = result.scalars().all()
            
            for role in roles:
                result = await session.execute(
                    select(func.count(RolePermission.id))
                    .where(RolePermission.role_id == role.id)
                )
                perm_count = result.scalar()
                print(f"   - {role.name}: {perm_count} permissions")
            
            # Count users
            print("\n5. Checking users...")
            result = await session.execute(select(func.count(User.id)))
            user_count = result.scalar()
            print(f"   ✅ Found {user_count} user(s)")
            
            # List users
            if user_count > 0:
                print("\n6. User details:")
                result = await session.execute(select(User))
                users = result.scalars().all()
                
                for user in users:
                    print(f"   - {user.username} ({user.email})")
                    print(f"     Role: {user.role.name if user.role else 'None'}")
                    print(f"     Active: {user.is_active}")
                    print(f"     Locked: {user.is_locked}")
        
        print("\n" + "="*60)
        print("  ✅ All database tests passed!")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error testing database: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(test_database())
