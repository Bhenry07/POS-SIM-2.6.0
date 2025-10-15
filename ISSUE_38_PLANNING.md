# Issue #38: User Profile & Settings Pages - Implementation Plan

> **Created**: October 14, 2025  
> **Status**: 📋 PLANNING  
> **Priority**: HIGH  
> **Effort Estimate**: 12-15 hours  
> **Sprint**: 1 - User Experience Completion

---

## 📋 Table of Contents

1. [Overview](#overview)
2. [Current State Analysis](#current-state-analysis)
3. [Requirements](#requirements)
4. [Technical Design](#technical-design)
5. [Implementation Plan](#implementation-plan)
6. [API Endpoints](#api-endpoints)
7. [UI/UX Design](#uiux-design)
8. [Testing Strategy](#testing-strategy)
9. [Success Criteria](#success-criteria)

---

## 📊 Overview

### Problem Statement

The user profile dropdown in the global navigation has a "Profile" link that currently leads to a non-existent page (`/profile`). Users need a dedicated page to:

- View their account information
- Change their password
- View recent activity
- Manage preferences and settings

### Solution

Create two new pages:

1. **Profile Page** (`/profile`) - Account information and password management
2. **User Settings Page** (`/user-settings`) - Preferences, notifications, and accessibility

### Business Value

- **User Empowerment**: Self-service account management reduces admin workload
- **Security**: Password change capability improves security hygiene
- **Transparency**: Activity history builds trust and accountability
- **Customization**: User preferences improve experience and satisfaction

---

## 🔍 Current State Analysis

### Existing Infrastructure

✅ **Database Models** (app/models/auth.py):

```python
class User(Base):
    id: int
    username: str
    email: Optional[str]
    password_hash: str
    full_name: Optional[str]
    is_admin: bool
    is_active: bool
    is_locked: bool
    failed_login_attempts: int
    last_login: Optional[datetime]
    last_password_change: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    profiles: List[UserProfile]
    custom_permissions: List[UserPermission]
    audit_logs: List[AuditLog]
```

✅ **Authentication API** (app/routers/auth.py):

- GET `/api/auth/me` - Returns current user info
- POST `/api/auth/logout` - Logout functionality
- Password utilities: `verify_password()`, `pwd_context.hash()`

✅ **Global Navigation** (sidebar_layout.html):

- User profile dropdown with name/email display
- Link to `/profile` (currently 404)
- Logout functionality

### What's Missing

❌ **Backend API Endpoints**:

- GET `/api/users/me/activity` - User activity history
- PUT `/api/users/me/profile` - Update user profile
- PUT `/api/users/me/password` - Change password
- GET `/api/users/me/settings` - Get user settings
- PUT `/api/users/me/settings` - Update user settings
- GET `/api/users/me/sessions` - Get active sessions

❌ **Frontend Pages**:

- `/profile` page template
- `/user-settings` page template
- Profile page JavaScript
- Settings page JavaScript

❌ **Database Tables** (Optional for Phase 2):

- `user_settings` table for preferences
- `user_sessions` table for multi-session tracking

---

## 📝 Requirements

### Functional Requirements

#### Profile Page (`/profile`)

**FR-1: Profile Header**

- Display user avatar placeholder (person-circle icon)
- Show full name or username
- Display profile/role badge
- Show account status (Active/Locked/Inactive)

**FR-2: Account Information Section**

- Username (read-only, displayed as text)
- Email (editable with validation)
- Full Name (editable)
- Profile/Role (read-only, displayed as badge)
- Account Status (read-only)
- Created Date (read-only, formatted)
- Last Login (read-only, relative time)
- Save Changes button (only enabled if changes made)

**FR-3: Change Password Section**

- Current Password field (required, password input)
- New Password field (required, password input, min 8 chars)
- Confirm New Password field (required, must match new password)
- Password strength indicator (weak/medium/strong visual)
- Validation rules displayed:
  - Minimum 8 characters
  - At least one uppercase letter
  - At least one lowercase letter
  - At least one number
  - At least one special character
- Change Password button

**FR-4: Recent Activity Section**

- Display last 10 user actions from audit log
- Show: Action type, resource, timestamp (relative)
- Color-coded by action type:
  - Green: CREATE actions
  - Blue: UPDATE/MODIFY actions
  - Red: DELETE actions
  - Yellow: ACCESS/VIEW actions
- "View Full History" link to audit log page (if permission)
- Auto-refresh option (every 30 seconds)

**FR-5: Login History Section** (Optional - Phase 2)

- Last 5 login attempts
- Show: Timestamp, IP address, status (success/failed)
- Device/browser information if available

#### User Settings Page (`/user-settings`)

**FR-6: Appearance Settings**

- Theme Preference dropdown:
  - Light (default)
  - Dark
  - Auto (system preference)
- Preview of theme selection
- Compact Mode toggle (reduces spacing/padding)
- Animation Preferences toggle (disable animations for performance)
- Save Settings button

**FR-7: Notification Settings** (Phase 2 - requires backend)

- Email Notifications toggle
- In-App Notifications toggle
- Alert Preferences:
  - System alerts
  - Transaction alerts
  - RTSP stream alerts
  - Bad actor detections
- Notification sound toggle

**FR-8: Session Settings** (Phase 2 - requires backend)

- Session Timeout preference (dropdown: 30min, 1hr, 2hr, 4hr, 8hr)
- Auto-logout on browser close toggle
- Show active sessions list:
  - Current session (highlighted)
  - Other active sessions with "Revoke" button

**FR-9: Privacy Settings** (Phase 2 - requires backend)

- Activity Tracking toggle (opt-out of audit logging for non-critical actions)
- Audit Log Visibility preference (admin override available)

**FR-10: Accessibility Settings**

- Font Size slider (80% - 120%)
- High Contrast Mode toggle
- Reduce Motion toggle (for animations)
- Screen Reader Optimizations toggle

### Non-Functional Requirements

**NFR-1: Performance**

- Page load time < 500ms
- API response time < 200ms
- Settings apply immediately (no page refresh)

**NFR-2: Security**

- Password change requires current password verification
- Email change requires re-authentication (Phase 2)
- CSRF protection on all forms
- Input sanitization and validation
- Password strength enforcement

**NFR-3: Usability**

- Responsive design (mobile, tablet, desktop)
- Inline validation with clear error messages
- Success/error notifications using toast system
- Auto-save indicators for settings
- Keyboard navigation support

**NFR-4: Accessibility**

- WCAG 2.1 Level AA compliance
- Screen reader compatible
- Keyboard accessible
- Sufficient color contrast
- Focus indicators

**NFR-5: Consistency**

- March Horizon design system compliance
- Consistent with existing page layouts
- Uses sidebar_layout.html template
- Bootstrap 5.3.3 components

---

## 🏗️ Technical Design

### Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                      Frontend (Templates)                    │
├─────────────────────────────────────────────────────────────┤
│  profile.html              │  user-settings.html            │
│  - Profile header          │  - Appearance settings         │
│  - Account info form       │  - Notification settings       │
│  - Password change form    │  - Session settings            │
│  - Recent activity list    │  - Privacy settings            │
│                            │  - Accessibility settings      │
├─────────────────────────────────────────────────────────────┤
│                    JavaScript (Page Scripts)                 │
├─────────────────────────────────────────────────────────────┤
│  profile.js                │  user-settings.js              │
│  - loadUserProfile()       │  - loadSettings()              │
│  - updateProfile()         │  - updateSettings()            │
│  - changePassword()        │  - applyTheme()                │
│  - loadRecentActivity()    │  - validateForm()              │
│  - validatePassword()      │                                │
├─────────────────────────────────────────────────────────────┤
│                      Backend (FastAPI)                       │
├─────────────────────────────────────────────────────────────┤
│  app/routers/users.py (NEW)                                 │
│  - GET /api/users/me/profile - Get user profile            │
│  - PUT /api/users/me/profile - Update profile              │
│  - PUT /api/users/me/password - Change password            │
│  - GET /api/users/me/activity - Get activity history       │
│  - GET /api/users/me/settings - Get settings               │
│  - PUT /api/users/me/settings - Update settings            │
├─────────────────────────────────────────────────────────────┤
│  app/main.py (MODIFY)                                       │
│  - GET /profile - Render profile page                      │
│  - GET /user-settings - Render settings page               │
├─────────────────────────────────────────────────────────────┤
│                      Database (SQLite)                       │
├─────────────────────────────────────────────────────────────┤
│  users table (EXISTS)      │  user_settings table (NEW)     │
│  - User profile data       │  - User preferences            │
│  audit_logs table (EXISTS) │  - Theme, notifications, etc   │
│  - Activity history        │                                │
└─────────────────────────────────────────────────────────────┘
```

### Database Schema Changes

#### New Table: `user_settings` (Phase 2 - Optional for MVP)

```sql
CREATE TABLE user_settings (
    id INTEGER PRIMARY KEY,
    user_id INTEGER UNIQUE NOT NULL,

    -- Appearance
    theme VARCHAR(20) DEFAULT 'light',  -- light, dark, auto
    compact_mode BOOLEAN DEFAULT FALSE,
    animations_enabled BOOLEAN DEFAULT TRUE,
    font_size INTEGER DEFAULT 100,  -- percentage (80-120)
    high_contrast BOOLEAN DEFAULT FALSE,
    reduce_motion BOOLEAN DEFAULT FALSE,

    -- Notifications (Phase 2)
    email_notifications BOOLEAN DEFAULT TRUE,
    app_notifications BOOLEAN DEFAULT TRUE,
    notification_sound BOOLEAN DEFAULT TRUE,
    alert_preferences JSON,

    -- Session (Phase 2)
    session_timeout INTEGER DEFAULT 480,  -- minutes
    auto_logout_browser_close BOOLEAN DEFAULT FALSE,

    -- Privacy (Phase 2)
    activity_tracking BOOLEAN DEFAULT TRUE,
    audit_log_visibility VARCHAR(20) DEFAULT 'own',  -- own, all, none

    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
```

**Note**: For MVP (Phase 1), we can store theme preference in localStorage on frontend only.

### File Structure

```
app/
├── routers/
│   ├── users.py (NEW) ───────────────── User-specific endpoints
│   └── auth.py (EXISTING) ──────────── Authentication endpoints
├── templates/
│   ├── pages/
│   │   ├── profile.html (NEW) ───────── User profile page
│   │   └── user-settings.html (NEW) ── User settings page
│   └── layouts/
│       └── sidebar_layout.html ──────── Base layout (existing)
├── static/
│   └── js/
│       ├── profile.js (NEW) ─────────── Profile page logic
│       └── user-settings.js (NEW) ───── Settings page logic
└── main.py (MODIFY) ─────────────────── Add page routes
```

---

## 🛠️ Implementation Plan

### Phase 1: MVP (Essential Features) - 8-10 hours

#### Sprint 1.1: Backend API Setup (2-3 hours)

**Task 1.1.1: Create User Router** (45 mins)

- [ ] Create `app/routers/users.py`
- [ ] Set up router with prefix `/api/users`
- [ ] Add authentication dependency helper
- [ ] Import necessary models and utilities

**Task 1.1.2: Implement Profile Endpoints** (1 hour)

- [ ] GET `/api/users/me/profile` - Get current user profile
  - Returns: user data, profile info, account status
- [ ] PUT `/api/users/me/profile` - Update email and full_name
  - Validation: email format, uniqueness
  - Returns: updated user data

**Task 1.1.3: Implement Password Change Endpoint** (1 hour)

- [ ] PUT `/api/users/me/password`
  - Input: current_password, new_password, confirm_password
  - Validation: current password correct, new password strength, passwords match
  - Update: password_hash, last_password_change
  - Returns: success message

**Task 1.1.4: Implement Activity Endpoint** (30 mins)

- [ ] GET `/api/users/me/activity`
  - Query audit_logs for current user
  - Limit to last 10 actions
  - Sort by timestamp DESC
  - Returns: action list with formatted data

#### Sprint 1.2: Profile Page Frontend (3-4 hours)

**Task 1.2.1: Create Profile Page Template** (1.5 hours)

- [ ] Create `app/templates/pages/profile.html`
- [ ] Extend `sidebar_layout.html`
- [ ] Build profile header section
- [ ] Build account information form
- [ ] Build password change form
- [ ] Build recent activity section
- [ ] Apply March Horizon styling
- [ ] Add dark theme support

**Task 1.2.2: Create Profile JavaScript** (1.5 hours)

- [ ] Create `app/static/js/profile.js`
- [ ] Implement `loadUserProfile()` function
- [ ] Implement `updateProfile()` function
- [ ] Implement `changePassword()` function
- [ ] Implement `loadRecentActivity()` function
- [ ] Add password strength validation
- [ ] Add form validation
- [ ] Add error handling

**Task 1.2.3: Add Profile Route** (15 mins)

- [ ] Update `app/main.py`
- [ ] Add GET `/profile` route
- [ ] Render profile.html template

#### Sprint 1.3: Settings Page Frontend (3-4 hours)

**Task 1.3.1: Create Settings Page Template** (1.5 hours)

- [ ] Create `app/templates/pages/user-settings.html`
- [ ] Extend `sidebar_layout.html`
- [ ] Build appearance settings section
- [ ] Build accessibility settings section
- [ ] Apply March Horizon styling
- [ ] Add dark theme support

**Task 1.3.2: Create Settings JavaScript** (1.5 hours)

- [ ] Create `app/static/js/user-settings.js`
- [ ] Implement `loadSettings()` from localStorage
- [ ] Implement `updateSettings()` to localStorage
- [ ] Implement `applyTheme()` function
- [ ] Implement `applyFontSize()` function
- [ ] Implement `applyCompactMode()` function
- [ ] Add auto-save functionality
- [ ] Add reset to defaults

**Task 1.3.3: Add Settings Route** (15 mins)

- [ ] Update `app/main.py`
- [ ] Add GET `/user-settings` route
- [ ] Render user-settings.html template

### Phase 2: Enhanced Features (Phase 2 - Future) - 4-5 hours

#### Sprint 2.1: Settings Backend (2-3 hours)

- [ ] Create `user_settings` database table
- [ ] Implement GET `/api/users/me/settings`
- [ ] Implement PUT `/api/users/me/settings`
- [ ] Migrate localStorage settings to database
- [ ] Add notification preferences
- [ ] Add session management

#### Sprint 2.2: Advanced Features (2 hours)

- [ ] Login history display
- [ ] Active sessions list with revoke
- [ ] Email change with verification
- [ ] Account deletion request
- [ ] Export personal data (GDPR)

---

## 🔌 API Endpoints

### Profile Endpoints

#### GET `/api/users/me/profile`

**Description**: Get current user's profile information  
**Authentication**: Required (cookie)  
**Request**: None

**Response** (200 OK):

```json
{
  "id": 1,
  "username": "bhenry",
  "email": "bhenry@example.com",
  "full_name": "Bob Henry",
  "profile_id": 1,
  "profile_name": "Administrator",
  "is_admin": true,
  "is_active": true,
  "is_locked": false,
  "created_at": "2025-01-15T10:30:00Z",
  "last_login": "2025-10-14T08:45:00Z",
  "last_password_change": "2025-09-01T12:00:00Z"
}
```

#### PUT `/api/users/me/profile`

**Description**: Update user's profile (email, full_name)  
**Authentication**: Required  
**Request Body**:

```json
{
  "email": "new.email@example.com",
  "full_name": "Robert Henry"
}
```

**Response** (200 OK):

```json
{
  "success": true,
  "message": "Profile updated successfully",
  "user": {
    /* updated user object */
  }
}
```

**Errors**:

- 400: Invalid email format
- 409: Email already exists
- 401: Not authenticated

#### PUT `/api/users/me/password`

**Description**: Change user's password  
**Authentication**: Required  
**Request Body**:

```json
{
  "current_password": "OldPass123!",
  "new_password": "NewPass456!",
  "confirm_password": "NewPass456!"
}
```

**Response** (200 OK):

```json
{
  "success": true,
  "message": "Password changed successfully"
}
```

**Errors**:

- 400: Passwords don't match
- 400: Password doesn't meet requirements
- 401: Current password incorrect
- 401: Not authenticated

#### GET `/api/users/me/activity`

**Description**: Get user's recent activity (last 10 actions)  
**Authentication**: Required  
**Query Parameters**:

- `limit` (optional, default: 10, max: 50)

**Response** (200 OK):

```json
{
  "activity": [
    {
      "id": 123,
      "action": "update_vertical",
      "resource_type": "vertical",
      "resource_id": "CVS",
      "timestamp": "2025-10-14T14:30:00Z",
      "status": "success",
      "ip_address": "192.168.1.100"
    },
    {
      "id": 122,
      "action": "login",
      "resource_type": null,
      "resource_id": null,
      "timestamp": "2025-10-14T08:45:00Z",
      "status": "success",
      "ip_address": "192.168.1.100"
    }
  ]
}
```

### Settings Endpoints (Phase 2)

#### GET `/api/users/me/settings`

**Description**: Get user's settings  
**Authentication**: Required  
**Response** (200 OK):

```json
{
  "theme": "dark",
  "compact_mode": false,
  "animations_enabled": true,
  "font_size": 100,
  "high_contrast": false,
  "reduce_motion": false,
  "email_notifications": true,
  "app_notifications": true
}
```

#### PUT `/api/users/me/settings`

**Description**: Update user's settings  
**Authentication**: Required  
**Request Body**: (partial updates supported)

```json
{
  "theme": "dark",
  "font_size": 110
}
```

**Response** (200 OK):

```json
{
  "success": true,
  "message": "Settings updated successfully",
  "settings": {
    /* all settings */
  }
}
```

---

## 🎨 UI/UX Design

### Profile Page Wireframe

```
┌───────────────────────────────────────────────────────────────┐
│ [Sidebar]  USER PROFILE                              [Theme]  │
├───────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │  [👤] Bob Henry                              [Active ✓]  │ │
│  │       Administrator                                      │ │
│  └─────────────────────────────────────────────────────────┘ │
│                                                               │
│  ┌─────────────── ACCOUNT INFORMATION ────────────────────┐  │
│  │                                                         │  │
│  │  Username: bhenry (read-only)                          │  │
│  │                                                         │  │
│  │  Email:       [bhenry@example.com          ]          │  │
│  │                                                         │  │
│  │  Full Name:   [Bob Henry                   ]          │  │
│  │                                                         │  │
│  │  Profile:     [Administrator] (read-only)              │  │
│  │                                                         │  │
│  │  Created:     January 15, 2025 (read-only)             │  │
│  │  Last Login:  2 hours ago (read-only)                  │  │
│  │                                                         │  │
│  │              [Cancel]  [Save Changes]                   │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                               │
│  ┌─────────────── CHANGE PASSWORD ─────────────────────────┐ │
│  │                                                         │  │
│  │  Current Password:  [****************] 👁             │  │
│  │                                                         │  │
│  │  New Password:      [****************] 👁             │  │
│  │  [████████░░] Strong                                   │  │
│  │  ✓ 8+ characters  ✓ Uppercase  ✓ Lowercase            │  │
│  │  ✓ Number  ✓ Special character                        │  │
│  │                                                         │  │
│  │  Confirm Password:  [****************] 👁             │  │
│  │                                                         │  │
│  │              [Cancel]  [Change Password]                │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                               │
│  ┌─────────────── RECENT ACTIVITY ─────────────────────────┐ │
│  │                                                         │  │
│  │  • Updated vertical 'CVS'               2 hours ago     │  │
│  │  • Created terminal FL001_Register3     5 hours ago     │  │
│  │  • Logged in                            8 hours ago     │  │
│  │  • Modified system settings             1 day ago       │  │
│  │  • Deleted user 'testuser'              2 days ago      │  │
│  │                                                         │  │
│  │  [View Full History →]                                  │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                               │
└───────────────────────────────────────────────────────────────┘
```

### Settings Page Wireframe

```
┌───────────────────────────────────────────────────────────────┐
│ [Sidebar]  USER SETTINGS                             [Theme]  │
├───────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌─────────────── APPEARANCE ──────────────────────────────┐ │
│  │                                                         │  │
│  │  Theme:         [Light ▼]     Preview: [Light card]   │  │
│  │                                                         │  │
│  │  Compact Mode:  [Toggle ○]    Reduces spacing         │  │
│  │                                                         │  │
│  │  Animations:    [Toggle ●]    Smooth transitions      │  │
│  │                                                         │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                               │
│  ┌─────────────── ACCESSIBILITY ────────────────────────────┐│
│  │                                                         │  │
│  │  Font Size:     [────●────]    100%                    │  │
│  │                 80%          120%                       │  │
│  │                                                         │  │
│  │  High Contrast: [Toggle ○]    Improves readability    │  │
│  │                                                         │  │
│  │  Reduce Motion: [Toggle ○]    Less animations         │  │
│  │                                                         │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                               │
│  ┌─────────────── NOTIFICATIONS (Phase 2) ─────────────────┐ │
│  │                                                         │  │
│  │  Email Notifications:     [Toggle ●]                   │  │
│  │  In-App Notifications:    [Toggle ●]                   │  │
│  │  Notification Sound:      [Toggle ○]                   │  │
│  │                                                         │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                               │
│            [Reset to Defaults]      [Save Settings]          │
│                                                               │
└───────────────────────────────────────────────────────────────┘
```

### Color Scheme (March Horizon)

**Profile Page Colors**:

- Profile header: Gradient background (Masitee Blue to Cyan)
- Active badge: Persian Green (#1F9987)
- Activity items:
  - CREATE: Persian Green (#1F9987)
  - UPDATE: Cyan (#00AEEF)
  - DELETE: Red Orange (#DD1C1A)
  - ACCESS: Amber (#FFC40C)

**Settings Page Colors**:

- Toggle switches: Persian Green when ON, gray when OFF
- Slider thumb: Masitee Blue (#0067AB)
- Preview cards: Match selected theme

**Common Elements**:

- Primary buttons: Masitee Blue (#0067AB)
- Success messages: Persian Green (#1F9987)
- Error messages: Red Orange (#DD1C1A)
- Info messages: Cyan (#00AEEF)

---

## 🧪 Testing Strategy

### Manual Testing Checklist

#### Profile Page Tests

**Profile Loading**:

- [ ] Page loads without errors
- [ ] User data displays correctly
- [ ] Profile badge shows correct profile name
- [ ] Created date formats correctly
- [ ] Last login shows relative time
- [ ] Dark theme applies correctly

**Profile Update**:

- [ ] Email field is editable
- [ ] Full name field is editable
- [ ] Username field is read-only
- [ ] Email validation works (invalid format shows error)
- [ ] Save button only enabled when changes made
- [ ] Success toast shows after save
- [ ] Error toast shows if email already exists
- [ ] Form resets after successful save
- [ ] Changes reflect in dropdown immediately

**Password Change**:

- [ ] All password fields work (show/hide toggle)
- [ ] Current password validation works
- [ ] New password strength indicator updates
- [ ] Password requirements check (8 chars, uppercase, lowercase, number, special)
- [ ] Confirm password match validation
- [ ] Success toast shows after change
- [ ] Error toast shows if current password wrong
- [ ] Form clears after successful change
- [ ] User remains logged in after change

**Recent Activity**:

- [ ] Last 10 activities display
- [ ] Activity items color-coded correctly
- [ ] Timestamps show relative time
- [ ] "View Full History" link works (if permission)
- [ ] Empty state shows if no activity

#### Settings Page Tests

**Appearance Settings**:

- [ ] Theme dropdown shows current selection
- [ ] Theme change applies immediately
- [ ] Theme persists after page reload
- [ ] Theme syncs across all pages
- [ ] Compact mode toggle works
- [ ] Animations toggle works
- [ ] Settings save to localStorage

**Accessibility Settings**:

- [ ] Font size slider works (80-120%)
- [ ] Font size applies immediately
- [ ] High contrast mode toggle works
- [ ] Reduce motion toggle works
- [ ] Settings persist after reload

**Form Behavior**:

- [ ] Auto-save indicator shows
- [ ] Reset to defaults works
- [ ] Success toast shows after save
- [ ] Settings apply without page refresh

### Responsive Testing

- [ ] Desktop (1920x1080): Full layout
- [ ] Laptop (1366x768): Adapted layout
- [ ] Tablet (768x1024): Single column
- [ ] Mobile (375x667): Stacked cards

### Browser Testing

- [ ] Chrome/Edge: Full functionality
- [ ] Firefox: Full functionality
- [ ] Safari: Full functionality

### Accessibility Testing

- [ ] Keyboard navigation works
- [ ] Tab order is logical
- [ ] Focus indicators visible
- [ ] Screen reader announces form labels
- [ ] ARIA labels present
- [ ] Color contrast passes WCAG AA

---

## ✅ Success Criteria

### Must Have (MVP - Phase 1)

✅ **Functionality**:

- [ ] Profile page loads and displays user data correctly
- [ ] Email and full name can be updated
- [ ] Password can be changed with proper validation
- [ ] Recent activity displays last 10 actions
- [ ] Settings page loads and displays current preferences
- [ ] Theme can be changed and persists
- [ ] Accessibility settings apply immediately

✅ **Design**:

- [ ] Pages use March Horizon design system
- [ ] Dark theme support works on both pages
- [ ] Responsive design works on all screen sizes
- [ ] Components consistent with existing pages

✅ **Security**:

- [ ] Password change requires current password
- [ ] Password strength validated on backend
- [ ] Email uniqueness enforced
- [ ] CSRF protection enabled
- [ ] Input sanitized

✅ **User Experience**:

- [ ] Toast notifications for all actions
- [ ] Inline validation with clear error messages
- [ ] Auto-save for settings
- [ ] Loading states for async operations
- [ ] Keyboard accessible

### Nice to Have (Phase 2)

⏳ **Enhanced Features**:

- [ ] Login history display
- [ ] Active sessions management
- [ ] Email change requires verification
- [ ] Notification preferences backend
- [ ] Session timeout settings
- [ ] Export personal data (GDPR)

---

## 📦 Deliverables

### Phase 1 MVP

**Backend**:

1. `app/routers/users.py` - User-specific API endpoints
2. Modified `app/main.py` - Added profile and settings routes

**Frontend**:

1. `app/templates/pages/profile.html` - Profile page template
2. `app/templates/pages/user-settings.html` - Settings page template
3. `app/static/js/profile.js` - Profile page JavaScript
4. `app/static/js/user-settings.js` - Settings page JavaScript

**Documentation**:

1. `ISSUE_38_IMPLEMENTATION_COMPLETE.md` - Feature completion doc
2. Updated `ISSUES_TRACKER.md` - Mark Issue #38 complete
3. API endpoint documentation in code comments

### Phase 2 Enhancements (Future)

1. `user_settings` database table migration
2. Settings backend API endpoints
3. Login history feature
4. Active sessions management
5. Email verification flow
6. GDPR compliance features

---

## 🚀 Next Steps

1. **Review this plan** - Confirm requirements and design
2. **Start Sprint 1.1** - Backend API setup
3. **Progress to Sprint 1.2** - Profile page frontend
4. **Complete Sprint 1.3** - Settings page frontend
5. **Test thoroughly** - Manual testing checklist
6. **Document completion** - Create completion document
7. **Update tracker** - Mark Issue #38 complete
8. **Commit and push** - Git commit with descriptive message

---

## 💡 Implementation Notes

### Password Strength Validation

```python
import re

def validate_password_strength(password: str) -> tuple[bool, list[str]]:
    """
    Validate password meets strength requirements
    Returns: (is_valid, list_of_errors)
    """
    errors = []

    if len(password) < 8:
        errors.append("Password must be at least 8 characters")

    if not re.search(r'[A-Z]', password):
        errors.append("Password must contain at least one uppercase letter")

    if not re.search(r'[a-z]', password):
        errors.append("Password must contain at least one lowercase letter")

    if not re.search(r'\d', password):
        errors.append("Password must contain at least one number")

    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        errors.append("Password must contain at least one special character")

    return (len(errors) == 0, errors)
```

### LocalStorage Settings Structure

```javascript
// user-settings.js
const DEFAULT_SETTINGS = {
  theme: "light",
  compact_mode: false,
  animations_enabled: true,
  font_size: 100,
  high_contrast: false,
  reduce_motion: false,
};

function loadSettings() {
  const saved = localStorage.getItem("user_settings");
  return saved ? JSON.parse(saved) : DEFAULT_SETTINGS;
}

function saveSettings(settings) {
  localStorage.setItem("user_settings", JSON.stringify(settings));
  applySettings(settings);
}

function applySettings(settings) {
  // Apply theme
  document.body.classList.toggle("dark-theme", settings.theme === "dark");

  // Apply font size
  document.documentElement.style.fontSize = `${settings.font_size}%`;

  // Apply compact mode
  document.body.classList.toggle("compact-mode", settings.compact_mode);

  // Apply high contrast
  document.body.classList.toggle("high-contrast", settings.high_contrast);

  // Apply reduce motion
  if (settings.reduce_motion) {
    document.body.style.setProperty("--transition-duration", "0s");
  } else {
    document.body.style.removeProperty("--transition-duration");
  }
}
```

### Relative Time Formatting

```javascript
function formatRelativeTime(timestamp) {
  const now = new Date();
  const past = new Date(timestamp);
  const diffMs = now - past;
  const diffSecs = Math.floor(diffMs / 1000);
  const diffMins = Math.floor(diffSecs / 60);
  const diffHours = Math.floor(diffMins / 60);
  const diffDays = Math.floor(diffHours / 24);

  if (diffSecs < 60) return "just now";
  if (diffMins < 60) return `${diffMins} minute${diffMins > 1 ? "s" : ""} ago`;
  if (diffHours < 24) return `${diffHours} hour${diffHours > 1 ? "s" : ""} ago`;
  if (diffDays < 7) return `${diffDays} day${diffDays > 1 ? "s" : ""} ago`;

  // Format as date for older entries
  return past.toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
  });
}
```

---

**Planning Complete** ✅  
**Ready to Start Implementation**: YES  
**Estimated Completion**: 8-10 hours (MVP Phase 1)  
**Next Action**: Begin Sprint 1.1 - Backend API Setup
