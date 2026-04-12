# -*- coding: utf-8 -*-

import pygame
import random
from utils import load_image

class Food(pygame.sprite.Sprite):
    def __init__(self):
        pygame.sprite.Sprite.__init__(self)
        
        self.food_boom = load_image("food_boom.png")
        self.food_clock = load_image("food_clock.png")
        self.food_gun = load_image("food_gun.png")
        self.food_iron = load_image("food_iron.png")
        self.food_protect = load_image("food_protect.png")
        self.food_star = load_image("food_star.png")
        self.food_tank = load_image("food_tank.png")
        
        self.kind = 0
        self.image = None
        self.rect = None
        self.life = False
        self.lifetime = 0
        self.max_lifetime = 600
    
    def _set_kind(self, kind):
        self.kind = kind
        if self.kind == 1:
            self.image = self.food_boom
        elif self.kind == 2:
            self.image = self.food_clock
        elif self.kind == 3:
            self.image = self.food_gun
        elif self.kind == 4:
            self.image = self.food_iron
        elif self.kind == 5:
            self.image = self.food_protect
        elif self.kind == 6:
            self.image = self.food_star
        elif self.kind == 7:
            self.image = self.food_tank
        
        if self.rect is None:
            self.rect = self.image.get_rect()
    
    def spawn(self):
        self._set_kind(random.choice([1, 2, 3, 4, 5, 6, 7]))
        self.rect.left = random.randint(50, 550)
        self.rect.top = random.randint(50, 550)
        self.life = True
        self.lifetime = self.max_lifetime
    
    def change(self):
        self.spawn()
    
    def update(self):
        if self.life:
            self.lifetime -= 1
            if self.lifetime <= 0:
                self.life = False
    
    def apply_effect(self, player_tank, game_state):
        if self.kind == 1:
            return "destroy_all_enemies"
        elif self.kind == 2:
            return "freeze_enemies"
        elif self.kind == 3:
            player_tank.bullet.strong = True
            return "strong_bullet"
        elif self.kind == 4:
            return "protect_home"
        elif self.kind == 5:
            player_tank.protected = True
            player_tank.protection_time = 300
            return "shield"
        elif self.kind == 6:
            player_tank.levelUp()
            return "level_up"
        elif self.kind == 7:
            player_tank.life += 1
            return "extra_life"
        return None
