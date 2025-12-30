# Music Tap - 遊戲啟動腳本
# 此腳本會自動設定環境並啟動遊戲

# 設定 UTF-8 編碼以正確顯示繁體中文
$env:PYTHONIOENCODING="utf-8"

# 顯示歡迎訊息
Write-Host ""
Write-Host "====================================" -ForegroundColor Cyan
Write-Host "    Music Tap - 音樂節奏遊戲" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "正在啟動遊戲..." -ForegroundColor Yellow
Write-Host ""

# 檢查虛擬環境是否存在
if (-not (Test-Path ".venv")) {
    Write-Host "首次執行偵測到，正在建立虛擬環境..." -ForegroundColor Yellow
    uv sync
    if ($LASTEXITCODE -ne 0) {
        Write-Host ""
        Write-Host "虛擬環境建立失敗！" -ForegroundColor Red
        Write-Host "請檢查 uv 是否正確安裝。" -ForegroundColor Red
        Write-Host ""
        pause
        exit 1
    }
    Write-Host "虛擬環境建立完成！" -ForegroundColor Green
    Write-Host ""
}

# 啟動遊戲
uv run main.py

# 檢查退出碼
if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "遊戲執行時發生錯誤！" -ForegroundColor Red
    Write-Host "請查看上方的錯誤訊息。" -ForegroundColor Red
    Write-Host ""
    Write-Host "如需協助，請參考 TROUBLESHOOTING.md" -ForegroundColor Yellow
    Write-Host ""
    pause
}
