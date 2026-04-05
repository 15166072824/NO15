import pygame
import random
from resource_manager import ResourceManager


class Food(pygame.sprite.Sprite):
    TYPE_BOOM = 1
    TYPE_CLOCK = 2
    TYPE_GUN = 3
    TYPE_IRON = 4
    TYPE_PROTECT = 5
    TYPE_STAR = 6
    TYPE_TANK = 7

    def __init__(self):
        super().__init__()
        self.rm = ResourceManager()
        
        self.food_images = {
            self.TYPE_BOOM: self.rm.load_image('image/food_boom.png'),
            self.TYPE_CLOCK: self.rm.load_image('image/food_clock.png'),
            self.TYPE_GUN: self.rm.load_image('image/food_gun.png'),
            self.TYPE_IRON: self.rm.load_image('image/food_iron.png'),
            self.TYPE_PROTECT: self.rm.load_image('image/food_protect.png'),
            self.TYPE_STAR: self.rm.load_image('image/food_star.png'),
            self.TYPE_TANK: self.rm.load_image('image/food_tank.png')
        }
        
        self.kind = random.choice(list(self.food_images.keys()))
        self.image = self.food_images[self.kind]
        self.rect = self.image.get_rect()
        self.rect.left = self.rect.top = random.randint(100, 500)
        self.life = False
        self.spawn_timer = 0
        self.spawn_timer_max = random.randint(180, 360)

    def reset(self):
        self.kind = random.choice(list(self.food_images.keys()))
        self.image = self.food_images[self.kind]
        self.rect = self.image.get_rect()
        self.rect.left = self.rect.top = random.randint(100, 500)
        self.life = False
        self.spawn_timer = 0
        self.spawn_timer_max = random.randint(180, 360)

    def update(self):
        if self.life:
            return
        
        self.spawn_timer += 1
        if self.spawn_timer >= self.spawn_timer_max:
            self.spawn_timer = 0
            self.spawn_timer_max = random.randint(180, 360)
            self.kind = random.choice(list(self.food_images.keys()))
            self.image = self.food_images[self.kind]
            self.rect.left = self.rect.top = random.randint(100, 500)
            self.life = True

    def apply_effect(self, player, enemies, map_obj):
        if not self.life:
            return
        
        self.life = False
        
        if self.kind == self.TYPE_BOOM:
            for enemy in enemies:
                enemy.life = False
        elif self.kind == self.TYPE_CLOCK:
            return 'freeze'
        elif self.kind == self.TYPE_GUN:
            player.bullet_strong = True
        elif self.kind == self.TYPE_IRON:
            for x, y in [(11, 23), (12, 23), (13, 23), (14, 23), 
                        (11, 24), (14, 24), (11, 25), (14, 25)]:
                map_obj.add_iron(x, y)
        elif self.kind == self.TYPE_PROTECT:
            player.invincible = True
            player.invincible_timer = 300
        elif self.kind == self.TYPE_STAR:
            player.level_up()
        elif self.kind == self.TYPE_TANK:
            player.hp += 1
