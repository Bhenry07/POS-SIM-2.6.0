---
name: Implement User Audit Log System
about: Build comprehensive audit logging system to track all user actions in the application
title: "[FEATURE] User Audit Log System"
labels: feature, security, audit, march-horizon, high-priority
assignees: ''
---

## 📝 Issue Description

Implement a comprehensive audit logging system that captures and stores all user actions in the application, with a viewer interface for searching, filtering, and analyzing user activity.

## 📋 Priority & Effort

- **Priority**: HIGH 🔴
- **Effort**: 15-20 hours
- **Epic**: March Horizon UI/UX Overhaul (v2.1.0)
- **Sprint**: Sprint 4 (Week 7-8)

## 🎯 Objectives

Build a complete audit system that:
1. Automatically captures all user actions
2. Stores detailed audit logs with context
3. Provides searchable, filterable audit log viewer
4. Enables compliance and security monitoring
5. Helps troubleshoot issues by showing what users did

## ✅ Tasks

### Database Implementation
- [ ] Create `audit_logs` table with schema:
  - id (UUID/INT primary key)
  - timestamp (ISO8601)
  - user_id (INT)
  - username (STRING)
  - action_type (ENUM: CREATE, UPDATE, DELETE, LOGIN, LOGOUT, ACCESS, EXECUTE)
  - resource_type (STRING: USER, PROFILE, VERTICAL, TERMINAL, CONFIG, etc.)
  - resource_id (STRING)
  - resource_name (STRING)
  - changes (JSON: old_value, new_value for each field)
  - ip_address (STRING)
  - user_agent (STRING)
  - status (ENUM: SUCCESS, FAILURE)
  - error_message (STRING, nullable)
- [ ] Add indexes on frequently queried columns (timestamp, user_id, action_type, resource_type)
- [ ] Implement database cleanup job (archive logs older than 90 days)

### Audit Event Capture - Authentication Events
- [ ] Capture user login (success and failure)
- [ ] Capture user logout
- [ ] Capture failed login attempts (with count)
- [ ] Capture password changes
- [ ] Capture session timeout events
- [ ] Capture token refresh events

### Audit Event Capture - User Management
- [ ] Capture user creation (with initial profile)
- [ ] Capture user updates (track field changes)
- [ ] Capture user deletion
- [ ] Capture user activation/deactivation
- [ ] Capture user profile assignment changes

### Audit Event Capture - Profile & Permissions
- [ ] Capture profile creation
- [ ] Capture profile updates (track permission changes)
- [ ] Capture profile deletion
- [ ] Capture permission changes (added/removed)

### Audit Event Capture - Vertical Management
- [ ] Capture vertical creation (with all settings)
- [ ] Capture vertical updates (track changes)
- [ ] Capture vertical deletion
- [ ] Capture vertical start/stop actions

### Audit Event Capture - Terminal Management
- [ ] Capture terminal creation
- [ ] Capture terminal updates (track changes)
- [ ] Capture terminal deletion
- [ ] Capture terminal start/stop actions
- [ ] Capture video file assignment changes

### Audit Event Capture - Configuration Changes
- [ ] Capture system settings changes (with old/new values)
- [ ] Capture vertical configuration changes
- [ ] Capture transaction settings changes
- [ ] Capture RTSP settings changes

### Audit Event Capture - Catalog & Products
- [ ] Capture catalog uploads
- [ ] Capture product additions/updates/deletions
- [ ] Capture catalog imports/exports

### Audit Event Capture - Bad Actor Configuration
- [ ] Capture bad actor profile creation/updates/deletion
- [ ] Capture bad actor enable/disable actions
- [ ] Capture bad actor schedule changes

### Audit Event Capture - File Operations
- [ ] Capture file uploads (video files, configs, etc.)
- [ ] Capture file deletions
- [ ] Capture file downloads

### Audit Event Capture - Stream Management
- [ ] Capture stream start actions
- [ ] Capture stream stop actions
- [ ] Capture stream configuration changes

### Audit Event Capture - Transaction Control
- [ ] Capture transaction simulation start
- [ ] Capture transaction simulation stop
- [ ] Capture transaction control configuration changes

