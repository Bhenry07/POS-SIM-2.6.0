# Developer Onboarding Guide

Welcome to the POS Simulator development team! This guide will help you get up and running quickly.

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Project Setup](#project-setup)
3. [Architecture Overview](#architecture-overview)
4. [Development Workflow](#development-workflow)
5. [Coding Standards](#coding-standards)
6. [Testing](#testing)
7. [Deployment](#deployment)
8. [Common Tasks](#common-tasks)
9. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Required Software

- **Python 3.9+** (recommended: 3.11)
- **PowerShell 7+** (for Windows)
- **Git** (for version control)
- **Visual Studio Code** (recommended IDE)
- **FFmpeg** (for video streaming)

### Recommended VS Code Extensions

- Python
- Pylance
- GitLens
- REST Client
- Thunder Client (API testing)
- Better Comments
- Error Lens

---

## Project Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Bhenry07/pos-sim-ui.git
cd pos-sim-ui
```

### 2. Create Virtual Environment

```bash
# Windows PowerShell
python -m venv venv
.\venv\Scripts\Activate.ps1

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Initialize Database

```bash
python scripts/init_db.py
```

### 5. Create Default Configuration

```bash
# Copy example config
cp data/config.example.json data/config.json

# Edit with your settings
code data/config.json
```

### 6. Start Development Server

```bash
# Start all services
.\start_all.ps1

# Or start individually
uvicorn app.main:app --reload --port 8090
```

Access the application at: `http://localhost:8090`

---

## Architecture Overview

### Directory Structure

```
pos-sim-ui/
├── app/
│   ├── main.py                 # FastAPI application entry
│   ├── models.py               # Database models
│   ├── routers/                # API route handlers
│   │   ├── debug.py
│   │   ├── service_control.py
│   │   ├── vertical_control.py
│   │   └── ...
│   ├── services/               # Business logic services
│   │   ├── health_monitor.py
│   │   ├── file_watchdog.py
│   │   ├── service_manager.py
│   │   └── ...
│   ├── templates/              # Jinja2 HTML templates
│   │   ├── layouts/
│   │   └── pages/
│   ├── static/                 # CSS, JS, images
│   │   ├── css/
│   │   ├── js/
│   │   └── images/
│   └── utils/                  # Utility functions
│       ├── auth.py
│       ├── logger.py
│       └── settings.py
├── data/                       # Configuration and data
├── Logs/                       # Application logs
├── scripts/                    # Maintenance scripts
├── tests/                      # Test files
└── docs/                       # Documentation
```

### Technology Stack

**Backend**:
- FastAPI (web framework)
- Uvicorn (ASGI server)
- SQLAlchemy (ORM)
- SQLite (database)
- Alembic (migrations)

**Frontend**:
- Jinja2 (templating)
- Vanilla JavaScript
- Bootstrap 5 (CSS framework)
- Bootstrap Icons

**Streaming**:
- MediaMTX (RTSP server)
- FFmpeg (video processing)

**Monitoring**:
- psutil (system metrics)
- Custom health monitoring

---

## Development Workflow

### Branch Strategy

- `main` - Production-ready code
- `QATestv1` - QA testing branch
- `feature/*` - Feature development
- `bugfix/*` - Bug fixes
- `hotfix/*` - Critical production fixes

### Typical Development Cycle

1. **Create Feature Branch**
   ```bash
   git checkout -b feature/new-dashboard-widget
   ```

2. **Make Changes**
   - Write code
   - Add tests
   - Update documentation

3. **Test Locally**
   ```bash
   # Run tests
   pytest tests/
   
   # Start dev server
   .\start_all.ps1
   
   # Test manually
   ```

4. **Commit Changes**
   ```bash
   git add .
   git commit -m "feat: Add new dashboard widget for system metrics"
   ```

5. **Push and Create PR**
   ```bash
   git push origin feature/new-dashboard-widget
   # Create Pull Request on GitHub
   ```

### Commit Message Format

Follow conventional commits:

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types**:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting)
- `refactor`: Code refactoring
- `test`: Adding tests
- `chore`: Maintenance tasks

**Examples**:
```
feat(dashboard): Add real-time system metrics widget

- Added CPU/memory/disk monitoring
- Created /api/system/resources endpoint
- Updated dashboard UI with metrics display

Closes #123
```

```
fix(email): Include additional recipients in alerts

Fixed bug where additional_recipients were ignored when
sending email alerts. Now properly parses CSV list and
sends to all configured addresses.

Fixes #456
```

---

## Coding Standards

### Python Style Guide

Follow **PEP 8** with these specifics:

```python
# Use 4 spaces for indentation
def example_function(param1: str, param2: int) -> Dict[str, Any]:
    """
    Function docstring with description.
    
    Args:
        param1: Description of param1
        param2: Description of param2
    
    Returns:
        Dictionary with results
    """
    result = {"status": "success"}
    return result

# Type hints for all function parameters and returns
async def async_example(data: List[str]) -> Optional[Dict]:
    pass

# Constants in UPPER_CASE
MAX_RETRIES = 3
DEFAULT_TIMEOUT = 30

# Classes in PascalCase
class ServiceManager:
    pass

# Functions and variables in snake_case
def get_user_profile():
    user_name = "admin"
```

### JavaScript Style Guide

```javascript
// Use camelCase for variables and functions
const userName = "admin";

function getUserProfile() {
  return {
    username: userName,
    role: "admin"
  };
}

// Use async/await over promises
async function loadData() {
  try {
    const response = await fetch("/api/data");
    const data = await response.json();
    return data;
  } catch (error) {
    console.error("Error loading data:", error);
  }
}

// Add JSDoc comments for functions
/**
 * Load and display dashboard metrics
 * @param {number} refreshInterval - Refresh interval in milliseconds
 */
function loadDashboard(refreshInterval = 5000) {
  // Implementation
}
```

### HTML/CSS Guidelines

```html
<!-- Use semantic HTML5 elements -->
<section class="dashboard-metrics">
  <article class="metric-card">
    <h2>System Health</h2>
    <p>All systems operational</p>
  </article>
</section>

<!-- CSS: Use BEM naming convention -->
<style>
.metric-card { }
.metric-card__title { }
.metric-card__value { }
.metric-card--alert { }
</style>
```

### API Design Principles

1. **RESTful URLs**: Use nouns, not verbs
   ```
   ✓ GET /api/users
   ✓ POST /api/users
   ✓ GET /api/users/123
   ✗ GET /api/getUsers
   ```

2. **HTTP Methods**: Use appropriate verbs
   - GET: Retrieve data
   - POST: Create resource
   - PUT: Update entire resource
   - PATCH: Partial update
   - DELETE: Remove resource

3. **Status Codes**: Return proper codes
   - 200: Success
   - 201: Created
   - 400: Bad Request
   - 401: Unauthorized
   - 403: Forbidden
   - 404: Not Found
   - 500: Server Error

4. **Response Format**: Consistent JSON structure
   ```json
   {
     "success": true,
     "data": { ... },
     "message": "Operation completed"
   }
   ```

---

## Testing

### Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_services.py

# Run with coverage
pytest --cov=app tests/

# Run with verbose output
pytest -v

# Run specific test
pytest tests/test_services.py::test_health_monitor
```

### Writing Tests

```python
# tests/test_services.py
import pytest
from app.services.health_monitor import HealthMonitor

@pytest.fixture
def health_monitor():
    """Fixture for health monitor instance"""
    return HealthMonitor()

def test_health_monitor_initialization(health_monitor):
    """Test health monitor initializes correctly"""
    assert health_monitor is not None
    assert health_monitor.monitoring is False

@pytest.mark.asyncio
async def test_health_monitor_start(health_monitor):
    """Test health monitor can start"""
    await health_monitor.start_monitoring()
    assert health_monitor.monitoring is True

def test_update_heartbeat(health_monitor):
    """Test heartbeat update"""
    health_monitor.update_transaction_heartbeat()
    assert health_monitor.last_transaction_time is not None
```

### Test Coverage Goals

- **Unit Tests**: 70%+ coverage
- **Integration Tests**: Critical paths
- **E2E Tests**: Major user workflows

---

## Deployment

### Production Checklist

- [ ] Update version number
- [ ] Run full test suite
- [ ] Build production assets
- [ ] Update documentation
- [ ] Create release notes
- [ ] Tag release in Git
- [ ] Deploy to staging
- [ ] Verify staging deployment
- [ ] Deploy to production
- [ ] Monitor logs and metrics

### Environment Variables

```bash
# Production
export ENVIRONMENT=production
export DEBUG=false
export DATABASE_URL=sqlite:///data/pos_sim.db
export SECRET_KEY=your-secret-key

# Development
export ENVIRONMENT=development
export DEBUG=true
export DATABASE_URL=sqlite:///data/pos_sim_dev.db
```

### Building for Production

```bash
# Create executable (Windows)
python packaging/create_exe.py

# Output: dist/POS-Sim-UI.exe
```

---

## Common Tasks

### Adding a New API Endpoint

1. **Create route handler** in `app/routers/`
   ```python
   # app/routers/my_feature.py
   from fastapi import APIRouter
   
   router = APIRouter(prefix="/api/my-feature", tags=["my-feature"])
   
   @router.get("/data")
   async def get_data():
       return {"data": "example"}
   ```

2. **Register router** in `app/main.py`
   ```python
   from app.routers import my_feature
   
   app.include_router(my_feature.router)
   ```

3. **Add tests** in `tests/`
   ```python
   def test_get_data():
       response = client.get("/api/my-feature/data")
       assert response.status_code == 200
   ```

### Adding a New Service

1. **Create service file** in `app/services/`
   ```python
   # app/services/my_service.py
   class MyService:
       def __init__(self):
           self.running = False
       
       async def start(self):
           self.running = True
       
       async def stop(self):
           self.running = False
   ```

2. **Add to service manager**
   ```python
   # app/services/service_manager.py
   def get_my_service_status(self):
       # Implementation
   ```

3. **Create control endpoints**
4. **Add UI components**
5. **Write documentation**

### Adding a New Page

1. **Create template** in `app/templates/pages/`
   ```html
   {% extends "layouts/sidebar_layout.html" %}
   {% block title %}My Page{% endblock %}
   {% block content %}
   <h1>My New Page</h1>
   {% endblock %}
   ```

2. **Create route** in `app/routers/pages.py`
   ```python
   @router.get("/my-page")
   async def my_page(request: Request):
       return templates.TemplateResponse("pages/my_page.html", {
           "request": request
       })
   ```

3. **Add navigation link** in `sidebar_layout.html`
   ```html
   <a href="/my-page" class="nav-link">
       <i class="bi bi-star"></i> My Page
   </a>
   ```

### Database Migrations

```bash
# Create new migration
alembic revision -m "Add new table"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1

# View migration history
alembic history
```

---

## Troubleshooting

### Common Issues

#### Port Already in Use
```bash
# Find process using port 8090
netstat -ano | findstr :8090

# Kill process
taskkill /PID <pid> /F
```

#### Database Locked
```bash
# Stop all services
.\stop_all.ps1

# Delete lock file
rm data/pos_sim.db-shm
rm data/pos_sim.db-wal

# Restart
.\start_all.ps1
```

#### Module Import Errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Check Python path
python -c "import sys; print(sys.path)"
```

#### MediaMTX Won't Start
```bash
# Check if port 8554 is available
Test-NetConnection localhost -Port 8554

# Kill existing MediaMTX
Get-Process | Where-Object {$_.Name -like "*mediamtx*"} | Stop-Process

# Start manually
.\mediamtx\mediamtx.exe
```

### Debug Mode

Enable debug logging:
```python
# app/utils/logger.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

View debug page: `http://localhost:8090/debug`

### Getting Help

1. Check existing documentation in `docs/`
2. Search issues on GitHub
3. Review logs in `Logs/` directory
4. Ask in team chat
5. Create GitHub issue

---

## Resources

### Internal Documentation
- [Services Architecture](./SERVICES.md)
- [API Reference](./API_REFERENCE.md)
- [Architecture Overview](./architecture.html)
- [RTSP Streaming Guide](./rtsp.html)

### External Resources
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Bootstrap Documentation](https://getbootstrap.com/)
- [MediaMTX Documentation](https://github.com/bluenviron/mediamtx)

---

## Next Steps

1. Set up your development environment
2. Run the application locally
3. Explore the codebase
4. Pick a "good first issue" from GitHub
5. Make your first contribution!

Welcome to the team! 🎉
