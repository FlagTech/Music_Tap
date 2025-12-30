"""遊戲主邏輯與 MIDI 播放控制"""
import time
from pathlib import Path
from typing import List, Optional
import pygame

from src.game_state import GameState, Difficulty
from src.midi_parser import parse_midi, load_midi_files
from src.note import Note
from src.judgment import JudgmentSystem
from src.particle import ParticleSystem
from src.renderer import Renderer
from src.constants import KEY_MAP, DIFFICULTY_SETTINGS


class Game:
    """遊戲主邏輯控制器"""

    def __init__(self, screen: pygame.Surface):
        """
        初始化遊戲。

        Args:
            screen: pygame 視窗 Surface
        """
        self.screen = screen
        self.state = GameState.MENU  # 改為從選單開始
        self.running = True

        # 核心系統
        self.renderer = Renderer(screen)
        self.particles = ParticleSystem()

        # 選單系統
        from src.menu import SongMenu
        self.midi_dir = Path("midi")
        self.songs = load_midi_files(self.midi_dir)
        self.menu = SongMenu(self.songs, screen)

        # 當前遊戲狀態（選定歌曲後設定）
        self.current_difficulty = None
        self.current_song_path: Optional[Path] = None
        self.current_song_name = ""
        self.song_duration = 0.0
        self.notes: List[Note] = []
        self.judgment = None  # 延遲初始化

        # 時間管理
        self.game_start_time = 0.0
        self.music_start_time = 0.0

        if not self.songs:
            print("[錯誤] 沒有找到任何 MIDI 檔案")
            self.running = False

    def load_song_with_difficulty(self, song_path: Path, difficulty: Difficulty):
        """
        載入指定歌曲和難度。

        Args:
            song_path: 歌曲檔案路徑
            difficulty: 難度等級
        """
        self.current_song_path = song_path
        self.current_song_name = song_path.stem
        self.current_difficulty = difficulty

        # 取得難度設定
        diff_settings = DIFFICULTY_SETTINGS[difficulty.name]
        difficulty_name = diff_settings['display_name']

        print(f"[資訊] 載入歌曲: {self.current_song_name} (難度: {difficulty_name})")

        # 用難度參數解析 MIDI
        notes, duration = parse_midi(song_path, difficulty.name)

        if notes is None:
            print(f"[錯誤] 解析失敗: {self.current_song_name}")
            self.state = GameState.MENU
            return

        self.notes = notes
        self.song_duration = duration

        # 初始化判定系統（使用難度參數）
        self.judgment = JudgmentSystem(difficulty.name)

        # 重置粒子系統
        self.particles.clear()

        print(f"[資訊] 音符數量: {len(self.notes)}, 時長: {duration:.2f} 秒")

    def start_game(self):
        """開始遊戲"""
        if not self.notes:
            return

        self.state = GameState.PLAYING
        self.game_start_time = time.time()

        # 載入並播放 MIDI
        try:
            pygame.mixer.music.load(str(self.current_song_path))
            pygame.mixer.music.play()
            self.music_start_time = time.time()
            print("[資訊] 開始播放音樂")
        except Exception as e:
            print(f"[錯誤] MIDI 播放失敗: {e}")

    def quit_game(self):
        """離開遊戲"""
        pygame.mixer.music.stop()
        self.running = False

    def handle_input(self, event: pygame.event.Event):
        """
        處理輸入事件。

        Args:
            event: pygame 事件
        """
        if event.type != pygame.KEYDOWN:
            return

        if self.state == GameState.MENU:
            # 選單輸入處理
            confirmed, song_path, difficulty = self.menu.handle_input(event)
            if confirmed:
                if song_path is None:  # ESC 離開
                    self.quit_game()
                else:
                    # 載入選定的歌曲和難度
                    self.load_song_with_difficulty(song_path, difficulty)
                    self.state = GameState.WAITING

        elif self.state == GameState.WAITING:
            if event.key == pygame.K_RETURN:
                self.start_game()
            elif event.key == pygame.K_ESCAPE:
                # 返回選單
                self.state = GameState.MENU

        elif self.state == GameState.PLAYING:
            if event.key == pygame.K_ESCAPE:
                # 返回選單
                pygame.mixer.music.stop()
                self.state = GameState.MENU
            elif event.key in KEY_MAP:
                # 處理音符按鍵
                self.handle_note_input(event.key)

        elif self.state == GameState.RESULT:
            if event.key == pygame.K_RETURN:
                pygame.mixer.music.stop()
                self.state = GameState.MENU  # 返回選單而非自動下一首
            elif event.key == pygame.K_ESCAPE:
                self.state = GameState.MENU

    def handle_note_input(self, key: int):
        """
        處理音符按鍵輸入。

        Args:
            key: 按鍵代碼
        """
        from src.constants import (
            PERSPECTIVE_BOTTOM_WIDTH, CENTER_X, JUDGMENT_Y
        )
        
        lane = KEY_MAP[key]
        current_time = time.time() - self.music_start_time

        # 計算按鍵發射粒子的位置（判定線上的軌道中心）
        bottom_left_x = CENTER_X - PERSPECTIVE_BOTTOM_WIDTH / 2
        bottom_right_x = CENTER_X + PERSPECTIVE_BOTTOM_WIDTH / 2
        lane_width = (bottom_right_x - bottom_left_x) / 8
        particle_x = bottom_left_x + (lane + 0.5) * lane_width

        # 尋找該軌道上最近的未判定音符
        closest_note = None
        min_diff = float('inf')

        for note in self.notes:
            if note.lane == lane and not note.is_judged:
                time_diff = abs(note.target_time - current_time)
                if time_diff < min_diff:
                    min_diff = time_diff
                    closest_note = note

        # 觸發軌道閃光特效（無論是否擊中都要顯示）
        self.renderer.trigger_lane_flash(lane)

        # 判定（使用當前難度的判定窗口）
        good_window = DIFFICULTY_SETTINGS[self.current_difficulty.name]['good_window']
        if closest_note and min_diff <= good_window:
            judgment_type, score = self.judgment.judge(
                closest_note.target_time,
                current_time
            )
            closest_note.is_judged = True

            # 顯示判定文字
            self.renderer.show_judgment(judgment_type)

            # 只在擊中時發射粒子（PERFECT 或 GOOD）
            if judgment_type in ('PERFECT', 'GOOD'):
                # 在判定線位置發射粒子（使用預先計算的 particle_x）
                self.particles.emit(particle_x, JUDGMENT_Y, judgment_type)

    def update(self, dt: float):
        """
        更新遊戲邏輯。

        Args:
            dt: 時間差（秒）
        """
        if self.state == GameState.WAITING:
            pass  # 等待狀態不需更新

        elif self.state == GameState.PLAYING:
            self.update_playing(dt)

        elif self.state == GameState.RESULT:
            pass  # 結算狀態不需更新

        # 更新粒子、判定文字和軌道閃光
        self.particles.update(dt)
        self.renderer.update_judgment_timer(dt)
        self.renderer.update_lane_flash_timers(dt)

    def update_playing(self, dt: float):
        """更新遊戲進行狀態"""
        current_time = time.time() - self.music_start_time

        # 取得當前難度的判定窗口
        settings = DIFFICULTY_SETTINGS[self.current_difficulty.name]
        good_window = settings['good_window']

        # 檢查過期音符（使用難度的判定窗口）
        for note in self.notes:
            if not note.is_judged:
                if current_time > note.target_time + good_window:
                    note.is_judged = True
                    self.judgment.miss()
                    # 顯示 MISS 判定文字（紅色）
                    self.renderer.show_judgment('MISS')

        # 檢查歌曲是否結束
        if not pygame.mixer.music.get_busy():
            # 確認所有音符都已判定
            all_judged = all(note.is_judged for note in self.notes)
            if all_judged or current_time > self.song_duration + 2:
                self.state = GameState.RESULT
                print("[資訊] 歌曲結束")

    def render(self):
        """渲染畫面"""
        if self.state == GameState.MENU:
            self.menu.render()

        elif self.state == GameState.WAITING:
            # 顯示難度資訊
            diff_name = DIFFICULTY_SETTINGS[self.current_difficulty.name]['display_name']
            self.renderer.render_waiting_screen(
                self.current_song_name,
                difficulty=diff_name
            )

        elif self.state == GameState.PLAYING:
            current_time = time.time() - self.music_start_time
            progress = min(current_time / self.song_duration, 1.0) \
                if self.song_duration > 0 else 0.0

            self.renderer.render_playing_screen(
                self.notes,
                current_time,
                self.current_song_name,
                self.judgment.total_score,
                self.judgment.combo,
                progress
            )

            # 渲染粒子
            self.particles.render(self.screen)

        elif self.state == GameState.RESULT:
            # 顯示難度資訊
            diff_name = DIFFICULTY_SETTINGS[self.current_difficulty.name]['display_name']
            self.renderer.render_result_screen(
                self.current_song_name,
                self.judgment.total_score,
                self.judgment.get_accuracy(),
                self.judgment.stats['perfect'],
                self.judgment.stats['good'],
                self.judgment.stats['miss'],
                self.judgment.max_combo,
                difficulty=diff_name
            )

