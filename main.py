import pygame
import sys
import math
import random  # 添加随机数模块

# 初始化pygame
pygame.init()

# 游戏常量
WINDOW_WIDTH = 1200  # 窗口宽度
WINDOW_HEIGHT = 600  # 窗口高度
GRID_WIDTH = 20      # 网格宽度（格子数）
GRID_HEIGHT = 12     # 网格高度（格子数）
CELL_SIZE = 40       # 每个格子的像素大小
GRID_START_X = 200   # 网格起始X坐标
GRID_START_Y = 100   # 网格起始Y坐标

# 颜色定义
WHITE = (255, 255, 255)    # 白色
BLACK = (0, 0, 0)          # 黑色
GREEN = (0, 255, 0)        # 绿色 - 豌豆射手
YELLOW = (255, 255, 0)     # 黄色 - 向日葵
BROWN = (139, 69, 19)      # 棕色 - 坚果
RED = (255, 0, 0)          # 红色 - 僵尸
BLUE = (0, 0, 255)         # 蓝色 - 子弹
GRAY = (128, 128, 128)     # 灰色 - 网格线
LIGHT_GRAY = (200, 200, 200)  # 浅灰色

# 植物类型常量
PEASHOOTER = 1  # 豌豆射手
SUNFLOWER = 2   # 向日葵
WALNUT = 3      # 坚果

# 植物价格表
PLANT_COSTS = {PEASHOOTER: 100, SUNFLOWER: 50, WALNUT: 50}
# 植物颜色表
PLANT_COLORS = {PEASHOOTER: GREEN, SUNFLOWER: YELLOW, WALNUT: BROWN}

