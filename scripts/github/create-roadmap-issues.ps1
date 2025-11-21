# GitHub Issues Creation Script for POS-Sim-UI 2025 Roadmap
# This script creates all the roadmap issues with proper labels and milestones

# Set variables
$repo = "Bhenry07/pos-sim-ui"
$projectUrl = "https://github.com/users/Bhenry07/projects/2"

Write-Host "Creating GitHub Issues for POS-Sim-UI 2025 Roadmap..." -ForegroundColor Green

# Create labels first
Write-Host "`nCreating labels..." -ForegroundColor Yellow

$labels = @(
    @{name="epic:ui-ux"; color="0075ca"; description="User interface and experience improvements"},
    @{name="epic:analytics"; color="28a745"; description="Analytics and reporting features"},
    @{name="epic:fraud-simulation"; color="dc3545"; description="Fraud and security simulation features"},
    @{name="epic:api-integration"; color="6f42c1"; description="API development and integrations"},
    @{name="epic:ai-ml"; color="fd7e14"; description="Artificial intelligence and machine learning"},
    @{name="epic:infrastructure"; color="6c757d"; description="Infrastructure and architecture"},
    @{name="epic:video-analytics"; color="ffc107"; description="Video processing and analytics"},
    @{name="vertical:banking"; color="b3e5fc"; description="Banking vertical features"},
    @{name="vertical:qsr"; color="c8e6c9"; description="Quick service restaurant features"},
    @{name="vertical:retail"; color="e1bee7"; description="Retail vertical features"},
    @{name="priority:critical"; color="8b0000"; description="Critical priority"},
    @{name="priority:high"; color="dc3545"; description="High priority"},
    @{name="priority:medium"; color="ffc107"; description="Medium priority"},
    @{name="priority:low"; color="e9ecef"; description="Low priority"},
    @{name="effort:very-high"; color="4a148c"; description="Very high effort required"},
    @{name="effort:high"; color="6f42c1"; description="High effort required"},
    @{name="effort:medium"; color="007bff"; description="Medium effort required"},
    @{name="effort:low"; color="add8e6"; description="Low effort required"},
    @{name="roi:quick-win"; color="00ff00"; description="Quick win with immediate ROI"},
    @{name="roi:strategic"; color="fd7e14"; description="Strategic investment"},
    @{name="roi:long-term"; color="d2691e"; description="Long-term differentiation"}
)

foreach ($label in $labels) {
    try {
        gh label create $label.name --color $label.color --description $label.description --repo $repo
        Write-Host "  ✓ Created label: $($label.name)" -ForegroundColor Green
    }
    catch {
        Write-Host "  ⚠ Label $($label.name) might already exist" -ForegroundColor Yellow
    }
}

# Create milestones
Write-Host "`nCreating milestones..." -ForegroundColor Yellow

$milestones = @(
    @{title="Q1 2025: Enhanced User Experience"; due="2025-03-31"; description="Dashboard redesign, analytics implementation, mobile responsiveness, and configuration wizard"},
    @{title="Q2 2025: Advanced Simulation Features"; due="2025-06-30"; description="AI-powered fraud scenarios, advanced attack simulations, and vertical-specific enhancements"},
    @{title="Q3 2025: Enterprise Integration"; due="2025-09-30"; description="RESTful API suite, database backend, microservices architecture, and third-party integrations"},
    @{title="Q4 2025: AI and Automation"; due="2025-12-31"; description="Intelligent transaction generation, computer vision integration, and smart configuration systems"}
)

foreach ($milestone in $milestones) {
    try {
        gh api repos/$repo/milestones -f title="$($milestone.title)" -f due_on="$($milestone.due)T23:59:59Z" -f description="$($milestone.description)"
        Write-Host "  ✓ Created milestone: $($milestone.title)" -ForegroundColor Green
    }
    catch {
        Write-Host "  ⚠ Milestone $($milestone.title) might already exist" -ForegroundColor Yellow
    }
}

# Create issues
Write-Host "`nCreating issues..." -ForegroundColor Yellow

