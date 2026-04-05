import pygame
import random
import os


def load_image(path):
    """安全加载图片资源"""
    try:
        # 确保路径存在
        if not os.path.exists(path):
            print(f"警告: 图片文件不存在: {path}")
            # 创建一个默认的红色方块作为占位符
            surface = pygame.Surface((24, 24))
            surface.fill((255, 0, 0))
            return surface
        # 加载图片
        image = pygame.image.load(path)
        if image.get_alpha() is None:
            image = image.convert_alpha()
        return image
    except Exception as e:
        print(f"错误: 加载图片 {path} 时出错: {e}")
        # 创建一个默认的红色方块作为占位符
        surface = pygame.Surface((24, 24))
        surface.fill((255, 0, 0))
        return surface

class Food(pygame.sprite.Sprite):
    def __init__(self):
        
        self.food_boom    = load_image(r"..\image\food_boom.png")
        self.food_clock   = load_image(r"..\image\food_clock.png")
        self.food_gun     = load_image(r"..\image\food_gun.png")
        self.food_iron    = load_image(r"..\image\food_iron.png")
        self.food_protect = load_image(r"..\image\food_protect.png")
        self.food_star    = load_image(r"..\image\food_star.png")
        self.food_tank    = load_image(r"..\image\food_tank.png")     
        self.kind = random.choice([1, 2, 3, 4, 5, 6, 7])
        if self.kind == 1:
            self.image = self.food_boom
        elif self.kind == 2:
            self.image = self.food_clock
        elif self.kind == 3:
            self.image = self.food_gun
        elif self.kind == 4:
            self.image = self.food_iron
        elif self.kind == 5:
            self.image = self.food_protect
        elif self.kind == 6:
            self.image = self.food_star
        elif self.kind == 7:
            self.image = self.food_tank
            
        self.rect = self.image.get_rect()
        self.rect.left = self.rect.top = random.randint(100, 500)
        
        self.life = False
        
    def change(self):
        self.kind = random.choice([1, 2, 3, 4, 5, 6, 7])
        if self.kind == 1:
            self.image = self.food_boom
        elif self.kind == 2:
            self.image = self.food_clock
        elif self.kind == 3:
            self.image = self.food_gun
        elif self.kind == 4:
            self.image = self.food_iron
        elif self.kind == 5:
            self.image = self.food_protect
        elif self.kind == 6:
            self.image = self.food_star
        elif self.kind == 7:
            self.image = self.food_tank
            
        self.rect.left = self.rect.top = random.randint(100, 500)
        self.life = True
        
            