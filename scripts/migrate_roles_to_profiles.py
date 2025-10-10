"""
Migration Script: Roles to Profiles System
Migrates users from the old Roles system to the new Profiles system
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import asyncio
from sqlalchemy import select
from app.utils.database import get_db, engine
from app.models.auth import User, Role, Profile, Permission, RolePermission, ProfilePermission, UserProfile


async def migrate_roles_to_profiles():
    """
    Step 1: Create profiles matching existing roles
    Step 2: Copy permission mappings from role_permissions to profile_permissions
    Step 3: Link users to profiles based on their role_id
    """
    
    async for db in get_db():
        try:
            print("=" * 60)
            print("MIGRATION: Roles → Profiles System")
            print("=" * 60)
            
            # Step 1: Get all roles
            print("\n[Step 1] Fetching existing roles...")
            result = await db.execute(select(Role))
            roles = result.scalars().all()
            print(f"Found {len(roles)} roles: {[r.name for r in roles]}")
            
            # Step 2: Check which profiles already exist
            print("\n[Step 2] Checking existing profiles...")
            result = await db.execute(select(Profile))
            existing_profiles = {p.name: p for p in result.scalars().all()}
            print(f"Existing profiles: {list(existing_profiles.keys())}")
            
            # Step 3: Create or update profiles for each role
            print("\n[Step 3] Creating/updating profiles...")
            role_to_profile_map = {}
            
            for role in roles:
                # Map role names to profile names
                if role.name == "Admin":
                    profile_name = "Administrator"
                    is_admin = True
                elif role.name == "Advanced User":
                    profile_name = "Advanced"
                    is_admin = False
                elif role.name == "Basic User":
                    profile_name = "Basic"
                    is_admin = False
                elif role.name == "Guest":
                    profile_name = "Guest"
                    is_admin = False
                else:
                    profile_name = role.name
                    is_admin = False
                
                # Create or update profile
                if profile_name in existing_profiles:
                    profile = existing_profiles[profile_name]
                    profile.is_admin = is_admin
                    profile.is_system = True
                    print(f"  ✓ Updated profile: {profile_name} (is_admin={is_admin})")
                else:
                    profile = Profile(
                        name=profile_name,
                        description=role.description or f"Migrated from {role.name} role",
                        is_system=True,
                        is_admin=is_admin
                    )
                    db.add(profile)
                    print(f"  ✓ Created profile: {profile_name} (is_admin={is_admin})")
                
                await db.flush()  # Get the profile ID
                role_to_profile_map[role.id] = profile
            
            await db.commit()
            print(f"\n[Step 3 Complete] Created/updated {len(role_to_profile_map)} profiles")
            
            # Step 4: Refresh profiles to get IDs
            for profile in role_to_profile_map.values():
                await db.refresh(profile)
            
            # Step 5: Copy permissions from role_permissions to profile_permissions
            print("\n[Step 4] Migrating permission mappings...")
            for role_id, profile in role_to_profile_map.items():
                # Get role permissions
                result = await db.execute(
                    select(RolePermission).where(RolePermission.role_id == role_id)
                )
                role_perms = result.scalars().all()
                
                if not role_perms:
                    print(f"  ℹ {profile.name}: No permissions to migrate")
                    continue
                
                # Check which permissions already exist for this profile
                result = await db.execute(
                    select(ProfilePermission).where(ProfilePermission.profile_id == profile.id)
                )
                existing_profile_perms = {pp.permission_id for pp in result.scalars().all()}
                
                # Create profile_permissions for each role_permission
                created_count = 0
                for role_perm in role_perms:
                    if role_perm.permission_id not in existing_profile_perms:
                        profile_perm = ProfilePermission(
                            profile_id=profile.id,
                            permission_id=role_perm.permission_id
                        )
                        db.add(profile_perm)
                        created_count += 1
                
                print(f"  ✓ {profile.name}: Added {created_count} permission mappings ({len(role_perms)} total)")
            
            await db.commit()
            print(f"\n[Step 4 Complete] Permission mappings migrated")
            
            # Step 6: Link users to profiles based on role_id
            print("\n[Step 5] Linking users to profiles...")
            result = await db.execute(select(User))
            users = result.scalars().all()
            
            linked_count = 0
            for user in users:
                if user.role_id in role_to_profile_map:
                    profile = role_to_profile_map[user.role_id]
                    
                    # Check if user is already linked to this profile
                    result = await db.execute(
                        select(UserProfile).where(
                            UserProfile.user_id == user.id,
                            UserProfile.profile_id == profile.id
                        )
                    )
                    existing_link = result.scalar_one_or_none()
                    
                    if not existing_link:
                        user_profile = UserProfile(
                            user_id=user.id,
                            profile_id=profile.id
                        )
                        db.add(user_profile)
                        linked_count += 1
                        print(f"  ✓ User '{user.username}' → Profile '{profile.name}'")
                    else:
                        print(f"  ℹ User '{user.username}' already linked to '{profile.name}'")
            
            await db.commit()
            print(f"\n[Step 5 Complete] Linked {linked_count} users to profiles")
            
            # Step 7: Verify migration
            print("\n[Step 6] Verifying migration...")
            result = await db.execute(select(Profile))
            profiles = result.scalars().all()
            
            for profile in profiles:
                # Count permissions
                result = await db.execute(
                    select(ProfilePermission).where(ProfilePermission.profile_id == profile.id)
                )
                perm_count = len(result.scalars().all())
                
                # Count users
                result = await db.execute(
                    select(UserProfile).where(UserProfile.profile_id == profile.id)
                )
                user_count = len(result.scalars().all())
                
                admin_flag = "👑 ADMIN" if profile.is_admin else ""
                print(f"  ✓ {profile.name}: {perm_count} permissions, {user_count} users {admin_flag}")
            
            print("\n" + "=" * 60)
            print("✅ MIGRATION COMPLETE!")
            print("=" * 60)
            print("\nNext steps:")
            print("1. Test the application with the new profiles system")
            print("2. Update User model to remove role_id (manual step)")
            print("3. Run database migration to drop role_id column")
            print("4. Optionally remove old roles and role_permissions tables")
            print("=" * 60)
            
        except Exception as e:
            print(f"\n❌ ERROR: {e}")
            import traceback
            traceback.print_exc()
            await db.rollback()
            raise
        finally:
            break  # Exit the async generator


if __name__ == "__main__":
    asyncio.run(migrate_roles_to_profiles())
