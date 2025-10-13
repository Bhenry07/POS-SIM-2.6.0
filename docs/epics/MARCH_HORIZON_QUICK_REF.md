# 🚀 March Horizon UI/UX - Quick Reference

**Created**: October 12, 2025  
**Status**: 📋 READY TO START  
**Effort**: ~200 hours (10-12 weeks)

---

## 📋 TL;DR - What Needs to be Done

### 1. Design System 🎨

- **Create comprehensive design cut sheet** documenting:
  - Colors (Masitee Blue, Cello Navy, Cyan, Persian Green, Amber, Red Orange)
  - Typography (fonts, sizes, weights)
  - Spacing, shadows, borders, animations
  - Component standards

### 2. Page Conversions 🖼️

- **Convert 7 remaining pages** to March Horizon sidebar layout:
  - Dashboard, User Management, Profile Management
  - Automation Workflows, RTSP Streams
  - User Profile Page (NEW), User Settings Page (NEW)

### 3. Debug Console 🛠️

- **Build 4 complete tabs**:
  - **Network Tools**: Ping, traceroute, port scanner, DNS, HTTP tester, bandwidth monitor
  - **Monitoring**: CPU/memory/disk graphs, service health, API metrics, error rates
  - **Transaction Audit**: Log viewer, search, export, statistics, timeline
  - **System Logs**: Live streaming, filtering, color-coded, download

### 4. Metrics System 📈

- **Implement comprehensive tracking**:
  - **Session**: Current time, duration, activity, history
  - **Terminals**: Active count, uptime, health scores, status
  - **RTSP Streams**: Active count, uptime, bandwidth, frame rate, health
  - **Transactions**: Breakdown by type (Sales, Voids, Refunds, Cancellations, Bad Actors)

### 5. User Audit Log 📝

- **Track ALL user actions**:
  - Login/logout, CRUD operations, config changes, file uploads
  - Store: who, what, when, where (IP), old/new values
  - Build viewer with filters, search, export

### 6. Dashboard 🏠

- **Build central command center**:
  - System health, quick stats, real-time activity feed
  - Transaction overview, vertical performance
  - Quick actions, alerts & notifications

### 7. User Pages 👤

- **User Profile Page**: Account info, password change, recent activity
- **User Settings Page**: Appearance, notifications, session, privacy, accessibility

### 8. UI Polish ✨

- **Custom scrollbar** matching March Horizon theme
- **Fix Multi-Vertical layout** to be full height
- **Standardize ALL components**: Modals, forms, tables, buttons, cards, tabs, badges

---

## 🎯 Priority Order

### Week 1-2: Foundation

1. ✅ Create design system cut sheet (**CRITICAL**)
2. ✅ Convert 7 pages to new layout
3. ✅ Custom scrollbar
4. ✅ Multi-vertical height fix

### Week 3-4: Debug Console

5. ✅ Network Tools tab
6. ✅ Monitoring tab
7. ✅ Transaction Audit tab
8. ✅ System Logs tab

### Week 5-6: Metrics

9. ✅ Session metrics
10. ✅ Terminal metrics
11. ✅ RTSP stream metrics
12. ✅ Transaction metrics (all 5 types)

### Week 7-8: Audit & Dashboard

13. ✅ User audit logging system
14. ✅ Audit log viewer
15. ✅ Dashboard (define + build)

### Week 9-10: User Pages & Polish

16. ✅ User profile page
17. ✅ User settings page
18. ✅ Component standardization
19. ✅ Testing & bug fixes

---

## 📊 Task Breakdown

| Phase            | Tasks   | Hours       | Priority    |
| ---------------- | ------- | ----------- | ----------- |
| Design System    | 1       | 6-8         | CRITICAL    |
| Page Conversions | 7       | 21-35       | HIGH        |
| Debug Console    | 35      | 25-30       | HIGH        |
| Metrics System   | 45      | 20-25       | HIGH        |
| Audit Logging    | 25      | 15-20       | HIGH        |
| Dashboard        | 30      | 20-25       | HIGH        |
| User Pages       | 25      | 12-15       | MEDIUM      |
| UI Polish        | 30      | 12-15       | MEDIUM-HIGH |
| **TOTAL**        | **198** | **131-173** | -           |

**Buffer for testing/bugs**: +30-50 hours  
**Grand Total**: **180-220 hours**

---

## 🎨 March Horizon Color Palette

### Primary Colors

```
Masitee Blue:  #0067AB
Cello Navy:    #283762
Cyan:          #00AEEF
Persian Green: #1F9987
Amber:         #FFC40C
Red Orange:    #DD1C1A
```

