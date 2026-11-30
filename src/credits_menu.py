import pygame
import settings

class CreditsMenu:
    def __init__(self, background_frames=None):
        self.background_frames = background_frames or []
        self.current_frame = 0.0
        self.anim_speed = 0.25

        self.font_title = pygame.font.SysFont("arial", 50, bold=True)
        self.font_role = pygame.font.SysFont("arial", 20, bold=True)
        self.font_name = pygame.font.SysFont("arial", 26, bold=True)
        self.font_button = pygame.font.SysFont("arial", 28, bold=True)

        self.entries = [
            ("DESENVOLVIMENTO & GAME DESIGN", "Leonardo Magalhães Melo"),
            ("ORIENTAÇÃO ACADÊMICA", "Profa. Joselice Ferreira Lima"),
            ("LABORATÓRIO & INSTITUIÇÃO", "Laboratório Display — IFNMG Campus Januária"),
            ("PROJETO DE PESQUISA", "IMPLEMENTAÇÂO DE UM ALGORITIMO DINAMICO PARA O ENGAJAMENTO EM JOGOS DIGITAIS")
        ]

    def handle_input(self, event, audio=None):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
                if audio:
                    audio.play_menu_move()
                return "MENU"
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            btn_rect = pygame.Rect(0, 0, 320, 56)
            btn_rect.center = (settings.WIDTH // 2, int(settings.HEIGHT * 0.85))
            if btn_rect.collidepoint(event.pos):
                if audio:
                    audio.play_menu_move()
                return "MENU"
        return None

    def draw(self, screen):
        if self.background_frames:
            self.current_frame = (self.current_frame + self.anim_speed) % len(self.background_frames)
            frame = self.background_frames[int(self.current_frame)]
            if frame.get_size() != (settings.WIDTH, settings.HEIGHT):
                frame = pygame.transform.scale(frame, (settings.WIDTH, settings.HEIGHT))
            screen.blit(frame, (0, 0))
        else:
            screen.fill((10, 12, 20))

        overlay = pygame.Surface((settings.WIDTH, settings.HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 185))
        screen.blit(overlay, (0, 0))

        center_x = settings.WIDTH // 2
        title_y = int(settings.HEIGHT * 0.13)

        title_surf = self.font_title.render("CRÉDITOS", True, (168, 255, 0))
        shadow_surf = self.font_title.render("CRÉDITOS", True, (0, 0, 0))
        for dx, dy in [(-2, -2), (2, -2), (-2, 2), (2, 2), (4, 4)]:
            screen.blit(shadow_surf, shadow_surf.get_rect(center=(center_x + dx, title_y + dy)))
        screen.blit(title_surf, title_surf.get_rect(center=(center_x, title_y)))

        start_y = int(settings.HEIGHT * 0.27)
        spacing = int(settings.HEIGHT * 0.125)

        for i, (role, person) in enumerate(self.entries):
            y = start_y + i * spacing
            role_surf = self.font_role.render(role, True, (0, 255, 255))
            person_surf = self.font_name.render(person, True, (255, 255, 255))
            screen.blit(role_surf, role_surf.get_rect(center=(center_x, y)))
            screen.blit(person_surf, person_surf.get_rect(center=(center_x, y + 28)))

        btn_rect = pygame.Rect(0, 0, 320, 56)
        btn_rect.center = (center_x, int(settings.HEIGHT * 0.85))
        pygame.draw.rect(screen, (168, 255, 0), btn_rect, border_radius=15)
        pygame.draw.rect(screen, (100, 180, 0), btn_rect, width=3, border_radius=15)

        btn_text = self.font_button.render("VOLTAR", True, (0, 0, 0))
        screen.blit(btn_text, btn_text.get_rect(center=btn_rect.center))