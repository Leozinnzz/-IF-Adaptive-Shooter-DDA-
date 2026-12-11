import pygame
import random
import math
from enemy_bullet import EnemyBullet
import settings

class Enemy(pygame.sprite.Sprite):
    def __init__(self, enemy_type, bounds=None, move_pattern=None):
        super().__init__()
        self.enemy_type = enemy_type
        self.bounds = bounds
        self.in_squad = False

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
            self.speed_y = random.uniform(2.5, 3.5)
            self.max_health = 150
            self.can_shoot = False 

        elif enemy_type == "drone_sintaxe":
            self.speed_y = random.uniform(2.0, 2.8)
            self.max_health = 200
            self.can_shoot = True
            self.shoot_interval = 140
            self.shoot_timer = random.randint(0, 80)

        elif enemy_type == "OR_corrompido":
            self.speed_y = 2.0
            self.max_health = 450
            self.can_shoot = True
            self.shoot_interval = 150
            self.shoot_timer = random.randint(0, 60)

        else:
            self.max_health = 250
            self.speed_y = random.uniform(2.0, 2.8)
            self.can_shoot = True
            self.shoot_interval = 130 
            self.shoot_timer = random.randint(0, 60)
        
        self.health = self.max_health

        # --- OS 6 PADRÕES BÁSICOS DE MOVIMENTAÇÃO ---
        self.movement_strategies = {
            "linear": self.move_linear,
            "diagonal": self.move_diagonal,
            "zigzag": self.move_zigzag,
            "sine_wave": self.move_sine_wave,
            "horizontal": self.move_horizontal,
            "circular": self.move_circular,
        }

        # Escolha qual padrão cada inimigo usa por padrão
        default_patterns = {
            "bug": "linear",
            "drone_sintaxe": "sine_wave",
            "AND_corrompido": "zigzag",
            "NOT_corrompido": "diagonal",
            "OR_corrompido": "circular",
        }
        self.move_pattern = move_pattern or default_patterns.get(self.enemy_type, "linear")

        # Variáveis de controle de posição
        self.base_x = float(self.rect.x)
        self.pos_y = float(self.rect.y)
        self.angle = random.uniform(0, math.pi * 2)
        self.dir_x = random.choice([-1, 1])
        self.speed_x = 1.8

        # Controle específico para Horizontal e Circular
        self.patrol_y = random.randint(int(settings.HEIGHT * 0.16), int(settings.HEIGHT * 0.34))
        self.patrol_timer = 0
        self.orbit_triggered = False
        self.orbit_angle = -math.pi / 2
        self.orbit_center = (0.0, 0.0)

    def set_movement_pattern(self, pattern_name):
        if pattern_name in self.movement_strategies:
            self.move_pattern = pattern_name
            self.base_x = float(self.rect.x)
            self.pos_y = float(self.rect.y)
            self.orbit_triggered = False
            self.patrol_timer = 0

    def configure_squad_member(self, x, y, pattern_name="linear", speed_y=None, sync_angle=0.0, sync_dir=1):
        """Posiciona e sincroniza o inimigo como membro de uma formação."""
        self.in_squad = True
        self.rect.x = int(x)
        self.rect.y = int(y)
        self.base_x = float(x)
        self.pos_y = float(y)
        if speed_y is not None:
            self.speed_y = speed_y
        self.move_pattern = pattern_name
        self.angle = sync_angle
        self.dir_x = sync_dir
        self.orbit_triggered = False
        self.patrol_timer = 0

    # --- FUNÇÕES DOS 6 PADRÕES BÁSICOS ---

    def move_linear(self, left_b, right_b):
        """1. Linear: movimento em linha reta."""
        self.pos_y += self.speed_y * settings.TIME_SCALE
        self.rect.y = int(self.pos_y)

    def move_diagonal(self, left_b, right_b):
        """2. Diagonal: deslocamento inclinado constante."""
        self.pos_y += self.speed_y * settings.TIME_SCALE
        self.base_x += self.dir_x * (self.speed_x * 0.65) * settings.TIME_SCALE

        if self.base_x <= left_b:
            self.base_x = float(left_b)
            self.dir_x = 1
        elif self.base_x + self.rect.width >= right_b:
            self.base_x = float(right_b - self.rect.width)
            self.dir_x = -1

        self.rect.x = int(self.base_x)
        self.rect.y = int(self.pos_y)

    def move_zigzag(self, left_b, right_b):
        """3. ZigZag: alterna direções bruscamente enquanto desce."""
        self.pos_y += self.speed_y * settings.TIME_SCALE
        self.base_x += self.dir_x * (self.speed_x * 1.45) * settings.TIME_SCALE

        if self.base_x <= left_b:
            self.base_x = float(left_b)
            self.dir_x = 1
        elif self.base_x + self.rect.width >= right_b:
            self.base_x = float(right_b - self.rect.width)
            self.dir_x = -1

        self.rect.x = int(self.base_x)
        self.rect.y = int(self.pos_y)

    def move_sine_wave(self, left_b, right_b):
        """4. Sine Wave: movimento senoidal suave."""
        self.pos_y += self.speed_y * settings.TIME_SCALE
        self.angle += 0.04 * settings.TIME_SCALE
        amplitude = min(55, (right_b - left_b) * 0.12)

        self.rect.x = int(self.base_x + math.sin(self.angle) * amplitude)
        self.rect.y = int(self.pos_y)

    def move_horizontal(self, left_b, right_b):
        """5. Horizontal: desce até uma altura e atravessa lateralmente a tela."""
        if self.pos_y < self.patrol_y:
            self.pos_y += self.speed_y * settings.TIME_SCALE
        elif self.patrol_timer < 260:
            self.patrol_timer += 1 * settings.TIME_SCALE
            self.base_x += self.dir_x * (self.speed_x * 1.15) * settings.TIME_SCALE

            if self.base_x <= left_b:
                self.base_x = float(left_b)
                self.dir_x = 1
            elif self.base_x + self.rect.width >= right_b:
                self.base_x = float(right_b - self.rect.width)
                self.dir_x = -1
        else:
            # Depois de patrulhar lateralmente, continua descendo para liberar a wave
            self.pos_y += self.speed_y * settings.TIME_SCALE

        self.rect.x = int(self.base_x)
        self.rect.y = int(self.pos_y)

    def move_circular(self, left_b, right_b):
        """6. Circular: entra em tangente, completa uma órbita circular perfeita de 360° e segue descendo."""
        trigger_y = settings.HEIGHT * 0.25
        radius = min(52, (right_b - left_b) * 0.11)

        if not self.orbit_triggered and self.pos_y >= trigger_y:
            self.orbit_triggered = True
            # Escolhe o lado com mais espaço livre na pista para o círculo nunca bater na parede
            mid_lane = (left_b + right_b) / 2
            if self.base_x + self.rect.width / 2 <= mid_lane:
                # Centro à direita: entra pelo lado esquerdo (ângulo pi) e gira sentido anti-horário
                self.orbit_center = (self.base_x + radius, self.pos_y)
                self.orbit_angle = math.pi
                self.orbit_dir = -1
            else:
                # Centro à esquerda: entra pelo lado direito (ângulo 0) e gira sentido horário
                self.orbit_center = (self.base_x - radius, self.pos_y)
                self.orbit_angle = 0.0
                self.orbit_dir = 1
            self.orbit_progress = 0.0

        if self.orbit_triggered and self.orbit_progress < (2 * math.pi):
            step = 0.045 * settings.TIME_SCALE
            if self.orbit_progress + step >= (2 * math.pi):
                step = (2 * math.pi) - self.orbit_progress

            self.orbit_progress += step
            self.orbit_angle += step * self.orbit_dir

            self.base_x = self.orbit_center[0] + math.cos(self.orbit_angle) * radius
            self.pos_y = self.orbit_center[1] + math.sin(self.orbit_angle) * radius
            self.rect.x = int(round(self.base_x))
            self.rect.y = int(round(self.pos_y))
        else:
            self.pos_y += self.speed_y * settings.TIME_SCALE
            self.rect.y = int(round(self.pos_y))

    # -------------------------------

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
        self.base_x = float(self.rect.x)
        self.pos_y = float(self.rect.y)
        self.orbit_triggered = False
        self.patrol_timer = 0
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

    def update(self, enemy_group, enemy_bullet_group, bounds=None, player_pos=None):
        if bounds:
            self.bounds = bounds
        left_b, right_b = self._get_x_limits(bounds)

        # Executa o padrão de movimentação configurado
        move_fn = self.movement_strategies.get(self.move_pattern, self.move_linear)
        move_fn(left_b, right_b)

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

        # Evita sobreposição apenas com o Boss (sem empurrar colegas de formação)
        for other in enemy_group: 
            if other != self and other.__class__.__name__ == "Boss":
                if self.rect.colliderect(other.rect):
                    if self.rect.centerx < other.rect.centerx:
                        self.base_x -= 4
                    else:
                        self.base_x += 4

                    if self.rect.top < other.rect.bottom:
                        self.pos_y += 2

                    self.rect.x = int(self.base_x)
                    self.rect.y = int(self.pos_y)

        # Trava nas bordas verdes da pista sem "arrastar" ou deformar
        if self.rect.left < left_b:
            self.rect.left = left_b
            self.base_x = float(self.rect.x)
        elif self.rect.right > right_b:
            self.rect.right = right_b
            self.base_x = float(self.rect.x)

        if self.rect.top > settings.HEIGHT:
            if self.in_squad:
                self.kill()
            else:
                self.reset_state(bounds)