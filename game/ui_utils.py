"""
UI工具函数
"""
import pygame
import math
import random
from .constants import *

def draw_gradient_rect(surface, color1, color2, rect, vertical=True):
    """绘制渐变矩形"""
    if vertical:
        for y in range(rect.height):
            ratio = y / rect.height
            color_r = int(color1[0] + (color2[0] - color1[0]) * ratio)
            color_g = int(color1[1] + (color2[1] - color1[1]) * ratio)
            color_b = int(color1[2] + (color2[2] - color1[2]) * ratio)
            pygame.draw.line(surface, (color_r, color_g, color_b), 
                           (rect.x, rect.y + y), (rect.x + rect.width, rect.y + y))
    else:
        for x in range(rect.width):
            ratio = x / rect.width
            color_r = int(color1[0] + (color2[0] - color1[0]) * ratio)
            color_g = int(color1[1] + (color2[1] - color1[1]) * ratio)
            color_b = int(color1[2] + (color2[2] - color1[2]) * ratio)
            pygame.draw.line(surface, (color_r, color_g, color_b), 
                           (rect.x + x, rect.y), (rect.x + x, rect.y + rect.height))

def draw_rounded_rect(surface, color, rect, border_radius):
    """绘制圆角矩形"""
    if border_radius > 0:
        pygame.draw.rect(surface, color, rect, border_radius=border_radius)
    else:
        pygame.draw.rect(surface, color, rect)

def lerp(a, b, t):
    """线性插值函数"""
    return a + (b - a) * t

def easing_out_cubic(t):
    """缓出三次方程缓动函数"""
    return 1 - pow(1 - t, 3)

def easing_in_out_sine(t):
    """正弦缓入缓出函数"""
    return -(math.cos(math.pi * t) - 1) / 2

class AnimatedValue:
    """动画值类，用于平滑过渡数值"""
    def __init__(self, initial_value, duration=1.0):
        self.current = initial_value
        self.target = initial_value
        self.start = initial_value
        self.duration = duration
        self.time = 0.0
        self.animating = False
    
    def set_target(self, target, duration=None):
        """设置目标值"""
        if duration is not None:
            self.duration = duration
        self.start = self.current
        self.target = target
        self.time = 0.0
        self.animating = True
    
    def update(self, dt):
        """更新动画"""
        if self.animating:
            self.time += dt
            if self.time >= self.duration:
                self.current = self.target
                self.animating = False
            else:
                progress = self.time / self.duration
                # 使用缓动函数
                eased_progress = easing_out_cubic(progress)
                self.current = lerp(self.start, self.target, eased_progress)
    
    def get_value(self):
        """获取当前值"""
        return self.current

class ParticleEffect:
    """简单的粒子效果系统"""
    def __init__(self, x, y, color, count=10):
        self.particles = []
        for _ in range(count):
            particle = {
                'x': x + random.randint(-5, 5),
                'y': y + random.randint(-5, 5),
                'vx': random.uniform(-2, 2),
                'vy': random.uniform(-3, -1),
                'life': 1.0,
                'color': color
            }
            self.particles.append(particle)
        self.alive = True
    
    def update(self, dt):
        """更新粒子"""
        for particle in self.particles[:]:
            particle['x'] += particle['vx']
            particle['y'] += particle['vy']
            particle['vy'] += 0.1  # 重力
            particle['life'] -= dt * 2  # 生命递减
            
            if particle['life'] <= 0:
                self.particles.remove(particle)
        
        if not self.particles:
            self.alive = False
    
    def draw(self, surface):
        """绘制粒子"""
        for particle in self.particles:
            alpha = int(255 * particle['life'])
            color = (*particle['color'], alpha)
            pos = (int(particle['x']), int(particle['y']))
            pygame.draw.circle(surface, particle['color'][:3], pos, 2)
