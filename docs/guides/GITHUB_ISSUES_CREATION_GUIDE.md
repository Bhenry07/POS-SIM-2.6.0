# 🚀 GitHub Issues Batch Creation Guide

This guide shows you how to automatically create all 14 March Horizon UI/UX Epic issues in your GitHub repository.

---

## 📋 Prerequisites

### 1. Install GitHub CLI

**Windows:**

```powershell
winget install --id GitHub.cli
```

Or download from: https://cli.github.com/

**Mac:**

```bash
brew install gh
```

**Linux:**

```bash
# Debian/Ubuntu
sudo apt install gh

# Fedora/CentOS
sudo dnf install gh
```

### 2. Authenticate with GitHub

After installing, authenticate:

```bash
gh auth login
```

Follow the prompts:

1. Choose "GitHub.com"
2. Choose "HTTPS"
3. Choose "Login with a web browser"
4. Copy the one-time code
5. Press Enter to open browser
6. Paste code and authorize

Verify authentication:

```bash
gh auth status
```

---

## 🎯 Method 1: Automated Script (Recommended)

### Windows (PowerShell)

1. Open PowerShell in your project directory
2. Run the script:
   ```powershell
   .\create-github-issues.ps1
   ```

### Linux/Mac (Bash)

1. Make the script executable:

   ```bash
   chmod +x create-github-issues.sh
   ```

2. Run the script:
   ```bash
   ./create-github-issues.sh
   ```

### What the Script Does

