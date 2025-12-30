"""渲染引擎與 UI 顯示"""
import pygame
from typing import List, Optional, Dict
from src.note import Note
from src.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, COLOR_BACKGROUND, COLOR_WHITE,
    COLOR_CYAN, COLOR_CYAN_BRIGHT, COLOR_JUDGMENT_LINE, COLOR_NOTE,
    FONT_NAME, FONT_SIZE_LARGE, FONT_SIZE_MEDIUM, FONT_SIZE_SMALL,
    FONT_SIZE_TINY, NOTE_BORDER_RADIUS, JUDGMENT_Y, PARTICLE_COLORS,
    LANE_SPACING, CENTER_X, LANE_KEYS, LANE_LINE_COLOR, LANE_LINE_WIDTH,
    LANE_HIT_FLASH_DURATION, LANE_HIT_FLASH_COLOR,
    PERSPECTIVE_TOP_WIDTH, PERSPECTIVE_BOTTOM_WIDTH, BORDER_COLOR,
    BORDER_GLOW_COLOR, BORDER_WIDTH, KEY_BLOCK_HEIGHT, KEY_BLOCK_Y,
    KEY_BLOCK_NORMAL_COLOR, KEY_BLOCK_PRESSED_COLOR, KEY_BLOCK_BORDER_COLOR,
    COLOR_JUDGMENT_PERFECT, COLOR_JUDGMENT_GOOD, COLOR_JUDGMENT_MISS
)


