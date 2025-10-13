---
name: Build User Profile and User Settings Pages
about: Create user profile page for account info and user settings page for preferences
title: "[FEATURE] User Profile & Settings Pages"
labels: feature, user-management, march-horizon, medium-priority
assignees: ""
---

## 👤 Issue Description

Implement user profile and user settings pages to allow users to manage their account information, change passwords, and configure personal preferences.

## 📋 Priority & Effort

- **Priority**: MEDIUM 🟡
- **Effort**: 12-15 hours
- **Epic**: March Horizon UI/UX Overhaul (v2.1.0)
- **Sprint**: Sprint 5 (Week 9-10)

## 🎯 Objectives

Build two pages:

1. **User Profile Page** (`/profile`) - View and edit account information, change password, see recent activity
2. **User Settings Page** (`/user-settings`) - Configure appearance, notifications, session, privacy, and accessibility preferences

## ✅ Tasks

### 👤 User Profile Page Implementation

#### Page Setup

- [ ] Create `/profile` route
- [ ] Create `user_profile.html` template extending March Horizon sidebar layout
- [ ] Set page icon and title
- [ ] Style with March Horizon theme

#### Profile Header Section

- [ ] Display user avatar/profile picture
  - Default avatar if no custom picture
  - Upload new avatar button (future enhancement)
- [ ] Display full name (large, prominent)
- [ ] Display username below name
- [ ] Display role/profile badge (colored, styled)
- [ ] Display account status indicator (active/inactive)

#### Account Information Section

- [ ] **Username Field**
  - Display only (read-only)
  - Cannot be changed
- [ ] **Email Field**
  - Editable text input
  - Email validation
  - Save button
  - Success/error feedback
- [ ] **Full Name Field**
  - Editable text input
  - Required field validation
  - Save button
  - Success/error feedback
- [ ] **Profile/Role Display**
  - Show current profile name
  - Badge with profile color
  - Not editable by user (admin only)
- [ ] **Account Status Display**
  - Active/Inactive badge
  - Created date display
  - Last login timestamp
  - Account age (e.g., "Member for 6 months")

#### Change Password Section

- [ ] **Current Password Field**
  - Password input (hidden)
  - Show/hide password toggle
  - Required validation
- [ ] **New Password Field**
  - Password input (hidden)
  - Show/hide password toggle
  - Strength indicator (weak/medium/strong)
  - Requirements list:
    - Minimum 8 characters
    - At least one uppercase letter
    - At least one lowercase letter
    - At least one number
    - At least one special character
- [ ] **Confirm New Password Field**
  - Password input (hidden)
  - Show/hide password toggle
  - Match validation (must match new password)
- [ ] **Password Strength Indicator**
  - Progress bar or meter
  - Color-coded (red/yellow/green)
  - Real-time update as user types
- [ ] **Change Password Button**
  - Validates all fields
  - Shows loading state
  - Success/error notification
  - Logs out user on success (requires re-login)

#### Recent Activity Section

- [ ] **Last 10 Actions Display**
  - Table or list view
  - Columns: Timestamp, Action, Resource
  - Color-coded by action type
  - Click to see details
- [ ] **Login History (Last 10)**
  - Table view
  - Columns: Timestamp, IP Address, User Agent, Status
  - Show successful and failed logins
  - Alert icon for failed attempts
- [ ] **Session History (Last 10)**
  - Table view
  - Columns: Start Time, End Time, Duration, Status
  - Show normal and timeout sessions
- [ ] **View Full Activity Button**
  - Links to audit logs filtered by current user

---

### ⚙️ User Settings Page Implementation

#### Page Setup

- [ ] Create `/user-settings` route
- [ ] Create `user_settings.html` template extending March Horizon sidebar layout
- [ ] Set page icon and title
- [ ] Implement settings tabs or sections
- [ ] Style with March Horizon theme

#### Appearance Settings Section

- [ ] **Theme Preference**
  - Radio buttons or dropdown
  - Options: Light, Dark, Auto (system)
  - Live preview on change
  - Save button
- [ ] **Compact Mode Toggle**
  - Switch/checkbox
  - Reduces padding and spacing
  - Apply immediately on toggle
- [ ] **Animation Preferences**
  - Switch to enable/disable animations
  - Reduces motion for accessibility
  - Apply immediately

#### Notification Settings Section

- [ ] **Email Notifications Toggle**
  - Enable/disable email notifications
  - Sub-options:
    - Transaction alerts
    - System alerts
    - Account security alerts
- [ ] **In-App Notifications Toggle**
  - Enable/disable toast/banner notifications
  - Sub-options:
    - Show on every transaction
    - Show on errors only
    - Show on warnings and errors
- [ ] **Alert Preferences**
  - Sound enabled/disabled
  - Desktop notifications (browser permission required)
  - Notification duration (3s, 5s, 10s)

#### Session Settings Section

- [ ] **Session Timeout Preference**
  - Dropdown or input
  - Options: 15 min, 30 min, 1 hour, 4 hours, 8 hours (default)
  - Note: Admin can override with maximum limit
- [ ] **Remember Me Default**
  - Toggle for default "Remember Me" checkbox state
  - Affects login page default
- [ ] **Multi-Device Sessions**
  - Toggle to allow/disallow concurrent sessions
  - Show active sessions list
  - Revoke session button for each

#### Privacy Settings Section

- [ ] **Activity Tracking Toggle**
  - Enable/disable detailed activity tracking
  - Note: Basic audit logging always occurs
