import pygame
import random
from resource_manager import ResourceManager
from tank_base import TankBase


class EnemyTank(TankBase):
    SPAWN_POSITIONS = [
        (3 + 1 * 12 * 24, 3 + 0 * 24),
        (3 + 2 * 12 * 24, 3 + 0 * 24),
        (3 + 3 * 12 * 24, 3 + 0 * 24)
    ]

    def __init__(self, spawn_index=None, kind=None):
        super().__init__()
        
        self.spawn_index = spawn_index if spawn_index is not None else random.randint(0, 2)
        self.kind = kind if kind is not None else random.choice([1, 2, 3, 4])
        self.is_red = random.choice([True, False, False, False, False])
        
        self._load_images()
        
        if self.is_red:
            self.tank = self.enemy_x_3
        else:
            self.tank = self.enemy_x_0
        
        self.tank_R0 = self.tank.subsurface((0, 48), (48, 48))
        self.tank_R1 = self.tank.subsurface((48, 48), (48, 48))
        
        spawn_x, spawn_y = self.SPAWN_POSITIONS[self.spawn_index]
        self.rect.left, self.rect.top = spawn_x, spawn_y
        
        self._init_stats()
        
        self.flash = False
        self.flash_timer = 90
        self.move_timer = 0
        self.move_timer_max = random.randint(30, 90)
        self.state = 'spawning'
        self.spawn_animation_timer = 90
        self.can_move = True
        self.can_shoot = True

    def _load_images(self):
        if self.kind == 1:
            self.enemy_x_0 = self.rm.load_image('image/enemy_1_0.png')
            self.enemy_x_3 = self.rm.load_image('image/enemy_1_3.png')
        elif self.kind == 2:
            self.enemy_x_0 = self.rm.load_image('image/enemy_2_0.png')
            self.enemy_x_3 = self.rm.load_image('image/enemy_2_3.png')
        elif self.kind == 3:
            self.enemy_x_0 = self.rm.load_image('image/enemy_3_1.png')
            self.enemy_x_3 = self.rm.load_image('image/enemy_3_0.png')
        else:
            self.enemy_x_0 = self.rm.load_image('image/enemy_4_0.png')
            self.enemy_x_3 = self.rm.load_image('image/enemy_4_3.png')
        
        self.enemy_3_0 = self.rm.load_image('image/enemy_3_0.png')
        self.enemy_3_2 = self.rm.load_image('image/enemy_3_2.png')

    def _init_stats(self):
        self.speed = 1
        self.bullet_cooldown_max = 30
        self.hp = 1
        self.max_hp = 1
        self.bullet_strong = False
        self.bullet_speed = 6
        
        if self.kind == 2:
            self.speed = 3
        elif self.kind == 3:
            self.hp = 3
            self.max_hp = 3

    def update(self, obstacles):
        super().update()
        
        if self.state == 'spawning':
            self.spawn_animation_timer -= 1
            if self.spawn_animation_timer <= 0:
                self.state = 'active'
                self.flash = True
            return
        
        if not self.can_move:
            return
        
        self.move_timer += 1
        if self.move_timer >= self.move_timer_max:
            self.move_timer = 0
            self.move_timer_max = random.randint(30, 90)
            self._random_direction()
        
        dx = self.dir_x * self.speed
        dy = self.dir_y * self.speed
        
        if not self.move_with_collision(dx, dy, obstacles):
            self._random_direction()
        
        if self.can_shoot and random.random() < 0.02:
            self.shoot()

    def _random_direction(self):
        directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        self.dir_x, self.dir_y = random.choice(directions)
        self._update_sprite()

    def _update_sprite(self):
        if self.dir_x == 0 and self.dir_y == -1:
            self.tank_R0 = self.tank.subsurface((0, 0), (48, 48))
            self.tank_R1 = self.tank.subsurface((48, 0), (48, 48))
        elif self.dir_x == 0 and self.dir_y == 1:
            self.tank_R0 = self.tank.subsurface((0, 48), (48, 48))
            self.tank_R1 = self.tank.subsurface((48, 48), (48, 48))
        elif self.dir_x == -1 and self.dir_y == 0:
            self.tank_R0 = self.tank.subsurface((0, 96), (48, 48))
            self.tank_R1 = self.tank.subsurface((48, 96), (48, 48))
        elif self.dir_x == 1 and self.dir_y == 0:
            self.tank_R0 = self.tank.subsurface((0, 144), (48, 48))
            self.tank_R1 = self.tank.subsurface((48, 144), (48, 48))

    def take_damage(self, damage=1):
        if self.kind == 3:
            self.hp -= damage
            if self.hp == 2:
                self.tank = self.enemy_3_2
                self._update_sprite()
            elif self.hp == 1:
                self.tank = self.enemy_3_0
                self._update_sprite()
        
        result = super().take_damage(damage)
        return result

    def reset(self, spawn_index=None, kind=None):
        self.spawn_index = spawn_index if spawn_index is not None else random.randint(0, 2)
        self.kind = kind if kind is not None else random.choice([1, 2, 3, 4])
        self.is_red = random.choice([True, False, False, False, False])
        
        self._load_images()
        
        if self.is_red:
            self.tank = self.enemy_x_3
        else:
            self.tank = self.enemy_x_0
        
        self.tank_R0 = self.tank.subsurface((0, 48), (48, 48))
        self.tank_R1 = self.tank.subsurface((48, 48), (48, 48))
        
        spawn_x, spawn_y = self.SPAWN_POSITIONS[self.spawn_index]
        self.rect.left, self.rect.top = spawn_x, spawn_y
        
        self._init_stats()
        
        self.flash = False
        self.flash_timer = 90
        self.move_timer = 0
        self.move_timer_max = random.randint(30, 90)
        self.state = 'spawning'
        self.spawn_animation_timer = 90
        self.can_move = True
        self.can_shoot = True
        self.life = True
