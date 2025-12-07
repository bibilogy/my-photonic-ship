try:
    import pygame
except:
    import subprocess, sys
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pygame"])
    import pygame

from pygame.locals import K_ESCAPE, K_SPACE, K_f, K_r, KEYDOWN
from Entities import Ship, Enemy, Bullet, Score, Settings

settings = Settings(screen_width=800,
                    screen_height=320,
                    fps=60, # screen refresh rate: 60 frames per second
                    freeze_duration=120, # freeze duration: 2 seconds at 60 FPS
                    teleport_cooldown = 300, # disable teleport for 5 seconds
                    shoot_cooldown=30, # disable shooting for 1 second
                    enemy_creation_rate=250, # create an enemy each 250 ms
                    message_time=2000)

# Initialize pygame
pygame.init()
screen = pygame.display.set_mode([settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT])
score = Score(screen)

# Create ship
ship = Ship(screen)

# Create groups
enemies = pygame.sprite.Group()
bullets = pygame.sprite.Group()
all_sprites = pygame.sprite.Group()
all_sprites.add(ship)

# Enemy creation timer
ADDENEMY = pygame.USEREVENT + 1
pygame.time.set_timer(ADDENEMY, settings.ENEMY_CREATION_RATE)

def create_enemy():
    new_enemy = Enemy(screen)
    enemies.add(new_enemy)
    all_sprites.add(new_enemy)

def fire_bullet():
    new_bullet = Bullet(screen, ship)
    bullets.add(new_bullet)
    all_sprites.add(new_bullet)

# Game loop
while settings.game_running:
    # Clear screen
    screen.fill((0, 0, 0))
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == ADDENEMY and not settings.is_frozen():
            create_enemy()
        elif event.type == KEYDOWN:
            if event.key == K_ESCAPE:
                settings.game_running = False
            if event.key == K_SPACE and not settings.has_shot():
                fire_bullet()
                settings.start_shoot_cooldown()
            if event.key == K_f and not settings.is_frozen():
                settings.freeze()
            if event.key == K_r and settings.can_teleport_now():
                ship.teleport(enemies)
                settings.start_teleport_cooldown()


    # Update enemies and bullets
    if not settings.is_frozen():
        enemies.update()
    bullets.update()

    # update gameplay events
    settings.check_events()

    # Update ship
    pressed_keys = pygame.key.get_pressed()
    ship.update(screen, pressed_keys)

    # Check collision between ship and enemies
    if pygame.sprite.spritecollideany(ship, enemies):
        ship.kill()
        settings.game_running = False
        my_font = pygame.font.SysFont('arial', 48)
        text_surface = my_font.render("Game Over!", True, (255, 0, 0))
        screen.blit(text_surface, (settings.SCREEN_WIDTH // 3, settings.SCREEN_HEIGHT // 3))
        settings.set_message()

    # Check collision between bullets and enemies
    pygame.sprite.groupcollide(bullets, enemies, True, True)

    # Draw all sprites
    for entity in all_sprites:
        screen.blit(entity.surf, entity.rect)

    # Update score, it counts up every frame
    score.update()

    # Update display
    pygame.display.flip()
    if settings.is_there_message():
        pygame.time.wait(settings.MESSAGE_TIME)
    pygame.time.Clock().tick(settings.FPS)

pygame.quit()