class Game:
    def __init__(self):
        """游戏初始化"""
        # 创建游戏窗口
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Tower Defense")
        self.clock = pygame.time.Clock()
        
        # 游戏状态变量
        self.grid = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]  # 二维数组表示网格，0表示空，数字表示植物类型
        self.plant_health = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]  # 植物血量数组
        self.sun_points = 150      # 阳光点数，用于购买植物
        self.selected_plant = None # 当前选中的植物类型
        self.dragging = False      # 是否正在拖拽植物
        self.drag_pos = (0, 0)     # 拖拽时的鼠标位置
        self.game_over = False     # 游戏是否结束
        self.score = 0             # 分数（击败的僵尸数量）
        
        # 僵尸列表
        self.zombies = []
        self.zombie_spawn_timer = 0  # 僵尸生成计时器
        self.next_zombie_spawn = random.randint(120, 240)  # 随机生成下一个僵尸的时间（2-4秒）
        
        # 子弹列表
        self.bullets = []
        self.bullet_timer = 0  # 子弹发射计时器
        
        # 植物卡片在屏幕上的位置
        self.card_rects = {
            PEASHOOTER: pygame.Rect(10, 10, 80, 60),    # 豌豆射手卡片位置
            SUNFLOWER: pygame.Rect(10, 80, 80, 60),     # 向日葵卡片位置
            WALNUT: pygame.Rect(10, 150, 80, 60)        # 坚果卡片位置
        }

        # 植物血量设置
        self.plant_max_health = {PEASHOOTER: 100, SUNFLOWER: 100, WALNUT: 300}
        
    def get_grid_pos(self, mouse_pos):
        """将鼠标位置转换为网格坐标"""
        x, y = mouse_pos
        grid_x = (x - GRID_START_X) // CELL_SIZE  # 计算网格X坐标
        grid_y = (y - GRID_START_Y) // CELL_SIZE  # 计算网格Y坐标
        
        # 检查坐标是否在有效范围内
        if 0 <= grid_x < GRID_WIDTH and 0 <= grid_y < GRID_HEIGHT:
            return grid_x, grid_y
        return None
    
    def can_place_plant(self, grid_x, grid_y):
        """检查是否可以在指定位置放置植物"""
        # 如果是最底层，可以直接放置（只要位置为空）
        if grid_y == GRID_HEIGHT - 1:
            return self.grid[grid_y][grid_x] == 0
        else:
            # 其他层必须有下方支撑（下方有植物）
            return self.grid[grid_y][grid_x] == 0 and self.grid[grid_y + 1][grid_x] != 0
    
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
                zombie = {
                    'x': GRID_START_X + GRID_WIDTH * CELL_SIZE,  # 僵尸初始X位置（屏幕右侧）
                    'y': GRID_START_Y + y * CELL_SIZE + CELL_SIZE // 2,  # 僵尸Y位置（对应网格行的中心）
                    'grid_y': y,        # 僵尸所在的网格行
                    'health': 100,      # 僵尸当前血量
                    'max_health': 100,  # 僵尸最大血量
                    'speed': 0.5,       # 僵尸移动速度
                    'velocity_y': 0,    # 僵尸垂直速度
                    'on_ground': True,  # 僵尸是否在地面上
                    'jumping': False,   # 僵尸是否正在跳跃
                    'eating': False,    # 僵尸是否正在吃植物
                    'eat_timer': 0      # 僵尸吃植物计时器
                }
                self.zombies.append(zombie)
                break
    
    def get_zombie_grid_pos(self, zombie):
        """获取僵尸在网格中的位置"""
        grid_x = int((zombie['x'] - GRID_START_X) // CELL_SIZE)
        grid_y = int((zombie['y'] - GRID_START_Y) // CELL_SIZE)
        return grid_x, grid_y
    
    def can_zombie_jump(self, zombie):
        """检查僵尸是否可以跳跃"""
        grid_x, grid_y = self.get_zombie_grid_pos(zombie)
        
        # 检查僵尸前面半格是否有植物（让僵尸走得更近再跳）
        front_edge_x = zombie['x'] - CELL_SIZE // 2
        front_grid_x = int((front_edge_x - GRID_START_X) // CELL_SIZE)
        
        if front_grid_x >= 0 and grid_y >= 0 and grid_y < GRID_HEIGHT:
            front_has_plant = self.grid[grid_y][front_grid_x] != 0
            
            if front_has_plant:
                # 检查前面植物的上方是否有植物
                if grid_y - 1 >= 0:
                    above_front_has_plant = self.grid[grid_y - 1][front_grid_x] != 0
                    return not above_front_has_plant  # 如果上方没有植物，可以跳跃
                else:
                    return True  # 如果前面植物已经在最顶层，可以跳跃
        
        return False
    
    def apply_gravity(self, zombie):
        """对僵尸应用重力"""
        grid_x, grid_y = self.get_zombie_grid_pos(zombie)
        
        # 检查僵尸脚下是否有支撑
        has_support = False
        
        # 检查是否在地面（最底层）
        if grid_y >= GRID_HEIGHT - 1:
            has_support = True
        else:
            # 检查脚下是否有植物
            foot_grid_y = grid_y + 1
            if foot_grid_y < GRID_HEIGHT and grid_x >= 0 and grid_x < GRID_WIDTH:
                has_support = self.grid[foot_grid_y][grid_x] != 0
        
        # 总是应用重力（除非在地面且有支撑）
        if not has_support or zombie['velocity_y'] < 0:  # 如果没有支撑或者正在向上移动
            zombie['velocity_y'] += 0.15  # 重力加速度（减小重力，让下落更慢）
            zombie['on_ground'] = False
        else:
            # 只有当僵尸正在下落且有支撑时才停止
            if zombie['velocity_y'] > 0:
                zombie['velocity_y'] = 0
                zombie['on_ground'] = True
                # 调整Y位置到网格中心
                zombie['y'] = GRID_START_Y + grid_y * CELL_SIZE + CELL_SIZE // 2
                zombie['grid_y'] = grid_y
        
        # 应用垂直移动
        zombie['y'] += zombie['velocity_y']
        
        # 更新网格Y坐标
        new_grid_y = int((zombie['y'] - GRID_START_Y) // CELL_SIZE)
        if new_grid_y != zombie['grid_y']:
            zombie['grid_y'] = new_grid_y

    def update_zombies(self):
        """更新僵尸状态"""
        for zombie in self.zombies[:]:  # 使用切片复制避免迭代时修改列表
            # 应用重力
            self.apply_gravity(zombie)
            
            # 检查是否可以跳跃（只有在地面且不在跳跃状态时）
            if zombie['on_ground'] and not zombie['jumping'] and self.can_zombie_jump(zombie):
                zombie['velocity_y'] = -4  # 向上跳跃的初速度（降低跳跃力度）
                zombie['jumping'] = True
                zombie['on_ground'] = False
                zombie['eating'] = False  # 跳跃时停止吃植物
            
            # 如果僵尸正在跳跃且开始下落，结束跳跃状态
            if zombie['jumping'] and zombie['velocity_y'] > 0:
                zombie['jumping'] = False
            
            # 僵尸水平移动和吃植物逻辑
            grid_x, grid_y = self.get_zombie_grid_pos(zombie)
            can_move_forward = True
            
            # 检查前面是否有植物且无法跳跃（只有在地面时才检查阻挡）
            if zombie['on_ground'] and grid_y >= 0 and grid_y < GRID_HEIGHT:
                # 使用同样的逻辑检查阻挡
                front_edge_x = zombie['x'] - CELL_SIZE // 2
                front_grid_x = int((front_edge_x - GRID_START_X) // CELL_SIZE)
                
                if front_grid_x >= 0:
                    front_has_plant = self.grid[grid_y][front_grid_x] != 0
                    if front_has_plant and not self.can_zombie_jump(zombie):
                        can_move_forward = False
                        # 开始吃植物
                        zombie['eating'] = True
                        zombie['eat_timer'] += 1
                        
                        # 每60帧（1秒）对植物造成伤害
                        if zombie['eat_timer'] >= 60:
                            self.plant_health[grid_y][front_grid_x] -= 50  # 每秒造成50点伤害
                            zombie['eat_timer'] = 0
                            
                            # 如果植物血量<=0，移除植物
                            if self.plant_health[grid_y][front_grid_x] <= 0:
                                self.grid[grid_y][front_grid_x] = 0
                                self.plant_health[grid_y][front_grid_x] = 0
                                zombie['eating'] = False
                    else:
                        zombie['eating'] = False
                        zombie['eat_timer'] = 0
                else:
                    zombie['eating'] = False
                    zombie['eat_timer'] = 0
            else:
                zombie['eating'] = False
                zombie['eat_timer'] = 0
            
            # 如果可以前进且不在吃植物，则移动
            if can_move_forward and not zombie['eating']:
                zombie['x'] -= zombie['speed']  # 僵尸向左移动
            
            # 检查僵尸是否到达左侧边界（游戏结束）
            if zombie['x'] < GRID_START_X:
                self.game_over = True

    
    def shoot_bullets(self):
        """豌豆射手发射子弹"""
        # 遍历网格寻找豌豆射手
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                if self.grid[y][x] == PEASHOOTER:
                    # 检查同一行是否有僵尸
                    zombie_in_row = any(zombie['grid_y'] == y for zombie in self.zombies)
                    if zombie_in_row:
                        # 创建子弹
                        bullet = {
                            'x': GRID_START_X + x * CELL_SIZE + CELL_SIZE,    # 子弹起始X位置（豌豆射手右侧）
                            'y': GRID_START_Y + y * CELL_SIZE + CELL_SIZE // 2,  # 子弹Y位置（网格中心）
                            'speed': 3  # 子弹速度
                        }
                        self.bullets.append(bullet)
    
    def update_bullets(self):
        """更新子弹状态"""
        for bullet in self.bullets[:]:  # 使用切片复制避免迭代时修改列表
            bullet['x'] += bullet['speed']  # 子弹向右移动
            
            # 移除超出屏幕的子弹
            if bullet['x'] > WINDOW_WIDTH:
                self.bullets.remove(bullet)
                continue
            
            # 检查子弹与僵尸的碰撞
            for zombie in self.zombies[:]:
                if (abs(bullet['x'] - zombie['x']) < 20 and 
                    abs(bullet['y'] - zombie['y']) < 20):
                    zombie['health'] -= 25  # 僵尸扣血
                    if bullet in self.bullets:
                        self.bullets.remove(bullet)  # 移除子弹
                    if zombie['health'] <= 0:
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
                            break
                    else:
                        # 如果没有点击卡片，检查是否点击了网格
                        grid_pos = self.get_grid_pos(mouse_pos)
                        if grid_pos and self.selected_plant:
                            grid_x, grid_y = grid_pos
                            if self.place_plant(self.selected_plant, grid_x, grid_y):
                                self.selected_plant = None
                                self.dragging = False
            
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1 and self.dragging:  # 松开左键且正在拖拽
                    mouse_pos = pygame.mouse.get_pos()
                    grid_pos = self.get_grid_pos(mouse_pos)
                    if grid_pos and self.selected_plant:
                        grid_x, grid_y = grid_pos
                        self.place_plant(self.selected_plant, grid_x, grid_y)
                    
                    # 结束拖拽状态
                    self.selected_plant = None
                    self.dragging = False
            
            elif event.type == pygame.MOUSEMOTION:
                if self.dragging:  # 如果正在拖拽，更新拖拽位置
                    self.drag_pos = pygame.mouse.get_pos()
        
        return True
    
    def draw(self):
        """绘制游戏画面"""
        self.screen.fill(WHITE)  # 填充白色背景
        
        # 如果游戏结束，显示游戏结束界面
        if self.game_over:
            font_large = pygame.font.Font(None, 72)
            font_medium = pygame.font.Font(None, 36)
            
            game_over_text = font_large.render("GAME OVER", True, RED)
            score_text = font_medium.render(f"Final Score: {self.score}", True, BLACK)
            restart_text = font_medium.render("Press R to Restart", True, BLACK)
            
            # 居中显示文本
            self.screen.blit(game_over_text, 
                           (WINDOW_WIDTH // 2 - game_over_text.get_width() // 2, 200))
            self.screen.blit(score_text, 
                           (WINDOW_WIDTH // 2 - score_text.get_width() // 2, 300))
            self.screen.blit(restart_text, 
                           (WINDOW_WIDTH // 2 - restart_text.get_width() // 2, 350))
            
            pygame.display.flip()
            return
        
        # 绘制网格线
        # 绘制水平线
        for y in range(GRID_HEIGHT + 1):
            pygame.draw.line(self.screen, GRAY, 
                           (GRID_START_X, GRID_START_Y + y * CELL_SIZE),
                           (GRID_START_X + GRID_WIDTH * CELL_SIZE, GRID_START_Y + y * CELL_SIZE))
        
        # 绘制垂直线
        for x in range(GRID_WIDTH + 1):
            pygame.draw.line(self.screen, GRAY,
                           (GRID_START_X + x * CELL_SIZE, GRID_START_Y),
                           (GRID_START_X + x * CELL_SIZE, GRID_START_Y + GRID_HEIGHT * CELL_SIZE))
        
        # 绘制网格中的植物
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
                    
                    # 在网格内绘制植物方块（留出2像素边距）
                    rect = pygame.Rect(GRID_START_X + x * CELL_SIZE + 2,
                                     GRID_START_Y + y * CELL_SIZE + 2,
                                     CELL_SIZE - 4, CELL_SIZE - 4)
                    pygame.draw.rect(self.screen, color, rect)
                    
                    # 绘制植物血条（如果血量不满）
                    if health_ratio < 1.0:
                        bar_width = int((CELL_SIZE - 4) * health_ratio)
                        health_bar_rect = pygame.Rect(GRID_START_X + x * CELL_SIZE + 2,
                                                    GRID_START_Y + y * CELL_SIZE + 2,
                                                    bar_width, 3)
                        pygame.draw.rect(self.screen, GREEN, health_bar_rect)
        
        # 绘制植物卡片界面
        font = pygame.font.Font(None, 24)
        for plant_type, rect in self.card_rects.items():
            color = PLANT_COLORS[plant_type]
            pygame.draw.rect(self.screen, color, rect)      # 填充卡片颜色
            pygame.draw.rect(self.screen, BLACK, rect, 2)   # 绘制卡片边框
            
            # 在卡片上显示植物价格
            cost_text = font.render(str(PLANT_COSTS[plant_type]), True, BLACK)
            self.screen.blit(cost_text, (rect.x + 5, rect.y + 5))
        
        # 显示当前阳光点数和分数
        sun_text = font.render(f"Sun: {self.sun_points}", True, BLACK)
        score_text = font.render(f"Score: {self.score}", True, BLACK)
        self.screen.blit(sun_text, (10, 250))
        self.screen.blit(score_text, (10, 280))
        
        # 绘制正在拖拽的植物
        if self.dragging and self.selected_plant:
            color = PLANT_COLORS[self.selected_plant]
            pygame.draw.rect(self.screen, color, 
                           (self.drag_pos[0] - 20, self.drag_pos[1] - 20, 40, 40))
        
        # 绘制僵尸
        for zombie in self.zombies:
            # 如果僵尸正在吃植物，绘制不同的颜色
            zombie_color = (255, 100, 100) if zombie['eating'] else RED
            
            # 绘制僵尸圆形
            pygame.draw.circle(self.screen, zombie_color, 
                             (int(zombie['x']), int(zombie['y'])), 15)
            
            # 绘制僵尸血条
            health_ratio = zombie['health'] / zombie['max_health']  # 计算血量比例
            health_width = int(30 * health_ratio)  # 血条宽度
            # 绘制红色血条
            pygame.draw.rect(self.screen, RED,
                           (zombie['x'] - 15, zombie['y'] - 25, health_width, 5))
            # 绘制血条边框
            pygame.draw.rect(self.screen, BLACK,
                           (zombie['x'] - 15, zombie['y'] - 25, 30, 5), 1)
        
        # 绘制子弹
        for bullet in self.bullets:
            pygame.draw.circle(self.screen, BLUE, 
                             (int(bullet['x']), int(bullet['y'])), 3)
        
        pygame.display.flip()  # 更新显示
    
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
            
            # 根据分数调整僵尸生成频率（分数越高，生成越频繁）
            if self.zombie_spawn_timer >= self.next_zombie_spawn:
                self.spawn_zombie()
                self.zombie_spawn_timer = 0
                # 基础间隔减去分数奖励，但最小间隔为60帧（1秒）
                base_min = max(1, 200 - self.score * 20)  # 每5分减少5帧
                base_max = max(120, 300 - self.score * 20)  # 每5分减少5帧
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
            
            # 绘制游戏画面
            self.draw()
            self.clock.tick(60)  # 限制帧率为60FPS
        
        # 游戏结束，退出pygame
        pygame.quit()
        sys.exit()

# 程序入口点
if __name__ == "__main__":
    game = Game()  # 创建游戏实例
    game.run()     # 运行游戏
