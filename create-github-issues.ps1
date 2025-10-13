# GitHub Issues Batch Creation Script
# Creates all 14 March Horizon UI/UX Epic issues
# Requires: GitHub CLI (gh) installed and authenticated

# Run this script: .\create-github-issues.ps1

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "March Horizon UI/UX Epic - Issue Creator" -ForegroundColor Cyan
Write-Host "Creating 14 GitHub Issues..." -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if gh CLI is installed
if (-not (Get-Command gh -ErrorAction SilentlyContinue)) {
    Write-Host "ERROR: GitHub CLI (gh) is not installed!" -ForegroundColor Red
    Write-Host "Please install from: https://cli.github.com/" -ForegroundColor Yellow
    Write-Host "Then run: gh auth login" -ForegroundColor Yellow
    exit 1
}

# Check if authenticated
$authStatus = gh auth status 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Not authenticated with GitHub!" -ForegroundColor Red
    Write-Host "Please run: gh auth login" -ForegroundColor Yellow
    exit 1
}

Write-Host "✓ GitHub CLI authenticated" -ForegroundColor Green
Write-Host ""

# Set repository (change if needed)
$repo = "Bhenry07/pos-sim-ui"
$milestone = "v2.1.0 March Horizon"

Write-Host "Repository: $repo" -ForegroundColor Cyan
Write-Host "Milestone: $milestone" -ForegroundColor Cyan
Write-Host ""

# Create milestone if it doesn't exist
Write-Host "Creating milestone '$milestone'..." -ForegroundColor Yellow
gh milestone create "$milestone" `
    --repo $repo `
    --due-date "2025-03-31" `
    --description "March Horizon UI/UX Overhaul - Complete transformation to March Horizon design system with comprehensive feature additions (180-220 hours, 198+ tasks)" `
    2>$null

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Milestone created" -ForegroundColor Green
} else {
    Write-Host "ℹ Milestone already exists or couldn't be created (continuing...)" -ForegroundColor Yellow
}
Write-Host ""

$issueCount = 0

# Issue 1: Design System Cut Sheet
Write-Host "[1/14] Creating: Design System Cut Sheet..." -ForegroundColor Cyan
$body1 = Get-Content ".github/ISSUE_TEMPLATES/01_design_system_cut_sheet.md" -Raw
gh issue create `
    --repo $repo `
    --title "[DESIGN] Create March Horizon Design System Cut Sheet" `
    --body $body1 `
    --label "design,documentation,critical,march-horizon,sprint-1" `
    --milestone "$milestone"
if ($LASTEXITCODE -eq 0) { $issueCount++; Write-Host "✓ Issue created" -ForegroundColor Green } else { Write-Host "✗ Failed" -ForegroundColor Red }
Start-Sleep -Seconds 1

# Issue 2: Custom Scrollbar
Write-Host "[2/14] Creating: Custom Scrollbar..." -ForegroundColor Cyan
$body2 = Get-Content ".github/ISSUE_TEMPLATES/02_custom_scrollbar.md" -Raw
gh issue create `
    --repo $repo `
    --title "[UI] Implement Custom March Horizon Scrollbar" `
    --body $body2 `
    --label "ui,enhancement,march-horizon,high-priority,sprint-1" `
    --milestone "$milestone"
if ($LASTEXITCODE -eq 0) { $issueCount++; Write-Host "✓ Issue created" -ForegroundColor Green } else { Write-Host "✗ Failed" -ForegroundColor Red }
Start-Sleep -Seconds 1

# Issue 3: Multi-Vertical Height Fix
Write-Host "[3/14] Creating: Multi-Vertical Height Fix..." -ForegroundColor Cyan
$body3 = Get-Content ".github/ISSUE_TEMPLATES/03_multivertical_height_fix.md" -Raw
gh issue create `
    --repo $repo `
    --title "[BUG] Multi-Vertical Management - Full Height Layout Fix" `
    --body $body3 `
    --label "bug,ui,march-horizon,high-priority,sprint-1" `
    --milestone "$milestone"
if ($LASTEXITCODE -eq 0) { $issueCount++; Write-Host "✓ Issue created" -ForegroundColor Green } else { Write-Host "✗ Failed" -ForegroundColor Red }
Start-Sleep -Seconds 1

# Issue 4: Debug Console - Network Tools
Write-Host "[4/14] Creating: Debug Console - Network Tools..." -ForegroundColor Cyan
$body4 = Get-Content ".github/ISSUE_TEMPLATES/04_debug_network_tools.md" -Raw
gh issue create `
    --repo $repo `
    --title "[FEATURE] Debug Console - Network Tools Tab" `
    --body $body4 `
    --label "feature,debug-console,march-horizon,high-priority,sprint-2" `
    --milestone "$milestone"
