# Music Tap 🎵

一款使用 Python 與 Pygame 開發的音樂節奏遊戲，支援 MIDI 檔案解析，具備 3D 透視效果、粒子特效與三種難度等級。

## 專案簡介

Music Tap 是一款音樂節奏遊戲，玩家需要根據畫面中下落的音符，在正確的時機按下對應的按鍵（ASDFHJKL）來獲得分數。遊戲特色包括：

- **MIDI 檔案支援**：自動解析 MIDI 檔案並生成遊戲音符
- **3D 透視效果**：音符以透視方式從遠到近飛行，帶來沉浸式視覺體驗
- **判定系統**：精確的按鍵判定（Perfect/Good/Miss）與 Combo 連擊系統
- **粒子特效**：華麗的科技風粒子特效與視覺回饋
- **三種難度**：簡單、普通、困難，適合不同程度的玩家
- **曲目選單**：友善的歌曲選擇介面與難度選擇器
- **跨平台支援**：支援 Windows、macOS、Linux（包含 WSL）

## 系統需求

- **Python**：3.13 或以上
- **作業系統**：Windows、macOS、Linux（含 WSL）
- **套件管理工具**：uv

## 安裝方式

### 1. 安裝 uv（如果尚未安裝）

**Windows（PowerShell）：**
```powershell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**macOS/Linux：**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. Clone 專案並安裝依賴

```bash
# Clone 專案
git clone https://github.com/FlagTech/Music_Tap.git
cd Music_Tap

# 安裝所有依賴套件（會自動建立虛擬環境）
uv sync
```

### 3. 準備 MIDI 檔案 ⚠️ 重要！

**由於版權因素，本專案不包含 MIDI 音樂檔案。**請自行準備 MIDI 檔案並放入 `midi/` 資料夾。

**MIDI 檔案來源建議：**
- 自行創作的 MIDI 音樂
- 免費授權的 MIDI（如 Creative Commons）
- 網路上的免費 MIDI 資源（請確認授權）
- [BitMIDI](https://bitmidi.com/)

**如何新增 MIDI 檔案：**
1. 將 `.mid` 或 `.MID` 檔案複製到專案的 `midi/` 資料夾
2. 遊戲會自動掃描並載入所有可用的歌曲
3. 支援任何標準 MIDI 格式檔案

## 使用方式

### 啟動遊戲

**方法 1：使用啟動腳本（Windows 推薦）**
```powershell
.\scripts\start.ps1
```

**方法 2：直接執行**
```bash
uv run main.py
```

**方法 3：檢查環境並啟動（Windows）**
```powershell
# 先檢查環境是否正確
.\scripts\check_env.ps1

# 確認無誤後啟動
.\scripts\start.ps1
```

### 遊戲操作

**📋 選單畫面：**
- `↑` / `↓`：瀏覽歌曲列表
- `←` / `→`：切換難度（簡單 / 普通 / 困難）
- `Enter`：確認選擇並開始遊戲
- `Esc`：離開遊戲

**⏳ 等待畫面：**
- `Enter`：開始遊戲
- `Esc`：返回選單

**🎮 遊戲進行中：**
- `A S D F H J K L`：對應 8 個軌道的按鍵
- `Esc`：返回選單

**🏆 結算畫面：**
- `Enter`：返回選單
- `Esc`：離開遊戲

**判定等級：**
- **Perfect**：±75ms（普通難度）- 300 分
- **Good**：±150ms（普通難度）- 100 分
- **Miss**：超出判定範圍 - 0 分，連擊中斷

**Combo 倍率：**
- 11+ Combo：1.2x
- 31+ Combo：1.5x
- 51+ Combo：2.0x

## 專案結構說明

```
Music Tap/
├── README.md                  # 本文件（專案說明）
├── LICENSE                    # 授權條款（建議新增）
├── .gitignore                 # Git 忽略清單
├── .python-version            # Python 版本鎖定（3.13）
├── pyproject.toml             # uv 專案配置檔
├── uv.lock                    # 套件版本鎖定檔
├── main.py                    # 主程式進入點
│
├── src/                       # 原始碼模組
│   ├── __init__.py
│   ├── constants.py           # 遊戲常數定義
│   ├── game.py                # 遊戲主邏輯
│   ├── game_state.py          # 遊戲狀態機
│   ├── judgment.py            # 判定系統
│   ├── menu.py                # 曲目選單
│   ├── midi_parser.py         # MIDI 解析器
│   ├── note.py                # 音符物件
│   ├── particle.py            # 粒子特效
│   ├── renderer.py            # 渲染引擎
│   └── song_info.py           # 歌曲資訊
│
├── midi/                      # MIDI 音樂檔案目錄
│   ├── .gitkeep               # 保持資料夾存在
│   └── (⚠️ 請放入您的 .mid 檔案)
│
├── docs/                      # 📚 文檔資料夾
│   ├── README.md              # 文檔索引
│   ├── QUICKSTART.md          # 快速開始指南
│   ├── TROUBLESHOOTING.md     # 疑難排解
│   ├── PRD.md                 # 產品需求文件
│   ├── spec.md                # 技術規格
│   └── CLAUDE.md              # AI 開發指引
│
└── scripts/                   # 🔧 工具腳本
    ├── start.ps1              # Windows 啟動腳本
    └── check_env.ps1          # 環境檢查腳本
