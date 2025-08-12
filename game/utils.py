from .constants import *

from .constants import *

def get_grid_pos(mouse_pos):
    """将鼠标位置转换为网格坐标"""
    x, y = mouse_pos
    grid_x = (x - GRID_START_X) // CELL_SIZE
    grid_y = (y - GRID_START_Y) // CELL_SIZE
    
    if 0 <= grid_x < GRID_WIDTH and 0 <= grid_y < GRID_HEIGHT:
        return grid_x, grid_y
    return None

def get_support_position(grid_x, grid_y, gravity_direction):
    """根据重力方向获取支撑位置"""
    if gravity_direction > 0:  # 向下重力
        support_x = grid_x
        support_y = grid_y + 1
    else:  # 向上重力
        support_x = grid_x
        support_y = grid_y - 1
    return support_x, support_y

def is_valid_grid_position(grid_x, grid_y):
    """检查网格位置是否有效"""
    return 0 <= grid_x < GRID_WIDTH and 0 <= grid_y < GRID_HEIGHT

def is_edge_position(grid_x, grid_y, gravity_direction):
    """检查是否是重力方向的边缘位置（无法继续掉落）"""
    if gravity_direction > 0:  # 向下重力
        return grid_y >= GRID_HEIGHT - 1
    else:  # 向上重力
        return grid_y <= 0
