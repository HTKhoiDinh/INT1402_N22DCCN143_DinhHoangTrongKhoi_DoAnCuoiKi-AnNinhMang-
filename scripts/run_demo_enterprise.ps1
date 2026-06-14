
# ============================================================
# RUN DEMO ENTERPRISE MONITORING
# Enterprise AI-Based Real-Time Network Monitoring System
# ============================================================

Write-Host "============================================="
Write-Host " Enterprise Flow-Based Monitoring Demo"
Write-Host "============================================="

# Chuyển về thư mục gốc project
Set-Location "C:\PC\AI_Network_Monitoring"

# Kích hoạt venv nếu tồn tại
if (Test-Path ".\venv\Scripts\activate.ps1") {
    Write-Host "[INFO] Activating virtual environment..."
    . .\venv\Scripts\activate.ps1
} else {
    Write-Host "[WARNING] Không tìm thấy venv. Hãy kiểm tra lại thư mục venv."
}

# Interface đang dùng trên máy của bạn
$INTERFACE = "\Device\NPF_{0D8A7291-665B-446A-AB11-32758D67C19E}"

# Tham số demo
$COUNT = 3000
$WORKERS = 2
$BATCH_SIZE = 16
$FLOW_TIMEOUT = 2
$MIN_PACKETS = 1

Write-Host "[INFO] Interface     : $INTERFACE"
Write-Host "[INFO] Packet count  : $COUNT"
Write-Host "[INFO] Workers       : $WORKERS"
Write-Host "[INFO] Batch size    : $BATCH_SIZE"
Write-Host "[INFO] Flow timeout  : $FLOW_TIMEOUT"
Write-Host "[INFO] Min packets   : $MIN_PACKETS"
Write-Host ""

Write-Host "[INFO] Starting Enterprise Monitoring..."
Write-Host ""

python main.py --mode enterprise `
    --interface $INTERFACE `
    --count $COUNT `
    --workers $WORKERS `
    --batch-size $BATCH_SIZE `
    --flow-timeout $FLOW_TIMEOUT `
    --min-packets $MIN_PACKETS

Write-Host ""
Write-Host "[DONE] Enterprise demo finished."

