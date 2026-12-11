import pygame
import settings
from bullet import Bullet

PLAYER_CONFIGS = {
    "IF-01 ALPHA": {
        "image_path": "src/assets/img/IF-01 Alpha.png",
        "size_scale": (0.06, 0.14),
        "fallback_color": (0, 255, 0),
        "speed": 6
    },
    "DP-02 DELTA": {
        "image_path": "src/assets/img/DP-02 Delta.png", 
        "size_scale": (0.075, 0.14),
        "fallback_color": (0, 100, 255),
        "speed": 8
    }
}

class Player(pygame.sprite.Sprite):
    def __init__(self, ship_type="IF-01 ALPHA"):
        super().__init__()
        self.ship_type = ship_type.upper()
        self.config = PLAYER_CONFIGS.get(self.ship_type, PLAYER_CONFIGS["IF-01 ALPHA"])

        self.invulnerable = False 
        self.invulnerable_timer = 0
        self.invulnerable_duraction = 60 

        self.shield_duration = 500
        self.slowmo_timer = 0

        self.is_flashing = False 
        self.flash_timer = 0

        self.load_image_dynamic()

        self.rect = self.image.get_rect()
        self.rect.centerx = settings.WIDTH // 2
        self.rect.bottom = settings.HEIGHT - int(settings.HEIGHT * 0.05)

        self.mask = pygame.mask.from_surface(self.image)

        self.speed = self.config.get("speed", 6)
        self.base_speed = self.speed
        self.speed_boost_timer = 0
        self.speed_boost_duration = 600 

    def hit(self):
        if not self.invulnerable: 
            self.invulnerable = True 
            self.invulnerable_timer = 0
            self.is_flashing = True
            self.flash_timer = 0
            return True
        return False 

    def load_image_dynamic(self):
        player_width = max(42, int(settings.WIDTH * self.config["size_scale"][0]))
        player_height = max(42, int(settings.HEIGHT * self.config["size_scale"][1]))
        path = self.config.get("image_path") 
        fallback_color = self.config.get("fallback_color", settings.WHITE) 

        try: 
            self.image = pygame.image.load(path).convert_alpha()
            self.image = pygame.transform.scale(self.image, (player_width, player_height))
        except (pygame.error if hasattr(pygame, "error") else pygame.error, FileNotFoundError):
            self.image = pygame.Surface((player_width, player_height))
            self.image.fill(fallback_color)

    def resize(self, bounds=None):
        if bounds and len(bounds) == 4:
            left_b, right_b, top_b, bottom_b = bounds
        else:
            left_b, right_b, top_b, bottom_b = 0, settings.WIDTH, 0, settings.HEIGHT

        centerx = self.rect.centerx
        bottom = self.rect.bottom

        self.load_image_dynamic()
        self.rect = self.image.get_rect()

        self.rect.centerx = centerx
        self.rect.bottom = bottom
        self.rect.clamp_ip(pygame.Rect(left_b, top_b, right_b - left_b, bottom_b - top_b))
        self.mask = pygame.mask.from_surface(self.image)

    def apply_speed_boost(self, multiplier=1.5): 
        self.speed = int(self.base_speed * multiplier)
        self.speed_boost_timer = self.speed_boost_duration

    def activate_shield(self):
        self.invulnerable = True
        self.invulnerable_timer = 0
        self.is_flashing = True
        self.flash_timer = 0
        self.invulnerable_duraction = self.shield_duration

    def update(self, keys, audio, bounds=None):
        if bounds and len(bounds) == 4:
            left_b, right_b, top_b, bottom_b = bounds
        else:
            left_b, right_b, top_b, bottom_b = 0, settings.WIDTH, 0, settings.HEIGHT

        if self.speed_boost_timer > 0:
            self.speed_boost_timer -= 1
            if self.speed_boost_timer == 0:
                self.speed = self.base_speed

        if (keys[pygame.K_LEFT] or keys[pygame.K_a]) and self.rect.left > left_b:
            self.rect.x -= self.speed
        if (keys[pygame.K_RIGHT] or keys[pygame.K_d]) and self.rect.right < right_b:
            self.rect.x += self.speed
        if (keys[pygame.K_UP] or keys[pygame.K_w]) and self.rect.top > top_b:
            self.rect.y -= self.speed
        if (keys[pygame.K_DOWN] or keys[pygame.K_s]) and self.rect.bottom < bottom_b:
            self.rect.y += self.speed

        self.rect.clamp_ip(pygame.Rect(left_b, top_b, right_b - left_b, bottom_b - top_b))

        if self.invulnerable:
            self.invulnerable_timer += 1
            self.flash_timer += 1

            if self.flash_timer % 10 < 5:
                self.image.set_alpha(50)  
            else:
                self.image.set_alpha(255)

            if self.invulnerable_timer >= self.invulnerable_duraction: 
                self.invulnerable = False
                self.is_flashing = False 
                self.image.set_alpha(255)
                self.invulnerable_duraction = 60

        if self.slowmo_timer > 0: 
            self.slowmo_timer -= 1
            if self.slowmo_timer <= 0: 
                settings.TIME_SCALE = 1.0 
                audio.stop_slowmo()

    def shoot(self): 
        return Bullet(self.rect.centerx, self.rect.top)