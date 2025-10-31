# Check Metadata Generation Status
# Run this to see which videos have metadata

param(
    [string]$Vertical = "retail"  # Change as needed
)

Write-Host "`n╔══════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║          METADATA GENERATION STATUS CHECK               ║" -ForegroundColor Cyan
Write-Host "╚══════════════════════════════════════════════════════════╝`n" -ForegroundColor Cyan

$videosPath = "data\verticals\$Vertical\videos"

if (-not (Test-Path $videosPath)) {
    Write-Host "❌ Videos path not found: $videosPath" -ForegroundColor Red
    Write-Host "   Please check the vertical name or path.`n" -ForegroundColor Yellow
    exit
}

Write-Host "📂 Checking vertical: $Vertical" -ForegroundColor Yellow
Write-Host "   Path: $videosPath`n" -ForegroundColor Gray

# Get all video files
$videos = Get-ChildItem -Path $videosPath -Filter "*.mp4" -ErrorAction SilentlyContinue

if ($videos.Count -eq 0) {
    Write-Host "⚠️  No video files found in $videosPath`n" -ForegroundColor Yellow
    exit
}

Write-Host "Found $($videos.Count) video(s):`n" -ForegroundColor Green

$withMetadata = 0
$withoutMetadata = 0

foreach ($video in $videos) {
    $metadataFile = $video.FullName -replace '\.mp4$', '_metadata.json'
    
    if (Test-Path $metadataFile) {
        # Read metadata to get cue count
        try {
            $metadata = Get-Content $metadataFile | ConvertFrom-Json
            $cueCount = $metadata.transaction_cues.Count
            Write-Host "  ✅ $($video.Name)" -ForegroundColor Green
            Write-Host "     Metadata: YES | Cues: $cueCount | Mode: $($metadata.sync_mode)" -ForegroundColor Gray
            $withMetadata++
        } catch {
            Write-Host "  ⚠️  $($video.Name)" -ForegroundColor Yellow
            Write-Host "     Metadata: EXISTS but INVALID" -ForegroundColor Gray
        }
    } else {
        Write-Host "  ❌ $($video.Name)" -ForegroundColor Red
        Write-Host "     Metadata: NO - Needs analysis" -ForegroundColor Gray
        $withoutMetadata++
    }
    Write-Host ""
}

Write-Host "══════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "Summary:" -ForegroundColor Yellow
Write-Host "  Total Videos:        $($videos.Count)" -ForegroundColor White
Write-Host "  With Metadata:       $withMetadata" -ForegroundColor Green
Write-Host "  Without Metadata:    $withoutMetadata" -ForegroundColor Red
Write-Host "══════════════════════════════════════════════════════════`n" -ForegroundColor Cyan

if ($withoutMetadata -gt 0) {
    Write-Host "💡 To generate metadata for videos without it:" -ForegroundColor Yellow
    Write-Host "   1. Go to: http://localhost:8090/bulk-video-analysis" -ForegroundColor White
    Write-Host "   2. Select vertical: $Vertical" -ForegroundColor White
    Write-Host "   3. Upload the videos listed above" -ForegroundColor White
    Write-Host "   4. Click 'Analyze All Videos'`n" -ForegroundColor White
}
