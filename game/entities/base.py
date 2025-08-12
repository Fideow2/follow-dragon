import pygame
from ..constants import CELL_SIZE, LIGHT_GRAY

# Collision layers bitmask (简化命名)
LAYER0 = 0
LAYER1 = 1 << 0
LAYER2 = 1 << 1
LAYER3 = 1 << 2

__all__ = [
    'LAYER0','LAYER1','LAYER2','LAYER3',
    'Entity','rects_collide'
]

def _make_square(color):
    surf = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
    surf.fill(color)
    return surf

def rects_collide(a: pygame.Rect, b: pygame.Rect) -> bool:
    return a.colliderect(b)

class Entity(pygame.sprite.Sprite):
    color = LIGHT_GRAY
    layer = LAYER0
    collide_mask = LAYER0

    def __init__(self, x: float, y: float):
        super().__init__()
        self.x = float(x)
        self.y = float(y)
        self.alive = True
        self.image = _make_square(self.color)
        self.rect = self.image.get_rect(center=(int(self.x), int(self.y)))

    def update(self, dt: float, game=None):
        self.rect = self.image.get_rect(center=(int(self.x), int(self.y)))

    def on_collide(self, other: 'Entity', game=None):
        pass

    def can_collide_with(self, other: 'Entity') -> bool:
        if not self.alive or not other.alive or self is other:
            return False
        return (self.collide_mask & other.layer) != 0

    def check_collisions(self, others, game=None):
        hits = []
        for o in others:
            if self.can_collide_with(o) and rects_collide(self.rect, o.rect):
                hits.append(o)
                self.on_collide(o, game)
        return hits
