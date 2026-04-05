import pygame
import random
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



class EnemyTank(pygame.sprite.Sprite):
    def __init__(self, x = None, kind = None, isred = None, bullet_pool=None):
        pygame.sprite.Sprite.__init__(self)
        
        # 坦克状态
        self.flash = False  # 是否显示
        self.times = 90     # 出现动画时间
        self.alive = True   # 是否存活
        
        # AI状态机
        self.state = "spawn"  # spawn, move, attack, dead
        self.state_timer = 0
        self.move_timer = 0
        self.attack_timer = 0
        
        # 属性:坦克种类      
        self.kind = kind
        if not kind:
            self.kind = random.choice([1, 2, 3, 4])     
            
        # 选择对应坦克图片        
        if self.kind == 1:
            self.enemy_x_0 = load_image(r"..\image\enemy_1_0.png")
            self.enemy_x_3 = load_image(r"..\image\enemy_1_3.png")
        if self.kind == 2:
            self.enemy_x_0 = load_image(r"..\image\enemy_2_0.png")
            self.enemy_x_3 = load_image(r"..\image\enemy_2_3.png")
        if self.kind == 3:
            self.enemy_x_0 = load_image(r"..\image\enemy_3_1.png")
            self.enemy_x_3 = load_image(r"..\image\enemy_3_0.png")
        if self.kind == 4:
            self.enemy_x_0 = load_image(r"..\image\enemy_4_0.png")
            self.enemy_x_3 = load_image(r"..\image\enemy_4_3.png")
        self.enemy_3_0 = load_image(r"..\image\enemy_3_0.png")
        self.enemy_3_2 = load_image(r"..\image\enemy_3_2.png")
        
        
        # 属性:是否红色坦克
        self.isred = isred
        if isred is None:
            self.isred = random.choice((True, False, False, False, False))
        if self.isred:
            self.tank = self.enemy_x_3
        else:
            self.tank = self.enemy_x_0
        # 属性:坦克位置
        self.x = x
        if not self.x:
            self.x = random.choice([1, 2, 3])
        self.x -= 1
        
        # 移动中的坦克图片
        self.tank_R0 = self.tank.subsurface(( 0, 48), (48, 48))
        self.tank_R1 = self.tank.subsurface((48, 48), (48, 48))
        self.rect = self.tank_R0.get_rect()
        self.rect.left, self.rect.top = 3 + self.x * 12 * 24, 3 + 0 * 24
        
        # 坦克属性   速度   方向   生命   子弹冷却
        self.speed = 1
        self.dir_x, self.dir_y = 0, 1
        self.life = 1
        self.bulletNotCooling = True
        self.bullet_pool = bullet_pool
        self.bullet = bulletClass.Bullet() if bullet_pool is None else bullet_pool.get_bullet()
        
        # 每种坦克不同的属性
        if self.kind == 2:
            self.speed = 3
        if self.kind == 3:
            self.life = 3
        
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
        
        self.bulletNotCooling = False
    
    def update_state(self):
        """更新AI状态"""
        self.state_timer += 1
        
        if self.state == "spawn":
            if self.times <= 0:
                self.flash = True
                self.state = "move"
                self.state_timer = 0
                self.move_timer = 0
        
        elif self.state == "move":
            self.move_timer += 1
            # 随机切换到攻击状态
            if random.random() < 0.02 or self.move_timer > 300:
                self.state = "attack"
                self.state_timer = 0
                self.attack_timer = 0
        
        elif self.state == "attack":
            self.attack_timer += 1
            # 攻击一段时间后回到移动状态
            if self.attack_timer > 100:
                self.state = "move"
                self.state_timer = 0
                self.move_timer = 0
        
        elif self.state == "dead":
            # 处理死亡逻辑
            pass
    
    def move(self, tankGroup, brickGroup, ironGroup, mytankGroup=None):
        """移动逻辑，根据AI状态执行不同行为"""
        # 更新状态
        self.update_state()
        
        if self.state != "move" and self.state != "attack":
            return
        
        # 攻击状态下尝试攻击玩家
        if self.state == "attack" and mytankGroup:
            # 简单的攻击逻辑：如果玩家在同一行或列，且没有障碍物，就发射子弹
            for mytank in mytankGroup:
                # 检查是否在同一行或列
                if self.rect.left < mytank.rect.right and self.rect.right > mytank.rect.left:
                    # 同一行，尝试上下攻击
                    if self.dir_y != 0:
                        # 检查是否有障碍物
                        has_obstacle = False
                        for brick in brickGroup:
                            if brick.rect.left < max(self.rect.left, mytank.rect.left) and \
                               brick.rect.right > min(self.rect.right, mytank.rect.right) and \
                               brick.rect.top < max(self.rect.top, mytank.rect.top) and \
                               brick.rect.bottom > min(self.rect.bottom, mytank.rect.bottom):
                                has_obstacle = True
                                break
                        for iron in ironGroup:
                            if iron.rect.left < max(self.rect.left, mytank.rect.left) and \
                               iron.rect.right > min(self.rect.right, mytank.rect.right) and \
                               iron.rect.top < max(self.rect.top, mytank.rect.top) and \
                               iron.rect.bottom > min(self.rect.bottom, mytank.rect.bottom):
                                has_obstacle = True
                                break
                        if not has_obstacle:
                            # 调整方向并射击
                            if mytank.rect.top < self.rect.top:
                                self.dir_x, self.dir_y = 0, -1
                            else:
                                self.dir_x, self.dir_y = 0, 1
                            self.shoot()
                            break
                elif self.rect.top < mytank.rect.bottom and self.rect.bottom > mytank.rect.top:
                    # 同一列，尝试左右攻击
                    if self.dir_x != 0:
                        # 检查是否有障碍物
                        has_obstacle = False
                        for brick in brickGroup:
                            if brick.rect.left < max(self.rect.left, mytank.rect.left) and \
                               brick.rect.right > min(self.rect.right, mytank.rect.right) and \
                               brick.rect.top < max(self.rect.top, mytank.rect.top) and \
                               brick.rect.bottom > min(self.rect.bottom, mytank.rect.bottom):
                                has_obstacle = True
                                break
                        for iron in ironGroup:
                            if iron.rect.left < max(self.rect.left, mytank.rect.left) and \
                               iron.rect.right > min(self.rect.right, mytank.rect.right) and \
                               iron.rect.top < max(self.rect.top, mytank.rect.top) and \
                               iron.rect.bottom > min(self.rect.bottom, mytank.rect.bottom):
                                has_obstacle = True
                                break
                        if not has_obstacle:
                            # 调整方向并射击
                            if mytank.rect.left < self.rect.left:
                                self.dir_x, self.dir_y = -1, 0
                            else:
                                self.dir_x, self.dir_y = 1, 0
                            self.shoot()
                            break
        
        # 移动逻辑
        original_rect = self.rect.copy()
        new_rect = self.rect.move(self.speed * self.dir_x, self.speed * self.dir_y)
        
        # 更新方向和图像
        if self.dir_x == 0 and self.dir_y == -1:
            self.tank_R0 = self.tank.subsurface(( 0, 0),(48, 48))
            self.tank_R1 = self.tank.subsurface((48, 0),(48, 48))
        elif self.dir_x == 0 and self.dir_y == 1:
            self.tank_R0 = self.tank.subsurface(( 0, 48),(48, 48))
            self.tank_R1 = self.tank.subsurface((48, 48),(48, 48))
        elif self.dir_x == -1 and self.dir_y == 0:
            self.tank_R0 = self.tank.subsurface(( 0, 96),(48, 48))
            self.tank_R1 = self.tank.subsurface((48, 96),(48, 48))
        elif self.dir_x == 1 and self.dir_y == 0:
            self.tank_R0 = self.tank.subsurface(( 0, 144),(48, 48))
            self.tank_R1 = self.tank.subsurface((48, 144),(48, 48))
        
        # 边界检测
        collision = False
        if new_rect.top < 3:
            collision = True
        elif new_rect.bottom > 630 - 3:
            collision = True
        elif new_rect.left < 3:
            collision = True
        elif new_rect.right > 630 - 3:
            collision = True
        
        # 碰撞检测
        if not collision:
            self.rect = new_rect
            if pygame.sprite.spritecollide(self, brickGroup, False, None) \
                or pygame.sprite.spritecollide(self, ironGroup, False, None):
                collision = True
            else:
                # 坦克碰撞检测（排除自身）
                collisions = pygame.sprite.spritecollide(self, tankGroup, False, None)
                for tank in collisions:
                    if tank != self:
                        collision = True
                        break
        
        # 处理碰撞
        if collision:
            self.rect = original_rect
            # 随机选择新方向，但避免选择相反方向
            opposite_dir = (-self.dir_x, -self.dir_y)
            possible_dirs = [d for d in ([0,1],[0,-1],[1,0],[-1,0]) if d != opposite_dir]
            if possible_dirs:
                self.dir_x, self.dir_y = random.choice(possible_dirs)
            else:
                self.dir_x, self.dir_y = random.choice(([0,1],[0,-1],[1,0],[-1,0]))
