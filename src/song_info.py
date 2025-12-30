"""歌曲資訊資料結構"""
from pathlib import Path
from typing import Optional


class SongInfo:
    """歌曲資訊封裝"""
    
    def __init__(self, file_path: Path):
        """
        初始化歌曲資訊。
        
        Args:
            file_path: MIDI 檔案路徑
        """
        self.file_path = file_path
        self.title = self._format_title(file_path.stem)
        self.duration: Optional[float] = None  # 需解析後才知道
        self.note_count: Optional[int] = None  # 需解析後才知道
    
    def _format_title(self, filename: str) -> str:
        """格式化顯示標題（移除數字前綴等）"""
        # 移除開頭的數字和連字符（例如 "400-" ）
        if '-' in filename:
            parts = filename.split('-', 1)
            if parts[0].strip().isdigit():
                return parts[1].strip()
        return filename
    
    def __str__(self) -> str:
        return self.title
