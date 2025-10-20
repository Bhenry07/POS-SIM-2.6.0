# 🎨 Network Tools UI Guide

## Visual Layout

```
┌─────────────────────────────────────────────────────────────────────┐
│                        DEBUG CONSOLE                                 │
│  [Configuration] [Network Tools] [Monitoring] [Audit] [Logs]       │
├─────────────────────────────────────────────────────────────────────┤
│  Stats: ⏱️ Uptime | 📊 Requests | ⚠️ Warnings | ❌ Errors          │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌──────────────────────────────┬─────────────────────────────────┐│
│  │  📡 PING                     │  🔍 DNS LOOKUP                  ││
│  │  ───────────                 │  ──────────                     ││
│  │  Target: [localhost    ]     │  Domain: [example.com    ]      ││
│  │  Count: [4] Timeout: [1]     │  Type: [A ▼]                   ││
│  │  [▶ Start Ping]              │  [🔍 Lookup]                    ││
│  │  ┌────────────────────────┐  │  ┌──────────────────────────┐  ││
│  │  │ Pinging localhost...   │  │  │ example.com (A):         │  ││
│  │  │ Reply: seq=1 time=5ms ✓│  │  │ 93.184.216.34           │  ││
│  │  │ Reply: seq=2 time=6ms ✓│  │  │ Query time: 25.3 ms     │  ││
│  │  │ Stats: 4/4 received    │  │  └──────────────────────────┘  ││
│  │  └────────────────────────┘  │                                 ││
│  └──────────────────────────────┴─────────────────────────────────┘│
│                                                                      │
│  ┌──────────────────────────────┬─────────────────────────────────┐│
│  │  🛡️ PORT SCANNER             │  🌐 HTTP TESTER                 ││
│  │  ─────────────               │  ────────────                   ││
│  │  Host: [localhost      ]     │  Method: [GET ▼]                ││
│  │  Ports: [80,443,8080   ]     │  URL: [http://localhost:8090]   ││
│  │  [FTP/SSH][HTTP][DB][Mail]   │  [▶ Send Request]               ││
│  │  [▶ Start Scan]              │  ┌──────────────────────────┐  ││
│  │  ┌────────────────────────┐  │  │ Status: 200              │  ││
│  │  │ Port 80: ✗ CLOSED      │  │  │ Time: 45.2 ms           │  ││
│  │  │ Port 443: ✗ CLOSED     │  │  │ {"ok": true, ...}       │  ││
│  │  │ Port 8080: ✗ CLOSED    │  │  └──────────────────────────┘  ││
│  │  │ Port 8090: ✓ OPEN (API)│  │                                 ││
│  │  └────────────────────────┘  │                                 ││
│  └──────────────────────────────┴─────────────────────────────────┘│
│                                                                      │
│  ┌──────────────────────────────┬─────────────────────────────────┐│
│  │  🔀 TRACEROUTE               │  🔧 NETWORK PROBE (Advanced)    ││
│  │  ──────────                  │  ─────────────────────          ││
│  │  Host: [8.8.8.8        ]     │  Host: [      ] Port: [    ]    ││
│  │  Max Hops: [15]              │  Proto: [UDP▼] Timeout: [3.0]   ││
│  │  [▶ Start Traceroute]        │  Payload: ┌─────────────────┐  ││
│  │  ┌────────────────────────┐  │          │ DEBUG-PROBE     │  ││
│  │  │ 1. 192.168.1.1 (1.2ms) │  │          └─────────────────┘  ││
│  │  │ 2. 10.0.0.1 (5.4ms)    │  │  [▶ Send Probe]                 ││
│  │  │ 3. 8.8.8.8 (15.2ms)    │  │  ┌──────────────────────────┐  ││
│  │  └────────────────────────┘  │  │ {"ok": true, "bytes": 11}│  ││
│  └──────────────────────────────┴─────────────────────────────────┘│
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

## Color Scheme

### Tool Headers

- **Ping**: 📡 Cyan (#00aeef) - Primary/Info
- **DNS Lookup**: 🔍 Persian Green (#1F9987) - Success/Query
- **Port Scanner**: 🛡️ Amber (#FFC40C) - Warning/Attention
- **HTTP Tester**: 🌐 Red Orange (#DD1C1A) - Action/Request
- **Traceroute**: 🔀 Purple (#9C27B0) - Route Visualization
- **Network Probe**: 🔧 Cyan (#00aeef) - Advanced Tool

### UI Elements

- **Card Background**: #1a1d24 (Dark Gray)
- **Input Fields**: rgba(0, 0, 0, 0.4) with rgba(255, 255, 255, 0.1) border
- **Text**: rgba(255, 255, 255, 0.87) - High contrast
- **Labels**: rgba(255, 255, 255, 0.7) - Medium contrast
- **Buttons**: Gradient backgrounds matching tool colors
- **Output Areas**: rgba(0, 0, 0, 0.4) background, monospace font

### Status Indicators

- ✅ Success: Green (#1F9987)
- ❌ Error: Red (#DD1C1A)
- ⚠️ Warning: Amber (#FFC40C)
- 🔵 Info: Cyan (#00aeef)

## Interactive Features

### Button States

```
[Normal]     → Gradient background with tool color
[Hover]      → Slightly lighter gradient
[Active]     → Pressed effect with shadow
[Loading]    → 🕐 icon + "Processing..." text + disabled
[Disabled]   → Grayed out, no interaction
```

### Input Focus States

```
[Normal]     → Dark background, light border
[Focus]      → Border changes to tool color (#00aeef cyan)
[Error]      → Border changes to red (#DD1C1A)
[Success]    → Border briefly flashes green
```

### Output Formatting

```css
/* Monospace terminal-style */
font-family: "Consolas", "Monaco", "Courier New", monospace;
font-size: 0.875rem;
color: rgba(255, 255, 255, 0.87);
background: rgba(0, 0, 0, 0.4);
padding: 1rem;
border-radius: 6px;
max-height: 300px;
overflow-y: auto;
```

## Responsive Behavior

### Desktop (≥992px)

- 2-column grid layout
- Each tool takes 50% width
- Side-by-side arrangement

### Tablet (768px - 991px)

- 2-column grid maintained
- Slightly narrower cards
- Tools may stack based on content

### Mobile (<768px)

- Single column layout
- Full width cards
- Stacked arrangement
- Touch-friendly button sizes

## Tool-Specific UI Details

### Ping Tool

- **Icon**: 📡 Broadcast
- **Color**: Cyan (#00aeef)
- **Inputs**: Host (text), Count (number 1-10), Timeout (number 1-10)
- **Output**: Multi-line with sequence, time, and statistics
- **Status**: Shows success ✓ or failure ✗ per ping

### DNS Lookup Tool

- **Icon**: 🔍 Search
- **Color**: Persian Green (#1F9987)
- **Inputs**: Domain/IP (text), Record Type (dropdown: A, AAAA, MX, TXT, CNAME, NS)
- **Output**: List of resolved records with query time
- **Status**: Shows record count and timing

### Port Scanner Tool

- **Icon**: 🛡️ Shield Check
- **Color**: Amber (#FFC40C)
- **Inputs**: Host (text), Ports (text: comma-separated or range)
- **Presets**: 4 quick-select buttons for common port groups
- **Output**: Table-style with port, status, service name
- **Status**: Shows open ✓ vs closed ✗ with color coding

### HTTP Tester Tool

- **Icon**: 🌐 Globe
- **Color**: Red Orange (#DD1C1A)
- **Inputs**: Method (dropdown: GET, POST, PUT, DELETE), URL (text)
- **Output**: Status code, headers, body (JSON formatted if applicable)
- **Status**: Shows HTTP status code and response time

### Traceroute Tool

- **Icon**: 🔀 Diagram-3
- **Color**: Purple (#9C27B0)
- **Inputs**: Host (text), Max Hops (number 1-30)
- **Output**: Hop-by-hop display with IP, hostname, timing
- **Status**: Shows hop count and route information

### Network Probe Tool

- **Icon**: 🔧 Wrench
- **Color**: Cyan (#00aeef)
- **Inputs**: Host, Port, Protocol (TCP/UDP), Timeout, Payload (textarea)
- **Output**: JSON response with bytes sent and timing
- **Status**: Shows connection success and data transfer

## Keyboard Shortcuts (Future Enhancement)

```
Ctrl+Enter  → Run active tool (when input focused)
Ctrl+C      → Stop running tool (future)
Ctrl+L      → Clear output area (future)
Ctrl+E      → Export results (future)
```

## Accessibility Features

- ✅ High contrast text (WCAG AA compliant)
- ✅ Clear focus states on inputs
- ✅ Keyboard navigation support
- ✅ Screen reader compatible labels
- ✅ Color not the only indicator (text + icons)
- ✅ Touch-friendly target sizes (44x44px minimum)

## Performance Indicators

```
⏱️ Fast:    < 100ms    (Green)
⏱️ Normal:  100-500ms  (Yellow)
⏱️ Slow:    > 500ms    (Orange)
❌ Timeout: > 10s      (Red)
```

---

**Last Updated**: October 15, 2025  
**Status**: Implementation Complete
