# -*- coding: utf-8 -*-

import pygame
import sys
import traceback
import wall
import myTank
import enemyTank
import food
import bulletClass
from utils import (
    load_image, load_sound, SCREEN_WIDTH, SCREEN_HEIGHT, 
    BASE_OFFSET, BRICK_SIZE, check_collision, resolve_overlap
)

def main():
    pygame.init()
    pygame.mixer.init()
    
    resolution = SCREEN_WIDTH, SCREEN_HEIGHT
    screen = pygame.display.set_mode(resolution)
    pygame.display.set_caption("Tank War")
    
    background_image = load_image("background.png", convert_alpha=False)
    home_image = load_image("home.png")
    home_destroyed_image = load_image("home_destroyed.png")
    
    bang_sound = load_sound("bang.wav")
    if bang_sound:
        bang_sound.set_volume(1)
    fire_sound = load_sound("Gunfire.wav")
    start_sound = load_sound("start.wav")
    if start_sound:
        start_sound.play()
    
    allTankGroup = pygame.sprite.Group()
    mytankGroup = pygame.sprite.Group()
    allEnemyGroup = pygame.sprite.Group()
    redEnemyGroup = pygame.sprite.Group()
    greenEnemyGroup = pygame.sprite.Group()
    otherEnemyGroup = pygame.sprite.Group()
    
    player_bullet_manager = bulletClass.BulletManager()
    enemy_bullet_manager = bulletClass.BulletManager()
    
    bgMap = wall.Map()
    prop = food.Food()
    
    myTank_T1 = myTank.MyTank(1)
    allTankGroup.add(myTank_T1)
    mytankGroup.add(myTank_T1)
    myTank_T2 = myTank.MyTank(2)
    allTankGroup.add(myTank_T2)
    mytankGroup.add(myTank_T2)
    
    for i in range(1, 4):
        enemy = enemyTank.EnemyTank(i)
        allTankGroup.add(enemy)
        allEnemyGroup.add(enemy)
        if enemy.isred:
            redEnemyGroup.add(enemy)
        elif enemy.kind == 3:
            greenEnemyGroup.add(enemy)
        else:
            otherEnemyGroup.add(enemy)
    
    appearance_image = load_image("appear.png")
    appearance = []
    appearance.append(appearance_image.subsurface((0, 0), (48, 48)))
    appearance.append(appearance_image.subsurface((48, 0), (48, 48)))
    appearance.append(appearance_image.subsurface((96, 0), (48, 48)))
    
    DELAYEVENT = pygame.constants.USEREVENT
    pygame.time.set_timer(DELAYEVENT, 2000)
    ENEMYBULLETNOTCOOLINGEVENT = pygame.constants.USEREVENT + 1
    pygame.time.set_timer(ENEMYBULLETNOTCOOLINGEVENT, 1000)
    MYBULLETNOTCOOLINGEVENT = pygame.constants.USEREVENT + 2
    pygame.time.set_timer(MYBULLETNOTCOOLINGEVENT, 200)
    NOTMOVEEVENT = pygame.constants.USEREVENT + 3
    pygame.time.set_timer(NOTMOVEEVENT, 8000)
    
    delay = 100
    moving = 0
    movdir = 0
    moving2 = 0
    movdir2 = 0
    enemyNumber = 3
    enemyCouldMove = True
    switch_R1_R2_image = True
    homeSurvive = True
    running_T1 = True
    running_T2 = True
    game_over = False
    
    home_rect = pygame.Rect(BASE_OFFSET + 12 * BRICK_SIZE, BASE_OFFSET + 24 * BRICK_SIZE, 48, 48)
    
    clock = pygame.time.Clock()
    
    def handle_bullet_collisions():
        nonlocal enemyNumber, homeSurvive, game_over
        
        for bullet in player_bullet_manager.get_all_bullets():
            if not bullet.life:
                continue
            
            hit_enemies = pygame.sprite.spritecollide(bullet, allEnemyGroup, False, pygame.sprite.collide_rect)
            for enemy in hit_enemies:
                if not enemy.flash:
                    continue
                bullet.life = False
                if enemy.take_damage():
                    if bang_sound:
                        bang_sound.play()
                    if enemy.isred:
                        prop.spawn()
                    allEnemyGroup.remove(enemy)
                    allTankGroup.remove(enemy)
                    if enemy in redEnemyGroup:
                        redEnemyGroup.remove(enemy)
                    if enemy in greenEnemyGroup:
                        greenEnemyGroup.remove(enemy)
                    if enemy in otherEnemyGroup:
                        otherEnemyGroup.remove(enemy)
                    enemyNumber -= 1
                break
            
            if bullet.life:
                hit_bricks = pygame.sprite.spritecollide(bullet, bgMap.brickGroup, True, pygame.sprite.collide_rect)
                if hit_bricks:
                    bullet.life = False
            
            if bullet.life:
                if bullet.strong:
                    hit_irons = pygame.sprite.spritecollide(bullet, bgMap.ironGroup, True, pygame.sprite.collide_rect)
                    if hit_irons:
                        bullet.life = False
                else:
                    hit_irons = pygame.sprite.spritecollide(bullet, bgMap.ironGroup, False, pygame.sprite.collide_rect)
                    if hit_irons:
                        bullet.life = False
        
        for bullet in enemy_bullet_manager.get_all_bullets():
            if not bullet.life:
                continue
            
            if myTank_T1.alive and pygame.sprite.collide_rect(bullet, myTank_T1):
                bullet.life = False
                if bang_sound:
                    bang_sound.play()
                if myTank_T1.take_damage():
                    mytankGroup.remove(myTank_T1)
                    allTankGroup.remove(myTank_T1)
                moving = 0
            
            if myTank_T2.alive and pygame.sprite.collide_rect(bullet, myTank_T2):
                bullet.life = False
                if bang_sound:
                    bang_sound.play()
                if myTank_T2.take_damage():
                    mytankGroup.remove(myTank_T2)
                    allTankGroup.remove(myTank_T2)
            
            if bullet.life:
                hit_bricks = pygame.sprite.spritecollide(bullet, bgMap.brickGroup, True, pygame.sprite.collide_rect)
                if hit_bricks:
                    bullet.life = False
            
            if bullet.life:
                if bullet.strong:
                    hit_irons = pygame.sprite.spritecollide(bullet, bgMap.ironGroup, True, pygame.sprite.collide_rect)
                    if hit_irons:
                        bullet.life = False
                else:
                    hit_irons = pygame.sprite.spritecollide(bullet, bgMap.ironGroup, False, pygame.sprite.collide_rect)
                    if hit_irons:
                        bullet.life = False
            
            if bullet.life and bullet.rect.colliderect(home_rect):
                bullet.life = False
                homeSurvive = False
                if bang_sound:
                    bang_sound.play()
        
        player_bullets = player_bullet_manager.get_all_bullets()
        enemy_bullets = enemy_bullet_manager.get_all_bullets()
        for p_bullet in player_bullets:
            for e_bullet in enemy_bullets:
                if p_bullet.life and e_bullet.life and pygame.sprite.collide_rect(p_bullet, e_bullet):
                    p_bullet.life = False
                    e_bullet.life = False
    
    def resolve_all_overlaps():
        all_tanks = []
        if myTank_T1.alive:
            all_tanks.append(myTank_T1)
        if myTank_T2.alive:
            all_tanks.append(myTank_T2)
        for enemy in allEnemyGroup:
            all_tanks.append(enemy)
        
        max_iterations = 10
        for _ in range(max_iterations):
            overlaps_resolved = False
            for i in range(len(all_tanks)):
                for j in range(i + 1, len(all_tanks)):
                    tank1 = all_tanks[i]
                    tank2 = all_tanks[j]
                    
                    if tank1.rect.colliderect(tank2.rect):
                        overlap_x = min(tank1.rect.right - tank2.rect.left, 
                                        tank2.rect.right - tank1.rect.left)
                        overlap_y = min(tank1.rect.bottom - tank2.rect.top, 
                                        tank2.rect.bottom - tank1.rect.top)
                        
                        if overlap_x < overlap_y:
                            if tank1.rect.centerx < tank2.rect.centerx:
                                separation = overlap_x // 2 + 1
                                tank1.rect.right -= separation
                                tank2.rect.left += separation
                            else:
                                separation = overlap_x // 2 + 1
                                tank1.rect.left += separation
                                tank2.rect.right -= separation
                        else:
                            if tank1.rect.centery < tank2.rect.centery:
                                separation = overlap_y // 2 + 1
                                tank1.rect.bottom -= separation
                                tank2.rect.top += separation
                            else:
                                separation = overlap_y // 2 + 1
                                tank1.rect.top += separation
                                tank2.rect.bottom -= separation
                        
                        for tank in [tank1, tank2]:
                            if tank.rect.left < BASE_OFFSET:
                                tank.rect.left = BASE_OFFSET
                            if tank.rect.right > SCREEN_WIDTH - BASE_OFFSET:
                                tank.rect.right = SCREEN_WIDTH - BASE_OFFSET
                            if tank.rect.top < BASE_OFFSET:
                                tank.rect.top = BASE_OFFSET
                            if tank.rect.bottom > SCREEN_HEIGHT - BASE_OFFSET:
                                tank.rect.bottom = SCREEN_HEIGHT - BASE_OFFSET
                        
                        overlaps_resolved = True
            
            if not overlaps_resolved:
                break
    
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == MYBULLETNOTCOOLINGEVENT:
                myTank_T1.bulletNotCooling = True
                myTank_T2.bulletNotCooling = True
            
            if event.type == ENEMYBULLETNOTCOOLINGEVENT:
                for each in allEnemyGroup:
                    each.bulletNotCooling = True
            
            if event.type == NOTMOVEEVENT:
                enemyCouldMove = True
            
            if event.type == DELAYEVENT:
                if enemyNumber < 4:
                    enemy = enemyTank.EnemyTank()
                    spawn_positions = [
                        (BASE_OFFSET + 0 * 12 * BRICK_SIZE, BASE_OFFSET),
                        (BASE_OFFSET + 1 * 12 * BRICK_SIZE, BASE_OFFSET),
                        (BASE_OFFSET + 2 * 12 * BRICK_SIZE, BASE_OFFSET)
                    ]
                    spawn_idx = 0
                    placed = False
                    while spawn_idx < 3 and not placed:
                        test_rect = enemy.rect.copy()
                        test_rect.left, test_rect.top = spawn_positions[spawn_idx]
                        can_spawn = True
                        for tank in allTankGroup:
                            if test_rect.colliderect(tank.rect):
                                can_spawn = False
                                break
                        if can_spawn:
                            enemy.rect.left, enemy.rect.top = spawn_positions[spawn_idx]
                            enemy.x = spawn_idx
                            placed = True
                        spawn_idx += 1
                    
                    if placed:
                        allEnemyGroup.add(enemy)
                        allTankGroup.add(enemy)
                        enemyNumber += 1
                        if enemy.isred:
                            redEnemyGroup.add(enemy)
                        elif enemy.kind == 3:
                            greenEnemyGroup.add(enemy)
                        else:
                            otherEnemyGroup.add(enemy)
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_c and pygame.KMOD_CTRL:
                    pygame.quit()
                    sys.exit()
                
                if event.key == pygame.K_e:
                    myTank_T1.levelUp()
                if event.key == pygame.K_q:
                    myTank_T1.levelDown()
                if event.key == pygame.K_3:
                    myTank_T1.levelUp()
                    myTank_T1.levelUp()
                    myTank_T1.level = 3
                if event.key == pygame.K_2:
                    if myTank_T1.speed == 3:
                        myTank_T1.speed = 24
                    else:
                        myTank_T1.speed = 3
                if event.key == pygame.K_1:
                    for x, y in [(11,23),(12,23),(13,23),(14,23),(11,24),(14,24),(11,25),(14,25)]:
                        bgMap.brick = wall.Brick()
                        bgMap.brick.rect.left, bgMap.brick.rect.top = BASE_OFFSET + x * BRICK_SIZE, BASE_OFFSET + y * BRICK_SIZE
                        bgMap.brickGroup.add(bgMap.brick)
                if event.key == pygame.K_4:
                    for x, y in [(11,23),(12,23),(13,23),(14,23),(11,24),(14,24),(11,25),(14,25)]:
                        bgMap.iron = wall.Iron()
                        bgMap.iron.rect.left, bgMap.iron.rect.top = BASE_OFFSET + x * BRICK_SIZE, BASE_OFFSET + y * BRICK_SIZE
                        bgMap.ironGroup.add(bgMap.iron)
        
        resolve_all_overlaps()
        
        if not homeSurvive or (not myTank_T1.alive and not myTank_T2.alive):
            game_over = True
        
        if game_over:
            screen.blit(background_image, (0, 0))
            font = pygame.font.Font(None, 74)
            text = font.render("GAME OVER", True, (255, 0, 0))
            screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, SCREEN_HEIGHT // 2 - 50))
            pygame.display.flip()
            clock.tick(60)
            continue
        
        key_pressed = pygame.key.get_pressed()
        
        if myTank_T1.alive:
            if moving:
                moving -= 1
                if movdir == 0:
                    allTankGroup.remove(myTank_T1)
                    if myTank_T1.moveUp(allTankGroup, bgMap.brickGroup, bgMap.ironGroup):
                        moving += 1
                    allTankGroup.add(myTank_T1)
                    running_T1 = True
                if movdir == 1:
                    allTankGroup.remove(myTank_T1)
                    if myTank_T1.moveDown(allTankGroup, bgMap.brickGroup, bgMap.ironGroup):
                        moving += 1
                    allTankGroup.add(myTank_T1)
                    running_T1 = True
                if movdir == 2:
                    allTankGroup.remove(myTank_T1)
                    if myTank_T1.moveLeft(allTankGroup, bgMap.brickGroup, bgMap.ironGroup):
                        moving += 1
                    allTankGroup.add(myTank_T1)
                    running_T1 = True
                if movdir == 3:
                    allTankGroup.remove(myTank_T1)
                    if myTank_T1.moveRight(allTankGroup, bgMap.brickGroup, bgMap.ironGroup):
                        moving += 1
                    allTankGroup.add(myTank_T1)
                    running_T1 = True
            
            if not moving:
                if key_pressed[pygame.K_w]:
                    moving = 7
                    movdir = 0
                    running_T1 = True
                    allTankGroup.remove(myTank_T1)
                    if myTank_T1.moveUp(allTankGroup, bgMap.brickGroup, bgMap.ironGroup):
                        moving = 0
                    allTankGroup.add(myTank_T1)
                elif key_pressed[pygame.K_s]:
                    moving = 7
                    movdir = 1
                    running_T1 = True
                    allTankGroup.remove(myTank_T1)
                    if myTank_T1.moveDown(allTankGroup, bgMap.brickGroup, bgMap.ironGroup):
                        moving = 0
                    allTankGroup.add(myTank_T1)
                elif key_pressed[pygame.K_a]:
                    moving = 7
                    movdir = 2
                    running_T1 = True
                    allTankGroup.remove(myTank_T1)
                    if myTank_T1.moveLeft(allTankGroup, bgMap.brickGroup, bgMap.ironGroup):
                        moving = 0
                    allTankGroup.add(myTank_T1)
                elif key_pressed[pygame.K_d]:
                    moving = 7
                    movdir = 3
                    running_T1 = True
                    allTankGroup.remove(myTank_T1)
                    if myTank_T1.moveRight(allTankGroup, bgMap.brickGroup, bgMap.ironGroup):
                        moving = 0
                    allTankGroup.add(myTank_T1)
            
            if key_pressed[pygame.K_j]:
                if myTank_T1.bulletNotCooling:
                    if fire_sound:
                        fire_sound.play()
                    player_bullet_manager.fire_bullet(myTank_T1, myTank_T1.level)
                    myTank_T1.bulletNotCooling = False
        
        if myTank_T2.alive:
            if moving2:
                moving2 -= 1
                if movdir2 == 0:
                    allTankGroup.remove(myTank_T2)
                    myTank_T2.moveUp(allTankGroup, bgMap.brickGroup, bgMap.ironGroup)
                    allTankGroup.add(myTank_T2)
                    running_T2 = True
                if movdir2 == 1:
                    allTankGroup.remove(myTank_T2)
                    myTank_T2.moveDown(allTankGroup, bgMap.brickGroup, bgMap.ironGroup)
                    allTankGroup.add(myTank_T2)
                    running_T2 = True
                if movdir2 == 2:
                    allTankGroup.remove(myTank_T2)
                    myTank_T2.moveLeft(allTankGroup, bgMap.brickGroup, bgMap.ironGroup)
                    allTankGroup.add(myTank_T2)
                    running_T2 = True
                if movdir2 == 3:
                    allTankGroup.remove(myTank_T2)
                    myTank_T2.moveRight(allTankGroup, bgMap.brickGroup, bgMap.ironGroup)
                    allTankGroup.add(myTank_T2)
                    running_T2 = True
            
            if not moving2:
                if key_pressed[pygame.K_UP]:
                    allTankGroup.remove(myTank_T2)
                    myTank_T2.moveUp(allTankGroup, bgMap.brickGroup, bgMap.ironGroup)
                    allTankGroup.add(myTank_T2)
                    moving2 = 7
                    movdir2 = 0
                    running_T2 = True
                elif key_pressed[pygame.K_DOWN]:
                    allTankGroup.remove(myTank_T2)
                    myTank_T2.moveDown(allTankGroup, bgMap.brickGroup, bgMap.ironGroup)
                    allTankGroup.add(myTank_T2)
                    moving2 = 7
                    movdir2 = 1
                    running_T2 = True
                elif key_pressed[pygame.K_LEFT]:
                    allTankGroup.remove(myTank_T2)
                    myTank_T2.moveLeft(allTankGroup, bgMap.brickGroup, bgMap.ironGroup)
                    allTankGroup.add(myTank_T2)
                    moving2 = 7
                    movdir2 = 2
                    running_T2 = True
                elif key_pressed[pygame.K_RIGHT]:
                    allTankGroup.remove(myTank_T2)
                    myTank_T2.moveRight(allTankGroup, bgMap.brickGroup, bgMap.ironGroup)
                    allTankGroup.add(myTank_T2)
                    moving2 = 7
                    movdir2 = 3
                    running_T2 = True
            
            if key_pressed[pygame.K_KP0]:
                if myTank_T2.bulletNotCooling:
                    player_bullet_manager.fire_bullet(myTank_T2, myTank_T2.level)
                    myTank_T2.bulletNotCooling = False
        
        myTank_T1.update_protection()
        myTank_T2.update_protection()
        
        for enemy in allEnemyGroup:
            if enemy.flash and enemyCouldMove:
                allTankGroup.remove(enemy)
                enemy.move(allTankGroup, bgMap.brickGroup, bgMap.ironGroup)
                allTankGroup.add(enemy)
                
                if enemy.should_shoot() and enemy.bulletNotCooling:
                    enemy_bullet_manager.fire_bullet(enemy, 0)
                    enemy.bulletNotCooling = False
        
        player_bullet_manager.update()
        enemy_bullet_manager.update()
        handle_bullet_collisions()
        
        prop.update()
        
        screen.blit(background_image, (0, 0))
        
        for each in bgMap.brickGroup:
            screen.blit(each.image, each.rect)
        
        for each in bgMap.ironGroup:
            screen.blit(each.image, each.rect)
        
        if homeSurvive:
            screen.blit(home_image, (BASE_OFFSET + 12 * BRICK_SIZE, BASE_OFFSET + 24 * BRICK_SIZE))
        else:
            screen.blit(home_destroyed_image, (BASE_OFFSET + 12 * BRICK_SIZE, BASE_OFFSET + 24 * BRICK_SIZE))
        
        if not (delay % 5):
            switch_R1_R2_image = not switch_R1_R2_image
        
        if myTank_T1.alive:
            if switch_R1_R2_image and running_T1:
                screen.blit(myTank_T1.tank_R0, (myTank_T1.rect.left, myTank_T1.rect.top))
                running_T1 = False
            else:
                screen.blit(myTank_T1.tank_R1, (myTank_T1.rect.left, myTank_T1.rect.top))
        
        if myTank_T2.alive:
            if switch_R1_R2_image and running_T2:
                screen.blit(myTank_T2.tank_R0, (myTank_T2.rect.left, myTank_T2.rect.top))
                running_T2 = False
            else:
                screen.blit(myTank_T2.tank_R1, (myTank_T2.rect.left, myTank_T2.rect.top))
        
        for each in allEnemyGroup:
            if each.flash:
                if switch_R1_R2_image:
                    screen.blit(each.tank_R0, (each.rect.left, each.rect.top))
                else:
                    screen.blit(each.tank_R1, (each.rect.left, each.rect.top))
            else:
                if each.times > 0:
                    each.times -= 1
                    if each.times <= 10:
                        screen.blit(appearance[2], (BASE_OFFSET + each.x * 12 * BRICK_SIZE, BASE_OFFSET))
                    elif each.times <= 20:
                        screen.blit(appearance[1], (BASE_OFFSET + each.x * 12 * BRICK_SIZE, BASE_OFFSET))
                    elif each.times <= 30:
                        screen.blit(appearance[0], (BASE_OFFSET + each.x * 12 * BRICK_SIZE, BASE_OFFSET))
                    elif each.times <= 40:
                        screen.blit(appearance[2], (BASE_OFFSET + each.x * 12 * BRICK_SIZE, BASE_OFFSET))
                    elif each.times <= 50:
                        screen.blit(appearance[1], (BASE_OFFSET + each.x * 12 * BRICK_SIZE, BASE_OFFSET))
                    elif each.times <= 60:
                        screen.blit(appearance[0], (BASE_OFFSET + each.x * 12 * BRICK_SIZE, BASE_OFFSET))
                    elif each.times <= 70:
                        screen.blit(appearance[2], (BASE_OFFSET + each.x * 12 * BRICK_SIZE, BASE_OFFSET))
                    elif each.times <= 80:
                        screen.blit(appearance[1], (BASE_OFFSET + each.x * 12 * BRICK_SIZE, BASE_OFFSET))
                    elif each.times <= 90:
                        screen.blit(appearance[0], (BASE_OFFSET + each.x * 12 * BRICK_SIZE, BASE_OFFSET))
                if each.times == 0:
                    each.flash = True
        
        player_bullet_manager.draw(screen)
        enemy_bullet_manager.draw(screen)
        
        if prop.life:
            screen.blit(prop.image, prop.rect)
            
            if myTank_T1.alive and pygame.sprite.collide_rect(myTank_T1, prop):
                effect = prop.apply_effect(myTank_T1, None)
                if effect == "destroy_all_enemies":
                    for enemy in list(allEnemyGroup):
                        if bang_sound:
                            bang_sound.play()
                        allEnemyGroup.remove(enemy)
                        allTankGroup.remove(enemy)
                        if enemy in redEnemyGroup:
                            redEnemyGroup.remove(enemy)
                        if enemy in greenEnemyGroup:
                            greenEnemyGroup.remove(enemy)
                        if enemy in otherEnemyGroup:
                            otherEnemyGroup.remove(enemy)
                        enemyNumber -= 1
                elif effect == "freeze_enemies":
                    enemyCouldMove = False
                elif effect == "protect_home":
                    bgMap.protect_home()
                prop.life = False
            
            if myTank_T2.alive and pygame.sprite.collide_rect(myTank_T2, prop):
                effect = prop.apply_effect(myTank_T2, None)
                if effect == "destroy_all_enemies":
                    for enemy in list(allEnemyGroup):
                        if bang_sound:
                            bang_sound.play()
                        allEnemyGroup.remove(enemy)
                        allTankGroup.remove(enemy)
                        if enemy in redEnemyGroup:
                            redEnemyGroup.remove(enemy)
                        if enemy in greenEnemyGroup:
                            greenEnemyGroup.remove(enemy)
                        if enemy in otherEnemyGroup:
                            otherEnemyGroup.remove(enemy)
                        enemyNumber -= 1
                elif effect == "freeze_enemies":
                    enemyCouldMove = False
                elif effect == "protect_home":
                    bgMap.protect_home()
                prop.life = False
        
        delay -= 1
        if not delay:
            delay = 100
        
        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        pass
    except:
        traceback.print_exc()
        pygame.quit()
        input()
