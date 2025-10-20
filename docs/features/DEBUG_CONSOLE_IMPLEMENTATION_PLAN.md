# 🐛 Debug Console Full Implementation Plan

## Issues #30-33: Complete Debug Console Build-Out

**Status**: 🔄 Planning Phase  
**Priority**: HIGH  
**Sprint**: 2  
**Total Effort**: 28-36 hours  
**Target Completion**: Week 3-4

---

## 📋 Overview

The Debug Console currently has:

- ✅ Tab navigation structure (5 tabs)
- ✅ Configuration tab with basic toggles
- ✅ Stats row with uptime, requests, warnings, errors
- ✅ Basic API endpoints (ping, resolve, netcheck, probe)
- ✅ Modern UI with March Horizons styling

**What's Missing:**

- ⏳ Network Tools Tab (full implementation)
- ⏳ Monitoring Tab (full implementation)
- ⏳ Transaction Audit Tab (full implementation)
- ⏳ System Logs Tab (full implementation)

---

## 🎯 Issue #30: Network Tools Tab

**Effort**: 8-10 hours  
**Priority**: HIGH  
**Link**: [#30](https://github.com/Bhenry07/pos-sim-ui/issues/30)

### Features to Implement

#### 1. Ping Utility (2 hours)

**UI Components:**

- Input field for target host
- Input field for count (default: 4)
- Input field for timeout (default: 1000ms)
- "Start Ping" button
- Results display area with:
  - Live output (each ping response)
  - Summary statistics (sent, received, lost, min/avg/max time)
  - Visual indicators (✓ success, ✗ failure)

**Backend:**

```python
@router.post("/tools/ping")
async def ping_tool(payload: Dict[str, Any]):
    """
    Ping a host multiple times
    body:
      {
        "host": "localhost",
        "count": 4,
        "timeout": 1.0
      }
    returns:
      {
        "host": "localhost",
        "results": [
          {"seq": 1, "time_ms": 12.5, "success": true},
          {"seq": 2, "time_ms": 13.2, "success": true},
          ...
        ],
        "statistics": {
          "sent": 4,
          "received": 4,
          "lost": 0,
          "loss_percent": 0.0,
          "min_ms": 12.5,
          "avg_ms": 12.8,
          "max_ms": 13.2
        }
      }
    """
```

#### 2. Traceroute Tool (2 hours)

**UI Components:**

- Input field for target host
- Input field for max hops (default: 30)
- Input field for timeout per hop (default: 2000ms)
- "Start Traceroute" button
- Results table showing:
  - Hop number
  - IP address
  - Hostname (if resolved)
  - Response times (3 probes per hop)
  - Status

**Backend:**

```python
@router.post("/tools/traceroute")
async def traceroute_tool(payload: Dict[str, Any]):
    """
    Trace route to target host
    body:
      {
        "host": "8.8.8.8",
        "max_hops": 30,
        "timeout": 2.0
      }
    returns:
      {
        "host": "8.8.8.8",
        "hops": [
          {
            "hop": 1,
            "ip": "192.168.1.1",
            "hostname": "router.local",
            "times_ms": [1.2, 1.1, 1.3],
            "avg_ms": 1.2
          },
          ...
        ]
      }
    """
```

#### 3. Port Scanner (2 hours)

**UI Components:**

- Input field for target host
- Input field for port range (default: "1-1000")
- Preset buttons (Common: 20,21,22,23,25,80,110,143,443,3306,5432,8080,8090)
- "Start Scan" button
- Results table showing:
  - Port number
  - Status (Open/Closed)
  - Service name (if known)
  - Banner (if captured)

**Backend:**

```python
@router.post("/tools/portscan")
async def port_scan_tool(payload: Dict[str, Any]):
    """
    Scan ports on target host
    body:
      {
        "host": "localhost",
        "ports": "1-1000",  // or [80, 443, 8080]
        "timeout": 1.0
      }
    returns:
      {
        "host": "localhost",
        "results": [
          {
            "port": 80,
            "status": "open",
            "service": "HTTP",
            "banner": "nginx/1.18.0"
          },
          {
            "port": 443,
            "status": "open",
            "service": "HTTPS",
            "banner": null
          },
          ...
        ],
        "summary": {
          "total": 1000,
          "open": 5,
          "closed": 995
        }
      }
    """
```

#### 4. DNS Lookup (1 hour)

**UI Components:**

- Input field for domain/IP
- Dropdown for record type (A, AAAA, MX, TXT, CNAME, NS)
- "Lookup" button
- Results display showing:
  - Query details
  - Response records
  - Response time

**Backend:**

```python
@router.post("/tools/dnslookup")
async def dns_lookup_tool(payload: Dict[str, Any]):
    """
    Perform DNS lookup
    body:
      {
        "query": "example.com",
        "record_type": "A"
      }
    returns:
      {
        "query": "example.com",
        "type": "A",
        "records": ["93.184.216.34"],
        "time_ms": 25.3
      }
    """
```

#### 5. HTTP/HTTPS Tester (1.5 hours)

**UI Components:**

- Dropdown for method (GET, POST, PUT, DELETE)
- Input field for URL
- Text area for headers (JSON format)
- Text area for body (for POST/PUT)
- "Send Request" button
- Response display showing:
  - Status code
  - Response headers
  - Response body (formatted JSON if applicable)
  - Response time
  - Response size

**Backend:**

```python
@router.post("/tools/http-test")
async def http_test_tool(payload: Dict[str, Any]):
    """
    Test HTTP/HTTPS endpoint
    body:
      {
        "method": "GET",
        "url": "http://localhost:8090/api/ping",
        "headers": {"User-Agent": "POS-Debug"},
        "body": null
      }
    returns:
      {
        "status_code": 200,
        "headers": {...},
        "body": "...",
        "time_ms": 45.2,
        "size_bytes": 256
      }
    """
```

#### 6. WebSocket Tester (Bonus - if time)

**UI Components:**

- Input field for WebSocket URL
- "Connect" button
- Message input with "Send" button
- Messages display (sent and received)
- Connection status indicator

---

## 🎯 Issue #31: Monitoring Tab

**Effort**: 8-10 hours  
**Priority**: HIGH  
**Link**: [#31](https://github.com/Bhenry07/pos-sim-ui/issues/31)

### Features to Implement

#### 1. System Metrics Cards (2 hours)

**UI Layout:**

- Grid of metric cards (2x3 or 3x2)
- Each card shows: Icon, Title, Current Value, Trend

**Metrics to Display:**

1. **CPU Usage**

   - Current percentage
   - Per-core breakdown (if available)
   - Sparkline chart (last 60 seconds)

2. **Memory Usage**

   - Used / Total (GB)
   - Percentage bar
   - Swap usage

3. **Disk I/O**

   - Read rate (MB/s)
   - Write rate (MB/s)
   - IOPS

4. **Network Throughput**

   - Inbound (KB/s)
   - Outbound (KB/s)
   - Active connections

5. **Process Count**

   - Total processes
   - Running processes
   - Python process count

6. **Database Connections**
   - Active connections
   - Idle connections
   - Max connections

**Backend:**

```python
@router.get("/monitoring/system-metrics")
async def get_system_metrics():
    """
    Get current system metrics
    returns:
      {
        "cpu": {
          "percent": 45.2,
          "per_core": [42.1, 48.3, 45.0, 44.9],
          "history": [45.2, 44.8, ...]  // last 60 values
        },
        "memory": {
          "used_gb": 8.4,
          "total_gb": 16.0,
          "percent": 52.5,
          "swap_gb": 0.5
        },
        "disk_io": {
          "read_mb_s": 12.5,
          "write_mb_s": 8.2,
          "iops": 450
        },
        "network": {
          "inbound_kb_s": 125.4,
          "outbound_kb_s": 89.3,
          "connections": 45
        },
        "processes": {
          "total": 248,
          "running": 12,
          "python": 3
        },
        "database": {
          "active": 5,
          "idle": 10,
          "max": 20
        }
      }
    """
```

#### 2. Real-Time Graphs (3 hours)

**Implementation:**

- Use Chart.js or similar library
- 4 main graphs (CPU, Memory, Disk I/O, Network)
- Auto-updating every 2 seconds via WebSocket or polling
- Time range selector (Last 1m, 5m, 15m, 1h)
- Zoom and pan controls

**WebSocket Endpoint:**

```python
@router.websocket("/monitoring/ws")
async def monitoring_websocket(websocket: WebSocket):
    """
    Stream real-time metrics to client
    Sends updates every 2 seconds
    """
```

#### 3. Active Processes List (1.5 hours)

**UI Components:**

- Searchable/filterable table
- Columns: PID, Name, CPU %, Memory %, Status, User
- Sort by any column
- "Kill Process" button (with confirmation)
- Refresh button

**Backend:**

```python
@router.get("/monitoring/processes")
async def get_processes(
    filter: Optional[str] = None,
    sort_by: str = "cpu",
    limit: int = 50
):
    """
    Get list of running processes
    """
```

#### 4. Service Health Checks (1.5 hours)

**UI Components:**

- List of critical services
- Status indicators (🟢 Healthy, 🟡 Warning, 🔴 Down)
- Last check time
- Response time
- "Check Now" button for each service

**Services to Monitor:**

- FastAPI server (localhost:8090)
- RTSP streams (by vertical)
- Database connection
- File system access
- External dependencies

**Backend:**

```python
@router.get("/monitoring/health-checks")
async def get_health_checks():
    """
    Check health of all critical services
    returns:
      {
        "checks": [
          {
            "name": "FastAPI Server",
            "status": "healthy",
            "response_time_ms": 5.2,
            "last_check": "2025-01-15T10:30:00Z",
            "message": "All endpoints responding"
          },
          ...
        ]
      }
    """
```

---

## 🎯 Issue #32: Transaction Audit Tab

**Effort**: 6-8 hours  
**Priority**: HIGH  
**Link**: [#32](https://github.com/Bhenry07/pos-sim-ui/issues/32)

### Features to Implement

#### 1. Transaction Log Viewer (3 hours)

**UI Components:**

- Advanced filter panel:
  - Date range picker (from/to)
  - Transaction ID search
  - Terminal selector
  - Vertical selector
  - Status filter (All, Success, Void, Refund, Error)
  - User/Operator filter
- Results table showing:
  - Transaction ID
  - Timestamp
  - Terminal
  - Vertical
  - Type (Sale, Void, Refund, etc.)
  - Amount
  - Status
  - "View Details" button
- Pagination (50 per page)
- Export button (CSV/JSON)

**Backend:**

```python
@router.get("/audit/transactions")
async def get_transactions(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    transaction_id: Optional[str] = None,
    terminal: Optional[str] = None,
    vertical: Optional[str] = None,
    status: Optional[str] = None,
    page: int = 1,
    per_page: int = 50
):
    """
    Query transaction audit logs
    returns:
      {
        "transactions": [...],
        "total": 1247,
        "page": 1,
        "per_page": 50,
        "pages": 25
      }
    """
```

#### 2. Transaction Details Modal (1.5 hours)

**UI Components:**

- Modal showing complete transaction details:
  - Header: Transaction ID, Timestamp, Status badge
  - Transaction Info: Terminal, Vertical, Operator, Type
  - Line Items table
  - Payment Details: Method, Amount, Change
  - Raw Data: JSON view (collapsible)
  - Timeline: Transaction events
  - Actions: Export, Copy ID

**Backend:**

```python
@router.get("/audit/transactions/{transaction_id}")
async def get_transaction_detail(transaction_id: str):
    """
    Get complete transaction details
    """
```

#### 3. Statistics Dashboard (1.5 hours)

**UI Components:**

- Summary cards:
  - Total transactions (filtered)
  - Success rate (%)
  - Average transaction value ($)
  - Total revenue ($)
  - Void rate (%)
  - Refund rate (%)
- Charts:
  - Transactions over time (line chart)
  - Transactions by type (pie chart)
  - Transactions by vertical (bar chart)

**Backend:**

```python
@router.get("/audit/statistics")
async def get_transaction_statistics(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    vertical: Optional[str] = None
):
    """
    Get aggregated transaction statistics
    """
```

#### 4. Export Functionality (1 hour)

**Features:**

- Export filtered results to CSV
- Export filtered results to JSON
- Include all transaction details
- Download as file

**Backend:**

```python
@router.get("/audit/export")
async def export_transactions(
    format: str = "csv",  # csv or json
    # ... same filter parameters
):
    """
    Export transaction data
    Returns file download
    """
```

---

## 🎯 Issue #33: System Logs Tab

**Effort**: 6-8 hours  
**Priority**: HIGH  
**Link**: [#33](https://github.com/Bhenry07/pos-sim-ui/issues/33)

### Features to Implement

#### 1. Live Log Streaming (3 hours)

**UI Components:**

- Log viewer panel (terminal-like)
- Auto-scroll toggle
- Pause/Resume button
- Clear logs button
- Color-coded log levels:
  - 🔵 DEBUG (blue)
  - 🟢 INFO (green)
  - 🟡 WARNING (yellow)
  - 🔴 ERROR (red)
  - 🔥 CRITICAL (dark red)
- Timestamp for each entry
- Component/module name
- Log message with word wrap

**Backend (WebSocket):**

```python
@router.websocket("/logs/stream")
async def log_stream(websocket: WebSocket):
    """
    Stream live logs to client
    Sends new log entries as they occur
    """
    await websocket.accept()
    try:
        # Tail log file and stream
        while True:
            log_entry = await get_next_log_entry()
            await websocket.send_json({
                "timestamp": log_entry["timestamp"],
                "level": log_entry["level"],
                "component": log_entry["component"],
                "message": log_entry["message"]
            })
    except WebSocketDisconnect:
        pass
```

#### 2. Log Filtering (1.5 hours)

**UI Components:**

- Filter panel above log viewer:
  - Log level checkboxes (DEBUG, INFO, WARNING, ERROR, CRITICAL)
  - Search box (filter by message text)
  - Component/source dropdown (App, Database, RTSP, Transactions, etc.)
  - Time range selector
- "Apply Filters" button
- "Reset Filters" button

**Backend:**

```python
@router.get("/logs/query")
async def query_logs(
    level: Optional[List[str]] = None,
    search: Optional[str] = None,
    component: Optional[str] = None,
    start_time: Optional[str] = None,
    end_time: Optional[str] = None,
    limit: int = 500
):
    """
    Query historical logs with filters
    """
```

#### 3. Log File Viewer (1 hour)

**UI Components:**

- Dropdown to select log file:
  - app.log (current)
  - app.log.1 (yesterday)
  - app.log.2 (2 days ago)
  - etc.
- "View File" button
- File size display
- Download file button
- Pagination for large files

**Backend:**

```python
@router.get("/logs/files")
async def list_log_files():
    """
    List available log files
    returns:
      {
        "files": [
          {
            "name": "app.log",
            "size_mb": 12.5,
            "modified": "2025-01-15T10:30:00Z",
            "lines": 45678
          },
          ...
        ]
      }
    """

@router.get("/logs/files/{filename}")
async def get_log_file(
    filename: str,
    page: int = 1,
    per_page: int = 1000
):
    """
    Get log file contents (paginated)
    """

@router.get("/logs/download/{filename}")
async def download_log_file(filename: str):
    """
    Download complete log file
    """
```

#### 4. Log Configuration (0.5 hours)

**UI Components:**

- Log level selector (global setting)
- Auto-refresh toggle
- Refresh interval selector (1s, 2s, 5s, 10s)
- Max lines to display (500, 1000, 5000)
- "Save Settings" button

---

## 🗂️ Data Models

### Transaction Audit Log

```python
class TransactionAuditLog(BaseModel):
    id: str
    timestamp: datetime
    transaction_id: str
    terminal_id: str
    terminal_name: str
    vertical_id: str
    vertical_name: str
    transaction_type: str  # SALE, VOID, REFUND, RETURN, etc.
    operator_id: Optional[str]
    operator_name: Optional[str]
    subtotal: float
    tax: float
    total: float
    payment_method: str
    line_items: List[Dict[str, Any]]
    status: str  # SUCCESS, VOID, REFUND, ERROR
    error_message: Optional[str]
    metadata: Dict[str, Any]
```

### System Log Entry

```python
class SystemLogEntry(BaseModel):
    timestamp: datetime
    level: str  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    component: str  # app, database, rtsp, transactions, etc.
    message: str
    exception: Optional[str]
    stacktrace: Optional[str]
    context: Dict[str, Any]
```

---

## 📦 Required Dependencies

Add to `requirements.txt`:

```txt
# System monitoring
psutil==5.9.8          # CPU, memory, disk, network metrics

# DNS tools
dnspython==2.6.1       # DNS lookups

# HTTP tools
httpx==0.27.0          # Async HTTP client

# Charts (frontend)
# Chart.js via CDN - no Python dependency needed
```

---

## 🎨 UI Design Notes

### Layout Structure

```
┌─────────────────────────────────────────────────────────┐
│ Debug Console Header                                     │
│ [Configuration] [Network Tools] [Monitoring] [Audit] [Logs] │
├─────────────────────────────────────────────────────────┤
│ Stats Row (Uptime | Requests | Warnings | Errors)       │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  TAB CONTENT AREA                                        │
│                                                          │
│  - Scrollable                                            │
│  - Dark theme compatible                                 │
│  - Responsive layout                                     │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

### Color Scheme (March Horizons)

- Info/Primary: `#0067AB` (Masitee Blue)
- Success: `#1F9987` (Persian Green)
- Warning: `#FFC40C` (Amber)
- Danger: `#DD1C1A` (Red Orange)
- Accent: `#00AEEF` (Cyan)

---

## 🚀 Implementation Order

### Week 1: Network Tools + Monitoring Foundation

**Days 1-2**: Network Tools Tab

- Ping utility
- Traceroute
- Port scanner
- DNS lookup
- HTTP tester

**Days 3-4**: Monitoring Tab Setup

- System metrics cards
- Backend metrics collection
- Real-time graphs setup

**Day 5**: Monitoring Tab Polish

- Processes list
- Health checks
- Testing

### Week 2: Audit + Logs

**Days 1-2**: Transaction Audit Tab

- Transaction log viewer
- Filter system
- Statistics dashboard
- Export functionality

**Days 3-4**: System Logs Tab

- Live log streaming (WebSocket)
- Log filtering
- Log file viewer

**Day 5**: Testing & Polish

- Cross-browser testing
- Performance optimization
- Documentation
- Bug fixes

---

## ✅ Testing Checklist

### Network Tools

- [ ] Ping responds correctly to valid/invalid hosts
- [ ] Traceroute shows intermediate hops
- [ ] Port scanner detects open/closed ports accurately
- [ ] DNS lookup resolves various record types
- [ ] HTTP tester handles GET/POST requests
- [ ] Error handling for network failures

### Monitoring

- [ ] Metrics update in real-time
- [ ] Graphs render correctly with data
- [ ] Process list displays accurately
- [ ] Health checks report correct status
- [ ] No memory leaks during long sessions

### Transaction Audit

- [ ] Filters work correctly (date, terminal, vertical, status)
- [ ] Transaction details modal shows complete info
- [ ] Statistics calculate correctly
- [ ] Export generates valid CSV/JSON
- [ ] Pagination works properly

### System Logs

- [ ] Live log streaming works without lag
- [ ] Log filtering applies correctly
- [ ] Log files list and open properly
- [ ] Download works for large files
- [ ] Color coding displays correctly

---

## 📝 Documentation Tasks

- [ ] Update API documentation with new endpoints
- [ ] Create user guide for Debug Console
- [ ] Add code comments for complex functions
- [ ] Update ISSUES_TRACKER.md with progress
- [ ] Create debugging guide for common issues

---

## 🎯 Success Criteria

**Issue #30 - Network Tools**: ✅

- All 5 network tools functional
- Clean, intuitive UI
- Error handling for edge cases
- Response times displayed

**Issue #31 - Monitoring**: ✅

- Real-time metrics updating
- 4+ graphs displaying data
- Process list functional
- Health checks working

**Issue #32 - Transaction Audit**: ✅

- Transaction search functional
- Filters working correctly
- Export generating valid files
- Statistics accurate

**Issue #33 - System Logs**: ✅

- Live log streaming operational
- Filtering working
- Log file access functional
- No performance issues

---

**Created**: October 15, 2025  
**Last Updated**: October 15, 2025  
**Status**: 📋 Planning Complete - Ready for Implementation
