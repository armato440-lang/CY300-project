"""
ZOMBIE APOCALYPSE - CHECKPOINT 2 (CLASS-BASED VERSION)

Controls:
    W / A / S / D : Move
    Left mouse     : Shoot toward cursor
    M              : Toggle sound on/off
    R              : Restart after game over
    Q              : Quit after game over

Keep the assets folder beside this file:
    assets/images
    assets/sounds
    assets/music

Classes:
Asset Manager - Loads and stores all images and sounds used by the game.
Player - Stores the player's position, health, movement, and animation.
Bullet - A projectile that travels in a fixed direction.
Zombie - A zombie that spawns at a screen edge and follows the player
Health Power Up - A health package that restores one health point when collected.
Game - Controls the game loop, events, game rules, and drawing. 
"""

import os
import random
import math
import pygame


# ---------------------------------------------------------
# GAME SETTINGS
# ---------------------------------------------------------

SCREEN_WIDTH = 900
SCREEN_HEIGHT = 600
FPS = 60

PLAYER_SIZE = 30
PLAYER_SPEED = 5
ZOMBIE_SIZE = 30
BULLET_SPEED = 10
BULLET_SIZE = 5

STARTING_HEALTH = 3
MAX_HEALTH = 3

SOUND_VOLUME = 0.55
ANIMATION_DELAY = 130

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_DIR = os.path.join(BASE_DIR, "assets", "images")
SOUND_DIR = os.path.join(BASE_DIR, "assets", "sounds")
MUSIC_DIR = os.path.join(BASE_DIR, "assets", "music")


# ---------------------------------------------------------
# ASSETS
# ---------------------------------------------------------

class AssetManager:
    """Loads and stores all images and sounds used by the game."""

    def __init__(self):
        self.images = {}
        self.sounds = {}
        self.audio_available = False

    def initialize_audio(self):
        try:
            pygame.mixer.init()
            self.audio_available = True
        except pygame.error as error:
            print("Audio is unavailable:", error)
            self.audio_available = False

    def load_image(self, filename, size):
        path = os.path.join(IMAGE_DIR, filename)
        try:
            image = pygame.image.load(path).convert_alpha()
            return pygame.transform.smoothscale(image, size)
        except (pygame.error, FileNotFoundError) as error:
            print("Image could not be loaded:", path, "-", error)
            return None

    def load_sound(self, filename, volume=SOUND_VOLUME):
        if not self.audio_available:
            return None

        path = os.path.join(SOUND_DIR, filename)
        try:
            sound = pygame.mixer.Sound(path)
            sound.set_volume(volume)
            return sound
        except (pygame.error, FileNotFoundError) as error:
            print("Sound could not be loaded:", path, "-", error)
            return None

    def load_all(self):
        image_files = {
            "player_idle": "player_idle.png",
            "player_walk1": "player_walk1.png",
            "player_walk2": "player_walk2.png",
            "player_hurt": "player_hurt.png",
            "zombie_idle": "zombie_idle.png",
            "zombie_walk1": "zombie_walk1.png",
            "zombie_walk2": "zombie_walk2.png",
            "zombie_hurt": "zombie_hurt.png",
        }

        for key, filename in image_files.items():
            self.images[key] = self.load_image(filename, (64, 64))

        if self.audio_available:
            sound_files = {
                "shoot": ("shoot.ogg", 0.35),
                "zombie_hit": ("zombie_hit.ogg", 0.55),
                "player_hurt": ("player_hurt.ogg", 0.65),
                "ready": ("ready.ogg", 0.65),
                "fight": ("fight.ogg", 0.65),
                "game_over": ("game_over.ogg", 0.70),
            }
            for key, (filename, volume) in sound_files.items():
                self.sounds[key] = self.load_sound(filename, volume)

    def play_music(self):
        if not self.audio_available:
            return
        music_path = os.path.join(MUSIC_DIR, "background.mp3")
        try:
            pygame.mixer.music.load(music_path)
            pygame.mixer.music.set_volume(0.25)
            pygame.mixer.music.play(-1)
            print("Background music is playing!")
        except pygame.error as error:
            print("Music loading error:", error)

    def play_sound(self, sound_name, muted):
        sound = self.sounds.get(sound_name)
        if sound is not None and not muted:
            sound.play()

    def stop_all(self):
        if self.audio_available:
            pygame.mixer.stop()


