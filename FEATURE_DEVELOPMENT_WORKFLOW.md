# Feature Development Workflow

**Version:** 1.0  
**Last Updated:** October 14, 2025  
**Purpose:** Standardized process for adding new features to POS-Sim-UI

---

## 🎯 The Golden Rule

**"Research → Propose → Approve → Implement → Document"**

Every new feature follows this exact workflow. No exceptions.

---

## 📋 Standard Workflow (5 Phases)

### **Phase 1: RESEARCH** 🔍

**Before proposing anything, AI must:**

1. ✅ Read `DESIGN_AND_DEVELOPMENT_PLAYBOOK.md`
2. ✅ Read `docs/MARCH_HORIZON_DESIGN_SYSTEM.md`
3. ✅ Search for similar existing features in codebase
4. ✅ Identify reusable components (stat cards, modals, tables, etc.)
5. ✅ Find relevant API endpoints
6. ✅ Check existing JavaScript patterns
7. ✅ Review page architecture patterns

**Tools to Use:**

- `semantic_search` - Find similar implementations
- `grep_search` - Find specific patterns/functions
- `read_file` - Study existing code structure
- `file_search` - Locate component files

**Output:** Written summary of findings:

```
✅ Found reusable components:
  - Stat cards in users.html (lines 49-95)
  - Vertical cards in multi-vertical-management.html (lines 200-450)

✅ API endpoints available:
  - POST /api/verticals/{type}/streams/start
  - GET /api/verticals/{type}/streams/status

✅ JavaScript patterns:
  - Real-time polling: updateVerticalStatuses() in verticals-basic.js
  - Animation: animateValue() function exists
```

---

### **Phase 2: PROPOSE** 📝

**AI creates detailed implementation plan including:**

#### **A. Component Reuse Map**

```
Section 1: Stat Cards
  └─ Reuse from: app/templates/pages/users.html (lines 49-95)
  └─ Modifications: Change labels and icon colors only
  └─ No new CSS needed: ✅

Section 2: Action Buttons
  └─ Reuse from: Existing button patterns in sidebar_layout.html
  └─ New functions needed: startAllStreams(), stopAllStreams()
  └─ Will call existing APIs: POST /api/verticals/{type}/streams/start
```

#### **B. Visual Mockup (ASCII or Description)**

```
┌─────────────────────────────────────────────┐
│  [STAT]  [STAT]  [STAT]  [STAT]             │ ← Reused component
├─────────────────────────────────────────────┤
│  [🟢 Start All RTSP]  [🔴 Stop All RTSP]    │ ← New section
├─────────────────────────────────────────────┤
│  ┌─────────┐  ┌─────────┐  ┌─────────┐     │
│  │Vertical │  │Vertical │  │Vertical │     │ ← Reused component
│  └─────────┘  └─────────┘  └─────────┘     │
└─────────────────────────────────────────────┘
```

#### **C. Files to Create/Modify**

```
NEW FILES:
  ✅ app/templates/pages/dashboard.html
  ✅ app/static/js/dashboard.js

MODIFIED FILES:
  ✅ app/main.py (add route)
  ✅ app/templates/layouts/sidebar_layout.html (update nav)

NO NEW CSS NEEDED: All components already styled
```

#### **D. Design System Compliance**

```
Colors Used:
  ✅ Success buttons: Persian Green (#1F9987)
  ✅ Danger buttons: Red Orange (#DD1C1A)
  ✅ Primary: Masitee Blue (#0067AB)
  ✅ Accent: Cyan (#00AEEF)

Theme Support:
  ✅ Light theme: Inherits from existing components
  ✅ Dark theme: Inherits from existing components
```

#### **E. Key Questions for User**

```
1. Do you want [specific feature detail]?
2. Should [component] behave like [existing pattern]?
3. Any preferences on [design choice]?
```

---

### **Phase 3: APPROVAL** ✋

**AI MUST WAIT for explicit user approval:**

- ✅ User says: "approved", "yes", "go ahead", "looks good", etc.
- ❌ User asks questions → Answer them, refine proposal
- ❌ User suggests changes → Update proposal, wait for approval again

**DO NOT WRITE CODE until approval is given!**

---

### **Phase 4: IMPLEMENT** 💻

**Implementation Checklist:**

#### **Step 1: Create Files in Order**

