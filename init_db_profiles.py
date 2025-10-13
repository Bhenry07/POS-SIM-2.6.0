"""
Database initialization script for Profile-based authentication system
Creates tables, default profiles, permissions, and users
"""

import asyncio
import sys
from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, ".")

from app.models.auth import User, Profile, Permission, ProfilePermission, UserProfile, Base

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Database configuration
DATABASE_URL = "sqlite+aiosqlite:///./data/pos_sim.db"


# Default permissions organized by category
DEFAULT_PERMISSIONS = [
    # Verticals permissions
    {"name": "create_vertical", "category": "Verticals", "description": "Create new verticals"},
    {"name": "edit_vertical", "category": "Verticals", "description": "Edit existing verticals"},
    {"name": "delete_vertical", "category": "Verticals", "description": "Delete verticals"},
    {"name": "view_vertical", "category": "Verticals", "description": "View vertical status and details"},
    
    # Transactions permissions
    {"name": "send_transaction", "category": "Transactions", "description": "Send manual transactions"},
    {"name": "create_automation", "category": "Transactions", "description": "Create automation schedules"},
    {"name": "edit_automation", "category": "Transactions", "description": "Edit automation schedules"},
    {"name": "delete_automation", "category": "Transactions", "description": "Delete automation schedules"},
    {"name": "view_transaction_history", "category": "Transactions", "description": "View transaction history"},
    {"name": "export_transactions", "category": "Transactions", "description": "Export transaction data"},
    
    # RTSP permissions
    {"name": "start_stop_streams", "category": "RTSP", "description": "Start/Stop RTSP streams"},
    {"name": "configure_streams", "category": "RTSP", "description": "Configure RTSP stream settings"},
    {"name": "view_streams", "category": "RTSP", "description": "View RTSP streams"},
    {"name": "record_streams", "category": "RTSP", "description": "Record RTSP streams"},
    
    # Catalog permissions
    {"name": "add_catalog_items", "category": "Catalog", "description": "Add items to catalog"},
    {"name": "edit_catalog_items", "category": "Catalog", "description": "Edit catalog items"},
    {"name": "delete_catalog_items", "category": "Catalog", "description": "Delete catalog items"},
    {"name": "import_export_catalog", "category": "Catalog", "description": "Import/Export catalog data"},
    
    # Bad Actors permissions
    {"name": "create_bad_actor_scenarios", "category": "Bad Actors", "description": "Create bad actor scenarios"},
    {"name": "execute_bad_actor_scenarios", "category": "Bad Actors", "description": "Execute bad actor scenarios"},
    {"name": "configure_risk_levels", "category": "Bad Actors", "description": "Configure risk levels"},
    
    # System permissions
    {"name": "view_system_resources", "category": "System", "description": "View system resources and performance"},
    {"name": "modify_system_settings", "category": "System", "description": "Modify system settings"},
    {"name": "access_debug_features", "category": "System", "description": "Access debug features"},
    {"name": "view_audit_logs", "category": "System", "description": "View audit logs"},
    {"name": "manage_users", "category": "System", "description": "Create, edit, delete users"},
    {"name": "manage_permissions", "category": "System", "description": "Manage user permissions"},
    {"name": "backup_restore_data", "category": "System", "description": "Backup and restore data"},
    {"name": "ux_testing", "category": "System", "description": "Access UX Testing hub to compare UI versions"},
]


# Profile-Permission mappings
PROFILE_PERMISSIONS = {
    "Administrator": {
        "description": "Full system access - can manage users, configure system, access all features",
        "is_admin": True,
        "permissions": [
            # Administrator has ALL permissions
            "create_vertical", "edit_vertical", "delete_vertical", "view_vertical",
            "send_transaction", "create_automation", "edit_automation", "delete_automation", 
            "view_transaction_history", "export_transactions",
            "start_stop_streams", "configure_streams", "view_streams", "record_streams",
            "add_catalog_items", "edit_catalog_items", "delete_catalog_items", "import_export_catalog",
            "create_bad_actor_scenarios", "execute_bad_actor_scenarios", "configure_risk_levels",
            "view_system_resources", "modify_system_settings", "access_debug_features",
            "view_audit_logs", "manage_users", "manage_permissions", "backup_restore_data", "ux_testing"
        ]
    },
    "Advanced User": {
        "description": "Power user - can create/edit verticals, manage transactions, configure streams",
        "is_admin": False,
        "permissions": [
            "create_vertical", "edit_vertical", "delete_vertical", "view_vertical",
            "send_transaction", "create_automation", "edit_automation", "delete_automation",
            "view_transaction_history", "export_transactions",
            "start_stop_streams", "configure_streams", "view_streams", "record_streams",
            "add_catalog_items", "edit_catalog_items", "delete_catalog_items", "import_export_catalog",
            "create_bad_actor_scenarios", "execute_bad_actor_scenarios", "configure_risk_levels",
            "view_system_resources", "access_debug_features"
        ]
    },
    "Basic User": {
        "description": "Standard user - can send transactions, view streams, view dashboards",
        "is_admin": False,
        "permissions": [
            "view_vertical",
            "send_transaction", "view_transaction_history",
            "view_streams",
            "view_system_resources"
        ]
    },
    "Guest": {
        "description": "Observer only - can view dashboards and streams, no configuration access",
        "is_admin": False,
        "permissions": [
            "view_vertical",
            "view_transaction_history",
            "view_streams"
        ]
    }
}


