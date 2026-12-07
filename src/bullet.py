import pygame 
import settings
"""
PARA ADICIONAR FUTURAMENTE... personalização do projétil
BULLET_CONFIGS = {
    "bullet_blue": {
        "image_path": "src/assets/img/orbs/bullet_blue.png",
        "size": (35, 35),
        "fallback_color": (255, 0, 0)      
    },
    "bullet_if": {
        "image_path": "src/assets/img/orbs/bullet_if.png",
        "size": (35, 35),
        "fallback_color": (0, 0, 255)      
    },
    "bullet_purple": {
        "image_path": "src/assets/img/orbs/bullet_purple.png",
        "size": (35, 35),
        "fallback_color": (0, 255, 0)     
    }
}
"""

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        
        # Carrega a imagem única do tiro e redimensiona
        bullet = pygame.image.load("src/assets/img/shoots/bullet_blue.png").convert_alpha()
        self.image = pygame.transform.scale(bullet, (28, 28))

        #redimensiona a imagem e centraliza ela
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y

        # Hitbox pixel perfect
        self.mask = pygame.mask.from_surface(self.image)

        self.speed_y = -18  

    def update(self):
        # Movimento vertical ativo
        self.rect.y += self.speed_y

        # remove o tiro se ele sair da tela 
        if self.rect.bottom < 0:
            self.kill()