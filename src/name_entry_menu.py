import pygame
import random
import settings

class NameEntryMenu:
    def __init__(self, score_manager):
        self.score_manager = score_manager
        self.rows = [
            ["A", "B", "C", "D", "E", "F", "G", "H", "I"],
            ["J", "K", "L", "M", "N", "O", "P", "Q", "R"],
            ["S", "T", "U", "V", "W", "X", "Y", "Z", "0"],
            ["1", "2", "3", "4", "5", "6", "7", "8", "9"]
        ]
        self.bottom_actions = ["APAGAR", "ESPAÇO", "PRONTO"]
        self.cursor_row = 0
        self.cursor_col = 0
        self.player_name = ""
        self.max_len = 8

        self.font_title = pygame.font.SysFont("arial", 34, bold=True)
        self.font_sub = pygame.font.SysFont("arial", 20, bold=True)
        self.font_name = pygame.font.SysFont("arial", 42, bold=True)
        self.font_grid = pygame.font.SysFont("arial", 28, bold=True)
        self.font_action = pygame.font.SysFont("arial", 24, bold=True)

    def reset(self):
        self.cursor_row = 0
        self.cursor_col = 0
        self.player_name = ""

    def _sync_cursor_to_char(self, char):
        for r_idx, row in enumerate(self.rows):
            if char in row:
                self.cursor_row = r_idx
                self.cursor_col = row.index(char)
                return

    def handle_input(self, event, score, wave, audio=None):
        center_x = settings.WIDTH // 2
        grid_width = int(settings.WIDTH * 0.62)
        cell_w = grid_width // 9
        cell_h = int(settings.HEIGHT * 0.085)
        start_x = center_x - (grid_width // 2) + (cell_w // 2)
        start_y = int(settings.HEIGHT * 0.41)
        action_y = start_y + len(self.rows) * cell_h + int(settings.HEIGHT * 0.04)
        action_spacing = int(settings.WIDTH * 0.22)
        action_start_x = center_x - action_spacing

        if event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
            clicked = (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1)
            for r_idx, row in enumerate(self.rows):
                for c_idx, char in enumerate(row):
                    cell_rect = pygame.Rect(0, 0, cell_w - 10, cell_h - 10)
                    cell_rect.center = (start_x + c_idx * cell_w, start_y + r_idx * cell_h)
                    if cell_rect.collidepoint(event.pos):
                        if self.cursor_row != r_idx or self.cursor_col != c_idx:
                            self.cursor_row = r_idx
                            self.cursor_col = c_idx
                            if audio and not clicked:
                                audio.play_menu_move()
                        if clicked and len(self.player_name) < self.max_len:
                            if audio:
                                audio.play_menu_move()
                            self.player_name += char
                        return False

            for a_idx, label in enumerate(self.bottom_actions):
                btn_rect = pygame.Rect(0, 0, 170, 48)
                btn_rect.center = (action_start_x + a_idx * action_spacing, action_y)
                if btn_rect.collidepoint(event.pos):
                    if self.cursor_row != len(self.rows) or self.cursor_col != a_idx:
                        self.cursor_row = len(self.rows)
                        self.cursor_col = a_idx
                        if audio and not clicked:
                            audio.play_menu_move()
                    if clicked:
                        if audio:
                            audio.play_menu_move()
                        if label == "APAGAR":
                            self.player_name = self.player_name[:-1]
                        elif label == "ESPAÇO" and len(self.player_name) < self.max_len and self.player_name:
                            self.player_name += " "
                        elif label == "PRONTO":
                            self.score_manager.add_score(self.player_name, score, wave)
                            return True
                    return False
            return False

        if event.type != pygame.KEYDOWN:
            return False

        total_rows = len(self.rows) + 1

        if event.key == pygame.K_UP:
            if audio:
                audio.play_menu_move()
            self.cursor_row = (self.cursor_row - 1) % total_rows
            if self.cursor_row == len(self.rows):
                self.cursor_col = min(self.cursor_col // 3, len(self.bottom_actions) - 1)
            else:
                self.cursor_col = min(self.cursor_col, len(self.rows[self.cursor_row]) - 1)

        elif event.key == pygame.K_DOWN:
            if audio:
                audio.play_menu_move()
            if self.cursor_row == len(self.rows) - 1:
                self.cursor_col = min(self.cursor_col // 3, len(self.bottom_actions) - 1)
            elif self.cursor_row == len(self.rows):
                self.cursor_col = self.cursor_col * 3 + 1
            self.cursor_row = (self.cursor_row + 1) % total_rows

        elif event.key == pygame.K_LEFT:
            if audio:
                audio.play_menu_move()
            cols = len(self.bottom_actions) if self.cursor_row == len(self.rows) else len(self.rows[self.cursor_row])
            self.cursor_col = (self.cursor_col - 1) % cols

        elif event.key == pygame.K_RIGHT:
            if audio:
                audio.play_menu_move()
            cols = len(self.bottom_actions) if self.cursor_row == len(self.rows) else len(self.rows[self.cursor_row])
            self.cursor_col = (self.cursor_col + 1) % cols

        elif event.key == pygame.K_BACKSPACE:
            if self.player_name:
                if audio:
                    audio.play_menu_move()
                self.player_name = self.player_name[:-1]

        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            if event.key == pygame.K_SPACE and event.unicode == " " and self.cursor_row < len(self.rows):
                if len(self.player_name) < self.max_len and self.player_name:
                    self.player_name += " "
                return False

            if self.cursor_row < len(self.rows):
                selected_char = self.rows[self.cursor_row][self.cursor_col]
                if len(self.player_name) < self.max_len:
                    if audio:
                        audio.play_menu_move()
                    self.player_name += selected_char
            else:
                action = self.bottom_actions[self.cursor_col]
                if action == "APAGAR":
                    if audio:
                        audio.play_menu_move()
                    self.player_name = self.player_name[:-1]
                elif action == "ESPAÇO":
                    if len(self.player_name) < self.max_len and self.player_name:
                        if audio:
                            audio.play_menu_move()
                        self.player_name += " "
                elif action == "PRONTO":
                    if audio:
                        audio.play_menu_move()
                    self.score_manager.add_score(self.player_name, score, wave)
                    return True

        else:
            char = event.unicode.upper()
            if char.isalnum():
                self._sync_cursor_to_char(char)
                if len(self.player_name) < self.max_len:
                    if audio:
                        audio.play_menu_move()
                    self.player_name += char

        return False
    
    def draw(self, screen, score=0, wave=1):
        screen.fill((6, 18, 12))
        center_x = settings.WIDTH // 2

        border_rect = pygame.Rect(16, 16, settings.WIDTH - 32, settings.HEIGHT - 32)
        pygame.draw.rect(screen, (52, 235, 134), border_rect, width=3, border_radius=16)

        title_surf = self.font_title.render("NOVO RECORDE! DIGITE SEU NOME", True, (168, 255, 0))
        screen.blit(title_surf, title_surf.get_rect(center=(center_x, int(settings.HEIGHT * 0.11))))

        sub_surf = self.font_sub.render(f"SCORE: {score}  |  WAVE: {wave}", True, (75, 245, 150))
        screen.blit(sub_surf, sub_surf.get_rect(center=(center_x, int(settings.HEIGHT * 0.18))))

        name_box = pygame.Rect(0, 0, int(settings.WIDTH * 0.36), int(settings.HEIGHT * 0.09))
        name_box.center = (center_x, int(settings.HEIGHT * 0.28))
        pygame.draw.rect(screen, (14, 58, 34), name_box, border_radius=12)
        pygame.draw.rect(screen, (52, 235, 134), name_box, width=3, border_radius=12)

        cursor = "_" if (pygame.time.get_ticks() // 350) % 2 == 0 and len(self.player_name) < self.max_len else ""
        name_surf = self.font_name.render(f"{self.player_name}{cursor}", True, (255, 255, 255))
        screen.blit(name_surf, name_surf.get_rect(center=name_box.center))

        grid_width = int(settings.WIDTH * 0.62)
        cell_w = grid_width // 9
        cell_h = int(settings.HEIGHT * 0.085)
        start_x = center_x - (grid_width // 2) + (cell_w // 2)
        start_y = int(settings.HEIGHT * 0.41)

        for r_idx, row in enumerate(self.rows):
            for c_idx, char in enumerate(row):
                cx = start_x + c_idx * cell_w
                cy = start_y + r_idx * cell_h
                is_selected = (self.cursor_row == r_idx and self.cursor_col == c_idx)

                if is_selected:
                    sel_rect = pygame.Rect(0, 0, cell_w - 10, cell_h - 10)
                    sel_rect.center = (cx, cy)
                    pygame.draw.rect(screen, (14, 58, 34), sel_rect, border_radius=8)
                    pygame.draw.rect(screen, (168, 255, 0), sel_rect, width=2, border_radius=8)
                    color = (168, 255, 0)
                    jx, jy = random.randint(-1, 1), random.randint(-1, 1)
                else:
                    color = (220, 240, 230)
                    jx, jy = random.choice([(0, 0), (0, 0), (0, 0), (-1, 0), (1, 0)])

                char_surf = self.font_grid.render(char, True, color)
                screen.blit(char_surf, char_surf.get_rect(center=(cx + jx, cy + jy)))

        action_y = start_y + len(self.rows) * cell_h + int(settings.HEIGHT * 0.04)
        action_spacing = int(settings.WIDTH * 0.22)
        action_start_x = center_x - action_spacing

        for a_idx, label in enumerate(self.bottom_actions):
            ax = action_start_x + a_idx * action_spacing
            is_selected = (self.cursor_row == len(self.rows) and self.cursor_col == a_idx)

            btn_rect = pygame.Rect(0, 0, 170, 48)
            btn_rect.center = (ax, action_y)

            if is_selected:
                pygame.draw.rect(screen, (168, 255, 0), btn_rect, border_radius=12)
                pygame.draw.rect(screen, (255, 255, 255), btn_rect, width=2, border_radius=12)
                text_color = (0, 0, 0)
            else:
                pygame.draw.rect(screen, (10, 32, 20), btn_rect, border_radius=12)
                pygame.draw.rect(screen, (52, 235, 134), btn_rect, width=2, border_radius=12)
                text_color = (175, 215, 195)

            act_surf = self.font_action.render(label, True, text_color)
            screen.blit(act_surf, act_surf.get_rect(center=btn_rect.center))