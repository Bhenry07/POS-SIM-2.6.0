"""
Seed default profiles for the system
Similar to March Networks Command profiles
Run after init_db.py
"""

import asyncio
import sys
from sqlalchemy import select

sys.path.insert(0, ".")

from app.utils.database import AsyncSessionLocal
from app.models.auth import Profile, Permission, ProfilePermission


# Default profiles inspired by March Networks Command
# Plus core access-level profiles
DEFAULT_PROFILES = [
    {
        "name": "Administrator Profile",
        "description": "Full system access - all features except dev mode",
        "is_system": True,
        "permissions": [
            # Verticals
            "view_vertical", "create_vertical", "edit_vertical", "delete_vertical",
            # Transactions
            "send_transaction", "view_transaction_history", "export_transactions",
            "create_automation", "edit_automation", "delete_automation",
            # RTSP
            "view_streams", "start_stop_streams", "configure_streams", "record_streams",
            # Catalog
            "add_catalog_items", "edit_catalog_items", "delete_catalog_items", "import_export_catalog",
            # Bad Actors
            "create_bad_actor_scenarios", "execute_bad_actor_scenarios", "configure_risk_levels",
            # System
            "view_system_resources", "access_debug_features", "manage_users", "manage_permissions",
            "modify_system_settings", "view_audit_logs", "backup_restore_data"
        ]
    },
    {
        "name": "Standard User Profile",
        "description": "Read-only access - view verticals, streams, and transaction history",
        "is_system": True,
        "permissions": [
            "view_vertical",
            "view_streams",
            "view_transaction_history",
            "view_system_resources"
        ]
    },
    {
        "name": "Store Manager Profile",
        "description": "Full access to store operations - live monitoring, transaction review, catalog management",
        "is_system": True,
        "permissions": [
            # Verticals
            "view_vertical", "create_vertical", "edit_vertical",
            # Transactions
            "send_transaction", "view_transaction_history", "export_transactions",
            "create_automation", "edit_automation", "delete_automation",
            # RTSP
            "view_streams", "start_stop_streams", "configure_streams", "record_streams",
            # Catalog
            "add_catalog_items", "edit_catalog_items", "delete_catalog_items", "import_export_catalog",
            # Bad Actors
            "create_bad_actor_scenarios", "execute_bad_actor_scenarios",
            # System
            "view_system_resources", "access_debug_features"
        ]
    },
    {
        "name": "Guard Profile",
        "description": "Monitor live streams and review archive video - suitable for security personnel",
        "is_system": True,
        "permissions": [
            # Verticals
            "view_vertical",
            # Transactions
            "view_transaction_history",
            # RTSP
            "view_streams", "record_streams",
            # System
            "view_system_resources"
        ]
    },
    {
        "name": "Investigator Profile",
        "description": "Full access to historical data, exports, and evidence management",
        "is_system": True,
        "permissions": [
            # Verticals
            "view_vertical",
            # Transactions
            "view_transaction_history", "export_transactions",
            # RTSP
            "view_streams", "record_streams",
            # Catalog
            "import_export_catalog",
            # Bad Actors
            "create_bad_actor_scenarios",
            # System
            "view_system_resources", "view_audit_logs"
        ]
    },
    {
        "name": "Maintainer Profile",
        "description": "System maintenance and configuration - manage verticals, streams, and system settings",
        "is_system": True,
        "permissions": [
            # Verticals
            "view_vertical", "create_vertical", "edit_vertical", "delete_vertical",
            # Transactions
            "send_transaction", "view_transaction_history",
            "create_automation", "edit_automation", "delete_automation",
            # RTSP
            "view_streams", "start_stop_streams", "configure_streams",
            # Catalog
            "add_catalog_items", "edit_catalog_items", "delete_catalog_items",
            # System
            "view_system_resources", "modify_system_settings", "access_debug_features"
        ]
    },
    {
        "name": "Terminal Manager Profile",
        "description": "Manage terminals and POS operations - transactions, catalog, and basic monitoring",
        "is_system": True,
        "permissions": [
            # Verticals
            "view_vertical", "edit_vertical",
            # Transactions
            "send_transaction", "view_transaction_history", "export_transactions",
            "create_automation", "edit_automation",
            # RTSP
            "view_streams",
            # Catalog
            "add_catalog_items", "edit_catalog_items", "import_export_catalog",
            # System
            "view_system_resources"
        ]
    },
    {
        "name": "IT Admin Profile",
        "description": "Full system administration - users, permissions, system settings, backups",
        "is_system": True,
        "permissions": [
            # All verticals permissions
            "view_vertical", "create_vertical", "edit_vertical", "delete_vertical",
            # All transactions permissions
            "send_transaction", "create_automation", "edit_automation", "delete_automation",
            "view_transaction_history", "export_transactions",
            # All RTSP permissions
            "start_stop_streams", "configure_streams", "view_streams", "record_streams",
            # All catalog permissions
            "add_catalog_items", "edit_catalog_items", "delete_catalog_items", "import_export_catalog",
            # All bad actors permissions
            "create_bad_actor_scenarios", "execute_bad_actor_scenarios", "configure_risk_levels",
            # All system permissions
            "view_system_resources", "modify_system_settings", "access_debug_features",
            "view_audit_logs", "manage_users", "manage_permissions", "backup_restore_data"
        ]
    },
    {
        "name": "Gallagher Profile",
        "description": "Integration profile for Gallagher access control systems - limited monitoring",
        "is_system": True,
        "permissions": [
            "view_vertical",
            "view_transaction_history",
            "view_streams"
        ]
    },
    {
        "name": "Guest Profile",
        "description": "Read-only access for visitors and auditors - view only, no modifications",
        "is_system": True,
        "permissions": [
            "view_vertical",
            "view_transaction_history",
            "view_streams",
            "view_system_resources"
        ]
    }
]


