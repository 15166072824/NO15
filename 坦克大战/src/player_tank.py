import pygame
from resource_manager import ResourceManager
from tank_base import TankBase


class PlayerTank(TankBase):
    def __init__(self, player_number):
        super().__init__()
        self.player_number = player_number
        
        if player_number == 1:
            self.tank_L0_image = self.rm.load_image('image/tank_T1_0.png')
            self.tank_L1_image = self.rm.load_image('image/tank_T1_1.png')
            self.tank_L2_image = self.rm.load_image('image/tank_T1_2.png')
        else:
            self.tank_L0_image = self.rm.load_image('image/tank_T2_0.png')
            self.tank_L1_image = self.rm.load_image('image/tank_T2_1.png')
            self.tank_L2_image = self.rm.load_image('image/tank_T2_2.png')
        
        self.level = 0
        self.tank = self.tank_L0_image
        
        self.tank_R0 = self.tank.subsurface((0, 0), (48, 48))
        self.tank_R1 = self.tank.subsurface((48, 0), (48, 48))
        
        if player_number == 1:
            self.rect.left, self.rect.top = 3 + 24 * 8, 3 + 24 * 24
        else:
            self.rect.left, self.rect.top = 3 + 24 * 16, 3 + 24 * 24
        
        self.speed = 3
        self.bullet_cooldown_max = 15
        self.invincible = False
        self.invincible_timer = 0

    def level_up(self):
        if self.level < 2:
            self.level += 1
        
        if self.level == 0:
            self.tank = self.tank_L0_image
            self.bullet_speed = 6
            self.bullet_strong = False
        elif self.level == 1:
            self.tank = self.tank_L1_image
            self.bullet_speed = 16
            self.bullet_strong = False
        elif self.level >= 2:
            self.tank = self.tank_L2_image
            self.bullet_speed = 16
            self.bullet_strong = True

    def level_down(self):
        if self.level > 0:
            self.level -= 1
        
        if self.level == 0:
            self.tank = self.tank_L0_image
            self.bullet_speed = 6
            self.bullet_strong = False
        elif self.level == 1:
            self.tank = self.tank_L1_image
            self.bullet_speed = 16
            self.bullet_strong = False
        elif self.level >= 2:
            self.tank = self.tank_L2_image
            self.bullet_speed = 16
            self.bullet_strong = True

    def move_up(self, obstacles):
        self.dir_x, self.dir_y = 0, -1
        self._update_sprite()
        return self.move_with_collision(0, -self.speed, obstacles)

    def move_down(self, obstacles):
        self.dir_x, self.dir_y = 0, 1
        self._update_sprite()
        return self.move_with_collision(0, self.speed, obstacles)

    def move_left(self, obstacles):
        self.dir_x, self.dir_y = -1, 0
        self._update_sprite()
        return self.move_with_collision(-self.speed, 0, obstacles)

    def move_right(self, obstacles):
        self.dir_x, self.dir_y = 1, 0
        self._update_sprite()
        return self.move_with_collision(self.speed, 0, obstacles)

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
        if self.invincible:
            return False
        
        super().take_damage(damage)
        if not self.life:
            return True
        
        self.invincible = True
        self.invincible_timer = 120
        return False

    def update(self):
        super().update()
        if self.invincible:
            self.invincible_timer -= 1
            if self.invincible_timer <= 0:
                self.invincible = False