# ---------------------------------------------------------
# GAME OBJECTS
# ---------------------------------------------------------

class Player:
    """Stores the player's position, health, movement, and animation."""

    def __init__(self):
        self.x = SCREEN_WIDTH // 2
        self.y = SCREEN_HEIGHT // 2
        self.health = STARTING_HEALTH
        self.moving = False
        self.last_direction = 1
        self.animation_frame = 0
        self.animation_timer = 0

    def move(self, dt):
        keys = pygame.key.get_pressed()
        old_x, old_y = self.x, self.y

        if keys[pygame.K_w]:
            self.y -= PLAYER_SPEED
        if keys[pygame.K_s]:
            self.y += PLAYER_SPEED
        if keys[pygame.K_a]:
            self.x -= PLAYER_SPEED
            self.last_direction = -1
        if keys[pygame.K_d]:
            self.x += PLAYER_SPEED
            self.last_direction = 1

        self.x = max(PLAYER_SIZE, min(SCREEN_WIDTH - PLAYER_SIZE, self.x))
        self.y = max(PLAYER_SIZE, min(SCREEN_HEIGHT - PLAYER_SIZE, self.y))

        self.moving = self.x != old_x or self.y != old_y

        if self.moving:
            self.animation_timer += dt
            if self.animation_timer >= ANIMATION_DELAY:
                self.animation_frame = 1 - self.animation_frame
                self.animation_timer = 0
        else:
            self.animation_frame = 0
            self.animation_timer = 0

    def shoot(self, target_x, target_y):
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.sqrt(dx ** 2 + dy ** 2)

        if distance == 0:
            return None

        return Bullet(self.x, self.y, dx / distance, dy / distance)

    def draw(self, screen, images, mouse_x):
        if self.moving:
            key = "player_walk1" if self.animation_frame == 0 else "player_walk2"
        else:
            key = "player_idle"

        image = images.get(key) or images.get("player_idle")
        if image is not None:
            if mouse_x < self.x:
                image = pygame.transform.flip(image, True, False)
            rect = image.get_rect(center=(int(self.x), int(self.y)))
            screen.blit(image, rect)
        else:
            pygame.draw.circle(
                screen, (50, 150, 255),
                (int(self.x), int(self.y)), PLAYER_SIZE
            )


class Bullet:
    """A projectile that travels in a fixed direction."""

    def __init__(self, x, y, dx, dy):
        self.x = x
        self.y = y
        self.dx = dx
        self.dy = dy

    def move(self):
        self.x += self.dx * BULLET_SPEED
        self.y += self.dy * BULLET_SPEED

    def is_off_screen(self):
        return (
            self.x < 0 or self.x > SCREEN_WIDTH
            or self.y < 0 or self.y > SCREEN_HEIGHT
        )

    def draw(self, screen):
        pygame.draw.circle(
            screen, (255, 230, 70),
            (int(self.x), int(self.y)), BULLET_SIZE
        )