### Middleware Implementation
- [ ] Create audit logging middleware
- [ ] Intercept all state-changing requests (POST, PUT, DELETE, PATCH)
- [ ] Extract user info from session/token
- [ ] Extract IP address and user agent
- [ ] Determine action type based on endpoint
- [ ] Capture request body (sanitized - remove sensitive data)
- [ ] Store audit log asynchronously (don't block requests)

### Audit Log Viewer - Frontend UI
- [ ] Create `/audit-logs` page with March Horizon layout
- [ ] Design filter bar with multiple filter options
- [ ] Create audit log table with color-coded actions
- [ ] Build audit log details modal
- [ ] Add export functionality
- [ ] Style with March Horizon theme

### Filter & Search System
- [ ] Date range picker (start date, end date)
- [ ] User selector dropdown (multi-select)
- [ ] Action type filter (CREATE, UPDATE, DELETE, LOGIN, LOGOUT, ACCESS)
- [ ] Resource type filter (USER, PROFILE, VERTICAL, TERMINAL, CONFIG, etc.)
- [ ] Status filter (SUCCESS, FAILURE)
- [ ] Search box (free text search in resource names and changes)
- [ ] Quick filters: "My actions", "Today", "This week", "Failed actions"
- [ ] Clear all filters button

### Audit Log Table
- [ ] Columns: Timestamp, User, Action, Resource, Status, Details
- [ ] Sortable columns (click header to sort)
- [ ] Pagination (25, 50, 100, 250 per page)
- [ ] Color-coded action badges:
  - 🟢 CREATE (green)
  - 🔵 UPDATE (blue)
  - 🔴 DELETE (red)
  - 🟡 ACCESS (yellow)
  - ⚪ LOGIN/LOGOUT (gray)
- [ ] Status icons (✅ success, ❌ failure)
- [ ] Row hover effects
- [ ] Click row to open details modal

### Audit Log Details Modal
- [ ] Log header (ID, timestamp, status badge)
- [ ] User information (username, ID, IP, user agent)
- [ ] Action details (action type, resource type, resource ID, resource name)
- [ ] Changes section (show old value → new value for each field)
  - Format as diff view (red for removed, green for added)
- [ ] Error message (if status is FAILURE)
- [ ] Related logs section (other actions on same resource)
- [ ] Copy log ID button
- [ ] Export this log button
- [ ] Close button

### Export Functionality
- [ ] Export to CSV button
- [ ] Export to JSON button
- [ ] Export current filtered results
- [ ] Include all columns or selected columns
- [ ] Generate filename with timestamp
- [ ] Support large exports (10K+ rows)

### Backend API
- [ ] Create `/api/audit-logs/search` endpoint
  - Support all filter parameters
  - Implement pagination
  - Support sorting
  - Return total count
- [ ] Create `/api/audit-logs/{id}` endpoint for details
- [ ] Create `/api/audit-logs/export` endpoint
- [ ] Create `/api/audit-logs/stats` endpoint (counts by action type, user, etc.)
- [ ] Implement audit logging service
- [ ] Add proper error handling

### Security & Permissions
- [ ] Require admin permission to view audit logs
- [ ] Sanitize sensitive data before logging (passwords, tokens, PII)
- [ ] Prevent audit log tampering (immutable once written)
- [ ] Log access to audit logs (meta-audit)
- [ ] Implement rate limiting on export

## 📦 Deliverables

- [ ] `audit_logs` database table created
- [ ] Audit event capture for all 16 categories
- [ ] Middleware automatically captures actions
- [ ] Audit log viewer page fully implemented
- [ ] Filter and search system functional
- [ ] Export functionality working
- [ ] Backend API endpoints created
- [ ] March Horizon styling applied

## ✨ Acceptance Criteria

- [ ] All user actions are captured in audit logs
- [ ] Audit logs include complete context (who, what, when, where, old/new values)
- [ ] Audit log viewer displays logs correctly
- [ ] Can filter by user, action type, resource type, date range, status
- [ ] Search functionality works across resource names and changes
- [ ] Details modal shows complete log information including changes
- [ ] Export to CSV/JSON works correctly
- [ ] Color-coding makes different action types easy to distinguish
- [ ] Performance is acceptable with 100K+ audit logs
- [ ] March Horizon theme applied consistently
- [ ] Works in light and dark modes
- [ ] Only authorized users can access audit logs

## 💻 Technical Implementation

### Audit Log Data Model
```python
{
  "id": "uuid",
  "timestamp": "2025-10-12T14:30:45.123Z",
  "user_id": 1,
  "username": "admin",
  "action_type": "UPDATE",
  "resource_type": "USER",
  "resource_id": "5",
  "resource_name": "jdoe",
  "changes": {
    "email": {
      "old": "john@old.com",
      "new": "john@new.com"
    },
    "profile_id": {
      "old": 1,
      "new": 2
    }
  },
  "ip_address": "192.168.1.100",
  "user_agent": "Mozilla/5.0...",
  "status": "SUCCESS",
  "error_message": null
}
```

### Middleware Pseudocode
```python
@app.middleware("http")
async def audit_logging_middleware(request: Request, call_next):
    # Skip GET requests and certain endpoints
    if request.method in ["POST", "PUT", "DELETE", "PATCH"]:
        user = get_current_user(request)
        ip = request.client.host
        user_agent = request.headers.get("user-agent")
        
        # Capture request
        body = await request.body()
        
        # Process request
        response = await call_next(request)
        
        # Log action (async, non-blocking)
        await log_audit_event(
            user=user,
            action=determine_action(request),
            resource=determine_resource(request),
            changes=extract_changes(body),
            ip=ip,
            user_agent=user_agent,
            status="SUCCESS" if response.status_code < 400 else "FAILURE"
        )
    
    return response
```

### Performance Considerations
- Write audit logs asynchronously (don't block requests)
- Use bulk inserts for multiple logs
- Index frequently queried columns
- Archive old logs periodically
- Cache user/resource lookups

## 🔗 Dependencies

- Depends on: Design System Cut Sheet (#1)
- Depends on: Authentication system (for user context)

## 📝 Notes

- **Privacy**: Don't log sensitive data (passwords, tokens, credit card numbers)
- **Compliance**: Audit logs may be required for compliance (SOC 2, HIPAA, etc.)
- **Retention**: Define retention policy (e.g., keep logs for 90 days, then archive)
- **Immutability**: Audit logs should be immutable (cannot be edited or deleted by users)
- **Performance**: Ensure logging doesn't significantly impact app performance

## 🔗 Related Issues

- Epic: #[March Horizon UI/UX Overhaul]
- Part of: User Audit Log System
- Related: #7 (System Logs - different from user audit logs)
- Related: User Management system

---

**Files to Create**:
- `/app/templates/audit_logs.html` (new)
- `/app/routers/audit.py` (new)
- `/app/models/audit.py` (new)
- `/app/services/audit_service.py` (new)
- `/app/middleware/audit_middleware.py` (new)
- `/app/static/js/audit_logs.js` (new)
- **Database Migration**: Create audit_logs table
- **Branch**: `feature/audit-logging`
