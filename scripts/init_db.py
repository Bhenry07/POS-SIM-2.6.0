"""
Database initialization and seeding script
Creates default roles, permissions, and admin user
Run this after migrations: python -m scripts.init_db
"""

import asyncio
import sys
from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

# Add parent directory to path
sys.path.insert(0, ".")

from app.utils.database import AsyncSessionLocal, init_db
from app.models.auth import User, Role, Permission, RolePermission

# Password hashing context
try:
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
except Exception as e:
    # Fallback if bcrypt has issues - use argon2 or pbkdf2
    print(f"⚠️  Warning: bcrypt initialization issue: {e}")
    print("   Using fallback password hashing scheme...")
    pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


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


# Role-Permission mappings
ROLE_PERMISSIONS = {
    "Admin": [
        # Admin has ALL permissions
        "create_vertical", "edit_vertical", "delete_vertical", "view_vertical",
        "send_transaction", "create_automation", "edit_automation", "delete_automation", 
        "view_transaction_history", "export_transactions",
        "start_stop_streams", "configure_streams", "view_streams", "record_streams",
        "add_catalog_items", "edit_catalog_items", "delete_catalog_items", "import_export_catalog",
        "create_bad_actor_scenarios", "execute_bad_actor_scenarios", "configure_risk_levels",
        "view_system_resources", "modify_system_settings", "access_debug_features",
        "view_audit_logs", "manage_users", "manage_permissions", "backup_restore_data", "ux_testing"
    ],
    "Advanced User": [
        # Advanced User has most permissions except system management
        "create_vertical", "edit_vertical", "delete_vertical", "view_vertical",
        "send_transaction", "create_automation", "edit_automation", "delete_automation",
        "view_transaction_history", "export_transactions",
        "start_stop_streams", "configure_streams", "view_streams", "record_streams",
        "add_catalog_items", "edit_catalog_items", "delete_catalog_items", "import_export_catalog",
        "create_bad_actor_scenarios", "execute_bad_actor_scenarios", "configure_risk_levels",
        "view_system_resources", "access_debug_features"
    ],
    "Basic User": [
        # Basic User has read and execute only
        "view_vertical",
        "send_transaction", "view_transaction_history",
        "view_streams",
        "view_system_resources"
    ],
    "Guest": [
        # Guest has read-only access
        "view_vertical",
        "view_transaction_history",
        "view_streams"
    ]
}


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


async def create_roles(session: AsyncSession):
    """Create default roles"""
    print("Creating roles...")
    
    roles_data = [
        {
            "name": "Admin",
            "description": "Full system access - can manage users, configure system, access all features"
        },
        {
            "name": "Advanced User",
            "description": "Power user - can create/edit verticals, manage transactions, configure streams"
        },
        {
            "name": "Basic User",
            "description": "Standard user - can send transactions, view streams, view dashboards (read-only config)"
        },
        {
            "name": "Guest",
            "description": "Observer only - can view dashboards and streams, no configuration or execution access"
        }
    ]
    
    for role_data in roles_data:
        # Check if role already exists
        result = await session.execute(
            select(Role).where(Role.name == role_data["name"])
        )
        existing = result.scalar_one_or_none()
        
        if not existing:
            role = Role(**role_data)
            session.add(role)
            print(f"  ✓ Created role: {role_data['name']}")
        else:
            print(f"  - Role already exists: {role_data['name']}")
    
    await session.commit()
    print("✅ Roles created\n")


async def assign_role_permissions(session: AsyncSession):
    """Assign permissions to roles"""
    print("Assigning permissions to roles...")
    
    for role_name, permission_names in ROLE_PERMISSIONS.items():
        # Get role
        result = await session.execute(
            select(Role).where(Role.name == role_name)
        )
        role = result.scalar_one_or_none()
        
        if not role:
            print(f"  ⚠️  Role '{role_name}' not found, skipping...")
            continue
        
        print(f"\n  Role: {role_name}")
        
        for perm_name in permission_names:
            # Get permission
            result = await session.execute(
                select(Permission).where(Permission.name == perm_name)
            )
            permission = result.scalar_one_or_none()
            
            if not permission:
                print(f"    ⚠️  Permission '{perm_name}' not found, skipping...")
                continue
            
            # Check if assignment already exists
            result = await session.execute(
                select(RolePermission).where(
                    RolePermission.role_id == role.id,
                    RolePermission.permission_id == permission.id
                )
            )
            existing = result.scalar_one_or_none()
            
            if not existing:
                role_permission = RolePermission(
                    role_id=role.id,
                    permission_id=permission.id
                )
                session.add(role_permission)
                print(f"    ✓ Assigned: {perm_name}")
            else:
                print(f"    - Already assigned: {perm_name}")
        
        await session.commit()
    
    print("\n✅ Role permissions assigned\n")


async def create_admin_user(session: AsyncSession):
    """Create default admin user"""
    print("Creating default admin user...")
    
    # Check if admin user already exists
    result = await session.execute(
        select(User).where(User.username == "admin")
    )
    existing = result.scalar_one_or_none()
    
    if existing:
        print("  - Admin user already exists")
        print(f"    Username: admin")
        print(f"    Email: {existing.email}")
        return
    
    # Get Admin role
    result = await session.execute(
        select(Role).where(Role.name == "Admin")
    )
    admin_role = result.scalar_one_or_none()
    
    if not admin_role:
        print("  ⚠️  Admin role not found! Please create roles first.")
        return
    
    # Create admin user
    admin_password = "admin123"  # Change this in production!
    hashed_password = pwd_context.hash(admin_password)
    
    admin_user = User(
        username="admin",
        email="admin@pos-sim-ui.local",
        password_hash=hashed_password,
        full_name="System Administrator",
        role_id=admin_role.id,
        is_active=True,
        is_locked=False
    )
    
    session.add(admin_user)
    await session.commit()
    
    print("  ✓ Admin user created successfully!")
    print(f"    Username: admin")
    print(f"    Password: {admin_password}")
    print(f"    Email: admin@pos-sim-ui.local")
    print(f"    ⚠️  IMPORTANT: Change this password after first login!")
    print("✅ Admin user created\n")


async def init_database():
    """Initialize database with default data"""
    print("\n" + "="*60)
    print("  POS-Sim-UI Database Initialization")
    print("  Version 1.0.0 - Phase 1: Authentication & RBAC")
    print("="*60 + "\n")
    
    try:
        # Create tables if they don't exist
        print("Initializing database schema...")
        await init_db()
        print()
        
        # Create session
        async with AsyncSessionLocal() as session:
            # 1. Create permissions
            await create_permissions(session)
            
            # 2. Create roles
            await create_roles(session)
            
            # 3. Assign permissions to roles
            await assign_role_permissions(session)
            
            # 4. Create admin user
            await create_admin_user(session)
        
        print("="*60)
        print("  ✅ Database initialization complete!")
        print("="*60 + "\n")
        print("Next steps:")
        print("1. Start the application: python run_app.py")
        print("2. Login with username: admin, password: admin123")
        print("3. Change the admin password immediately!")
        print("4. Create additional users as needed\n")
        
    except Exception as e:
        print(f"\n❌ Error initializing database: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(init_database())
