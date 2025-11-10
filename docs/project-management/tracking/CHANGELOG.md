# 📝 Changelog

All notable changes to POS-Sim-UI will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Planned

- Dashboard redesign with real-time monitoring
- Configuration wizard for easier setup
- Mobile responsive interface
- Transaction analytics and reporting

---

## [2.0.0] - 2025-10-09

### 🎉 Major Release: Authentication & Security System

#### Added

- **Profile-Based Authentication System**
  - JWT token-based authentication with httpOnly cookies
  - 8-hour session expiration with automatic renewal
  - Profile-based permission system (replaces role-based)
  - 4 default profiles: Administrator, Advanced User, Basic User, Guest
  - is_admin flag for superuser privileges
- **Modern Login Interface**

  - Glassmorphic design with gradient backgrounds
  - Two-panel split layout (branding + login form)
  - Animated particles and floating elements
  - Password visibility toggle
  - Loading states and error handling
  - Responsive design for mobile and desktop
  - Inter font for modern typography

- **User Management System**

  - Complete user CRUD operations
  - Profile assignment interface
  - User activation/deactivation controls
  - Password reset functionality
  - Failed login attempt tracking
  - Account locking after 5 failed attempts

- **Profile Management**

  - Profile creation and editing
  - Permission assignment to profiles
  - Permission categorization (Transactions, Configuration, Analytics, Admin, Debug, System)
  - 28 total permissions across 6 categories
  - Profile-based access control throughout application

- **Security Features**

  - Authentication middleware for route protection
  - Bcrypt password hashing
  - JWT token validation on every request
  - Automatic logout on token expiration
  - Session management with secure cookies
  - CSRF protection through httpOnly cookies

- **API Endpoints**

  - POST /api/auth/login - User authentication
  - POST /api/auth/logout - Session termination
  - GET /api/auth/me - Current user info
  - GET /api/users/ - List all users
  - POST /api/users/ - Create new user
  - GET /api/users/{user_id} - Get user details
  - PUT /api/users/{user_id} - Update user
  - DELETE /api/users/{user_id} - Delete user
  - GET /api/profiles/ - List all profiles
  - POST /api/profiles/ - Create new profile
  - PUT /api/profiles/{profile_id} - Update profile
  - DELETE /api/profiles/{profile_id} - Delete profile

- **Database Changes**
  - Added is_admin field to users table
  - Removed role_id foreign key from users
  - Added is_primary field to user_profiles junction table
  - Profile-based permission associations
  - Audit log tables for tracking changes

#### Changed

- **Architecture Migration**

  - Migrated from Role-based to Profile-based permission system
  - Updated all endpoints to use Profile instead of Role
  - Renamed RolePermission to ProfilePermission throughout codebase
  - Changed database path from ./pos_sim_ui.db to ./data/pos_sim.db

- **Authentication Flow**

  - All routes now require authentication (except public routes)
  - Middleware intercepts unauthenticated requests
  - HTML pages redirect to /login
  - API routes return 401 Unauthorized
  - Token validation on every protected request

- **User Interface**
  - Updated navigation to show logged-in user
  - Added logout button to navbar
  - User info dropdown with profile display
  - Login page completely redesigned
  - Improved error handling with proper messages

#### Fixed

- **Form Data Handling**

  - Fixed login endpoint to accept form data instead of JSON
  - Added Form(...) parameters for proper FastAPI parsing
  - Resolved 422 Unprocessable Content errors

- **User Edit Operations**

  - Created UserUpdate schema with optional password
  - Added is_locked field to update requests
  - Fixed "[object Object]" error display
  - Improved error message extraction in frontend

- **Database Configuration**
  - Fixed database path to use correct location
  - Removed duplicate database files
  - Updated connection strings throughout application

#### Security

- **Authentication Required**

  - All application routes now require valid authentication
  - Session tokens stored in httpOnly cookies (not accessible via JavaScript)
  - Automatic token validation on server side
  - Failed login tracking with account locking

