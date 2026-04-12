# -*- coding: utf-8 -*-

import pygame
from utils import (
    load_image, check_boundary, SCREEN_WIDTH, SCREEN_HEIGHT,
    TANK_SIZE, BULLET_SIZE, BASE_OFFSET
)

class Bullet(pygame.sprite.Sprite):
    def __init__(self):
        pygame.sprite.Sprite.__init__(self)
        
        self.bullet_up = load_image("bullet_up.png")
        self.bullet_down = load_image("bullet_down.png")
        self.bullet_left = load_image("bullet_left.png")
        self.bullet_right = load_image("bullet_right.png")

        self.dir_x, self.dir_y = 0, 0
        self.speed = 6
        self.life = False
        self.strong = False
        self.owner = None

        self.bullet = self.bullet_up
        self.rect = self.bullet.get_rect()
        self.rect.left, self.rect.top = 0, 0
    
    def reset(self):
        self.dir_x, self.dir_y = 0, 0
        self.speed = 6
        self.life = False
        self.strong = False
        self.owner = None
        self.bullet = self.bullet_up
    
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
    
    def move(self):
        if not self.life:
            return
        
        self.rect = self.rect.move(self.speed * self.dir_x,
                                   self.speed * self.dir_y)
        
        in_bounds, _ = check_boundary(self.rect)
        if not in_bounds:
            self.life = False

class BulletManager:
    def __init__(self):
        self.bullets = pygame.sprite.Group()
        self._bullet_pool = []
        self._max_pool_size = 20
    
    def _create_bullet(self):
        return Bullet()
    
    def acquire_bullet(self):
        if self._bullet_pool:
            bullet = self._bullet_pool.pop()
            bullet.reset()
            return bullet
        return Bullet()
    
    def release_bullet(self, bullet):
        bullet.life = False
        if bullet in self.bullets:
            self.bullets.remove(bullet)
        if len(self._bullet_pool) < self._max_pool_size:
            self._bullet_pool.append(bullet)
    
    def fire_bullet(self, tank, level=0):
        bullet = self.acquire_bullet()
        bullet.life = True
        bullet.owner = tank
        bullet.changeImage(tank.dir_x, tank.dir_y)
        
        if tank.dir_x == 0 and tank.dir_y == -1:
            bullet.rect.left = tank.rect.left + (TANK_SIZE - BULLET_SIZE) // 2
            bullet.rect.bottom = tank.rect.top
        elif tank.dir_x == 0 and tank.dir_y == 1:
            bullet.rect.left = tank.rect.left + (TANK_SIZE - BULLET_SIZE) // 2
            bullet.rect.top = tank.rect.bottom
        elif tank.dir_x == -1 and tank.dir_y == 0:
            bullet.rect.right = tank.rect.left
            bullet.rect.top = tank.rect.top + (TANK_SIZE - BULLET_SIZE) // 2
        elif tank.dir_x == 1 and tank.dir_y == 0:
            bullet.rect.left = tank.rect.right
            bullet.rect.top = tank.rect.top + (TANK_SIZE - BULLET_SIZE) // 2
        
        if level == 1:
            bullet.speed = 12
            bullet.strong = False
        elif level == 2:
            bullet.speed = 12
            bullet.strong = True
        elif level == 3:
            bullet.speed = 16
            bullet.strong = True
        else:
            bullet.speed = 8
            bullet.strong = False
        
        self.bullets.add(bullet)
        return bullet
    
    def update(self):
        bullets_to_remove = []
        for bullet in self.bullets:
            if bullet.life:
                bullet.move()
            if not bullet.life:
                bullets_to_remove.append(bullet)
        
        for bullet in bullets_to_remove:
            self.release_bullet(bullet)
    
    def draw(self, screen):
        for bullet in self.bullets:
            if bullet.life:
                screen.blit(bullet.bullet, bullet.rect)
    
    def get_all_bullets(self):
        return [b for b in self.bullets if b.life]
