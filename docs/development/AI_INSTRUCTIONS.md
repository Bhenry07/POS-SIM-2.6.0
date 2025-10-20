# 🤖 AI Assistant Instructions - POS-Sim-UI Project

**Last Updated**: October 12, 2025  
**Project Version**: v2.0.0  
**Active Epic**: March Horizon UI/UX Overhaul (v2.1.0)

---

## 📋 Project Overview

### What is POS-Sim-UI?
**POS-Sim-UI** is an advanced multi-vertical Point of Sale (POS) simulation platform designed for security testing, training, and integration validation. It simulates realistic POS environments across multiple industries (Banking, QSR, Retail) with RTSP video streaming, transaction management, and sophisticated "bad actor" fraud simulation capabilities.

### Current State (v2.0.0 - October 2025)
✅ **Completed Features:**
- Multi-vertical architecture (Banking, QSR, Retail)
- RTSP streaming with MediaMTX integration (720p@5fps)
- Profile-based JWT authentication system
- User management with 4 default profiles
- Transaction control with VM protection
- Advanced configuration editor
- Modern glassmorphic UI with March Horizon design language (partially implemented)
- SQLite database with Alembic migrations
- Production-ready deployment guides

### Technology Stack
- **Backend**: Python 3.11+, FastAPI, SQLAlchemy, Alembic
- **Frontend**: Jinja2 templates, Bootstrap 5, JavaScript (vanilla + AJAX)
- **Database**: SQLite (local), PostgreSQL (production-ready)
- **Streaming**: MediaMTX (RTSP server)
- **Authentication**: JWT with httpOnly cookies (8-hour expiration)
- **Deployment**: Windows exe (PyInstaller), Docker (optional)

---

## 🎯 Current Active Work: March Horizon UI/UX Epic (v2.1.0)