if ($LASTEXITCODE -eq 0) { $issueCount++; Write-Host "✓ Issue created" -ForegroundColor Green } else { Write-Host "✗ Failed" -ForegroundColor Red }
Start-Sleep -Seconds 1

# Issue 5: Debug Console - Monitoring
Write-Host "[5/14] Creating: Debug Console - Monitoring..." -ForegroundColor Cyan
$body5 = Get-Content ".github/ISSUE_TEMPLATES/05_debug_monitoring.md" -Raw
gh issue create `
    --repo $repo `
    --title "[FEATURE] Debug Console - Monitoring Tab" `
    --body $body5 `
    --label "feature,debug-console,march-horizon,high-priority,sprint-2" `
    --milestone "$milestone"
if ($LASTEXITCODE -eq 0) { $issueCount++; Write-Host "✓ Issue created" -ForegroundColor Green } else { Write-Host "✗ Failed" -ForegroundColor Red }
Start-Sleep -Seconds 1

# Issue 6: Debug Console - Transaction Audit
Write-Host "[6/14] Creating: Debug Console - Transaction Audit..." -ForegroundColor Cyan
$body6 = Get-Content ".github/ISSUE_TEMPLATES/06_debug_transaction_audit.md" -Raw
gh issue create `
    --repo $repo `
    --title "[FEATURE] Debug Console - Transaction Audit Tab" `
    --body $body6 `
    --label "feature,debug-console,march-horizon,high-priority,sprint-2" `
    --milestone "$milestone"
if ($LASTEXITCODE -eq 0) { $issueCount++; Write-Host "✓ Issue created" -ForegroundColor Green } else { Write-Host "✗ Failed" -ForegroundColor Red }
Start-Sleep -Seconds 1

# Issue 7: Debug Console - System Logs
Write-Host "[7/14] Creating: Debug Console - System Logs..." -ForegroundColor Cyan
$body7 = Get-Content ".github/ISSUE_TEMPLATES/07_debug_system_logs.md" -Raw
gh issue create `
    --repo $repo `
    --title "[FEATURE] Debug Console - System Logs Tab" `
    --body $body7 `
    --label "feature,debug-console,march-horizon,high-priority,sprint-2" `
    --milestone "$milestone"
if ($LASTEXITCODE -eq 0) { $issueCount++; Write-Host "✓ Issue created" -ForegroundColor Green } else { Write-Host "✗ Failed" -ForegroundColor Red }
Start-Sleep -Seconds 1

# Issue 8: Transaction Metrics Dashboard
Write-Host "[8/14] Creating: Transaction Metrics Dashboard..." -ForegroundColor Cyan
$body8 = Get-Content ".github/ISSUE_TEMPLATES/08_transaction_metrics.md" -Raw
gh issue create `
    --repo $repo `
    --title "[FEATURE] Transaction Metrics Dashboard" `
    --body $body8 `
    --label "feature,metrics,march-horizon,high-priority,sprint-3" `
    --milestone "$milestone"
if ($LASTEXITCODE -eq 0) { $issueCount++; Write-Host "✓ Issue created" -ForegroundColor Green } else { Write-Host "✗ Failed" -ForegroundColor Red }
Start-Sleep -Seconds 1

