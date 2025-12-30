"""MIDI 檔案解析與音符生成"""
from pathlib import Path
from typing import List, Optional, Tuple
from collections import defaultdict
import pretty_midi

from src.note import Note
from src.constants import MIN_NOTE_INTERVAL, MAX_SIMULTANEOUS, FLIGHT_TIME, DIFFICULTY_SETTINGS


def map_pitch_to_lane(pitch: int) -> int:
    """
    將 MIDI 音高映射到軌道。

    Args:
        pitch: MIDI 音高 (0-127)

    Returns:
        軌道編號 (0-7)
    """
    return pitch % 8


def parse_midi(midi_path: Path, difficulty: str = 'NORMAL') -> Tuple[Optional[List[Note]], Optional[float]]:
    """
    解析 MIDI 檔案，根據難度提取並過濾音符。

    Args:
        midi_path: MIDI 檔案路徑
        difficulty: 難度等級字串 ('EASY'/'NORMAL'/'HARD')

    Returns:
        (音符列表, 歌曲總時長) 或 (None, None) 如果解析失敗
    """
    try:
        # 取得難度設定
        settings = DIFFICULTY_SETTINGS[difficulty]
        
        # 載入 MIDI 檔案
        midi_data = pretty_midi.PrettyMIDI(str(midi_path))
        raw_notes = []

        # 遍歷所有樂器軌道
        for instrument in midi_data.instruments:
            # 跳過鼓組軌道
            if instrument.is_drum:
                continue

            # 提取音符
            for note in instrument.notes:
                raw_notes.append({
                    'pitch': note.pitch,
                    'start': note.start,
                    'end': note.end,
                    'velocity': note.velocity
                })

        # 使用難度參數過濾音符
        filtered_notes = filter_notes(raw_notes, settings)

        # 取得歌曲總時長
        duration = midi_data.get_end_time()

        return filtered_notes, duration

    except Exception as e:
        print(f"[錯誤] MIDI 解析失敗 ({midi_path.name}): {e}")
        return None, None


def filter_notes(raw_notes: List[dict], difficulty_settings: dict) -> List[Note]:
    """
    根據難度設定過濾音符。

    Args:
        raw_notes: 原始音符資料列表
        difficulty_settings: 難度參數字典

    Returns:
        過濾後的音符物件列表
    """
    if not raw_notes:
        return []

    # 取得難度參數
    min_interval = difficulty_settings['min_note_interval']
    max_simultaneous = difficulty_settings['max_simultaneous']
    flight_time = difficulty_settings['flight_time']

    # 步驟 1: 按時間分組（容許 50ms 誤差）
    time_groups = defaultdict(list)
    for note in raw_notes:
        time_key = round(note['start'] * 20)  # 50ms precision
        time_groups[time_key].append(note)

    # 步驟 2: 限制同時按鍵數（根據難度）
    filtered = []
    for time_key, group in time_groups.items():
        if len(group) <= max_simultaneous:
            filtered.extend(group)
        else:
            # 選擇音量最大的 N 個
            sorted_by_velocity = sorted(
                group,
                key=lambda n: n['velocity'],
                reverse=True
            )
            filtered.extend(sorted_by_velocity[:max_simultaneous])

    # 步驟 3: 確保最小間隔（根據難度）
    sorted_notes = sorted(filtered, key=lambda n: n['start'])
    result = []
    last_time = -min_interval

    for note_data in sorted_notes:
        if note_data['start'] - last_time >= min_interval:
            # 計算音符的生成時間和到達時間
            target_time = note_data['start']
            spawn_time = target_time - flight_time

            # 映射到軌道
            lane = map_pitch_to_lane(note_data['pitch'])

            # 建立音符物件（傳入難度的飛行時間）
            note = Note(
                pitch=note_data['pitch'],
                spawn_time=spawn_time,
                target_time=target_time,
                lane=lane,
                velocity=note_data['velocity'],
                flight_time=flight_time
            )
            result.append(note)
            last_time = target_time

    return result


def load_midi_files(midi_dir: Path) -> List[Path]:
    """
    載入 MIDI 資料夾中的所有可用檔案（過濾無法解析的檔案）。

    Args:
        midi_dir: MIDI 資料夾路徑

    Returns:
        可用的 MIDI 檔案路徑列表（已排序，已驗證可解析）
    """
    if not midi_dir.exists():
        print(f"[錯誤] MIDI 資料夾不存在: {midi_dir}")
        return []

    # 取得所有 .mid 和 .MID 檔案
    midi_files_lower = list(midi_dir.glob("*.mid"))
    midi_files_upper = list(midi_dir.glob("*.MID"))
    
    # 合併並去重（Windows 檔案系統不區分大小寫）
    all_files = midi_files_lower + midi_files_upper
    unique_files = []
    seen_names = set()
    
    for f in all_files:
        name_lower = f.name.lower()
        if name_lower not in seen_names:
            seen_names.add(name_lower)
            unique_files.append(f)
    
    midi_files = sorted(unique_files)
    
    print(f"[資訊] 找到 {len(midi_files)} 個 MIDI 檔案")
    
    # 驗證每個 MIDI 檔案是否可解析
    valid_files = []
    for midi_file in midi_files:
        try:
            # 嘗試載入 MIDI 檔案（不解析音符，只檢查格式）
            import pretty_midi
            pretty_midi.PrettyMIDI(str(midi_file))
            valid_files.append(midi_file)
        except Exception as e:
            print(f"[警告] 跳過無法解析的檔案: {midi_file.name} ({str(e)[:50]}...)")
    
    print(f"[資訊] 可用歌曲: {len(valid_files)} 首")
    return valid_files

