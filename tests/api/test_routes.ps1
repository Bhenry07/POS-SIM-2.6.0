# Test script to verify enhanced-analysis routes are working
Write-Host "Testing Enhanced Analysis Routes..." -ForegroundColor Cyan
Write-Host ""

# Test 1: Ping endpoint
Write-Host "[1/3] Testing /api/enhanced-analysis/ping..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8090/api/enhanced-analysis/ping" -UseBasicParsing
    $content = $response.Content | ConvertFrom-Json
    if ($content.status -eq "ok") {
        Write-Host "       ✓ Ping endpoint is working!" -ForegroundColor Green
        Write-Host "       Response: $($content.message)" -ForegroundColor Gray
    } else {
        Write-Host "       ✗ Unexpected response" -ForegroundColor Red
    }
} catch {
    Write-Host "       ✗ Failed: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host ""

# Test 2: Analyze endpoint (should return 422 for missing data, not 404)
Write-Host "[2/3] Testing /api/enhanced-analysis/analyze (POST)..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8090/api/enhanced-analysis/analyze" -Method POST -UseBasicParsing -ErrorAction Stop
    Write-Host "       ✗ Unexpected success (should require data)" -ForegroundColor Red
} catch {
    $statusCode = $_.Exception.Response.StatusCode.value__
    if ($statusCode -eq 422) {
        Write-Host "       ✓ Analyze endpoint exists (returns 422 Validation Error as expected)" -ForegroundColor Green
    } elseif ($statusCode -eq 404) {
        Write-Host "       ✗ Route NOT FOUND (404) - Server needs restart!" -ForegroundColor Red
    } else {
        Write-Host "       ⚠ Unexpected status code: $statusCode" -ForegroundColor Yellow
    }
}

Write-Host ""

# Test 3: Video files endpoint
Write-Host "[3/3] Testing /api/enhanced-analysis/video-files/banking..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8090/api/enhanced-analysis/video-files/banking" -UseBasicParsing
    $content = $response.Content | ConvertFrom-Json
    Write-Host "       ✓ Video files endpoint is working!" -ForegroundColor Green
    Write-Host "       Found $($content.total_files) video(s)" -ForegroundColor Gray
} catch {
    Write-Host "       ✗ Failed: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host ""
Write-Host "Test complete!" -ForegroundColor Cyan
Write-Host ""
Write-Host "If any tests failed, make sure:" -ForegroundColor Yellow
Write-Host "  1. The server is running on port 8090" -ForegroundColor Gray
Write-Host "  2. You've restarted the server after clearing Python cache" -ForegroundColor Gray
Write-Host "  3. Check server logs for any import errors" -ForegroundColor Gray