async def create_default_profiles():
    """Create default system profiles with their permissions"""
    print("\n" + "="*70)
    print("  Creating Default System Profiles")
    print("="*70 + "\n")
    
    async with AsyncSessionLocal() as session:
        # Get all permissions for lookup
        result = await session.execute(select(Permission))
        all_permissions = {perm.name: perm for perm in result.scalars().all()}
        
        print(f"Found {len(all_permissions)} permissions in database\n")
        
        for profile_data in DEFAULT_PROFILES:
            # Check if profile exists
            result = await session.execute(
                select(Profile).where(Profile.name == profile_data["name"])
            )
            existing_profile = result.scalar_one_or_none()
            
            if existing_profile:
                print(f"  - Profile '{profile_data['name']}' already exists")
                continue
            
            # Create profile
            profile = Profile(
                name=profile_data["name"],
                description=profile_data["description"],
                is_system=profile_data["is_system"]
            )
            session.add(profile)
            await session.flush()  # Get the profile ID
            
            # Assign permissions
            assigned_count = 0
            missing_perms = []
            
            for perm_name in profile_data["permissions"]:
                if perm_name in all_permissions:
                    profile_perm = ProfilePermission(
                        profile_id=profile.id,
                        permission_id=all_permissions[perm_name].id
                    )
                    session.add(profile_perm)
                    assigned_count += 1
                else:
                    missing_perms.append(perm_name)
            
            await session.commit()
            
            print(f"  ✓ Created profile: {profile_data['name']}")
            print(f"    - Assigned {assigned_count} permissions")
            if missing_perms:
                print(f"    ⚠️  Missing permissions: {', '.join(missing_perms)}")
            print()
        
        print("="*70)
        print("  ✅ Default profiles created successfully!")
        print("="*70 + "\n")


async def list_profiles():
    """List all profiles with permission counts"""
    print("\n" + "="*70)
    print("  Current Profiles in Database")
    print("="*70 + "\n")
    
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Profile))
        profiles = result.scalars().all()
        
        for profile in profiles:
            # Count permissions
            result = await session.execute(
                select(ProfilePermission).where(ProfilePermission.profile_id == profile.id)
            )
            perm_count = len(result.scalars().all())
            
            system_marker = "🔒" if profile.is_system else "✏️"
            print(f"  {system_marker} {profile.name}")
            print(f"     {profile.description}")
            print(f"     Permissions: {perm_count}")
            print()


if __name__ == "__main__":
    print("\n🚀 Starting profile seeding process...\n")
    
    try:
        asyncio.run(create_default_profiles())
        asyncio.run(list_profiles())
        
        print("\n✅ Profile seeding complete!")
        print("   Run the application and navigate to Profiles to manage them.\n")
    except Exception as e:
        print(f"\n❌ Error seeding profiles: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
