import pygame
import random
from enemy_bullet import EnemyBullet
import settings

class Enemy(pygame.sprite.Sprite):
    def __init__(self, enemy_type, bounds=None):
        super().__init__()
        self.enemy_type = enemy_type
        self.bounds = bounds

        # Dicionario dos caminhos das pixel arts
        self.image_paths = {
            "bug": "src/assets/img/bug.png",
            "drone_sintaxe": "src/assets/img/drone_sintaxe.png", 
            "AND_corrompido": "src/assets/img/AND_corrompido.png",
            "NOT_corrompido": "src/assets/img/NOT_corrompido.png",
            "OR_corrompido": "src/assets/img/OR_corrompido.png"
        }
        # Tipo de projetil do inimigo
        bullet_map = {
            "drone_sintaxe": "green_orb",
            "AND_corrompido": "blue_orb",
            "NOT_corrompido": "blue_orb",
            "OR_corrompido": "red_orb"
        }
        
        self.bullet_type = bullet_map.get(self.enemy_type, "red_orb")

        self.load_image_dynamic()
        self.rect = self.image.get_rect()

        left_b, right_b = self._get_x_limits(bounds)
        self.rect.x = random.randint(left_b, max(left_b + 1, right_b - self.rect.width))
        self.rect.y = random.randint(-150, -40)

        self.mask = pygame.mask.from_surface(self.image)
        self.speed_y = 2

        # Efeito de impacto
        self.is_flashing = False 
        self.flash_timer = 0
        self.flash_duration = 10

        # Disparo do inimigo
        self.can_shoot = False
        self.shoot_timer = 0
        self.shoot_interval = 0

        if enemy_type == "bug":
            self.speed_y = random.randint(4, 6)
            self.max_health = 150
            self.can_shoot = False 
        elif enemy_type == "drone_sintaxe":
            self.speed_y = random.randint(3, 5)
            self.max_health = 200
            self.can_shoot = True
            self.shoot_interval = 120
            self.shoot_timer = random.randint(0, 60)
        elif enemy_type == "OR_corrompido":
            self.speed_y = 3
            self.max_health = 450
            self.can_shoot = True
            self.shoot_interval = 120
            self.shoot_timer = random.randint(0, 30)
        else:
            self.max_health = 250
            self.speed_y = random.randint(2, 4)
            self.can_shoot = True
            self.shoot_interval = 90 
            self.shoot_timer = random.randint(0, 30)
        
        self.health = self.max_health

    def _get_x_limits(self, bounds=None):
        active_bounds = bounds or self.bounds
        if active_bounds and len(active_bounds) >= 2:
            return active_bounds[0] + 8, active_bounds[1] - 8
        return 50, settings.WIDTH - 50

    def load_image_dynamic(self):
        enemy_size = max(50, int(settings.WIDTH * 0.05))
        path = self.image_paths.get(self.enemy_type, "")

        try:
            self.original_image = pygame.image.load(path).convert_alpha()
            self.original_image = pygame.transform.scale(self.original_image, (enemy_size, enemy_size))
            self.image = self.original_image
        except (pygame.error, FileNotFoundError):
            self.original_image = pygame.Surface((enemy_size, enemy_size))
            self.original_image.fill(settings.RED)
            self.image = self.original_image

    def reset_state(self, bounds=None):
        if bounds:
            self.bounds = bounds
        left_b, right_b = self._get_x_limits(bounds)

        self.rect.y = random.randint(-100, -40)
        self.rect.x = random.randint(left_b, max(left_b + 1, right_b - self.rect.width))
        self.health = self.max_health
        
        if hasattr(self, 'is_flashing'):
            self.is_flashing = False
            self.image = self.original_image

    def resize(self, bounds=None):
        if bounds:
            self.bounds = bounds
        self.load_image_dynamic()
        self.mask = pygame.mask.from_surface(self.image)

    def draw_health_bar(self, surface):
        if self.health < self.max_health:
            bar_width = self.rect.width     
            bar_height = 5 
            fill = (self.health / self.max_health) * bar_width 

            bar_x = self.rect.x
            bar_y = self.rect.top - 8 

            outline_rect = pygame.Rect(bar_x, bar_y, bar_width, bar_height)
            fill_rect = pygame.Rect(bar_x, bar_y, fill, bar_height)
        
            pygame.draw.rect(surface, (255, 0, 0), outline_rect)
            pygame.draw.rect(surface, (0, 255, 0), fill_rect)

    def hit(self):
        if not self.is_flashing:
            self.is_flashing = True
            self.flash_timer = 0

            self.flash_image = self.original_image.copy()
            self.flash_image.fill((100, 100, 100), special_flags=pygame.BLEND_RGBA_MULT)
            self.image = self.flash_image

    def update(self, enemy_group, enemy_bullet_group, bounds=None):
        if bounds:
            self.bounds = bounds
        left_b, right_b = self._get_x_limits(bounds)

        self.rect.y += int(self.speed_y * settings.TIME_SCALE)

        # Flash de impacto
        if self.is_flashing: 
            self.flash_timer += 1
            if self.flash_timer > self.flash_duration:
                self.is_flashing = False
                self.image = self.original_image

        # Disparo do inimigo 
        if self.can_shoot: 
            self.shoot_timer += 1
            if self.shoot_timer >= self.shoot_interval: 
                self.shoot_timer = 0
                bullet = EnemyBullet(self.rect.centerx, self.rect.bottom, bullet_type=self.bullet_type)
                enemy_bullet_group.add(bullet)

        # Evitar colisao entre inimigos 
        for other in enemy_group: 
            if other != self:
                if self.rect.colliderect(other.rect):
                    is_boss = (other.__class__.__name__ == "Boss")
                    push_speed = 6 if is_boss else 3

                    if self.rect.centerx < other.rect.centerx:
                        self.rect.x -= push_speed
                    else:
                        self.rect.x += push_speed

                    if is_boss and self.rect.top < other.rect.bottom:
                        self.rect.y += 2

        # Impede que a repulsao jogue o inimigo para fora da pista central
        if self.rect.left < left_b:
            self.rect.left = left_b
        elif self.rect.right > right_b:
            self.rect.right = right_b

        if self.rect.top > settings.HEIGHT:
            self.reset_state(bounds)