$issues = @(
    @{
        title = "Dashboard Redesign with Real-time Monitoring"
        body = @"
**Priority**: High | **Effort**: Medium | **Timeline**: 4-6 weeks | **ROI**: Quick Win

**Description**: 
Create a modern dashboard with real-time transaction monitoring, live charts, vertical health indicators, quick-action tiles, and system performance metrics.

**Acceptance Criteria**:
- [ ] Real-time transaction volume charts
- [ ] Vertical health status indicators (green/yellow/red)
- [ ] Quick-action tiles for common tasks
- [ ] System performance metrics (CPU, memory, network)
- [ ] Mobile-responsive design
- [ ] Auto-refresh capabilities

**Technical Requirements**:
- WebSocket integration for real-time updates
- Chart.js or similar for visualizations
- Bootstrap 5 responsive components
- Performance monitoring APIs

**Phase**: Q1 2025 - Enhanced UX
**Epic**: UI/UX Improvements
"@
        labels = @("epic:ui-ux", "priority:high", "effort:medium", "roi:quick-win")
        milestone = "Q1 2025: Enhanced User Experience"
    },
    @{
        title = "Configuration Wizard Implementation"
        body = @"
**Priority**: High | **Effort**: Medium | **Timeline**: 3-4 weeks | **ROI**: Quick Win

**Description**:
Step-by-step wizard for vertical setup with pre-built templates, import/export capabilities, and validation.

**Acceptance Criteria**:
- [ ] Multi-step wizard interface
- [ ] Pre-built templates for Banking, QSR, Retail
- [ ] Configuration import/export (JSON)
- [ ] Real-time validation with helpful error messages
- [ ] Progress indicator and navigation

**Technical Requirements**:
- Multi-step form component
- JSON schema validation
- File upload/download functionality
- Form state management

**Phase**: Q1 2025 - Enhanced UX
**Epic**: UI/UX Improvements
"@
        labels = @("epic:ui-ux", "priority:high", "effort:medium", "roi:quick-win")
        milestone = "Q1 2025: Enhanced User Experience"
    },
    @{
        title = "Mobile Responsiveness Enhancement"
        body = @"
**Priority**: Medium | **Effort**: Medium | **Timeline**: 2-3 weeks | **ROI**: Strategic Investment

**Description**:
Optimize interface for tablets and mobile devices with touch-friendly controls.

**Acceptance Criteria**:
- [ ] Tablet-optimized interface for field testing
- [ ] Touch-friendly transaction controls
- [ ] Responsive navigation menu
- [ ] Mobile-first bad actors management
- [ ] Gesture support for common actions

**Phase**: Q1 2025 - Enhanced UX
**Epic**: UI/UX Improvements
"@
        labels = @("epic:ui-ux", "priority:medium", "effort:medium", "roi:strategic")
        milestone = "Q1 2025: Enhanced User Experience"
    },
    @{
        title = "Transaction Analytics Dashboard"
        body = @"
**Priority**: High | **Effort**: Medium | **Timeline**: 3-4 weeks | **ROI**: Strategic Investment

**Description**:
Comprehensive analytics with transaction volume charts, peak hours analysis, revenue tracking, and bottleneck identification.

**Acceptance Criteria**:
- [ ] Real-time transaction volume charts
- [ ] Peak hours analysis with heatmaps
- [ ] Revenue tracking by vertical/terminal
- [ ] Performance bottleneck identification
- [ ] Historical trend analysis
- [ ] Customizable date ranges

**Technical Requirements**:
- Time-series database for analytics
- Advanced charting library
- Data aggregation APIs
- Export functionality

**Phase**: Q1 2025 - Enhanced UX
**Epic**: Analytics & Reporting
"@
        labels = @("epic:analytics", "priority:high", "effort:medium", "roi:strategic")
        milestone = "Q1 2025: Enhanced User Experience"
    },
    @{
        title = "Export & Reporting System"
        body = @"
**Priority**: Medium | **Effort**: Low | **Timeline**: 2-3 weeks | **ROI**: Quick Win

**Description**:
CSV/Excel export, PDF reports, scheduled generation, and email alerts.

**Acceptance Criteria**:
- [ ] CSV/Excel export for transaction data
- [ ] PDF reports for compliance documentation
- [ ] Scheduled report generation
- [ ] Email alerts for system issues
- [ ] Custom report templates

**Phase**: Q1 2025 - Enhanced UX
**Epic**: Analytics & Reporting
"@
        labels = @("epic:analytics", "priority:medium", "effort:low", "roi:quick-win")
        milestone = "Q1 2025: Enhanced User Experience"
    },
    @{
        title = "AI-Powered Fraud Scenario Generation"
        body = @"
**Priority**: Critical | **Effort**: Very High | **Timeline**: 6-8 weeks | **ROI**: Long-term Differentiation

**Description**:
Machine learning-based fraud pattern generation with dynamic adaptation and risk scoring.

**Acceptance Criteria**:
- [ ] ML model for fraud pattern generation
- [ ] Dynamic scenario adaptation
- [ ] Risk scoring for transaction patterns
- [ ] Integration with security vendor APIs
- [ ] Configurable fraud scenario library

**Technical Requirements**:
- Python ML framework (scikit-learn/TensorFlow)
- Fraud pattern database
- API integration framework
- Real-time scoring engine

**Phase**: Q2 2025 - Advanced Simulation
**Epic**: Fraud Simulation
"@
        labels = @("epic:fraud-simulation", "priority:critical", "effort:very-high", "roi:long-term")
        milestone = "Q2 2025: Advanced Simulation Features"
    },
    @{
        title = "Advanced Attack Simulations"
        body = @"
**Priority**: High | **Effort**: High | **Timeline**: 4-6 weeks | **ROI**: Strategic Investment

**Description**:
SQL injection, buffer overflow, XSS, and man-in-the-middle attack simulations.

**Acceptance Criteria**:
- [ ] SQL injection attempts in transaction data
- [ ] Buffer overflow simulation in receipt fields
- [ ] Cross-site scripting in customer data
- [ ] Man-in-the-middle attack simulation
- [ ] Attack pattern library

**Phase**: Q2 2025 - Advanced Simulation
**Epic**: Fraud Simulation
"@
        labels = @("epic:fraud-simulation", "priority:high", "effort:high", "roi:strategic")
        milestone = "Q2 2025: Advanced Simulation Features"
    },
    @{
        title = "Banking Advanced Transaction Types"
        body = @"
**Priority**: High | **Effort**: High | **Timeline**: 3-4 weeks | **ROI**: Strategic Investment

**Description**:
Wire transfers with SWIFT simulation, cryptocurrency handling, and international currency exchange.

**Acceptance Criteria**:
- [ ] SWIFT wire transfer simulation
- [ ] Cryptocurrency transaction handling
- [ ] International currency exchange
- [ ] Investment portfolio transactions
- [ ] Regulatory compliance scenarios

**Phase**: Q2 2025 - Advanced Simulation
**Epic**: Vertical Enhancements
"@
        labels = @("vertical:banking", "priority:high", "effort:high", "roi:strategic")
        milestone = "Q2 2025: Advanced Simulation Features"
    },
    @{
        title = "RESTful API Suite Development"
        body = @"
**Priority**: Critical | **Effort**: Very High | **Timeline**: 8-10 weeks | **ROI**: Strategic Investment

**Description**:
Complete CRUD API with webhook support, GraphQL interface, and authentication.

**Acceptance Criteria**:
- [ ] Complete CRUD API for all verticals
- [ ] Webhook support for real-time events
- [ ] GraphQL query interface
- [ ] Rate limiting and authentication
- [ ] API documentation (OpenAPI/Swagger)

**Technical Requirements**:
- FastAPI framework enhancement
- JWT authentication
- Rate limiting middleware
- WebSocket support
- API documentation generation

**Phase**: Q3 2025 - Enterprise Integration
**Epic**: API Integration
"@
        labels = @("epic:api-integration", "priority:critical", "effort:very-high", "roi:strategic")
        milestone = "Q3 2025: Enterprise Integration"
    },
    @{
        title = "Intelligent Transaction Generation"
        body = @"
**Priority**: Critical | **Effort**: Very High | **Timeline**: 10-12 weeks | **ROI**: Long-term Differentiation

**Description**:
GPT-powered realistic customer behavior with dynamic scenario adaptation.

**Acceptance Criteria**:
- [ ] GPT integration for customer behavior
- [ ] Dynamic scenario adaptation based on time/season
- [ ] Realistic customer journey simulation
- [ ] Social engineering attack simulation
- [ ] Natural language transaction generation

**Technical Requirements**:
- OpenAI API integration
- Behavior modeling framework
- Scenario adaptation engine
- Customer journey mapping

**Phase**: Q4 2025 - AI and Automation
**Epic**: AI/ML
"@
        labels = @("epic:ai-ml", "priority:critical", "effort:very-high", "roi:long-term")
        milestone = "Q4 2025: AI and Automation"
    }
)

