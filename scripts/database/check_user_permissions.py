"""
Check User Permissions
Quick diagnostic to see what permissions a user has
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from sqlalchemy import select
from app.utils.database import engine
from app.models.auth import User, Profile, UserProfile, Permission, ProfilePermission
from sqlalchemy.ext.asyncio import AsyncSession

async def check_user_permissions(email: str = None):
    """Check permissions for a specific user"""
    
    async with AsyncSession(engine) as session:
        # If no email provided, list all users
        if not email:
            print("\n=== All Users ===")
            result = await session.execute(select(User))
            users = result.scalars().all()
            
            for user in users:
                print(f"\n{user.username} ({user.email})")
                print(f"  Admin: {user.is_admin}")
                
                # Get profile
                profile_result = await session.execute(
                    select(Profile)
                    .join(UserProfile)
                    .where(UserProfile.user_id == user.id)
                    .where(UserProfile.is_primary == True)
                )
                profile = profile_result.scalar_one_or_none()
                
                if profile:
                    print(f"  Profile: {profile.name}")
                    
                    # Get permissions
                    perm_result = await session.execute(
                        select(Permission.name)
                        .join(ProfilePermission)
                        .where(ProfilePermission.profile_id == profile.id)
                    )
                    perms = [row[0] for row in perm_result.all()]
                    print(f"  Permissions ({len(perms)}): {', '.join(perms[:5])}...")
                    print(f"  Has view_admin_panel: {'view_admin_panel' in perms}")
                    print(f"  Has manage_system: {'manage_system' in perms}")
                else:
                    print("  Profile: None")
            
            return
        
        # Find specific user
        result = await session.execute(
            select(User).where(User.email == email)
        )
        user = result.scalar_one_or_none()
        
        if not user:
            print(f"❌ User not found: {email}")
            return
        
        print(f"\n=== User: {user.username} ===")
        print(f"Email: {user.email}")
        print(f"Admin: {user.is_admin}")
        
        # Get primary profile
        profile_result = await session.execute(
            select(Profile)
            .join(UserProfile)
            .where(UserProfile.user_id == user.id)
            .where(UserProfile.is_primary == True)
        )
        profile = profile_result.scalar_one_or_none()
        
        if not profile:
            print("❌ No profile assigned!")
            return
        
        print(f"Profile: {profile.name}")
        
        # Get all permissions
        perm_result = await session.execute(
            select(Permission.name)
            .join(ProfilePermission)
            .where(ProfilePermission.profile_id == profile.id)
        )
        permissions = [row[0] for row in perm_result.all()]
        
        print(f"\n=== Permissions ({len(permissions)}) ===")
        for perm in sorted(permissions):
            marker = "✓" if perm in ["view_admin_panel", "manage_system"] else " "
            print(f"  {marker} {perm}")
        
        print(f"\n=== Admin Panel Access ===")
        if "view_admin_panel" in permissions:
            print("✅ Can view admin panel")
        else:
            print("❌ Cannot view admin panel - missing 'view_admin_panel' permission")
        
        if "manage_system" in permissions:
            print("✅ Can manage system services")
        else:
            print("❌ Cannot manage system - missing 'manage_system' permission")

if __name__ == "__main__":
    import sys
    email = sys.argv[1] if len(sys.argv) > 1 else None
    
    if email:
        print(f"Checking permissions for: {email}")
    else:
        print("Listing all users (provide email as argument to check specific user)")
    
    asyncio.run(check_user_permissions(email))
