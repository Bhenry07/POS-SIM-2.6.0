# 🎨 March Horizon UI/UX Epic - Complete Overhaul

**Epic Created**: October 12, 2025  
**Target Release**: v2.1.0 (Q1 2025)  
**Status**: 🔄 IN PROGRESS  
**Total Effort**: 180-220 hours

---

## 🎯 Executive Summary

This epic represents a comprehensive transformation of the POS Simulator UI to the March Horizon design system. The project includes not just visual updates, but significant feature additions including full debug tools, comprehensive metrics tracking, user audit logging, and user management pages.

### Key Objectives

1. **Design Consistency**: Establish and implement the March Horizon design system across all pages
2. **Feature Completeness**: Build out missing functionality indicated in UI mockups
3. **Debug & Monitoring**: Full implementation of debug console with network tools, monitoring, audits, and logs
4. **Metrics & Analytics**: Comprehensive tracking of sessions, terminals, streams, and transactions
5. **User Management**: Complete user audit logging and profile/settings pages
6. **UI/UX Polish**: Fix layout issues, custom scrollbar, and component standardization

---

## 📊 Progress Overview

| Category         | Total Tasks | Completed | In Progress | Not Started | % Complete |
| ---------------- | ----------- | --------- | ----------- | ----------- | ---------- |
| Design System    | 1           | 0         | 0           | 1           | 0%         |
| Page Conversions | 12          | 5         | 0           | 7           | 42%        |
| Debug Console    | 35          | 1         | 0           | 34          | 3%         |
| Metrics System   | 45          | 0         | 0           | 45          | 0%         |
| Audit Logging    | 25          | 0         | 0           | 25          | 0%         |
| Dashboard        | 30          | 0         | 0           | 30          | 0%         |
| User Pages       | 25          | 0         | 0           | 25          | 0%         |
| UI Polish        | 30          | 0         | 0           | 30          | 0%         |
| **TOTAL**        | **203**     | **6**     | **0**       | **197**     | **~3%**    |

---

## 🎨 Phase 1: Design System Foundation

### 1.1 March Horizon Design System Cut Sheet

**Priority**: CRITICAL  
**Effort**: 6-8 hours  
**Status**: ⏳ TODO

**Deliverable**: Complete design system documentation

**Contents**:

