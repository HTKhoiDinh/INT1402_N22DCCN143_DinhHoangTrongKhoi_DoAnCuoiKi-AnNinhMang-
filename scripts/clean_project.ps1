
# ============================================================
# CLEAN PROJECT SCRIPT
# Enterprise AI-Based Real-Time Network Monitoring System
# ============================================================

Write-Host "============================================="
Write-Host " Cleaning AI_Network_Monitoring Project"
Write-Host "============================================="

# Chuyển về thư mục gốc project
Set-Location "C:\PC\AI_Network_Monitoring"

Write-Host "[INFO] Removing Python __pycache__ folders..."
Get-ChildItem -Path . -Recurse -Directory -Filter "__pycache__" |
    Remove-Item -Recurse -Force -ErrorAction SilentlyContinue

Write-Host "[INFO] Removing .pyc files..."
Get-ChildItem -Path . -Recurse -File -Filter "*.pyc" |
    Remove-Item -Force -ErrorAction SilentlyContinue

Write-Host "[INFO] Removing .pyo files..."
Get-ChildItem -Path . -Recurse -File -Filter "*.pyo" |
    Remove-Item -Force -ErrorAction SilentlyContinue

Write-Host "[INFO] Removing temporary log files..."
Get-ChildItem -Path . -Recurse -File -Filter "*.log" |
    Remove-Item -Force -ErrorAction SilentlyContinue

Write-Host "[INFO] Cleaning generated CSV logs..."
if (Test-Path "results\logs") {
    Get-ChildItem -Path "results\logs" -File -Filter "*.csv" |
        Remove-Item -Force -ErrorAction SilentlyContinue
}

Write-Host "[INFO] Recreating .gitkeep files if needed..."

$gitkeepPaths = @(
    "dataset\raw\.gitkeep",
    "dataset\processed\.gitkeep",
    "dataset\sample\.gitkeep",
    "results\logs\.gitkeep",
    "results\charts\.gitkeep",
    "results\metrics\.gitkeep",
    "results\reports\.gitkeep",
    "models\.gitkeep"
)

foreach ($path in $gitkeepPaths) {
    if (!(Test-Path $path)) {
        New-Item -ItemType File -Path $path -Force | Out-Null
    }
}

Write-Host ""
Write-Host "[DONE] Project cleaned successfully."
Write-Host ""
Write-Host "Note:"
Write-Host "- Dataset raw files were NOT deleted."
Write-Host "- Model files were NOT deleted."
Write-Host "- Only cache, pyc, log and generated CSV logs were cleaned."

