# Music Tap - Claude AI 開發指引

> 本文件專門提供給 AI Agent (Claude) 使用，包含開發環境設定、技術架構、程式碼規範與關鍵注意事項。

---

## 1. 專案初始化

### 1.1 環境設定流程

#### 步驟 1：初始化 Python 專案
```bash
# 用途：使用 uv 初始化專案，指定 Python 3.13
uv init --python 3.13
```

#### 步驟 2：安裝核心套件
```bash
# 用途：安裝遊戲開發框架 pygame
uv add pygame

# 用途：安裝 MIDI 解析套件 pretty-midi
uv add pretty-midi

# 用途：安裝數值運算套件（pretty-midi 依賴）
uv add numpy
```

#### 步驟 3：執行程式
```bash
# 用途：使用 uv 執行主程式
uv run main.py
```

### 1.2 專案結構建議

```
Music Tap/
├── main.py                 # 主程式進入點
├── pyproject.toml          # uv 專案配置
├── .python-version         # Python 版本鎖定
├── midi/                   # MIDI 音樂檔案目錄
│   ├── 400-VIVA.MID
│   └── ...
├── ref.png                 # 參考圖
├── assets/                 # 遊戲資源（可選）
│   └── fonts/              # 字型檔案（如需）
├── src/                    # 原始碼模組
│   ├── __init__.py
│   ├── game.py             # 遊戲主邏輯
│   ├── midi_parser.py      # MIDI 解析器
│   ├── note.py             # 音符物件
│   ├── renderer.py         # 渲染引擎
│   ├── input_handler.py    # 輸入處理
│   ├── score_manager.py    # 計分管理
│   └── particle.py         # 粒子特效系統
├── PRD.md                  # 產品需求文件
├── CLAUDE.md               # 本文件
└── spec.md                 # 技術規格文件
```

---

## 2. Windows 環境關鍵注意事項

### 2.1 編碼問題（重要！）

**問題描述**：
- Windows 繁體中文版預設使用 Big5 (CP950) 編碼
- Python 直接輸出繁體中文可能導致亂碼或 UnicodeEncodeError

**解決方案**：

#### 方案 A：設定環境變數（推薦）
```bash
# 用途：設定 Python 使用 UTF-8 編碼輸出
$env:PYTHONIOENCODING="utf-8"
```

#### 方案 B：程式碼內處理
```python
# 在程式最開頭加入
import sys
import os

# 確保標準輸出使用 UTF-8
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
```

#### 方案 C：檔案讀寫時指定編碼
```python
# 讀取檔案
with open('file.txt', 'r', encoding='utf-8') as f:
    content = f.read()

# 寫入檔案
with open('file.txt', 'w', encoding='utf-8') as f:
    f.write(content)
```

### 2.2 字型處理

**繁體中文字型**：Microsoft JhengHei UI

```python
import pygame

# Windows 系統字型路徑
FONT_PATH = "C:\\Windows\\Fonts\\msjh.ttc"  # Microsoft JhengHei

# 或使用 pygame 的系統字型載入
font = pygame.font.SysFont('Microsoft JhengHei UI', 32)

# 渲染繁體中文
text_surface = font.render('遊戲開始', True, (255, 255, 255))
```

**注意事項**：
- 確保字型檔案存在
- 如果 SysFont 找不到字型，使用完整路徑載入
- 測試所有繁體中文文字是否正常顯示

### 2.3 檔案路徑處理

```python
import os
from pathlib import Path

# 使用 pathlib 處理跨平台路徑
MIDI_DIR = Path(__file__).parent / "midi"

# 取得所有 MIDI 檔案
midi_files = sorted(MIDI_DIR.glob("*.mid")) + sorted(MIDI_DIR.glob("*.MID"))
```

---

## 3. 核心技術架構

### 3.1 MIDI 解析（pretty-midi）

#### 基本使用
```python
import pretty_midi

def parse_midi(midi_path):
    """解析 MIDI 檔案，提取音符資訊"""
    try:
        midi_data = pretty_midi.PrettyMIDI(str(midi_path))
        notes = []
        
        # 遍歷所有樂器軌道
        for instrument in midi_data.instruments:
            # 跳過鼓組軌道（可選）
            if instrument.is_drum:
                continue
            
            # 提取音符
            for note in instrument.notes:
                notes.append({
                    'pitch': note.pitch,           # MIDI 音高 (0-127)
                    'start': note.start,           # 開始時間（秒）
                    'end': note.end,               # 結束時間（秒）
                    'velocity': note.velocity      # 音量 (0-127)
                })
        
        return notes, midi_data.get_end_time()
    
    except Exception as e:
        print(f"MIDI 解析失敗：{e}")
        return None, None
```

