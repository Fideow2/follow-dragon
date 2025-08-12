from __future__ import annotations

import pygame
from typing import Optional, Iterable, List

from .constants import *  # noqa

__all__ = [
    "LAYER_NONE",
    "LAYER_ZOMBIE",
    "LAYER_PLANT",
    "LAYER_BULLET",
    "Entity",
    "Zombie",
    "Bullet",
    "rects_collide",
]

# ---------------------------------------------------------------------------
# Collision Layers (bitmask)
# ---------------------------------------------------------------------------
LAYER_NONE = 0
LAYER_ZOMBIE = 1 << 0
LAYER_PLANT = 1 << 1
LAYER_BULLET = 1 << 2


def _make_square(color) -> pygame.Surface:
    surf = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
    surf.fill(color)
    return surf


def rects_collide(a: pygame.Rect, b: pygame.Rect) -> bool:
    """AABB collide helper (独立函数方便后续优化 / 单测)。"""
    return a.colliderect(b)


class Entity(pygame.sprite.Sprite):
    """Base entity.

    Attributes
    ----------
    x, y : float          世界坐标（使用中心点）
    layer : int           自身碰撞层（单层）
    collide_mask : int    需要检测的其它层集合（位或）
    alive : bool          存活标记
    image : Surface       渲染方块图像（简单占位）
    rect  : Rect          与 image 尺寸一致，中心对齐 (x,y)

    Override Points
    ----------------
    update(self, dt, game): 每帧调用，可在子类覆盖。
    on_collide(self, other, game): 碰撞回调，可覆盖。
    """

    color = LIGHT_GRAY
    layer = LAYER_NONE
    collide_mask = LAYER_NONE

    def __init__(self, x: float, y: float):
        super().__init__()
        self.x = float(x)
        self.y = float(y)
        self.alive = True
        self.image = _make_square(self.color)
        self.rect = self.image.get_rect(center=(int(self.x), int(self.y)))

    # -- lifecycle ---------------------------------------------------------
    def update(self, dt: float, game=None):  # noqa: D401 (简化注释)
        """Per-frame hook (可被覆盖). Base: 只同步 rect."""
        self.rect = self.image.get_rect(center=(int(self.x), int(self.y)))

    def on_collide(self, other: "Entity", game=None):  # noqa: D401
        """Collision hook (可被覆盖). 默认不处理。"""
        pass

    # -- utility -----------------------------------------------------------
    def can_collide_with(self, other: "Entity") -> bool:
        if not self.alive or not other.alive:
            return False
        if self is other:
            return False
        return (self.collide_mask & other.layer) != 0

    def check_collisions(self, others: Iterable["Entity"], game=None) -> List["Entity"]:
        hits: List[Entity] = []
        for o in others:
            if self.can_collide_with(o) and rects_collide(self.rect, o.rect):
                hits.append(o)
                self.on_collide(o, game)
        return hits


class Zombie(Entity):
    """Zombie entity (保持原有属性 + 基础 update 钩子)."""

    color = RED
    layer = LAYER_ZOMBIE
    collide_mask = LAYER_BULLET | LAYER_PLANT

    def __init__(self, x: float, y: float, grid_y: int):
        super().__init__(x, y)
        # 原代码里使用的属性，保持向后兼容
        self.grid_y = grid_y
        self.health = 100
        self.max_health = 100
        self.speed = 0.5
        self.velocity_y = 0
        self.on_ground = True
        self.jumping = False
        self.eating = False
        self.eat_timer = 0

    def move_left(self, speed: float):
        """向左移动"""
        self.x -= speed

    def update(self, dt: float, game=None):  # type: ignore[override]
        # 不在这里实现移动逻辑，仍由 Game.update_zombies 管理
        super().update(dt, game)
        if self.health <= 0:
            self.alive = False

    def on_collide(self, other: Entity, game=None):  # type: ignore[override]
        # 这里只是占位；具体伤害仍在 Game.update_bullets 中处理
        pass


class Bullet(Entity):
    """Bullet entity (方块显示, 仍兼容 Game 内的手动移动逻辑)."""

    color = BLUE
    layer = LAYER_BULLET
    collide_mask = LAYER_ZOMBIE

    def __init__(self, x: float, y: float):
        super().__init__(x, y)
        self.speed = 3

    def update(self, dt: float, game=None):  # type: ignore[override]
        # Game 中已有移动，这里只同步 rect；如果未来迁移逻辑到这里，可启用：
        # self.x += self.speed * dt
        super().update(dt, game)

    def on_collide(self, other: Entity, game=None):  # type: ignore[override]
        # 占位：具体伤害处理仍在 Game.update_bullets
        pass

