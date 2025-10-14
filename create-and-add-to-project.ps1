#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Creates March Horizon UI/UX Epic GitHub issues and adds them to project
.DESCRIPTION
    This script creates all 14 issues for the March Horizon UI/UX Epic
    and automatically adds them to the POS-Sim-UI Issue Tracker project.
#>

# Configuration
$repo = "Bhenry07/pos-sim-ui"
$milestone = "v2.1.0 March Horizon"
$projectNumber = 3  # POS-Sim-UI Issue Tracker
$owner = "Bhenry07"

# ANSI color codes for pretty output
$Green = "`e[32m"
$Yellow = "`e[33m"
$Blue = "`e[34m"
$Red = "`e[31m"
$Reset = "`e[0m"

Write-Host "${Blue}========================================${Reset}"
Write-Host "${Blue}March Horizon UI/UX Epic - Issue Creator${Reset}"
Write-Host "${Blue}========================================${Reset}"
Write-Host ""

# Check if gh CLI is installed
Write-Host "${Yellow}Checking GitHub CLI installation...${Reset}"
if (!(Get-Command gh -ErrorAction SilentlyContinue)) {
    Write-Host "${Red}Error: GitHub CLI (gh) is not installed.${Reset}"
    Write-Host "Install it with: ${Yellow}winget install --id GitHub.cli${Reset}"
    exit 1
}
Write-Host "${Green}✓ GitHub CLI is installed${Reset}"

# Check if authenticated
Write-Host "${Yellow}Checking GitHub authentication...${Reset}"
$authStatus = gh auth status 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "${Red}Error: Not authenticated with GitHub.${Reset}"
    Write-Host "Run: ${Yellow}gh auth login${Reset}"
    exit 1
}
Write-Host "${Green}✓ Authenticated with GitHub${Reset}"
Write-Host ""

# Create milestone
Write-Host "${Yellow}Creating milestone: $milestone${Reset}"
gh api repos/$repo/milestones -f title="$milestone" -f state="open" -f due_on="2025-03-31T23:59:59Z" 2>$null
if ($LASTEXITCODE -eq 0) {
    Write-Host "${Green}✓ Milestone created${Reset}"
} else {
    Write-Host "${Yellow}! Milestone may already exist (continuing...)${Reset}"
}
Write-Host ""

# Define all 14 issues
$issues = @(
    @{
        title = "[DESIGN] Create March Horizon Design System Cut Sheet"
        file = ".github/ISSUE_TEMPLATES/01_design_system_cut_sheet.md"
        labels = "design,documentation,critical,march-horizon,sprint-1"
    },
    @{
        title = "[UI] Implement Custom Scrollbar Styling"
        file = ".github/ISSUE_TEMPLATES/02_custom_scrollbar.md"
        labels = "ui,enhancement,march-horizon,sprint-1"
    },
    @{
        title = "[BUG] Fix Multi-Vertical Management Inner UI Height"
        file = ".github/ISSUE_TEMPLATES/03_multivertical_height_fix.md"
        labels = "bug,ui,march-horizon,sprint-1"
    },
    @{
        title = "[FEATURE] Build Debug Tools - Network Tools Panel"
        file = ".github/ISSUE_TEMPLATES/04_debug_network_tools.md"
        labels = "feature,debug-tools,march-horizon,sprint-2"
    },
    @{
        title = "[FEATURE] Build Debug Tools - Monitoring Panel"
        file = ".github/ISSUE_TEMPLATES/05_debug_monitoring.md"
        labels = "feature,debug-tools,march-horizon,sprint-2"
    },
    @{
        title = "[FEATURE] Build Debug Tools - Transaction Audit Panel"
        file = ".github/ISSUE_TEMPLATES/06_debug_transaction_audit.md"
        labels = "feature,debug-tools,march-horizon,sprint-2"
    },
    @{
        title = "[FEATURE] Build Debug Tools - System Logs Panel"
        file = ".github/ISSUE_TEMPLATES/07_debug_system_logs.md"
        labels = "feature,debug-tools,march-horizon,sprint-2"
    },
    @{
        title = "[FEATURE] Implement Status Tracking Metrics - Transactions"
        file = ".github/ISSUE_TEMPLATES/08_transaction_metrics.md"
        labels = "feature,metrics,march-horizon,sprint-3"
    },
    @{
        title = "[FEATURE] Implement Status Tracking Metrics - Sessions/Terminals/RTSP"
        file = ".github/ISSUE_TEMPLATES/09_session_terminal_rtsp_metrics.md"
        labels = "feature,metrics,march-horizon,sprint-3"
    },
    @{
        title = "[FEATURE] Build User Audit Log System"
        file = ".github/ISSUE_TEMPLATES/10_user_audit_log.md"
        labels = "feature,security,high-priority,march-horizon,sprint-3"
    },
    @{
        title = "[FEATURE] Build Main Dashboard Page"
        file = ".github/ISSUE_TEMPLATES/11_main_dashboard.md"
        labels = "feature,ui,high-priority,march-horizon,sprint-4"
    },
    @{
        title = "[FEATURE] Build User Profile and User Settings Pages"
        file = ".github/ISSUE_TEMPLATES/12_user_profile_settings.md"
        labels = "feature,ui,march-horizon,sprint-4"
    },
    @{
        title = "[CONVERSION] Convert All Pages to March Horizon UI"
        file = ".github/ISSUE_TEMPLATES/13_page_conversions.md"
        labels = "ui,enhancement,high-priority,march-horizon,sprint-5"
    },
    @{
        title = "[REFACTOR] Standardize Components Across Application"
        file = ".github/ISSUE_TEMPLATES/14_component_standardization.md"
        labels = "refactor,technical-debt,march-horizon,sprint-5"
    }
)

