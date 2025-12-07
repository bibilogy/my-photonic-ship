import pygame
from pygame.sprite import Sprite
from pygame import Surface
import random
from pygame.locals import (
    K_UP,
    K_DOWN,
    K_LEFT,
    K_RIGHT,
)

class Bullet(Sprite):
    def __init__(self, screen, ship):
        super(Bullet, self).__init__()
        self.screen = screen
        self.surf = Surface((20, 5))
        self.surf.fill((255, 255, 0))
        # ✓ Now ship is defined
        self.rect = self.surf.get_rect(midleft=(ship.rect.right, ship.rect.centery))
        self.speed = 10

    def update(self):
        self.rect.move_ip(self.speed, 0)
        # ✓ Now self.screen exists
        if self.rect.left > self.screen.get_width():
            self.kill()

class Ship(Sprite):
    def __init__(self, screen):
        super(Ship, self).__init__()
        self.screen = screen
        self.surf = Surface((60, 20))
        self.surf.fill((170, 255, 0))
        self.rect = self.surf.get_rect()
        self.can_shoot = True
        self.shoot_cooldown = 0
        self.can_teleport = True
        self.teleport_cooldown = 0

    def teleport(self, enemies):
        screen_width = self.screen.get_width()
        screen_height = self.screen.get_height()
        max_attempts = 100  # For infinite loop prevention
        attempts = 0

        while attempts < max_attempts:
            # Generate random position
            new_x = random.randint(0, screen_width - self.rect.width)
            new_y = random.randint(0, screen_height - self.rect.height)

            # Temporarily move ship to new position
            old_pos = self.rect.center
            self.rect.center = (new_x + self.rect.width // 2, new_y + self.rect.height // 2)

            # Check if this position collides with any enemy
            if not pygame.sprite.spritecollideany(self, enemies):
                # Safe position found!
                return

            # Collision detected, restore old position and try again
            self.rect.center = old_pos
            attempts += 1

        # If no safe position found after max attempts, keep current position
        return


    def update(self, screen, pressed_keys):
        screen_width = screen.get_width()
        screen_height = screen.get_height()
        if pressed_keys[K_UP]:
            self.rect.move_ip(0, -5)
        if pressed_keys[K_DOWN]:
            self.rect.move_ip(0, 5)
        if pressed_keys[K_LEFT]:
            self.rect.move_ip(-5, 0)
        if pressed_keys[K_RIGHT]:
            self.rect.move_ip(5, 0)

        # Keep the ship within the screen
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > screen_width:
            self.rect.right = screen_width
        if self.rect.top <= 0:
            self.rect.top = 0
        if self.rect.bottom >= screen_height:
            self.rect.bottom = screen_height

class Enemy(Sprite):
    def __init__(self, screen):
        super(Enemy, self).__init__()
        self.surf = Surface((20, 10))
        self.surf.fill((255, 0, 0))
        screen_width = screen.get_width()
        screen_height = screen.get_height()
        self.x = random.randint(screen_width + 20, screen_width + 100)
        self.y = random.randint(0, screen_height)
        self.rect = self.surf.get_rect(center=(self.x, self.y))
        self.speed = random.randint(5, 20)

    def update(self):
        self.rect.move_ip(-self.speed, 0)
        if self.rect.right < 0:
            self.kill()


class Score:
    def __init__(self, screen):
        self.screen = screen
        self.score = 0
        self.font = None

    def get_font(self):
        if self.font is None:
            self.font = pygame.font.SysFont("arial", 24)
        return self.font

    def update(self):
        self.score += 1
        self.draw()

    def draw(self):
        font = self.get_font()
        text_surface = font.render(f"Score: {self.score}", True, (255, 255, 255))
        self.screen.blit(text_surface, (10, 10))

    def __str__(self):
        return str(self.score)

class Settings:
    def __init__(self, screen_width, screen_height, fps, freeze_duration, teleport_cooldown, shoot_cooldown, enemy_creation_rate, message_time):
        self.SCREEN_WIDTH = screen_width
        self.SCREEN_HEIGHT = screen_height
        self.FPS = fps
        self.FREEZE_DURATION = freeze_duration
        self.TELEPORT_COOLDOWN = teleport_cooldown
        self.SHOOT_COOLDOWN = shoot_cooldown
        self.ENEMY_CREATION_RATE = enemy_creation_rate
        self.MESSAGE_TIME = message_time
        self.game_running = True
        self.there_is_message = False
        self.can_shoot = True
        self.shoot_cooldown = 0
        self.frozen = False
        self.freeze_timer = 0
        self.can_teleport = True
        self.teleport_cooldown = 0

    def is_there_message(self):
        return self.there_is_message

    def set_message(self):
        self.there_is_message = True

    def is_frozen(self):
        return self.frozen

    def freeze(self):
        self.frozen = True
        self.freeze_timer = 0

    def unfreeze(self):
        self.frozen = False

    def start_shoot_cooldown(self):
        self.can_shoot = False
        self.shoot_cooldown = 0

    def has_shot(self):
        return not self.can_shoot

    def start_teleport_cooldown(self):
        self.can_teleport = False
        self.teleport_cooldown = 0

    def can_teleport_now(self):
        return self.can_teleport

    def check_events(self):
        # Update freeze timer
        if self.frozen:
            self.freeze_timer += 1
            if self.freeze_timer >= self.FREEZE_DURATION:
                self.unfreeze()

        # Update teleport cooldown
        if not self.can_teleport:
            self.teleport_cooldown += 1
            if self.teleport_cooldown >= self.TELEPORT_COOLDOWN:
                self.can_teleport = True

        # Update shoot cooldown
        if not self.can_shoot:
            self.shoot_cooldown += 1
            if self.shoot_cooldown >= self.SHOOT_COOLDOWN:
                self.can_shoot = True


