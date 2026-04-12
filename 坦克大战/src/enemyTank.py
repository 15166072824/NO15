# -*- coding: utf-8 -*-

import pygame
import random
import bulletClass
from utils import (
    load_image, check_boundary, predict_collision, check_current_collision, resolve_overlap,
    SCREEN_WIDTH, SCREEN_HEIGHT, TANK_SIZE, BASE_OFFSET
)

class EnemyTank(pygame.sprite.Sprite):
    def __init__(self, x=None, kind=None, isred=None):
        pygame.sprite.Sprite.__init__(self)
        
        self.flash = False
        self.times = 90
        self.alive = True
        
        self.kind = kind
        if not kind:
            self.kind = random.choice([1, 2, 3, 4])
        
        if self.kind == 1:
            self.enemy_x_0 = load_image("enemy_1_0.png")
            self.enemy_x_3 = load_image("enemy_1_3.png")
        if self.kind == 2:
            self.enemy_x_0 = load_image("enemy_2_0.png")
            self.enemy_x_3 = load_image("enemy_2_3.png")
        if self.kind == 3:
            self.enemy_x_0 = load_image("enemy_3_1.png")
            self.enemy_x_3 = load_image("enemy_3_0.png")
        if self.kind == 4:
            self.enemy_x_0 = load_image("enemy_4_0.png")
            self.enemy_x_3 = load_image("enemy_4_3.png")
        self.enemy_3_0 = load_image("enemy_3_0.png")
        self.enemy_3_2 = load_image("enemy_3_2.png")
        
        self.isred = isred
        if isred is None:
            self.isred = random.choice((True, False, False, False, False))
        if self.isred:
            self.tank = self.enemy_x_3
        else:
            self.tank = self.enemy_x_0
        
        self.x = x
        if not self.x:
            self.x = random.choice([1, 2, 3])
        self.x -= 1
        
        self.tank_R0 = self.tank.subsurface((0, 48), (TANK_SIZE, TANK_SIZE))
        self.tank_R1 = self.tank.subsurface((48, 48), (TANK_SIZE, TANK_SIZE))
        self.rect = self.tank_R0.get_rect()
        self.rect.left, self.rect.top = BASE_OFFSET + self.x * 12 * 24, BASE_OFFSET + 0 * 24
        
        self.speed = 1
        self.dir_x, self.dir_y = 0, 1
        self.life = 1
        self.bulletNotCooling = True
        self.bullet = bulletClass.Bullet()
        self.dirChange = False
        
        self.move_timer = 0
        self.move_duration = random.randint(60, 180)
        self.shoot_timer = 0
        self.shoot_cooldown = random.randint(30, 90)
        
        if self.kind == 2:
            self.speed = 3
        if self.kind == 3:
            self.life = 3
    
    def reset(self):
        self.flash = False
        self.times = 90
        self.alive = True
        self.dir_x, self.dir_y = 0, 1
        self.bulletNotCooling = True
        self.move_timer = 0
        self.move_duration = random.randint(60, 180)
        self.shoot_timer = 0
        self.shoot_cooldown = random.randint(30, 90)
        
        if self.kind == 3:
            self.life = 3
        else:
            self.life = 1
        
        if self.isred:
            self.tank = self.enemy_x_3
        else:
            self.tank = self.enemy_x_0
        
        self._update_sprite_images()
    
    def _update_sprite_images(self):
        if self.dir_x == 0 and self.dir_y == -1:
            self.tank_R0 = self.tank.subsurface((0, 0), (TANK_SIZE, TANK_SIZE))
            self.tank_R1 = self.tank.subsurface((48, 0), (TANK_SIZE, TANK_SIZE))
        elif self.dir_x == 0 and self.dir_y == 1:
            self.tank_R0 = self.tank.subsurface((0, 48), (TANK_SIZE, TANK_SIZE))
            self.tank_R1 = self.tank.subsurface((48, 48), (TANK_SIZE, TANK_SIZE))
        elif self.dir_x == -1 and self.dir_y == 0:
            self.tank_R0 = self.tank.subsurface((0, 96), (TANK_SIZE, TANK_SIZE))
            self.tank_R1 = self.tank.subsurface((48, 96), (TANK_SIZE, TANK_SIZE))
        elif self.dir_x == 1 and self.dir_y == 0:
            self.tank_R0 = self.tank.subsurface((0, 144), (TANK_SIZE, TANK_SIZE))
            self.tank_R1 = self.tank.subsurface((48, 144), (TANK_SIZE, TANK_SIZE))
    
    def shoot(self, bullet_manager=None):
        if bullet_manager:
            return bullet_manager.fire_bullet(self, 0)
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
            return self.bullet
    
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
    
    def _get_available_directions(self, *groups):
        directions = [[0, 1], [0, -1], [1, 0], [-1, 0]]
        available = []
        
        for dir_x, dir_y in directions:
            dx = self.speed * dir_x
            dy = self.speed * dir_y
            collided, _ = predict_collision(self, dx, dy, *groups)
            if not collided:
                test_rect = self.rect.move(dx, dy)
                in_bounds, _ = check_boundary(test_rect)
                if in_bounds:
                    available.append([dir_x, dir_y])
        
        return available
    
    def _change_direction(self, *groups):
        available = self._get_available_directions(*groups)
        
        if available:
            current = [self.dir_x, self.dir_y]
            if current in available and len(available) > 1:
                available.remove(current)
            if available:
                new_dir = random.choice(available)
                self.dir_x, self.dir_y = new_dir[0], new_dir[1]
                self._update_sprite_images()
        
        self.move_timer = 0
        self.move_duration = random.randint(60, 180)
    
    def _can_move_forward(self, *groups):
        dx = self.speed * self.dir_x
        dy = self.speed * self.dir_y
        collided, _ = predict_collision(self, dx, dy, *groups)
        if collided:
            return False
        
        test_rect = self.rect.move(dx, dy)
        in_bounds, _ = check_boundary(test_rect)
        return in_bounds
    
    def move(self, tankGroup, brickGroup, ironGroup):
        if not self.flash:
            return
        
        if self.check_overlap(tankGroup, brickGroup, ironGroup):
            self.resolve_overlap(tankGroup, brickGroup, ironGroup)
        
        self.move_timer += 1
        
        if self.move_timer >= self.move_duration:
            self._change_direction(tankGroup, brickGroup, ironGroup)
        
        if not self._can_move_forward(tankGroup, brickGroup, ironGroup):
            self._change_direction(tankGroup, brickGroup, ironGroup)
            attempts = 0
            while not self._can_move_forward(tankGroup, brickGroup, ironGroup) and attempts < 4:
                self._change_direction(tankGroup, brickGroup, ironGroup)
                attempts += 1
        
        blocked = self._try_move(
            self.speed * self.dir_x,
            self.speed * self.dir_y,
            tankGroup, brickGroup, ironGroup
        )
        
        if blocked:
            self._change_direction(tankGroup, brickGroup, ironGroup)
    
    def take_damage(self):
        self.life -= 1
        if self.life <= 0:
            self.alive = False
            return True
        
        if self.kind == 3:
            if self.life == 2:
                self.tank = self.enemy_3_2
            elif self.life == 1:
                self.tank = self.enemy_3_0
            self._update_sprite_images()
        
        return False
    
    def should_shoot(self):
        self.shoot_timer += 1
        if self.shoot_timer >= self.shoot_cooldown:
            self.shoot_timer = 0
            self.shoot_cooldown = random.randint(30, 90)
            return True
        return False

class EnemyPool:
    def __init__(self, max_size=10):
        self._pool = []
        self._max_size = max_size
        self._active = []
    
    def acquire(self, x=None, kind=None, isred=None):
        if self._pool:
            enemy = self._pool.pop()
            enemy.reset()
            if x is not None:
                enemy.x = x - 1 if x else random.choice([0, 1, 2])
            if kind is not None:
                enemy.kind = kind
            if isred is not None:
                enemy.isred = isred
            enemy.rect.left, enemy.rect.top = BASE_OFFSET + enemy.x * 12 * 24, BASE_OFFSET
            return enemy
        
        return EnemyTank(x, kind, isred)
    
    def release(self, enemy):
        enemy.alive = False
        if enemy in self._active:
            self._active.remove(enemy)
        if len(self._pool) < self._max_size:
            self._pool.append(enemy)
    
    def release_all(self):
        for enemy in list(self._active):
            self.release(enemy)
