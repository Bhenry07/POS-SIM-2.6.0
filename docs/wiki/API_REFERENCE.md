# API Reference - POS Simulator

## Overview

Complete reference for all REST API endpoints in the POS Simulator application.

**Base URL**: `http://localhost:8090`

**Authentication**: Most endpoints require authentication via session cookies or API key.

---

## Table of Contents

- [Authentication](#authentication)
- [Service Control](#service-control)
- [Vertical Management](#vertical-management)
- [RTSP Streams](#rtsp-streams)
- [Debug & Monitoring](#debug--monitoring)
- [System Management](#system-management)
- [Reports & Analytics](#reports--analytics)
- [Settings & Configuration](#settings--configuration)
- [User Management](#user-management)

---

## Authentication

### Login

```http
POST /login
Content-Type: application/x-www-form-urlencoded

username=admin&password=secret
```

**Response**: 302 Redirect with session cookie

### Logout

```http
POST /logout
```

**Response**: 302 Redirect to login page

---

## Service Control

### Get All Services Status

```http
GET /api/services/status
```

**Response**:

```json
{
  "success": true,
  "services": {
    "web_server": {
      "status": "running",
      "pid": 12345,
      "cpu_percent": 1.2,
      "memory_mb": 256.5,
      "uptime": "2h 15m"
    },
    "mediamtx": {
      "status": "running",
      "type": "external",
      "pid": 12346,
      "port": 8554
    },
    "health_monitor": {
      "status": "running",
      "type": "internal",
      "running": true
    },
    "file_watchdog": {
      "status": "running",
      "type": "internal",
      "running": true,
      "directories_watched": 5,
      "event_counts": {
        "outbox": 42,
        "automation": 15
      }
    }
  }
}
```

---

### MediaMTX Control

#### Start MediaMTX

```http
POST /api/services/mediamtx/start
```

**Response**:

```json
{
  "success": true,
  "message": "MediaMTX started successfully",
  "pid": 12346
}
```

**Error Responses**:

- `400` - Already running
- `500` - Failed to start

---

#### Stop MediaMTX

```http
POST /api/services/mediamtx/stop
```

**Response**:

```json
{
  "success": true,
  "message": "MediaMTX stopped successfully"
}
```

---

#### Restart MediaMTX

```http
POST /api/services/mediamtx/restart
```

**Response**:

```json
{
  "success": true,
  "message": "MediaMTX restarted successfully",
  "pid": 12347
}
```

---

#### Get MediaMTX Status

```http
GET /api/services/mediamtx/status
```

**Response**:

```json
{
  "success": true,
  "service": {
    "status": "running",
    "type": "external",
    "pid": 12346,
    "cpu_percent": 2.5,
    "memory_mb": 150.3,
    "uptime": "1h 30m",
    "port": 8554
  }
}
```

---

### Health Monitor Control

#### Restart Health Monitor

```http
POST /api/services/health-monitor/restart
```

**Response**:

```json
{
  "success": true,
  "message": "Health Monitor restarted"
}
```

---

#### Get Health Monitor Status

```http
GET /api/services/health-monitor/status
```

**Response**:

```json
{
  "success": true,
  "service": {
    "status": "running",
    "type": "internal",
    "running": true
  }
}
```

---

### File Watchdog Control

#### Restart File Watchdog

```http
POST /api/services/file-watchdog/restart
```

**Response**:

```json
{
  "success": true,
  "message": "File Watchdog restarted"
}
```

---

#### Get File Watchdog Status

```http
GET /api/services/file-watchdog/status
```

**Response**:

```json
{
  "success": true,
  "service": {
    "status": "running",
    "type": "internal",
    "running": true,
    "directories_watched": 5,
    "event_counts": {
      "outbox": 42,
      "automation": 15,
      "video_staging": 8
    }
  }
}
```

---

## Vertical Management

### Get Active Vertical

```http
GET /api/verticals/active
```

**Response** (when active):

```json
{
  "active": true,
  "vertical_name": "retail_store",
  "chain_name": "TechMart Electronics",
  "transactions_sent": 1250,
  "active_streams": 4,
  "start_time": "2025-12-01T10:30:00"
}
```

**Response** (when inactive):

```json
{
  "active": false
}
```

---

### Start Vertical

```http
POST /api/verticals/start
Content-Type: application/json

{
  "vertical_name": "retail_store",
  "config": {
    "transaction_rate": 5,
    "terminals": ["T001", "T002", "T003"]
  }
}
```

**Response**:

```json
{
  "success": true,
  "message": "Retail Store vertical started",
  "vertical_name": "retail_store",
  "transaction_rate": 5
}
```

---

### Stop Vertical

```http
POST /api/verticals/stop
Content-Type: application/json

{
  "vertical_name": "retail_store"
}
```

**Response**:

```json
{
  "success": true,
  "message": "Retail Store vertical stopped"
}
```

---

### Get All Vertical Statuses

```http
GET /api/verticals/status
```

**Response**:

```json
{
  "verticals": [
    {
      "name": "retail_store",
      "running": true,
      "transactions_sent": 1250,
      "active_streams": 4
    },
    {
      "name": "restaurant",
      "running": false
    }
  ]
}
```

---

## RTSP Streams

### Get All Streams

```http
GET /api/rtsp/streams
```

**Response**:

```json
{
  "streams": [
    {
      "name": "retail_entrance",
      "path": "rtsp://localhost:8554/retail_entrance",
      "status": "active",
      "video_file": "retail_entrance_01.mp4",
      "viewers": 2
    },
    {
      "name": "retail_checkout",
      "path": "rtsp://localhost:8554/retail_checkout",
      "status": "active",
      "video_file": "retail_checkout_01.mp4",
      "viewers": 1
    }
  ],
  "total_streams": 2,
  "active_streams": 2
}
```

---

### Start Stream

```http
POST /api/rtsp/start
Content-Type: application/json

{
  "stream_name": "retail_entrance",
  "video_file": "retail_entrance_01.mp4"
}
```

**Response**:

```json
{
  "success": true,
  "message": "Stream started successfully",
  "stream_name": "retail_entrance",
  "rtsp_url": "rtsp://localhost:8554/retail_entrance"
}
```

---

### Stop Stream

```http
POST /api/rtsp/stop
Content-Type: application/json

{
  "stream_name": "retail_entrance"
}
```

**Response**:

```json
{
  "success": true,
  "message": "Stream stopped successfully"
}
```

---

## Debug & Monitoring

### Get Debug Statistics

```http
GET /api/debug/stats
```

**Response**:

```json
{
  "uptime_seconds": 8452,
  "uptime_formatted": "2h 20m 52s",
  "total_requests": 15234,
  "errors": 12,
  "warnings": 45,
  "start_time": "2025-12-01T08:00:00",
  "current_time": "2025-12-01T10:20:52"
}
```

---

### Get Recent Issues

```http
GET /api/debug/recent-issues?limit=10
```

**Parameters**:

- `limit` (optional): Number of issues to return (default: 10, max: 100)

**Response**:

```json
{
  "errors": [
    {
      "timestamp": "2025-12-01T10:15:30",
      "message": "Connection refused to target host",
      "source": "transaction_sender"
    },
    {
      "timestamp": "2025-12-01T10:10:15",
      "message": "Stream encoding failed",
      "source": "ffmpeg_manager"
    }
  ],
  "warnings": [
    {
      "timestamp": "2025-12-01T10:18:45",
      "message": "High CPU usage detected: 85%",
      "source": "health_monitor"
    },
    {
      "timestamp": "2025-12-01T10:12:20",
      "message": "Slow database query (2.5s)",
      "source": "database"
    }
  ],
  "total_errors": 2,
  "total_warnings": 2
}
```

---

### Get Recent Transactions

```http
GET /api/debug/recent-transactions?limit=20
```

**Parameters**:

- `limit` (optional): Number of transactions to return (default: 10, max: 50)

**Response**:

```json
{
  "transactions": [
    {
      "transaction_id": "TXN-20251201-000123",
      "terminal": "T001",
      "timestamp": "2025-12-01T10:20:45",
      "amount": 45.67,
      "items": 3,
      "status": "completed"
    },
    {
      "transaction_id": "TXN-20251201-000122",
      "terminal": "T002",
      "timestamp": "2025-12-01T10:20:30",
      "amount": 12.99,
      "items": 1,
      "status": "completed"
    }
  ],
  "total": 2
}
```

---

## System Management

### Get System Status

```http
GET /api/system/status
```

**Response**:

```json
{
  "timestamp": "2025-12-01T10:20:52",
  "services": {
    "fastapi": {
      "running": true,
      "status": "running",
      "port": 8090
    },
    "mediamtx": {
      "running": true,
      "status": "running",
      "port": 8554,
      "process_count": 1
    }
  },
  "processes": [
    {
      "pid": 12345,
      "name": "python.exe",
      "status": "running",
      "cpu_percent": 1.2,
      "memory_mb": 256.5
    }
  ],
  "system_resources": {
    "cpu_percent": 25.5,
    "memory": {
      "percent": 62.3,
      "used": 10240,
      "total": 16384
    },
    "disk": {
      "percent": 45.8,
      "used": 458000,
      "total": 1000000
    }
  }
}
```

---

### Get System Resources

```http
GET /api/system/resources
```

**Response**:

```json
{
  "timestamp": "2025-12-01T10:20:52",
  "cpu": {
    "percent": 25.5,
    "high": false,
    "threshold": 80.0
  },
  "memory": {
    "percent": 62.3,
    "used_mb": 10240.0,
    "total_mb": 16384.0,
    "high": false,
    "threshold": 85.0
  },
  "disk": {
    "percent": 45.8,
    "used_gb": 447.3,
    "total_gb": 976.6,
    "high": false,
    "threshold": 90.0
  }
}
```

---

### Restart API Server

```http
POST /api/system/restart/api
Authorization: Required (Admin only)
```

**Response**:

```json
{
  "success": true,
  "message": "API restart initiated"
}
```

**Note**: Server will restart after 2 seconds

---

## Reports & Analytics

### Get Report Summary

```http
GET /api/reports/summary?hours=24&category=
```

**Parameters**:

- `hours` (optional): Time range in hours (default: 24)
- `category` (optional): Log category filter

**Response**:

```json
{
  "summary": {
    "total_transactions": 5432,
    "total_errors": 12,
    "total_warnings": 45,
    "avg_transaction_rate": 3.8,
    "uptime_hours": 24
  },
  "time_range": "24 hours"
}
```

---

### Get Log Categories

```http
GET /api/reports/categories
```

**Response**:

```json
{
  "categories": [
    {
      "name": "Transaction Logs",
      "file_count": 15,
      "total_size_mb": 45.2,
      "latest_update": "2025-12-01T10:15:30"
    },
    {
      "name": "Error Logs",
      "file_count": 8,
      "total_size_mb": 12.5,
      "latest_update": "2025-12-01T10:10:00"
    }
  ],
  "total_categories": 2
}
```

---

### Get Health Timeline

```http
GET /api/reports/health-timeline?hours=24
```

**Parameters**:

- `hours` (optional): Time range in hours (default: 24)

**Response**:

```json
{
  "timeline": [
    {
      "timestamp": "2025-12-01T10:00:00",
      "health_score": 95,
      "status": "healthy"
    },
    {
      "timestamp": "2025-12-01T09:00:00",
      "health_score": 92,
      "status": "healthy"
    }
  ]
}
```

---

## Settings & Configuration

### Get SMTP Settings

```http
GET /api/settings/smtp
```

**Response**:

```json
{
  "smtp_host": "smtp.gmail.com",
  "smtp_port": 587,
  "smtp_username": "alerts@example.com",
  "smtp_test_email": "admin@example.com",
  "additional_recipients": "user1@example.com, user2@example.com",
  "use_tls": true
}
```

---

### Update SMTP Settings

```http
POST /api/settings/smtp
Content-Type: application/json

{
  "smtp_host": "smtp.gmail.com",
  "smtp_port": 587,
  "smtp_username": "alerts@example.com",
  "smtp_password": "app-password",
  "smtp_test_email": "admin@example.com",
  "additional_recipients": "user1@example.com, user2@example.com"
}
```

**Response**:

```json
{
  "success": true,
  "message": "SMTP settings updated successfully"
}
```

---

### Test Email Configuration

```http
POST /api/settings/smtp/test
```

**Response**:

```json
{
  "success": true,
  "message": "Test email sent successfully to admin@example.com"
}
```

**Error Response**:

```json
{
  "success": false,
  "error": "Failed to connect to SMTP server"
}
```

---

## User Management

### Get Current User

```http
GET /api/auth/me
```

**Response**:

```json
{
  "username": "admin",
  "profile": "Administrator",
  "permissions": ["view_dashboard", "manage_verticals", "manage_system"]
}
```

---

### Get All Users

```http
GET /api/users
Authorization: Required (Admin only)
```

**Response**:

```json
{
  "users": [
    {
      "id": 1,
      "username": "admin",
      "profile": "Administrator",
      "created_at": "2025-01-01T00:00:00"
    },
    {
      "id": 2,
      "username": "operator",
      "profile": "Operator",
      "created_at": "2025-01-15T10:30:00"
    }
  ]
}
```

---

## Error Responses

All endpoints may return these standard error responses:

### 400 Bad Request

```json
{
  "detail": "Invalid parameter: transaction_rate must be positive"
}
```

### 401 Unauthorized

```json
{
  "detail": "Not authenticated"
}
```

### 403 Forbidden

```json
{
  "detail": "Insufficient permissions"
}
```

### 404 Not Found

```json
{
  "detail": "Resource not found"
}
```

### 500 Internal Server Error

```json
{
  "detail": "An internal error occurred"
}
```

---

## Rate Limiting

- **Default**: 100 requests per minute per IP
- **Authenticated**: 500 requests per minute per user
- **Admin**: No limit

**Rate Limit Headers**:

```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1733065200
```

---

## WebSocket Endpoints

### Real-time Updates

```
ws://localhost:8090/ws/updates
```

**Messages**:

```json
{
  "type": "transaction",
  "data": {
    "transaction_id": "TXN-20251201-000123",
    "terminal": "T001",
    "amount": 45.67
  }
}
```

```json
{
  "type": "service_status",
  "data": {
    "service": "mediamtx",
    "status": "running"
  }
}
```

---

## Best Practices

1. **Authentication**: Always include authentication for protected endpoints
2. **Error Handling**: Check response status codes and handle errors gracefully
3. **Rate Limiting**: Respect rate limits and implement exponential backoff
4. **Pagination**: Use limit parameters to avoid large responses
5. **Caching**: Cache responses when appropriate (use ETags)
6. **Timeouts**: Set reasonable timeout values (10-30 seconds)

---

## Related Documentation

- [Services Architecture](./SERVICES.md)
- [Development Guide](./DEVELOPMENT.md)
- [Authentication Guide](./authentication.html)
- [Deployment Guide](./deployment.html)