1. ✅ HTML template first (structure)
2. ✅ JavaScript file second (functionality)
3. ✅ Route/backend third (integration)
4. ✅ Navigation updates fourth (access)

#### **Step 2: Follow Established Patterns**

- ✅ Copy exact HTML structure from reference files
- ✅ Copy exact CSS classes (don't create new ones)
- ✅ Use existing JavaScript patterns
- ✅ Call existing API endpoints
- ✅ Maintain naming conventions

#### **Step 3: Include Required Elements**

```html
<!-- Every page MUST have: -->
{% extends "layouts/sidebar_layout.html" %} {% block title %}[Page Title]{%
endblock %} {% block styles %}
<!-- Page-specific styles with light AND dark theme -->
{% endblock %} {% block content %}
<!-- Page content -->
{% endblock %} {% block scripts %}
<!-- Page-specific JavaScript -->
{% endblock %}
```

#### **Step 4: Test Checklist**

- ✅ Light theme renders correctly
- ✅ Dark theme renders correctly
- ✅ Responsive on mobile
- ✅ No console errors
- ✅ API calls work
- ✅ Real-time updates work (if applicable)
- ✅ Buttons/actions work as expected

---

### **Phase 5: DOCUMENT** 📚

**After successful implementation, create:**

#### **A. Feature Completion Document**

```markdown
# [FEATURE_NAME]\_COMPLETE.md

## Overview

Brief description of what was added

## Files Created

- app/templates/pages/[file].html
- app/static/js/[file].js

## Files Modified

- app/main.py (added route)

## Components Reused

- Stat cards from users.html
- Vertical cards from multi-vertical-management.html

## Testing Completed

✅ Light theme
✅ Dark theme
✅ Mobile responsive
✅ API integration

## Screenshots

[If applicable]

## Next Steps

[If any follow-up work needed]
```

#### **B. Update ISSUES_TRACKER.md**

If this was part of an issue/sprint:

```markdown
- Issue #XX: [Feature Name]
  Status: ✅ COMPLETE
  Completed: October 14, 2025
  Files: dashboard.html, dashboard.js, main.py
```

#### **C. Update DESIGN_AND_DEVELOPMENT_PLAYBOOK.md**

If this introduces a NEW reusable component:

```markdown
### X. New Component Name

**Found in:** `app/templates/pages/[file].html` (lines X-Y)

#### Visual Structure

[HTML structure]

#### When to Use

[Use cases]

#### Key Features

[Features list]
```

---

## 📊 Workflow Template (Copy/Paste for Each Feature)

```markdown
# Feature: [FEATURE_NAME]

## PHASE 1: RESEARCH ✅

**Existing Components Found:**

- [Component] in [file] (lines X-Y)
- [Component] in [file] (lines X-Y)

**API Endpoints Available:**

- [Method] [endpoint]
- [Method] [endpoint]

**JavaScript Patterns:**

- [Pattern] in [file]
- [Pattern] in [file]

**Design System Reference:**

- Colors: [list colors to use]
- Components: [list components to reuse]

---

## PHASE 2: PROPOSAL 📝

### Component Reuse Map

[Detailed map]

### Visual Layout

[ASCII mockup]

### Files Plan

NEW: [list]
MODIFIED: [list]

### Design Compliance

- Colors: ✅ March Horizon palette
- Theme: ✅ Light + Dark support
- Components: ✅ Reusing [X], [Y], [Z]

### Questions for User

1. [Question]
2. [Question]

**⚠️ WAITING FOR APPROVAL**

---

## PHASE 3: APPROVAL ✋

Status: [ ] Pending [ ] Approved [ ] Changes Requested

---

## PHASE 4: IMPLEMENTATION 💻

Status: [ ] Not Started [ ] In Progress [ ] Complete

**Implementation Log:**

- [ ] Created [file]
- [ ] Created [file]
- [ ] Modified [file]
- [ ] Tested light theme
- [ ] Tested dark theme
- [ ] Tested functionality

---

## PHASE 5: DOCUMENTATION 📚

Status: [ ] Not Started [ ] Complete

**Documentation Created:**

- [ ] [FEATURE_NAME]\_COMPLETE.md
- [ ] Updated ISSUES_TRACKER.md
- [ ] Updated playbook (if needed)

---

## COMPLETION CHECKLIST ✅

- [ ] All phases complete
- [ ] User tested and approved
- [ ] Documentation complete
- [ ] Code pushed to GitHub
- [ ] Issue closed (if applicable)
```

---

## 🚦 Phase Gate Rules

### **Cannot proceed to Phase 2 without:**

- ✅ Complete research
- ✅ All components identified
- ✅ Design system reviewed

### **Cannot proceed to Phase 3 without:**

- ✅ Detailed proposal written
- ✅ Visual mockup created
- ✅ User questions prepared

### **Cannot proceed to Phase 4 without:**

- ✅ Explicit user approval
- ✅ All questions answered

### **Cannot proceed to Phase 5 without:**

- ✅ Implementation complete
- ✅ Testing complete
- ✅ User acceptance

### **Cannot mark feature complete without:**

- ✅ Documentation created
- ✅ Playbook updated (if needed)
- ✅ User final approval

---

## 🎓 Example: Dashboard Feature

### ✅ **PHASE 1: RESEARCH**

```
AI searched codebase and found:
- Stat cards in users.html
- Vertical cards in multi-vertical-management.html
- API endpoints for streams and transactions
- Real-time polling pattern in verticals-basic.js
```

### ✅ **PHASE 2: PROPOSAL**

```
AI created detailed plan:
- Section 1: Reuse stat cards from users.html
- Section 2: Create global action buttons
- Section 3: Reuse vertical cards with uptime tracking
- Files: dashboard.html, dashboard.js, main.py route
- Questions: Uptime tracking? Permission checks?
```

### ⏸️ **PHASE 3: APPROVAL**

```
AI: "Do I have your approval to proceed?"
User: "looks good. Lets do this everytime we add something new"
Status: ✅ APPROVED
```

### 🚀 **PHASE 4: IMPLEMENTATION**

```
Now starting implementation...
- Creating dashboard.html
- Creating dashboard.js
- Adding route to main.py
- Testing both themes
```

### 📚 **PHASE 5: DOCUMENTATION**

```
Will create:
- DASHBOARD_FEATURE_COMPLETE.md
- Update ISSUES_TRACKER.md
- Update playbook if new patterns emerged
```

---

## 🎯 Success Metrics

**We know the workflow is working when:**

✅ User rarely says "that's not what I wanted"  
✅ Components are consistently reused  
✅ Design system is always followed  
✅ Both themes work every time  
✅ Code quality stays professional  
✅ Documentation stays up to date  
✅ New features integrate seamlessly

---

## ⚠️ Red Flags (When to Stop and Reassess)

🚨 **STOP if:**

- User expresses concern about the approach
- No existing component found for common pattern
- Would require breaking existing functionality
- Design system doesn't have needed colors
- Can't find API endpoint for required functionality

🚨 **REASSESS if:**

- Proposal is getting too complex
- Too many new files being created
- Significant CSS changes needed
- Breaking existing patterns

---

## 💡 Tips for Success

### **For AI:**

1. Research phase is NEVER too thorough
2. Proposal should answer user's questions before they ask
3. When in doubt, ask before implementing
4. Reuse > Recreate, always
5. Document while you implement, not after

### **For User:**

1. Detailed requirements upfront save time
2. If proposal feels off, say so immediately
3. Approval means "proceed exactly as proposed"
4. Testing feedback is crucial
5. Documentation review catches issues early

---

## 🔄 Continuous Improvement

**This workflow should be updated when:**

- New patterns emerge that should be reused
- Process bottlenecks are identified
- User feedback suggests improvements
- New tools/technologies are added

**Last Updated:** October 14, 2025  
**Next Review:** After completing 5 features using this workflow

---

## 📞 Quick Reference

| Phase        | AI Action                        | User Action                | Output                 |
| ------------ | -------------------------------- | -------------------------- | ---------------------- |
| 1. Research  | Search codebase, find components | Wait                       | Research summary       |
| 2. Propose   | Create detailed plan             | Review proposal            | Implementation plan    |
| 3. Approve   | Wait for approval                | Approve or request changes | Go/No-go decision      |
| 4. Implement | Write code, test                 | Wait                       | Working feature        |
| 5. Document  | Create docs                      | Review and test            | Complete documentation |

---

**Remember: Quality over speed. Professional over clever. Consistent over creative.**

_This workflow is the foundation of maintaining enterprise-quality code from a single developer._