1. ✅ Checks if GitHub CLI is installed and authenticated
2. ✅ Creates milestone "v2.1.0 March Horizon" (if it doesn't exist)
3. ✅ Creates all 14 issues with:
   - Full descriptions from templates
   - Appropriate labels (critical, high-priority, medium-priority, sprint labels)
   - Links to milestone
   - Proper categorization
4. ✅ Displays progress and summary

---

## 🎯 Method 2: Manual Creation (If Script Fails)

If the automated script doesn't work, you can create issues manually:

### Step 1: Create Milestone

Go to: https://github.com/Bhenry07/pos-sim-ui/milestones

Click "New milestone":

- **Title**: v2.1.0 March Horizon
- **Due date**: March 31, 2025
- **Description**: March Horizon UI/UX Overhaul - Complete transformation to March Horizon design system with comprehensive feature additions (180-220 hours, 198+ tasks)

### Step 2: Create Each Issue

For each of the 14 issue template files in `.github/ISSUE_TEMPLATES/`:

1. Go to: https://github.com/Bhenry07/pos-sim-ui/issues/new
2. Open the corresponding `.md` file (e.g., `01_design_system_cut_sheet.md`)
3. Copy the entire content (including the frontmatter at top)
4. Paste into GitHub issue description
5. Set the title from the template
6. Add labels from the template
7. Select milestone: "v2.1.0 March Horizon"
8. Click "Submit new issue"

### Issue List for Manual Creation

1. **[DESIGN] Create March Horizon Design System Cut Sheet**

   - File: `01_design_system_cut_sheet.md`
   - Labels: `design`, `documentation`, `critical`, `march-horizon`, `sprint-1`

2. **[UI] Implement Custom March Horizon Scrollbar**

   - File: `02_custom_scrollbar.md`
   - Labels: `ui`, `enhancement`, `march-horizon`, `high-priority`, `sprint-1`

3. **[BUG] Multi-Vertical Management - Full Height Layout Fix**

   - File: `03_multivertical_height_fix.md`
   - Labels: `bug`, `ui`, `march-horizon`, `high-priority`, `sprint-1`

4. **[FEATURE] Debug Console - Network Tools Tab**

   - File: `04_debug_network_tools.md`
   - Labels: `feature`, `debug-console`, `march-horizon`, `high-priority`, `sprint-2`

5. **[FEATURE] Debug Console - Monitoring Tab**

   - File: `05_debug_monitoring.md`
   - Labels: `feature`, `debug-console`, `march-horizon`, `high-priority`, `sprint-2`

6. **[FEATURE] Debug Console - Transaction Audit Tab**

   - File: `06_debug_transaction_audit.md`
   - Labels: `feature`, `debug-console`, `march-horizon`, `high-priority`, `sprint-2`

7. **[FEATURE] Debug Console - System Logs Tab**

   - File: `07_debug_system_logs.md`
   - Labels: `feature`, `debug-console`, `march-horizon`, `high-priority`, `sprint-2`

8. **[FEATURE] Transaction Metrics Dashboard**

   - File: `08_transaction_metrics.md`
   - Labels: `feature`, `metrics`, `march-horizon`, `high-priority`, `sprint-3`

9. **[FEATURE] Session, Terminal & RTSP Metrics System**

   - File: `09_session_terminal_rtsp_metrics.md`
   - Labels: `feature`, `metrics`, `march-horizon`, `high-priority`, `sprint-3`

10. **[FEATURE] User Audit Log System**

    - File: `10_user_audit_log.md`
    - Labels: `feature`, `security`, `audit`, `march-horizon`, `high-priority`, `sprint-4`

11. **[FEATURE] Main Dashboard Implementation**

    - File: `11_main_dashboard.md`
    - Labels: `feature`, `dashboard`, `march-horizon`, `high-priority`, `sprint-4`

12. **[FEATURE] User Profile & Settings Pages**

    - File: `12_user_profile_settings.md`
    - Labels: `feature`, `user-management`, `march-horizon`, `medium-priority`, `sprint-5`

13. **[UI] Convert Pages to March Horizon Layout**

    - File: `13_page_conversions.md`
    - Labels: `ui`, `march-horizon`, `high-priority`, `page-conversion`, `sprint-1`

14. **[UI] Component Standardization & UI Polish**
    - File: `14_component_standardization.md`
    - Labels: `ui`, `march-horizon`, `polish`, `medium-priority`, `sprint-5`

---

## 🎯 Method 3: One-by-One CLI Commands

If you prefer to create issues one at a time with CLI:

```bash
# Issue 1
gh issue create \
  --repo Bhenry07/pos-sim-ui \
  --title "[DESIGN] Create March Horizon Design System Cut Sheet" \
  --body-file ".github/ISSUE_TEMPLATES/01_design_system_cut_sheet.md" \
  --label "design,documentation,critical,march-horizon,sprint-1" \
  --milestone "v2.1.0 March Horizon"

# Issue 2
gh issue create \
  --repo Bhenry07/pos-sim-ui \
  --title "[UI] Implement Custom March Horizon Scrollbar" \
  --body-file ".github/ISSUE_TEMPLATES/02_custom_scrollbar.md" \
  --label "ui,enhancement,march-horizon,high-priority,sprint-1" \
  --milestone "v2.1.0 March Horizon"

# ... and so on for all 14 issues
```

---

## 📊 After Creating Issues

### 1. Verify Issues Were Created

Visit: https://github.com/Bhenry07/pos-sim-ui/issues?q=is%3Aissue+milestone%3A%22v2.1.0+March+Horizon%22

You should see all 14 issues.

### 2. Add Issues to GitHub Projects

#### For "POS-Sim-UI Issue Tracker" Project:

1. Go to your project: https://github.com/users/Bhenry07/projects/X
2. Click "Add items"
3. Search for milestone: "v2.1.0 March Horizon"
4. Select all 14 issues
5. Click "Add"

#### Organize by Sprint:

Create columns or views:

- **Sprint 1 - Foundation** (Issues #1, #2, #3, #13)
- **Sprint 2 - Debug Console** (Issues #4, #5, #6, #7)
- **Sprint 3 - Metrics** (Issues #8, #9)
- **Sprint 4 - Audit & Dashboard** (Issues #10, #11)
- **Sprint 5 - User Features & Polish** (Issues #12, #14)

### 3. Set Up Labels (if not created automatically)

Go to: https://github.com/Bhenry07/pos-sim-ui/labels

Create labels if they don't exist:

- `march-horizon` (color: purple)
- `critical` (color: red)
- `high-priority` (color: orange)
- `medium-priority` (color: yellow)
- `sprint-1`, `sprint-2`, `sprint-3`, `sprint-4`, `sprint-5` (color: blue)
- `debug-console` (color: teal)
- `metrics` (color: green)
- `audit` (color: brown)
- `dashboard` (color: indigo)

---

## ⚠️ Troubleshooting

### Issue: "gh: command not found"

**Solution**: Install GitHub CLI (see Prerequisites)

### Issue: "Not authenticated"

**Solution**: Run `gh auth login` and follow prompts

### Issue: "Milestone not found"

**Solution**: Create milestone manually first, then run script again

### Issue: Script execution policy error (Windows)

**Solution**: Run PowerShell as Administrator and execute:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

### Issue: Permission denied (Linux/Mac)

**Solution**: Make script executable:

```bash
chmod +x create-github-issues.sh
```

### Issue: Template file not found

**Solution**: Make sure you're running the script from the repository root directory where `.github/ISSUE_TEMPLATES/` exists

---

## 📝 Customization

### Change Repository

Edit the script and change:

```powershell
$repo = "Bhenry07/pos-sim-ui"  # Change to your repo
```

### Change Milestone Name

Edit the script and change:

```powershell
$milestone = "v2.1.0 March Horizon"  # Change to your milestone name
```

### Modify Labels

Edit each `gh issue create` command and change the `--label` parameter.

---

## ✅ Success Checklist

After running the script, verify:

- [ ] All 14 issues created
- [ ] Milestone "v2.1.0 March Horizon" exists
- [ ] All issues linked to milestone
- [ ] All issues have appropriate labels
- [ ] All issue descriptions are complete
- [ ] Issues added to GitHub Project board
- [ ] Issues organized by sprint

---

## 🎉 Next Steps

Once all issues are created:

1. **Review each issue** on GitHub to ensure content is correct
2. **Add issues to your GitHub Project** boards
3. **Assign team members** to issues (if applicable)
4. **Start with Sprint 1**:
   - Issue #1: Design System Cut Sheet (CRITICAL - start here!)
   - Issue #2: Custom Scrollbar
   - Issue #3: Multi-Vertical Height Fix
   - Issue #13: Page Conversions
5. **Track progress** in your GitHub Project board

---

## 📞 Need Help?

- GitHub CLI Documentation: https://cli.github.com/manual/
- GitHub Issues Guide: https://docs.github.com/en/issues
- GitHub Projects Guide: https://docs.github.com/en/issues/planning-and-tracking-with-projects

---

**Created**: October 12, 2025  
**Epic**: March Horizon UI/UX Overhaul (v2.1.0)  
**Total Issues**: 14  
**Total Effort**: 180-220 hours
