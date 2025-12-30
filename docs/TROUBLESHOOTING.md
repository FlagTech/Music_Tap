# Music Tap - 疑難排解指南

## Windows PowerShell 常見問題

### 問題 1：虛擬環境損壞

**錯誤訊息**：
```
error: Project virtual environment directory `C:\Users\Admin\Desktop\Music Tap\.venv` 
cannot be used because it is not a valid Python environment
```

**解決方案**：
```powershell
# 刪除損壞的虛擬環境
Remove-Item -Recurse -Force .venv

# 重新建立虛擬環境
uv sync

# 啟動遊戲
uv run main.py
```

---

### 問題 2：繁體中文亂碼

**錯誤訊息**：
- 選單或遊戲中文字顯示為亂碼或方塊

**解決方案**：
```powershell
# 設定環境變數
$env:PYTHONIOENCODING="utf-8"

# 啟動遊戲
uv run main.py
```

**永久解決方案**（建立啟動腳本）：
```powershell
# 建立 start.ps1 檔案，內容如下：
$env:PYTHONIOENCODING="utf-8"
uv run main.py
```

然後執行：
```powershell
.\start.ps1
```

---

### 問題 3：找不到 uv 指令

**錯誤訊息**：
```
uv : 無法辨識為 Cmdlet、函數、指令檔案或可執行程式的名稱
```

**解決方案**：

1. **安裝 uv**（使用 PowerShell，以系統管理員身分執行）：
```powershell
irm https://astral.sh/uv/install.ps1 | iex
```

2. **重新啟動 PowerShell**

3. **驗證安裝**：
```powershell
uv --version
```

---

### 問題 4：Python 版本問題

**錯誤訊息**：
```
error: No interpreter found for Python 3.13
```

**解決方案 A - 讓 uv 自動管理 Python**：
```powershell
# uv 會自動下載並管理 Python 3.13
uv sync
```

**解決方案 B - 手動安裝 Python 3.13**：
1. 前往 https://www.python.org/downloads/
2. 下載並安裝 Python 3.13
3. 重新執行 `uv sync`

---

### 問題 5：pygame 初始化失敗

**錯誤訊息**：
```
pygame.error: No available video device
```

**解決方案**：
- 確保您的 Windows 系統有顯示設備
- 更新顯示卡驅動程式
- 如果在遠端桌面中，可能無法使用 pygame

---

### 問題 6：MIDI 檔案解析失敗

**錯誤訊息**：
```
[錯誤] MIDI 解析失敗 (檔名.mid): data byte must be in range 0..127
```

**說明**：
- 這是 MIDI 檔案本身的格式問題
- 遊戲會自動返回選單
- 不影響其他歌曲的遊玩

**解決方案**：
- 選擇其他歌曲
- 或替換有問題的 MIDI 檔案

---

### 問題 7：音樂播放沒有聲音

**可能原因**：
1. 系統音量設定為靜音
2. pygame 音量過低

**解決方案**：
1. 檢查 Windows 音量設定
2. 檢查應用程式音量（音量混音程式）
3. 確認揚聲器/耳機正常運作

---

### 問題 8：遊戲視窗無法顯示

**可能原因**：
- 視窗在螢幕範圍外
- 多螢幕設定問題

**解決方案**：
1. 按 **Alt + Tab** 切換到遊戲視窗
2. 按 **Win + Shift + 方向鍵** 移動視窗到當前螢幕
3. 重新啟動遊戲

---

## 效能問題

### 遊戲卡頓或延遲

**檢查項目**：
1. 關閉其他大量使用 CPU 的程式
2. 確認電腦不在省電模式
3. 更新顯示卡驅動程式
4. 降低系統視覺效果

**暫時解決方案**：
- 嘗試簡單難度（音符較少，負擔較低）

---

## 完整重新安裝步驟

如果遇到無法解決的問題，請執行完整重新安裝：

```powershell
# 1. 刪除虛擬環境
Remove-Item -Recurse -Force .venv

# 2. 清理 uv 快取（可選）
uv cache clean

# 3. 重新安裝
uv sync

# 4. 驗證安裝
uv run python -c "import pygame; import pretty_midi; print('安裝成功！')"

# 5. 啟動遊戲
$env:PYTHONIOENCODING="utf-8"
uv run main.py
```

---

## 驗證環境是否正常

執行以下檢查腳本：

```powershell
# 檢查 uv
Write-Host "檢查 uv..." -ForegroundColor Yellow
uv --version

# 檢查 Python
Write-Host "`n檢查 Python..." -ForegroundColor Yellow
uv run python --version

# 檢查套件
Write-Host "`n檢查套件..." -ForegroundColor Yellow
uv run python -c "import pygame; print('pygame:', pygame.__version__)"
uv run python -c "import pretty_midi; print('pretty-midi 已安裝')"

# 檢查 MIDI 檔案
Write-Host "`n檢查 MIDI 檔案..." -ForegroundColor Yellow
$midiCount = (Get-ChildItem -Path "midi" -Filter "*.mid").Count
Write-Host "找到 $midiCount 個 MIDI 檔案"

Write-Host "`n環境檢查完成！" -ForegroundColor Green
```

將上述內容儲存為 `check_env.ps1`，然後執行：
```powershell
.\check_env.ps1
```

---

## 建議的啟動方式

### 方法 1：使用啟動腳本（推薦）

建立 `start.ps1` 檔案：
```powershell
# 設定編碼
$env:PYTHONIOENCODING="utf-8"

# 顯示歡迎訊息
Write-Host "==================================" -ForegroundColor Cyan
Write-Host "  Music Tap - 音樂節奏遊戲" -ForegroundColor Cyan
Write-Host "==================================" -ForegroundColor Cyan
Write-Host ""

# 啟動遊戲
uv run main.py
```

使用方式：
```powershell
.\start.ps1
```

### 方法 2：直接執行

```powershell
$env:PYTHONIOENCODING="utf-8"; uv run main.py
```

---

## 聯絡支援

如果問題仍未解決，請提供以下資訊：

1. **系統資訊**：
   ```powershell
   systeminfo | findstr /B /C:"OS Name" /C:"OS Version"
   ```

2. **Python 版本**：
   ```powershell
   uv run python --version
   ```

3. **錯誤訊息**：完整的錯誤訊息截圖或文字

4. **重現步驟**：如何觸發該問題

---

## 已知限制

- 在 WSL (Windows Subsystem for Linux) 中無法使用圖形介面
- 在遠端桌面連線中可能無法正常顯示
- 某些 MIDI 檔案格式不相容（會自動跳過）
- Windows 7 或更舊的系統可能不支援

---

## 快速參考

### 常用指令

| 指令 | 用途 |
|------|------|
| `uv sync` | 安裝/更新依賴套件 |
| `uv run main.py` | 啟動遊戲 |
| `Remove-Item -Recurse -Force .venv` | 刪除虛擬環境 |
| `uv cache clean` | 清理快取 |

### 重要檔案

| 檔案 | 說明 |
|------|------|
| `pyproject.toml` | 專案配置 |
| `uv.lock` | 依賴鎖定檔 |
| `.venv/` | 虛擬環境目錄 |
| `midi/` | MIDI 音樂檔案 |

---

**祝您遊戲愉快！** 🎮🎵
