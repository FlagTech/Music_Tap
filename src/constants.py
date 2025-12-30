"""遊戲常數定義"""
import pygame

# 視窗設定
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60

# 遊戲邏輯參數
FLIGHT_TIME = 2.0  # 音符飛行時間（秒）
JUDGMENT_Y = 570  # 判定線 Y 座標 (720 - 150)
MIN_NOTE_INTERVAL = 0.5  # 最小音符間隔（秒）
MAX_SIMULTANEOUS = 4  # 最大同時按鍵數
MUSIC_OFFSET = 0.15  # 音樂延遲補償（秒），正值表示音符延後出現

# 判定窗口
PERFECT_WINDOW = 0.075  # ±75ms
GOOD_WINDOW = 0.150  # ±150ms

# 難度參數配置（影響音符過濾）
DIFFICULTY_SETTINGS = {
    'EASY': {
        'min_note_interval': 0.8,      # 最小音符間隔（秒）- 更寬鬆
        'max_simultaneous': 2,         # 最大同時按鍵數 - 減少
        'flight_time': 2.5,            # 飛行時間（秒）- 更慢
        'perfect_window': 0.100,       # ±100ms - 更寬容
        'good_window': 0.200,          # ±200ms
        'display_name': '簡單'
    },
    'NORMAL': {
        'min_note_interval': 0.5,
        'max_simultaneous': 4,
        'flight_time': 2.0,
        'perfect_window': 0.075,       # ±75ms
        'good_window': 0.150,          # ±150ms
        'display_name': '普通'
    },
    'HARD': {
        'min_note_interval': 0.3,      # 更密集
        'max_simultaneous': 6,         # 更多同時按鍵
        'flight_time': 1.5,            # 更快
        'perfect_window': 0.050,       # ±50ms - 更嚴格
        'good_window': 0.100,          # ±100ms
        'display_name': '困難'
    }
}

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
    pygame.K_a: 0,
    pygame.K_s: 1,
    pygame.K_d: 2,
    pygame.K_f: 3,
    pygame.K_h: 4,
    pygame.K_j: 5,
    pygame.K_k: 6,
    pygame.K_l: 7
}

LANE_KEYS = ['A', 'S', 'D', 'F', 'H', 'J', 'K', 'L']

# 顏色配置
COLOR_BACKGROUND = (20, 30, 60)  # 深藍色
COLOR_WHITE = (255, 255, 255)
COLOR_CYAN = (166, 255, 255)  # 青色 #A6FFFF
COLOR_CYAN_BRIGHT = (200, 255, 255)  # 亮青色
COLOR_JUDGMENT_LINE = (200, 200, 220)
COLOR_NOTE = (166, 255, 255)  # 青色音符

# 粒子特效顏色
PARTICLE_COLORS = {
    'PERFECT': (166, 255, 255),  # 青色
    'GOOD': (100, 200, 255),  # 淺藍色
    'MISS': (255, 100, 100)  # 淡紅色
}

# 判定文字顏色
COLOR_JUDGMENT_PERFECT = (255, 215, 0)   # 黃色
COLOR_JUDGMENT_GOOD = (0, 150, 255)      # 藍色
COLOR_JUDGMENT_MISS = (255, 50, 50)      # 紅色

# 粒子參數
PARTICLE_COUNT = 30  # 每次發射數量（增加）
PARTICLE_LIFETIME = 0.5  # 存活時間（秒，延長）
PARTICLE_SPEED_MIN = 80  # 最小速度（像素/秒，增加）
PARTICLE_SPEED_MAX = 200  # 最大速度（像素/秒，增加）
PARTICLE_SIZE_MIN = 4  # 最小大小（像素，增加）
PARTICLE_SIZE_MAX = 10  # 最大大小（像素，增加）

# 字型設定
FONT_NAME = 'Microsoft JhengHei UI'
FONT_SIZE_LARGE = 48
FONT_SIZE_MEDIUM = 32
FONT_SIZE_SMALL = 24
FONT_SIZE_TINY = 20

# 音符渲染（更扁平的設計）
BASE_NOTE_WIDTH = 100  # 增加寬度
BASE_NOTE_HEIGHT = 20  # 減少高度，更扁平
NOTE_BORDER_RADIUS = 6  # 更小的圓角

# 軌道配置
LANE_SPACING = 100  # 軌道間距
CENTER_X = SCREEN_WIDTH // 2  # 畫面中心 X 座標

# 3D 透視參數
SCALE_MIN = 0.3  # 最小縮放比例（遠處）
SCALE_MAX = 1.0  # 最大縮放比例（近處）

# 軌道視覺化
LANE_LINE_COLOR = (100, 110, 140)  # 軌道邊線顏色（深灰藍）
LANE_LINE_WIDTH = 2  # 軌道邊線寬度
LANE_HIT_FLASH_DURATION = 0.2  # 按鍵閃光持續時間（秒）
LANE_HIT_FLASH_COLOR = (166, 255, 255)  # 按鍵閃光顏色（青色）

# 3D 透視軌道邊框
PERSPECTIVE_TOP_WIDTH = 300  # 頂部軌道寬度
PERSPECTIVE_BOTTOM_WIDTH = 800  # 底部軌道寬度
BORDER_COLOR = (166, 255, 255)  # 青色邊框
BORDER_GLOW_COLOR = (200, 255, 255)  # 邊框發光色
BORDER_WIDTH = 4  # 邊框線寬

# 判定區按鍵區塊
KEY_BLOCK_HEIGHT = 60  # 按鍵區塊高度
KEY_BLOCK_Y = JUDGMENT_Y + 10  # 按鍵區塊 Y 位置
KEY_BLOCK_NORMAL_COLOR = (80, 85, 100)  # 按鍵區塊正常顏色
KEY_BLOCK_PRESSED_COLOR = (200, 255, 255)  # 按鍵區塊按下顏色（亮青色）
KEY_BLOCK_BORDER_COLOR = (166, 255, 255)  # 按鍵區塊邊框顏色（青色）

# 選單 UI 配置
MENU_SONG_LIST_Y_START = 200      # 歌曲列表起始 Y 座標
MENU_SONG_ITEM_HEIGHT = 50        # 每個歌曲項目高度
MENU_VISIBLE_SONGS = 8            # 可見歌曲數量（可滾動）
MENU_DIFFICULTY_X = 900           # 難度選擇區域 X 座標

