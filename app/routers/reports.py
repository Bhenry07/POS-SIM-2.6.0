"""
Admin Reports API
Provides comprehensive log analysis and issue reporting
"""
from fastapi import APIRouter, HTTPException, Query
from typing import Dict, Any, List, Optional
from pathlib import Path
from datetime import datetime, timedelta
import re
from collections import defaultdict, Counter
import json
from functools import lru_cache

from ..utils.enhanced_logger import get_enhanced_logger

router = APIRouter(prefix="/api/reports", tags=["reports"])
log = get_enhanced_logger("reports")

LOG_BASE_DIR = Path("Logs")

# Issue patterns to detect in logs (improved to catch real issues, not noise)
ISSUE_PATTERNS = {
    "errors": [
        (r"\[ERROR\]|] ERROR ", "General Error"),  # Actual logged errors
        (r"Traceback \(most recent call last\)", "Python Traceback"),
        (r"Exception(?!.*handled)(?!.*expected)", "Unhandled Exception"),
        (r"(?:HTTP|status code|response)\s*(?::|=)?\s*5\d{2}\b", "HTTP 5xx Error"),  # Actual HTTP errors
        (r"Connection (?:refused|reset|closed unexpectedly|lost)", "Connection Error"),
        (r"(?i)timeout error|request timeout|connection timeout", "Timeout"),
        (r"\[CRITICAL\]|] CRITICAL ", "Critical Error"),
        (r"(?i)(?:failed to|unable to) (?:start|connect|load|save|create)", "Failed Operation"),
    ],
    "warnings": [
        (r"\[WARNING\]|] WARNING ", "General Warning"),
        (r"(?i)deprecated|will be removed", "Deprecated Feature"),
        (r"(?i)retrying attempt \d+", "Retry Attempt"),
        (r"(?i)(?:file|resource|module) not found", "Missing Resource"),
    ],
    "performance": [
        (r"(?i)slow query|query took \d+\.?\d*s", "Slow Query"),
        (r"(?i)out of memory|memory limit exceeded", "Memory Issue"),
        (r"(?i)high cpu usage|cpu at \d+%", "CPU Issue"),
        (r"(?i)disk full|disk space low", "Disk Space"),
    ],
    "transactions": [
        (r"(?i)transaction\s+(?:completed|success|sent)", "Transaction Sent"),
        (r"(?i)transaction\s+(?:failed|declined)", "Transaction Failed"),
        (r"(?i)transaction.*error", "Transaction Error"),
    ],
    "streams": [
        (r"(?i)stream\s+(?:stopped|terminated)", "Stream Stopped"),
        (r"(?i)stream\s+failed", "Stream Failed"),
        (r"(?i)ffmpeg.*(?:error|failed)", "FFmpeg Error"),
        (r"(?i)RTSP.*(?:error|connection failed)", "RTSP Error"),
    ]
}

# Compile regex patterns for better performance
COMPILED_PATTERNS = {}
for category, patterns in ISSUE_PATTERNS.items():
    COMPILED_PATTERNS[category] = [
        (re.compile(pattern, re.IGNORECASE), label)
        for pattern, label in patterns
    ]

# Simple cache for recent results (5 minute TTL)
_cache = {}
_cache_ttl = 300  # 5 minutes

def get_log_files(log_category: str = None, hours: int = 24) -> List[Path]:
    """Get log files from specified category within time range"""
    cutoff_time = datetime.now() - timedelta(hours=hours)
    log_files = []
    
    if log_category:
        category_dir = LOG_BASE_DIR / log_category
        if category_dir.exists():
            for log_file in category_dir.glob("*.log"):
                if datetime.fromtimestamp(log_file.stat().st_mtime) >= cutoff_time:
                    log_files.append(log_file)
    else:
        # Scan all log directories
        for category_dir in LOG_BASE_DIR.iterdir():
            if category_dir.is_dir():
                for log_file in category_dir.glob("*.log"):
                    if datetime.fromtimestamp(log_file.stat().st_mtime) >= cutoff_time:
                        log_files.append(log_file)
    
    return sorted(log_files, key=lambda f: f.stat().st_mtime, reverse=True)

def analyze_log_file(log_file: Path, max_lines: int = 2000) -> Dict[str, Any]:
    """Analyze a single log file for issues (optimized)"""
    issues = defaultdict(list)
    line_count = 0
    error_count = 0
    warning_count = 0
    max_issues_per_category = 50  # Limit issues stored per category
    
    try:
        with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                line_count += 1
                if line_count > max_lines:
                    break
                
                # Check for each issue pattern using compiled regex
                for category, patterns in COMPILED_PATTERNS.items():
                    # Skip if we already have enough issues in this category
                    if len(issues[category]) >= max_issues_per_category:
                        continue
                        
                    for compiled_pattern, issue_type in patterns:
                        if compiled_pattern.search(line):
                            issues[category].append({
                                'type': issue_type,
                                'line': line.strip()[:150],  # Truncate long lines
                                'timestamp': extract_timestamp(line)
                            })
                            
                            if category == 'errors':
                                error_count += 1
                            elif category == 'warnings':
                                warning_count += 1
                            
                            break  # Stop checking other patterns once matched
        
        return {
            'file': log_file.name,
            'category': log_file.parent.name,
            'size': log_file.stat().st_size,
            'modified': datetime.fromtimestamp(log_file.stat().st_mtime).isoformat(),
            'lines_analyzed': line_count,
            'error_count': error_count,
            'warning_count': warning_count,
            'issues': dict(issues)
        }
    except Exception as e:
        log.error(f"Failed to analyze {log_file}: {e}")
        return {
            'file': log_file.name,
            'category': log_file.parent.name,
            'error': str(e)
        }

