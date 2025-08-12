import unittest
import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game import Game
from game.constants import *
from game.entities import Zombie, Bullet

class TestGameStructure(unittest.TestCase):
    
    def test_game_import(self):
        """测试Game类是否可以正确导入"""
        self.assertTrue(Game)
    
    def test_constants_import(self):
        """测试常量是否可以正确导入"""
        self.assertEqual(PEASHOOTER, 1)
        self.assertEqual(SUNFLOWER, 2)
        self.assertEqual(WALNUT, 3)
    
    def test_entities_import(self):
        """测试实体类是否可以正确导入"""
        zombie = Zombie(100, 100, 0)
        bullet = Bullet(50, 50)
        
        self.assertEqual(zombie.x, 100)
        self.assertEqual(zombie.y, 100)
        self.assertEqual(bullet.x, 50)
        self.assertEqual(bullet.y, 50)

if __name__ == '__main__':
    unittest.main()
