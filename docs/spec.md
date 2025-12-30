# Music Tap - 技術規格文件 (Technical Specification)

## 1. 系統架構

### 1.1 整體架構圖

```
┌─────────────────────────────────────────────┐
│              Main Game Loop                 │
│  (main.py - 60 FPS, 1280x720)              │
└──────────────┬──────────────────────────────┘
               │
    ┌──────────┼──────────┐
    │          │          │
┌───▼────┐ ┌──▼─────┐ ┌─▼────────┐
│ MIDI   │ │ Input  │ │ Renderer │
│ System │ │Handler │ │  Engine  │
└───┬────┘ └──┬─────┘ └─┬────────┘
    │         │          │
┌───▼────┐ ┌──▼─────┐ ┌─▼────────┐
│Parser  │ │Judgment│ │Particle  │
│(pretty)│ │System  │ │System    │
└────────┘ └────────┘ └──────────┘
```

### 1.2 核心模組

| 模組 | 檔案 | 職責 |
|------|------|------|
| 遊戲主迴圈 | `main.py` | 初始化、主循環、狀態管理 |
| MIDI 解析 | `midi_parser.py` | 解析 MIDI、生成音符資料 |
| MIDI 播放 | `midi_player.py` | 播放音樂、時間同步 |
| 音符管理 | `note.py` | 音符物件、3D 位置計算 |
| 輸入處理 | `input_handler.py` | 鍵盤輸入、按鍵映射 |
| 判定系統 | `judgment.py` | 判定邏輯、Combo、計分 |
| 渲染引擎 | `renderer.py` | 畫面繪製、UI 顯示 |
| 粒子特效 | `particle.py` | 特效生成與更新 |
| 遊戲狀態 | `game_state.py` | 狀態機、流程控制 |

---

## 2. 資料結構

### 2.1 音符資料結構

```python
class Note:
    """音符物件"""
    pitch: int              # MIDI 音高 (0-127)
    spawn_time: float       # 生成時間（秒）
    target_time: float      # 到達判定線時間（秒）
    lane: int               # 軌道編號 (0-7)
    velocity: int           # 音量 (0-127)
    is_judged: bool         # 是否已判定
```

### 2.2 判定結果

```python
class JudgmentResult:
    """判定結果"""
    type: str               # 'PERFECT' / 'GOOD' / 'MISS'
    score: int              # 基礎分數
    time_diff: float        # 時間差（秒）
    position: tuple         # 特效位置 (x, y)
```

### 2.3 遊戲統計

```python
class GameStats:
    """遊戲統計資料"""
    total_score: int        # 總分
    combo: int              # 當前連擊
    max_combo: int          # 最高連擊
    perfect_count: int      # Perfect 數量
    good_count: int         # Good 數量
    miss_count: int         # Miss 數量
    accuracy: float         # 準確度 (0-100)
```

### 2.4 歌曲資訊

```python
class SongInfo:
    """歌曲資訊"""
    file_path: Path         # 檔案路徑
    title: str              # 歌曲名稱
    duration: float         # 總時長（秒）
    notes: List[Note]       # 音符列表
    total_notes: int        # 總音符數
```

---

## 3. 核心演算法

### 3.1 音符映射演算法

```python
def map_pitch_to_lane(pitch: int) -> int:
    """
    將 MIDI 音高映射到軌道
    
    規則：pitch % 8 = lane
    0 → A, 1 → S, 2 → D, 3 → F
    4 → H, 5 → J, 6 → K, 7 → L
    """
    return pitch % 8
```

### 3.2 音符過濾演算法

```python
def filter_notes(raw_notes: List[Dict]) -> List[Note]:
    """
    過濾音符：
    1. 按時間排序
    2. 確保最小間隔 0.5 秒
    3. 同時最多 4 個按鍵
    """
    # 步驟 1: 時間分組（50ms 容差）
    time_groups = group_by_time(raw_notes, tolerance=0.05)
    
    # 步驟 2: 限制同時按鍵數
    filtered = []
    for group in time_groups:
        if len(group) > 4:
            # 選擇音量最大的 4 個
            group = sorted(group, key=lambda n: n['velocity'], reverse=True)[:4]
        filtered.extend(group)
    
    # 步驟 3: 確保最小間隔
    result = []
    last_time = -0.5
    for note in sorted(filtered, key=lambda n: n['start']):
        if note['start'] - last_time >= 0.5:
            result.append(Note(note))
            last_time = note['start']
    
    return result
```

