#!/usr/bin/env python3
"""
重力系统测试脚本
测试各种重力方向下的基本功能
"""

from game.constants import *
from game.utils import get_support_position, is_valid_grid_position, is_edge_position

def test_gravity_functions():
    """测试重力相关的工具函数"""
    print("=== 重力系统函数测试 ===")
    
    # 测试向下重力
    print("\n向下重力测试:")
    gravity = GRAVITY_DOWN
    print(f"重力方向: {gravity}")
    
    # 测试网格位置 (5, 5)
    x, y = 5, 5
    support_x, support_y = get_support_position(x, y, gravity)
    print(f"位置 ({x}, {y}) 的支撑位置: ({support_x}, {support_y})")
    print(f"是否是边缘位置: {is_edge_position(x, y, gravity)}")
    
    # 测试边缘位置
    edge_x, edge_y = 5, GRID_HEIGHT - 1
    print(f"位置 ({edge_x}, {edge_y}) 是否是边缘: {is_edge_position(edge_x, edge_y, gravity)}")
    
    # 测试向上重力
    print("\n向上重力测试:")
    gravity = GRAVITY_UP
    print(f"重力方向: {gravity}")
    
    x, y = 5, 5
    support_x, support_y = get_support_position(x, y, gravity)
    print(f"位置 ({x}, {y}) 的支撑位置: ({support_x}, {support_y})")
    
    edge_x, edge_y = 5, 0
    print(f"位置 ({edge_x}, {edge_y}) 是否是边缘: {is_edge_position(edge_x, edge_y, gravity)}")
    
    # 测试向左重力
    print("\n向左重力测试:")
    gravity = GRAVITY_LEFT
    print(f"重力方向: {gravity}")
    
    x, y = 5, 5
    support_x, support_y = get_support_position(x, y, gravity)
    print(f"位置 ({x}, {y}) 的支撑位置: ({support_x}, {support_y})")
    
    edge_x, edge_y = 0, 5
    print(f"位置 ({edge_x}, {edge_y}) 是否是边缘: {is_edge_position(edge_x, edge_y, gravity)}")
    
    # 测试向右重力
    print("\n向右重力测试:")
    gravity = GRAVITY_RIGHT
    print(f"重力方向: {gravity}")
    
    x, y = 5, 5
    support_x, support_y = get_support_position(x, y, gravity)
    print(f"位置 ({x}, {y}) 的支撑位置: ({support_x}, {support_y})")
    
    edge_x, edge_y = GRID_WIDTH - 1, 5
    print(f"位置 ({edge_x}, {edge_y}) 是否是边缘: {is_edge_position(edge_x, edge_y, gravity)}")

def test_plant_placement_logic():
    """测试植物放置逻辑"""
    print("\n=== 植物放置逻辑测试 ===")
    
    # 模拟一个简单的网格
    grid = [[0 for _ in range(5)] for _ in range(5)]
    
    def can_place_plant_test(grid_x, grid_y, gravity_direction):
        """简化的植物放置测试"""
        # 位置必须为空
        if grid[grid_y][grid_x] != 0:
            return False
            
        # 检查是否在重力方向的边缘
        if is_edge_position(grid_x, grid_y, gravity_direction):
            return True
            
        # 其他位置必须有支撑
        support_x, support_y = get_support_position(grid_x, grid_y, gravity_direction)
        if is_valid_grid_position(support_x, support_y):
            return grid[support_y][support_x] != 0
            
        return False
    
    # 测试向下重力的植物放置
    print("向下重力 - 植物放置测试:")
    gravity = GRAVITY_DOWN
    
    # 底层应该可以放置
    print(f"底层 (2, 4) 可以放置: {can_place_plant_test(2, 4, gravity)}")
    
    # 放置一个植物在底层
    grid[4][2] = 1
    print("在底层放置植物后...")
    
    # 上方应该可以放置
    print(f"上方 (2, 3) 可以放置: {can_place_plant_test(2, 3, gravity)}")
    
    # 悬空位置不能放置
    print(f"悬空 (3, 3) 可以放置: {can_place_plant_test(3, 3, gravity)}")

if __name__ == "__main__":
    test_gravity_functions()
    test_plant_placement_logic()
    print("\n=== 测试完成 ===")
    print("现在可以启动游戏，使用 WASD 键切换重力方向！")
