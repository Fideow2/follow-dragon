from .base import Entity, LAYER1, LAYER3
from ..constants import BLUE

class Bullet(Entity):
    color = BLUE
    layer = LAYER3  # was bullet
    collide_mask = LAYER1  # collide with zombie

    def __init__(self, x: float, y: float):
        super().__init__(x, y)
        self.speed = 3

    def update(self, dt: float, game=None):
        super().update(dt, game)

    def on_collide(self, other: Entity, game=None):
        pass
