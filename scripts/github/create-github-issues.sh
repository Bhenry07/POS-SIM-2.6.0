#!/bin/bash

# GitHub Issues Batch Creation Script (Bash version)
# Creates all 14 March Horizon UI/UX Epic issues
# Requires: GitHub CLI (gh) installed and authenticated

# Run this script: ./create-github-issues.sh

echo "========================================"
echo "March Horizon UI/UX Epic - Issue Creator"
echo "Creating 14 GitHub Issues..."
echo "========================================"
echo ""

# Check if gh CLI is installed
if ! command -v gh &> /dev/null; then
    echo "ERROR: GitHub CLI (gh) is not installed!"
    echo "Please install from: https://cli.github.com/"
    echo "Then run: gh auth login"
    exit 1
fi

# Check if authenticated
if ! gh auth status &> /dev/null; then
    echo "ERROR: Not authenticated with GitHub!"
    echo "Please run: gh auth login"
    exit 1
fi

echo "✓ GitHub CLI authenticated"
echo ""

# Set repository (change if needed)
REPO="Bhenry07/pos-sim-ui"
MILESTONE="v2.1.0 March Horizon"

echo "Repository: $REPO"
echo "Milestone: $MILESTONE"
echo ""

# Create milestone if it doesn't exist
echo "Creating milestone '$MILESTONE'..."
gh milestone create "$MILESTONE" \
    --repo "$REPO" \
    --due-date "2025-03-31" \
    --description "March Horizon UI/UX Overhaul - Complete transformation to March Horizon design system with comprehensive feature additions (180-220 hours, 198+ tasks)" \
    2>/dev/null

if [ $? -eq 0 ]; then
    echo "✓ Milestone created"
else
    echo "ℹ Milestone already exists or couldn't be created (continuing...)"
fi
echo ""

ISSUE_COUNT=0

# Issue 1: Design System Cut Sheet
echo "[1/14] Creating: Design System Cut Sheet..."
gh issue create \
    --repo "$REPO" \
    --title "[DESIGN] Create March Horizon Design System Cut Sheet" \
    --body-file ".github/ISSUE_TEMPLATES/01_design_system_cut_sheet.md" \
    --label "design,documentation,critical,march-horizon,sprint-1" \
    --milestone "$MILESTONE"
[ $? -eq 0 ] && ((ISSUE_COUNT++)) && echo "✓ Issue created" || echo "✗ Failed"
sleep 1

# Issue 2: Custom Scrollbar
echo "[2/14] Creating: Custom Scrollbar..."
gh issue create \
    --repo "$REPO" \
    --title "[UI] Implement Custom March Horizon Scrollbar" \
    --body-file ".github/ISSUE_TEMPLATES/02_custom_scrollbar.md" \
    --label "ui,enhancement,march-horizon,high-priority,sprint-1" \
    --milestone "$MILESTONE"
[ $? -eq 0 ] && ((ISSUE_COUNT++)) && echo "✓ Issue created" || echo "✗ Failed"
sleep 1

# Issue 3: Multi-Vertical Height Fix
echo "[3/14] Creating: Multi-Vertical Height Fix..."
gh issue create \
    --repo "$REPO" \
    --title "[BUG] Multi-Vertical Management - Full Height Layout Fix" \
    --body-file ".github/ISSUE_TEMPLATES/03_multivertical_height_fix.md" \
    --label "bug,ui,march-horizon,high-priority,sprint-1" \
    --milestone "$MILESTONE"
[ $? -eq 0 ] && ((ISSUE_COUNT++)) && echo "✓ Issue created" || echo "✗ Failed"
sleep 1

# Issue 4: Debug Console - Network Tools
echo "[4/14] Creating: Debug Console - Network Tools..."
gh issue create \
    --repo "$REPO" \
    --title "[FEATURE] Debug Console - Network Tools Tab" \
    --body-file ".github/ISSUE_TEMPLATES/04_debug_network_tools.md" \
    --label "feature,debug-console,march-horizon,high-priority,sprint-2" \
    --milestone "$MILESTONE"
[ $? -eq 0 ] && ((ISSUE_COUNT++)) && echo "✓ Issue created" || echo "✗ Failed"
sleep 1

# Issue 5: Debug Console - Monitoring
echo "[5/14] Creating: Debug Console - Monitoring..."
gh issue create \
    --repo "$REPO" \
    --title "[FEATURE] Debug Console - Monitoring Tab" \
    --body-file ".github/ISSUE_TEMPLATES/05_debug_monitoring.md" \
    --label "feature,debug-console,march-horizon,high-priority,sprint-2" \
    --milestone "$MILESTONE"
[ $? -eq 0 ] && ((ISSUE_COUNT++)) && echo "✓ Issue created" || echo "✗ Failed"
sleep 1

# Issue 6: Debug Console - Transaction Audit
echo "[6/14] Creating: Debug Console - Transaction Audit..."
gh issue create \
    --repo "$REPO" \
    --title "[FEATURE] Debug Console - Transaction Audit Tab" \
    --body-file ".github/ISSUE_TEMPLATES/06_debug_transaction_audit.md" \
    --label "feature,debug-console,march-horizon,high-priority,sprint-2" \
    --milestone "$MILESTONE"