def extract_timestamp(line: str) -> Optional[str]:
    """Extract timestamp from log line"""
    # Common log timestamp patterns
    patterns = [
        r'\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})',
        r'(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})',
        r'(\d{8}\.\d{6})',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, line)
        if match:
            return match.group(1)
    
    return None

def _generate_summary(hours: int, category: Optional[str] = None) -> Dict[str, Any]:
    """Internal function to generate report summary (cached)"""
    # Check cache
    cache_key = f"summary_{hours}_{category}"
    if cache_key in _cache:
        cached_data, cache_time = _cache[cache_key]
        if (datetime.now() - cache_time).total_seconds() < _cache_ttl:
            return cached_data
    
    log_files = get_log_files(log_category=category, hours=hours)
    
    if not log_files:
        return {
            "message": "No log files found in specified time range",
            "hours": hours,
            "category": category,
            "files_analyzed": 0
        }
    
    # Analyze log files (reduced to 20 most recent for speed)
    file_analyses = []
    total_errors = 0
    total_warnings = 0
    issue_summary = defaultdict(lambda: defaultdict(int))
    
    for log_file in log_files[:20]:  # Reduced from 50 to 20
        analysis = analyze_log_file(log_file)
        file_analyses.append(analysis)
        
        total_errors += analysis.get('error_count', 0)
        total_warnings += analysis.get('warning_count', 0)
        
        # Aggregate issues by type
        for cat, issue_list in analysis.get('issues', {}).items():
            for issue in issue_list:
                issue_summary[cat][issue['type']] += 1
    
    result = {
        "time_range": {
            "hours": hours,
            "start": (datetime.now() - timedelta(hours=hours)).isoformat(),
            "end": datetime.now().isoformat()
        },
        "summary": {
            "total_files": len(log_files),
            "files_analyzed": len(file_analyses),
            "total_errors": total_errors,
            "total_warnings": total_warnings
        },
        "issue_breakdown": dict(issue_summary),
        "files": file_analyses
    }
    
    # Store in cache
    _cache[cache_key] = (result, datetime.now())
    
    return result

@router.get("/summary")
async def get_report_summary(
    hours: int = Query(24, description="Hours to look back"),
    category: Optional[str] = Query(None, description="Specific log category")
) -> Dict[str, Any]:
    """Get summary of all log analysis"""
    try:
        return _generate_summary(hours, category)
    except Exception as e:
        log.error(f"Failed to generate report summary: {e}", exc_info=True)
        raise HTTPException(500, f"Failed to generate report: {e}")

@router.get("/categories")
async def get_log_categories() -> Dict[str, Any]:
    """Get available log categories"""
    try:
        categories = []
        
        for category_dir in LOG_BASE_DIR.iterdir():
            if category_dir.is_dir():
                log_files = list(category_dir.glob("*.log"))
                if log_files:
                    total_size = sum(f.stat().st_size for f in log_files)
                    latest = max(log_files, key=lambda f: f.stat().st_mtime)
                    
                    categories.append({
                        "name": category_dir.name,
                        "file_count": len(log_files),
                        "total_size_mb": round(total_size / (1024 * 1024), 2),
                        "latest_update": datetime.fromtimestamp(latest.stat().st_mtime).isoformat()
                    })
        
        return {
            "categories": sorted(categories, key=lambda c: c['latest_update'], reverse=True),
            "total_categories": len(categories)
        }
    except Exception as e:
        log.error(f"Failed to get log categories: {e}")
        raise HTTPException(500, f"Failed to get categories: {e}")

@router.get("/issues/{category}")
async def get_category_issues(
    category: str,
    hours: int = Query(24, description="Hours to look back"),
    limit: int = Query(100, description="Max issues to return")
) -> Dict[str, Any]:
    """Get detailed issues for a specific category"""
    try:
        log_files = get_log_files(category, hours)
        
        all_issues = []
        
        for log_file in log_files[:20]:  # Analyze up to 20 most recent files
            analysis = analyze_log_file(log_file, max_lines=5000)
            
            for issue_category, issue_list in analysis.get('issues', {}).items():
                for issue in issue_list:
                    all_issues.append({
                        **issue,
                        'file': analysis['file'],
                        'log_category': category,
                        'issue_category': issue_category
                    })
        
        # Sort by timestamp (most recent first)
        all_issues.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
        
        # Count by issue type
        issue_counts = Counter(issue['type'] for issue in all_issues)
        
        return {
            "category": category,
            "time_range_hours": hours,
            "total_issues": len(all_issues),
            "issue_counts": dict(issue_counts),
            "issues": all_issues[:limit]
        }
    except Exception as e:
        log.error(f"Failed to get issues for {category}: {e}")
        raise HTTPException(500, f"Failed to get issues: {e}")

