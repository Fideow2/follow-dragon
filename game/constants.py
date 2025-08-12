# 游戏常量
WINDOW_WIDTH = 1200  # 窗口宽度
WINDOW_HEIGHT = 600  # 窗口高度
GRID_WIDTH = 20      # 网格宽度（格子数）
GRID_HEIGHT = 12     # 网格高度（格子数）
CELL_SIZE = 40       # 每个格子的像素大小
GRID_START_X = 200   # 网格起始X坐标
GRID_START_Y = 100   # 网格起始Y坐标

# 颜色定义
WHITE = (255, 255, 255)       # 白色
BLACK = (0, 0, 0)             # 黑色
GREEN = (34, 139, 34)         # 森林绿 - 豌豆射手
YELLOW = (255, 215, 0)        # 金黄色 - 向日葵
BROWN = (160, 82, 45)         # 马鞍棕 - 坚果
RED = (220, 20, 60)           # 深红色 - 僵尸
BLUE = (30, 144, 255)         # 道奇蓝 - 子弹
GRAY = (128, 128, 128)        # 灰色 - 网格线
LIGHT_GRAY = (200, 200, 200)  # 浅灰色
DARK_GREEN = (0, 100, 0)      # 深绿色
LIGHT_GREEN = (144, 238, 144) # 浅绿色
ORANGE = (255, 165, 0)        # 橙色
PURPLE = (138, 43, 226)       # 紫色
DARK_GRAY = (64, 64, 64)      # 深灰色
LIGHT_BLUE = (173, 216, 230)  # 浅蓝色

# 植物类型常量
PEASHOOTER = 1  # 豌豆射手
SUNFLOWER = 2   # 向日葵
WALNUT = 3      # 坚果

# 植物名称
PLANT_NAMES = {
    PEASHOOTER: "Peashooter", 
    SUNFLOWER: "Sunflower", 
    WALNUT: "Walnut"
}

# 植物价格表
PLANT_COSTS = {PEASHOOTER: 100, SUNFLOWER: 50, WALNUT: 50}

# 植物颜色表
PLANT_COLORS = {PEASHOOTER: GREEN, SUNFLOWER: YELLOW, WALNUT: BROWN}

# 植物选择快捷键
PLANT_HOTKEYS = {
    1: PEASHOOTER,
    2: SUNFLOWER, 
    3: WALNUT
}

# 重力方向常量（简化为上下两个方向）
GRAVITY_DOWN = 1    # 向下（正值）
GRAVITY_UP = -1     # 向上（负值）

# 重力切换快捷键
GRAVITY_HOTKEYS = {
    'w': GRAVITY_UP,
    's': GRAVITY_DOWN
}
