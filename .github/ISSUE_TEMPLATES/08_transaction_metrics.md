---
name: Implement Comprehensive Transaction Metrics Dashboard
about: Build transaction metrics system with breakdown by type (Sales, Voids, Refunds, Cancellations, Bad Actors)
title: "[FEATURE] Transaction Metrics Dashboard"
labels: feature, metrics, march-horizon, high-priority
assignees: ""
---

## 📊 Issue Description

Implement a comprehensive transaction metrics dashboard that tracks and displays detailed transaction analytics broken down by type (Sales, Voids, Refunds, Cancellations, and Bad Actor transactions).

## 📋 Priority & Effort

- **Priority**: HIGH 🔴
- **Effort**: 8-10 hours
- **Epic**: March Horizon UI/UX Overhaul (v2.1.0)
- **Sprint**: Sprint 3 (Week 5-6)

## 🎯 Objectives

Build a complete transaction analytics system that provides real-time and historical insights into all transaction types with visualizations, trends, and detailed breakdowns.

## ✅ Tasks

### Frontend UI

- [ ] Create transaction metrics page or dashboard section
- [ ] Design overview section with summary cards
- [ ] Create breakdown sections for each transaction type
- [ ] Add date range selector
- [ ] Add filter options (vertical, terminal)
- [ ] Implement charts and graphs
- [ ] Style with March Horizon theme

### Overview Section

- [ ] Total transactions counter (today/week/month selector)
- [ ] Transaction rate display (per minute/hour)
- [ ] Average transaction value display
- [ ] Peak transaction times graph (heat map or bar chart)
- [ ] Transaction success rate percentage
- [ ] Trend indicators (up/down compared to previous period)

### 💰 Sales Transactions Section

- [ ] Sales count display (with trend)
- [ ] Total sales value display
- [ ] Average sales value display
- [ ] Sales trend graph (line chart over time)
- [ ] Sales by vertical breakdown
- [ ] Sales by terminal breakdown
- [ ] Top selling items/categories (if available)
- [ ] Sales velocity (transactions per hour)

### ❌ Void Transactions Section

- [ ] Void count display (with trend)
- [ ] Total voided value display
- [ ] Void rate percentage (voids / total transactions)
- [ ] Top void reasons table
- [ ] Voids by operator (who is voiding most)
- [ ] Voids by terminal
- [ ] Void trend graph
- [ ] Time-based void pattern analysis

### 🔄 Refund Transactions Section

- [ ] Refund count display (with trend)
- [ ] Total refunded value display
- [ ] Refund rate percentage (refunds / total sales)
- [ ] Average refund value display
- [ ] Refund reasons breakdown
- [ ] Refunds by operator
- [ ] Refunds by terminal
- [ ] Refund processing time stats

### 🚫 Cancellation Transactions Section

- [ ] Cancellation count display (with trend)
- [ ] Cancellation rate percentage
- [ ] Cancellation reasons breakdown (pie chart)
- [ ] Cancellations by stage (before payment, during payment, after payment)
- [ ] Cancellations by operator
- [ ] Cancellations by terminal
- [ ] Average time to cancellation

### ⚠️ Bad Actor Transactions Section

- [ ] Bad actor transaction count by actor profile
- [ ] Total fraudulent value display
- [ ] Detection rate percentage
- [ ] Active bad actor profiles list
- [ ] Fraud type breakdown (discount abuse, void fraud, cash handling, etc.)
- [ ] Bad actor transactions by terminal
- [ ] Bad actor detection timeline
- [ ] Top detected fraud patterns

### Visualization Components

- [ ] Line charts for trends over time
- [ ] Bar charts for comparisons
- [ ] Pie/donut charts for breakdowns
- [ ] Heat maps for time-based patterns
- [ ] Stat cards with icons and trend indicators
- [ ] Progress bars for percentages
- [ ] Data tables with sorting

### Filters & Controls

- [ ] Date range picker (today, yesterday, last 7 days, last 30 days, custom)
- [ ] Vertical selector (all or specific)
- [ ] Terminal selector (all or specific)
- [ ] Operator selector (all or specific)
- [ ] Refresh button
- [ ] Auto-refresh toggle
- [ ] Export to CSV/PDF button

### Real-Time Updates

