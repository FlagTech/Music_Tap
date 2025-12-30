# Music Tap - 環境檢查腳本
# 此腳本會檢查所有必要的環境設定

Write-Host ""
Write-Host "====================================" -ForegroundColor Cyan
Write-Host "  Music Tap - 環境檢查" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""

$allGood = $true

# 檢查 1: uv 是否安裝
Write-Host "[1/6] 檢查 uv 安裝..." -ForegroundColor Yellow
try {
    $uvVersion = uv --version 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  ✓ uv 已安裝: $uvVersion" -ForegroundColor Green
    } else {
        Write-Host "  ✗ uv 未安裝或無法執行" -ForegroundColor Red
        Write-Host "    請執行: irm https://astral.sh/uv/install.ps1 | iex" -ForegroundColor Yellow
        $allGood = $false
    }
} catch {
    Write-Host "  ✗ uv 未安裝" -ForegroundColor Red
    Write-Host "    請執行: irm https://astral.sh/uv/install.ps1 | iex" -ForegroundColor Yellow
    $allGood = $false
}

# 檢查 2: 虛擬環境是否存在
Write-Host ""
Write-Host "[2/6] 檢查虛擬環境..." -ForegroundColor Yellow
if (Test-Path ".venv") {
    Write-Host "  ✓ 虛擬環境已建立" -ForegroundColor Green
} else {
    Write-Host "  ✗ 虛擬環境不存在" -ForegroundColor Red
    Write-Host "    請執行: uv sync" -ForegroundColor Yellow
    $allGood = $false
}

# 檢查 3: Python 版本
Write-Host ""
Write-Host "[3/6] 檢查 Python 版本..." -ForegroundColor Yellow
try {
    $pythonVersion = uv run python --version 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  ✓ Python 已安裝: $pythonVersion" -ForegroundColor Green
    } else {
        Write-Host "  ✗ Python 無法執行" -ForegroundColor Red
        $allGood = $false
    }
} catch {
    Write-Host "  ✗ Python 無法執行" -ForegroundColor Red
    $allGood = $false
}

# 檢查 4: 套件安裝
Write-Host ""
Write-Host "[4/6] 檢查套件安裝..." -ForegroundColor Yellow
try {
    $pygameCheck = uv run python -c "import pygame; print(pygame.__version__)" 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  ✓ pygame 已安裝: $pygameCheck" -ForegroundColor Green
    } else {
        Write-Host "  ✗ pygame 未安裝" -ForegroundColor Red
        $allGood = $false
    }
    
    $prettyMidiCheck = uv run python -c "import pretty_midi; print('已安裝')" 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  ✓ pretty-midi 已安裝" -ForegroundColor Green
    } else {
        Write-Host "  ✗ pretty-midi 未安裝" -ForegroundColor Red
        $allGood = $false
    }
} catch {
    Write-Host "  ✗ 套件檢查失敗" -ForegroundColor Red
    $allGood = $false
}

# 檢查 5: MIDI 檔案
Write-Host ""
Write-Host "[5/6] 檢查 MIDI 檔案..." -ForegroundColor Yellow
if (Test-Path "midi") {
    $midiCount = (Get-ChildItem -Path "midi" -Filter "*.mid" -ErrorAction SilentlyContinue).Count
    if ($midiCount -gt 0) {
        Write-Host "  ✓ 找到 $midiCount 個 MIDI 檔案" -ForegroundColor Green
    } else {
        Write-Host "  ⚠ 沒有找到 MIDI 檔案" -ForegroundColor Yellow
        Write-Host "    遊戲可能無法正常運作" -ForegroundColor Yellow
    }
} else {
    Write-Host "  ✗ midi 資料夾不存在" -ForegroundColor Red
    $allGood = $false
}

# 檢查 6: 程式碼檔案
Write-Host ""
Write-Host "[6/6] 檢查程式碼檔案..." -ForegroundColor Yellow
$requiredFiles = @(
    "main.py",
    "src/game.py",
    "src/game_state.py",
    "src/constants.py",
    "src/midi_parser.py",
    "src/note.py",
    "src/judgment.py",
    "src/renderer.py",
    "src/particle.py",
    "src/song_info.py",
    "src/menu.py"
)

$missingFiles = @()
foreach ($file in $requiredFiles) {
    if (-not (Test-Path $file)) {
        $missingFiles += $file
    }
}

if ($missingFiles.Count -eq 0) {
    Write-Host "  ✓ 所有程式碼檔案都存在" -ForegroundColor Green
} else {
    Write-Host "  ✗ 缺少以下檔案:" -ForegroundColor Red
    foreach ($file in $missingFiles) {
        Write-Host "    - $file" -ForegroundColor Red
    }
    $allGood = $false
}

# 總結
Write-Host ""
Write-Host "====================================" -ForegroundColor Cyan
if ($allGood) {
    Write-Host "  環境檢查完成：一切正常！" -ForegroundColor Green
    Write-Host "====================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "您可以執行以下指令啟動遊戲：" -ForegroundColor Yellow
    Write-Host "  .\start.ps1" -ForegroundColor Cyan
    Write-Host "或" -ForegroundColor Yellow
    Write-Host "  uv run main.py" -ForegroundColor Cyan
} else {
    Write-Host "  環境檢查完成：發現問題" -ForegroundColor Red
    Write-Host "====================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "請根據上方的錯誤訊息修正問題。" -ForegroundColor Yellow
    Write-Host "如需協助，請參考 TROUBLESHOOTING.md" -ForegroundColor Yellow
}

Write-Host ""
pause