class Zombie:
    """A zombie that spawns at a screen edge and follows the player."""

    def __init__(self, level):
        side = random.randint(1, 4)

        if side == 1:
            self.x, self.y = 0, random.randint(0, SCREEN_HEIGHT)
        elif side == 2:
            self.x, self.y = SCREEN_WIDTH, random.randint(0, SCREEN_HEIGHT)
        elif side == 3:
            self.x, self.y = random.randint(0, SCREEN_WIDTH), 0
        else:
            self.x, self.y = random.randint(0, SCREEN_WIDTH), SCREEN_HEIGHT

        self.speed = 1.5 + (level * 0.3)
        self.animation_frame = 0
        self.animation_timer = 0
        self.last_direction = 1

    def move_toward(self, player, dt):
        dx = player.x - self.x
        dy = player.y - self.y
        distance = math.sqrt(dx ** 2 + dy ** 2)

        if distance != 0:
            self.last_direction = 1 if dx >= 0 else -1
            self.x += (dx / distance) * self.speed
            self.y += (dy / distance) * self.speed

        self.animation_timer += dt
        if self.animation_timer >= ANIMATION_DELAY:
            self.animation_frame = 1 - self.animation_frame
            self.animation_timer = 0

    def touches_player(self, player):
        distance = math.sqrt(
            (player.x - self.x) ** 2 + (player.y - self.y) ** 2
        )
        return distance < PLAYER_SIZE + ZOMBIE_SIZE - 20

    def is_hit_by(self, bullet):
        distance = math.sqrt(
            (bullet.x - self.x) ** 2 + (bullet.y - self.y) ** 2
        )
        return distance < ZOMBIE_SIZE + BULLET_SIZE

    def draw(self, screen, images):
        key = "zombie_walk1" if self.animation_frame == 0 else "zombie_walk2"
        image = images.get(key) or images.get("zombie_idle")

        if image is not None:
            if self.last_direction < 0:
                image = pygame.transform.flip(image, True, False)
            rect = image.get_rect(center=(int(self.x), int(self.y)))
            screen.blit(image, rect)
        else:
            pygame.draw.circle(
                screen, (50, 200, 50),
                (int(self.x), int(self.y)), ZOMBIE_SIZE
            )


class HealthPowerUp:
    """A health package that restores one health point when collected."""

    def __init__(self):
        self.x = random.randint(50, SCREEN_WIDTH - 50)
        self.y = random.randint(50, SCREEN_HEIGHT - 50)

    def collected_by(self, player):
        distance = math.sqrt(
            (player.x - self.x) ** 2 + (player.y - self.y) ** 2
        )
        return distance < 30 and player.health < MAX_HEALTH

    def draw(self, screen):
        x, y = int(self.x), int(self.y)
        pygame.draw.rect(screen, (220, 45, 45), (x - 11, y - 4, 22, 8))
        pygame.draw.rect(screen, (220, 45, 45), (x - 4, y - 11, 8, 22))


# ---------------------------------------------------------
# GAME
# ---------------------------------------------------------