- [ ] **Audit Log Visibility**
  - Option to hide own actions from personal view
  - Doesn't affect admin view

#### Accessibility Settings Section

- [ ] **Font Size Adjustment**
  - Slider or buttons (Small, Medium, Large, Extra Large)
  - Apply to entire app
  - Live preview
- [ ] **High Contrast Mode**
  - Toggle for high contrast theme
  - Overrides theme preference when enabled
  - Increases contrast ratios for WCAG compliance
- [ ] **Screen Reader Support**
  - Toggle to enable enhanced ARIA labels
  - Additional descriptive text for screen readers

#### Settings Features

- [ ] **Auto-Save Indicators**
  - Show "Saving..." spinner
  - Show "Saved" checkmark
  - Show timestamp of last save
- [ ] **Success/Error Notifications**
  - Toast notifications on save success
  - Error messages on save failure
- [ ] **Preview Changes**
  - Live preview for visual settings (theme, font size)
  - Preview button for other settings
- [ ] **Reset to Defaults Option**
  - Button to reset all settings to defaults
  - Confirmation modal before reset
  - Restore default values

---

### Backend API

#### Profile API

- [ ] Create `/api/profile/me` GET endpoint (get current user profile)
- [ ] Create `/api/profile/me` PUT endpoint (update email, full name)
- [ ] Create `/api/profile/password` POST endpoint (change password)
  - Validate current password
  - Hash new password
  - Invalidate all sessions (force re-login)
- [ ] Create `/api/profile/activity` GET endpoint (recent activity)
- [ ] Create `/api/profile/sessions` GET endpoint (active sessions)
- [ ] Create `/api/profile/sessions/{id}` DELETE endpoint (revoke session)

#### Settings API

- [ ] Create `/api/settings/me` GET endpoint (get user settings)
- [ ] Create `/api/settings/me` PUT endpoint (update settings)
- [ ] Create `user_settings` table in database
  - user_id, theme, compact_mode, animations_enabled, etc.
- [ ] Implement settings validation
- [ ] Return settings with API responses (for personalization)

### Database Schema

- [ ] Add `user_settings` table:
  - user_id (FK to users table)
  - theme (light/dark/auto)
  - compact_mode (boolean)
  - animations_enabled (boolean)
  - email_notifications (boolean)
  - inapp_notifications (boolean)
  - session_timeout_minutes (int)
  - remember_me_default (boolean)
  - font_size (string: small/medium/large/xl)
  - high_contrast_mode (boolean)
  - created_at, updated_at

## 📦 Deliverables

- [ ] User Profile page fully implemented
- [ ] User Settings page fully implemented
- [ ] Password change functionality working
- [ ] All settings functional and persist
- [ ] Backend API endpoints created
- [ ] Database schema for settings
- [ ] March Horizon styling applied

## ✨ Acceptance Criteria

### User Profile Page

- [ ] Profile displays current user information correctly
- [ ] Can update email and full name
- [ ] Password change works and requires re-login
- [ ] Password strength indicator works in real-time
- [ ] Recent activity displays correctly
- [ ] March Horizon theme applied consistently
- [ ] Works in light and dark modes

### User Settings Page

- [ ] All settings can be changed and save correctly
- [ ] Settings persist across sessions
- [ ] Theme preference applies immediately
- [ ] Compact mode affects layout correctly
- [ ] Font size adjustment works throughout app
- [ ] Reset to defaults works correctly
- [ ] March Horizon theme applied consistently
- [ ] Works in light and dark modes

### General

- [ ] Both pages are responsive (mobile, tablet, desktop)
- [ ] Auto-save indicators show save status
- [ ] Success/error notifications display correctly
- [ ] All form validations work properly

## 💻 Technical Implementation

### User Settings Data Model

```python
{
  "user_id": 1,
  "theme": "auto",
  "compact_mode": false,
  "animations_enabled": true,
  "email_notifications": true,
  "inapp_notifications": true,
  "session_timeout_minutes": 480,
  "remember_me_default": false,
  "font_size": "medium",
  "high_contrast_mode": false
}
```

### Password Strength Calculation

Use `zxcvbn` library or similar for password strength:

- Score 0-1: Weak (red)
- Score 2-3: Medium (yellow)
- Score 4: Strong (green)

### Settings Application

- Store settings in browser localStorage for immediate access
- Apply settings on page load
- Sync with server on change
- Use CSS variables for theme, font size, etc.

## 🔗 Dependencies

- Depends on: Design System Cut Sheet (#1)
- Depends on: User Management system
- Related: Authentication system

## 📝 Notes

- Password change should trigger logout for security (force re-login with new password)
- Consider adding 2FA setup in future enhancement
- Settings should have sensible defaults
- High contrast mode should meet WCAG AAA standards
- Consider adding profile picture upload in future

## 🔗 Related Issues

- Epic: #[March Horizon UI/UX Overhaul]
- Part of: User Profile & Settings Pages
- Related: #10 (User Audit Log) - for activity display
- Related: User Management

---

**Files to Create**:

- `/app/templates/user_profile.html` (new)
- `/app/templates/user_settings.html` (new)
- `/app/routers/profile.py` (new)
- `/app/routers/settings.py` (new)
- `/app/models/user_settings.py` (new)
- `/app/static/js/user_profile.js` (new)
- `/app/static/js/user_settings.js` (new)
- **Database Migration**: Create user_settings table
- **Branch**: `feature/user-profile-settings`
