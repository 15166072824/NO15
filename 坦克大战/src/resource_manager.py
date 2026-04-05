import os
import pygame


class ResourceManager:
    _instance = None
    _initialized = False

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(ResourceManager, cls).__new__(cls)
        return cls._instance

    def __init__(self, base_path=None):
        if ResourceManager._initialized:
            return
        ResourceManager._initialized = True

        if base_path is None:
            self.base_path = os.path.dirname(os.path.abspath(__file__))
            self.base_path = os.path.dirname(self.base_path)
        else:
            self.base_path = base_path

        self.image_path = os.path.join(self.base_path, 'image')
        self.music_path = os.path.join(self.base_path, 'music')
        self._cache = {}

    def _get_full_path(self, relative_path):
        return os.path.join(self.base_path, relative_path)

    def load_image(self, relative_path, convert_alpha=True):
        if relative_path in self._cache:
            return self._cache[relative_path]

        full_path = self._get_full_path(relative_path)
        if not os.path.exists(full_path):
            raise FileNotFoundError(f"Image not found: {full_path}")

        try:
            image = pygame.image.load(full_path)
            if convert_alpha:
                image = image.convert_alpha()
            else:
                image = image.convert()
            self._cache[relative_path] = image
            return image
        except pygame.error as e:
            raise RuntimeError(f"Failed to load image {full_path}: {e}")

    def load_sound(self, relative_path):
        full_path = self._get_full_path(relative_path)
        if not os.path.exists(full_path):
            raise FileNotFoundError(f"Sound not found: {full_path}")

        try:
            sound = pygame.mixer.Sound(full_path)
            return sound
        except pygame.error as e:
            raise RuntimeError(f"Failed to load sound {full_path}: {e}")

    def clear_cache(self):
        self._cache.clear()
