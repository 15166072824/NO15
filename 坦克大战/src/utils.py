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

def check_collision(rect, *groups, exclude=None):
    for group in groups:
        if group is None:
            continue
        for sprite in group:
            if exclude is not None and sprite is exclude:
                continue
            if sprite.rect.colliderect(rect):
                return True, sprite
    return False, None

def check_current_collision(sprite, *groups):
    return check_collision(sprite.rect, *groups, exclude=sprite)

def predict_collision(sprite, dx, dy, *groups):
    test_rect = sprite.rect.move(dx, dy)
    
    in_bounds, _ = check_boundary(test_rect)
    if not in_bounds:
        return True, None
    
    collided, collision_obj = check_collision(test_rect, *groups, exclude=sprite)
    return collided, collision_obj

def resolve_overlap(sprite, *groups):
    collided, other = check_current_collision(sprite, *groups)
    if not collided:
        return False
    
    if other is None:
        return False
    
    overlap_x = min(sprite.rect.right - other.rect.left, other.rect.right - sprite.rect.left)
    overlap_y = min(sprite.rect.bottom - other.rect.top, other.rect.bottom - sprite.rect.top)
    
    if overlap_x < overlap_y:
        if sprite.rect.centerx < other.rect.centerx:
            sprite.rect.right = other.rect.left
        else:
            sprite.rect.left = other.rect.right
    else:
        if sprite.rect.centery < other.rect.centery:
            sprite.rect.bottom = other.rect.top
        else:
            sprite.rect.top = other.rect.bottom
    
    in_bounds, _ = check_boundary(sprite.rect)
    if not in_bounds:
        if sprite.rect.left < BASE_OFFSET:
            sprite.rect.left = BASE_OFFSET
        if sprite.rect.right > SCREEN_WIDTH - BASE_OFFSET:
            sprite.rect.right = SCREEN_WIDTH - BASE_OFFSET
        if sprite.rect.top < BASE_OFFSET:
            sprite.rect.top = BASE_OFFSET
        if sprite.rect.bottom > SCREEN_HEIGHT - BASE_OFFSET:
            sprite.rect.bottom = SCREEN_HEIGHT - BASE_OFFSET
    
    return True

def find_valid_spawn_position(*groups, preferred_positions=None):
    if preferred_positions is None:
        preferred_positions = [
            (BASE_OFFSET + 0 * 12 * BRICK_SIZE, BASE_OFFSET),
            (BASE_OFFSET + 1 * 12 * BRICK_SIZE, BASE_OFFSET),
            (BASE_OFFSET + 2 * 12 * BRICK_SIZE, BASE_OFFSET)
        ]
    
    test_rect = pygame.Rect(0, 0, TANK_SIZE, TANK_SIZE)
    
    for pos in preferred_positions:
        test_rect.topleft = pos
        collided, _ = check_collision(test_rect, *groups)
        if not collided:
            in_bounds, _ = check_boundary(test_rect)
            if in_bounds:
                return pos
    
    for x in range(BASE_OFFSET, SCREEN_WIDTH - TANK_SIZE - BASE_OFFSET, TANK_SIZE):
        for y in range(BASE_OFFSET, SCREEN_HEIGHT - TANK_SIZE - BASE_OFFSET, TANK_SIZE):
            test_rect.topleft = (x, y)
            collided, _ = check_collision(test_rect, *groups)
            if not collided:
                return (x, y)
    
    return None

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
