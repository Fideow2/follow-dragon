import pygame
import sys
import random
import math
from .constants import *
from .entities import Zombie, Bullet
from .utils import get_grid_pos, get_support_position, is_valid_grid_position, is_edge_position
from .font_loader import load_chinese_font

class Game:
    def __init__(self):
        """游戏初始化"""
        # 初始化 pygame
        pygame.init()

        # 创建窗口
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Plants vs Zombies - Tower Defense")
        self.clock = pygame.time.Clock()

        # 中文字体（若找不到则回退默认）
        self.font_small = load_chinese_font(24)
        self.font_medium = load_chinese_font(36)
        self.font_large = load_chinese_font(48)
        self.font_title = load_chinese_font(72)

        # 游戏状态
        self.grid = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.plant_health = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.sun_points = 150
        self.selected_plant = None
        self.dragging = False
        self.drag_pos = (0, 0)
        self.game_over = False
        self.score = 0

        # 键盘控制
        self.cursor_x = 0
        self.cursor_y = 0
        self.keyboard_mode = False

        # 僵尸/子弹
        self.zombies = []
        self.zombie_spawn_timer = 0
        self.next_zombie_spawn = random.randint(120, 240)
        self.bullets = []
        self.bullet_timer = 0

        # 植物卡片布局
        self.card_rects = {
            PEASHOOTER: pygame.Rect(15, 15, 100, 70),
            SUNFLOWER: pygame.Rect(15, 95, 100, 70),
            WALNUT: pygame.Rect(15, 175, 100, 70)
        }

        # 植物血量
        self.plant_max_health = {PEASHOOTER: 100, SUNFLOWER: 100, WALNUT: 300}

        # 重力
        self.gravity_direction = GRAVITY_DOWN
        self.gravity_strength = 0.15
        self.gravity_change_timer = 0
        self.next_gravity_change = random.randint(600, 1800)
        self.gravity_banner_timer = 0
        self.gravity_banner_duration = 120

        # 植物动画
        self.falling_plants = []
        self.plant_fall_speed = 0.03

    def apply_gravity_to_all_plants(self):
        """对所有植物应用重力重新结算位置并生成动画"""
        self.falling_plants = []
        temp_grid = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        temp_health = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]

        plants = []
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                if self.grid[y][x] != 0:
                    plants.append((x, y, self.grid[y][x], self.plant_health[y][x]))

        # 清空原网格
        self.grid = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.plant_health = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]

        # 排序
        if self.gravity_direction > 0:  # 向下
            plants.sort(key=lambda p: -p[1])
        else:  # 向上
            plants.sort(key=lambda p: p[1])

        for ox, oy, ptype, health in plants:
            nx, ny = self.find_landing_position_with_temp_grid(ox, oy, temp_grid)
            if is_valid_grid_position(nx, ny):
                if nx != ox or ny != oy:
                    start_px_x = GRID_START_X + ox * CELL_SIZE + CELL_SIZE // 2
                    start_px_y = GRID_START_Y + oy * CELL_SIZE + CELL_SIZE // 2
                    target_px_x = GRID_START_X + nx * CELL_SIZE + CELL_SIZE // 2
                    target_px_y = GRID_START_Y + ny * CELL_SIZE + CELL_SIZE // 2
                    self.falling_plants.append({
                        'current_x': start_px_x,
                        'current_y': start_px_y,
                        'target_x': target_px_x,
                        'target_y': target_px_y,
                        'grid_x': nx,
                        'grid_y': ny,
                        'plant_type': ptype,
                        'health': health,
                        'progress': 0.0
                    })
                temp_grid[ny][nx] = ptype
                temp_health[ny][nx] = health

        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                if temp_grid[y][x] != 0:
                    has_anim = any(p['grid_x'] == x and p['grid_y'] == y for p in self.falling_plants)
                    if not has_anim:
                        self.grid[y][x] = temp_grid[y][x]
                        self.plant_health[y][x] = temp_health[y][x]

    def change_gravity(self, new_direction: int):
        """切换重力方向并重新安置植物/重置僵尸状态"""
        if new_direction == self.gravity_direction:
            return
        self.gravity_direction = new_direction
        self.apply_gravity_to_all_plants()
        for z in self.zombies:
            z.on_ground = False
                
    def has_support(self, grid_x, grid_y):
        """检查植物是否有支撑"""
        # 如果在重力方向的边缘，有支撑
        if is_edge_position(grid_x, grid_y, self.gravity_direction):
            return True
            
        # 检查支撑位置是否有植物
        support_x, support_y = get_support_position(grid_x, grid_y, self.gravity_direction)
        if is_valid_grid_position(support_x, support_y):
            return self.grid[support_y][support_x] != 0
            
        return False
        
    def find_landing_position_with_temp_grid(self, start_x, start_y, temp_grid):
        """使用临时网格找到植物的落地位置"""
        current_x, current_y = start_x, start_y
        
        while True:
            # 计算下一个位置
            if self.gravity_direction > 0:  # 向下重力
                next_x, next_y = current_x, current_y + 1
            else:  # 向上重力
                next_x, next_y = current_x, current_y - 1
            
            # 如果到达边界，当前位置就是落地位置
            if not is_valid_grid_position(next_x, next_y):
                return current_x, current_y
                
            # 如果下一个位置在临时网格中有植物，当前位置就是落地位置
            if temp_grid[next_y][next_x] != 0:
                return current_x, current_y
                
            # 继续移动
            current_x, current_y = next_x, next_y
            
    def find_landing_position(self, start_x, start_y):
        """找到植物的落地位置"""
        current_x, current_y = start_x, start_y
        
        while True:
            # 计算下一个位置
            if self.gravity_direction > 0:  # 向下重力
                next_x, next_y = current_x, current_y + 1
            else:  # 向上重力
                next_x, next_y = current_x, current_y - 1
            
            # 如果到达边界，当前位置就是落地位置
            if not is_valid_grid_position(next_x, next_y):
                return current_x, current_y
                
            # 如果下一个位置有植物，当前位置就是落地位置
            if self.grid[next_y][next_x] != 0:
                return current_x, current_y
                
            # 继续移动
            current_x, current_y = next_x, next_y
            
    def update_falling_plants(self):
        """更新掉落植物动画"""
        for plant in self.falling_plants[:]:  # 使用切片复制避免迭代时修改列表
            # 更新动画进度
            plant['progress'] += self.plant_fall_speed
            
            # 限制进度在0-1之间
            progress = min(plant['progress'], 1.0)
            
            # 使用缓动函数让动画更平滑
            eased_progress = self.ease_out_cubic(progress)
            
            # 使用线性插值计算当前位置
            start_x = plant.get('start_x', plant['current_x'])
            start_y = plant.get('start_y', plant['current_y'])
            
            # 如果是第一次更新，保存初始位置
            if 'start_x' not in plant:
                plant['start_x'] = plant['current_x']
                plant['start_y'] = plant['current_y']
                start_x = plant['current_x']
                start_y = plant['current_y']
            
            # 计算当前位置
            plant['current_x'] = start_x + (plant['target_x'] - start_x) * eased_progress
            plant['current_y'] = start_y + (plant['target_y'] - start_y) * eased_progress
            
            # 如果动画完成，将植物放置到网格中
            if plant['progress'] >= 1.0:
                self.grid[plant['grid_y']][plant['grid_x']] = plant['plant_type']
                self.plant_health[plant['grid_y']][plant['grid_x']] = plant['health']
                self.falling_plants.remove(plant)
                
    def ease_out_cubic(self, t):
        """缓出三次函数，让动画结束时更平滑"""
        return 1 - pow(1 - t, 3)
        
    # 删除了重复的 get_grid_pos 实现，直接使用 utils.get_grid_pos
    
    def can_place_plant(self, grid_x, grid_y):
        """检查是否可以在指定位置放置植物"""
        # 位置必须为空
        if self.grid[grid_y][grid_x] != 0:
            return False
            
        # 检查是否在重力方向的边缘（可以直接放置）
        if is_edge_position(grid_x, grid_y, self.gravity_direction):
            return True
            
        # 其他位置必须有支撑
        support_x, support_y = get_support_position(grid_x, grid_y, self.gravity_direction)
        if is_valid_grid_position(support_x, support_y):
            return self.grid[support_y][support_x] != 0
            
        return False
    
    def place_plant(self, plant_type, grid_x, grid_y):
        """在指定位置放置植物"""
        # 检查是否可以放置且阳光足够
        if self.can_place_plant(grid_x, grid_y) and self.sun_points >= PLANT_COSTS[plant_type]:
            self.grid[grid_y][grid_x] = plant_type  # 在网格中记录植物类型
            self.plant_health[grid_y][grid_x] = self.plant_max_health[plant_type]  # 设置植物血量
            self.sun_points -= PLANT_COSTS[plant_type]  # 扣除阳光
            return True
        return False
    
    def spawn_zombie(self):
        """生成僵尸"""
        # 从右侧寻找有效的生成位置（从下到上）
        for y in range(GRID_HEIGHT - 1, -1, -1):
            if self.grid[y][GRID_WIDTH - 1] == 0:  # 如果最右边这一列为空
                zombie = Zombie(
                    GRID_START_X + GRID_WIDTH * CELL_SIZE,  # 僵尸初始X位置（屏幕右侧）
                    GRID_START_Y + y * CELL_SIZE + CELL_SIZE // 2,  # 僵尸Y位置（对应网格行的中心）
                    y  # 僵尸所在的网格行
                )
                self.zombies.append(zombie)
                break
    
    def get_zombie_grid_pos(self, zombie):
        """获取僵尸在网格中的位置"""
        # 逻辑 Y 位置：忽略血条占用的上方 28 像素，避免血条参与与植物/支撑判定
        logical_y = zombie.y
        if self.gravity_direction < 0:  # 向上重力时血条在运动方向前端，向下偏移一点
            logical_y += 14  # 取血条高度的一半补偿
        else:  # 向下重力，血条在上方，向上偏移
            logical_y -= 14
        grid_x = int((zombie.x - GRID_START_X) // CELL_SIZE)
        grid_y = int((logical_y - GRID_START_Y) // CELL_SIZE)
        return grid_x, grid_y
    
    def can_zombie_jump(self, zombie):
        """检查僵尸是否可以跳跃（适应上下重力）"""
        grid_x, grid_y = self.get_zombie_grid_pos(zombie)
        
        # 检查僵尸前面半格是否有植物（让僵尸走得更近再跳）
        front_edge_x = zombie.x - CELL_SIZE // 2
        front_grid_x = int((front_edge_x - GRID_START_X) // CELL_SIZE)
        
        if front_grid_x >= 0 and grid_y >= 0 and grid_y < GRID_HEIGHT:
            front_has_plant = self.grid[grid_y][front_grid_x] != 0
            
            if front_has_plant:
                # 根据重力方向检查是否可以跳跃
                if self.gravity_direction > 0:  # 向下重力，跳到上方
                    if grid_y - 1 >= 0:
                        above_front_has_plant = self.grid[grid_y - 1][front_grid_x] != 0
                        return not above_front_has_plant  # 如果上方没有植物，可以跳跃
                    else:
                        return True  # 如果前面植物已经在最顶层，可以跳跃
                else:  # 向上重力，跳到下方
                    if grid_y + 1 < GRID_HEIGHT:
                        below_front_has_plant = self.grid[grid_y + 1][front_grid_x] != 0
                        return not below_front_has_plant  # 如果下方没有植物，可以跳跃
                    else:
                        return True  # 如果前面植物已经在最底层，可以跳跃
        
        return False
    
    def apply_gravity(self, zombie):
        """对僵尸应用简化的重力系统"""
        grid_x, grid_y = self.get_zombie_grid_pos(zombie)
        
        # 检查僵尸是否有支撑
        has_support = False
        
        # 检查是否在重力方向的边缘
        if is_edge_position(grid_x, grid_y, self.gravity_direction):
            has_support = True
        else:
            # 检查支撑位置是否有植物
            support_x, support_y = get_support_position(grid_x, grid_y, self.gravity_direction)
            if is_valid_grid_position(support_x, support_y) and grid_x >= 0 and grid_x < GRID_WIDTH:
                has_support = self.grid[support_y][support_x] != 0
        
        # 应用重力（简化为上下两个方向）
        gravity_strength = self.gravity_strength * self.gravity_direction
        
        if self.gravity_direction > 0:  # 向下重力
            if not has_support or zombie.velocity_y < 0:
                zombie.velocity_y += abs(gravity_strength)
                zombie.on_ground = False
            else:
                if zombie.velocity_y > 0:
                    zombie.velocity_y = 0
                    zombie.on_ground = True
        else:  # 向上重力
            if not has_support or zombie.velocity_y > 0:
                zombie.velocity_y -= abs(gravity_strength)
                zombie.on_ground = False
            else:
                if zombie.velocity_y < 0:
                    zombie.velocity_y = 0
                    zombie.on_ground = True
        
        # 应用移动并检查边界
        new_y = zombie.y + zombie.velocity_y
        if new_y >= GRID_START_Y and new_y <= GRID_START_Y + GRID_HEIGHT * CELL_SIZE:
            zombie.y = new_y
        else:
            zombie.velocity_y = 0
            zombie.on_ground = True
            # 限制在边界内
            zombie.y = max(GRID_START_Y, min(zombie.y, GRID_START_Y + GRID_HEIGHT * CELL_SIZE))
        
        # 平滑更新网格位置
        new_grid_x = max(0, min(GRID_WIDTH - 1, int((zombie.x - GRID_START_X) // CELL_SIZE)))
        new_grid_y = max(0, min(GRID_HEIGHT - 1, int((zombie.y - GRID_START_Y) // CELL_SIZE)))
        zombie.grid_y = new_grid_y

    def update_zombies(self):
        """更新僵尸状态"""
        for zombie in self.zombies[:]:  # 使用切片复制避免迭代时修改列表
            # 更新僵尸动画和物理
            zombie.update(1.0/60.0, self)  # 传入dt时间增量
            
            # 应用重力
            self.apply_gravity(zombie)
            
            # 处理跳跃逻辑（现在支持上下两个重力方向）
            if zombie.on_ground and not zombie.jumping and self.can_zombie_jump(zombie):
                # 根据重力方向设置跳跃速度
                if self.gravity_direction > 0:  # 向下重力，向上跳
                    zombie.velocity_y = -4
                else:  # 向上重力，向下跳
                    zombie.velocity_y = 4
                zombie.jumping = True
                zombie.on_ground = False
                zombie.eating = False  # 跳跃时停止吃植物
            
            # 如果僵尸正在跳跃且开始朝重力方向移动，结束跳跃状态
            if zombie.jumping:
                if (self.gravity_direction > 0 and zombie.velocity_y > 0) or \
                   (self.gravity_direction < 0 and zombie.velocity_y < 0):
                    zombie.jumping = False
            
            # 僵尸水平移动和吃植物逻辑（在任何重力方向下都有效）
            grid_x, grid_y = self.get_zombie_grid_pos(zombie)
            can_move_forward = True
            
            # 检查前面是否有植物且无法跳跃（只有在地面时才检查阻挡）
            if zombie.on_ground and grid_y >= 0 and grid_y < GRID_HEIGHT:
                # 使用同样的逻辑检查阻挡
                front_edge_x = zombie.x - CELL_SIZE // 2
                front_grid_x = int((front_edge_x - GRID_START_X) // CELL_SIZE)
                
                if front_grid_x >= 0:
                    front_has_plant = self.grid[grid_y][front_grid_x] != 0
                    if front_has_plant and not self.can_zombie_jump(zombie):
                        can_move_forward = False
                        # 开始吃植物
                        zombie.eating = True
                        zombie.eat_timer += 1
                        
                        # 每60帧（1秒）对植物造成伤害
                        if zombie.eat_timer >= 60:
                            self.plant_health[grid_y][front_grid_x] -= 50  # 每秒造成50点伤害
                            zombie.eat_timer = 0
                            
                            # 如果植物血量<=0，移除植物
                            if self.plant_health[grid_y][front_grid_x] <= 0:
                                self.grid[grid_y][front_grid_x] = 0
                                self.plant_health[grid_y][front_grid_x] = 0
                                zombie.eating = False
                    else:
                        zombie.eating = False
                        zombie.eat_timer = 0
                else:
                    zombie.eating = False
                    zombie.eat_timer = 0
            else:
                zombie.eating = False
                zombie.eat_timer = 0
            
            # 如果可以前进且不在吃植物，则移动（使用平滑移动）
            if can_move_forward and not zombie.eating:
                zombie.move_left(zombie.speed)  # 使用平滑移动方法
            
            # 处理僵尸之间的碰撞推挤效果
            for other_zombie in self.zombies:
                if other_zombie is not zombie:
                    # 计算两个僵尸之间的距离
                    dx = zombie.x - other_zombie.x
                    dy = zombie.y - other_zombie.y
                    distance = (dx**2 + dy**2)**0.5
                    
                    # 如果距离太近，进行推挤
                    min_distance = 25  # 僵尸之间的最小距离
                    if distance < min_distance and distance > 0:
                        # 计算推挤力的方向（单位向量）
                        push_x = dx / distance
                        push_y = dy / distance
                        
                        # 计算需要推开的距离
                        overlap = min_distance - distance
                        push_strength = overlap * 0.3  # 推挤强度
                        
                        # 对当前僵尸施加推力
                        zombie.x += push_x * push_strength * 0.5
                        zombie.y += push_y * push_strength * 0.5
                        
                        # 对另一个僵尸施加相反的推力
                        other_zombie.x -= push_x * push_strength * 0.5
                        other_zombie.y -= push_y * push_strength * 0.5
            
            # 检查僵尸是否到达边界（游戏结束条件）
            if zombie.x < GRID_START_X:
                self.game_over = True

    def shoot_bullets(self):
        """豌豆射手发射子弹"""
        # 遍历网格寻找豌豆射手
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                if self.grid[y][x] == PEASHOOTER:
                    # 检查同一行是否有僵尸
                    zombie_in_row = any(zombie.grid_y == y for zombie in self.zombies)
                    if zombie_in_row:
                        # 创建子弹
                        bullet = Bullet(
                            GRID_START_X + x * CELL_SIZE + CELL_SIZE,    # 子弹起始X位置（豌豆射手右侧）
                            GRID_START_Y + y * CELL_SIZE + CELL_SIZE // 2  # 子弹Y位置（网格中心）
                        )
                        self.bullets.append(bullet)
    
    def update_bullets(self):
        """更新子弹状态"""
        for bullet in self.bullets[:]:  # 使用切片复制避免迭代时修改列表
            bullet.x += bullet.speed  # 子弹向右移动
            
            # 移除超出屏幕的子弹
            if bullet.x > WINDOW_WIDTH:
                self.bullets.remove(bullet)
                continue
            
            # 检查子弹与僵尸的碰撞
            for zombie in self.zombies[:]:
                if (abs(bullet.x - zombie.x) < 20 and 
                    abs(bullet.y - zombie.y) < 20):
                    zombie.health -= 25  # 僵尸扣血
                    if bullet in self.bullets:
                        self.bullets.remove(bullet)  # 移除子弹
                    if zombie.health <= 0:
                        self.zombies.remove(zombie)  # 移除死亡的僵尸
                        self.score += 1  # 增加分数
                    break
    
    def generate_sun(self):
        """向日葵生产阳光"""
        # 遍历网格寻找向日葵
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                if self.grid[y][x] == SUNFLOWER:
                    self.sun_points += 25  # 每个向日葵生产25点阳光
    
    def handle_events(self):
        """处理游戏事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            # 如果游戏结束，按R键重新开始
            if self.game_over:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.__init__()  # 重新初始化游戏
                return True
            
            elif event.type == pygame.KEYDOWN:
                # 数字键1,2,3选择植物
                if event.key == pygame.K_1:
                    if self.sun_points >= PLANT_COSTS[PEASHOOTER]:
                        self.selected_plant = PEASHOOTER
                        self.keyboard_mode = True
                elif event.key == pygame.K_2:
                    if self.sun_points >= PLANT_COSTS[SUNFLOWER]:
                        self.selected_plant = SUNFLOWER
                        self.keyboard_mode = True
                elif event.key == pygame.K_3:
                    if self.sun_points >= PLANT_COSTS[WALNUT]:
                        self.selected_plant = WALNUT
                        self.keyboard_mode = True
                
                # ESC键取消选择
                elif event.key == pygame.K_ESCAPE:
                    self.selected_plant = None
                    self.keyboard_mode = False
                    self.dragging = False
                
                # 方向键移动光标
                elif event.key == pygame.K_LEFT and self.keyboard_mode:
                    self.cursor_x = max(0, self.cursor_x - 1)
                elif event.key == pygame.K_RIGHT and self.keyboard_mode:
                    self.cursor_x = min(GRID_WIDTH - 1, self.cursor_x + 1)
                elif event.key == pygame.K_UP and self.keyboard_mode:
                    self.cursor_y = max(0, self.cursor_y - 1)
                elif event.key == pygame.K_DOWN and self.keyboard_mode:
                    self.cursor_y = min(GRID_HEIGHT - 1, self.cursor_y + 1)
                
                # Enter键种植植物
                elif event.key == pygame.K_RETURN and self.keyboard_mode and self.selected_plant:
                    if self.place_plant(self.selected_plant, self.cursor_x, self.cursor_y):
                        self.selected_plant = None
                        self.keyboard_mode = False
                
                # WASD键切换重力方向（只保留W和S）
                # 玩家重力控制已禁用 -> 不再响应 W / S
                elif event.key in (pygame.K_w, pygame.K_s):
                    pass
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # 左键点击
                    mouse_pos = pygame.mouse.get_pos()
                    
                    # 检查是否点击了植物卡片
                    for plant_type, rect in self.card_rects.items():
                        if rect.collidepoint(mouse_pos):
                            if self.sun_points >= PLANT_COSTS[plant_type]:  # 检查阳光是否足够
                                self.selected_plant = plant_type
                                self.dragging = True
                                self.drag_pos = mouse_pos
                                self.keyboard_mode = False  # 切换到鼠标模式
                            break
                    else:
                        # 如果没有点击卡片，检查是否点击了网格
                        grid_pos = get_grid_pos(mouse_pos)
                        if grid_pos and self.selected_plant:
                            grid_x, grid_y = grid_pos
                            if self.place_plant(self.selected_plant, grid_x, grid_y):
                                self.selected_plant = None
                                self.dragging = False
                                self.keyboard_mode = False
            
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1 and self.dragging:  # 松开左键且正在拖拽
                    mouse_pos = pygame.mouse.get_pos()
                    grid_pos = get_grid_pos(mouse_pos)
                    if grid_pos and self.selected_plant:
                        grid_x, grid_y = grid_pos
                        self.place_plant(self.selected_plant, grid_x, grid_y)
                    
                    # 结束拖拽状态
                    self.selected_plant = None
                    self.dragging = False
                    self.keyboard_mode = False
            
            elif event.type == pygame.MOUSEMOTION:
                if self.dragging:  # 如果正在拖拽，更新拖拽位置
                    self.drag_pos = pygame.mouse.get_pos()
                    self.keyboard_mode = False  # 鼠标移动时切换到鼠标模式
        
        return True
    
    def draw(self):
        """绘制游戏画面"""
        # 绘制渐变背景
        self.draw_gradient_background()
        
        # 如果游戏结束，显示游戏结束界面
        if self.game_over:
            self.draw_game_over_screen()
            return
        
        # 绘制网格背景
        self.draw_grid_background()
        
        # 绘制网格线（更细的线条）
        self.draw_grid_lines()
        
        # 绘制网格中的植物
        self.draw_plants()
        
        # 绘制掉落中的植物
        self.draw_falling_plants()
        
        # 绘制键盘模式光标
        if self.keyboard_mode:
            self.draw_cursor()
        
        # 绘制植物卡片界面
        self.draw_plant_cards()
        
        # 显示游戏信息
        self.draw_game_info()
        
        # 绘制正在拖拽的植物
        if self.dragging and self.selected_plant:
            self.draw_dragging_plant()
        
        # 绘制僵尸
        self.draw_zombies()
        
        # 绘制子弹
        self.draw_bullets()
        
        # 绘制控制说明
        self.draw_controls_help()

        # 顶部大号重力切换标语（在网格上方居中）
        if self.gravity_banner_timer > 0:
            banner_text = "Gravity Changed!!!"
            banner_surface = self.font_title.render(banner_text, True, WHITE)
            center_x = GRID_START_X + (GRID_WIDTH * CELL_SIZE) // 2
            center_y = max(40, GRID_START_Y - 50)
            rect = banner_surface.get_rect(center=(center_x, center_y))
            pad_x, pad_y = 32, 14
            bg = pygame.Surface((rect.width + pad_x*2, rect.height + pad_y*2), pygame.SRCALPHA)
            bg.fill((200, 0, 0, 170))
            self.screen.blit(bg, (rect.x - pad_x, rect.y - pad_y))
            self.screen.blit(banner_surface, rect)
        
        pygame.display.flip()  # 更新显示

    def draw_gradient_background(self):
        """绘制渐变背景"""
        for y in range(WINDOW_HEIGHT):
            ratio = y / WINDOW_HEIGHT
            # 从浅蓝色渐变到白色
            color_r = int(LIGHT_BLUE[0] + (WHITE[0] - LIGHT_BLUE[0]) * ratio)
            color_g = int(LIGHT_BLUE[1] + (WHITE[1] - LIGHT_BLUE[1]) * ratio)
            color_b = int(LIGHT_BLUE[2] + (WHITE[2] - LIGHT_BLUE[2]) * ratio)
            pygame.draw.line(self.screen, (color_r, color_g, color_b), (0, y), (WINDOW_WIDTH, y))

    def draw_grid_background(self):
        """绘制网格背景"""
        grid_rect = pygame.Rect(GRID_START_X, GRID_START_Y, GRID_WIDTH * CELL_SIZE, GRID_HEIGHT * CELL_SIZE)
        pygame.draw.rect(self.screen, (240, 248, 255), grid_rect)  # 淡蓝色背景
        pygame.draw.rect(self.screen, DARK_GRAY, grid_rect, 3)  # 深灰色边框

    def draw_grid_lines(self):
        """绘制网格线"""
        # 绘制水平线
        for y in range(GRID_HEIGHT + 1):
            line_y = GRID_START_Y + y * CELL_SIZE
            pygame.draw.line(self.screen, LIGHT_GRAY, 
                           (GRID_START_X, line_y),
                           (GRID_START_X + GRID_WIDTH * CELL_SIZE, line_y), 1)
        
        # 绘制垂直线
        for x in range(GRID_WIDTH + 1):
            line_x = GRID_START_X + x * CELL_SIZE
            pygame.draw.line(self.screen, LIGHT_GRAY,
                           (line_x, GRID_START_Y),
                           (line_x, GRID_START_Y + GRID_HEIGHT * CELL_SIZE), 1)

    def draw_plants(self):
        """绘制植物"""
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                if self.grid[y][x] != 0:  # 如果此位置有植物
                    plant_type = self.grid[y][x]
                    color = PLANT_COLORS[plant_type]
                    
                    # 根据植物血量调整颜色透明度
                    health_ratio = self.plant_health[y][x] / self.plant_max_health[plant_type]
                    if health_ratio < 1.0:
                        # 血量越少，颜色越暗
                        color = tuple(int(c * (0.3 + 0.7 * health_ratio)) for c in color)
                    
                    # 绘制植物主体（圆角矩形）
                    rect = pygame.Rect(GRID_START_X + x * CELL_SIZE + 3,
                                     GRID_START_Y + y * CELL_SIZE + 3,
                                     CELL_SIZE - 6, CELL_SIZE - 6)
                    pygame.draw.rect(self.screen, color, rect, border_radius=8)
                    pygame.draw.rect(self.screen, DARK_GRAY, rect, 2, border_radius=8)
                    
                    # 绘制植物特征标识
                    center_x = GRID_START_X + x * CELL_SIZE + CELL_SIZE // 2
                    center_y = GRID_START_Y + y * CELL_SIZE + CELL_SIZE // 2
                    
                    if plant_type == PEASHOOTER:
                        # 绘制射击口
                        pygame.draw.circle(self.screen, DARK_GREEN, 
                                         (center_x + 8, center_y), 4)
                    elif plant_type == SUNFLOWER:
                        # 绘制太阳符号
                        for i in range(8):
                            angle = i * math.pi / 4
                            end_x = center_x + 8 * math.cos(angle)
                            end_y = center_y + 8 * math.sin(angle)
                            pygame.draw.line(self.screen, ORANGE, 
                                           (center_x, center_y), (end_x, end_y), 2)
                    elif plant_type == WALNUT:
                        # 绘制坚硬外壳纹理
                        pygame.draw.rect(self.screen, DARK_GRAY,
                                       (center_x - 6, center_y - 6, 12, 12), 2)
                    
                    # 绘制植物血条（如果血量不满）
                    if health_ratio < 1.0:
                        bar_bg_rect = pygame.Rect(GRID_START_X + x * CELL_SIZE + 3,
                                                GRID_START_Y + y * CELL_SIZE + 1,
                                                CELL_SIZE - 6, 4)
                        pygame.draw.rect(self.screen, RED, bar_bg_rect)
                        
                        bar_width = int((CELL_SIZE - 6) * health_ratio)
                        health_bar_rect = pygame.Rect(GRID_START_X + x * CELL_SIZE + 3,
                                                    GRID_START_Y + y * CELL_SIZE + 1,
                                                    bar_width, 4)
                        pygame.draw.rect(self.screen, GREEN, health_bar_rect)

    def draw_falling_plants(self):
        """绘制掉落中的植物"""
        for plant in self.falling_plants:
            plant_type = plant['plant_type']
            color = PLANT_COLORS[plant_type]
            
            # 计算植物血量颜色
            health_ratio = plant['health'] / self.plant_max_health[plant_type]
            if health_ratio < 1.0:
                color = tuple(int(c * (0.3 + 0.7 * health_ratio)) for c in color)
            
            # 绘制植物主体
            center_x = int(plant['current_x'])
            center_y = int(plant['current_y'])
            
            # 创建植物矩形
            size = CELL_SIZE - 6
            rect = pygame.Rect(center_x - size//2, center_y - size//2, size, size)
            
            # 添加掉落时的轻微旋转效果（更平滑）
            rotation_angle = plant['progress'] * 180 * 0.3  # 减少旋转幅度
            
            # 绘制植物阴影（掉落时的深度感）
            shadow_offset = 3
            shadow_rect = pygame.Rect(rect.x + shadow_offset, rect.y + shadow_offset, rect.width, rect.height)
            shadow_color = tuple(max(0, c - 50) for c in color)
            pygame.draw.rect(self.screen, shadow_color, shadow_rect, border_radius=8)
            
            # 绘制植物主体
            pygame.draw.rect(self.screen, color, rect, border_radius=8)
            pygame.draw.rect(self.screen, DARK_GRAY, rect, 2, border_radius=8)
            
            # 绘制植物特征标识
            if plant_type == PEASHOOTER:
                # 绘制射击口
                pygame.draw.circle(self.screen, DARK_GREEN, 
                                 (center_x + 8, center_y), 4)
            elif plant_type == SUNFLOWER:
                # 绘制太阳符号（带旋转）
                for i in range(8):
                    angle = i * math.pi / 4 + rotation_angle * math.pi / 180
                    end_x = center_x + 8 * math.cos(angle)
                    end_y = center_y + 8 * math.sin(angle)
                    pygame.draw.line(self.screen, ORANGE, 
                                   (center_x, center_y), (end_x, end_y), 2)
            elif plant_type == WALNUT:
                # 绘制坚硬外壳纹理
                pygame.draw.rect(self.screen, DARK_GRAY,
                               (center_x - 6, center_y - 6, 12, 12), 2)
                               
            # 绘制运动轨迹（虚线效果）
            if plant['progress'] > 0.1:  # 开始掉落后才显示轨迹
                trail_start_x = plant['start_x'] if 'start_x' in plant else center_x
                trail_start_y = plant['start_y'] if 'start_y' in plant else center_y
                
                # 绘制虚线轨迹
                distance = math.sqrt((center_x - trail_start_x)**2 + (center_y - trail_start_y)**2)
                if distance > 10:  # 只有距离足够远才显示轨迹
                    steps = int(distance // 10)
                    for i in range(0, steps, 2):  # 每隔一个点绘制，形成虚线效果
                        t = i / steps
                        trail_x = trail_start_x + (center_x - trail_start_x) * t
                        trail_y = trail_start_y + (center_y - trail_start_y) * t
                        pygame.draw.circle(self.screen, LIGHT_GRAY, (int(trail_x), int(trail_y)), 2)

    def draw_cursor(self):
        """绘制键盘模式光标"""
        if self.keyboard_mode:
            cursor_rect = pygame.Rect(
                GRID_START_X + self.cursor_x * CELL_SIZE,
                GRID_START_Y + self.cursor_y * CELL_SIZE,
                CELL_SIZE, CELL_SIZE
            )
            pygame.draw.rect(self.screen, YELLOW, cursor_rect, 3)
            
            # 绘制光标中心点
            center_x = GRID_START_X + self.cursor_x * CELL_SIZE + CELL_SIZE // 2
            center_y = GRID_START_Y + self.cursor_y * CELL_SIZE + CELL_SIZE // 2
            pygame.draw.circle(self.screen, YELLOW, (center_x, center_y), 3)

    def draw_plant_cards(self):
        """绘制植物卡片界面"""
        for plant_type, rect in self.card_rects.items():
            color = PLANT_COLORS[plant_type]
            
            # 检查是否被选中
            is_selected = (self.selected_plant == plant_type)
            is_affordable = (self.sun_points >= PLANT_COSTS[plant_type])
            
            # 绘制卡片背景
            if is_selected:
                # 选中状态：金色边框
                pygame.draw.rect(self.screen, YELLOW, rect.inflate(6, 6), border_radius=10)
            
            # 绘制卡片主体
            card_color = color if is_affordable else tuple(c // 2 for c in color)  # 阳光不足时变暗
            pygame.draw.rect(self.screen, card_color, rect, border_radius=8)
            pygame.draw.rect(self.screen, BLACK, rect, 3, border_radius=8)
            
            # 绘制植物名称
            plant_name = PLANT_NAMES[plant_type]
            name_surface = self.font_small.render(plant_name, True, BLACK)
            name_rect = name_surface.get_rect(centerx=rect.centerx, y=rect.y + 5)
            self.screen.blit(name_surface, name_rect)
            
            # 绘制快捷键提示
            hotkey = str(list(PLANT_HOTKEYS.keys())[list(PLANT_HOTKEYS.values()).index(plant_type)])
            hotkey_surface = self.font_small.render(f"[{hotkey}]", True, PURPLE)
            hotkey_rect = hotkey_surface.get_rect(centerx=rect.centerx, y=rect.y + 25)
            self.screen.blit(hotkey_surface, hotkey_rect)
            
            # 绘制价格
            cost_surface = self.font_medium.render(str(PLANT_COSTS[plant_type]), True, BLACK)
            cost_rect = cost_surface.get_rect(centerx=rect.centerx, bottom=rect.bottom - 5)
            self.screen.blit(cost_surface, cost_rect)

    def draw_game_info(self):
        """绘制游戏信息"""
        # 绘制信息背景
        info_rect = pygame.Rect(15, 260, 120, 120)
        pygame.draw.rect(self.screen, WHITE, info_rect, border_radius=10)
        pygame.draw.rect(self.screen, DARK_GRAY, info_rect, 2, border_radius=10)
        
        # 显示阳光点数
        sun_text = self.font_medium.render(f"Sun: {self.sun_points}", True, ORANGE)
        self.screen.blit(sun_text, (25, 270))
        
        # 显示分数
        score_text = self.font_medium.render(f"Score: {self.score}", True, BLACK)
        self.screen.blit(score_text, (25, 300))
        
        # 显示重力方向
        gravity_names = {
            GRAVITY_DOWN: "Down",
            GRAVITY_UP: "Up"
        }
        gravity_text = self.font_small.render(f"Gravity: {gravity_names[self.gravity_direction]}", True, PURPLE)
        self.screen.blit(gravity_text, (25, 330))

    def draw_dragging_plant(self):
        """绘制正在拖拽的植物"""
        color = PLANT_COLORS[self.selected_plant]
        drag_rect = pygame.Rect(self.drag_pos[0] - 20, self.drag_pos[1] - 20, 40, 40)
        pygame.draw.rect(self.screen, color, drag_rect, border_radius=8)
        pygame.draw.rect(self.screen, BLACK, drag_rect, 2, border_radius=8)

    def draw_zombies(self):
        """绘制僵尸"""
        for zombie in self.zombies:
            # 根据状态选择颜色
            if zombie.eating:
                zombie_color = (255, 100, 100)  # 吃植物时变亮红色
            elif zombie.jumping:
                zombie_color = (180, 0, 0)      # 跳跃时变深红色
            else:
                zombie_color = RED
            
            # 绘制僵尸主体（圆形带阴影效果）
            shadow_pos = (int(zombie.x + 2), int(zombie.y + 2))
            pygame.draw.circle(self.screen, DARK_GRAY, shadow_pos, 15)  # 阴影
            pygame.draw.circle(self.screen, zombie_color, (int(zombie.x), int(zombie.y)), 15)
            pygame.draw.circle(self.screen, BLACK, (int(zombie.x), int(zombie.y)), 15, 2)  # 边框
            
            # 绘制僵尸眼睛
            eye1_pos = (int(zombie.x - 5), int(zombie.y - 5))
            eye2_pos = (int(zombie.x + 5), int(zombie.y - 5))
            pygame.draw.circle(self.screen, WHITE, eye1_pos, 3)
            pygame.draw.circle(self.screen, WHITE, eye2_pos, 3)
            pygame.draw.circle(self.screen, BLACK, eye1_pos, 2)
            pygame.draw.circle(self.screen, BLACK, eye2_pos, 2)
            
            # 绘制僵尸血条
            health_ratio = zombie.health / zombie.max_health
            bar_width = 30
            bar_height = 6
            
            # 血条背景
            bar_bg_rect = pygame.Rect(zombie.x - bar_width//2, zombie.y - 28, bar_width, bar_height)
            pygame.draw.rect(self.screen, DARK_GRAY, bar_bg_rect, border_radius=3)
            
            # 血条
            health_width = int(bar_width * health_ratio)
            bar_color = GREEN if health_ratio > 0.6 else YELLOW if health_ratio > 0.3 else RED
            health_bar_rect = pygame.Rect(zombie.x - bar_width//2, zombie.y - 28, health_width, bar_height)
            pygame.draw.rect(self.screen, bar_color, health_bar_rect, border_radius=3)

    def draw_bullets(self):
        """绘制子弹"""
        for bullet in self.bullets:
            # 绘制子弹阴影
            shadow_pos = (int(bullet.x + 1), int(bullet.y + 1))
            pygame.draw.circle(self.screen, DARK_GRAY, shadow_pos, 4)
            
            # 绘制子弹主体
            pygame.draw.circle(self.screen, BLUE, (int(bullet.x), int(bullet.y)), 4)
            pygame.draw.circle(self.screen, WHITE, (int(bullet.x - 1), int(bullet.y - 1)), 2)  # 高光效果

    def draw_controls_help(self):
        """绘制控制说明"""
        help_rect = pygame.Rect(15, 350, 160, 160)
        pygame.draw.rect(self.screen, WHITE, help_rect, border_radius=10)
        pygame.draw.rect(self.screen, DARK_GRAY, help_rect, 2, border_radius=10)
        
        help_title = self.font_small.render("Controls:", True, BLACK)
        self.screen.blit(help_title, (20, 355))
        
        controls = [
            "1,2,3 - Select plant",
            "Arrow keys - Move cursor", 
            "Enter - Plant",
            "ESC - Cancel",
            "R - Restart"
        ]
        
        for i, control in enumerate(controls):
            text = self.font_small.render(control, True, DARK_GRAY)
            self.screen.blit(text, (20, 375 + i * 18))

    def draw_game_over_screen(self):
        """绘制游戏结束界面"""
        # 半透明遮罩
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # 游戏结束文本
        game_over_text = self.font_title.render("GAME OVER", True, RED)
        game_over_rect = game_over_text.get_rect(center=(WINDOW_WIDTH // 2, 200))
        self.screen.blit(game_over_text, game_over_rect)
        
        # 最终分数
        score_text = self.font_large.render(f"Final Score: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(WINDOW_WIDTH // 2, 280))
        self.screen.blit(score_text, score_rect)
        
        # 重新开始提示
        restart_text = self.font_medium.render("Press R to Restart", True, YELLOW)
        restart_rect = restart_text.get_rect(center=(WINDOW_WIDTH // 2, 350))
        self.screen.blit(restart_text, restart_rect)
        
        pygame.display.flip()
    
    def run(self):
        """游戏主循环"""
        running = True
        sun_timer = 0  # 阳光生成计时器
        
        while running:
            running = self.handle_events()  # 处理事件
            
            # 如果游戏结束，不更新游戏逻辑
            if self.game_over:
                self.draw()
                self.clock.tick(60)
                continue
            
            # 更新各种计时器
            self.zombie_spawn_timer += 1
            self.bullet_timer += 1
            sun_timer += 1
            self.gravity_change_timer += 1
            if self.gravity_banner_timer > 0:
                self.gravity_banner_timer -= 1

            # 自动随机切换重力方向
            if self.gravity_change_timer >= self.next_gravity_change:
                new_dir = GRAVITY_UP if self.gravity_direction == GRAVITY_DOWN else GRAVITY_DOWN
                self.change_gravity(new_dir)
                self.gravity_change_timer = 0
                self.next_gravity_change = random.randint(600, 1800)
                self.gravity_banner_timer = self.gravity_banner_duration
            
            # 根据分数调整僵尸生成频率（分数越高，生成越频繁）
            if self.zombie_spawn_timer >= self.next_zombie_spawn:
                # 计算当前应该生成的僵尸数量（最多5个）
                max_spawn = min(5, 1 + self.score // 2)  # 每2分增加1个，最多5个
                spawn_count = random.randint(1, max_spawn)
                
                for _ in range(spawn_count):
                    self.spawn_zombie()
                
                self.zombie_spawn_timer = 0
                # 基础间隔减去分数奖励，但最小间隔为12帧（1/5秒），难度递增更快
                base_min = max(12, 180 - self.score * 10)  # 每分减少10帧
                base_max = max(24, 240 - self.score * 10)  # 每分减少10帧
                self.next_zombie_spawn = random.randint(base_min, base_max)
            
            # 每1秒发射子弹（60帧 = 1秒）
            if self.bullet_timer >= 60:
                self.shoot_bullets()
                self.bullet_timer = 0
            
            # 每5秒生成阳光（300帧 = 5秒，比原来慢）
            if sun_timer >= 300:
                self.generate_sun()
                sun_timer = 0
            
            # 更新游戏对象
            self.update_zombies()  # 更新僵尸
            self.update_bullets()  # 更新子弹
            self.update_falling_plants()  # 更新掉落植物动画
            
            # 绘制游戏画面
            self.draw()
            self.clock.tick(60)  # 限制帧率为60FPS
        
        # 游戏结束，退出pygame
        pygame.quit()
