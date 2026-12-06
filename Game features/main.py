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
MUSIC_VOLUME = 0.25
ANIMATION_DELAY = 130

CHARACTERS = ["Adventurer", "Female", "Player", "Soldier"]
ENVIRONMENTS = ["Dirt Field", "Grass Field", "Stone Ground"]

# These are the three background images supplied for this update.
ENVIRONMENT_BACKGROUNDS = {
    "Dirt Field": "Dirt_01.png",
    "Grass Field": "Grass_04.png",
    "Stone Ground": "Ground_01.png",
}
DIFFICULTIES = {
    "Beginner": {"hits": 1, "spawn_min": 900, "spawn_max": 1600},
    "Intermediate": {"hits": 2, "spawn_min": 650, "spawn_max": 1250},
    "Veteran": {"hits": 3, "spawn_min": 400, "spawn_max": 900},
}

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
        self.character_images = {}
        self.environment_images = {}
        self.zombie_images = {}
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

        self.load_selection_assets()

    def load_selection_assets(self):
        """Load the selectable character, environment, and zombie artwork."""
        for character in CHARACTERS:
            key = character.lower()
            self.character_images[key] = {}
            for pose in ("idle", "walk1", "walk2"):
                filename = f"{key}_{pose}.png"

                # First look directly inside assets/images/.
                # If it is not there, also check assets/images/characters/.
                possible_paths = [
                    os.path.join(IMAGE_DIR, filename),
                    os.path.join(IMAGE_DIR, "characters", filename),
                ]

                image_loaded = False

                for path in possible_paths:
                    if not os.path.isfile(path):
                        continue

                    try:
                        image = pygame.image.load(path).convert_alpha()

                        # Keep the original sprite proportions instead of
                        # forcing every character into a square.
                        original_width, original_height = image.get_size()
                        target_height = 90
                        target_width = max(
                            1,
                            int(original_width * target_height / original_height)
                        )

                        self.character_images[key][pose] = (
                            pygame.transform.smoothscale(
                                image, (target_width, target_height)
                            )
                        )

                        print("Character image loaded:", path)
                        image_loaded = True
                        break

                    except pygame.error as error:
                        print("Character image error:", path, "-", error)

                if not image_loaded:
                    print(
                        "Character image missing:",
                        filename,
                        "- checked assets/images/ and assets/images/characters/"
                    )

        for environment in ENVIRONMENTS:
            key = environment.lower()
            background_filename = ENVIRONMENT_BACKGROUNDS[environment]
            background_path = os.path.join(IMAGE_DIR, background_filename)

            try:
                background = pygame.image.load(background_path).convert()

                # Fill the 900x600 game window without stretching the square
                # source image. The center is cropped to the screen aspect ratio.
                source_width, source_height = background.get_size()
                scale_factor = max(
                    SCREEN_WIDTH / source_width,
                    SCREEN_HEIGHT / source_height
                )
                scaled_size = (
                    int(source_width * scale_factor),
                    int(source_height * scale_factor)
                )
                background = pygame.transform.smoothscale(
                    background, scaled_size
                )

                crop_x = (scaled_size[0] - SCREEN_WIDTH) // 2
                crop_y = (scaled_size[1] - SCREEN_HEIGHT) // 2
                self.environment_images[key] = background.subsurface(
                    (crop_x, crop_y, SCREEN_WIDTH, SCREEN_HEIGHT)
                ).copy()

                print(
                    "Environment background loaded:",
                    environment,
                    "->",
                    background_path
                )

            except (pygame.error, FileNotFoundError) as error:
                print(
                    "Background image could not be loaded:",
                    background_path,
                    "-",
                    error
                )
                self.environment_images[key] = None

            # These new environments use the standard zombie sprites unless
            # matching environment-specific zombie art is added later.
            self.zombie_images[key] = {}

    def play_sound(self, sound_name, muted):
        sound = self.sounds.get(sound_name)
        if sound is not None and not muted:
            sound.play()

    def set_music_muted(self, muted):
        if self.audio_available:
            pygame.mixer.music.set_volume(0 if muted else MUSIC_VOLUME)

    def pause_audio(self):
        if self.audio_available:
            pygame.mixer.pause()
            pygame.mixer.music.pause()

    def resume_audio(self):
        if self.audio_available:
            pygame.mixer.unpause()
            pygame.mixer.music.unpause()

    def stop_all(self):
        if self.audio_available:
            pygame.mixer.stop()

    def stop_music(self):
        if self.audio_available:
            pygame.mixer.music.stop()


# ---------------------------------------------------------
# GAME OBJECTS
# ---------------------------------------------------------

