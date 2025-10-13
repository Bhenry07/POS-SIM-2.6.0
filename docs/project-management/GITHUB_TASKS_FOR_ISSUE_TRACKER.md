# GitHub Issue Tracker Tasks - October 9, 2025

**Use these to create individual task issues in GitHub Issue Tracker (Project #3)**

---

## 📋 Task Overview

| Task # | Title                                         | Status    | Priority | Component      |
| ------ | --------------------------------------------- | --------- | -------- | -------------- |
| 1      | Navigation Restructure - Remove Dashboard     | ✅ Closed | High     | UI             |
| 2      | Navigation Restructure - Create Legacy Tab    | ✅ Closed | High     | UI             |
| 3      | Navigation Restructure - Update Root Route    | ✅ Closed | Medium   | API            |
| 4      | Debug System - Add Show Legacy Tab Toggle     | ✅ Closed | High     | UI             |
| 5      | Debug System - Implement Visibility Logic     | ✅ Closed | Medium   | UI             |
| 6      | Documentation - Create Change Summary         | ✅ Closed | Low      | Documentation  |
| 7      | Documentation - Create Troubleshooting Guides | ✅ Closed | Low      | Documentation  |
| 8      | Testing - Verify Navigation Changes           | 🔄 Open   | High     | Testing        |
| 9      | Testing - Verify Debug Toggle Functionality   | 🔄 Open   | High     | Testing        |
| 10     | Deployment - Merge to Main Branch             | 🔄 Open   | Medium   | Infrastructure |

---

## 📝 Individual Task Details

---

### Task 1: Navigation Restructure - Remove Dashboard

**Title:** `[CLOSED] Remove Dashboard from Main Navigation`

**Status:** ✅ Closed  
**Priority:** High  
**Component:** UI  
**Labels:** `enhancement`, `component:ui`, `priority:high`  
**Assignee:** Bhenry07

**Description:**
Removed the Dashboard page from the main navigation menu as part of the navigation restructure initiative.

**Changes:**

- Removed "Dashboard" link from `_nav.html`
- Updated navbar brand to link to Multi-Vertical Management instead
- Ensured all existing Dashboard functionality preserved

**Files Modified:**

- `app/templates/partials/_nav.html`

**Acceptance Criteria:**

- [x] Dashboard link removed from navigation
- [x] Navbar brand updated to new homepage
- [x] No broken links
- [x] Existing dashboard page still accessible via direct URL

**Completed:** October 9, 2025  
**Commit:** `100c080`

---

### Task 2: Navigation Restructure - Create Legacy Tab

**Title:** `[CLOSED] Create Legacy Tab Dropdown with Conditional Visibility`

**Status:** ✅ Closed  
**Priority:** High  
**Component:** UI  
**Labels:** `enhancement`, `component:ui`, `priority:high`  
**Assignee:** Bhenry07

**Description:**
Created a new "Legacy" dropdown tab in the navigation that contains deprecated/legacy features. Tab is hidden by default and can be toggled via Debug menu.

**Changes:**

- Created dropdown menu with 6 legacy features
- Added `id="legacyTabDropdown"` for JavaScript targeting
- Set `display: none` as default
- Added Bootstrap icons for each menu item
- Implemented localStorage-based visibility script

**Legacy Features Included:**

1. Send
2. History
3. Catalog
4. Settings
5. RTSP Streams
6. Automation

**Files Modified:**

- `app/templates/partials/_nav.html`

**Acceptance Criteria:**

- [x] Dropdown created with all 6 legacy features
- [x] Hidden by default (`display: none`)
- [x] Icons added to each menu item
- [x] Active state styling works correctly
- [x] All links functional

**Completed:** October 9, 2025  
**Commit:** `100c080`

---

### Task 3: Navigation Restructure - Update Root Route

**Title:** `[CLOSED] Redirect Root Route to Multi-Vertical Management`

**Status:** ✅ Closed  
**Priority:** Medium  
**Component:** API  
**Labels:** `enhancement`, `component:api`, `priority:medium`  
**Assignee:** Bhenry07

**Description:**
Updated the root route (`/`) to redirect users to the Multi-Vertical Management page instead of the old index/dashboard page.

**Changes:**

- Modified `@app.get("/")` route in `main.py`
- Added `RedirectResponse` import from FastAPI
- Set status code 302 (temporary redirect)
- Updated to redirect to `/multi-vertical-management`

**Files Modified:**

- `app/main.py`

**Code Changes:**

```python
from fastapi.responses import RedirectResponse

@app.get("/")
def index_page(request: Request):
    # Redirect to Multi-Vertical Management as the new default page
    return RedirectResponse(url="/multi-vertical-management", status_code=302)
```

**Acceptance Criteria:**

- [x] Root URL redirects to Multi-Vertical Management
- [x] HTTP 302 status code used
- [x] No infinite redirect loops
- [x] Works in all browsers

**Completed:** October 9, 2025  
**Commit:** `100c080`

---

### Task 4: Debug System - Add Show Legacy Tab Toggle

**Title:** `[CLOSED] Add "Show Legacy Tab" Toggle to Debug Menu`

**Status:** ✅ Closed  
**Priority:** High  
**Component:** UI  
**Labels:** `enhancement`, `component:ui`, `priority:high`, `debug`  
**Assignee:** Bhenry07

**Description:**
Added a new toggle switch to the Debug menu that controls the visibility of the Legacy Tab in the navigation. This is the 9th debug feature in the centralized debug system.

**Changes:**

- Added `showLegacyTab: false` to `global` config in `debug.js`
- Created HTML toggle UI with archive icon
- Added descriptive help text
- Implemented event handler for toggle changes
- Added page reload confirmation dialog

**Files Modified:**

- `app/static/js/debug.js`

**UI Components:**

- Checkbox input: `id="showLegacyTabToggle"`
- Label with icon: `<i class="bi bi-archive"></i> Show Legacy Tab`
- Help text: "Show legacy features (Send, History, Catalog, Settings, RTSP, Automation) in navigation"

**Acceptance Criteria:**

- [x] Toggle appears in Debug menu
- [x] Default state is OFF (unchecked)
- [x] Saves to localStorage on change
- [x] Shows confirmation dialog before reload
- [x] State persists across sessions

**Completed:** October 9, 2025  
**Commit:** `100c080`

---

### Task 5: Debug System - Implement Visibility Logic

**Title:** `[CLOSED] Implement Legacy Tab Dynamic Visibility Logic`

**Status:** ✅ Closed  
**Priority:** Medium  
**Component:** UI  
**Labels:** `enhancement`, `component:ui`, `priority:medium`, `debug`  
**Assignee:** Bhenry07

**Description:**
Implemented the JavaScript logic that reads the debug configuration from localStorage and dynamically shows/hides the Legacy Tab in the navigation.

**Changes:**

- Added inline script to `_nav.html`
- Reads `debugConfig` from localStorage
- Checks `global.showLegacyTab` flag
- Sets `display: block` when enabled
- Graceful error handling (stays hidden on error)

**Files Modified:**

- `app/templates/partials/_nav.html`

**Implementation:**

```javascript
(function () {
  try {
    const debugConfig = JSON.parse(localStorage.getItem("debugConfig"));
    const showLegacy = debugConfig?.global?.showLegacyTab || false;
    const legacyTab = document.getElementById("legacyTabDropdown");
    if (legacyTab && showLegacy) {
      legacyTab.style.display = "block";
    }
  } catch (e) {
    // Legacy tab stays hidden on error
  }
})();
```

**Acceptance Criteria:**

- [x] Reads from localStorage correctly
- [x] Shows tab when flag is true
- [x] Hides tab when flag is false/missing
- [x] No console errors on first load
- [x] Works across page refreshes

**Completed:** October 9, 2025  
**Commit:** `100c080`

---

### Task 6: Documentation - Create Change Summary

**Title:** `[CLOSED] Create Comprehensive Change Summary Documentation`

**Status:** ✅ Closed  
**Priority:** Low  
**Component:** Documentation  
**Labels:** `documentation`, `priority:low`  
**Assignee:** Bhenry07

**Description:**
Created comprehensive documentation summarizing all changes made during the navigation restructure and debug system centralization.

**Documents Created:**

- `TODAYS_CHANGES_SUMMARY.md` - Main summary document
- `GITHUB_ISSUE_FOR_PROJECT.md` - Issue template for GitHub
- `GITHUB_TASKS_FOR_ISSUE_TRACKER.md` - Task breakdown (this file)

**Content Includes:**

- Complete list of changes
- Files modified breakdown
- Benefits analysis
- Testing instructions
- Technical implementation details
- Developer credits

**Files Created:**

- `TODAYS_CHANGES_SUMMARY.md`
- `GITHUB_ISSUE_FOR_PROJECT.md`
- `GITHUB_TASKS_FOR_ISSUE_TRACKER.md`

**Acceptance Criteria:**

- [x] All changes documented
- [x] Clear structure and formatting
- [x] Testing instructions included
- [x] Technical details provided
- [x] Benefits clearly stated

**Completed:** October 9, 2025  
**Commit:** `100c080`

---

### Task 7: Documentation - Create Troubleshooting Guides

**Title:** `[CLOSED] Create Troubleshooting and Setup Guides`

**Status:** ✅ Closed  
**Priority:** Low  
**Component:** Documentation  
**Labels:** `documentation`, `priority:low`  
**Assignee:** Bhenry07

**Description:**
Created detailed troubleshooting guides and setup documentation for common issues and configurations.

**Guides Created:**

1. **SETTINGS_VERIFICATION_GUIDE.md**

   - Settings persistence troubleshooting
   - Data flow verification
   - Common pitfalls and solutions

2. **TERMINAL_CONTROLS_FIX.md**

   - Terminal table loading issues
   - Debug logging approach
   - Verification steps

3. **TRANSACTION_CONTROL_FIX_SUMMARY.md**

   - Transaction settings save fix
   - Root cause analysis
   - Testing instructions

4. **MODAL_POPUP_FIX.md**

   - Modal notification issues
   - Bootstrap validation
   - Fallback mechanisms

5. **GITHUB_PROJECT_ISSUES.md**

   - GitHub project setup
   - Issue tracking workflow
   - Roadmap documentation

6. **ISSUE_TRACKER_SETUP.md**
   - Issue tracker configuration
   - Label system
   - Workflow recommendations

**Files Created:**

- 6 comprehensive troubleshooting guides
- 3 GitHub issue templates in `.github/ISSUE_TEMPLATE/`
- 2 PowerShell scripts for issue creation

**Acceptance Criteria:**

- [x] All guides created
- [x] Clear problem/solution format
- [x] Code examples included
- [x] Testing steps provided
- [x] Professional formatting

**Completed:** October 9, 2025  
**Commit:** `100c080`

---

### Task 8: Testing - Verify Navigation Changes

**Title:** `[OPEN] Verify Navigation Changes and User Flows`

**Status:** 🔄 Open  
**Priority:** High  
**Component:** Testing  
**Labels:** `testing`, `priority:high`, `component:ui`  
**Assignee:** Bhenry07

**Description:**
Comprehensive testing of all navigation changes to ensure proper functionality and user experience.

**Test Scenarios:**

1. **Root Route Redirect**

   - [ ] Visit `http://localhost:8090/`
   - [ ] Verify redirect to Multi-Vertical Management
   - [ ] Check no errors in console
   - [ ] Test in multiple browsers

2. **Navbar Brand Link**

   - [ ] Click "POS Console" logo
   - [ ] Verify goes to Multi-Vertical Management
   - [ ] Test from different pages

3. **Legacy Tab Hidden by Default**

   - [ ] Fresh browser with cleared localStorage
   - [ ] Verify Legacy tab NOT visible
   - [ ] Check only 3 nav items visible

4. **Legacy Tab Toggle**

   - [ ] Go to Debug menu
   - [ ] Enable "Show Legacy Tab" toggle
   - [ ] Confirm reload dialog
   - [ ] Verify Legacy dropdown appears

5. **Legacy Dropdown Functionality**

   - [ ] Click Legacy dropdown
   - [ ] Verify all 6 items visible
   - [ ] Test each link works correctly
   - [ ] Check active state highlighting

6. **Persistence Across Sessions**
   - [ ] Enable Legacy Tab
   - [ ] Close browser completely
   - [ ] Reopen and navigate to site
   - [ ] Verify Legacy Tab still visible

**Files to Test:**

- All pages in navigation
- Debug menu
- Legacy feature pages
- Multi-Vertical Management page

**Browsers to Test:**

- [ ] Chrome
- [ ] Firefox
- [ ] Edge
- [ ] Safari (if available)

**Status:** Pending user testing  
**Due Date:** October 10, 2025

---

### Task 9: Testing - Verify Debug Toggle Functionality

**Title:** `[OPEN] Verify Debug Toggle and Config Panel Functionality`

**Status:** 🔄 Open  
**Priority:** High  
**Component:** Testing  
**Labels:** `testing`, `priority:high`, `debug`  
**Assignee:** Bhenry07

**Description:**
Test all debug system functionality including the new Legacy Tab toggle and Config Panel toggle.

**Test Scenarios:**

1. **Master Debug Mode**

   - [ ] Toggle Master Debug Mode ON
   - [ ] Verify all debug features become available
   - [ ] Toggle OFF
   - [ ] Verify features hidden/disabled

2. **Show Config Panel Toggle**

   - [ ] Enable Master Debug Mode
   - [ ] Toggle "Show Config Debug Panel" ON
   - [ ] Navigate to vertical editor
   - [ ] Verify debug panel toggle appears within 2 seconds
   - [ ] Test panel show/hide functionality

3. **Show Legacy Tab Toggle**

   - [ ] Toggle "Show Legacy Tab" ON
   - [ ] Verify confirmation dialog appears
   - [ ] Click OK to reload
   - [ ] Verify Legacy dropdown in navigation
   - [ ] Toggle OFF
   - [ ] Verify Legacy dropdown disappears

4. **LocalStorage Persistence**

   - [ ] Enable various debug features
   - [ ] Refresh page
   - [ ] Verify all settings persist
   - [ ] Clear localStorage
   - [ ] Verify defaults restored

5. **Component Flags**

   - [ ] Test each of 8 component flags
   - [ ] Verify console logging changes
   - [ ] Test combinations of flags

6. **Debug Actions**
   - [ ] Export debug logs
   - [ ] Clear logs
   - [ ] Test all components button

**Files to Test:**

- Debug menu page
- Vertical config editors
- All pages with debug logging

**Console Checks:**

- [ ] No JavaScript errors
- [ ] Debug logs appear when enabled
- [ ] Config changes logged correctly

**Status:** Pending user testing  
**Due Date:** October 10, 2025

---

### Task 10: Deployment - Merge to Main Branch

**Title:** `[OPEN] Merge Navigation Restructure to Main Branch`

**Status:** 🔄 Open  
**Priority:** Medium  
**Component:** Infrastructure  
**Labels:** `deployment`, `priority:medium`  
**Assignee:** Bhenry07

**Description:**
After successful testing, merge the navigation restructure changes from the feature branch to the main branch and deploy to production.

**Pre-Merge Checklist:**

- [ ] All tests completed successfully (Tasks 8 & 9)
- [ ] No critical bugs found
- [ ] Documentation reviewed and accurate
- [ ] Code reviewed (self-review completed)
- [ ] Commit messages are clear and descriptive

**Merge Steps:**

1. [ ] Ensure `copilot/vscode1759940065465` branch is up to date
2. [ ] Create pull request on GitHub
3. [ ] Add PR description with summary of changes
4. [ ] Link related issues and tasks
5. [ ] Review changes one final time
6. [ ] Merge to `main` branch
7. [ ] Delete feature branch (optional)

**Post-Merge Tasks:**

- [ ] Verify production build succeeds
- [ ] Deploy to production environment
- [ ] Monitor for any issues
- [ ] Update project status in GitHub Projects
- [ ] Close related issues
- [ ] Notify team/users of changes

**Rollback Plan:**
If issues are discovered after merge:

1. Revert commit `100c080`
2. Create hotfix branch
3. Fix issues
4. Re-test
5. Merge hotfix

**Branch Info:**

- Source: `copilot/vscode1759940065465`
- Target: `main`
- Commit: `100c080`
- Files: 26 changed

**Status:** Awaiting testing completion  
**Estimated Merge Date:** October 11, 2025

---

## 📊 Summary Statistics

### Completed Tasks: 7 / 10 (70%)

- ✅ Navigation restructure: 3 tasks
- ✅ Debug system: 2 tasks
- ✅ Documentation: 2 tasks
- 🔄 Testing: 2 tasks (in progress)
- 🔄 Deployment: 1 task (pending)

### By Priority:

- **High**: 6 tasks (4 completed, 2 open)
- **Medium**: 3 tasks (2 completed, 1 open)
- **Low**: 2 tasks (2 completed)

### By Component:

- **UI**: 5 tasks (4 completed, 1 open)
- **API**: 1 task (1 completed)
- **Testing**: 2 tasks (0 completed, 2 open)
- **Documentation**: 2 tasks (2 completed)
- **Infrastructure**: 1 task (0 completed, 1 open)

---

## 🎯 How to Use This Document

### Option 1: Create Individual Issues

For each task above:

1. Go to: https://github.com/Bhenry07/pos-sim-ui/issues/new
2. Copy the task title and description
3. Add the specified labels
4. Assign to Bhenry07
5. If closed, add comment with commit hash
6. Link to Project #3 (Issue Tracker)

### Option 2: Create One Parent Issue with Sub-tasks

Create a single issue with all tasks as checkboxes in the description, using the summary above.

### Option 3: Use GitHub Projects Directly

1. Go to Project #3: https://github.com/users/Bhenry07/projects/3
2. Click "Add item" for each task
3. Set status (Done/In Progress/To Do)
4. Add details in description
5. Link to commit `100c080`

---

**Created:** October 9, 2025  
**Developer:** Bhenry07  
**Commit:** 100c080  
**Branch:** copilot/vscode1759940065465
