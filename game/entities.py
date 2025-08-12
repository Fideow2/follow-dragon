import random
from .constants import *

class Zombie:
    def __init__(self, x, y, grid_y):
        self.x = x
        self.y = y
        self.grid_y = grid_y
        self.health = 100
        self.max_health = 100
        self.speed = 0.5
        self.velocity_y = 0
        self.on_ground = True
        self.jumping = False
        self.eating = False
        self.eat_timer = 0

class Bullet:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = 3
