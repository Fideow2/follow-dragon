from .constants import *

def get_grid_pos(mouse_pos):
    """将鼠标位置转换为网格坐标"""
    x, y = mouse_pos
    grid_x = (x - GRID_START_X) // CELL_SIZE  # 计算网格X坐标
    grid_y = (y - GRID_START_Y) // CELL_SIZE  # 计算网格Y坐标

    # 检查坐标是否在有效范围内
    if 0 <= grid_x < GRID_WIDTH and 0 <= grid_y < GRID_HEIGHT:
        return grid_x, grid_y
    return None