#### 音符映射邏輯
```python
def map_note_to_key(pitch):
    """將 MIDI 音高映射到遊戲按鍵"""
    key_map = ['A', 'S', 'D', 'F', 'H', 'J', 'K', 'L']
    return key_map[pitch % 8]
```

#### 音符密度控制
```python
def filter_notes_by_density(notes, min_interval=0.5):
    """過濾過於密集的音符，確保最小間隔"""
    filtered = []
    last_time = -min_interval
    
    for note in sorted(notes, key=lambda n: n['start']):
        if note['start'] - last_time >= min_interval:
            filtered.append(note)
            last_time = note['start']
    
    return filtered
```

#### 同時按鍵限制
```python
def limit_simultaneous_notes(notes, max_keys=4):
    """限制同一時間最多 4 個音符"""
    from collections import defaultdict
    
    # 按時間分組（容許 50ms 誤差）
    time_groups = defaultdict(list)
    for note in notes:
        time_key = round(note['start'] * 20)  # 50ms precision
        time_groups[time_key].append(note)
    
    filtered = []
    for time_key, group in time_groups.items():
        if len(group) <= max_keys:
            filtered.extend(group)
        else:
            # 選擇音量最大的 4 個
            sorted_by_velocity = sorted(group, key=lambda n: n['velocity'], reverse=True)
            filtered.extend(sorted_by_velocity[:max_keys])
    
    return filtered
```

### 3.2 MIDI 播放（pygame.mixer）

```python
import pygame.mixer as mixer

class MIDIPlayer:
    def __init__(self):
        mixer.init(frequency=44100)
        mixer.music.set_volume(0.7)
    
    def load_and_play(self, midi_path):
        """載入並播放 MIDI 檔案"""
        try:
            mixer.music.load(str(midi_path))
            mixer.music.play()
            return True
        except Exception as e:
            print(f"MIDI 播放失敗：{e}")
            return False
    
    def stop(self):
        mixer.music.stop()
    
    def get_pos(self):
        """取得播放位置（毫秒）"""
        return mixer.music.get_pos() / 1000.0
    
    def is_playing(self):
        return mixer.music.get_busy()
```

**注意**：
- `get_pos()` 可能有輕微延遲，目前暫不實作補償
- 若未來需要精確同步，可新增 `offset` 參數調整

### 3.3 3D 透視效果實現

#### 音符位置計算
```python
class Note3D:
    def __init__(self, pitch, spawn_time, lane):
        self.pitch = pitch
        self.spawn_time = spawn_time
        self.lane = lane  # 0-7 對應 ASDFHJKL
        self.flight_time = 2.0  # 飛行時間 2 秒
        self.judgment_y = 720 - 150  # 判定線 Y 座標
        
    def get_position(self, current_time):
        """計算音符當前位置"""
        elapsed = current_time - self.spawn_time
        progress = elapsed / self.flight_time  # 0.0 到 1.0
        
        if progress < 0 or progress > 1:
            return None  # 音符不在可見範圍
        
        # Y 軸：從頂部（0）到判定線
        y = progress * self.judgment_y
        
        # X 軸：根據軌道計算（8 個軌道均勻分布）
        screen_width = 1280
        lane_width = screen_width / 10  # 留邊距
        start_x = screen_width / 2 - (lane_width * 4)
        x = start_x + self.lane * lane_width
        
        # 透視縮放：遠小近大
        scale = 0.3 + 0.7 * progress  # 0.3 到 1.0
        
        return (x, y, scale)
    
    def get_size(self, scale):
        """根據縮放計算音符大小"""
        base_width = 80
        base_height = 30
        return (base_width * scale, base_height * scale)
```

#### 渲染順序
```python
def render_notes(screen, notes, current_time):
    """渲染所有音符（由遠到近）"""
    visible_notes = []
    
    for note in notes:
        pos = note.get_position(current_time)
        if pos:
            visible_notes.append((note, pos))
    
    # 按距離排序（遠的先畫）
    visible_notes.sort(key=lambda x: x[1][2])  # 按 scale 排序
    
    for note, (x, y, scale) in visible_notes:
        width, height = note.get_size(scale)
        
        # 繪製金黃色圓角矩形
        color = (255, 215, 0)  # 金色
        rect = pygame.Rect(x - width/2, y - height/2, width, height)
        pygame.draw.rect(screen, color, rect, border_radius=int(height * 0.3))
```

