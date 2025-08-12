"""Consolidated entities implementation.

之前存在两套实现：`game/entities.py` (扁平) 与 `game/entities/` 包内各文件。
现统一到本文件，避免循环导入与重复维护。
"""
from __future__ import annotations
import pygame
from typing import Iterable, List
from ..constants import *  # noqa

__all__ = [
    'LAYER_NONE','LAYER_ZOMBIE','LAYER_PLANT','LAYER_BULLET',
    'Entity','Zombie','Bullet','rects_collide'
]

LAYER_NONE = 0
LAYER_ZOMBIE = 1 << 0
LAYER_PLANT = 1 << 1
LAYER_BULLET = 1 << 2


def _make_square(color) -> pygame.Surface:
    surf = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
    surf.fill(color)
    return surf


def rects_collide(a: pygame.Rect, b: pygame.Rect) -> bool:
    return a.colliderect(b)


class Entity(pygame.sprite.Sprite):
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

    def update(self, dt: float, game=None):  # noqa
        self.rect = self.image.get_rect(center=(int(self.x), int(self.y)))

    def on_collide(self, other: 'Entity', game=None):  # noqa
        pass

    def can_collide_with(self, other: 'Entity') -> bool:
        if not self.alive or not other.alive or self is other:
            return False
        return (self.collide_mask & other.layer) != 0

    def check_collisions(self, others: Iterable['Entity'], game=None) -> List['Entity']:
        hits: List[Entity] = []
        for o in others:
            if self.can_collide_with(o) and rects_collide(self.rect, o.rect):
                hits.append(o)
                self.on_collide(o, game)
        return hits


class Zombie(Entity):
    color = RED
    layer = LAYER_ZOMBIE
    collide_mask = LAYER_BULLET | LAYER_PLANT

    def __init__(self, x: float, y: float, grid_y: int):
        super().__init__(x, y)
        self.grid_y = grid_y
        self.health = 100
        self.max_health = 100
        self.speed = 0.5
        self.velocity_y = 0
        self.on_ground = True
        self.jumping = False
        self.eating = False
        self.eat_timer = 0
        # 简化的平滑移动支持（保持接口兼容）
        self.target_x = x
        self.move_smoothness = 0.2

    def update(self, dt: float, game=None):  # noqa
        super().update(dt, game)
        if self.health <= 0:
            self.alive = False
        # 平滑逼近目标 X（如果有差值）
        if abs(self.x - self.target_x) > 0.05:
            self.x += (self.target_x - self.x) * self.move_smoothness

    def on_collide(self, other: Entity, game=None):  # noqa
        pass

    def move_left(self, distance: float):  # 供 Game.update_zombies 调用
        # 使用 target_x 让运动更平滑
        self.target_x -= distance


class Bullet(Entity):
    color = BLUE
    layer = LAYER_BULLET
    collide_mask = LAYER_ZOMBIE

    def __init__(self, x: float, y: float):
        super().__init__(x, y)
        self.speed = 3

    def update(self, dt: float, game=None):  # noqa
        super().update(dt, game)

    def on_collide(self, other: Entity, game=None):  # noqa
        pass