class Player:
    """Stores the player's position, health, movement, and animation."""

    def __init__(self, character="adventurer"):
        self.character = character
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

    def draw(self, screen, images, mouse_x, character_images=None):
        if self.moving:
            pose = "walk1" if self.animation_frame == 0 else "walk2"
        else:
            pose = "idle"

        selected = (character_images or {}).get(self.character, {})
        image = selected.get(pose) or selected.get("idle")
        if image is None:
            key = "player_walk1" if pose == "walk1" else (
                "player_walk2" if pose == "walk2" else "player_idle"
            )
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

    def set_character(self, character):
        """Swap the sprite set without touching position or health."""
        self.character = character
        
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

    def __init__(self, level, hits_to_kill=1):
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
        self.health = hits_to_kill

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

    def draw(self, screen, images, zombie_images=None, environment="city"):
        pose = "walk1" if self.animation_frame == 0 else "walk2"
        selected = (zombie_images or {}).get(environment, {})
        image = selected.get(pose) or selected.get("idle")
        if image is None:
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
    PAUSE_ITEMS = ["Resume", "Character", "Restart", "Main Menu", "Quit"]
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

        self.running = True
        self.muted = False
        self.game_active = False
        self.in_menu = True
        self.game_over_sound_played = False

        self.menu_index = 0
        self.selected_character = 0
        self.selected_environment = 0
        self.selected_difficulty = 0
        self.paused = False
        self.pause_index = 0

        # Clickable rectangles, rebuilt every time a menu is drawn.
        self.menu_rects = []
        self.pause_rects = []
        self.reset_game()

    def reset_game(self):
        character = CHARACTERS[self.selected_character].lower()
        self.player = Player(character)
        self.bullets = []
        self.zombies = []
        self.powerups = []

        self.score = 0
        self.level = 1
        self.zombie_timer = 0
        self.powerup_timer = 0
        self.zombie_spawn_delay = self.random_spawn_delay()

    def random_spawn_delay(self):
        difficulty = list(DIFFICULTIES.values())[self.selected_difficulty]
        return random.randint(difficulty["spawn_min"], difficulty["spawn_max"])
        def start_game(self):
        self.reset_game()
        self.in_menu = False
        self.game_active = True
        self.paused = False
        self.game_over_sound_played = False
        self.assets.stop_all()
        self.assets.stop_music()
        self.assets.play_music(self.muted)
        self.assets.play_sound("ready", self.muted)
        self.assets.play_sound("fight", self.muted)

    def return_to_menu(self):
        self.game_active = False
        self.paused = False
        self.in_menu = True
        self.assets.stop_all()
        self.assets.stop_music()

    def pause_game(self):
        self.paused = True
        self.pause_index = 0
        self.assets.pause_audio()

    def resume_game(self):
        self.paused = False
        self.assets.resume_audio()

    def toggle_mute(self):
        self.muted = not self.muted
        self.assets.set_music_muted(self.muted)
        if self.muted:
            self.assets.stop_all()

    def change_character(self, direction):
        """Cycle the character. In a running game the player keeps its
        position and health; only the sprites change."""
        self.selected_character = (
            self.selected_character + direction
        ) % len(CHARACTERS)
        self.player.set_character(CHARACTERS[self.selected_character].lower())

    def handle_menu_events(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.menu_index = (self.menu_index - 1) % 4
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.menu_index = (self.menu_index + 1) % 4
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                self.change_menu_selection(-1)
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                self.change_menu_selection(1)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                if self.menu_index == 3:
                    self.start_game()
            elif event.key == pygame.K_ESCAPE:
                self.running = False
                    elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for index, rect in enumerate(self.menu_rects):
                if rect.collidepoint(event.pos):
                    self.menu_index = index
                    if index == 3:
                        self.start_game()
                    else:
                        self.change_menu_selection(
                            -1 if event.pos[0] < rect.centerx else 1
                        )
                    break
        def activate_pause_item(self):
        item = self.PAUSE_ITEMS[self.pause_index]
        if item == "Resume":
            self.resume_game()
        elif item == "Restart":
            self.start_game()
        elif item == "Main Menu":
            self.return_to_menu()
        elif item == "Quit":
            self.running = False

    def handle_pause_events(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_p):
                self.resume_game()
            elif event.key in (pygame.K_UP, pygame.K_w):
                self.pause_index = (self.pause_index - 1) % len(self.PAUSE_ITEMS)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.pause_index = (self.pause_index + 1) % len(self.PAUSE_ITEMS)
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                if self.PAUSE_ITEMS[self.pause_index] == "Character":
                    self.change_character(-1)
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                if self.PAUSE_ITEMS[self.pause_index] == "Character":
                    self.change_character(1)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                if self.PAUSE_ITEMS[self.pause_index] == "Character":
                    self.change_character(1)
                else:
                    self.activate_pause_item()
            elif event.key == pygame.K_m:
                self.toggle_mute()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for index, rect in enumerate(self.pause_rects):
                if rect.collidepoint(event.pos):
                    self.pause_index = index
                    if self.PAUSE_ITEMS[index] == "Character":
                        self.change_character(
                            -1 if event.pos[0] < rect.centerx else 1
                        )
                    else:
                        self.activate_pause_item()
                    break

    def change_menu_selection(self, direction):
        if self.menu_index == 0:
            self.selected_character = (
                self.selected_character + direction
            ) % len(CHARACTERS)
        elif self.menu_index == 1:
            self.selected_environment = (
                self.selected_environment + direction
            ) % len(ENVIRONMENTS)
        elif self.menu_index == 2:
            self.selected_difficulty = (
                self.selected_difficulty + direction
            ) % len(DIFFICULTIES)

        def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                continue

            if self.in_menu:
                self.handle_menu_events(event)
                continue

            if self.paused:
                self.handle_pause_events(event)
                continue

            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_p):
                    if self.game_active:
                        self.pause_game()
                    elif event.key == pygame.K_ESCAPE:
                        self.return_to_menu()
                elif event.key == pygame.K_m:
                    self.toggle_mute()
                elif not self.game_active and event.key == pygame.K_r:
                    self.start_game()
                elif not self.game_active and event.key == pygame.K_q:
                    self.running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and self.game_active:
                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    bullet = self.player.shoot(mouse_x, mouse_y)
                    if bullet is not None:
                        self.bullets.append(bullet)
                        self.assets.play_sound("shoot", self.muted)

            elif event.type == pygame.WINDOWFOCUSLOST:
                # Auto-pause if the player clicks away from the window.
                if self.game_active:
                    self.pause_game()
    def update(self, dt):
        self.player.move(dt)

        self.zombie_timer += dt
        if self.zombie_timer >= self.zombie_spawn_delay:
            difficulty = list(DIFFICULTIES.values())[self.selected_difficulty]
            self.zombies.append(
                Zombie(self.level, difficulty["hits"])
            )
            self.zombie_timer = 0
            # A new random interval is selected after every spawn.
            self.zombie_spawn_delay = self.random_spawn_delay()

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
                    zombie.health -= 1
                    self.assets.play_sound("zombie_hit", self.muted)
                    if zombie.health <= 0:
                        if zombie in self.zombies:
                            self.zombies.remove(zombie)
                        self.score += 1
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
        environment = ENVIRONMENTS[self.selected_environment].lower()
        background = self.assets.environment_images.get(environment)

        if background is not None:
            self.screen.blit(background, (0, 0))
        else:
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
            "WASD: Move | Mouse: Shoot | ESC/P: Pause | M: Mute",
            True, (230, 230, 230)
        )
        self.screen.blit(controls, (20, SCREEN_HEIGHT - 30))

        status = "Sound: OFF (M)" if self.muted else "Sound: ON (M)"
        status_surface = small_font.render(status, True, (255, 230, 120))
        self.screen.blit(status_surface, (SCREEN_WIDTH - 140, 45))

    def draw_game(self):
        self.draw_background()
        mouse_x, _ = pygame.mouse.get_pos()

        self.player.draw(
            self.screen, self.assets.images, mouse_x,
            self.assets.character_images
        )

        for bullet in self.bullets:
            bullet.draw(self.screen)

        environment = ENVIRONMENTS[self.selected_environment].lower()
        for zombie in self.zombies:
            zombie.draw(
                self.screen, self.assets.images,
                self.assets.zombie_images, environment
            )

        for powerup in self.powerups:
            powerup.draw(self.screen)

        self.draw_hud()

    def draw_menu(self):
        environment = ENVIRONMENTS[self.selected_environment].lower()
        background = self.assets.environment_images.get(environment)
        if background is not None:
            self.screen.blit(background, (0, 0))
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 175))
            self.screen.blit(overlay, (0, 0))
        else:
            self.screen.fill((18, 25, 24))

        title_font = pygame.font.Font(None, 76)
        heading_font = pygame.font.Font(None, 38)
        option_font = pygame.font.Font(None, 32)
        hint_font = pygame.font.Font(None, 24)

        title = title_font.render("ZOMBIE APOCALYPSE", True, (225, 65, 55))
        self.screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 95)))

        options = [
            ("CHARACTER", CHARACTERS[self.selected_character]),
            ("ENVIRONMENT", ENVIRONMENTS[self.selected_environment]),
            ("DIFFICULTY", list(DIFFICULTIES.keys())[self.selected_difficulty]),
            ("START GAME", ""),
        ]

        self.menu_rects = []
        for index, (label, value) in enumerate(options):
            y = 205 + index * 72
            selected = index == self.menu_index
            color = (255, 220, 100) if selected else (235, 235, 235)
            prefix = "> " if selected else "  "
            text = f"{prefix}{label}:  {value}" if value else f"{prefix}{label}"
            surface = option_font.render(text, True, color)
            rect = surface.get_rect(center=(SCREEN_WIDTH // 2, y))
            self.screen.blit(surface, rect)

            # A wider click area than the text itself.
            self.menu_rects.append(
                pygame.Rect(SCREEN_WIDTH // 2 - 260, y - 25, 520, 50)
            )

        character_key = CHARACTERS[self.selected_character].lower()
        preview = self.assets.character_images.get(character_key, {}).get("idle")
        if preview is not None:
            self.screen.blit(preview, preview.get_rect(center=(SCREEN_WIDTH // 2, 500)))

        zombie_preview = self.assets.zombie_images.get(environment, {}).get("idle")
        if zombie_preview is not None:
            self.screen.blit(
                zombie_preview,
                zombie_preview.get_rect(center=(SCREEN_WIDTH // 2 + 115, 500))
            )

            instructions = hint_font.render(
            "UP/DOWN: Choose    LEFT/RIGHT: Change    ENTER: Start    ESC: Quit",
            True, (230, 230, 230)
        )
        self.screen.blit(
            instructions, instructions.get_rect(center=(SCREEN_WIDTH // 2, 575))
        )

    def draw_game_over(self):
        self.screen.fill((20, 20, 20))
        font = pygame.font.Font(None, 64)
        small_font = pygame.font.Font(None, 34)

        title = font.render("GAME OVER", True, (255, 65, 65))
        final_score = small_font.render(
            "Final Score: " + str(self.score), True, (255, 255, 255)
        )
        instructions = small_font.render(
            "R: Restart | ESC: Menu | Q: Quit", True, (255, 255, 255)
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

            if self.in_menu:
                self.draw_menu()
            elif self.game_active:
                self.update(dt)
                self.draw_game()
            else:
                self.draw_game_over()
                if not self.game_over_sound_played:
                    self.assets.play_sound("game_over", self.muted)
                    self.game_over_sound_played = True

            pygame.display.flip()

        self.assets.stop_music()
        pygame.quit()
        
    def draw_pause_menu(self):
        # Dim the frozen game underneath.
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        self.screen.blit(overlay, (0, 0))

        title_font = pygame.font.Font(None, 80)
        option_font = pygame.font.Font(None, 38)
        hint_font = pygame.font.Font(None, 24)

        title = title_font.render("PAUSED", True, (255, 220, 100))
        self.screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 120)))

        self.pause_rects = []
        for index, item in enumerate(self.PAUSE_ITEMS):
            y = 215 + index * 58
            selected = index == self.pause_index
            color = (255, 220, 100) if selected else (235, 235, 235)
            prefix = "> " if selected else "  "

            if item == "Character":
                name = CHARACTERS[self.selected_character]
                text = f"{prefix}< {name} >"
            else:
                text = f"{prefix}{item}"

            surface = option_font.render(text, True, color)
            self.screen.blit(
                surface, surface.get_rect(center=(SCREEN_WIDTH // 2, y))
            )
            self.pause_rects.append(
                pygame.Rect(SCREEN_WIDTH // 2 - 200, y - 25, 400, 50)
            )

        # Live preview of the chosen character.
        key = CHARACTERS[self.selected_character].lower()
        preview = self.assets.character_images.get(key, {}).get("idle")
        if preview is not None:
            self.screen.blit(
                preview, preview.get_rect(center=(SCREEN_WIDTH // 2 + 230, 270))
            )

        hint = hint_font.render(
            "UP/DOWN: Choose    LEFT/RIGHT: Change character    ENTER: Select    ESC/P: Resume",
            True, (230, 230, 230)
        )
        self.screen.blit(
            hint, hint.get_rect(center=(SCREEN_WIDTH // 2, 565))
        )

# ---------------------------------------------------------
# START THE GAME
# ---------------------------------------------------------

if __name__ == "__main__":
    game = Game()
    game.run()
