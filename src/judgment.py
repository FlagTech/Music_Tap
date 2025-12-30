"""判定系統與計分管理"""
from typing import Tuple
from src.constants import (
    PERFECT_WINDOW, GOOD_WINDOW,
    SCORE_PERFECT, SCORE_GOOD, SCORE_MISS,
    COMBO_TIERS, DIFFICULTY_SETTINGS
)


class JudgmentSystem:
    """判定系統，負責判定按鍵時機、計算分數與管理 Combo"""

    def __init__(self, difficulty: str = 'NORMAL'):
        """
        初始化判定系統。
        
        Args:
            difficulty: 難度等級 ('EASY'/'NORMAL'/'HARD')
        """
        # 取得難度設定
        settings = DIFFICULTY_SETTINGS[difficulty]
        
        self.perfect_window = settings['perfect_window']
        self.good_window = settings['good_window']
        
        self.combo = 0
        self.max_combo = 0
        self.total_score = 0
        self.stats = {
            'perfect': 0,
            'good': 0,
            'miss': 0
        }

    def judge(self, note_time: float, press_time: float) -> Tuple[str, int]:
        """
        判定按鍵時機。

        Args:
            note_time: 音符到達判定線的時間
            press_time: 按鍵按下的時間

        Returns:
            (判定類型, 基礎分數)
        """
        time_diff = abs(note_time - press_time)

        # 使用實例的判定窗口參數
        if time_diff <= self.perfect_window:
            self.combo += 1
            self.stats['perfect'] += 1
            judgment_type = 'PERFECT'
            base_score = SCORE_PERFECT
        elif time_diff <= self.good_window:
            self.combo += 1
            self.stats['good'] += 1
            judgment_type = 'GOOD'
            base_score = SCORE_GOOD
        else:
            self.combo = 0
            self.stats['miss'] += 1
            judgment_type = 'MISS'
            base_score = SCORE_MISS

        # 更新最高連擊
        if self.combo > self.max_combo:
            self.max_combo = self.combo

        # 計算最終分數（含 Combo 倍率）
        final_score = self.calculate_score(base_score)
        self.total_score += final_score

        return judgment_type, final_score

    def miss(self):
        """記錄 Miss（音符過期未按）"""
        self.combo = 0
        self.stats['miss'] += 1

    def get_combo_multiplier(self) -> float:
        """
        取得當前 Combo 倍率。

        Returns:
            倍率值
        """
        for threshold, multiplier in COMBO_TIERS:
            if self.combo >= threshold:
                return multiplier
        return 1.0

    def calculate_score(self, base_score: int) -> int:
        """
        計算加成後的分數。

        Args:
            base_score: 基礎分數

        Returns:
            加成後的最終分數
        """
        multiplier = self.get_combo_multiplier()
        return int(base_score * multiplier)

    def get_accuracy(self) -> float:
        """
        計算準確度。

        Returns:
            準確度百分比 (0-100)
        """
        total_notes = sum(self.stats.values())
        if total_notes == 0:
            return 0.0
        return (self.stats['perfect'] / total_notes) * 100

    def reset(self):
        """重置判定系統"""
        self.combo = 0
        self.max_combo = 0
        self.total_score = 0
        self.stats = {
            'perfect': 0,
            'good': 0,
            'miss': 0
        }



