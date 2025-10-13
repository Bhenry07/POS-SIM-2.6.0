---
name: Debug Console - Transaction Audit Tab Implementation
about: Build Transaction Audit tab with searchable transaction log viewer
title: "[FEATURE] Debug Console - Transaction Audit Tab"
labels: feature, debug-console, march-horizon, high-priority
assignees: ""
---

## 📝 Issue Description

Implement a comprehensive Transaction Audit tab in the Debug Console with searchable, filterable transaction log viewer and analytics.

## 📋 Priority & Effort

- **Priority**: HIGH 🔴
- **Effort**: 6-8 hours
- **Epic**: March Horizon UI/UX Overhaul (v2.1.0)
- **Sprint**: Sprint 2 (Week 3-4)

## 🎯 Objectives

Build a transaction audit system that allows administrators to search, filter, view, and analyze all transactions in the system with detailed breakdowns and export capabilities.

## ✅ Tasks

### Frontend UI

- [ ] Create Transaction Audit tab in debug.html
- [ ] Design filter bar with multiple filter options
- [ ] Create transaction log table with sortable columns
- [ ] Build transaction details modal
- [ ] Add export functionality (CSV/JSON)
- [ ] Create statistics dashboard section
- [ ] Design timeline visualization
- [ ] Style with March Horizon theme

### Filter & Search System

- [ ] Transaction ID search input
- [ ] Date range picker (start date, end date)
- [ ] Time range picker (for intraday filtering)
- [ ] Terminal selector (dropdown with multi-select)
- [ ] Vertical selector (dropdown with multi-select)
- [ ] Operator selector (dropdown)
- [ ] Status filter (completed, void, refund, error, pending, cancelled)
- [ ] Transaction type filter (sale, void, refund, cancellation, bad actor)
- [ ] Amount range filter (min, max)
- [ ] Clear all filters button

### Transaction Log Table

- [ ] Display columns: ID, Timestamp, Terminal, Vertical, Operator, Type, Amount, Status
- [ ] Sortable columns (click header to sort)
- [ ] Pagination (configurable: 25, 50, 100, 250 per page)
- [ ] Row hover effects
- [ ] Click row to open details modal
- [ ] Color-coded status badges
- [ ] Loading state with skeleton UI
- [ ] Empty state when no results

### Transaction Details Modal

- [ ] Transaction header (ID, timestamp, status badge)
- [ ] Basic info section (terminal, vertical, operator, amount)
- [ ] Transaction items table (if applicable)
- [ ] Payment details (method, card info, approval code)
- [ ] Timeline of transaction events
- [ ] Related transactions (original sale for void/refund)
- [ ] Raw JSON view (collapsible)
- [ ] Copy transaction ID button
- [ ] Print transaction button
- [ ] Close button

### Statistics Dashboard

- [ ] Total transactions count (filtered)
- [ ] Success rate percentage
- [ ] Average transaction value
- [ ] Total transaction value
- [ ] Breakdown by type (counts and percentages)
- [ ] Breakdown by status (counts and percentages)
- [ ] Peak transaction time display
- [ ] Transaction rate (per minute/hour)

### Timeline Visualization

- [ ] Transaction timeline graph (transactions over time)
- [ ] Time bucket selector (hourly, daily, weekly)
- [ ] Hover to see transaction count in period
- [ ] Color-coded by transaction type
- [ ] Zoom and pan functionality
- [ ] Click to filter by time period

### Export Functionality

- [ ] Export to CSV button
- [ ] Export to JSON button
- [ ] Export current filtered results
- [ ] Option to export all or visible columns
- [ ] Include statistics in export
- [ ] Generate filename with timestamp

### Backend API

- [ ] Create `/api/debug/transactions/search` endpoint
  - Support all filter parameters
  - Implement pagination
  - Support sorting
  - Return statistics with results
- [ ] Create `/api/debug/transactions/{id}` endpoint for details
- [ ] Create `/api/debug/transactions/export` endpoint
- [ ] Create `/api/debug/transactions/statistics` endpoint
- [ ] Create `/api/debug/transactions/timeline` endpoint
- [ ] Optimize database queries with indexes
- [ ] Add proper error handling

### Database Optimization

- [ ] Add indexes on frequently queried columns (timestamp, terminal_id, status, type)
- [ ] Optimize query performance for large datasets
- [ ] Implement query result caching where appropriate
- [ ] Test with 10K, 100K, 1M+ transactions

## 📦 Deliverables

- [ ] Transaction Audit tab fully implemented in Debug Console
- [ ] Search and filter system functional
- [ ] Transaction log table with all features
- [ ] Transaction details modal
- [ ] Statistics dashboard
- [ ] Timeline visualization
- [ ] Export functionality
- [ ] Backend API endpoints
- [ ] March Horizon styling applied

## ✨ Acceptance Criteria

- [ ] Can search transactions by ID
- [ ] Can filter by date range, terminal, vertical, operator, status, type
- [ ] Filter combinations work correctly (multiple filters at once)
- [ ] Table displays results with pagination
- [ ] Sorting works on all columns
- [ ] Details modal shows complete transaction information
- [ ] Statistics update based on current filters
- [ ] Timeline visualization displays correctly
- [ ] Export to CSV/JSON works and includes current filters
- [ ] Performance is acceptable with 100K+ transactions
- [ ] March Horizon theme applied consistently
- [ ] Works in light and dark modes

## 💻 Technical Implementation

### API Response Format

```json
{
  "transactions": [
    {
      "id": "TXN-123456",
      "timestamp": "2025-10-12T14:30:00Z",
      "terminal_id": "T001",
      "terminal_name": "Terminal 1",
      "vertical_id": "V001",
      "vertical_name": "FirstNational Bank",
      "operator": "Maria Gonzalez",
      "type": "sale",
      "amount": 125.50,
      "status": "completed",
      "payment_method": "credit_card"
    }
  ],
  "total_count": 1543,
  "page": 1,
  "per_page": 50,
  "statistics": {
    "total_transactions": 1543,
    "success_rate": 98.5,
    "average_amount": 85.32,
    "total_value": 131650.76,
    "by_type": {...},
    "by_status": {...}
  }
}
```

### Performance Considerations

- Use database indexes for fast queries
- Implement query result caching (5-minute TTL)
- Use pagination to avoid loading large datasets
- Lazy-load transaction details (only when modal opened)
- Debounce search input (500ms delay)

## 🔗 Dependencies

- Depends on: Design System Cut Sheet (#1)
- Depends on: Transaction database schema

## 📝 Notes

- Consider adding real-time updates via WebSocket for new transactions
- May want to archive old transactions after certain period
- Export should respect user permissions (don't export sensitive data to unauthorized users)
- Consider adding scheduled reports functionality in future

## 🔗 Related Issues

- Epic: #[March Horizon UI/UX Overhaul]
- Part of: Debug Console Full Build-Out
- Related: #4 (Network Tools), #5 (Monitoring), #7 (System Logs)
- Related: Transaction Metrics Dashboard (#11)

---

**Files to Create/Modify**:

- `/app/templates/debug.html` (modify - add Transaction Audit tab)
- `/app/routers/debug_transactions.py` (new)
- `/app/services/transaction_audit.py` (new)
- `/app/static/js/debug_transaction_audit.js` (new)
- **Branch**: `feature/debug-transaction-audit`
