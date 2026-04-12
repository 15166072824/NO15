# -*- coding: utf-8 -*-

import pygame
from utils import load_image, BASE_OFFSET, BRICK_SIZE

class Brick(pygame.sprite.Sprite):
    def __init__(self):
        pygame.sprite.Sprite.__init__(self)
        
        self.image = load_image("brick.png")
        self.rect = self.image.get_rect()
        
class Iron(pygame.sprite.Sprite):
    def __init__(self):
        pygame.sprite.Sprite.__init__(self)
        
        self.image = load_image("iron.png")
        self.rect = self.image.get_rect()
        
class Map():
    def __init__(self):
        self.brickGroup = pygame.sprite.Group()
        self.ironGroup = pygame.sprite.Group()
        
        X1379 = [2, 3, 6, 7, 18, 19, 22, 23]
        Y1379 = [2, 3, 4, 5, 6, 7, 8, 9, 10, 17, 18, 19, 20, 21, 22, 23]
        X28 = [10, 11, 14, 15]
        Y28 = [2, 3, 4, 5, 6, 7, 8, 11, 12, 15, 16, 17, 18, 19, 20]
        X46 = [4, 5, 6, 7, 18, 19, 20, 21]
        Y46 = [13, 14]
        X5 = [12, 13]
        Y5 = [16, 17]
        X0Y0 = [(11,23),(12,23),(13,23),(14,23),(11,24),(14,24),(11,25),(14,25)]
        
        for x in X1379:
            for y in Y1379:
                self._add_brick(x, y)
        for x in X28:
            for y in Y28:
                self._add_brick(x, y)
        for x in X46:
            for y in Y46:
                self._add_brick(x, y)
        for x in X5:
            for y in Y5:
                self._add_brick(x, y)
        for x, y in X0Y0:
            self._add_brick(x, y)
        
        for x, y in [(0,14),(1,14),(12,6),(13,6),(12,7),(13,7),(24,14),(25,14)]:
            self._add_iron(x, y)
    
    def _add_brick(self, x, y):
        brick = Brick()
        brick.rect.left, brick.rect.top = BASE_OFFSET + x * BRICK_SIZE, BASE_OFFSET + y * BRICK_SIZE
        self.brickGroup.add(brick)
    
    def _add_iron(self, x, y):
        iron = Iron()
        iron.rect.left, iron.rect.top = BASE_OFFSET + x * BRICK_SIZE, BASE_OFFSET + y * BRICK_SIZE
        self.ironGroup.add(iron)
    
    def protect_home(self):
        for x, y in [(11,23),(12,23),(13,23),(14,23),(11,24),(14,24),(11,25),(14,25)]:
            iron = Iron()
            iron.rect.left, iron.rect.top = BASE_OFFSET + x * BRICK_SIZE, BASE_OFFSET + y * BRICK_SIZE
            self.ironGroup.add(iron)
