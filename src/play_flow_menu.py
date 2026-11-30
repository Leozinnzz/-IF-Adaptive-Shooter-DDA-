import pygame
import settings
from PIL import Image, ImageSequence

class PlayFlowMenu:
    def __init__(self, back_frames=None):
        self.step = "PLAYERS"
        self.selected_index = 0
        self.selections = {
            "players": "UM JOGADOR",
            "mode": "ENDLESS DDA",
            "campaign_action": "NOVO JOGO",
            "map": "LAB. INFORMÁTICA",
            "ship": "IF-01 ALPHA"
        }

        self.font = pygame.font.SysFont("arial", 28, bold=True)
        self.font_crumb = pygame.font.SysFont("arial", 18, bold=True)

        self.current_frame = 0.0
        self.animation_speed = 0.3

        if back_frames:
            self.background_frames = back_frames
        else:
            gif_path = "src/assets/img/menu/menu_if_fundo_animado.gif"
            self.background_frames = self.load_gif_direct(gif_path)

    def load_gif_direct(self, path):
        frames = []
        pil_image = Image.open(path)
        for frame in ImageSequence.Iterator(pil_image):
            frame_rgba = frame.convert("RGBA")
            pygame_surface = pygame.image.frombytes(
                frame_rgba.tobytes(), frame_rgba.size, "RGBA"
            ).convert()
            pygame_surface = pygame.transform.scale(pygame_surface, (settings.WIDTH, settings.HEIGHT))
            frames.append(pygame_surface)
        return frames

    def reset(self):
        self.step = "PLAYERS"
        self.selected_index = 0

    def get_options(self):
        if self.step == "PLAYERS":
            return ["UM JOGADOR", "MULTIJOGADOR", "VOLTAR"]

        if self.step == "MODE":
            if self.selections["players"] == "MULTIJOGADOR":
                return ["ENDLESS DDA", "VOLTAR"]
            return ["CAMPANHA", "ENDLESS DDA", "VOLTAR"]

        if self.step == "CAMPAIGN_OPTIONS":
            return ["NOVO JOGO", "CONTINUAR CAMPANHA", "ESCOLHER O MAPA", "VOLTAR"]

        if self.step == "MAP_SELECT":
            return ["LAB. INFORMÁTICA", "CANTINA (EM BREVE)", "REFEITÓRIO (EM BREVE)", "VOLTAR"]

        if self.step == "SHIP_SELECT":
            return ["IF-01 ALPHA", "DP-02 DELTA (EM BREVE)", "VOLTAR"]

        return ["VOLTAR"]

    def go_back(self):
        self.selected_index = 0
        if self.step == "PLAYERS":
            return "MENU"
        if self.step == "MODE":
            self.step = "PLAYERS"
        elif self.step == "CAMPAIGN_OPTIONS":
            self.step = "MODE"
        elif self.step == "MAP_SELECT":
            if self.selections["mode"] == "CAMPANHA":
                self.step = "CAMPAIGN_OPTIONS"
            else:
                self.step = "MODE"
        elif self.step == "SHIP_SELECT":
            self.step = "MAP_SELECT"
        return "STAY"

    def handle_input(self, event, audio=None):
        options = self.get_options()
        rects = self.get_button_rects()

        if event.type == pygame.MOUSEMOTION:
            for i, rect in enumerate(rects):
                if rect.collidepoint(event.pos):
                    if self.selected_index != i:
                        self.selected_index = i
                        if audio:
                            audio.play_menu_move()
                    break

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(rects):
                if rect.collidepoint(event.pos):
                    self.selected_index = i
                    return self._confirm_choice(options[i], audio)

        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                if audio:
                    audio.play_menu_move()
                self.selected_index = (self.selected_index - 1) % len(options)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                if audio:
                    audio.play_menu_move()
                self.selected_index = (self.selected_index + 1) % len(options)
            elif event.key == pygame.K_ESCAPE:
                if audio:
                    audio.play_menu_move()
                if self.go_back() == "MENU":
                    return {"action": "BACK_TO_MENU"}
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                return self._confirm_choice(options[self.selected_index], audio)

        return None
    
    #Adaptar o mouse
    def get_button_rects(self):
        options = self.get_options()
        button_width = 460
        button_height = 55
        spacing = 70
        center_x = int(settings.WIDTH // 3.5)
        start_y = int(settings.HEIGHT // 2.2)
        rects = []
        for i in range(len(options)):
            center_y = start_y + (i * spacing)
            btn_rect = pygame.Rect(0, 0, button_width, button_height)
            btn_rect.center = (center_x, center_y)
            rects.append(btn_rect)
        return rects

    def _confirm_choice(self, choice, audio=None):
        if audio:
            audio.play_menu_move()

        if choice == "VOLTAR":
            if self.go_back() == "MENU":
                return {"action": "BACK_TO_MENU"}
            return None

        if self.step == "PLAYERS":
            self.selections["players"] = choice
            self.step = "MODE"
            self.selected_index = 0
        elif self.step == "MODE":
            self.selections["mode"] = choice
            self.selected_index = 0
            if choice == "CAMPANHA":
                self.step = "CAMPAIGN_OPTIONS"
            else:
                self.step = "MAP_SELECT"
        elif self.step == "CAMPAIGN_OPTIONS":
            self.selections["campaign_action"] = choice
            self.selected_index = 0
            if choice == "ESCOLHER O MAPA":
                self.step = "MAP_SELECT"
            else:
                self.selections["map"] = "LAB. INFORMÁTICA"
                return {"action": "START_GAME", "config": self.selections.copy()}
        elif self.step == "MAP_SELECT":
            self.selections["map"] = choice
            self.selected_index = 0
            if self.selections["mode"] == "ENDLESS DDA":
                self.step = "SHIP_SELECT"
            else:
                return {"action": "START_GAME", "config": self.selections.copy()}
        elif self.step == "SHIP_SELECT":
            self.selections["ship"] = choice
            return {"action": "START_GAME", "config": self.selections.copy()}
        return None

    def draw(self, surface):
        self.current_frame += self.animation_speed
        if self.current_frame >= len(self.background_frames):
            self.current_frame = 0.0

        frame_index = int(self.current_frame)
        frame = self.background_frames[frame_index]
        if frame.get_size() != (settings.WIDTH, settings.HEIGHT):
            frame = pygame.transform.scale(frame, (settings.WIDTH, settings.HEIGHT))
        surface.blit(frame, (0, 0))

        options = self.get_options()
        rects = self.get_button_rects()

        center_x = int(settings.WIDTH // 3.5)
        start_y = int(settings.HEIGHT // 2.2)
        button_width = 460

        crumb_parts = ["JOGAR"]
        if self.step != "PLAYERS":
            crumb_parts.append(self.selections["players"])
        if self.step in ("CAMPAIGN_OPTIONS", "MAP_SELECT", "SHIP_SELECT"):
            crumb_parts.append(self.selections["mode"])
        if self.step == "SHIP_SELECT":
            crumb_parts.append(self.selections["map"])

        crumb_text = " > ".join(crumb_parts)
        crumb_shadow = self.font_crumb.render(crumb_text, True, (0, 0, 0))
        crumb_surf = self.font_crumb.render(crumb_text, True, (168, 255, 0))
        crumb_pos = (center_x - button_width // 2 + 8, start_y - 52)
        surface.blit(crumb_shadow, (crumb_pos[0] + 2, crumb_pos[1] + 2))
        surface.blit(crumb_surf, crumb_pos)

        for i, (option, button_rect) in enumerate(zip(options, rects)):
            if i == self.selected_index:
                bg_color = (168, 255, 0)
                text_color = (0, 0, 0)
                pygame.draw.rect(surface, bg_color, button_rect, border_radius=15)
                pygame.draw.rect(surface, (100, 180, 0), button_rect, width=3, border_radius=15)
            else:
                border_color = (0, 255, 255)
                text_color = (255, 255, 255)
                pygame.draw.rect(surface, border_color, button_rect, width=3, border_radius=15)

            text_surf = self.font.render(option, True, text_color)
            text_rect = text_surf.get_rect(center=button_rect.center)
            surface.blit(text_surf, text_rect)