# -*- coding: utf-8 -*-

import pygame
import bulletClass
from utils import (
    load_image, check_boundary, predict_collision, check_current_collision, resolve_overlap,
    SCREEN_WIDTH, SCREEN_HEIGHT, TANK_SIZE, BASE_OFFSET
)

class MyTank(pygame.sprite.Sprite):
    def __init__(self, playerNumber):
        pygame.sprite.Sprite.__init__(self)
        
        self.alive = True
        self.life = 3
        self.level = 0
        self.protected = False
        self.protection_time = 0
        
        if playerNumber == 1:
            self.tank_L0_image = load_image("tank_T1_0.png")
            self.tank_L1_image = load_image("tank_T1_1.png")
            self.tank_L2_image = load_image("tank_T1_2.png")
        if playerNumber == 2:
            self.tank_L0_image = load_image("tank_T2_0.png")
            self.tank_L1_image = load_image("tank_T2_1.png")
            self.tank_L2_image = load_image("tank_T2_2.png")
        
        self.tank = self.tank_L0_image
        
        self.tank_R0 = self.tank.subsurface((0, 0), (TANK_SIZE, TANK_SIZE))
        self.tank_R1 = self.tank.subsurface((TANK_SIZE, 0), (TANK_SIZE, TANK_SIZE))
        self.rect = self.tank_R0.get_rect()
        
        self.playerNumber = playerNumber
        if playerNumber == 1:
            self.rect.left, self.rect.top = BASE_OFFSET + 24 * 8, BASE_OFFSET + 24 * 24
        if playerNumber == 2:
            self.rect.left, self.rect.top = BASE_OFFSET + 24 * 16, BASE_OFFSET + 24 * 24
        
        self.speed = 3
        self.dir_x, self.dir_y = 0, -1
        self.bulletNotCooling = True
        self.bullet_cooldown_time = 0
        self.bullet = bulletClass.Bullet()
    
    def reset_position(self):
        if self.playerNumber == 1:
            self.rect.left, self.rect.top = BASE_OFFSET + 24 * 8, BASE_OFFSET + 24 * 24
        if self.playerNumber == 2:
            self.rect.left, self.rect.top = BASE_OFFSET + 24 * 16, BASE_OFFSET + 24 * 24
        self.dir_x, self.dir_y = 0, -1
        self._update_sprite_images()
    
    def _update_sprite_images(self):
        if self.dir_x == 0 and self.dir_y == -1:
            self.tank_R0 = self.tank.subsurface((0, 0), (TANK_SIZE, TANK_SIZE))
            self.tank_R1 = self.tank.subsurface((TANK_SIZE, 0), (TANK_SIZE, TANK_SIZE))
        elif self.dir_x == 0 and self.dir_y == 1:
            self.tank_R0 = self.tank.subsurface((0, TANK_SIZE), (TANK_SIZE, TANK_SIZE))
            self.tank_R1 = self.tank.subsurface((TANK_SIZE, TANK_SIZE), (TANK_SIZE, TANK_SIZE))
        elif self.dir_x == -1 and self.dir_y == 0:
            self.tank_R0 = self.tank.subsurface((0, TANK_SIZE * 2), (TANK_SIZE, TANK_SIZE))
            self.tank_R1 = self.tank.subsurface((TANK_SIZE, TANK_SIZE * 2), (TANK_SIZE, TANK_SIZE))
        elif self.dir_x == 1 and self.dir_y == 0:
            self.tank_R0 = self.tank.subsurface((0, TANK_SIZE * 3), (TANK_SIZE, TANK_SIZE))
            self.tank_R1 = self.tank.subsurface((TANK_SIZE, TANK_SIZE * 3), (TANK_SIZE, TANK_SIZE))
    
    def shoot(self, bullet_manager=None):
        if bullet_manager:
            return bullet_manager.fire_bullet(self, self.level)
        else:
            self.bullet.life = True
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
                self.bullet.speed = 16
                self.bullet.strong = False
            if self.level == 2:
                self.bullet.speed = 16
                self.bullet.strong = True
            if self.level == 3:
                self.bullet.speed = 48
                self.bullet.strong = True
            return self.bullet
    
    def levelUp(self):
        if self.level < 3:
            self.level += 1
        self._update_tank_image()
    
    def levelDown(self):
        if self.level > 0:
            self.level -= 1
        self._update_tank_image()
    
    def _update_tank_image(self):
        if self.level == 0:
            self.tank = self.tank_L0_image
            self.bullet.speed = 6
            self.bullet.strong = False
        elif self.level == 1:
            self.tank = self.tank_L1_image
        elif self.level >= 2:
            self.tank = self.tank_L2_image
        self._update_sprite_images()
    
    def take_damage(self):
        if self.protected:
            return False
        
        self.life -= 1
        if self.life <= 0:
            self.alive = False
            return True
        
        self.levelDown()
        self.reset_position()
        self.protected = True
        self.protection_time = 120
        return False
    
    def update_protection(self):
        if self.protected:
            self.protection_time -= 1
            if self.protection_time <= 0:
                self.protected = False
    
    def check_overlap(self, *groups):
        return check_current_collision(self, *groups)[0]
    
    def resolve_overlap(self, *groups):
        return resolve_overlap(self, *groups)
    
    def _try_move(self, dx, dy, *groups):
        collided, _ = predict_collision(self, dx, dy, *groups)
        if collided:
            return True
        
        test_rect = self.rect.move(dx, dy)
        in_bounds, _ = check_boundary(test_rect)
        if not in_bounds:
            return True
        
        self.rect = test_rect
        return False
    
    def moveUp(self, tankGroup, brickGroup, ironGroup):
        old_dir_x, old_dir_y = self.dir_x, self.dir_y
        self.dir_x, self.dir_y = 0, -1
        
        if old_dir_x != self.dir_x or old_dir_y != self.dir_y:
            self._update_sprite_images()
            return True
        
        return self._try_move(0, -self.speed, tankGroup, brickGroup, ironGroup)
    
    def moveDown(self, tankGroup, brickGroup, ironGroup):
        old_dir_x, old_dir_y = self.dir_x, self.dir_y
        self.dir_x, self.dir_y = 0, 1
        
        if old_dir_x != self.dir_x or old_dir_y != self.dir_y:
            self._update_sprite_images()
            return True
        
        return self._try_move(0, self.speed, tankGroup, brickGroup, ironGroup)
    
    def moveLeft(self, tankGroup, brickGroup, ironGroup):
        old_dir_x, old_dir_y = self.dir_x, self.dir_y
        self.dir_x, self.dir_y = -1, 0
        
        if old_dir_x != self.dir_x or old_dir_y != self.dir_y:
            self._update_sprite_images()
            return True
        
        return self._try_move(-self.speed, 0, tankGroup, brickGroup, ironGroup)
    
    def moveRight(self, tankGroup, brickGroup, ironGroup):
        old_dir_x, old_dir_y = self.dir_x, self.dir_y
        self.dir_x, self.dir_y = 1, 0
        
        if old_dir_x != self.dir_x or old_dir_y != self.dir_y:
            self._update_sprite_images()
            return True
        
        return self._try_move(self.speed, 0, tankGroup, brickGroup, ironGroup)