# Create each issue
foreach ($issue in $issues) {
    try {
        $labelString = $issue.labels -join ","
        gh issue create --title "$($issue.title)" --body "$($issue.body)" --label "$labelString" --milestone "$($issue.milestone)" --repo $repo
        Write-Host "  ✓ Created issue: $($issue.title)" -ForegroundColor Green
    }
    catch {
        Write-Host "  ✗ Failed to create issue: $($issue.title)" -ForegroundColor Red
        Write-Host "    Error: $_" -ForegroundColor Red
    }
}

Write-Host "`n🎉 GitHub Project setup complete!" -ForegroundColor Green
Write-Host "Project URL: $projectUrl" -ForegroundColor Cyan
Write-Host "`nNext steps:" -ForegroundColor Yellow
Write-Host "1. Visit the project URL above" -ForegroundColor White
Write-Host "2. Add custom fields (Phase, ROI, etc.) in project settings" -ForegroundColor White
Write-Host "3. Create different views (Roadmap Timeline, Current Sprint, etc.)" -ForegroundColor White
Write-Host "4. Link issues to the project" -ForegroundColor White

Write-Host "`nTo add issues to project, run:" -ForegroundColor Yellow
Write-Host "gh project item-add 2 --owner Bhenry07 --url https://github.com/Bhenry07/pos-sim-ui/issues/[ISSUE_NUMBER]" -ForegroundColor Cyan