- **Password Security**
  - Bcrypt hashing with salt rounds
  - Password complexity requirements
  - Optional password updates (not required)
  - No password exposure in logs or responses

#### Technical Debt

- **Removed**
  - Deleted old role-based system files
  - Removed legacy authentication code
  - Cleaned up unused database files
  - Removed deprecated API endpoints

#### Documentation

- **Added**
  - ROLES_VS_PROFILES_EXPLANATION.md - Migration guide
  - Updated USER_MANAGEMENT_INTEGRATION_COMPLETE.md
  - Inline code documentation for auth functions
  - API endpoint documentation in code

#### Database Initialization

- **Default Users Created**

  - admin/admin (Administrator profile)
  - bhenry/Marchadmin1! (Administrator profile)

- **Default Profiles Created**
  - Administrator: 28 permissions (full access)
  - Advanced User: 23 permissions (no admin/debug)
  - Basic User: 5 permissions (view only)
  - Guest: 3 permissions (minimal access)

#### Migration Scripts

- init_db_profiles.py - Initialize database with profiles
- scripts/migrate_roles_to_profiles.py - Migrate existing data
- scripts/seed_profiles.py - Seed default profiles
- scripts/delete_profiles.py - Cleanup utility
- verify_users.py - Verify user creation
- create_user_bhenry.py - Create specific user

---

## [1.x.x] - Previous Releases

### [1.5.0] - Q4 2024

- Multi-vertical architecture (Banking, QSR, Retail)
- RTSP streaming with MediaMTX
- Transaction control system
- VM protection and frequency management
- 50-camera scaling analysis

### [1.0.0] - Initial Release

- Basic POS simulation functionality
- Single vertical support
- Manual transaction triggering
- Simple web interface

---

## Security Updates

### Authentication System (v2.0.0)

- **Impact**: All users must now log in to access the application
- **Action Required**:
  - Use default credentials: admin/admin or bhenry/Marchadmin1!
  - Create new users via User Management interface
  - Assign appropriate profiles based on access needs

### Token Expiration

- **Policy**: 8-hour session timeout
- **Behavior**: Automatic redirect to login page on expiration
- **Recommendation**: Log out when finished to invalidate tokens

---

## Upgrade Guide

### From v1.x to v2.0.0

1. **Backup Database**

   ```powershell
   Copy-Item ./data/pos_sim.db ./data/pos_sim.db.backup
   ```

2. **Run Migration Script**

   ```powershell
   python init_db_profiles.py
   ```

3. **Restart Application**

   ```powershell
   ./stop_all.ps1
   ./start_all.ps1
   ```

4. **Log In**

   - Navigate to http://localhost:8090/login
   - Use credentials: admin/admin
   - Change default password after first login

5. **Create Users**
   - Access User Management page
   - Create new users with appropriate profiles
   - Disable or delete default admin user if desired

---

## Breaking Changes

### v2.0.0

- **Authentication Required**: All routes now require login
- **API Changes**: Role endpoints replaced with Profile endpoints
- **Database Schema**: Roles table removed, profiles table added
- **Configuration**: Database path changed to ./data/pos_sim.db

---

## Known Issues

### Current Version (v2.0.0)

- Toast notifications use alert() temporarily (will be replaced with proper toast system)
- Login page backup files included in repository (will be cleaned up)
- Some error messages may not be fully descriptive

### Planned Fixes

- Implement proper toast notification system
- Add password strength indicator
- Add "Remember Me" functionality
- Implement session timeout warnings
- Add password reset via email

---

## Contributors

- Development Team
- Security Consultants
- UX Designers
- Beta Testers

---

## License

Proprietary - All Rights Reserved

---

**For detailed technical documentation, see:**

- README.md - General project information
- PRODUCT_ROADMAP_2025.md - Future plans
- ROLES_VS_PROFILES_EXPLANATION.md - Authentication system details
- USER_MANAGEMENT_INTEGRATION_COMPLETE.md - User management guide
