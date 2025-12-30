"""曲目選單管理"""
import pygame
from typing import List, Tuple
from pathlib import Path
from src.song_info import SongInfo
from src.game_state import Difficulty
from src.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, COLOR_BACKGROUND, COLOR_WHITE,
    COLOR_CYAN, COLOR_CYAN_BRIGHT, FONT_NAME, FONT_SIZE_LARGE,
    FONT_SIZE_MEDIUM, FONT_SIZE_SMALL, MENU_SONG_LIST_Y_START,
    MENU_SONG_ITEM_HEIGHT, MENU_VISIBLE_SONGS, MENU_DIFFICULTY_X
)


class SongMenu:
    """曲目選單控制器"""
    
    def __init__(self, songs: List[Path], screen: pygame.Surface):
        """
        初始化選單。
        
        Args:
            songs: 歌曲檔案路徑列表
            screen: pygame Surface
        """
        self.screen = screen
        self.song_list = [SongInfo(path) for path in songs]
        self.selected_index = 0        # 當前選中的歌曲索引
        self.scroll_offset = 0         # 滾動偏移量
        self.selected_difficulty = Difficulty.NORMAL  # 當前選中的難度
        
        # 載入字型
        self._load_fonts()
    
    def _load_fonts(self):
        """載入選單使用的字型（跨平台支援）"""
        import os
        import sys
        
        font_loaded = False
        font_paths = []
        
        # 根據平台設定字型路徑
        if sys.platform == 'win32':
            # 純 Windows 環境
            font_paths = [
                r"C:\Windows\Fonts\msjh.ttc",
                r"C:\Windows\Fonts\msjhbd.ttc",
                r"C:\Windows\Fonts\kaiu.ttf",
            ]
        elif sys.platform == 'darwin':
            # macOS 環境
            font_paths = [
                "/System/Library/Fonts/PingFang.ttc",
                "/System/Library/Fonts/STHeiti Medium.ttc",
                "/Library/Fonts/Microsoft/Microsoft JhengHei.ttf",
            ]
        elif sys.platform == 'linux':
            # Linux 環境（包含 WSL）
            is_wsl = False
            try:
                is_wsl = 'microsoft' in os.uname().release.lower()
            except AttributeError:
                pass
            
            if is_wsl:
                font_paths = [
                    "/mnt/c/Windows/Fonts/msjh.ttc",
                    "/mnt/c/Windows/Fonts/msjhbd.ttc",
                    "/mnt/c/Windows/Fonts/kaiu.ttf",
                ]
            
            font_paths.extend([
                "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
                "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
                "/usr/share/fonts/truetype/arphic/uming.ttc",
                "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
            ])
        
        # 嘗試載入字型檔案
        for font_path in font_paths:
            if os.path.exists(font_path):
                try:
                    self.font_large = pygame.font.Font(font_path, FONT_SIZE_LARGE)
                    self.font_medium = pygame.font.Font(font_path, FONT_SIZE_MEDIUM)
                    self.font_small = pygame.font.Font(font_path, FONT_SIZE_SMALL)
                    print(f"[資訊] 選單成功載入字型：{font_path}")
                    font_loaded = True
                    break
                except Exception as e:
                    print(f"[警告] 選單無法載入字型 {font_path}: {e}")
        
        # 如果字型檔案載入失敗，嘗試使用 SysFont
        if not font_loaded:
            system_fonts = []
            if sys.platform == 'win32':
                system_fonts = ['Microsoft JhengHei UI', 'Microsoft JhengHei', 'SimHei']
            elif sys.platform == 'darwin':
                system_fonts = ['PingFang TC', 'Heiti TC', 'STHeiti']
            else:
                system_fonts = ['Noto Sans CJK TC', 'WenQuanYi Micro Hei', 'AR PL UMing TW']
            
            for font_name in system_fonts:
                try:
                    self.font_large = pygame.font.SysFont(font_name, FONT_SIZE_LARGE, bold=True)
                    self.font_medium = pygame.font.SysFont(font_name, FONT_SIZE_MEDIUM, bold=True)
                    self.font_small = pygame.font.SysFont(font_name, FONT_SIZE_SMALL, bold=True)
                    print(f"[資訊] 選單使用系統字型：{font_name}")
                    font_loaded = True
                    break
                except Exception:
                    continue
        
        # 最後備案：使用預設字型
        if not font_loaded:
            print("[警告] 選單使用預設字型，可能無法顯示中文")
            self.font_large = pygame.font.Font(None, FONT_SIZE_LARGE)
            self.font_medium = pygame.font.Font(None, FONT_SIZE_MEDIUM)
            self.font_small = pygame.font.Font(None, FONT_SIZE_SMALL)
    
    def handle_input(self, event: pygame.event.Event) -> Tuple[bool, Path, Difficulty]:
        """
        處理選單輸入。
        
        Args:
            event: pygame 事件
        
        Returns:
            (confirmed: bool, selected_song: Path, difficulty: Difficulty)
            confirmed=True 表示玩家確認選擇
        """
        if event.type != pygame.KEYDOWN:
            return (False, None, None)
        
        if event.key == pygame.K_UP:
            self._move_selection(-1)
        elif event.key == pygame.K_DOWN:
            self._move_selection(1)
        elif event.key == pygame.K_LEFT:
            self._cycle_difficulty(-1)
        elif event.key == pygame.K_RIGHT:
            self._cycle_difficulty(1)
        elif event.key == pygame.K_RETURN:
            # 確認選擇
            selected_song = self.song_list[self.selected_index]
            return (True, selected_song.file_path, self.selected_difficulty)
        elif event.key == pygame.K_ESCAPE:
            # 返回 None 表示退出遊戲
            return (True, None, None)
        
        return (False, None, None)
    
    def _move_selection(self, delta: int):
        """移動歌曲選擇"""
        self.selected_index = (self.selected_index + delta) % len(self.song_list)
        self._update_scroll()
    
    def _update_scroll(self):
        """更新滾動偏移量，確保選中項可見"""
        if self.selected_index < self.scroll_offset:
            self.scroll_offset = self.selected_index
        elif self.selected_index >= self.scroll_offset + MENU_VISIBLE_SONGS:
            self.scroll_offset = self.selected_index - MENU_VISIBLE_SONGS + 1
    
    def _cycle_difficulty(self, delta: int):
        """切換難度選擇"""
        difficulties = [Difficulty.EASY, Difficulty.NORMAL, Difficulty.HARD]
        current_idx = difficulties.index(self.selected_difficulty)
        new_idx = (current_idx + delta) % len(difficulties)
        self.selected_difficulty = difficulties[new_idx]
    
    def render(self):
        """渲染選單畫面"""
        self.screen.fill(COLOR_BACKGROUND)
        
        # 標題
        self._render_title()
        
        # 歌曲列表
        self._render_song_list()
        
        # 難度選擇區
        self._render_difficulty_selector()
        
        # 操作提示
        self._render_hints()
    
    def _render_title(self):
        """渲染選單標題"""
        text = self.font_large.render("選擇歌曲", True, COLOR_CYAN)
        rect = text.get_rect(center=(SCREEN_WIDTH // 2, 100))
        self.screen.blit(text, rect)
    
    def _render_song_list(self):
        """渲染歌曲列表（帶滾動）"""
        y = MENU_SONG_LIST_Y_START
        visible_end = self.scroll_offset + MENU_VISIBLE_SONGS
        
        for i in range(self.scroll_offset, min(visible_end, len(self.song_list))):
            song = self.song_list[i]
            is_selected = (i == self.selected_index)
            
            # 背景高亮
            if is_selected:
                highlight_rect = pygame.Rect(
                    100, y - 5,
                    600, MENU_SONG_ITEM_HEIGHT
                )
                pygame.draw.rect(self.screen, (60, 70, 90), highlight_rect, border_radius=8)
                pygame.draw.rect(self.screen, COLOR_CYAN, highlight_rect, 2, border_radius=8)
            
            # 歌曲標題 - 計算垂直置中位置
            color = COLOR_CYAN_BRIGHT if is_selected else COLOR_WHITE
            font = self.font_medium if is_selected else self.font_small
            text = font.render(f"{i+1}. {song.title}", True, color)
            
            # 限制文字寬度，避免超出外框
            max_width = 560
            if text.get_width() > max_width:
                # 截斷過長的文字
                title = f"{i+1}. {song.title}"
                while text.get_width() > max_width and len(title) > 10:
                    title = title[:-4] + "..."
                    text = font.render(title, True, color)
            
            # 垂直置中
            text_y = y + (MENU_SONG_ITEM_HEIGHT - text.get_height()) // 2
            self.screen.blit(text, (120, text_y))
            
            y += MENU_SONG_ITEM_HEIGHT
        
        # 滾動指示器
        if len(self.song_list) > MENU_VISIBLE_SONGS:
            self._render_scroll_indicator()
    
    def _render_scroll_indicator(self):
        """渲染滾動條指示器"""
        indicator_x = 720
        indicator_y = MENU_SONG_LIST_Y_START
        indicator_height = MENU_VISIBLE_SONGS * MENU_SONG_ITEM_HEIGHT
        
        # 背景
        pygame.draw.rect(
            self.screen, (50, 60, 80),
            (indicator_x, indicator_y, 10, indicator_height)
        )
        
        # 滑塊
        total_songs = len(self.song_list)
        slider_height = max(20, indicator_height * MENU_VISIBLE_SONGS // total_songs)
        slider_y = indicator_y + (indicator_height - slider_height) * self.scroll_offset / (total_songs - MENU_VISIBLE_SONGS)
        
        pygame.draw.rect(
            self.screen, COLOR_CYAN,
            (indicator_x, slider_y, 10, slider_height),
            border_radius=5
        )
    
    def _render_difficulty_selector(self):
        """渲染難度選擇器"""
        from src.constants import DIFFICULTY_SETTINGS
        
        x = MENU_DIFFICULTY_X
        y = 250
        
        # 標題
        text = self.font_medium.render("難度", True, COLOR_WHITE)
        self.screen.blit(text, (x, y))
        y += 60
        
        # 難度選項
        difficulties = [Difficulty.EASY, Difficulty.NORMAL, Difficulty.HARD]
        for difficulty in difficulties:
            is_selected = (difficulty == self.selected_difficulty)
            
            # 取得難度設定
            diff_key = difficulty.name
            settings = DIFFICULTY_SETTINGS[diff_key]
            display_name = settings['display_name']
            
            # 背景框 - 恢復原本高度
            box_height = 50
            box_rect = pygame.Rect(x - 10, y - 5, 280, box_height)
            if is_selected:
                pygame.draw.rect(self.screen, (60, 70, 90), box_rect, border_radius=8)
                pygame.draw.rect(self.screen, COLOR_CYAN, box_rect, 3, border_radius=8)
            else:
                pygame.draw.rect(self.screen, (40, 50, 70), box_rect, border_radius=8)
            
            # 難度名稱 - 垂直置中
            color = COLOR_CYAN_BRIGHT if is_selected else (180, 180, 180)
            font = self.font_medium if is_selected else self.font_small
            text = font.render(display_name, True, color)
            text_y = y + (box_height - text.get_height()) // 2
            self.screen.blit(text, (x + 10, text_y))
            
            # 判定說明（灰色小字）- 在難度名稱後方
            info_text = f"判定: ±{int(settings['perfect_window']*1000)}ms"
            info_surface = self.font_small.render(info_text, True, (150, 150, 150))
            # 計算判定說明的位置（難度名稱右側 + 15px 間距）
            info_x = x + 10 + text.get_width() + 15
            info_y = y + (box_height - info_surface.get_height()) // 2
            self.screen.blit(info_surface, (info_x, info_y))
            
            y += 60
    
    def _render_hints(self):
        """渲染操作提示 - 放在難度選單下方"""
        hints = [
            "↑↓：選擇歌曲",
            "←→：切換難度",
            "Enter：開始遊戲",
            "Esc：離開"
        ]
        
        # 計算難度選單的底部位置
        x = MENU_DIFFICULTY_X
        y = 530  # 放在難度選單下方
        
        for hint in hints:
            text = self.font_small.render(hint, True, (150, 150, 150))
            self.screen.blit(text, (x, y))
            y += 28