@router.get("/timeline")
async def get_issue_timeline(
    hours: int = Query(24, description="Hours to look back"),
    interval_minutes: int = Query(60, description="Time bucket interval")
) -> Dict[str, Any]:
    """Get timeline of issues over time"""
    try:
        log_files = get_log_files(None, hours)
        
        # Create time buckets
        now = datetime.now()
        start_time = now - timedelta(hours=hours)
        num_buckets = int((hours * 60) / interval_minutes)
        
        timeline = []
        for i in range(num_buckets):
            bucket_start = start_time + timedelta(minutes=i * interval_minutes)
            bucket_end = bucket_start + timedelta(minutes=interval_minutes)
            timeline.append({
                'start': bucket_start.isoformat(),
                'end': bucket_end.isoformat(),
                'errors': 0,
                'warnings': 0,
                'transactions': 0
            })
        
        # Analyze logs and populate timeline
        for log_file in log_files[:30]:
            analysis = analyze_log_file(log_file, max_lines=5000)
            
            for issue_category, issue_list in analysis.get('issues', {}).items():
                for issue in issue_list:
                    timestamp_str = issue.get('timestamp')
                    if timestamp_str:
                        try:
                            issue_time = datetime.fromisoformat(timestamp_str)
                            # Find the correct bucket
                            bucket_index = int((issue_time - start_time).total_seconds() / (interval_minutes * 60))
                            if 0 <= bucket_index < len(timeline):
                                if issue_category == 'errors':
                                    timeline[bucket_index]['errors'] += 1
                                elif issue_category == 'warnings':
                                    timeline[bucket_index]['warnings'] += 1
                                elif issue_category == 'transactions':
                                    timeline[bucket_index]['transactions'] += 1
                        except:
                            pass
        
        return {
            "time_range_hours": hours,
            "interval_minutes": interval_minutes,
            "buckets": len(timeline),
            "timeline": timeline
        }
    except Exception as e:
        log.error(f"Failed to generate timeline: {e}")
        raise HTTPException(500, f"Failed to generate timeline: {e}")

@router.get("/health-score")
async def get_health_score(hours: int = Query(24)) -> Dict[str, Any]:
    """Calculate overall system health score based on logs"""
    try:
        summary = _generate_summary(hours)
        
        total_errors = summary['summary']['total_errors']
        total_warnings = summary['summary']['total_warnings']
        files_analyzed = summary['summary']['files_analyzed']
        
        # Calculate health score (0-100)
        # Deduct points for errors and warnings
        score = 100
        score -= min(total_errors * 2, 50)  # Max 50 points for errors
        score -= min(total_warnings * 0.5, 30)  # Max 30 points for warnings
        score = max(0, score)
        
        # Determine status
        if score >= 90:
            status = "excellent"
            color = "#1F9987"
        elif score >= 75:
            status = "good"
            color = "#FFC40C"
        elif score >= 50:
            status = "fair"
            color = "#FF9800"
        else:
            status = "poor"
            color = "#DD1C1A"
        
        return {
            "health_score": round(score, 1),
            "status": status,
            "color": color,
            "metrics": {
                "errors": total_errors,
                "warnings": total_warnings,
                "files_analyzed": files_analyzed
            },
            "time_range_hours": hours,
            "recommendations": generate_recommendations(summary)
        }
    except Exception as e:
        log.error(f"Failed to calculate health score: {e}")
        raise HTTPException(500, f"Failed to calculate health score: {e}")

def generate_recommendations(summary: Dict[str, Any]) -> List[str]:
    """Generate recommendations based on log analysis"""
    recommendations = []
    
    issue_breakdown = summary.get('issue_breakdown', {})
    
    # Check for specific issues
    if issue_breakdown.get('errors', {}).get('Connection Error', 0) > 5:
        recommendations.append("High number of connection errors detected - check network connectivity")
    
    if issue_breakdown.get('errors', {}).get('Timeout', 0) > 5:
        recommendations.append("Multiple timeouts detected - consider increasing timeout thresholds")
    
    if issue_breakdown.get('streams', {}).get('Stream Failed', 0) > 0:
        recommendations.append("Stream failures detected - verify MediaMTX and FFmpeg processes")
    
    if issue_breakdown.get('performance', {}).get('Memory Issue', 0) > 0:
        recommendations.append("Memory issues detected - monitor system resources")
    
    if summary['summary']['total_errors'] == 0:
        recommendations.append("No errors detected - system operating normally")
    
    if not recommendations:
        recommendations.append("Review detailed logs for potential optimizations")
    
    return recommendations