- ✅ Color palette (Masitee Blue #0067AB, Cello Navy #283762, Cyan #00AEEF, Persian Green #1F9987, Amber #FFC40C, Red Orange #DD1C1A)
- ✅ Typography system (system font stack, heading sizes, weights)
- ✅ Spacing system (margins, padding scale)
- ✅ Component standards (buttons, cards, forms, tables)
- ✅ Shadow and elevation system
- ✅ Border radius standards
- ✅ Animation/transition guidelines
- ✅ Icon system
- ✅ Responsive breakpoints
- ✅ Dark theme specifications

**File**: `/docs/MARCH_HORIZON_DESIGN_SYSTEM.md`

---

## 🖼️ Phase 2: Page Conversions

### 2.1 Update All Pages to March Horizon Layout

**Total Pages**: 12  
**Completed**: 5 (42%)  
**Remaining**: 7 (58%)

#### ✅ Completed Pages

- Debug Console
- Multi-Vertical Management
- Login Page
- Settings
- Vertical Config Editor

#### ⏳ Pages to Convert

- [ ] **Dashboard** (needs definition first)
- [ ] **User Management** (needs March Horizon update)
- [ ] **Profile Management** (needs March Horizon update)
- [ ] **Automation Workflows**
- [ ] **RTSP Streams**
- [ ] **User Profile Page** (NEW)
- [ ] **User Settings Page** (NEW)

**Requirements for Each Page**:

- Extend `sidebar_layout.html`
- Use proper blocks (page_icon, page_title, top_actions, content, page_styles, page_scripts)
- Apply March Horizon color scheme
- White/light cards with subtle shadows
- Dark theme support
- Glassmorphism effects
- Smooth transitions and hover states
- Responsive design

**Effort per page**: 3-5 hours  
**Total Remaining**: 21-35 hours

---

## 🛠️ Phase 3: Debug Console - Full Build Out

**Priority**: HIGH  
**Total Tasks**: 35  
**Effort**: 25-30 hours

### 3.1 Network Tools Tab

**Tasks**: 10  
**Status**: ⏳ TODO  
**Effort**: 8-10 hours

- [ ] Ping utility
- [ ] Traceroute tool
- [ ] Port scanner
- [ ] DNS lookup
- [ ] HTTP/HTTPS tester
- [ ] WebSocket connection tester
- [ ] Bandwidth monitor
- [ ] Packet capture viewer
- [ ] Connection pool status
- [ ] Active connections list

### 3.2 Monitoring Tab

**Tasks**: 10  
**Status**: ⏳ TODO  
**Effort**: 8-10 hours

- [ ] CPU usage graph (real-time with WebSocket)
- [ ] Memory usage graph
- [ ] Disk I/O monitoring
- [ ] Network throughput graph
- [ ] Active process list
- [ ] Service health checks
- [ ] Database connection pool stats
- [ ] Cache hit/miss rates
- [ ] API response time metrics
- [ ] Error rate graphs

### 3.3 Transaction Audit Tab

**Tasks**: 8  
**Status**: ⏳ TODO  
**Effort**: 6-8 hours

- [ ] Transaction log viewer (filterable table)
- [ ] Search functionality (by ID, terminal, time range)
- [ ] Transaction details modal
- [ ] Export to CSV/JSON
- [ ] Statistics dashboard
- [ ] Timeline visualization
- [ ] Filter by vertical/terminal/operator
- [ ] Status breakdown

### 3.4 System Logs Tab

**Tasks**: 9  
**Status**: ⏳ TODO  
**Effort**: 6-8 hours

- [ ] Live log streaming (WebSocket)
- [ ] Log level filtering (DEBUG, INFO, WARN, ERROR)
- [ ] Search/filter functionality
- [ ] Log file viewer with pagination
- [ ] Download logs button
- [ ] Auto-refresh toggle
- [ ] Color-coded log levels
- [ ] Timestamp filtering
- [ ] Source filtering

---

## 📈 Phase 4: Status Tracking & Metrics

**Priority**: HIGH  
**Total Tasks**: 45  
**Effort**: 20-25 hours

### 4.1 Session Metrics

**Tasks**: 6  
**Effort**: 3-4 hours

- [ ] Current session start time
- [ ] Session duration counter (real-time)
- [ ] User activity tracking
- [ ] Last action timestamp
- [ ] Idle time warning
- [ ] Session history

### 4.2 Terminal Metrics

**Tasks**: 7  
**Effort**: 4-5 hours

- [ ] Active terminals counter (real-time)
- [ ] Terminal uptime per terminal
- [ ] Status indicators (active, idle, offline, error)
- [ ] Terminals by vertical breakdown
- [ ] Terminal health scores
- [ ] Last transaction time
- [ ] Terminal error logs

### 4.3 RTSP Stream Metrics

**Tasks**: 8  
**Effort**: 4-5 hours

- [ ] Active streams counter
- [ ] Stream uptime tracking
- [ ] Stream health status
- [ ] Bandwidth usage per stream
- [ ] Frame rate monitoring
- [ ] Connection quality metrics
- [ ] Streams by vertical breakdown
- [ ] Stream start/stop history

### 4.4 Transaction Metrics Dashboard

**Tasks**: 24  
**Effort**: 8-10 hours

#### Overview Section (5 tasks)

- [ ] Total transactions (today/week/month)
- [ ] Transaction rate (per minute/hour)
- [ ] Average transaction value
- [ ] Peak transaction times graph
- [ ] Transaction success rate

#### Breakdown by Type (19 tasks)

**💰 Sales Transactions** (4 tasks)

- [ ] Count display
- [ ] Total value
- [ ] Average value
- [ ] Trend graph

**❌ Void Transactions** (4 tasks)

- [ ] Count display
- [ ] Total voided value
- [ ] Void rate percentage
- [ ] Top void reasons

**🔄 Refund Transactions** (4 tasks)

- [ ] Count display
- [ ] Total refunded value
- [ ] Refund rate percentage
- [ ] Average refund value

**🚫 Cancellation Transactions** (3 tasks)

- [ ] Count display
- [ ] Cancellation rate
- [ ] Cancellation reasons

**⚠️ Bad Actor Transactions** (4 tasks)

- [ ] Count by actor
- [ ] Total fraudulent value
- [ ] Detection rate
- [ ] Fraud type breakdown

---

## 📝 Phase 5: User Audit Log System

**Priority**: HIGH  
**Total Tasks**: 25  
**Effort**: 15-20 hours

### 5.1 Audit Event Capture

**Tasks**: 16  
**Effort**: 8-10 hours

Events to Track:

- [ ] User login/logout
- [ ] User creation/deletion/modification
- [ ] Profile creation/deletion/modification
- [ ] Permission changes
- [ ] Vertical CRUD operations
- [ ] Terminal CRUD operations
- [ ] Configuration changes (with old/new values)
- [ ] Catalog updates
- [ ] Bad actor configuration changes
- [ ] Settings changes
- [ ] File uploads/deletions
- [ ] Stream start/stop actions
- [ ] Transaction control start/stop
- [ ] Failed login attempts
- [ ] Password changes
- [ ] Session timeout events

### 5.2 Database Implementation

**Tasks**: 1  
**Effort**: 2-3 hours

- [ ] Create audit_logs table with full schema
  - Fields: id, timestamp, user_id, username, action_type, resource_type, resource_id, resource_name, changes (JSON), ip_address, user_agent, status, error_message

### 5.3 Audit Log Viewer Interface

**Tasks**: 8  
**Effort**: 5-7 hours

- [ ] Filterable table (by user, action, resource, date)
- [ ] Search functionality
- [ ] Sortable columns
- [ ] Pagination
- [ ] Detail view modal
- [ ] Export to CSV/JSON
- [ ] Real-time updates
- [ ] Color-coded actions

---

## 🏠 Phase 6: Dashboard Development

**Priority**: HIGH  
**Total Tasks**: 30  
**Effort**: 20-25 hours

### 6.1 Requirements Definition

**Tasks**: 1  
**Effort**: 2-3 hours

- [ ] Define dashboard requirements and wireframe

### 6.2 System Health Overview

**Tasks**: 5  
**Effort**: 3-4 hours

- [ ] System status indicator (green/yellow/red)
- [ ] Server uptime display
- [ ] Current users online
- [ ] Active sessions counter
- [ ] System load average

### 6.3 Quick Stats Grid

**Tasks**: 6  
**Effort**: 2-3 hours

- [ ] Total verticals card
- [ ] Active terminals card
- [ ] Active RTSP streams card
- [ ] Transactions today card
- [ ] Active bad actors card
- [ ] Recent errors card

### 6.4 Real-Time Activity Feed

**Tasks**: 5  
**Effort**: 4-5 hours

- [ ] Recent transactions (last 10)
- [ ] Recent user actions
- [ ] System alerts
- [ ] Stream status changes
- [ ] Terminal status changes

### 6.5 Transaction Overview

**Tasks**: 4  
**Effort**: 3-4 hours

- [ ] Today's transaction graph
- [ ] Transaction breakdown pie chart
- [ ] Peak times heat map
- [ ] Average value trend

### 6.6 Vertical Performance

**Tasks**: 4  
**Effort**: 2-3 hours

- [ ] Verticals ranked by activity
- [ ] Terminal distribution
- [ ] Stream health by vertical
- [ ] Transaction volume by vertical

### 6.7 Quick Actions & Alerts

**Tasks**: 5  
**Effort**: 2-3 hours

- [ ] Quick action buttons (create vertical, view transactions, etc.)
- [ ] System warnings display
- [ ] Failed streams alerts
- [ ] Terminal errors
- [ ] Bad actor detections

---

## 👤 Phase 7: User Profile & Settings Pages

**Priority**: MEDIUM  
**Total Tasks**: 25  
**Effort**: 12-15 hours

### 7.1 User Profile Page

**Tasks**: 13  
**Effort**: 6-8 hours

- [ ] Profile header (avatar, name, role)
- [ ] Username display (read-only)
- [ ] Email field (editable)
- [ ] Full name field (editable)
- [ ] Profile/role badge
- [ ] Account status
- [ ] Created date
- [ ] Last login timestamp
- [ ] Current password field
- [ ] New password field
- [ ] Confirm password field
- [ ] Password strength indicator
- [ ] Recent activity section (last 10 actions)

### 7.2 User Settings Page

**Tasks**: 12  
**Effort**: 6-7 hours

**Appearance Settings** (3 tasks)

- [ ] Theme preference (light/dark/auto)
- [ ] Compact mode toggle
- [ ] Animation preferences

**Notification Settings** (3 tasks)

- [ ] Email notifications toggle
- [ ] In-app notifications toggle
- [ ] Alert preferences

**Session Settings** (3 tasks)

- [ ] Session timeout preference
- [ ] Remember me default
- [ ] Multi-device sessions

**Privacy & Accessibility** (3 tasks)

- [ ] Activity tracking toggle
- [ ] Font size adjustment
- [ ] High contrast mode

---

## 🎨 Phase 8: UI/UX Polish

**Priority**: MEDIUM-HIGH  
**Total Tasks**: 30  
**Effort**: 12-15 hours

### 8.1 Custom Scrollbar

**Tasks**: 1  
**Effort**: 2-3 hours

- [ ] Implement March Horizon themed scrollbar
  - Gradient purple-pink thumb
  - Dark theme support
  - Cross-browser compatibility
  - Smooth scrolling behavior

### 8.2 Multi-Vertical Full Height Fix

**Tasks**: 1  
**Effort**: 2-3 hours

- [ ] Fix content area bottom space
- [ ] Ensure sidebar extends to full height
- [ ] Test on multiple resolutions

### 8.3 Component Standardization

**Tasks**: 28  
**Effort**: 8-10 hours

**Modals** (5 tasks)

- [ ] Consistent header styling
- [ ] Backdrop blur effect
- [ ] Open/close animations
- [ ] March Horizon colors
- [ ] Dark theme support

**Forms** (5 tasks)

- [ ] Label styling
- [ ] Input focus states
- [ ] Validation styling
- [ ] Error message display
- [ ] Success indicators

**Tables** (5 tasks)

- [ ] Hover states
- [ ] Sortable headers
- [ ] Row selection styling
- [ ] Action button consistency
- [ ] Pagination styling

**Buttons** (5 tasks)

- [ ] Variant styles (primary, secondary, success, danger)
- [ ] Hover and active states
- [ ] Loading states
- [ ] Icon buttons
- [ ] Button groups

**Cards** (4 tasks)

- [ ] Shadow/border consistency
- [ ] Hover lift effect
- [ ] Header gradient
- [ ] Dark theme support

**Tabs & Badges** (4 tasks)

- [ ] Tab active state styling
- [ ] Tab hover effects
- [ ] Badge color variants
- [ ] Removable tags

---

## 📅 Timeline & Milestones

### Sprint 1 (Weeks 1-2): Foundation

**Duration**: 2 weeks  
**Focus**: Design system and layout conversions

- Create March Horizon Design System Cut Sheet
- Update 7 remaining pages to sidebar layout
- Custom scrollbar implementation
- Multi-vertical full height fix

**Milestone**: All pages converted to March Horizon layout

---

### Sprint 2 (Weeks 3-4): Debug Console

**Duration**: 2 weeks  
**Focus**: Complete debug tools build-out

- Network Tools tab (all 10 features)
- Monitoring tab (all 10 features)
- Transaction Audit tab (all 8 features)
- System Logs tab (all 9 features)
- Backend API development

**Milestone**: Debug console fully functional

---

### Sprint 3 (Weeks 5-6): Metrics System

**Duration**: 2 weeks  
**Focus**: Status tracking and analytics

- Session metrics implementation
- Terminal metrics dashboard
- RTSP stream monitoring
- Transaction metrics (all 5 types)
- Real-time WebSocket updates

**Milestone**: Comprehensive metrics system live

---

### Sprint 4 (Weeks 7-8): Audit & Dashboard

**Duration**: 2 weeks  
**Focus**: User audit logging and main dashboard

- User audit log event capture (16 events)
- Audit database implementation
- Audit log viewer interface
- Dashboard definition and design
- Dashboard implementation (all 7 sections)

**Milestone**: Dashboard and audit system complete

---

### Sprint 5 (Weeks 9-10): User Features & Polish

**Duration**: 2 weeks  
**Focus**: User pages and final polish

- User profile page (13 features)
- User settings page (12 features)
- Component standardization (28 components)
- Final testing and bug fixes
- Performance optimization
- Accessibility audit

**Milestone**: v2.1.0 ready for release

---

## 🎯 Success Criteria

### Must Have (Critical)

- ✅ March Horizon design system fully documented
- ✅ All pages converted to new layout
- ✅ Debug console fully functional (all 4 tabs)
- ✅ Comprehensive metrics system (session, terminal, stream, transaction)
- ✅ User audit logging system
- ✅ Dashboard implemented
- ✅ Custom scrollbar and layout fixes

### Should Have (High Priority)

- ✅ User profile page
- ✅ User settings page
- ✅ Component standardization
- ✅ Real-time WebSocket updates
- ✅ Export functionality for logs/transactions

### Nice to Have (Medium Priority)

- Dark theme perfection on all pages
- Advanced filtering on all tables
- Keyboard shortcuts
- Mobile responsive optimization

---

## 🚨 Risks & Dependencies

### Technical Risks

1. **Performance**: Real-time updates for metrics may impact performance
   - Mitigation: Use WebSocket with throttling, caching
2. **Database Load**: Audit logging may generate large amounts of data
   - Mitigation: Implement log rotation, pagination
3. **Browser Compatibility**: Custom scrollbar may not work on all browsers
   - Mitigation: Progressive enhancement, fallbacks

### Dependencies

1. WebSocket infrastructure for real-time updates
2. Database schema changes for audit logging
3. Backend API development for debug tools
4. Chart library for graphs (Chart.js or similar)

---

## 📦 Deliverables Checklist

- [ ] **Documentation**

  - [ ] March Horizon Design System Cut Sheet
  - [ ] Updated README with new features
  - [ ] User guide for new pages
  - [ ] API documentation for new endpoints

- [ ] **Code**

  - [ ] All 12 pages converted to March Horizon
  - [ ] Debug console (4 tabs fully implemented)
  - [ ] Metrics system (session, terminal, stream, transaction)
  - [ ] User audit log system
  - [ ] Dashboard (all 7 sections)
  - [ ] User profile and settings pages
  - [ ] Custom CSS for scrollbar and components

- [ ] **Testing**

  - [ ] Unit tests for new backend functions
  - [ ] Integration tests for audit logging
  - [ ] E2E tests for critical user flows
  - [ ] Cross-browser testing
  - [ ] Performance testing
  - [ ] Accessibility audit

- [ ] **Deployment**
  - [ ] Database migration scripts
  - [ ] Updated deployment guide
  - [ ] Release notes for v2.1.0
  - [ ] Rollback plan

---

## 📞 Stakeholders & Roles

- **Product Owner**: Define dashboard requirements, approve designs
- **UI/UX Designer**: Create March Horizon design system, review implementations
- **Frontend Developer**: Implement page conversions, UI components
- **Backend Developer**: Build APIs for debug tools, metrics, audit logging
- **QA Engineer**: Test all new features, accessibility, performance
- **DevOps**: Deploy updates, monitor performance

---

## 📊 Reporting & Status Updates

### Weekly Status Report Template

**Week**: [Number]  
**Sprint**: [1-5]  
**Overall Progress**: [X]%

**Completed This Week**:

- Task 1
- Task 2

**In Progress**:

- Task 3

**Blockers**:

- None / [Blocker description]

**Next Week Plan**:

- Task 4
- Task 5

---

## 🎉 Release Criteria for v2.1.0

Before release, all of the following must be complete:

- [ ] All 203 tasks completed
- [ ] All pages pass accessibility audit (WCAG 2.1 Level AA)
- [ ] Performance benchmarks met (page load < 2s, real-time updates < 100ms latency)
- [ ] Cross-browser testing passed (Chrome, Firefox, Edge, Safari)
- [ ] Security audit passed (no critical or high vulnerabilities)
- [ ] User acceptance testing completed with stakeholders
- [ ] Documentation updated and reviewed
- [ ] Release notes written and approved
- [ ] Deployment checklist completed
- [ ] Rollback plan tested

---

**Document Last Updated**: October 12, 2025  
**Epic Owner**: Development Team  
**Target Completion**: Q1 2025 (v2.1.0 Release)