[ $? -eq 0 ] && ((ISSUE_COUNT++)) && echo "✓ Issue created" || echo "✗ Failed"
sleep 1

# Issue 7: Debug Console - System Logs
echo "[7/14] Creating: Debug Console - System Logs..."
gh issue create \
    --repo "$REPO" \
    --title "[FEATURE] Debug Console - System Logs Tab" \
    --body-file ".github/ISSUE_TEMPLATES/07_debug_system_logs.md" \
    --label "feature,debug-console,march-horizon,high-priority,sprint-2" \
    --milestone "$MILESTONE"
[ $? -eq 0 ] && ((ISSUE_COUNT++)) && echo "✓ Issue created" || echo "✗ Failed"
sleep 1

# Issue 8: Transaction Metrics Dashboard
echo "[8/14] Creating: Transaction Metrics Dashboard..."
gh issue create \
    --repo "$REPO" \
    --title "[FEATURE] Transaction Metrics Dashboard" \
    --body-file ".github/ISSUE_TEMPLATES/08_transaction_metrics.md" \
    --label "feature,metrics,march-horizon,high-priority,sprint-3" \
    --milestone "$MILESTONE"
[ $? -eq 0 ] && ((ISSUE_COUNT++)) && echo "✓ Issue created" || echo "✗ Failed"
sleep 1

# Issue 9: Session, Terminal & RTSP Metrics
echo "[9/14] Creating: Session, Terminal & RTSP Metrics..."
gh issue create \
    --repo "$REPO" \
    --title "[FEATURE] Session, Terminal & RTSP Metrics System" \
    --body-file ".github/ISSUE_TEMPLATES/09_session_terminal_rtsp_metrics.md" \
    --label "feature,metrics,march-horizon,high-priority,sprint-3" \
    --milestone "$MILESTONE"
[ $? -eq 0 ] && ((ISSUE_COUNT++)) && echo "✓ Issue created" || echo "✗ Failed"
sleep 1

# Issue 10: User Audit Log System
echo "[10/14] Creating: User Audit Log System..."
gh issue create \
    --repo "$REPO" \
    --title "[FEATURE] User Audit Log System" \
    --body-file ".github/ISSUE_TEMPLATES/10_user_audit_log.md" \
    --label "feature,security,audit,march-horizon,high-priority,sprint-4" \
    --milestone "$MILESTONE"
[ $? -eq 0 ] && ((ISSUE_COUNT++)) && echo "✓ Issue created" || echo "✗ Failed"
sleep 1

# Issue 11: Main Dashboard
echo "[11/14] Creating: Main Dashboard..."
gh issue create \
    --repo "$REPO" \
    --title "[FEATURE] Main Dashboard Implementation" \
    --body-file ".github/ISSUE_TEMPLATES/11_main_dashboard.md" \
    --label "feature,dashboard,march-horizon,high-priority,sprint-4" \
    --milestone "$MILESTONE"
[ $? -eq 0 ] && ((ISSUE_COUNT++)) && echo "✓ Issue created" || echo "✗ Failed"
sleep 1

# Issue 12: User Profile & Settings
echo "[12/14] Creating: User Profile & Settings..."
gh issue create \
    --repo "$REPO" \
    --title "[FEATURE] User Profile & Settings Pages" \
    --body-file ".github/ISSUE_TEMPLATES/12_user_profile_settings.md" \
    --label "feature,user-management,march-horizon,medium-priority,sprint-5" \
    --milestone "$MILESTONE"
[ $? -eq 0 ] && ((ISSUE_COUNT++)) && echo "✓ Issue created" || echo "✗ Failed"
sleep 1

# Issue 13: Page Conversions
echo "[13/14] Creating: Page Conversions..."
gh issue create \
    --repo "$REPO" \
    --title "[UI] Convert Pages to March Horizon Layout" \
    --body-file ".github/ISSUE_TEMPLATES/13_page_conversions.md" \
    --label "ui,march-horizon,high-priority,page-conversion,sprint-1" \
    --milestone "$MILESTONE"
[ $? -eq 0 ] && ((ISSUE_COUNT++)) && echo "✓ Issue created" || echo "✗ Failed"
sleep 1

# Issue 14: Component Standardization
echo "[14/14] Creating: Component Standardization..."
gh issue create \
    --repo "$REPO" \
    --title "[UI] Component Standardization & UI Polish" \
    --body-file ".github/ISSUE_TEMPLATES/14_component_standardization.md" \
    --label "ui,march-horizon,polish,medium-priority,sprint-5" \
    --milestone "$MILESTONE"
[ $? -eq 0 ] && ((ISSUE_COUNT++)) && echo "✓ Issue created" || echo "✗ Failed"

echo ""
echo "========================================"
echo "✓ COMPLETE!"
echo "Created $ISSUE_COUNT of 14 issues successfully"
echo "========================================"
echo ""
echo "View all issues at:"
echo "https://github.com/$REPO/issues?q=is%3Aissue+milestone%3A%22$MILESTONE%22"
echo ""
echo "Next steps:"
echo "1. Review issues on GitHub"
echo "2. Add issues to your GitHub Project board"
echo "3. Start with Sprint 1 issues"
echo ""