async def init_database_tables(engine):
    """Create all database tables"""
    print("Creating database tables...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✅ Database tables created\n")


async def create_permissions(session: AsyncSession):
    """Create default permissions"""
    print("Creating permissions...")
    
    for perm_data in DEFAULT_PERMISSIONS:
        # Check if permission already exists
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
    print("✅ Permissions created\n")


async def create_profiles(session: AsyncSession):
    """Create default profiles with permissions"""
    print("Creating profiles...")
    
    for profile_name, profile_config in PROFILE_PERMISSIONS.items():
        # Check if profile already exists
        result = await session.execute(
            select(Profile).where(Profile.name == profile_name)
        )
        existing = result.scalar_one_or_none()
        
        if not existing:
            profile = Profile(
                name=profile_name,
                description=profile_config["description"],
                is_admin=profile_config["is_admin"],
                is_system=True  # These are system profiles
            )
            session.add(profile)
            await session.flush()  # Get the profile ID
            
            print(f"  ✓ Created profile: {profile_name}")
            
            # Assign permissions to profile
            for perm_name in profile_config["permissions"]:
                result = await session.execute(
                    select(Permission).where(Permission.name == perm_name)
                )
                permission = result.scalar_one_or_none()
                
                if permission:
                    profile_permission = ProfilePermission(
                        profile_id=profile.id,
                        permission_id=permission.id
                    )
                    session.add(profile_permission)
            
            await session.commit()
        else:
            print(f"  - Profile already exists: {profile_name}")
    
    print("✅ Profiles created with permissions\n")


async def create_default_users(session: AsyncSession):
    """Create default admin and bhenry users"""
    print("Creating default users...")
    
    # Get Administrator profile
    result = await session.execute(
        select(Profile).where(Profile.name == "Administrator")
    )
    admin_profile = result.scalar_one_or_none()
    
    if not admin_profile:
        print("  ⚠️  Administrator profile not found!")
        return
    
    # Create admin user
    result = await session.execute(
        select(User).where(User.username == "admin")
    )
    existing_admin = result.scalar_one_or_none()
    
    if not existing_admin:
        admin_password = "admin"
        hashed_password = pwd_context.hash(admin_password)
        
        admin_user = User(
            username="admin",
            email="admin@pos-sim-ui.local",
            password_hash=hashed_password,
            full_name="System Administrator",
            is_admin=True,
            is_active=True,
            is_locked=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        session.add(admin_user)
        await session.flush()
        
        # Assign Administrator profile
        user_profile = UserProfile(
            user_id=admin_user.id,
            profile_id=admin_profile.id,
            is_primary=True
        )
        session.add(user_profile)
        await session.commit()
        
        print(f"  ✓ Created user: admin (password: {admin_password})")
    else:
        print("  - User 'admin' already exists")
    
    # Create bhenry user
    result = await session.execute(
        select(User).where(User.username == "bhenry")
    )
    existing_bhenry = result.scalar_one_or_none()
    
    if not existing_bhenry:
        bhenry_password = "Marchadmin1!"
        hashed_password = pwd_context.hash(bhenry_password)
        
        bhenry_user = User(
            username="bhenry",
            email="bhenry@example.com",
            password_hash=hashed_password,
            full_name="Brandon Henry",
            is_admin=True,
            is_active=True,
            is_locked=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        session.add(bhenry_user)
        await session.flush()
        
        # Assign Administrator profile
        user_profile = UserProfile(
            user_id=bhenry_user.id,
            profile_id=admin_profile.id,
            is_primary=True
        )
        session.add(user_profile)
        await session.commit()
        
        print(f"  ✓ Created user: bhenry (password: {bhenry_password})")
    else:
        print("  - User 'bhenry' already exists")
    
    print("✅ Users created\n")


async def main():
    """Main initialization function"""
    print("\n" + "="*60)
    print("  POS-Sim-UI Database Initialization")
    print("  Profile-Based Authentication System")
    print("="*60 + "\n")
    
    try:
        # Create async engine
        engine = create_async_engine(DATABASE_URL, echo=False)
        
        # Create tables
        await init_database_tables(engine)
        
        # Create session
        async_session = sessionmaker(
            engine, class_=AsyncSession, expire_on_commit=False
        )
        
        async with async_session() as session:
            # 1. Create permissions
            await create_permissions(session)
            
            # 2. Create profiles with permissions
            await create_profiles(session)
            
            # 3. Create default users
            await create_default_users(session)
        
        await engine.dispose()
        
        print("="*60)
        print("  ✅ Database initialization complete!")
        print("="*60 + "\n")
        print("Default users created:")
        print("  1. Username: admin | Password: admin")
        print("  2. Username: bhenry | Password: Marchadmin1!")
        print("\nNext steps:")
        print("  1. Start the application: ./start_all.ps1")
        print("  2. Navigate to: http://127.0.0.1:8090/")
        print("  3. Login with one of the accounts above")
        print("  4. Change passwords after first login!\n")
        
    except Exception as e:
        print(f"\n❌ Error initializing database: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