### Epic Overview
**Milestone**: [v2.1.0 March Horizon](https://github.com/Bhenry07/pos-sim-ui/milestone/1)  
**Due Date**: March 31, 2025  
**Status**: 🔄 In Progress (Sprint 1)  
**Scope**: 14 issues (#27-40), 198+ tasks, 180-220 hours

### Sprint Breakdown

#### Sprint 1: Foundation & Quick Wins (Issues #27-29, #39)
**Status**: 🟡 Current Sprint  
**Duration**: 2 weeks  
**Effort**: ~25-35 hours

- **Issue #27** 🔴 CRITICAL: [Create March Horizon Design System Cut Sheet](https://github.com/Bhenry07/pos-sim-ui/issues/27) (6-8h)
  - Must complete FIRST before any other UI work
  - Define color palette, typography, spacing, components
  - Output: `/docs/technical/MARCH_HORIZON_DESIGN_SYSTEM.md`
  
- **Issue #28**: [Implement Custom Scrollbar Styling](https://github.com/Bhenry07/pos-sim-ui/issues/28) (2-3h)
  - Match March Horizon theme
  - Apply to all pages and modals
  
- **Issue #29**: [Fix Multi-Vertical Management Inner UI Height](https://github.com/Bhenry07/pos-sim-ui/issues/29) (2-3h)
  - Full height on page load
  - CSS flexbox fix
  
- **Issue #39**: [Convert All Pages to March Horizon UI](https://github.com/Bhenry07/pos-sim-ui/issues/39) (16-20h)
  - Update remaining pages to sidebar layout
  - Apply design system across all pages

#### Sprint 2: Debug Tools (Issues #30-33)
**Duration**: 2-3 weeks  
**Effort**: ~28-36 hours

- **Issue #30**: [Build Debug Tools - Network Tools Panel](https://github.com/Bhenry07/pos-sim-ui/issues/30) (8-10h)
- **Issue #31**: [Build Debug Tools - Monitoring Panel](https://github.com/Bhenry07/pos-sim-ui/issues/31) (8-10h)
- **Issue #32**: [Build Debug Tools - Transaction Audit Panel](https://github.com/Bhenry07/pos-sim-ui/issues/32) (6-8h)
- **Issue #33**: [Build Debug Tools - System Logs Panel](https://github.com/Bhenry07/pos-sim-ui/issues/33) (6-8h)

#### Sprint 3: Metrics & Audit (Issues #34-36)
**Duration**: 3 weeks  
**Effort**: ~35-45 hours

- **Issue #34**: [Implement Status Tracking Metrics - Transactions](https://github.com/Bhenry07/pos-sim-ui/issues/34) (8-10h)
- **Issue #35**: [Implement Status Tracking Metrics - Sessions/Terminals/RTSP](https://github.com/Bhenry07/pos-sim-ui/issues/35) (12-15h)
- **Issue #36**: [Build User Audit Log System](https://github.com/Bhenry07/pos-sim-ui/issues/36) (15-20h)

#### Sprint 4: Dashboard & User Pages (Issues #37-38)
**Duration**: 3-4 weeks  
**Effort**: ~32-40 hours

- **Issue #37**: [Build Main Dashboard Page](https://github.com/Bhenry07/pos-sim-ui/issues/37) (20-25h)
- **Issue #38**: [Build User Profile and User Settings Pages](https://github.com/Bhenry07/pos-sim-ui/issues/38) (12-15h)

#### Sprint 5: Polish & Standardization (Issue #40)
**Duration**: 1-2 weeks  
**Effort**: ~8-10 hours

- **Issue #40**: [Standardize Components Across Application](https://github.com/Bhenry07/pos-sim-ui/issues/40) (8-10h)

---

## 📂 Project Structure

### Key Directories
```
pos-sim-ui/
├── app/                          # Main application
│   ├── main.py                   # FastAPI app entry point
│   ├── models/                   # SQLAlchemy models
│   ├── routers/                  # API route handlers
│   ├── schemas/                  # Pydantic schemas
│   ├── services/                 # Business logic
│   ├── static/                   # CSS, JS, images
│   └── templates/                # Jinja2 HTML templates
│       ├── base.html             # Base template
│       ├── sidebar_layout.html   # March Horizon layout (NEW)
│       ├── login.html            # Modern login page
│       └── [pages]/              # Individual pages
├── alembic/                      # Database migrations
├── data/                         # JSON configs & catalogs
│   ├── config.json               # Global config
│   ├── catalog.json              # Product catalog
│   └── verticals/                # Per-vertical configs
├── docs/                         # Documentation (NEW)
│   ├── project-management/       # Roadmaps, issue tracking
│   ├── epics/                    # Epic documentation
│   ├── guides/                   # User guides
│   ├── technical/                # Technical docs
│   └── deployment/               # Deployment guides
├── scripts/                      # Utility scripts
├── tests/                        # Test files
└── .github/                      # GitHub workflows
    └── ISSUE_TEMPLATES/          # Issue templates (14 files)
```

### Important Files
- **`app/main.py`**: FastAPI application, routes, middleware
- **`app/models.py`**: Database models (User, Profile, Session, Vertical, Terminal, Transaction)
- **`app/templates/sidebar_layout.html`**: March Horizon layout base
- **`data/config.json`**: Global settings
- **`docs/project-management/ISSUES_TRACKER.md`**: Master issue tracker
- **`docs/epics/MARCH_HORIZON_UI_EPIC.md`**: Active epic documentation

---

## 🎨 March Horizon Design System

### Color Palette
**Primary Colors:**
- **Masitee Blue**: `#0067AB` - Primary buttons, links
- **Cello Navy**: `#283762` - Headers, dark elements
- **Cyan**: `#00AEEF` - Accents, highlights
- **Persian Green**: `#1F9987` - Success states
- **Amber**: `#FFC40C` - Warnings
- **Red Orange**: `#DD1C1A` - Errors, critical actions

**Gradients:**
- **Purple-Pink**: `linear-gradient(135deg, #667eea 0%, #764ba2 100%)`
- **Blue**: `linear-gradient(135deg, #667eea 0%, #00AEEF 100%)`

**Neutrals:**
- Background: `#f8f9fa` (light), `#1a1a1a` (dark)
- Cards: `#ffffff` (light), `#2d2d2d` (dark)
- Text: `#212529` (light), `#f8f9fa` (dark)
- Borders: `rgba(0,0,0,0.1)` (light), `rgba(255,255,255,0.1)` (dark)

### Layout Pattern: Sidebar + Content
All pages should extend `sidebar_layout.html`:

```html
{% extends "sidebar_layout.html" %}

{% block page_icon %}fas fa-dashboard{% endblock %}
{% block page_title %}Dashboard{% endblock %}

{% block top_actions %}
  <!-- Action buttons for page header -->
{% endblock %}

{% block content %}
  <!-- Page content here -->
{% endblock %}

{% block page_styles %}
  <!-- Page-specific CSS -->
{% endblock %}

{% block page_scripts %}
  <!-- Page-specific JS -->
{% endblock %}
```

### UI Components Standards
- **Cards**: White/light with `box-shadow: 0 2px 4px rgba(0,0,0,0.1)`
- **Buttons**: Rounded corners (`border-radius: 6px`), smooth transitions
- **Forms**: Floating labels, validation feedback
- **Modals**: Backdrop blur, smooth animations
- **Tables**: Hover states, sortable headers, zebra striping
- **Scrollbars**: Custom styled to match theme (Issue #28)

---

## 🔐 Authentication & User Management

### Profile System
**4 Default Profiles** (cannot be deleted):
1. **Admin** - Full system access
2. **Manager** - Configuration and monitoring
3. **Operator** - Transaction management
4. **Viewer** - Read-only access

### Authentication Flow
1. User logs in via `/login` with username/password
2. Backend validates credentials, issues JWT token
3. Token stored in httpOnly cookie (8-hour expiration)
4. Middleware validates token on protected routes
5. Session tracked in database

### Key Endpoints
- `POST /auth/login` - Login
- `POST /auth/logout` - Logout
- `GET /auth/me` - Current user info
- `GET /users` - List users (Admin only)
- `POST /users` - Create user (Admin only)

---

## 🗄️ Database Schema

### Key Models
**User**: id, username, email, hashed_password, profile_id, created_at, last_login  
**Profile**: id, name, permissions (JSON), is_default  
**Vertical**: id, name, type (banking/qsr/retail), config (JSON)  
**Terminal**: id, vertical_id, name, terminal_number, status  
**Transaction**: id, terminal_id, transaction_type, amount, timestamp  
**Session**: id, user_id, token, created_at, expires_at

### Database Location
- **Development**: `data/pos_sim.db` (SQLite)
- **Production**: PostgreSQL (recommended) or SQLite

### Migrations
Using Alembic:
```bash
# Create new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

---

## 🛠️ Common Tasks

### Starting Development Server
```bash
# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Run FastAPI server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Running Tests
```bash
pytest tests/ -v
```

### Creating New Pages
1. Create HTML template in `app/templates/`
2. Extend `sidebar_layout.html`
3. Add route in appropriate router (e.g., `app/routers/pages.py`)
4. Add navigation link in `sidebar_layout.html` sidebar
5. Apply March Horizon design system

### Adding New Features
1. Check if issue exists in [Issue Tracker](https://github.com/Bhenry07/pos-sim-ui/issues)
2. If not, create issue following template in `.github/ISSUE_TEMPLATES/`
3. Add to milestone if part of active epic
4. Create feature branch: `git checkout -b feature/issue-XX-description`
5. Implement following project standards
6. Test thoroughly
7. Update documentation
8. Create pull request

### Database Changes
1. Modify models in `app/models.py`
2. Generate migration: `alembic revision --autogenerate -m "description"`
3. Review migration in `alembic/versions/`
4. Apply: `alembic upgrade head`
5. Test migration and rollback

---

## 📊 Project Tracking

### GitHub Projects
- **Issue Tracker** ([Project #3](https://github.com/users/Bhenry07/projects/3)): Day-to-day issue management
- **2025 Roadmap** ([Project #2](https://github.com/users/Bhenry07/projects/2)): Strategic planning

### Issue Labels
- `critical` - Must fix immediately
- `high-priority` - Important for current sprint
- `medium-priority` - Schedule for upcoming sprint
- `march-horizon` - Part of v2.1.0 epic
- `sprint-1` through `sprint-5` - Sprint assignment
- `bug`, `feature`, `enhancement`, `refactor`, `documentation`

### Workflow
1. Issues created with templates from `.github/ISSUE_TEMPLATES/`
2. Issues assigned to milestone (currently: v2.1.0 March Horizon)
3. Issues added to project board
4. Work tracked through sprint
5. Issues closed when completed and tested

---

## ⚠️ Critical Considerations

### MUST DO FIRST
- **Issue #27** (Design System Cut Sheet) MUST be completed before ANY other UI work
- This defines the standards that all other issues depend on

### Security
- All passwords hashed with bcrypt
- JWT tokens in httpOnly cookies
- CSRF protection on forms
- Input validation on all endpoints
- SQL injection prevention via SQLAlchemy ORM

### Performance
- Lazy loading for large datasets
- Database query optimization
- Caching for frequently accessed data
- Efficient RTSP streaming (720p@5fps)
- Background tasks for heavy operations

### Compatibility
- Windows 10/11 (primary target)
- Modern browsers (Chrome, Firefox, Edge)
- Python 3.11+
- Screen resolutions: 1920x1080 minimum

---

## 🤝 AI Assistant Guidelines

### When Asked About Project Status
1. Check `docs/project-management/ISSUES_TRACKER.md` for current work
2. Reference `docs/epics/MARCH_HORIZON_UI_EPIC.md` for active epic
3. Check GitHub milestone: v2.1.0 March Horizon
4. Note current sprint: Sprint 1 (Foundation & Quick Wins)

### When Asked to Implement Features
1. Verify issue exists in tracker
2. Check if part of current sprint
3. Follow March Horizon design system
4. Extend `sidebar_layout.html` for new pages
5. Update documentation after implementation
6. Reference related issue numbers in commits

### When Asked to Fix Bugs
1. Search existing issues first
2. If new bug, create issue with bug template
3. Add to current sprint if urgent
4. Include steps to reproduce
5. Test fix thoroughly
6. Update ISSUES_TRACKER.md when resolved

### When Asked About Documentation
1. Check `docs/` folder structure
2. Reference appropriate subdirectory
3. Update README.md if adding new docs
4. Follow documentation standards
5. Include links to related issues/PRs

### When Writing Code
1. Follow existing code patterns
2. Use type hints (Python)
3. Add docstrings for functions/classes
4. Include error handling
5. Write testable code
6. Follow March Horizon UI standards for frontend

### When Modifying Database
1. Always use Alembic migrations
2. Never modify `pos_sim.db` directly
3. Test migrations up and down
4. Update model documentation
5. Consider backward compatibility

---

## 📖 Additional Resources

### Documentation
- **Master Tracker**: [docs/project-management/ISSUES_TRACKER.md](./docs/project-management/ISSUES_TRACKER.md)
- **Active Epic**: [docs/epics/MARCH_HORIZON_UI_EPIC.md](./docs/epics/MARCH_HORIZON_UI_EPIC.md)
- **Quick Reference**: [docs/epics/MARCH_HORIZON_QUICK_REF.md](./docs/epics/MARCH_HORIZON_QUICK_REF.md)
- **Roadmap**: [docs/project-management/PRODUCT_ROADMAP_2025.md](./docs/project-management/PRODUCT_ROADMAP_2025.md)

### GitHub Resources
- **Repository**: https://github.com/Bhenry07/pos-sim-ui
- **Issues**: https://github.com/Bhenry07/pos-sim-ui/issues
- **Milestone**: https://github.com/Bhenry07/pos-sim-ui/milestone/1
- **Projects**: https://github.com/Bhenry07?tab=projects

### Templates
- Issue templates: `.github/ISSUE_TEMPLATES/`
- Page template: `app/templates/sidebar_layout.html`
- Code template: `CONVERSION_TEMPLATE.py`

---

**Last Updated**: October 12, 2025  
**Maintained By**: Development Team  
**Version**: 1.0.0