### 3.3 3D 透視位置計算

```python
def calculate_note_position(note: Note, current_time: float) -> Optional[Tuple]:
    """
    計算音符 3D 位置
    
    參數：
    - note: 音符物件
    - current_time: 當前時間（秒）
    
    返回：(x, y, scale) 或 None
    """
    FLIGHT_TIME = 2.0
    JUDGMENT_Y = 720 - 150  # 570
    
    # 計算進度 (0.0 到 1.0)
    elapsed = current_time - note.spawn_time
    progress = elapsed / FLIGHT_TIME
    
    if not (0 <= progress <= 1):
        return None  # 不在可見範圍
    
    # Y 軸：線性插值
    y = progress * JUDGMENT_Y
    
    # X 軸：根據軌道計算
    lane_spacing = 100
    center_x = 640
    offset = (note.lane - 3.5) * lane_spacing
    x = center_x + offset
    
    # 透視縮放：0.3 到 1.0
    scale = 0.3 + 0.7 * progress
    
    return (x, y, scale)
```

### 3.4 判定演算法

```python
def judge_input(note: Note, press_time: float) -> JudgmentResult:
    """
    判定按鍵時機
    
    Perfect: ±75ms (300 分)
    Good: ±150ms (100 分)
    Miss: 其他 (0 分)
    """
    time_diff = abs(note.target_time - press_time)
    
    if time_diff <= 0.075:
        return JudgmentResult('PERFECT', 300, time_diff, note.position)
    elif time_diff <= 0.150:
        return JudgmentResult('GOOD', 100, time_diff, note.position)
    else:
        return JudgmentResult('MISS', 0, time_diff, note.position)
```

### 3.5 Combo 倍率計算

```python
def get_combo_multiplier(combo: int) -> float:
    """計算 Combo 倍率"""
    if combo >= 51:
        return 2.0
    elif combo >= 31:
        return 1.5
    elif combo >= 11:
        return 1.2
    else:
        return 1.0

def calculate_final_score(base_score: int, combo: int) -> int:
    """計算最終得分"""
    multiplier = get_combo_multiplier(combo)
    return int(base_score * multiplier)
```

---

## 4. 渲染規格

### 4.1 畫面配置（1280x720）

```
Y=0   ┌────────────────────────────────┐
      │ 歌名: XXX       進度: ███ 60% │ 50px
Y=50  ├────────────────────────────────┤
      │ 分數: 12345   Combo: 25x      │ 50px
Y=100 ├────────────────────────────────┤
      │                                │
      │         音符飛行區域            │
      │     (3D 透視效果)               │
      │                                │
Y=570 │     ════════判定線════════      │ 150px
      │       Perfect / Good / Miss    │
Y=720 └────────────────────────────────┘
```

### 4.2 音符渲染

```python
# 尺寸
BASE_WIDTH = 80
BASE_HEIGHT = 30
BORDER_RADIUS = 10

# 顏色
NOTE_COLOR = (255, 215, 0)  # 金黃色

# 繪製
def render_note(screen, x, y, scale):
    w = BASE_WIDTH * scale
    h = BASE_HEIGHT * scale
    rect = pygame.Rect(x - w/2, y - h/2, w, h)
    pygame.draw.rect(screen, NOTE_COLOR, rect, 
                     border_radius=int(h * 0.3))
```

### 4.3 UI 元素

| 元素 | 位置 | 字型大小 | 顏色 |
|------|------|----------|------|
| 歌名 | (20, 20) | 28px | 白色 |
| 分數 | (20, 60) | 32px | 金色 |
| Combo | (20, 100) | 24px | 黃色 |
| 進度條 | (1000, 30) | - | 白框/金條 |
| 判定文字 | (640, 650) | 48px | 依等級 |

### 4.4 粒子特效

```python
# 顏色配置
PARTICLE_COLORS = {
    'PERFECT': (255, 215, 0),   # 金色
    'GOOD': (0, 150, 255),       # 藍色
    'MISS': (255, 50, 50)        # 紅色
}

# 參數
PARTICLE_COUNT = 20         # 每次發射數量
PARTICLE_LIFETIME = 0.2     # 存活時間
PARTICLE_SPEED = 50-150     # 速度範圍（像素/秒）
PARTICLE_SIZE = 3-8         # 大小範圍（像素）
```

---

## 5. 常數定義