- [ ] Create WebSocket connection for live updates
- [ ] Update counters in real-time
- [ ] Update graphs incrementally
- [ ] Show notification for large changes
- [ ] Throttle updates to prevent UI jank

### Backend API

- [ ] Create `/api/metrics/transactions/overview` endpoint
- [ ] Create `/api/metrics/transactions/sales` endpoint
- [ ] Create `/api/metrics/transactions/voids` endpoint
- [ ] Create `/api/metrics/transactions/refunds` endpoint
- [ ] Create `/api/metrics/transactions/cancellations` endpoint
- [ ] Create `/api/metrics/transactions/bad-actors` endpoint
- [ ] Create WebSocket `/ws/metrics/transactions` for real-time
- [ ] Implement efficient database queries with aggregations
- [ ] Add caching for performance (5-minute TTL)
- [ ] Support date range filtering
- [ ] Support vertical/terminal filtering

### Database Optimization

- [ ] Add indexes on transaction tables for fast aggregation
- [ ] Create materialized views for common queries (optional)
- [ ] Implement query result caching
- [ ] Test performance with large datasets

## 📦 Deliverables

- [ ] Transaction metrics dashboard/page fully implemented
- [ ] All 5 transaction type sections complete
- [ ] Overview section with summary statistics
- [ ] Real-time updates via WebSocket
- [ ] Filtering and date range selection
- [ ] Export functionality
- [ ] Backend API endpoints
- [ ] March Horizon styling applied

## ✨ Acceptance Criteria

- [ ] Overview shows correct total counts and rates
- [ ] Each transaction type section displays accurate data
- [ ] Graphs and charts render correctly and are readable
- [ ] Date range filter works correctly
- [ ] Vertical and terminal filters work correctly
- [ ] Real-time updates work without performance issues
- [ ] Export functionality generates correct CSV/PDF
- [ ] Performance is acceptable with 100K+ transactions
- [ ] March Horizon theme applied consistently
- [ ] Works in light and dark modes
- [ ] Responsive design works on different screen sizes

## 💻 Technical Implementation

### API Response Format (Overview)

```json
{
  "period": "today",
  "date_range": {"start": "2025-10-12T00:00:00Z", "end": "2025-10-12T23:59:59Z"},
  "overview": {
    "total_transactions": 1543,
    "transaction_rate": 2.5,
    "average_value": 85.32,
    "success_rate": 98.5,
    "peak_hour": 14
  },
  "sales": {
    "count": 1420,
    "total_value": 121154.40,
    "average_value": 85.32,
    "trend": "+5.2%"
  },
  "voids": {
    "count": 45,
    "total_value": 3842.50,
    "void_rate": 2.9,
    "top_reasons": [...]
  },
  "refunds": {
    "count": 28,
    "total_value": 2384.00,
    "refund_rate": 1.8,
    "average_value": 85.14
  },
  "cancellations": {
    "count": 35,
    "cancellation_rate": 2.3,
    "reasons": [...]
  },
  "bad_actors": {
    "count": 15,
    "fraudulent_value": 1275.50,
    "detection_rate": 93.8,
    "fraud_types": [...]
  }
}
```

### Chart Library

- Use Chart.js or similar for graphs
- Ensure charts are responsive
- Use March Horizon color palette
- Implement dark theme support

## 🔗 Dependencies

- Depends on: Design System Cut Sheet (#1)
- Depends on: Transaction database schema
- Related: Transaction Audit Tab (#6)

## 📝 Notes

- Consider implementing scheduled report generation
- May want to add comparison view (compare two periods)
- Consider adding alerts for anomalies (sudden spike in voids, refunds, etc.)
- Export should include all visible data and charts

## 🔗 Related Issues

- Epic: #[March Horizon UI/UX Overhaul]
- Part of: Status Tracking & Metrics System
- Related: #9 (Session Metrics), #10 (Terminal Metrics), #11 (RTSP Metrics)
- Related: #6 (Transaction Audit Tab)

---

**Files to Create**:

- `/app/templates/transaction_metrics.html` (new) or add to dashboard
- `/app/routers/metrics.py` (new or extend existing)
- `/app/services/transaction_metrics.py` (new)
- `/app/static/js/transaction_metrics.js` (new)
- **Branch**: `feature/transaction-metrics`
