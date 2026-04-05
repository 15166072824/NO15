import pygame
import bulletClass
import os


def load_image(path):
    """安全加载图片资源"""
    try:
        # 确保路径存在
        if not os.path.exists(path):
            print(f"警告: 图片文件不存在: {path}")
            # 创建一个默认的红色方块作为占位符
            surface = pygame.Surface((48, 48))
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
        surface = pygame.Surface((48, 48))
        surface.fill((255, 0, 0))
        return surface


tank_T1_0 = r"..\image\tank_T1_0.png"
tank_T1_1 = r"..\image\tank_T1_1.png"
tank_T1_2 = r"..\image\tank_T1_2.png"
tank_T2_0 = r"..\image\tank_T2_0.png"
tank_T2_1 = r"..\image\tank_T2_1.png"
tank_T2_2 = r"..\image\tank_T2_2.png"

       

class MyTank(pygame.sprite.Sprite):
    def __init__(self, playerNumber, bullet_pool=None):
        pygame.sprite.Sprite.__init__(self)
        
        # 玩家编号   坦克的等级
        if playerNumber == 1:
            self.tank_L0_image = load_image(tank_T1_0)
            self.tank_L1_image = load_image(tank_T1_1)
            self.tank_L2_image = load_image(tank_T1_2)
        if playerNumber == 2:
            self.tank_L0_image = load_image(tank_T2_0)
            self.tank_L1_image = load_image(tank_T2_1)
            self.tank_L2_image = load_image(tank_T2_2)
        self.level = 0
        
        # 初始坦克为0级
        self.tank = self.tank_L0_image
        
        # 移动中的坦克图片
        self.tank_R0 = self.tank.subsurface((0, 0),(48, 48))
        self.tank_R1 = self.tank.subsurface((48, 0),(48, 48))
        self.rect = self.tank_R0.get_rect()
        if playerNumber == 1:
            self.rect.left, self.rect.top = 3 + 24 * 8, 3 + 24 * 24 
        if playerNumber == 2:
            self.rect.left, self.rect.top = 3 + 24 * 16, 3 + 24 * 24 
        
        # 坦克属性   速度   方向   生命   子弹冷却
        self.speed = 3
        self.dir_x, self.dir_y = 0, -1
        self.life = 3
        self.alive = True  # 死亡标记
        self.bulletNotCooling = True
        self.bullet_pool = bullet_pool
        self.bullet = bulletClass.Bullet() if bullet_pool is None else bullet_pool.get_bullet()
        #self.bullet.rect.left, self.bullet.rect.right = 3 + 12 * 24, 3 + 24 * 24
    
    def shoot(self):
        # 发射子弹
        if not self.bulletNotCooling:
            return
        
        # 如果子弹池存在且当前子弹已存在，先回收
        if self.bullet_pool and self.bullet:
            self.bullet_pool.return_bullet(self.bullet)
        
        # 从对象池获取新子弹
        self.bullet = self.bullet_pool.get_bullet() if self.bullet_pool else bulletClass.Bullet()
        
        self.bullet.life = True
        self.bullet.owner = self
        self.bullet.changeImage(self.dir_x, self.dir_y)
        
        if self.dir_x == 0 and self.dir_y == -1:
            self.bullet.rect.left = self.rect.left + 20
            self.bullet.rect.bottom = self.rect.top + 1
        elif self.dir_x == 0 and self.dir_y == 1:
            self.bullet.rect.left = self.rect.left + 20
            self.bullet.rect.top = self.rect.bottom - 1
        elif self.dir_x == -1 and self.dir_y == 0:
            self.bullet.rect.right = self.rect.left - 1
            self.bullet.rect.top = self.rect.top + 20
        elif self.dir_x == 1 and self.dir_y == 0:
            self.bullet.rect.left = self.rect.right + 1
            self.bullet.rect.top = self.rect.top + 20
        
        if self.level == 1:
            self.bullet.speed  = 16
            self.bullet.strong = False
        elif self.level == 2:
            self.bullet.speed  = 16
            self.bullet.strong = True
        elif self.level == 3:
            self.bullet.speed  = 48
            self.bullet.strong = True
        
        self.bulletNotCooling = False
        
    
    def levelUp(self):
        if self.level < 2:
            self.level += 1
        if self.level == 0:
            self.tank = self.tank_L0_image
        if self.level == 1:
            self.tank = self.tank_L1_image
        if self.level == 2:
            self.tank = self.tank_L2_image
        if self.level == 3:
            self.tank = self.tank_L2_image
            
    def levelDown(self):
        if self.level > 0:
            self.level -= 1
        if self.level == 0:
            self.tank = self.tank_L0_image
            self.bullet.speed  = 6
            self.bullet.strong = False
        if self.level == 1:
            self.tank = self.tank_L1_image
        if self.level == 2:
            self.tank = self.tank_L2_image
        
        
    # ����True ����������ײ
    def moveUp(self, tankGroup, brickGroup, ironGroup):
        # 先保存当前位置
        original_rect = self.rect.copy()
        # 计算新位置
        new_rect = self.rect.move(self.speed * 0, self.speed * -1)
        
        # 更新方向和图像
        self.tank_R0 = self.tank.subsurface((0, 0),(48, 48))
        self.tank_R1 = self.tank.subsurface((48, 0),(48, 48))
        self.dir_x, self.dir_y = 0, -1
        
        # 边界检测
        if new_rect.top < 3:
            return True
        
        # 碰撞检测
        self.rect = new_rect
        if pygame.sprite.spritecollide(self, brickGroup, False, None) \
            or pygame.sprite.spritecollide(self, ironGroup, False, None):
            self.rect = original_rect
            return True
        
        # 坦克碰撞检测（排除自身）
        collisions = pygame.sprite.spritecollide(self, tankGroup, False, None)
        for tank in collisions:
            if tank != self:
                self.rect = original_rect
                return True
        
        return False
    
    def moveDown(self, tankGroup, brickGroup, ironGroup):
        original_rect = self.rect.copy()
        new_rect = self.rect.move(self.speed * 0, self.speed * 1)
        
        self.tank_R0 = self.tank.subsurface((0, 48),(48, 48))
        self.tank_R1 = self.tank.subsurface((48, 48),(48, 48))
        self.dir_x, self.dir_y = 0, 1
        
        if new_rect.bottom > 630 - 3:
            return True
        
        self.rect = new_rect
        if pygame.sprite.spritecollide(self, brickGroup, False, None) \
            or pygame.sprite.spritecollide(self, ironGroup, False, None):
            self.rect = original_rect
            return True
        
        collisions = pygame.sprite.spritecollide(self, tankGroup, False, None)
        for tank in collisions:
            if tank != self:
                self.rect = original_rect
                return True
        
        return False
    
    def moveLeft(self, tankGroup, brickGroup, ironGroup):
        original_rect = self.rect.copy()
        new_rect = self.rect.move(self.speed * -1, self.speed * 0)
        
        self.tank_R0 = self.tank.subsurface((0, 96),(48, 48))
        self.tank_R1 = self.tank.subsurface((48, 96),(48, 48))
        self.dir_x, self.dir_y = -1, 0
        
        if new_rect.left < 3:
            return True
        
        self.rect = new_rect
        if pygame.sprite.spritecollide(self, brickGroup, False, None) \
            or pygame.sprite.spritecollide(self, ironGroup, False, None):
            self.rect = original_rect
            return True
        
        collisions = pygame.sprite.spritecollide(self, tankGroup, False, None)
        for tank in collisions:
            if tank != self:
                self.rect = original_rect
                return True
        
        return False
    
    def moveRight(self, tankGroup, brickGroup, ironGroup):
        original_rect = self.rect.copy()
        new_rect = self.rect.move(self.speed * 1, self.speed * 0)
        
        self.tank_R0 = self.tank.subsurface((0, 144),(48, 48))
        self.tank_R1 = self.tank.subsurface((48, 144),(48, 48))
        self.dir_x, self.dir_y = 1, 0
        
        if new_rect.right > 630 - 3:
            return True
        
        self.rect = new_rect
        if pygame.sprite.spritecollide(self, brickGroup, False, None) \
            or pygame.sprite.spritecollide(self, ironGroup, False, None):
            self.rect = original_rect
            return True
        
        collisions = pygame.sprite.spritecollide(self, tankGroup, False, None)
        for tank in collisions:
            if tank != self:
                self.rect = original_rect
                return True
        
        return False