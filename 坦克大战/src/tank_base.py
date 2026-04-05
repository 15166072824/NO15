import pygame
from resource_manager import ResourceManager
from bullet import Bullet


class TankBase(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.rm = ResourceManager()
        
        self.life = True
        self.hp = 1
        self.max_hp = 1
        self.speed = 3
        self.dir_x, self.dir_y = 0, -1
        self.bullet_cooldown = 0
        self.bullet_cooldown_max = 20
        self.bullet = None
        self.bullet_strong = False
        self.bullet_speed = 6
        
        self.rect = pygame.Rect(0, 0, 48, 48)

    def is_colliding(self, other_rect):
        return self.rect.colliderect(other_rect)

    def check_boundary(self, new_rect):
        if new_rect.left < 3 or new_rect.right > 630 - 3 or \
           new_rect.top < 3 or new_rect.bottom > 630 - 3:
            return True
        return False

    def check_collision(self, new_rect, obstacles):
        for obs in obstacles:
            if new_rect.colliderect(obs.rect):
                return True
        return False

    def move_with_collision(self, dx, dy, obstacles):
        new_rect = self.rect.move(dx, dy)
        
        if self.check_boundary(new_rect):
            return False
        
        if self.check_collision(new_rect, obstacles):
            return False
        
        self.rect = new_rect
        return True

    def shoot(self):
        if self.bullet_cooldown > 0:
            return False
        
        if self.bullet is None:
            self.bullet = Bullet()
        
        self.bullet.life = True
        self.bullet.change_image(self.dir_x, self.dir_y)
        self.bullet.speed = self.bullet_speed
        self.bullet.strong = self.bullet_strong
        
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
        
        self.bullet_cooldown = self.bullet_cooldown_max
        return True

    def take_damage(self, damage=1):
        self.hp -= damage
        if self.hp <= 0:
            self.life = False
            return True
        return False

    def update(self):
        if self.bullet_cooldown > 0:
            self.bullet_cooldown -= 1
