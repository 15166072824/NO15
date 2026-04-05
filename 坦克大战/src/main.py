# -*- coding: utf-8 -*-

import pygame
import sys
import traceback
from resource_manager import ResourceManager
from wall import Map
from player_tank import PlayerTank
from enemy_tank import EnemyTank
from food import Food


class Game:
    MAX_ENEMIES = 4
    SPAWN_DELAY = 200
    ENEMY_SHOOT_DELAY = 1000
    PLAYER_SHOOT_DELAY = 200
    ENEMY_MOVE_DELAY = 8000

    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        
        self.rm = ResourceManager()
        self.screen = pygame.display.set_mode((630, 630))
        pygame.display.set_caption("Tank War")
        
        self._load_resources()
        self._init_game_objects()
        self._init_events()
        
        self.clock = pygame.time.Clock()
        self.running = True
        self.home_survive = True
        self.enemy_frozen = False
        self.enemy_frozen_timer = 0

    def _load_resources(self):
        self.background_image = self.rm.load_image('image/background.png', convert_alpha=False)
        self.home_image = self.rm.load_image('image/home.png')
        self.home_destroyed_image = self.rm.load_image('image/home_destroyed.png')
        
        self.bang_sound = self.rm.load_sound('music/bang.wav')
        self.bang_sound.set_volume(1)
        self.fire_sound = self.rm.load_sound('music/Gunfire.wav')
        self.start_sound = self.rm.load_sound('music/start.wav')
        self.start_sound.play()
        
        appearance_image = self.rm.load_image('image/appear.png')
        self.appearance = [
            appearance_image.subsurface((0, 0), (48, 48)),
            appearance_image.subsurface((48, 0), (48, 48)),
            appearance_image.subsurface((96, 0), (48, 48))
        ]

    def _init_game_objects(self):
        self.map = Map()
        self.food = Food()
        
        self.player1 = PlayerTank(1)
        self.player2 = PlayerTank(2)
        
        self.enemies = []
        for i in range(3):
            enemy = EnemyTank(spawn_index=i)
            self.enemies.append(enemy)
        
        self.enemy_bullets = []
        self.player1_bullets = []
        self.player2_bullets = []

    def _init_events(self):
        self.SPAWN_EVENT = pygame.USEREVENT
        pygame.time.set_timer(self.SPAWN_EVENT, self.SPAWN_DELAY)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return
            
            if event.type == self.SPAWN_EVENT:
                self._try_spawn_enemy()
            
            if event.type == pygame.KEYDOWN:
                self._handle_keydown(event)

    def _handle_keydown(self, event):
        if event.key == pygame.K_c and pygame.KMOD_CTRL:
            self.running = False
            return
        
        if event.key == pygame.K_e:
            self.player1.level_up()
        if event.key == pygame.K_q:
            self.player1.level_down()
        if event.key == pygame.K_3:
            self.player1.level_up()
            self.player1.level_up()
        if event.key == pygame.K_2:
            if self.player1.speed == 3:
                self.player1.speed = 24
            else:
                self.player1.speed = 3
        if event.key == pygame.K_1:
            for x, y in [(11, 23), (12, 23), (13, 23), (14, 23),
                        (11, 24), (14, 24), (11, 25), (14, 25)]:
                self.map.add_brick(x, y)
        if event.key == pygame.K_4:
            for x, y in [(11, 23), (12, 23), (13, 23), (14, 23),
                        (11, 24), (14, 24), (11, 25), (14, 25)]:
                self.map.add_iron(x, y)

    def _try_spawn_enemy(self):
        if len(self.enemies) >= self.MAX_ENEMIES:
            return
        
        for enemy in self.enemies:
            if enemy.state == 'spawning':
                return
        
        spawn_index = len(self.enemies)
        enemy = EnemyTank(spawn_index=spawn_index)
        self.enemies.append(enemy)

    def update(self):
        obstacles = self.map.get_all_obstacles() + [self.player1, self.player2]
        
        key_pressed = pygame.key.get_pressed()
        self._update_player(self.player1, key_pressed, {
            'up': pygame.K_w, 'down': pygame.K_s, 'left': pygame.K_a, 'right': pygame.K_d, 'shoot': pygame.K_j
        }, obstacles, self.player1_bullets)
        
        self._update_player(self.player2, key_pressed, {
            'up': pygame.K_UP, 'down': pygame.K_DOWN, 'left': pygame.K_LEFT, 'right': pygame.K_RIGHT, 'shoot': pygame.K_KP0
        }, obstacles, self.player2_bullets)
        
        enemy_obstacles = self.map.get_all_obstacles() + [self.player1, self.player2]
        if not self.enemy_frozen:
            for enemy in self.enemies:
                enemy.update(enemy_obstacles)
                if enemy.can_shoot and enemy.bullet_cooldown <= 0 and enemy.state == 'active':
                    if enemy.shoot():
                        self.enemy_bullets.append(enemy.bullet)
        
        self._update_bullets()
        self.food.update()
        
        if self.enemy_frozen:
            self.enemy_frozen_timer -= 1
            if self.enemy_frozen_timer <= 0:
                self.enemy_frozen = False

    def _update_player(self, player, key_pressed, controls, obstacles, bullet_list):
        player.update()
        
        if key_pressed[controls['up']]:
            player.move_up(obstacles)
        elif key_pressed[controls['down']]:
            player.move_down(obstacles)
        elif key_pressed[controls['left']]:
            player.move_left(obstacles)
        elif key_pressed[controls['right']]:
            player.move_right(obstacles)
        
        if key_pressed[controls['shoot']]:
            if player.shoot():
                self.fire_sound.play()
                bullet_list.append(player.bullet)

    def _update_bullets(self):
        for bullet in self.player1_bullets[:]:
            if bullet.life:
                bullet.move()
                self._check_bullet_collisions(bullet, self.player1)
            if not bullet.life:
                self.player1_bullets.remove(bullet)
        
        for bullet in self.player2_bullets[:]:
            if bullet.life:
                bullet.move()
                self._check_bullet_collisions(bullet, self.player2)
            if not bullet.life:
                self.player2_bullets.remove(bullet)
        
        for bullet in self.enemy_bullets[:]:
            if bullet.life:
                bullet.move()
                self._check_enemy_bullet_collisions(bullet)
            if not bullet.life:
                self.enemy_bullets.remove(bullet)

    def _check_bullet_collisions(self, bullet, player):
        for enemy in self.enemies[:]:
            if bullet.life and enemy.life and bullet.rect.colliderect(enemy.rect):
                if enemy.take_damage():
                    self.bang_sound.play()
                    self.enemies.remove(enemy)
                bullet.life = False
        
        for brick in self.map.brick_group:
            if bullet.life and bullet.rect.colliderect(brick.rect):
                self.map.brick_group.remove(brick)
                bullet.life = False
        
        if bullet.life:
            if bullet.strong:
                for iron in self.map.iron_group:
                    if bullet.rect.colliderect(iron.rect):
                        self.map.iron_group.remove(iron)
                        bullet.life = False
            else:
                for iron in self.map.iron_group:
                    if bullet.rect.colliderect(iron.rect):
                        bullet.life = False

    def _check_enemy_bullet_collisions(self, bullet):
        if bullet.rect.colliderect(self.player1.rect):
            if self.player1.take_damage():
                self.bang_sound.play()
            bullet.life = False
        
        if bullet.rect.colliderect(self.player2.rect):
            if self.player2.take_damage():
                self.bang_sound.play()
            bullet.life = False
        
        for brick in self.map.brick_group:
            if bullet.rect.colliderect(brick.rect):
                self.map.brick_group.remove(brick)
                bullet.life = False
        
        if bullet.strong:
            for iron in self.map.iron_group:
                if bullet.rect.colliderect(iron.rect):
                    self.map.iron_group.remove(iron)
                    bullet.life = False
        else:
            for iron in self.map.iron_group:
                if bullet.rect.colliderect(iron.rect):
                    bullet.life = False

    def check_food_collisions(self):
        if self.food.life:
            if self.food.rect.colliderect(self.player1.rect):
                result = self.food.apply_effect(self.player1, self.enemies, self.map)
                if result == 'freeze':
                    self.enemy_frozen = True
                    self.enemy_frozen_timer = 480
            elif self.food.rect.colliderect(self.player2.rect):
                result = self.food.apply_effect(self.player2, self.enemies, self.map)
                if result == 'freeze':
                    self.enemy_frozen = True
                    self.enemy_frozen_timer = 480

    def render(self):
        self.screen.blit(self.background_image, (0, 0))
        
        for brick in self.map.brick_group:
            self.screen.blit(brick.image, brick.rect)
        for iron in self.map.iron_group:
            self.screen.blit(iron.image, iron.rect)
        
        if self.home_survive:
            self.screen.blit(self.home_image, (3 + 12 * 24, 3 + 24 * 24))
        else:
            self.screen.blit(self.home_destroyed_image, (3 + 12 * 24, 3 + 24 * 24))
        
        self._render_tank(self.player1)
        self._render_tank(self.player2)
        
        for enemy in self.enemies:
            self._render_enemy(enemy)
        
        for bullet in self.player1_bullets:
            if bullet.life:
                self.screen.blit(bullet.bullet, bullet.rect)
        for bullet in self.player2_bullets:
            if bullet.life:
                self.screen.blit(bullet.bullet, bullet.rect)
        for bullet in self.enemy_bullets:
            if bullet.life:
                self.screen.blit(bullet.bullet, bullet.rect)
        
        if self.food.life:
            self.screen.blit(self.food.image, self.food.rect)
        
        pygame.display.flip()

    def _render_tank(self, player):
        if player.invincible and player.invincible_timer % 10 < 5:
            return
        
        if pygame.time.get_ticks() % 100 < 50:
            self.screen.blit(player.tank_R0, player.rect)
        else:
            self.screen.blit(player.tank_R1, player.rect)

    def _render_enemy(self, enemy):
        if enemy.state == 'spawning':
            timer = enemy.spawn_animation_timer
            if timer <= 10:
                img = self.appearance[2]
            elif timer <= 20:
                img = self.appearance[1]
            elif timer <= 30:
                img = self.appearance[0]
            elif timer <= 40:
                img = self.appearance[2]
            elif timer <= 50:
                img = self.appearance[1]
            elif timer <= 60:
                img = self.appearance[0]
            elif timer <= 70:
                img = self.appearance[2]
            elif timer <= 80:
                img = self.appearance[1]
            else:
                img = self.appearance[0]
            self.screen.blit(img, (3 + enemy.spawn_index * 12 * 24, 3))
            return
        
        if pygame.time.get_ticks() % 100 < 50:
            self.screen.blit(enemy.tank_R0, enemy.rect)
        else:
            self.screen.blit(enemy.tank_R1, enemy.rect)

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.check_food_collisions()
            self.render()
            self.clock.tick(60)
        
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    try:
        game = Game()
        game.run()
    except SystemExit:
        pass
    except:
        traceback.print_exc()
        pygame.quit()
        input()
