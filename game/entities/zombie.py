from .base import Entity, LAYER1, LAYER2, LAYER3
from ..constants import RED
import math

class Zombie(Entity):
    color = RED
    layer = LAYER1  # was zombie
    collide_mask = LAYER3 | LAYER2  # bullet or plant

    def __init__(self, x: float, y: float, grid_y: int):
        super().__init__(x, y)
        self.grid_y = grid_y
        self.health = 100
        self.max_health = 100
        self.speed = 0.8  # 增加基础速度
        self.velocity_y = 0
        self.velocity_x = 0  # 添加水平速度用于水平重力
        self.on_ground = True
        self.jumping = False
        self.eating = False
        self.eat_timer = 0
        
        # 新增属性让移动更顺滑
        self.target_x = x
        self.target_y = y
        self.move_smoothness = 0.15  # 移动平滑度 (0-1，值越大移动越直接)
        self.animation_timer = 0
        self.wobble_amplitude = 2.0  # 摆动幅度
        self.wobble_frequency = 0.1  # 摆动频率

    def update(self, dt: float, game=None):
        super().update(dt, game)
        
        # 更新动画计时器
        self.animation_timer += dt * 60  # 假设60fps
        
        # 如果僵尸在移动，添加轻微的摆动效果（适应重力方向）
        if game and not self.eating and self.on_ground:
            wobble_offset = math.sin(self.animation_timer * self.wobble_frequency) * self.wobble_amplitude
            # 根据重力方向调整摆动方向
            if game.gravity_direction > 0:  # 向下重力，水平摆动
                if abs(self.x - self.target_x) > 0.1:  # 只有在移动时才摆动
                    self.y = self.target_y + wobble_offset
            else:  # 向上重力，也是水平摆动
                if abs(self.x - self.target_x) > 0.1:  # 只有在移动时才摆动
                    self.y = self.target_y + wobble_offset
        
        # 平滑移动到目标位置
        if abs(self.x - self.target_x) > 0.1:
            self.x += (self.target_x - self.x) * self.move_smoothness
        
        # 清理状态
        if self.health <= 0:
            self.alive = False

    def set_target_position(self, target_x, target_y):
        """设置目标位置用于平滑移动"""
        self.target_x = target_x
        if self.on_ground:  # 只有在地面时才更新Y轴目标
            self.target_y = target_y

    def move_left(self, distance):
        """向左移动指定距离"""
        self.target_x -= distance

    def on_collide(self, other: Entity, game=None):
        pass
