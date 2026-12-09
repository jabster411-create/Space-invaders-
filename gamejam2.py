import pygame
import time
import random
import math

import pygame.font
import os
import gif_pygame
pygame.init()
pygame.mixer.init()

pygame.mixer.music.load("spacemusic.mp3")
pygame.mixer.music.set_volume(0.5)
pygame.mixer.music.play(loops=-2)



Shoot_sound = pygame.mixer.Sound("lazer.wav")
Shoot_sound.set_volume(0.6)

Spawn_sound = pygame.mixer.Sound("spawn.mp3")
Spawn_sound.set_volume(0.8)

Kill_sound = pygame.mixer.Sound("invaderkilled.wav")
Kill_sound.set_volume(0.6)

WIDTH, HEIGHT = 1000, 800

BG = (0, 0, 0,)
FPS = 60
SHOT_SPEED = 0.2
# The jumping
GRAVITY = 0.5
JUMP_STRENGTH = -20
y_velocity = 0
is_jumping = False
FLOOR_Y = HEIGHT - 80
# this is SPEED stuff
WALK_SPEED = 5
SPRINT_SPEED = 12
ENEMY_SPEED = 7
# SPEED cooldown block
sprint_timer = 0
cooldown_end_time = 0
MAX_SPRINT_FRAMES = 120

# the HEALTH/GOAL system
MAX_HEALTH = 10
health = MAX_HEALTH
score = 0

screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
pygame.display.set_caption("SPACE INVADERS+++")
# the player and enemy setup
PLAYER_WIDTH, PLAYER_HEIGHT = 95, 80
ENEMY_SIZE = 70

PLAYER_START = (100, FLOOR_Y - PLAYER_HEIGHT + 15)
ENEMY_START = [
    (WIDTH - ENEMY_SIZE -100, 100),
    (100,100),
    (50,100),
    (0,10),
    (100, HEIGHT - 100),
    (WIDTH -100, 150),



]



player = pygame.Rect(PLAYER_START[0], PLAYER_START[1], PLAYER_WIDTH, PLAYER_HEIGHT)
player_image = pygame.image.load("cool2.png").convert_alpha()
player_image = pygame.transform.scale(player_image, (PLAYER_WIDTH, PLAYER_HEIGHT))

enemy_gif = gif_pygame.load("Invaders.gif")
gif_pygame.transform.scale(enemy_gif, (ENEMY_SIZE, ENEMY_SIZE))
for frame, duration in enemy_gif.frames:
    frame.set_colorkey((0, 0, 0))
#enemy settings
patrol_waypoints = [
    (WIDTH - 150, 150),
    (300, 150),
    (300, 350),
    (300, 100),
    (100, 50),
    (WIDTH - 150, 350),
    (WIDTH - 80, 50)
]
DETECT_RADIUS = 550
SPAWN_INERVAL = 2

def draw_health_bar(surface, x, y, width, height, current_hp, max_hp):
    ratio = max(0, current_hp / max_hp)
    pygame.draw.rect(surface, (200, 0, 0), (x, y, width, height))
    # Green current health bar
    pygame.draw.rect(surface, (0, 200, 0), (x, y, width * ratio, height))
    pygame.draw.rect(surface, (255, 255, 255), (x, y, width, height), 2)

def create_enemy(): 
    spawn = random.choice(ENEMY_START)
    rect = pygame.Rect(spawn[0], spawn[1], ENEMY_SIZE, ENEMY_SIZE)
    return {
        "rect": rect,
        "hitbox": rect.inflate(-45, -45),
        "waypoint": 0
    }

enemies = [create_enemy()]
projectiles = []
last_spawn_time = time.time()

platforms = [
    pygame.Rect(300, FLOOR_Y - 150, 250, 20),
    pygame.Rect(700, FLOOR_Y - 280, 250, 20),
    pygame.Rect(1150, FLOOR_Y - 150, 250, 20),
    pygame.Rect(1500, FLOOR_Y - 300, 250, 20),
]
    
def move_projectiles(projectiles, enemies, player, dt):
    hits = 0
    # We loop a copy of our list
    #   this way, if we remove a shot, it doesn't
    #   affect our loop
    for shot_info in projectiles.copy():
        # The first thing in our shot_info tuple is the direction
        direction_x = shot_info[0][0]
        direction_y = shot_info[0][1]

        # The second thing in our shot_info tuple is the rect
        shot = shot_info[1]
        
        # We move the x and y values based on the direction vectors and our different in time
        shot.x += direction_x * dt * SHOT_SPEED
        shot.y += direction_y * dt * SHOT_SPEED

        if not screen.get_rect().colliderect(shot):
            projectiles.remove(shot_info)
            continue

        for enemy in enemies.copy():
            #for target in row.copy():
                if shot.colliderect(enemy["hitbox"]):
                    projectiles.remove(shot_info)
                    Kill_sound.play()
                    enemies.remove(enemy)
                    hits += 1 
                    break # We only want each shot to hit 1 target
    return hits

