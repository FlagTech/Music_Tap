"""遊戲狀態機"""
from enum import Enum, auto


class GameState(Enum):
    """遊戲狀態列舉"""
    MENU = auto()     # 曲目選單
    WAITING = auto()  # 等待開始（歌曲選定後的準備畫面）
    PLAYING = auto()  # 遊戲進行中
    RESULT = auto()   # 結算畫面


class Difficulty(Enum):
    """難度等級列舉"""
    EASY = auto()     # 簡單
    NORMAL = auto()   # 普通
    HARD = auto()     # 困難



