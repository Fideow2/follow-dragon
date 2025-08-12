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