# Issue 9: Session, Terminal & RTSP Metrics
Write-Host "[9/14] Creating: Session, Terminal & RTSP Metrics..." -ForegroundColor Cyan
$body9 = Get-Content ".github/ISSUE_TEMPLATES/09_session_terminal_rtsp_metrics.md" -Raw
gh issue create `
    --repo $repo `
    --title "[FEATURE] Session, Terminal & RTSP Metrics System" `
    --body $body9 `
    --label "feature,metrics,march-horizon,high-priority,sprint-3" `
    --milestone "$milestone"
if ($LASTEXITCODE -eq 0) { $issueCount++; Write-Host "✓ Issue created" -ForegroundColor Green } else { Write-Host "✗ Failed" -ForegroundColor Red }
Start-Sleep -Seconds 1

# Issue 10: User Audit Log System
Write-Host "[10/14] Creating: User Audit Log System..." -ForegroundColor Cyan
$body10 = Get-Content ".github/ISSUE_TEMPLATES/10_user_audit_log.md" -Raw
gh issue create `
    --repo $repo `
    --title "[FEATURE] User Audit Log System" `
    --body $body10 `
    --label "feature,security,audit,march-horizon,high-priority,sprint-4" `
    --milestone "$milestone"
if ($LASTEXITCODE -eq 0) { $issueCount++; Write-Host "✓ Issue created" -ForegroundColor Green } else { Write-Host "✗ Failed" -ForegroundColor Red }
Start-Sleep -Seconds 1

# Issue 11: Main Dashboard
Write-Host "[11/14] Creating: Main Dashboard..." -ForegroundColor Cyan
$body11 = Get-Content ".github/ISSUE_TEMPLATES/11_main_dashboard.md" -Raw
gh issue create `
    --repo $repo `
    --title "[FEATURE] Main Dashboard Implementation" `
    --body $body11 `
    --label "feature,dashboard,march-horizon,high-priority,sprint-4" `
    --milestone "$milestone"
if ($LASTEXITCODE -eq 0) { $issueCount++; Write-Host "✓ Issue created" -ForegroundColor Green } else { Write-Host "✗ Failed" -ForegroundColor Red }
Start-Sleep -Seconds 1

# Issue 12: User Profile & Settings
Write-Host "[12/14] Creating: User Profile & Settings..." -ForegroundColor Cyan
$body12 = Get-Content ".github/ISSUE_TEMPLATES/12_user_profile_settings.md" -Raw
gh issue create `
    --repo $repo `
    --title "[FEATURE] User Profile & Settings Pages" `
    --body $body12 `
    --label "feature,user-management,march-horizon,medium-priority,sprint-5" `
    --milestone "$milestone"
if ($LASTEXITCODE -eq 0) { $issueCount++; Write-Host "✓ Issue created" -ForegroundColor Green } else { Write-Host "✗ Failed" -ForegroundColor Red }
Start-Sleep -Seconds 1

# Issue 13: Page Conversions
Write-Host "[13/14] Creating: Page Conversions..." -ForegroundColor Cyan
$body13 = Get-Content ".github/ISSUE_TEMPLATES/13_page_conversions.md" -Raw
gh issue create `
    --repo $repo `
    --title "[UI] Convert Pages to March Horizon Layout" `
    --body $body13 `
    --label "ui,march-horizon,high-priority,page-conversion,sprint-1" `
    --milestone "$milestone"
if ($LASTEXITCODE -eq 0) { $issueCount++; Write-Host "✓ Issue created" -ForegroundColor Green } else { Write-Host "✗ Failed" -ForegroundColor Red }
Start-Sleep -Seconds 1

# Issue 14: Component Standardization
Write-Host "[14/14] Creating: Component Standardization..." -ForegroundColor Cyan
$body14 = Get-Content ".github/ISSUE_TEMPLATES/14_component_standardization.md" -Raw
gh issue create `
    --repo $repo `
    --title "[UI] Component Standardization & UI Polish" `
    --body $body14 `
    --label "ui,march-horizon,polish,medium-priority,sprint-5" `
    --milestone "$milestone"
if ($LASTEXITCODE -eq 0) { $issueCount++; Write-Host "✓ Issue created" -ForegroundColor Green } else { Write-Host "✗ Failed" -ForegroundColor Red }

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "✓ COMPLETE!" -ForegroundColor Green
Write-Host "Created $issueCount of 14 issues successfully" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "View all issues at:" -ForegroundColor Yellow
Write-Host "https://github.com/$repo/issues?q=is%3Aissue+milestone%3A%22$milestone%22" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Review issues on GitHub" -ForegroundColor White
Write-Host "2. Add issues to your GitHub Project board" -ForegroundColor White
Write-Host "3. Start with Sprint 1 issues" -ForegroundColor White
Write-Host ""