### 3.4 判定系統

```python
class JudgmentSystem:
    PERFECT_WINDOW = 0.075  # ±75ms
    GOOD_WINDOW = 0.150     # ±150ms
    
    def __init__(self):
        self.combo = 0
        self.stats = {'perfect': 0, 'good': 0, 'miss': 0}
    
    def judge(self, note_time, press_time):
        """判定按鍵時機"""
        diff = abs(note_time - press_time)
        
        if diff <= self.PERFECT_WINDOW:
            self.combo += 1
            self.stats['perfect'] += 1
            return 'PERFECT', 300
        elif diff <= self.GOOD_WINDOW:
            self.combo += 1
            self.stats['good'] += 1
            return 'GOOD', 100
        else:
            self.combo = 0
            self.stats['miss'] += 1
            return 'MISS', 0
    
    def get_combo_multiplier(self):
        """取得 Combo 倍率"""
        if self.combo >= 51:
            return 2.0
        elif self.combo >= 31:
            return 1.5
        elif self.combo >= 11:
            return 1.2
        else:
            return 1.0
    
    def calculate_score(self, base_score):
        """計算加成後分數"""
        return int(base_score * self.get_combo_multiplier())
```

### 3.5 粒子特效系統

```python
import random
import math

class Particle:
    def __init__(self, x, y, color, lifetime=0.2):
        self.x = x
        self.y = y
        self.color = color
        self.lifetime = lifetime
        self.age = 0
        
        # 隨機方向與速度
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(50, 150)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        
        self.size = random.uniform(3, 8)
    
    def update(self, dt):
        """更新粒子狀態"""
        self.age += dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += 200 * dt  # 重力
        return self.age < self.lifetime
    
    def render(self, screen):
        """渲染粒子"""
        alpha = 1 - (self.age / self.lifetime)
        color = tuple(int(c * alpha) for c in self.color)
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), int(self.size))

class ParticleSystem:
    JUDGMENT_COLORS = {
        'PERFECT': (255, 215, 0),   # 金色
        'GOOD': (0, 150, 255),       # 藍色
        'MISS': (255, 50, 50)        # 紅色
    }
    
    def __init__(self):
        self.particles = []
    
    def emit(self, x, y, judgment_type, count=20):
        """發射粒子"""
        color = self.JUDGMENT_COLORS.get(judgment_type, (255, 255, 255))
        for _ in range(count):
            self.particles.append(Particle(x, y, color))
    
    def update(self, dt):
        """更新所有粒子"""
        self.particles = [p for p in self.particles if p.update(dt)]
    
    def render(self, screen):
        """渲染所有粒子"""
        for particle in self.particles:
            particle.render(screen)
```

### 3.6 遊戲狀態機

```python
from enum import Enum

class GameState(Enum):
    WAITING = 1      # 等待按 Enter
    PLAYING = 2      # 遊戲進行中
    RESULT = 3       # 結算畫面

class Game:
    def __init__(self):
        self.state = GameState.WAITING
        self.current_song_index = 0
        self.songs = self.load_songs()
        
    def update(self):
        if self.state == GameState.WAITING:
            self.update_waiting()
        elif self.state == GameState.PLAYING:
            self.update_playing()
        elif self.state == GameState.RESULT:
            self.update_result()
    
    def handle_input(self, event):
        if self.state == GameState.WAITING:
            if event.key == pygame.K_RETURN:
                self.start_game()
            elif event.key == pygame.K_r:
                self.next_song()
        elif self.state == GameState.PLAYING:
            if event.key == pygame.K_ESCAPE:
                self.quit_game()
            elif event.key == pygame.K_r:
                self.next_song()
            else:
                self.handle_note_input(event)
        elif self.state == GameState.RESULT:
            if event.key == pygame.K_RETURN:
                self.next_song()
```

---

## 4. 程式碼風格規範

### 4.1 PEP 8 關鍵要求

- **縮排**：4 個空格（不使用 Tab）
- **行寬**：最多 79 字元（文件註解最多 72）
- **命名規則**：
  - 類別：`PascalCase`
  - 函式/變數：`snake_case`
  - 常數：`UPPER_CASE`
- **空行**：
  - 類別與函式之間：2 行
  - 方法之間：1 行
- **Import 順序**：
  1. 標準庫
  2. 第三方套件
  3. 本地模組

### 4.2 註解規範