start_time = time.time()
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FONT = pygame.font.Font("LEDCalculator.ttf", 50)



running = True
while running:
    dt = clock.tick(FPS)
    shoot = False
    restart = False
    bullet_x, bullet_y = 0,0
    keys = pygame.key.get_pressed()
    current_time = pygame.time.get_ticks()

    current_speed = WALK_SPEED
    on_cooldown = current_time < cooldown_end_time

    if not on_cooldown:
        if keys[pygame.K_LSHIFT] and (keys[pygame.K_a] or keys [pygame.K_d]):
            current_speed = SPRINT_SPEED
            sprint_timer += 1
            if sprint_timer >= MAX_SPRINT_FRAMES:
                cooldown_end_time = current_time + 1000
        else:
            if sprint_timer > 0:
                sprint_timer -= 1
    else:
        if sprint_timer == 0:
            sprint_timer -= 2
        if sprint_timer < 0:
            sprint_timer = 0


    if keys[pygame.K_a] and player.x - current_speed > 0:
        player.x -= current_speed
    if keys[pygame.K_d] and player.x + current_speed + player.width < WIDTH:
        player.x += current_speed


    if time.time() - last_spawn_time >= SPAWN_INERVAL:
        enemies.append(create_enemy())
        last_spawn_time = time.time()
        Spawn_sound.play()


    for e in enemies:
        rect = e["rect"]
        dist_to_player = math.hypot(player.centerx - rect.centerx, player.centery - rect.centery)

        if dist_to_player < DETECT_RADIUS:
            target_x, target_y = player.centerx, player.centery
            chasing = False
        else:
            target_x, target_y = patrol_waypoints[e["waypoint"]]
            chasing = False

        direction_x = target_x - rect.centerx
        direction_y = target_y - rect.centery
        distance = math.hypot(direction_x, direction_y)

        if distance > 0:
            rect.x += round(direction_x / distance * ENEMY_SPEED)
            rect.y += round(direction_y / distance * ENEMY_SPEED)
        
        if not chasing and distance < 10:
            e["waypoint"] = (e["waypoint"] + 1) % len(patrol_waypoints)

        e["hitbox"].center = rect.center

        if e["hitbox"].colliderect(player):
            health -= 1
            enemies.remove(e)
            Kill_sound.play()
            if health <= 0:
                restart = True


    if time.time() - start_time >= 100:
        restart = True
        print("HELL YEAH DUDE YOU WON")
        print(f"you had {score}")


  

        

    
 
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                restart = True
            if event.key == pygame.K_ESCAPE:
                running = False
    if event.type == pygame.MOUSEBUTTONDOWN:
        if event.button == 1:
            shoot = True
            Shoot_sound.play()
            click_x, click_y = event.pos



    if restart:
        player.x, player.y = PLAYER_START
        enemies = [create_enemy()]
        projectiles = []
        last_spawn_time = time.time()
        y_velocity = 0
        is_jumping = False
        sprint_timer = 0
        cooldown_end_time = 0
        health = MAX_HEALTH
        score = 0
        start_time = time.time()


        
    if shoot:
        shot = pygame.Rect(0, 0, 8, 16)
        shot.midbottom = player.midtop

            # We calculate the different in x and y from our click and our player
        dx_to_p = click_x - player.x
        dy_to_p = click_y - player.y
        mag = math.hypot(dx_to_p, dy_to_p) or 1.0

            
        shot_info = ((dx_to_p/mag, dy_to_p/mag), shot)
        projectiles.append(shot_info)
        
    score += move_projectiles(projectiles, enemies, player, dt)
    

        #direction = move_enemies(enemies, direction)

    


    




  
    screen.fill(BG)
    pygame.draw.rect(screen, (137, 81, 41), (0, FLOOR_Y, WIDTH, HEIGHT - FLOOR_Y))
    pygame.draw.rect(screen, (137, 81, 41), (0, FLOOR_Y, WIDTH, 30))
    screen.blit(player_image, (player.x, player.y))

    for e in enemies:
        enemy_gif.render(screen, (e["rect"].x, e["rect"].y))
    

    for shot in projectiles:
        pygame.draw.rect(screen, "gold", shot[1])

    elapsed = int(time.time() - start_time)
    time_text = FONT.render(f"Time: {elapsed}s | Enemies: {len(enemies)}", True, "white")
    screen.blit(time_text, (10, 10))
    
    draw_health_bar(screen, 10, 70, 250, 25, health, MAX_HEALTH)
    score_text = FONT.render(f"Score: {int(score / 1)}",  True, "white")
    screen.blit(score_text, (10, 105))

    pygame.display.flip()