```

### 核心模組說明

#### `main.py`
遊戲的主程式進入點，負責初始化 Pygame、建立遊戲迴圈並處理事件。

#### `src/constants.py`
定義所有遊戲常數，包括：
- 視窗尺寸、FPS
- 音符飛行時間、判定窗口
- 三種難度的參數配置
- 顏色配置、字型設定
- 按鍵映射

#### `src/game.py`
遊戲主邏輯控制器，負責：
- 遊戲狀態管理（選單/等待/遊戲中/結算）
- MIDI 檔案載入與播放
- 輸入處理與音符判定
- 遊戲循環更新

#### `src/midi_parser.py`
MIDI 檔案解析器，功能包括：
- 使用 `pretty-midi` 解析 MIDI 檔案
- 將 MIDI 音高映射到遊戲軌道
- 根據難度過濾音符密度
- 限制同時按鍵數量

#### `src/note.py`
音符物件類別，負責：
- 儲存音符資訊（音高、時間、軌道）
- 計算 3D 透視位置
- 根據縮放計算音符大小

#### `src/judgment.py`
判定系統，實現：
- 按鍵時機判定（Perfect/Good/Miss）
- 分數計算與 Combo 倍率
- 統計資料記錄（準確度、最高連擊）

#### `src/particle.py`
粒子特效系統，提供：
- 單一粒子物件（支援物理運動、拖尾、發光）
- 粒子系統管理器（發射、更新、渲染）
- 判定回饋的視覺特效

#### `src/renderer.py`
渲染引擎，負責繪製：
- 3D 透視軌道與音符
- 判定線與按鍵區塊
- UI 元素（分數、進度條、連擊數）
- 選單與結算畫面

#### `src/menu.py`
曲目選單系統，提供：
- 歌曲列表顯示與滾動
- 難度選擇器
- 鍵盤輸入處理

#### `src/game_state.py`
定義遊戲狀態枚舉（GameState）與難度枚舉（Difficulty）。

#### `src/song_info.py`
歌曲資訊封裝類別，處理歌曲標題格式化與元資料。

## 難度設定

| 難度 | 最小音符間隔 | 最大同時按鍵 | 飛行時間 | Perfect 判定 | Good 判定 |
|------|-------------|-------------|---------|-------------|-----------|
| 簡單 | 0.8 秒      | 2 鍵        | 2.5 秒  | ±100ms      | ±200ms    |
| 普通 | 0.5 秒      | 4 鍵        | 2.0 秒  | ±75ms       | ±150ms    |
| 困難 | 0.3 秒      | 6 鍵        | 1.5 秒  | ±50ms       | ±100ms    |

## 開發與除錯

### 檢查程式碼風格

```bash
uv add --dev flake8
uv run flake8 src/
```

### 顯示除錯資訊

可在 `src/renderer.py` 中啟用 FPS 顯示或其他除錯資訊。

### 常見問題

**Q: 啟動後顯示「沒有可用的歌曲」？**
- A: 請確認 `midi/` 資料夾中有放入 `.mid` 或 `.MID` 檔案。

**Q: 繁體中文顯示為亂碼？（Windows）**
- A: 執行前設定環境變數：
```powershell
$env:PYTHONIOENCODING="utf-8"
uv run main.py
```
或使用 `scripts\start.ps1` 腳本啟動（已自動處理）。

**Q: MIDI 檔案無法載入？**
- A: 確認 MIDI 檔案格式正確。部分損壞或特殊格式的 MIDI 可能無法解析，遊戲會自動跳過並返回選單。

**Q: 音符與音樂不同步？**
- A: 可調整 `src/constants.py` 中的 `MUSIC_OFFSET` 參數進行微調。

**更多問題請參考：**
- [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) - 完整疑難排解指南
- [docs/QUICKSTART.md](docs/QUICKSTART.md) - 快速啟動指南

## 技術架構

- **遊戲引擎**：Pygame 2.x
- **MIDI 解析**：pretty-midi
- **數值運算**：NumPy
- **套件管理**：uv（Python 3.13）
- **程式碼風格**：PEP 8

## 授權與免責聲明

本專案僅供學習與研究用途。

**⚠️ 重要提醒：**
- 本專案不包含任何音樂檔案
- 使用者需自行準備 MIDI 檔案
- 請確保您使用的 MIDI 檔案符合相關版權規定
- 開發者不對使用者使用的音樂內容負責

## 貢獻指南

歡迎提出 Issue 或 Pull Request！開發時請遵循以下規範：
- 遵守 PEP 8 程式碼風格
- 保持模組化設計
- 添加適當的註解與文件字串
- 測試新功能的穩定性

## 相關文件

📚 **完整文檔請參考 [docs/](docs/) 資料夾**

### 使用者文檔
- **[快速開始指南](docs/QUICKSTART.md)** - 安裝與遊戲操作說明
- **[疑難排解](docs/TROUBLESHOOTING.md)** - Windows 編碼、MIDI 問題等

### 開發文檔
- [產品需求文件 (PRD)](docs/PRD.md) - 遊戲設計與功能規劃
- [技術規格 (spec)](docs/spec.md) - 技術架構與實作細節
- [AI 開發指引 (CLAUDE)](docs/CLAUDE.md) - AI 協作開發說明

## 開發者

本專案使用 Claude AI 協助開發，採用 uv 作為 Python 套件管理工具。

---

**Enjoy the Rhythm!** 🎵

如有任何問題或建議，歡迎提出 Issue！
