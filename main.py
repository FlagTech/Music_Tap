"""Music Tap - 主程式入口"""
import sys
import pygame

# Windows 編碼處理
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

from src.game import Game
from src.constants import SCREEN_WIDTH, SCREEN_HEIGHT, FPS


def main():
    """主程式入口"""
    # 初始化 pygame
    pygame.init()
    pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)

    # 建立視窗
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Music Tap")

    # 時鐘
    clock = pygame.time.Clock()

    try:
        # 建立遊戲實例
        game = Game(screen)

        # 主循環
        while game.running:
            # 時間差
            dt = clock.tick(FPS) / 1000.0  # 轉換為秒

            # 事件處理
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    game.quit_game()
                else:
                    game.handle_input(event)

            # 更新
            game.update(dt)

            # 渲染
            game.render()

            # 更新顯示
            pygame.display.flip()

    except Exception as e:
        print(f"[錯誤] 遊戲執行失敗: {e}")
        import traceback
        traceback.print_exc()

    finally:
        # 清理
        pygame.mixer.music.stop()
        pygame.quit()
        print("[資訊] 遊戲結束")


if __name__ == "__main__":
    main()
