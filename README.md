# 🏪 POS-Sim-UI

**Multi-Vertical Point of Sale Simulation Platform**

[![Version](https://img.shields.io/badge/version-2.0.0-blue.svg)](https://github.com/Bhenry07/pos-sim-ui)
[![Python](https://img.shields.io/badge/python-3.11+-green.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-teal.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/license-MIT-orange.svg)](LICENSE)

**POS-Sim-UI** is an advanced multi-vertical Point of Sale (POS) simulation platform designed for security testing, training, and integration validation. It simulates realistic POS environments across Banking, QSR (Quick Service Restaurant), and Retail industries with RTSP video streaming, transaction management, and sophisticated fraud simulation capabilities.

---

## ✨ Key Features

- 🏦 **Multi-Vertical Support**: Banking, QSR, and Retail configurations
- 📹 **RTSP Streaming**: Real-time video simulation with MediaMTX integration
- 🔐 **Profile-Based Authentication**: JWT authentication with role-based access control
- 💳 **Transaction Management**: Comprehensive POS transaction simulation
- 🎭 **Bad Actor Simulation**: Fraud scenario testing and detection
- 📊 **Real-Time Monitoring**: System metrics, logs, and audit trails
- 🎨 **Modern UI**: March Horizon design system with glassmorphic effects
- 🚀 **Production Ready**: Deployment guides for Windows and Docker

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11 or higher
- Windows 10/11 (primary) or Linux/macOS
- MediaMTX (for RTSP streaming)
- 8GB RAM minimum (16GB recommended for production)

### Installation

```bash
# Clone the repository
git clone https://github.com/Bhenry07/pos-sim-ui.git
cd pos-sim-ui

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
.\venv\Scripts\Activate.ps1
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run first-time setup (IMPORTANT!)
python setup.py

# This will:
# - Create database tables
# - Copy configuration templates
# - Create required directories

# Install dependencies
pip install -r requirements.txt

# Initialize database
alembic upgrade head
python scripts/init_db.py

# Run the application
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Access the application at: **http://localhost:8000**

**Default Login:**
- Username: `admin`
- Password: `admin123`

📖 **For detailed setup instructions**, see [docs/guides/QUICKSTART.md](./docs/guides/QUICKSTART.md)

---

## 📚 Documentation

All project documentation is organized in the [`docs/`](./docs/) directory:

- **📋 [Project Management](./docs/project-management/)** - Roadmaps, issue tracking, planning
  - [ISSUES_TRACKER.md](./docs/project-management/ISSUES_TRACKER.md) - Current work and issues
  - [PRODUCT_ROADMAP_2025.md](./docs/project-management/PRODUCT_ROADMAP_2025.md) - Strategic roadmap

- **🎯 [Epics](./docs/epics/)** - Major feature initiatives
  - [MARCH_HORIZON_UI_EPIC.md](./docs/epics/MARCH_HORIZON_UI_EPIC.md) - **ACTIVE**: v2.1.0 UI overhaul

- **📖 [Guides](./docs/guides/)** - User guides and how-tos
  - [QUICKSTART.md](./docs/guides/QUICKSTART.md) - Getting started guide
  - [VERTICALS_WORKFLOW_GUIDE.md](./docs/guides/VERTICALS_WORKFLOW_GUIDE.md) - Working with verticals

- **🔧 [Technical](./docs/technical/)** - Implementation details and architecture
  - [SYSTEM_REQUIREMENTS_50_CAMERAS.md](./docs/technical/SYSTEM_REQUIREMENTS_50_CAMERAS.md) - Scaling guide

- **🚀 [Deployment](./docs/deployment/)** - Production deployment guides
  - [DEPLOYMENT_GUIDE.md](./docs/deployment/DEPLOYMENT_GUIDE.md) - Production setup
  - [RELEASE_NOTES_v2.0.0.md](./docs/deployment/RELEASE_NOTES_v2.0.0.md) - Latest release

📘 **See [docs/README.md](./docs/README.md) for complete documentation index**

---

## 🎯 Current Development: March Horizon UI/UX Epic (v2.1.0)

**Status**: 🔄 In Progress (Sprint 1)  
**Due Date**: March 31, 2025  
**Milestone**: [v2.1.0 March Horizon](https://github.com/Bhenry07/pos-sim-ui/milestone/1)

### Epic Overview
Complete UI/UX transformation with modern design system, enhanced debug tools, comprehensive metrics tracking, and user audit logging.

**Scope**: 14 issues (#27-40) | 198+ tasks | 180-220 hours | 5 sprints

### Current Sprint: Sprint 1 - Foundation & Quick Wins
- 🔴 **Issue #27** (CRITICAL): [Design System Cut Sheet](https://github.com/Bhenry07/pos-sim-ui/issues/27)
- **Issue #28**: [Custom Scrollbar Styling](https://github.com/Bhenry07/pos-sim-ui/issues/28)
- **Issue #29**: [Multi-Vertical Height Fix](https://github.com/Bhenry07/pos-sim-ui/issues/29)
- **Issue #39**: [Page Conversions to March Horizon](https://github.com/Bhenry07/pos-sim-ui/issues/39)

📊 **Track Progress**: [Issue Tracker Project](https://github.com/users/Bhenry07/projects/3)

---

## 🛠️ Technology Stack

### Backend
- **Framework**: FastAPI
- **Database**: SQLite (dev), PostgreSQL (prod)
- **ORM**: SQLAlchemy with Alembic migrations
- **Authentication**: JWT with httpOnly cookies
- **Streaming**: MediaMTX RTSP server

### Frontend
- **Templates**: Jinja2
- **CSS**: Bootstrap 5 + Custom March Horizon design system
- **JavaScript**: Vanilla JS + AJAX
- **Icons**: Font Awesome

### DevOps
- **Deployment**: PyInstaller (Windows exe), Docker
- **CI/CD**: GitHub Actions (planned)
- **Testing**: Pytest

---

## 🤝 Contributing

### Getting Started
1. Check [ISSUES_TRACKER.md](./docs/project-management/ISSUES_TRACKER.md) for open issues
2. Review [AI_INSTRUCTIONS.md](./AI_INSTRUCTIONS.md) for project guidelines
3. Create a feature branch: `git checkout -b feature/issue-XX-description`
4. Follow coding standards and design system
5. Test thoroughly
6. Submit pull request

### Issue Tracking
- Browse issues: [GitHub Issues](https://github.com/Bhenry07/pos-sim-ui/issues)
- View active work: [Project Board](https://github.com/users/Bhenry07/projects/3)
- Check roadmap: [2025 Roadmap](https://github.com/users/Bhenry07/projects/2)

### Development Guidelines
See [AI_INSTRUCTIONS.md](./AI_INSTRUCTIONS.md) for:
- Project structure and architecture
- Coding standards and patterns
- March Horizon design system
- Testing requirements
- Documentation standards

---

## 📦 Project Structure

```
pos-sim-ui/
├── app/                      # Main application
│   ├── main.py              # FastAPI app
│   ├── models/              # Database models
│   ├── routers/             # API routes
│   ├── services/            # Business logic
│   ├── static/              # CSS, JS, images
│   └── templates/           # HTML templates
├── alembic/                 # Database migrations
├── data/                    # Configuration files
│   ├── config.json          # Global settings
│   └── verticals/           # Vertical configs
├── docs/                    # Documentation
│   ├── project-management/  # Roadmaps, tracking
│   ├── epics/              # Epic documentation
│   ├── guides/             # User guides
│   ├── technical/          # Technical docs
│   └── deployment/         # Deployment guides
├── scripts/                 # Utility scripts
├── tests/                   # Test suite
└── .github/                 # GitHub workflows
    └── ISSUE_TEMPLATES/     # Issue templates
```

---

## 📊 System Requirements

### Development
- **CPU**: 4+ cores recommended
- **RAM**: 8GB minimum
- **Storage**: 5GB available space
- **OS**: Windows 10/11, Linux, macOS

### Production (50 Cameras)
- **CPU**: Intel i9 or equivalent (10+ cores)
- **RAM**: 32-64GB
- **Storage**: 100GB SSD
- **Network**: 1Gbps dedicated

📘 See [SYSTEM_REQUIREMENTS_50_CAMERAS.md](./docs/technical/SYSTEM_REQUIREMENTS_50_CAMERAS.md) for detailed specs

---

## 🔗 Links

- **Repository**: [github.com/Bhenry07/pos-sim-ui](https://github.com/Bhenry07/pos-sim-ui)
- **Issues**: [View Open Issues](https://github.com/Bhenry07/pos-sim-ui/issues)
- **Milestone**: [v2.1.0 March Horizon](https://github.com/Bhenry07/pos-sim-ui/milestone/1)
- **Projects**: [Issue Tracker](https://github.com/users/Bhenry07/projects/3) | [2025 Roadmap](https://github.com/users/Bhenry07/projects/2)
- **Documentation**: [docs/README.md](./docs/README.md)

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- MediaMTX for RTSP streaming capabilities
- FastAPI framework and community
- Bootstrap for UI components
- All contributors and testers

---

**Version**: 2.0.0  
**Last Updated**: October 12, 2025  
**Maintained by**: Development Team