### Gradients

```css
Purple-Pink: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%)
Blue:        linear-gradient(135deg, rgba(0, 103, 171, 0.1), rgba(0, 174, 239, 0.1))
```

### Backgrounds

```
Light Mode: #ffffff, #f9fafb, #f3f4f6
Dark Mode:  #1a1d23, #2a2d35, #1f2937
```

---

## 🔥 Critical Issues to Address

### From Screenshot Analysis

1. **Multi-Vertical Management**: Inner UI not full height - needs CSS fix
2. **Scrollbar**: Default browser scrollbar - needs custom styling
3. **Missing Debug Tabs**: Only config exists, need 4 more tabs
4. **Missing User Pages**: No profile or settings pages yet
5. **No Audit System**: User actions not tracked
6. **Dashboard Undefined**: Need to define what goes on main dashboard

---

## ✅ Already Completed (v2.0.0)

- ✅ Debug Console page structure
- ✅ Multi-Vertical Management page
- ✅ Login page (glassmorphic design)
- ✅ Settings page
- ✅ Vertical Config Editor
- ✅ Authentication system
- ✅ User management CRUD
- ✅ Profile management

---

## 🚀 Quick Start Commands

```powershell
# Activate environment
.\activate_venv.ps1

# Start all services
.\start_all.ps1

# Access application
# http://localhost:8090

# View current state
# Check Multi-Vertical Management page
# Check Debug Console page
```

---

## 📁 Key Files to Create/Modify

### New Files to Create

- `/docs/MARCH_HORIZON_DESIGN_SYSTEM.md`
- `/app/templates/dashboard.html`
- `/app/templates/user_profile.html`
- `/app/templates/user_settings.html`
- `/app/templates/audit_logs.html`
- `/app/routers/audit.py`
- `/app/routers/metrics.py`
- `/app/routers/debug_tools.py`
- `/app/models/audit.py`
- `/app/static/css/march_horizon_scrollbar.css`

### Files to Modify

- `/app/templates/debug.html` (add 4 new tabs)
- `/app/templates/multi_vertical_management.html` (height fix)
- `/app/templates/user_management.html` (March Horizon update)
- `/app/templates/profile_management.html` (March Horizon update)
- `/app/templates/automation_workflows.html` (March Horizon update)
- `/app/templates/rtsp_streams.html` (March Horizon update)
- `/app/static/css/sidebar_layout.css` (scrollbar, components)

---

## 🎯 Definition of Done

For this epic to be considered complete:

- [ ] All 198 tasks checked off
- [ ] Design system documentation exists and is followed
- [ ] All pages use March Horizon sidebar layout
- [ ] Debug console has 4 working tabs
- [ ] Metrics system tracks sessions, terminals, streams, transactions
- [ ] User audit log captures and displays all actions
- [ ] Dashboard exists with all 7 sections
- [ ] User profile and settings pages work
- [ ] Custom scrollbar on all pages
- [ ] Multi-vertical layout is full height
- [ ] All components standardized (modals, forms, tables, buttons, cards, tabs, badges)
- [ ] Cross-browser testing passed
- [ ] Dark theme works on all pages
- [ ] Documentation updated
- [ ] Release notes written

---

## 💡 Implementation Tips

### Use Existing Patterns

- Extend `sidebar_layout.html` for all pages
- Copy button styles from completed pages
- Reuse card styling from Multi-Vertical Management
- Follow glassmorphism pattern from login page

### WebSocket for Real-Time

- Use for: logs, metrics, activity feeds
- Pattern: `/ws/endpoint` with event-based updates
- Throttle updates to prevent flooding

### Component Reusability

- Create shared CSS classes for buttons, cards, etc.
- Build reusable JavaScript functions for modals, toasts
- Document in design system for consistency

### Testing Strategy

- Test each page on Chrome, Firefox, Edge
- Verify dark theme on each page
- Check responsive design (1080p, 1440p, 4K)
- Test WebSocket connections under load

---

## 🔗 Related Documents

- **Full Epic Details**: `MARCH_HORIZON_UI_EPIC.md`
- **Issue Tracker**: `ISSUES_TRACKER.md`
- **Design System** (to be created): `/docs/MARCH_HORIZON_DESIGN_SYSTEM.md`
- **Release Notes** (when done): `RELEASE_NOTES_v2.1.0.md`

---

**Last Updated**: October 12, 2025  
**Next Review**: Start of Sprint 1
