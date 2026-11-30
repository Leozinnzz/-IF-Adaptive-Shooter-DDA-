import pygame
import settings

class RankingMenu:
    def __init__(self, score_manager, background_frames=None):
        self.score_manager = score_manager
        self.background_frames = background_frames or []
        self.current_frame = 0.0
        self.anim_speed = 0.25
        self.selected_index = 0

        self.font_title = pygame.font.SysFont("arial", 50, bold=True)
        self.font_row = pygame.font.SysFont("arial", 26, bold=True)
        self.font_button = pygame.font.SysFont("arial", 28, bold=True)
        self.font_empty = pygame.font.SysFont("arial", 24, bold=True)

    def reset_selection(self):
        self.selected_index = 0

    def handle_input(self, event, audio=None):
        scores = self.score_manager.scores
        total_items = len(scores) + 1
        center_x = settings.WIDTH // 2

        if event.type == pygame.MOUSEMOTION:
            row_width = int(settings.WIDTH * 0.48)
            row_height = int(settings.HEIGHT * 0.072)
            start_y = int(settings.HEIGHT * 0.28)
            spacing = int(settings.HEIGHT * 0.09)

            for i in range(len(scores)):
                row_rect = pygame.Rect(0, 0, row_width, row_height)
                row_rect.center = (center_x, start_y + (i * spacing))
                if row_rect.collidepoint(event.pos):
                    if self.selected_index != i:
                        self.selected_index = i
                        if audio:
                            audio.play_menu_move()
                    return None

            btn_rect = pygame.Rect(0, 0, 320, 56)
            btn_rect.center = (center_x, int(settings.HEIGHT * 0.84))
            if btn_rect.collidepoint(event.pos):
                if self.selected_index != len(scores):
                    self.selected_index = len(scores)
                    if audio:
                        audio.play_menu_move()

        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                if audio:
                    audio.play_menu_move()
                self.selected_index = (self.selected_index - 1) % total_items
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                if audio:
                    audio.play_menu_move()
                self.selected_index = (self.selected_index + 1) % total_items
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
                if audio:
                    audio.play_menu_move()
                return "MENU"

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            btn_rect = pygame.Rect(0, 0, 320, 56)
            btn_rect.center = (center_x, int(settings.HEIGHT * 0.84))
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
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))

        center_x = settings.WIDTH // 2
        title_y = int(settings.HEIGHT * 0.14)

        title_surf = self.font_title.render("RANKING - TOP 5", True, (168, 255, 0))
        shadow_surf = self.font_title.render("RANKING - TOP 5", True, (0, 0, 0))

        for dx, dy in [(-2, -2), (2, -2), (-2, 2), (2, 2), (4, 4)]:
            screen.blit(shadow_surf, shadow_surf.get_rect(center=(center_x + dx, title_y + dy)))
        screen.blit(title_surf, title_surf.get_rect(center=(center_x, title_y)))

        scores = self.score_manager.scores
        row_width = int(settings.WIDTH * 0.48)
        row_height = int(settings.HEIGHT * 0.072)
        start_y = int(settings.HEIGHT * 0.28)
        spacing = int(settings.HEIGHT * 0.09)

        if not scores:
            empty_surf = self.font_empty.render("NENHUM RECORDE REGISTRADO AINDA", True, (180, 200, 210))
            screen.blit(empty_surf, empty_surf.get_rect(center=(center_x, int(settings.HEIGHT * 0.45))))
        else:
            for i, entry in enumerate(scores):
                row_y = start_y + (i * spacing)
                row_rect = pygame.Rect(0, 0, row_width, row_height)
                row_rect.center = (center_x, row_y)

                is_selected = (i == self.selected_index)

                if is_selected:
                    bg_color = (24, 48, 14)
                    border_color = (168, 255, 0)
                    border_w = 4
                elif i == 0:
                    bg_color = (20, 35, 10)
                    border_color = (168, 255, 0)
                    border_w = 3
                else:
                    bg_color = (10, 14, 18)
                    border_color = (0, 255, 255)
                    border_w = 3

                pygame.draw.rect(screen, bg_color, row_rect, border_radius=14)
                pygame.draw.rect(screen, border_color, row_rect, width=border_w, border_radius=14)

                pos_text = self.font_row.render(f"#{i + 1}  {entry['name']}", True, (255, 255, 255))
                info_text = self.font_row.render(f"{entry['score']} PTS  |  WAVE {entry['wave']}", True, (168, 255, 0))

                screen.blit(pos_text, pos_text.get_rect(midleft=(row_rect.left + 24, row_y)))
                screen.blit(info_text, info_text.get_rect(midright=(row_rect.right - 24, row_y)))

        btn_rect = pygame.Rect(0, 0, 320, 56)
        btn_rect.center = (center_x, int(settings.HEIGHT * 0.84))
        btn_selected = (self.selected_index == len(scores))

        pygame.draw.rect(screen, (168, 255, 0), btn_rect, border_radius=15)
        pygame.draw.rect(screen, (255, 255, 255) if btn_selected else (100, 180, 0), btn_rect, width=3, border_radius=15)

        btn_text = self.font_button.render("VOLTAR", True, (0, 0, 0))
        screen.blit(btn_text, btn_text.get_rect(center=btn_rect.center))