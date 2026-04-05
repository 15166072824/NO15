import pygame
from resource_manager import ResourceManager


class Brick(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.rm = ResourceManager()
        self.image = self.rm.load_image('image/brick.png')
        self.rect = self.image.get_rect()
        self.rect.left, self.rect.top = x, y


class Iron(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.rm = ResourceManager()
        self.image = self.rm.load_image('image/iron.png')
        self.rect = self.image.get_rect()
        self.rect.left, self.rect.top = x, y


class Map:
    CELL_SIZE = 24
    OFFSET = 3

    def __init__(self):
        self.brick_group = pygame.sprite.Group()
        self.iron_group = pygame.sprite.Group()
        self._init_map()

    def _init_map(self):
        X1379 = [2, 3, 6, 7, 18, 19, 22, 23]
        Y1379 = [2, 3, 4, 5, 6, 7, 8, 9, 10, 17, 18, 19, 20, 21, 22, 23]
        X28 = [10, 11, 14, 15]
        Y28 = [2, 3, 4, 5, 6, 7, 8, 11, 12, 15, 16, 17, 18, 19, 20]
        X46 = [4, 5, 6, 7, 18, 19, 20, 21]
        Y46 = [13, 14]
        X5 = [12, 13]
        Y5 = [16, 17]
        X0Y0 = [(11, 23), (12, 23), (13, 23), (14, 23), 
                (11, 24), (14, 24), (11, 25), (14, 25)]

        for x in X1379:
            for y in Y1379:
                self.add_brick(x, y)
        for x in X28:
            for y in Y28:
                self.add_brick(x, y)
        for x in X46:
            for y in Y46:
                self.add_brick(x, y)
        for x in X5:
            for y in Y5:
                self.add_brick(x, y)
        for x, y in X0Y0:
            self.add_brick(x, y)

        iron_positions = [(0, 14), (1, 14), (12, 6), (13, 6), 
                         (12, 7), (13, 7), (24, 14), (25, 14)]
        for x, y in iron_positions:
            self.add_iron(x, y)

    def add_brick(self, grid_x, grid_y):
        x = self.OFFSET + grid_x * self.CELL_SIZE
        y = self.OFFSET + grid_y * self.CELL_SIZE
        brick = Brick(x, y)
        self.brick_group.add(brick)

    def add_iron(self, grid_x, grid_y):
        x = self.OFFSET + grid_x * self.CELL_SIZE
        y = self.OFFSET + grid_y * self.CELL_SIZE
        iron = Iron(x, y)
        self.iron_group.add(iron)

    def get_all_obstacles(self):
        obstacles = []
        for brick in self.brick_group:
            obstacles.append(brick)
        for iron in self.iron_group:
            obstacles.append(iron)
        return obstacles