```python
# 視窗設定
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60

# 遊戲邏輯
FLIGHT_TIME = 2.0           # 音符飛行時間（秒）
JUDGMENT_Y = 570            # 判定線 Y 座標
MIN_NOTE_INTERVAL = 0.5     # 最小音符間隔（秒）
MAX_SIMULTANEOUS = 4        # 最大同時按鍵數

# 判定窗口
PERFECT_WINDOW = 0.075      # ±75ms
GOOD_WINDOW = 0.150         # ±150ms

# 計分
SCORE_PERFECT = 300
SCORE_GOOD = 100
SCORE_MISS = 0

# Combo 倍率
COMBO_TIERS = [
    (51, 2.0),
    (31, 1.5),
    (11, 1.2),
    (0, 1.0)
]

# 按鍵映射
KEY_MAP = {
    pygame.K_a: 0, pygame.K_s: 1, pygame.K_d: 2, pygame.K_f: 3,
    pygame.K_h: 4, pygame.K_j: 5, pygame.K_k: 6, pygame.K_l: 7
}

LANE_KEYS = ['A', 'S', 'D', 'F', 'H', 'J', 'K', 'L']

# 顏色
COLOR_BACKGROUND = (20, 30, 60)     # 深藍色
COLOR_WHITE = (255, 255, 255)
COLOR_GOLD = (255, 215, 0)
COLOR_JUDGMENT_LINE = (200, 200, 220)

# 字型
FONT_NAME = 'Microsoft JhengHei UI'
FONT_SIZE_LARGE = 48
FONT_SIZE_MEDIUM = 32
FONT_SIZE_SMALL = 24
```

---

## 6. 狀態機流程

```python
from enum import Enum, auto

class GameState(Enum):
    WAITING = auto()    # 等待開始
    PLAYING = auto()    # 遊戲中
    RESULT = auto()     # 結算畫面

# 狀態轉換
WAITING --[Enter]--> PLAYING
WAITING --[R]------> WAITING (下一首)
PLAYING --[Esc]----> EXIT
PLAYING --[R]------> WAITING (下一首)
PLAYING --[歌曲結束]--> RESULT
RESULT --[Enter]---> WAITING (下一首)
```

---

## 7. 檔案 I/O 規格

### 7.1 MIDI 檔案讀取

```python
# 路徑
MIDI_DIR = Path("midi")

# 載入順序：按檔名排序
midi_files = sorted(MIDI_DIR.glob("*.mid")) + \
             sorted(MIDI_DIR.glob("*.MID"))

# 解析
import pretty_midi
midi_data = pretty_midi.PrettyMIDI(str(midi_file))
```

### 7.2 錯誤處理

```python
try:
    song = parse_midi(midi_path)
except Exception as e:
    print(f"[ERROR] 跳過 {midi_path.name}: {e}")
    next_song()  # 自動載入下一首
```

---

## 8. 效能規格

| 指標 | 目標值 |
|------|--------|
| 幀率 | 60 FPS（穩定） |
| 記憶體 | < 500 MB |
| 啟動時間 | < 5 秒 |
| MIDI 解析 | < 2 秒/檔案 |
| 音符數量 | < 500 個/歌曲 |
| 粒子數量 | < 500 個同時 |

---

## 9. 測試用例

### 9.1 音符映射測試

```python
assert map_pitch_to_lane(60) == 4  # C4 → H
assert map_pitch_to_lane(61) == 5  # C#4 → J
assert map_pitch_to_lane(0) == 0   # C-1 → A
assert map_pitch_to_lane(127) == 7 # G9 → L
```

### 9.2 判定測試

```python
# Perfect 邊界
assert judge(0.0, 0.075) == 'PERFECT'
assert judge(0.0, 0.076) == 'GOOD'

# Good 邊界
assert judge(0.0, 0.150) == 'GOOD'
assert judge(0.0, 0.151) == 'MISS'
```

### 9.3 Combo 倍率測試

```python
assert get_multiplier(10) == 1.0
assert get_multiplier(11) == 1.2
assert get_multiplier(31) == 1.5
assert get_multiplier(51) == 2.0
```

---

## 10. 未來擴充介面

保留以下擴充點：

1. **難度系統**：`difficulty: Enum` 參數
2. **延遲補償**：`offset: float` 全域設定
3. **成績儲存**：`save_score(song, stats)` 介面
4. **評價系統**：`calculate_rank(accuracy) -> str`
5. **自訂按鍵**：`KEY_MAP` 可配置

---

**文件版本**：1.0  
**最後更新**：2025-12-08

