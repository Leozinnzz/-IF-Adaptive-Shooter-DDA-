import pygame
import math

class HUD:
    def __init__(self):
        
        base_path = "src/assets/img/"
        
        self.frame = pygame.image.load(f"{base_path}sanidade_frame.png").convert_alpha()
        self.fill = pygame.image.load(f"{base_path}sanidade_fill.png").convert_alpha()
        self.empty = pygame.image.load(f"{base_path}sanidade_empty.png").convert_alpha()
        self.eye_mid = pygame.image.load(f"{base_path}sanidade_eye_instavel.png").convert_alpha()
        self.eye_low = pygame.image.load(f"{base_path}sanidade_eye_critico.png").convert_alpha()

        self.size = (512, 170)
        self.fill_rect = pygame.Rect(90, 81, 360, 27)

    def draw_sanity(self, surface, amount, pos=(0, 0), scale=1):
        amount = max(0, min(100, amount))
        hud_surface = pygame.Surface(self.size, pygame.SRCALPHA)
        
        hud_surface.blit(self.empty, (0, 0))

        width = round(self.fill_rect.w * amount / 100)
        if width > 0:
            area = pygame.Rect(self.fill_rect.x, self.fill_rect.y, width, self.fill_rect.h)
            hud_surface.blit(self.fill, (self.fill_rect.x, self.fill_rect.y), area=area)

        # 3. Moldura
        hud_surface.blit(self.frame, (0, 0))
        
        # 4. Efeitos Visuais 
        now = pygame.time.get_ticks() / 1000
        if amount <= 30:
            self.eye_low.set_alpha(round(130 + 125 * (0.5 + 0.5 * math.sin(now * 8))))
            hud_surface.blit(self.eye_low, (0, 0))
        elif amount <= 60:
            hud_surface.blit(self.eye_mid, (0, 0))

        if scale != 1:
            scaled_size = (int(self.size[0] * scale), int(self.size[1] * scale))
            hud_surface = pygame.transform.scale(hud_surface, scaled_size)
            
        # Desenha na tela principal
        surface.blit(hud_surface, pos)

    def draw_wave_banner(self, surface, current_wave, defeated, required):
        w, h = surface.get_size()
        cx = w // 2
        cy = int(h * 0.020)

        # 1. Fundo escuro em trapézio invertido para preencher a placa superior da moldura
        top_half_w = int(w * 0.145)
        bot_half_w = int(w * 0.115)
        plate_h = max(24, int(h * 0.038))

        trapezoid = [
            (cx - top_half_w, 0),
            (cx + top_half_w, 0),
            (cx + bot_half_w, plate_h),
            (cx - bot_half_w, plate_h),
        ]
        pygame.draw.polygon(surface, (12, 17, 22), trapezoid)

        # 2. Fontes em itálico negrito (estilo arcade futurista)
        font_main = pygame.font.SysFont("arial", max(14, int(h * 0.024)), bold=True, italic=True)
        font_num = pygame.font.SysFont("arial", max(16, int(h * 0.028)), bold=True, italic=True)
        font_sub = pygame.font.SysFont("arial", max(12, int(h * 0.019)), bold=True, italic=True)

        surf_label = font_main.render("WAVE: ", True, (245, 250, 255))
        surf_num = font_num.render(f"{current_wave} ", True, (130, 255, 20))
        surf_count = font_sub.render(f"({defeated}/{required})", True, (235, 240, 245))

        total_text_w = surf_label.get_width() + surf_num.get_width() + surf_count.get_width()
        start_x = cx - total_text_w // 2

        # Sombra leve + textos alinhados pela linha de base
        y_main = cy - surf_label.get_height() // 2
        y_num = cy - surf_num.get_height() // 2
        y_sub = cy - surf_count.get_height() // 2 + 1

        surface.blit(surf_label, (start_x, y_main))
        surface.blit(surf_num, (start_x + surf_label.get_width(), y_num))
        surface.blit(surf_count, (start_x + surf_label.get_width() + surf_num.get_width(), y_sub))

        # 3. Quatro barrinhas verdes chanfradas nas laterais (esquerda e direita)
        bar_gap = max(3, int(h * 0.0055))
        bar_thick = max(2, int(h * 0.0028))
        base_len = max(16, int(w * 0.022))
        margin_from_text = max(8, int(w * 0.008))

        left_anchor = start_x - margin_from_text
        right_anchor = start_x + total_text_w + margin_from_text
        top_bars_y = cy - (bar_gap * 3) // 2

        for i in range(4):
            y_bar = top_bars_y + i * bar_gap
            # As barras diminuem levemente de tamanho de cima para baixo
            curr_len = int(base_len * (1.0 - i * 0.13))
            skew = 3

            # Barras da esquerda
            l_pts = [
                (left_anchor - curr_len - skew, y_bar),
                (left_anchor, y_bar),
                (left_anchor + skew, y_bar + bar_thick),
                (left_anchor - curr_len, y_bar + bar_thick),
            ]
            pygame.draw.polygon(surface, (110, 220, 25), l_pts)

            # Barras da direita
            r_pts = [
                (right_anchor, y_bar),
                (right_anchor + curr_len + skew, y_bar),
                (right_anchor + curr_len, y_bar + bar_thick),
                (right_anchor - skew, y_bar + bar_thick),
            ]
            pygame.draw.polygon(surface, (110, 220, 25), r_pts)