```python
def calculate_score(base_score: int, combo: int) -> int:
    """
    計算加成後的分數。
    
    Args:
        base_score: 基礎分數（Perfect=300, Good=100）
        combo: 當前連擊數
    
    Returns:
        加成後的最終分數
    """
    multiplier = get_combo_multiplier(combo)
    return int(base_score * multiplier)
```

### 4.3 型別提示（建議使用）

```python
from typing import List, Dict, Optional, Tuple

def parse_midi(midi_path: str) -> Tuple[Optional[List[Dict]], Optional[float]]:
    ...
```

---

## 5. 常見問題與除錯

### 5.1 MIDI 播放問題

**問題**：pygame.mixer 無法播放 MIDI
```python
# 解決方案：確保 mixer 正確初始化
pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
```

### 5.2 繁體中文亂碼

**檢查清單**：
- [ ] 程式碼檔案本身是 UTF-8 編碼
- [ ] `sys.stdout.reconfigure(encoding='utf-8')`
- [ ] 字型支援繁體中文
- [ ] `font.render()` 使用 Unicode 字串

### 5.3 效能問題

**優化建議**：
- 使用 `pygame.sprite.Group` 管理大量物件
- 粒子數量控制在合理範圍（< 500）
- 避免每幀重新載入資源
- 使用 `pygame.Surface.convert()` 加速渲染

### 5.4 時間同步問題

**注意事項**：
- `pygame.time.get_ticks()` 返回毫秒
- `mixer.music.get_pos()` 可能不準確
- 使用 `time.time()` 作為基準時間
- 預留未來實作 offset 補償的空間

---

## 6. 開發檢查清單

### 6.1 功能開發
- [ ] MIDI 解析與播放
- [ ] 音符生成邏輯（映射、過濾、限制）
- [ ] 3D 透視渲染
- [ ] 判定系統（Perfect/Good/Miss）
- [ ] Combo 與計分
- [ ] 粒子特效
- [ ] UI 元素（分數、進度條、歌名等）
- [ ] 結算畫面
- [ ] 輸入處理（Enter/R/Esc/ASDFHJKL）
- [ ] 歌曲輪播與循環

### 6.2 測試項目
- [ ] 所有 MIDI 檔案能正常載入
- [ ] 繁體中文顯示正確
- [ ] 判定時間精確度測試
- [ ] 邊界條件（無音符、超密集音符等）
- [ ] 長時間運行穩定性
- [ ] 記憶體使用監控

### 6.3 程式碼品質
- [ ] 符合 PEP 8 規範
- [ ] 適當的註解與文件字串
- [ ] 錯誤處理完整
- [ ] 無硬編碼魔術數字（使用常數）
- [ ] 模組化設計

---

## 7. 執行指令參考

### 7.1 開發階段
```bash
# 初始化專案（首次）
uv init --python 3.13

# 安裝套件
uv add pygame pretty-midi numpy

# 執行主程式
uv run main.py

# 檢查程式碼風格（可選）
uv add --dev flake8
uv run flake8 src/
```

### 7.2 環境管理
```bash
# 查看已安裝套件
uv pip list

# 更新套件
uv sync

# 清理快取
uv cache clean
```

---

## 8. 除錯技巧

### 8.1 顯示除錯資訊
```python
# 開發時可啟用 FPS 顯示
clock = pygame.time.Clock()
fps = clock.get_fps()
debug_text = font.render(f'FPS: {fps:.1f}', True, (255, 255, 255))
screen.blit(debug_text, (10, 10))
```

### 8.2 音符時間除錯
```python
# 顯示音符時間差
for note in active_notes:
    time_diff = note.target_time - current_time
    print(f"音符 {note.lane} 還有 {time_diff:.3f} 秒到達")
```

### 8.3 判定視覺化
```python
# 在判定線周圍繪製判定範圍
perfect_range = int(75 * pixels_per_second)
good_range = int(150 * pixels_per_second)

pygame.draw.rect(screen, (0, 255, 0, 50), 
                 (0, judgment_y - perfect_range, screen_width, perfect_range * 2))
pygame.draw.rect(screen, (255, 255, 0, 50), 
                 (0, judgment_y - good_range, screen_width, good_range * 2))
```

---

## 9. 結語

遵循本文件的指引，應能順利開發出符合需求的 Music Tap 遊戲。開發過程中如遇到問題：

1. 先檢查 Windows 編碼設定
2. 確認 MIDI 檔案格式正確
3. 查看 pygame 官方文件
4. 使用除錯輸出追蹤問題

記得保持程式碼整潔、模組化，方便未來擴充功能！

---

**文件版本**：1.0  
**最後更新**：2025-12-08

