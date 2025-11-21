"""
Add System Admin Permissions
Quick script to add system admin permissions (view_admin_panel, manage_system) 
to the database and assign to Administrator profile
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from sqlalchemy import select
from app.utils.database import engine
from app.models.auth import Permission, Profile, ProfilePermission
from sqlalchemy.ext.asyncio import AsyncSession

async def add_system_admin_permissions():
    """Add system admin permissions to database and Administrator profile"""
    
    async with AsyncSession(engine) as session:
        # Define new permissions
        new_permissions = [
            {
                "name": "view_admin_panel",
                "category": "System",
                "description": "Access system administration panel"
            },
            {
                "name": "manage_system",
                "category": "System",
                "description": "Control system services (start/stop/restart)"
            }
        ]
        
        # Create permissions if they don't exist
        print("Adding system admin permissions...")
        for perm_data in new_permissions:
            result = await session.execute(
                select(Permission).where(Permission.name == perm_data["name"])
            )
            existing = result.scalar_one_or_none()
            
            if not existing:
                permission = Permission(**perm_data)
                session.add(permission)
                print(f"  ✓ Created permission: {perm_data['name']}")
            else:
                print(f"  - Permission already exists: {perm_data['name']}")
        
        await session.commit()
        
        # Get Administrator profile (try both "Administrator" and "Administrator Profile")
        result = await session.execute(
            select(Profile).where(Profile.name.in_(["Administrator", "Administrator Profile"]))
        )
        admin_profiles = result.scalars().all()
        
        if not admin_profiles:
            print("❌ Administrator profile not found!")
            return
        
        print(f"\nFound {len(admin_profiles)} administrator profile(s)")
        
        for admin_profile in admin_profiles:
        
            print(f"  Processing profile: {admin_profile.name} (ID: {admin_profile.id})")
            
            # Assign new permissions to this Administrator profile
            for perm_data in new_permissions:
                result = await session.execute(
                    select(Permission).where(Permission.name == perm_data["name"])
                )
                permission = result.scalar_one_or_none()
                
                if permission:
                    # Check if permission is already assigned
                    result = await session.execute(
                        select(ProfilePermission).where(
                            ProfilePermission.profile_id == admin_profile.id,
                            ProfilePermission.permission_id == permission.id
                        )
                    )
                    existing_assignment = result.scalar_one_or_none()
                    
                    if not existing_assignment:
                        profile_perm = ProfilePermission(
                            profile_id=admin_profile.id,
                            permission_id=permission.id
                        )
                        session.add(profile_perm)
                        print(f"    ✓ Assigned permission: {perm_data['name']}")
                    else:
                        print(f"    - Permission already assigned: {perm_data['name']}")
        
        await session.commit()
        print("\n✅ System admin permissions added successfully!")
        print("\nAdministrators can now access /admin/system")

if __name__ == "__main__":
    asyncio.run(add_system_admin_permissions())
