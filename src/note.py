"""音符物件與 3D 位置計算"""
from typing import Optional, Tuple
from src.constants import (
    FLIGHT_TIME, JUDGMENT_Y, SCREEN_WIDTH, LANE_SPACING,
    CENTER_X, SCALE_MIN, SCALE_MAX, BASE_NOTE_WIDTH, BASE_NOTE_HEIGHT,
    MUSIC_OFFSET
)


class Note:
    """音符物件"""

    def __init__(self, pitch: int, spawn_time: float, target_time: float,
                 lane: int, velocity: int, flight_time: float = FLIGHT_TIME):
        """
        初始化音符。

        Args:
            pitch: MIDI 音高 (0-127)
            spawn_time: 生成時間（秒）
            target_time: 到達判定線時間（秒）
            lane: 軌道編號 (0-7)
            velocity: 音量 (0-127)
            flight_time: 此音符的飛行時間（根據難度可變）
        """
        self.pitch = pitch
        # 應用音樂延遲補償，使音符延後出現以對齊節奏
        self.spawn_time = spawn_time + MUSIC_OFFSET
        self.target_time = target_time + MUSIC_OFFSET
        self.lane = lane
        self.velocity = velocity
        self.flight_time = flight_time  # 可變飛行時間
        self.is_judged = False

    def get_position(self, current_time: float) -> Optional[Tuple[float,
                                                                    float,
                                                                    float]]:
        """
        計算音符當前 3D 位置（透視效果）。

        Args:
            current_time: 當前時間（秒）

        Returns:
            (x, y, scale) 或 None（不在可見範圍）
        """
        # 計算進度 (0.0 到 1.0)，使用實例的飛行時間
        elapsed = current_time - self.spawn_time
        progress = elapsed / self.flight_time

        if not (0 <= progress <= 1):
            return None  # 不在可見範圍

        # Y 軸：線性插值從頂部到判定線
        y = progress * JUDGMENT_Y

        # X 軸：根據透視計算位置
        # 計算梯形軌道的邊界
        from src.constants import PERSPECTIVE_TOP_WIDTH, PERSPECTIVE_BOTTOM_WIDTH
        
        top_left_x = CENTER_X - PERSPECTIVE_TOP_WIDTH / 2
        top_right_x = CENTER_X + PERSPECTIVE_TOP_WIDTH / 2
        bottom_left_x = CENTER_X - PERSPECTIVE_BOTTOM_WIDTH / 2
        bottom_right_x = CENTER_X + PERSPECTIVE_BOTTOM_WIDTH / 2
        
        # 計算當前軌道在頂部和底部的 X 位置
        lane_ratio = (self.lane + 0.5) / 8.0  # 軌道中心點比例
        top_lane_x = top_left_x + (top_right_x - top_left_x) * lane_ratio
        bottom_lane_x = bottom_left_x + (bottom_right_x - bottom_left_x) * lane_ratio
        
        # 根據 progress 插值計算當前 X（沿著透視線下降）
        x = top_lane_x + (bottom_lane_x - top_lane_x) * progress

        # 透視縮放：遠小近大 (0.3 到 1.0)
        scale = SCALE_MIN + (SCALE_MAX - SCALE_MIN) * progress

        return (x, y, scale)

    def get_size(self, scale: float) -> Tuple[float, float]:
        """
        根據縮放計算音符大小。

        Args:
            scale: 縮放比例

        Returns:
            (width, height)
        """
        width = BASE_NOTE_WIDTH * scale
        height = BASE_NOTE_HEIGHT * scale
        return (width, height)

