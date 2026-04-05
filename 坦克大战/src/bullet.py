import pygame
from resource_manager import ResourceManager


class Bullet(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.rm = ResourceManager()
        
        self.bullet_up = self.rm.load_image('image/bullet_up.png')
        self.bullet_down = self.rm.load_image('image/bullet_down.png')
        self.bullet_left = self.rm.load_image('image/bullet_left.png')
        self.bullet_right = self.rm.load_image('image/bullet_right.png')

        self.dir_x, self.dir_y = 0, 0
        self.speed = 6
        self.life = False
        self.strong = False
        self.max_lifetime = 120
        self.lifetime = 0

        self.bullet = self.bullet_up
        self.rect = self.bullet.get_rect()
        self.rect.left, self.rect.top = 3 + 12 * 24, 3 + 24 * 24

    def reset(self):
        self.life = False
        self.lifetime = 0
        self.strong = False
        self.speed = 6
        self.dir_x, self.dir_y = 0, 0

    def change_image(self, dir_x, dir_y):
        self.dir_x, self.dir_y = dir_x, dir_y
        if self.dir_x == 0 and self.dir_y == -1:
            self.bullet = self.bullet_up
        elif self.dir_x == 0 and self.dir_y == 1:
            self.bullet = self.bullet_down
        elif self.dir_x == -1 and self.dir_y == 0:
            self.bullet = self.bullet_left
        elif self.dir_x == 1 and self.dir_y == 0:
            self.bullet = self.bullet_right
        self.rect = self.bullet.get_rect()

    def move(self):
        if not self.life:
            return

        self.rect = self.rect.move(self.speed * self.dir_x, self.speed * self.dir_y)
        self.lifetime += 1

        if self.lifetime >= self.max_lifetime:
            self.life = False
            return

        if self.rect.top < 3 or self.rect.bottom > 630 - 3 or \
           self.rect.left < 3 or self.rect.right > 630 - 3:
            self.life = False


class BulletPool:
    def __init__(self, max_size=20):
        self.pool = []
        self.active_bullets = []
        self.max_size = max_size
        self.rm = ResourceManager()

    def get_bullet(self):
        if self.pool:
            bullet = self.pool.pop()
            bullet.reset()
            return bullet
        if len(self.active_bullets) < self.max_size:
            return Bullet()
        return None

    def release_bullet(self, bullet):
        if bullet in self.active_bullets:
            self.active_bullets.remove(bullet)
        bullet.reset()
        self.pool.append(bullet)

    def update(self):
        for bullet in self.active_bullets[:]:
            if bullet.life:
                bullet.move()
            if not bullet.life:
                self.release_bullet(bullet)

    def add_active(self, bullet):
        if bullet not in self.active_bullets:
            self.active_bullets.append(bullet)