Write-Host "${Blue}Creating $($issues.Count) GitHub issues...${Reset}"
Write-Host ""

$createdIssues = @()
$issueNumber = 1

foreach ($issue in $issues) {
    Write-Host "${Yellow}[$issueNumber/$($issues.Count)] Creating: $($issue.title)${Reset}"
    
    # Read the issue body from template
    $body = Get-Content $issue.file -Raw
    
    # Create the issue and capture the issue number
    $result = gh issue create `
        --repo $repo `
        --title $issue.title `
        --body $body `
        --label $issue.labels `
        --milestone "$milestone" 2>&1
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "${Green}  ✓ Issue created${Reset}"
        
        # Extract issue number from URL (format: https://github.com/owner/repo/issues/123)
        if ($result -match '/issues/(\d+)') {
            $issueNum = $matches[1]
            $createdIssues += $issueNum
            Write-Host "${Blue}  → Issue #$issueNum${Reset}"
        }
    } else {
        Write-Host "${Red}  ✗ Failed to create issue${Reset}"
        Write-Host "${Red}  Error: $result${Reset}"
    }
    
    $issueNumber++
    Start-Sleep -Seconds 1  # Rate limiting
}

Write-Host ""
Write-Host "${Blue}========================================${Reset}"
Write-Host "${Green}✓ Issue creation complete!${Reset}"
Write-Host "${Blue}========================================${Reset}"
Write-Host ""

# Now add all issues to the project
if ($createdIssues.Count -gt 0) {
    Write-Host "${Blue}Adding $($createdIssues.Count) issues to project...${Reset}"
    Write-Host ""
    
    $addedCount = 0
    foreach ($issueNum in $createdIssues) {
        Write-Host "${Yellow}Adding issue #$issueNum to project...${Reset}"
        
        # Add item to project using the new gh project item-add command
        $addResult = gh project item-add $projectNumber `
            --owner $owner `
            --url "https://github.com/$repo/issues/$issueNum" 2>&1
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host "${Green}  ✓ Added to project${Reset}"
            $addedCount++
        } else {
            Write-Host "${Yellow}  ! Could not add to project: $addResult${Reset}"
        }
        
        Start-Sleep -Milliseconds 500  # Small delay
    }
    
    Write-Host ""
    Write-Host "${Blue}========================================${Reset}"
    Write-Host "${Green}✓ Added $addedCount/$($createdIssues.Count) issues to project!${Reset}"
    Write-Host "${Blue}========================================${Reset}"
    Write-Host ""
}

# Summary
Write-Host "${Green}Summary:${Reset}"
Write-Host "  • Issues created: $($createdIssues.Count)"
Write-Host "  • Issues added to project: $addedCount"
Write-Host "  • Milestone: $milestone"
Write-Host "  • Project: POS-Sim-UI Issue Tracker (#$projectNumber)"
Write-Host ""
Write-Host "${Blue}View issues:${Reset} https://github.com/$repo/issues?q=milestone%3A%22v2.1.0+March+Horizon%22"
Write-Host "${Blue}View project:${Reset} https://github.com/users/$owner/projects/$projectNumber"
Write-Host ""
Write-Host "${Green}🎉 All done! Your March Horizon epic is ready to go!${Reset}"
Write-Host ""