class Renderer:
    """渲染引擎，負責所有畫面繪製"""

    def __init__(self, screen: pygame.Surface):
        """
        初始化渲染引擎。

        Args:
            screen: pygame 視窗 Surface
        """
        self.screen = screen

        # 載入字型（跨平台支援）
        import os
        import sys
        
        font_loaded = False
        font_paths = []
        
        # 根據平台設定字型路徑
        if sys.platform == 'win32':
            # 純 Windows 環境
            font_paths = [
                r"C:\Windows\Fonts\msjh.ttc",      # Microsoft JhengHei
                r"C:\Windows\Fonts\msjhbd.ttc",    # Microsoft JhengHei Bold
                r"C:\Windows\Fonts\kaiu.ttf",      # 標楷體
            ]
        elif sys.platform == 'darwin':
            # macOS 環境
            font_paths = [
                "/System/Library/Fonts/PingFang.ttc",           # 蘋方（繁中預設）
                "/System/Library/Fonts/STHeiti Medium.ttc",     # 黑體
                "/Library/Fonts/Microsoft/Microsoft JhengHei.ttf",  # Office 字型
            ]
        elif sys.platform == 'linux':
            # Linux 環境（包含 WSL）
            # 先檢查是否為 WSL
            is_wsl = False
            try:
                is_wsl = 'microsoft' in os.uname().release.lower()
            except AttributeError:
                pass
            
            if is_wsl:
                # WSL - 可存取 Windows 字型
                font_paths = [
                    "/mnt/c/Windows/Fonts/msjh.ttc",
                    "/mnt/c/Windows/Fonts/msjhbd.ttc",
                    "/mnt/c/Windows/Fonts/kaiu.ttf",
                ]
            
            # Linux 通用字型路徑
            font_paths.extend([
                "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",  # Noto Sans CJK
                "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
                "/usr/share/fonts/truetype/arphic/uming.ttc",              # 文鼎明體
                "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",          # 文泉驛微米黑
            ])
        
        # 嘗試載入字型檔案
        for font_path in font_paths:
            if os.path.exists(font_path):
                try:
                    self.font_large = pygame.font.Font(font_path, FONT_SIZE_LARGE)
                    self.font_medium = pygame.font.Font(font_path, FONT_SIZE_MEDIUM)
                    self.font_small = pygame.font.Font(font_path, FONT_SIZE_SMALL)
                    self.font_tiny = pygame.font.Font(font_path, FONT_SIZE_TINY)
                    print(f"[資訊] 成功載入字型：{font_path}")
                    font_loaded = True
                    break
                except Exception as e:
                    print(f"[警告] 無法載入字型 {font_path}: {e}")
        
        # 如果字型檔案載入失敗，嘗試使用 SysFont（跨平台）
        if not font_loaded:
            # 根據平台嘗試不同的系統字型名稱
            system_fonts = []
            if sys.platform == 'win32':
                system_fonts = ['Microsoft JhengHei UI', 'Microsoft JhengHei', 'SimHei']
            elif sys.platform == 'darwin':
                system_fonts = ['PingFang TC', 'Heiti TC', 'STHeiti']
            else:  # Linux
                system_fonts = ['Noto Sans CJK TC', 'WenQuanYi Micro Hei', 'AR PL UMing TW']
            
            for font_name in system_fonts:
                try:
                    self.font_large = pygame.font.SysFont(font_name, FONT_SIZE_LARGE, bold=True)
                    self.font_medium = pygame.font.SysFont(font_name, FONT_SIZE_MEDIUM, bold=True)
                    self.font_small = pygame.font.SysFont(font_name, FONT_SIZE_SMALL, bold=True)
                    self.font_tiny = pygame.font.SysFont(font_name, FONT_SIZE_TINY, bold=True)
                    print(f"[資訊] 使用系統字型：{font_name}")
                    font_loaded = True
                    break
                except Exception:
                    continue
        
        # 最後備案：使用預設字型
        if not font_loaded:
            print("[警告] 使用預設字型，可能無法顯示中文")
            self.font_large = pygame.font.Font(None, FONT_SIZE_LARGE)
            self.font_medium = pygame.font.Font(None, FONT_SIZE_MEDIUM)
            self.font_small = pygame.font.Font(None, FONT_SIZE_SMALL)
            self.font_tiny = pygame.font.Font(None, FONT_SIZE_TINY)

        # 判定文字顯示
        self.judgment_text = None
        self.judgment_color = COLOR_WHITE
        self.judgment_timer = 0.0
        
        # 軌道按鍵特效（記錄每個軌道的閃光計時器）
        self.lane_flash_timers: Dict[int, float] = {i: 0.0 for i in range(8)}

    def render_waiting_screen(self, song_name: str, difficulty: str = None):
        """
        渲染等待畫面。

        Args:
            song_name: 歌曲名稱
            difficulty: 難度名稱（可選）
        """
        self.screen.fill(COLOR_BACKGROUND)

        # 歌曲名稱
        text = self.font_medium.render(f"歌曲：{song_name}",
                                        True, COLOR_WHITE)
        rect = text.get_rect(center=(SCREEN_WIDTH // 2, 250))
        self.screen.blit(text, rect)

        # 難度顯示（新增）
        if difficulty:
            diff_text = self.font_small.render(f"難度：{difficulty}",
                                                True, COLOR_CYAN)
            diff_rect = diff_text.get_rect(center=(SCREEN_WIDTH // 2, 300))
            self.screen.blit(diff_text, diff_rect)

        # 提示文字
        text = self.font_small.render("按 Enter 開始遊戲",
                                       True, COLOR_CYAN)
        rect = text.get_rect(center=(SCREEN_WIDTH // 2, 380))
        self.screen.blit(text, rect)

        text = self.font_tiny.render("按 Esc 返回選單",
                                      True, COLOR_WHITE)
        rect = text.get_rect(center=(SCREEN_WIDTH // 2, 430))
        self.screen.blit(text, rect)

    def render_playing_screen(self, notes: List[Note], current_time: float,
                               song_name: str, score: int, combo: int,
                               progress: float):
        """
        渲染遊戲進行畫面。

        Args:
            notes: 音符列表
            current_time: 當前時間
            song_name: 歌曲名稱
            score: 分數
            combo: 連擊數
            progress: 進度 (0-1)
        """
        # 背景
        self.screen.fill(COLOR_BACKGROUND)

        # 軌道邊線
        self._render_lanes()

        # 渲染音符
        self._render_notes(notes, current_time)

        # 判定線
        self._render_judgment_line()
        
        # 按鍵標示（ASDFHJKL）
        self._render_lane_keys()
        
        # 軌道按鍵閃光特效
        self._render_lane_flash()

        # UI 元素
        self._render_ui(song_name, score, combo, progress)

        # 判定文字
        if self.judgment_text and self.judgment_timer > 0:
            self._render_judgment_text()

    def render_result_screen(self, song_name: str, total_score: int,
                             accuracy: float, perfect: int, good: int,
                             miss: int, max_combo: int, difficulty: str = None):
        """
        渲染結算畫面。

        Args:
            song_name: 歌曲名稱
            total_score: 總分
            accuracy: 準確度
            perfect: Perfect 數量
            good: Good 數量
            miss: Miss 數量
            max_combo: 最高連擊
            difficulty: 難度名稱（可選）
        """
        self.screen.fill(COLOR_BACKGROUND)

        y_offset = 80

        # 標題
        text = self.font_large.render("遊戲結束", True, COLOR_CYAN)
        rect = text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
        self.screen.blit(text, rect)
        y_offset += 70

        # 歌曲名稱
        text = self.font_small.render(f"歌曲：{song_name}",
                                       True, COLOR_WHITE)
        rect = text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
        self.screen.blit(text, rect)
        y_offset += 35

        # 難度顯示（新增）
        if difficulty:
            diff_text = self.font_small.render(f"難度：{difficulty}",
                                                True, COLOR_CYAN)
            diff_rect = diff_text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
            self.screen.blit(diff_text, diff_rect)
            y_offset += 50
        else:
            y_offset += 25

        # 總分
        text = self.font_medium.render(f"總分：{total_score}",
                                        True, COLOR_CYAN)
        rect = text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
        self.screen.blit(text, rect)
        y_offset += 50

        # 準確度
        text = self.font_medium.render(f"準確度：{accuracy:.2f}%",
                                        True, COLOR_WHITE)
        rect = text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
        self.screen.blit(text, rect)
        y_offset += 60

        # 統計資料
        text = self.font_small.render(
            f"Perfect: {perfect}  Good: {good}  Miss: {miss}",
            True, COLOR_WHITE
        )
        rect = text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
        self.screen.blit(text, rect)
        y_offset += 40

        # 最高連擊
        text = self.font_small.render(f"最高連擊：{max_combo}",
                                       True, COLOR_CYAN_BRIGHT)
        rect = text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
        self.screen.blit(text, rect)
        y_offset += 80

        # 提示（修改）
        text = self.font_tiny.render("按 Enter 返回選單 | 按 Esc 離開遊戲",
                                      True, COLOR_CYAN)
        rect = text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
        self.screen.blit(text, rect)

    def show_judgment(self, judgment_type: str):
        """
        顯示判定文字。

        Args:
            judgment_type: 判定類型 ('PERFECT' / 'GOOD' / 'MISS')
        """
        self.judgment_text = judgment_type
        
        # 使用判定文字專用顏色
        judgment_colors = {
            'PERFECT': COLOR_JUDGMENT_PERFECT,
            'GOOD': COLOR_JUDGMENT_GOOD,
            'MISS': COLOR_JUDGMENT_MISS
        }
        self.judgment_color = judgment_colors.get(judgment_type, COLOR_WHITE)
        self.judgment_timer = 0.5  # 顯示 0.5 秒

    def update_judgment_timer(self, dt: float):
        """
        更新判定文字計時器。

        Args:
            dt: 時間差（秒）
        """
        if self.judgment_timer > 0:
            self.judgment_timer -= dt
    
    def trigger_lane_flash(self, lane: int):
        """
        觸發軌道閃光特效。

        Args:
            lane: 軌道編號 (0-7)
        """
        if 0 <= lane < 8:
            self.lane_flash_timers[lane] = LANE_HIT_FLASH_DURATION
    
    def update_lane_flash_timers(self, dt: float):
        """
        更新軌道閃光計時器。

        Args:
            dt: 時間差（秒）
        """
        for lane in self.lane_flash_timers:
            if self.lane_flash_timers[lane] > 0:
                self.lane_flash_timers[lane] -= dt

    def _render_notes(self, notes: List[Note], current_time: float):
        """渲染所有音符"""
        # 收集可見音符
        visible_notes = []
        for note in notes:
            pos = note.get_position(current_time)
            if pos:
                visible_notes.append((note, pos))

        # 按 scale 排序（遠的先畫）
        visible_notes.sort(key=lambda x: x[1][2])

        # 繪製音符
        for note, (x, y, scale) in visible_notes:
            width, height = note.get_size(scale)
            
            # 主體矩形
            rect = pygame.Rect(
                x - width / 2,
                y - height / 2,
                width,
                height
            )
            
            # 簡化發光效果（單層，優化效能）
            glow_surface = pygame.Surface((int(width) + 12, int(height) + 12), pygame.SRCALPHA)
            glow_rect = pygame.Rect(6, 6, int(width), int(height))
            pygame.draw.rect(
                glow_surface,
                (*COLOR_CYAN_BRIGHT, 60),
                glow_rect.inflate(6, 6),
                border_radius=NOTE_BORDER_RADIUS + 2
            )
            self.screen.blit(glow_surface, (rect.x - 6, rect.y - 6))
            
            # 繪製主體（填充）
            pygame.draw.rect(
                self.screen,
                COLOR_NOTE,
                rect,
                border_radius=NOTE_BORDER_RADIUS
            )
            
            # 內層邊框（亮色）
            pygame.draw.rect(
                self.screen,
                COLOR_CYAN_BRIGHT,
                rect,
                2,
                border_radius=NOTE_BORDER_RADIUS
            )
            
            # 中心發光線（科技感）
            center_y = rect.centery
            pygame.draw.line(
                self.screen,
                COLOR_CYAN_BRIGHT,
                (rect.left + 5, center_y),
                (rect.right - 5, center_y),
                1
            )

    def _render_judgment_line(self):
        """渲染判定線（帶發光效果）"""
        # 計算判定線位置的軌道邊界
        bottom_left_x = CENTER_X - PERSPECTIVE_BOTTOM_WIDTH / 2
        bottom_right_x = CENTER_X + PERSPECTIVE_BOTTOM_WIDTH / 2
        
        # 繪製發光效果（多層）
        for glow_offset in range(5, 0, -1):
            alpha = int(50 * (glow_offset / 5))
            glow_surface = pygame.Surface((SCREEN_WIDTH, 20), pygame.SRCALPHA)
            pygame.draw.line(
                glow_surface,
                (*BORDER_GLOW_COLOR, alpha),
                (bottom_left_x, 10),
                (bottom_right_x, 10),
                glow_offset * 2
            )
            self.screen.blit(glow_surface, (0, JUDGMENT_Y - 10))
        
        # 繪製主判定線
        pygame.draw.line(
            self.screen,
            BORDER_COLOR,
            (bottom_left_x, JUDGMENT_Y),
            (bottom_right_x, JUDGMENT_Y),
            4
        )

    def _render_ui(self, song_name: str, score: int, combo: int,
                   progress: float):
        """渲染 UI 元素"""
        # 左上角：兩行顯示
        # 第一行：遊戲資訊
        text = self.font_tiny.render("Music Tap",
                                      True, (180, 180, 180))
        self.screen.blit(text, (20, 20))
        
        # 第二行：歌名（較大字體）
        text = self.font_medium.render(song_name,
                                        True, COLOR_WHITE)
        self.screen.blit(text, (20, 50))

        # 右上角：圓形進度條
        self._render_circular_progress(progress)
        
        # 右側中間：大字體分數
        self._render_score_display(score, combo)

    def _render_circular_progress(self, progress: float):
        """渲染圓形進度指示器"""
        import math
        
        # 圓形位置和大小
        circle_x = SCREEN_WIDTH - 100
        circle_y = 100
        outer_radius = 60
        inner_radius = 50
        
        # 繪製外圈背景
        pygame.draw.circle(
            self.screen,
            (60, 60, 70),
            (circle_x, circle_y),
            outer_radius,
            3
        )
        
        # 繪製進度弧線
        if progress > 0:
            # 計算角度（從頂部開始，順時針）
            start_angle = -math.pi / 2
            end_angle = start_angle + (2 * math.pi * progress)
            
            # 繪製進度弧線（用多個小線段模擬）
            num_segments = int(360 * progress)
            if num_segments > 0:
                for i in range(num_segments):
                    angle1 = start_angle + (2 * math.pi * progress * i / num_segments)
                    angle2 = start_angle + (2 * math.pi * progress * (i + 1) / num_segments)
                    
                    x1 = circle_x + outer_radius * math.cos(angle1)
                    y1 = circle_y + outer_radius * math.sin(angle1)
                    x2 = circle_x + outer_radius * math.cos(angle2)
                    y2 = circle_y + outer_radius * math.sin(angle2)
                    
                    pygame.draw.line(
                        self.screen,
                        COLOR_CYAN,
                        (x1, y1),
                        (x2, y2),
                        4
                    )
        
        # 繪製內圈背景
        pygame.draw.circle(
            self.screen,
            COLOR_BACKGROUND,
            (circle_x, circle_y),
            inner_radius
        )
        
        # 繪製百分比文字
        percentage_text = f"{int(progress * 100)}%"
        text = self.font_small.render(percentage_text, True, COLOR_WHITE)
        rect = text.get_rect(center=(circle_x, circle_y))
        self.screen.blit(text, rect)
    
    def _render_score_display(self, score: int, combo: int):
        """渲染右側大字體分數顯示"""
        # 分數位置
        score_x = SCREEN_WIDTH - 150
        score_y = 280
        
        # 繪製大字體分數
        score_text = str(score)
        text = self.font_large.render(score_text, True, COLOR_CYAN)
        rect = text.get_rect(right=score_x + 120, centery=score_y)
        self.screen.blit(text, rect)
        
        # 繪製 Combo 評價
        if combo >= 50:
            combo_text = "AMAZING"
        elif combo >= 30:
            combo_text = "GREAT"
        elif combo >= 10:
            combo_text = "NICE"
        else:
            combo_text = ""
        
        if combo_text:
            text = self.font_small.render(combo_text, True, COLOR_CYAN_BRIGHT)
            rect = text.get_rect(right=score_x + 120, top=score_y + 40)
            self.screen.blit(text, rect)
        
        # 顯示 Combo 數字（如果有）
        if combo > 0:
            combo_display = f"{combo}x"
            text = self.font_medium.render(combo_display, True, COLOR_CYAN_BRIGHT)
            rect = text.get_rect(right=score_x + 120, top=score_y + 70)
            self.screen.blit(text, rect)

    def _render_judgment_text(self):
        """渲染判定文字（調整位置避免遮擋按鍵）"""
        text = self.font_large.render(self.judgment_text,
                                       True, self.judgment_color)
        rect = text.get_rect(center=(SCREEN_WIDTH // 2, 480))  # 從 650 改為 480
        self.screen.blit(text, rect)
    
    def _render_lanes(self):
        """繪製 3D 透視軌道邊框與分隔線"""
        # 計算透視邊框的四個角點
        top_left_x = CENTER_X - PERSPECTIVE_TOP_WIDTH / 2
        top_right_x = CENTER_X + PERSPECTIVE_TOP_WIDTH / 2
        bottom_left_x = CENTER_X - PERSPECTIVE_BOTTOM_WIDTH / 2
        bottom_right_x = CENTER_X + PERSPECTIVE_BOTTOM_WIDTH / 2
        
        # 繪製主邊框（左右兩條金黃色線）
        # 左側邊框 + 發光效果
        for glow_offset in range(3, 0, -1):
            alpha = int(50 * (glow_offset / 3))
            glow_surface = pygame.Surface((SCREEN_WIDTH, JUDGMENT_Y), pygame.SRCALPHA)
            pygame.draw.line(
                glow_surface,
                (*BORDER_GLOW_COLOR, alpha),
                (top_left_x, 0),
                (bottom_left_x, JUDGMENT_Y),
                BORDER_WIDTH + glow_offset * 2
            )
            self.screen.blit(glow_surface, (0, 0))
        
        pygame.draw.line(
            self.screen,
            BORDER_COLOR,
            (top_left_x, 0),
            (bottom_left_x, JUDGMENT_Y),
            BORDER_WIDTH
        )
        
        # 右側邊框 + 發光效果
        for glow_offset in range(3, 0, -1):
            alpha = int(50 * (glow_offset / 3))
            glow_surface = pygame.Surface((SCREEN_WIDTH, JUDGMENT_Y), pygame.SRCALPHA)
            pygame.draw.line(
                glow_surface,
                (*BORDER_GLOW_COLOR, alpha),
                (top_right_x, 0),
                (bottom_right_x, JUDGMENT_Y),
                BORDER_WIDTH + glow_offset * 2
            )
            self.screen.blit(glow_surface, (0, 0))
        
        pygame.draw.line(
            self.screen,
            BORDER_COLOR,
            (top_right_x, 0),
            (bottom_right_x, JUDGMENT_Y),
            BORDER_WIDTH
        )
        
        # 繪製內部軌道分隔線（透視）
        for lane in range(1, 8):  # 7 條分隔線
            # 計算頂部和底部的 X 位置
            top_ratio = lane / 8.0
            bottom_ratio = lane / 8.0
            
            top_x = top_left_x + (top_right_x - top_left_x) * top_ratio
            bottom_x = bottom_left_x + (bottom_right_x - bottom_left_x) * bottom_ratio
            
            # 繪製分隔線
            pygame.draw.line(
                self.screen,
                LANE_LINE_COLOR,
                (top_x, 0),
                (bottom_x, JUDGMENT_Y),
                1
            )
    
    def _render_lane_keys(self):
        """繪製判定區域的按鍵區塊與標示（ASDFHJKL）"""
        # 計算判定線位置的軌道寬度
        bottom_left_x = CENTER_X - PERSPECTIVE_BOTTOM_WIDTH / 2
        bottom_right_x = CENTER_X + PERSPECTIVE_BOTTOM_WIDTH / 2
        lane_width_at_judgment = (bottom_right_x - bottom_left_x) / 8
        
        for lane in range(8):
            # 計算按鍵區塊的位置
            block_left = bottom_left_x + lane * lane_width_at_judgment
            block_right = block_left + lane_width_at_judgment
            block_center = (block_left + block_right) / 2
            
            # 判斷是否被按下（有閃光效果）
            is_pressed = self.lane_flash_timers[lane] > 0
            block_color = KEY_BLOCK_PRESSED_COLOR if is_pressed else KEY_BLOCK_NORMAL_COLOR
            
            # 繪製按鍵區塊背景
            block_rect = pygame.Rect(
                block_left + 2,
                KEY_BLOCK_Y,
                lane_width_at_judgment - 4,
                KEY_BLOCK_HEIGHT
            )
            
            # 發光效果（按下時）
            if is_pressed:
                glow_surface = pygame.Surface(
                    (block_rect.width + 20, block_rect.height + 20),
                    pygame.SRCALPHA
                )
                pygame.draw.rect(
                    glow_surface,
                    (*BORDER_GLOW_COLOR, 100),
                    (10, 10, block_rect.width, block_rect.height),
                    border_radius=8
                )
                self.screen.blit(glow_surface, (block_rect.x - 10, block_rect.y - 10))
            
            # 繪製區塊主體
            pygame.draw.rect(
                self.screen,
                block_color,
                block_rect,
                border_radius=8
            )
            
            # 繪製邊框
            pygame.draw.rect(
                self.screen,
                KEY_BLOCK_BORDER_COLOR,
                block_rect,
                2,
                border_radius=8
            )
            
            # 繪製按鍵文字
            key_text = LANE_KEYS[lane]
            text = self.font_medium.render(key_text, True, COLOR_WHITE)
            rect = text.get_rect(center=(block_center, KEY_BLOCK_Y + KEY_BLOCK_HEIGHT / 2))
            self.screen.blit(text, rect)
    
    def _render_lane_flash(self):
        """繪製軌道按鍵閃光特效（優化版 - 單一透明多邊形）"""
        for lane, timer in self.lane_flash_timers.items():
            if timer > 0:
                # 計算透明度（隨時間衰減）
                alpha = int(180 * (timer / LANE_HIT_FLASH_DURATION))
                
                # 計算判定線位置的軌道邊界
                bottom_left_x = CENTER_X - PERSPECTIVE_BOTTOM_WIDTH / 2
                bottom_right_x = CENTER_X + PERSPECTIVE_BOTTOM_WIDTH / 2
                lane_width_at_judgment = (bottom_right_x - bottom_left_x) / 8
                
                # 計算頂部軌道邊界
                top_left_x = CENTER_X - PERSPECTIVE_TOP_WIDTH / 2
                top_right_x = CENTER_X + PERSPECTIVE_TOP_WIDTH / 2
                lane_width_at_top = (top_right_x - top_left_x) / 8
                
                # 當前軌道在判定線和頂部的 X 座標
                bottom_lane_left = bottom_left_x + lane * lane_width_at_judgment
                bottom_lane_right = bottom_lane_left + lane_width_at_judgment
                top_lane_left = top_left_x + lane * lane_width_at_top
                top_lane_right = top_lane_left + lane_width_at_top
                
                # 使用單一半透明多邊形繪製光束（青色）
                if alpha > 0:
                    # 建立半透明 Surface
                    beam_surface = pygame.Surface(
                        (SCREEN_WIDTH, JUDGMENT_Y),
                        pygame.SRCALPHA
                    )
                    
                    # 定義梯形光束的四個頂點
                    points = [
                        (bottom_lane_left, JUDGMENT_Y),  # 左下
                        (bottom_lane_right, JUDGMENT_Y),  # 右下
                        (top_lane_right, 0),  # 右上
                        (top_lane_left, 0)  # 左上
                    ]
                    
                    # 繪製半透明青色光束
                    pygame.draw.polygon(
                        beam_surface,
                        (*LANE_HIT_FLASH_COLOR, alpha),
                        points
                    )
                    
                    # 繪製到主畫面
                    self.screen.blit(beam_surface, (0, 0))

