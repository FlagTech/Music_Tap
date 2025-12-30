"""粒子特效系統"""
import random
import math
import pygame
from typing import Tuple
from src.constants import (
    PARTICLE_COLORS, PARTICLE_COUNT, PARTICLE_LIFETIME,
    PARTICLE_SPEED_MIN, PARTICLE_SPEED_MAX,
    PARTICLE_SIZE_MIN, PARTICLE_SIZE_MAX
)


class Particle:
    """單一粒子物件（增強版）"""

    def __init__(self, x: float, y: float, color: Tuple[int, int, int],
                 lifetime: float = PARTICLE_LIFETIME):
        """
        初始化粒子。

        Args:
            x: 初始 X 座標
            y: 初始 Y 座標
            color: RGB 顏色
            lifetime: 生命週期（秒）
        """
        self.x = x
        self.y = y
        self.color = color
        self.lifetime = lifetime
        self.age = 0.0

        # 隨機方向與速度
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(PARTICLE_SPEED_MIN, PARTICLE_SPEED_MAX)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed

        # 隨機大小
        self.size = random.uniform(PARTICLE_SIZE_MIN, PARTICLE_SIZE_MAX)
        
        # 粒子類型（圓形或方形）
        self.is_square = random.random() < 0.3  # 30% 機率是方形
        
        # 簡化拖尾效果（優化效能）
        self.trail = [(x, y)]
        self.max_trail_length = 3  # 減少拖尾長度

    def update(self, dt: float) -> bool:
        """
        更新粒子狀態。

        Args:
            dt: 時間差（秒）

        Returns:
            True 如果粒子仍存活，False 如果應該移除
        """
        self.age += dt
        
        # 更新拖尾
        self.trail.append((self.x, self.y))
        if len(self.trail) > self.max_trail_length:
            self.trail.pop(0)
        
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += 200 * dt  # 重力效果

        return self.age < self.lifetime

    def render(self, screen: pygame.Surface):
        """
        渲染粒子（科技感，帶發光和拖尾）。

        Args:
            screen: pygame 視窗 Surface
        """
        # 計算透明度（隨時間淡出）
        alpha = 1 - (self.age / self.lifetime)
        
        # 簡化拖尾效果（減少繪製調用）
        if len(self.trail) > 1 and alpha > 0.5:
            trail_alpha = int(alpha * 80)
            pygame.draw.lines(
                screen,
                (*self.color, trail_alpha),
                False,
                self.trail,
                max(1, int(self.size * 0.4))
            )
        
        # 簡化發光效果（單層，優化效能）
        glow_size = int(self.size * 2)
        glow_alpha = int(80 * alpha)
        if glow_alpha > 0:
            glow_surface = pygame.Surface((glow_size * 2, glow_size * 2), pygame.SRCALPHA)
            center = glow_size
            
            if self.is_square:
                pygame.draw.rect(
                    glow_surface,
                    (*self.color, glow_alpha),
                    (center - glow_size // 2, center - glow_size // 2, glow_size, glow_size)
                )
            else:
                pygame.draw.circle(
                    glow_surface,
                    (*self.color, glow_alpha),
                    (center, center),
                    glow_size // 2
                )
            screen.blit(glow_surface, (int(self.x) - center, int(self.y) - center))
        
        # 繪製主粒子（亮度提升）
        bright_color = tuple(min(int(c * 1.5), 255) for c in self.color)
        
        if self.is_square:
            # 方形粒子
            rect = pygame.Rect(
                int(self.x - self.size),
                int(self.y - self.size),
                int(self.size * 2),
                int(self.size * 2)
            )
            pygame.draw.rect(screen, bright_color, rect)
            # 邊框
            pygame.draw.rect(screen, (255, 255, 255), rect, 1)
        else:
            # 圓形粒子
            pygame.draw.circle(
                screen,
                bright_color,
                (int(self.x), int(self.y)),
                int(self.size)
            )
            # 內部高光
            pygame.draw.circle(
                screen,
                (255, 255, 255),
                (int(self.x), int(self.y)),
                max(1, int(self.size * 0.3))
            )


class ParticleSystem:
    """粒子系統管理器"""

    def __init__(self):
        """初始化粒子系統"""
        self.particles = []

    def emit(self, x: float, y: float, judgment_type: str,
             count: int = PARTICLE_COUNT):
        """
        發射粒子（增強版，增加粒子數量）。

        Args:
            x: 發射位置 X 座標
            y: 發射位置 Y 座標
            judgment_type: 判定類型 ('PERFECT' / 'GOOD' / 'MISS')
            count: 粒子數量
        """
        color = PARTICLE_COLORS.get(judgment_type, (255, 255, 255))
        # PERFECT 發射更多粒子
        if judgment_type == 'PERFECT':
            count = int(count * 1.5)
        
        for _ in range(count):
            particle = Particle(x, y, color)
            self.particles.append(particle)

    def update(self, dt: float):
        """
        更新所有粒子。

        Args:
            dt: 時間差（秒）
        """
        # 更新並移除死亡的粒子
        self.particles = [p for p in self.particles if p.update(dt)]

    def render(self, screen: pygame.Surface):
        """
        渲染所有粒子。

        Args:
            screen: pygame 視窗 Surface
        """
        for particle in self.particles:
            particle.render(screen)

    def clear(self):
        """清空所有粒子"""
        self.particles.clear()