class Game:
    """Controls the game loop, events, game rules, and drawing."""

    def __init__(self):
        pygame.init()

        self.assets = AssetManager()
        self.assets.initialize_audio()

        # Create the display before loading images. convert_alpha() needs
        # an initialized display mode to work correctly.
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Zombie Apocalypse - Checkpoint 2")
        self.clock = pygame.time.Clock()

        # Load assets only after the display has been created.
        self.assets.load_all()
        self.assets.play_music()

        self.running = True
        self.muted = False
        self.game_active = True
        self.game_over_sound_played = False

        self.reset_game()
        self.assets.play_sound("ready", self.muted)
        self.assets.play_sound("fight", self.muted)

    def reset_game(self):
        self.player = Player()
        self.bullets = []
        self.zombies = []
        self.powerups = []

        self.score = 0
        self.level = 1
        self.zombie_timer = 0
        self.powerup_timer = 0

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_m:
                    self.muted = not self.muted
                    if self.muted:
                        self.assets.stop_all()
                    else:
                        self.assets.play_sound("fight", self.muted)

                if not self.game_active and event.key == pygame.K_r:
                    self.reset_game()
                    self.game_active = True
                    self.game_over_sound_played = False
                    self.assets.play_sound("ready", self.muted)
                    self.assets.play_sound("fight", self.muted)

                elif not self.game_active and event.key == pygame.K_q:
                    self.running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and self.game_active:
                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    bullet = self.player.shoot(mouse_x, mouse_y)
                    if bullet is not None:
                        self.bullets.append(bullet)
                        self.assets.play_sound("shoot", self.muted)

    def update(self, dt):
        self.player.move(dt)

        self.zombie_timer += 1
        spawn_rate = max(15, 60 - (self.level * 5))
        if self.zombie_timer >= spawn_rate:
            self.zombies.append(Zombie(self.level))
            self.zombie_timer = 0

        self.powerup_timer += 1
        if self.powerup_timer >= 600:
            self.powerups.append(HealthPowerUp())
            self.powerup_timer = 0

        for bullet in self.bullets:
            bullet.move()
        self.bullets = [bullet for bullet in self.bullets if not bullet.is_off_screen()]

        for zombie in self.zombies:
            zombie.move_toward(self.player, dt)

        self.check_bullet_collisions()
        self.check_zombie_collisions()
        self.check_powerup_collisions()

        self.level = (self.score // 10) + 1

        if self.player.health <= 0:
            self.game_active = False

    def check_bullet_collisions(self):
        for bullet in self.bullets[:]:
            for zombie in self.zombies[:]:
                if zombie.is_hit_by(bullet):
                    if bullet in self.bullets:
                        self.bullets.remove(bullet)
                    if zombie in self.zombies:
                        self.zombies.remove(zombie)
                    self.score += 1
                    self.assets.play_sound("zombie_hit", self.muted)
                    break

    def check_zombie_collisions(self):
        for zombie in self.zombies[:]:
            if zombie.touches_player(self.player):
                self.player.health -= 1
                self.zombies.remove(zombie)
                self.assets.play_sound("player_hurt", self.muted)

    def check_powerup_collisions(self):
        for powerup in self.powerups[:]:
            if powerup.collected_by(self.player):
                self.player.health += 1
                self.powerups.remove(powerup)

    def draw_background(self):
        self.screen.fill((35, 42, 38))
        grid_color = (43, 51, 45)

        for x in range(0, SCREEN_WIDTH, 50):
            pygame.draw.line(
                self.screen, grid_color, (x, 0), (x, SCREEN_HEIGHT), 1
            )
        for y in range(0, SCREEN_HEIGHT, 50):
            pygame.draw.line(
                self.screen, grid_color, (0, y), (SCREEN_WIDTH, y), 1
            )

    def draw_hud(self):
        font = pygame.font.Font(None, 30)
        hud_items = [
            ("Score: " + str(self.score), (20, 18)),
            ("Level: " + str(self.level), (20, 48)),
            ("Health: " + str(self.player.health), (20, 78)),
        ]

        for message, position in hud_items:
            self.screen.blit(font.render(message, True, (255, 255, 255)), position)

        small_font = pygame.font.Font(None, 24)
        controls = small_font.render(
            "WASD: Move | Mouse: Shoot | M: Mute",
            True, (220, 220, 220)
        )
        self.screen.blit(controls, (20, SCREEN_HEIGHT - 30))

        status = "Sound: OFF (M)" if self.muted else "Sound: ON (M)"
        status_surface = small_font.render(status, True, (255, 230, 120))
        self.screen.blit(status_surface, (SCREEN_WIDTH - 140, 45))

    def draw_game(self):
        self.draw_background()
        mouse_x, _ = pygame.mouse.get_pos()

        self.player.draw(self.screen, self.assets.images, mouse_x)

        for bullet in self.bullets:
            bullet.draw(self.screen)

        for zombie in self.zombies:
            zombie.draw(self.screen, self.assets.images)

        for powerup in self.powerups:
            powerup.draw(self.screen)

        self.draw_hud()

    def draw_game_over(self):
        self.screen.fill((20, 20, 20))
        font = pygame.font.Font(None, 64)
        small_font = pygame.font.Font(None, 34)

        title = font.render("GAME OVER", True, (255, 65, 65))
        final_score = small_font.render(
            "Final Score: " + str(self.score), True, (255, 255, 255)
        )
        instructions = small_font.render(
            "Press R to Restart or Q to Quit", True, (255, 255, 255)
        )

        self.screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 210)))
        self.screen.blit(
            final_score, final_score.get_rect(center=(SCREEN_WIDTH // 2, 290))
        )
        self.screen.blit(
            instructions, instructions.get_rect(center=(SCREEN_WIDTH // 2, 360))
        )

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS)
            self.handle_events()

            if self.game_active:
                self.update(dt)
                self.draw_game()
            else:
                self.draw_game_over()
                if not self.game_over_sound_played:
                    self.assets.play_sound("game_over", self.muted)
                    self.game_over_sound_played = True

            pygame.display.flip()

        pygame.quit()


# ---------------------------------------------------------
# START THE GAME
# ---------------------------------------------------------

if __name__ == "__main__":
    game = Game()
    game.run()
