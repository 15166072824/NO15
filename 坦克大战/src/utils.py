# -*- coding: utf-8 -*-

import pygame
import os

SCREEN_WIDTH = 630
SCREEN_HEIGHT = 630
TANK_SIZE = 48
BULLET_SIZE = 16
BRICK_SIZE = 24
HOME_SIZE = 48

BASE_OFFSET = 3

IMAGE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "image")
MUSIC_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "music")

_image_cache = {}
_sound_cache = {}

def load_image(filename, convert_alpha=True):
    filepath = os.path.join(IMAGE_DIR, filename)
    if filepath in _image_cache:
        return _image_cache[filepath]
    
    if not os.path.exists(filepath):
        print(f"Warning: Image file not found: {filepath}")
        surface = pygame.Surface((48, 48))
        surface.fill((255, 0, 255))
        _image_cache[filepath] = surface
        return surface
    
    try:
        if convert_alpha:
            image = pygame.image.load(filepath).convert_alpha()
        else:
            image = pygame.image.load(filepath).convert()
        _image_cache[filepath] = image
        return image
    except pygame.error as e:
        print(f"Error loading image {filepath}: {e}")
        surface = pygame.Surface((48, 48))
        surface.fill((255, 0, 255))
        _image_cache[filepath] = surface
        return surface

def load_sound(filename):
    filepath = os.path.join(MUSIC_DIR, filename)
    if filepath in _sound_cache:
        return _sound_cache[filepath]
    
    if not os.path.exists(filepath):
        print(f"Warning: Sound file not found: {filepath}")
        return None
    
    try:
        sound = pygame.mixer.Sound(filepath)
        _sound_cache[filepath] = sound
        return sound
    except pygame.error as e:
        print(f"Error loading sound {filepath}: {e}")
        return None

def check_boundary(rect, offset=BASE_OFFSET):
    if rect.left < offset:
        return False, "left"
    if rect.right > SCREEN_WIDTH - offset:
        return False, "right"
    if rect.top < offset:
        return False, "top"
    if rect.bottom > SCREEN_HEIGHT - offset:
        return False, "bottom"
    return True, None

def check_collision(rect, *groups):
    for group in groups:
        if group is None:
            continue
        for sprite in group:
            if sprite.rect.colliderect(rect):
                return True, sprite
    return False, None

def predict_collision(sprite, dx, dy, *groups):
    original_rect = sprite.rect.copy()
    test_rect = original_rect.move(dx, dy)
    
    in_bounds, _ = check_boundary(test_rect)
    if not in_bounds:
        return True, None
    
    collided, collision_obj = check_collision(test_rect, *groups)
    return collided, collision_obj

class ObjectPool:
    def __init__(self, create_func, initial_size=10):
        self._pool = []
        self._create_func = create_func
        self._initial_size = initial_size
        self._grow()
    
    def _grow(self, count=None):
        if count is None:
            count = self._initial_size
        for _ in range(count):
            obj = self._create_func()
            obj._pooled = True
            self._pool.append(obj)
    
    def acquire(self):
        if not self._pool:
            self._grow(5)
        obj = self._pool.pop()
        obj._pooled = False
        return obj
    
    def release(self, obj):
        if hasattr(obj, '_pooled') and obj._pooled:
            return
        obj._pooled = True
        if hasattr(obj, 'reset'):
            obj.reset()
        self._pool.append(obj)
    
    def release_all(self, objects):
        for obj in objects:
            self.release(obj)
