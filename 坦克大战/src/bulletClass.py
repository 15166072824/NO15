import pygame
import os


def load_image(path):
    """安全加载图片资源"""
    try:
        # 确保路径存在
        if not os.path.exists(path):
            print(f"警告: 图片文件不存在: {path}")
            # 创建一个默认的红色方块作为占位符
            surface = pygame.Surface((8, 8))
            surface.fill((255, 0, 0))
            return surface
        # 加载图片
        image = pygame.image.load(path)
        return image
    except Exception as e:
        print(f"错误: 加载图片 {path} 时出错: {e}")
        # 创建一个默认的红色方块作为占位符
        surface = pygame.Surface((8, 8))
        surface.fill((255, 0, 0))
        return surface


class Bullet(pygame.sprite.Sprite):
    def __init__(self):
        pygame.sprite.Sprite.__init__(self)
        
        self.bullet_up = load_image(r"..\image\bullet_up.png")
        self.bullet_down = load_image(r"..\image\bullet_down.png")
        self.bullet_left = load_image(r"..\image\bullet_left.png")
        self.bullet_right = load_image(r"..\image\bullet_right.png")

        # 子弹属性   速度   生命   强度
        self.dir_x, self.dir_y = 0, 0
        self.speed  = 6
        self.life   = False
        self.strong = False
        self.owner  = None  # 记录子弹的发射者

        self.bullet = self.bullet_up
        self.rect = self.bullet.get_rect()
        self.rect.left, self.rect.top = 3 + 12 * 24, 3 + 24 * 24
    
    def changeImage(self, dir_x, dir_y):
        self.dir_x, self.dir_y = dir_x, dir_y
        if self.dir_x == 0 and self.dir_y == -1:
            self.bullet = self.bullet_up
        elif self.dir_x == 0 and self.dir_y == 1:
            self.bullet = self.bullet_down
        elif self.dir_x == -1 and self.dir_y == 0:
            self.bullet = self.bullet_left
        elif self.dir_x == 1 and self.dir_y == 0:
            self.bullet = self.bullet_right

    def reset(self):
        """重置子弹状态"""
        self.life = False
        self.strong = False
        self.owner = None
        self.rect.left, self.rect.top = 3 + 12 * 24, 3 + 24 * 24

    def move(self):
        if not self.life:
            return False
        
        self.rect = self.rect.move(self.speed * self.dir_x, self.speed * self.dir_y)
                
        # 碰撞边界
        if self.rect.top < 3 or self.rect.bottom > 630 - 3 or self.rect.left < 3 or self.rect.right > 630 - 3:
            self.life = False
        
        return self.life


class BulletPool:
    """子弹对象池"""
    def __init__(self, size=20):
        self.pool = []
        self.size = size
        # 初始化对象池
        for _ in range(size):
            self.pool.append(Bullet())
    
    def get_bullet(self):
        """从对象池获取一个子弹对象"""
        if self.pool:
            return self.pool.pop()
        else:
            # 如果对象池为空，创建新的子弹对象
            return Bullet()
    
    def return_bullet(self, bullet):
        """将子弹对象返回对象池"""
        if len(self.pool) < self.size:
            bullet.reset()
            self.pool.append(bullet)
        else:
            # 如果对象池已满，销毁多余的子弹对象
            del bullet
        