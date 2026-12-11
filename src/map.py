import pygame as py 
import settings as set 
import settings

MAP_CONFIGS = {
    1: {
        "name": "Mapa 1: Entrada IFNMG",
        "enemies": ["bug", "drone_sintaxe", "AND_corrompido", "NOT_corrompido", "OR_corrompido"],
        "background_color": (16, 20, 26), 
        "image_path": "src/assets/maps/entrada_ifnmg.jpeg",
        "music_path": "src/assets/sounds/map1.mp3"
    }, 
    2: {
        "name": "Mapa 2: Laboratório Display", 
        "enemies": ["bug", "drone_sintaxe", "AND_corrompido", "NOT_corrompido", "OR_corrompido"], 
        "background_color": (14, 18, 28), 
        "image_path": "src/assets/maps/display_lab.jpeg",
        "music_path": "src/assets/sounds/display_map.mp3"
    }
}

class mapManager:
    def __init__(self, current_map_id=1, audio=None):
        self.current_map_id = current_map_id
        self.selected_map_name = "DISPLAY_LAB" if current_map_id == 2 else "ENTRADA_IFNMG"
        self.config = MAP_CONFIGS[current_map_id]

        #Endless mode
        self.is_endless = False
        self.endless_scroll_speed = 1.0

        self.scroll_speed = 0
        self.target_scroll_y = 0
        self.boss_triggered = False
        
        self.load_map_image()
        self.reset_scroll()

        if audio:
            self.play_map_music(audio)

    def load_map_image(self):
        try:
            raw_bg = py.image.load("src/assets/img/hud/background2.png").convert()
            scaled_bg = py.transform.scale(raw_bg, (set.WIDTH, set.HEIGHT))

            tint_overlay = py.Surface((set.WIDTH, set.HEIGHT), py.SRCALPHA)
            tint_overlay.fill((6, 22, 14, 135))
            scaled_bg.blit(tint_overlay, (0, 0))

            self.backdrop_image = scaled_bg
        except (py.error, FileNotFoundError):
            self.backdrop_image = None

        path = self.config.get("image_path")

        path = self.config.get("image_path")
        try:
            raw_img = py.image.load(path).convert()
            orig_w, orig_h = raw_img.get_size()

            target_height = set.HEIGHT * 3
            scale_factor = target_height / orig_h
            new_width = int(orig_w * scale_factor)

            max_play_width = int(set.WIDTH * 0.62)
            if new_width > max_play_width:
                new_width = max_play_width

            self.bg_image = py.transform.scale(raw_img, (new_width, target_height))
        except (py.error, FileNotFoundError):
            self.bg_image = py.Surface((int(set.WIDTH * 0.56), set.HEIGHT * 3))
            self.bg_image.fill(self.config.get("background_color", (16, 20, 26)))

        # Carrega a moldura, recorta sobras transparentes e afina as bordas (9-slice)
        try:
            raw_frame = py.image.load("src/assets/img/hud/Moldura_Hud_DDA.png").convert_alpha()
            content_rect = raw_frame.get_bounding_rect()
            if content_rect.width > 0 and content_rect.height > 0:
                raw_frame = raw_frame.subsurface(content_rect).copy()

            self.frame_overlay = self._build_slim_frame(raw_frame, set.WIDTH, set.HEIGHT, thickness_ratio=0.58)
        except (py.error, FileNotFoundError):
            self.frame_overlay = None


    def _build_slim_frame(self, src, target_w, target_h, thickness_ratio=0.45):
        """Mantém a moldura encaixada nos 4 limites da tela, mas com bordas mais finas."""
        sw, sh = src.get_size()
        # Tamanho da região de canto/borda na imagem original (18% da largura, 16% da altura)
        src_bx = int(sw * 0.18)
        src_by = int(sh * 0.16)

        # Tamanho reduzido das bordas na tela final (ajuste thickness_ratio entre 0.45 e 0.75)
        dst_bx = max(24, int(target_w * 0.18 * thickness_ratio))
        dst_by = max(24, int(target_h * 0.16 * thickness_ratio))

        result = py.Surface((target_w, target_h), py.SRCALPHA)

        # 4 Cantos (encolhidos proporcionalmente e colados nas quinas da tela)
        tl = py.transform.smoothscale(src.subsurface((0, 0, src_bx, src_by)), (dst_bx, dst_by))
        tr = py.transform.smoothscale(src.subsurface((sw - src_bx, 0, src_bx, src_by)), (dst_bx, dst_by))
        bl = py.transform.smoothscale(src.subsurface((0, sh - src_by, src_bx, src_by)), (dst_bx, dst_by))
        br = py.transform.smoothscale(src.subsurface((sw - src_bx, sh - src_by, src_bx, src_by)), (dst_bx, dst_by))

        result.blit(tl, (0, 0))
        result.blit(tr, (target_w - dst_bx, 0))
        result.blit(bl, (0, target_h - dst_by))
        result.blit(br, (target_w - dst_bx, target_h - dst_by))

        # 4 Faixas retas (esticadas para conectar os cantos sem deformar a espessura)
        mid_dst_w = max(1, target_w - dst_bx * 2)
        mid_dst_h = max(1, target_h - dst_by * 2)
        mid_src_w = max(1, sw - src_bx * 2)
        mid_src_h = max(1, sh - src_by * 2)

        top = py.transform.smoothscale(src.subsurface((src_bx, 0, mid_src_w, src_by)), (mid_dst_w, dst_by))
        bottom = py.transform.smoothscale(src.subsurface((src_bx, sh - src_by, mid_src_w, src_by)), (mid_dst_w, dst_by))
        left = py.transform.smoothscale(src.subsurface((0, src_by, src_bx, mid_src_h)), (dst_bx, mid_dst_h))
        right = py.transform.smoothscale(src.subsurface((sw - src_bx, src_by, src_bx, mid_src_h)), (dst_bx, mid_dst_h))

        result.blit(top, (dst_bx, 0))
        result.blit(bottom, (dst_bx, target_h - dst_by))
        result.blit(left, (0, dst_by))
        result.blit(right, (target_w - dst_bx, dst_by))

        return result

    def get_play_bounds(self):
        map_w = self.bg_image.get_width()
        offset_x = (set.WIDTH - map_w) // 2
        # Margem superior e inferior acompanha a nova espessura mais fina da moldura
        margin_top = int(set.HEIGHT * 0.042)
        margin_bottom = int(set.HEIGHT * 0.042)
        return offset_x, offset_x + map_w, margin_top, set.HEIGHT - margin_bottom

    def play_map_music(self, audio): 
        music_path = self.config.get("music_path")
        if music_path and audio:
            audio.play_music(music_path)

    def reset_scroll(self):
        self.scroll_y = -self.bg_image.get_height() + set.HEIGHT
        self.target_scroll_y = self.scroll_y
        self.scroll_speed = 0
        self.boss_triggered = False

    def update(self):
        if self.is_endless:
            self.scroll_y += self.endless_scroll_speed * settings.TIME_SCALE
            if self.scroll_y >= self.bg_image.get_height():
                self.scroll_y -= self.bg_image.get_height()
            return

        if self.scroll_speed > 0:
            if self.scroll_y < self.target_scroll_y:
                self.scroll_y += (self.scroll_speed * settings.TIME_SCALE)
                if self.scroll_y >= self.target_scroll_y:
                    self.scroll_y = self.target_scroll_y
                    self.scroll_speed = 0
                
                    if self.scroll_y == 0:
                        self.boss_triggered = True

    def resize(self):
        self.load_map_image()
        self.reset_scroll()

    def trigger_scroll_transition(self, current_wave):
        total_height = self.bg_image.get_height() - set.HEIGHT
        
        if current_wave == 2:
            self.target_scroll_y = -total_height * 0.50
        elif current_wave == 3:
            self.target_scroll_y = 0
            
        self.scroll_speed = 1.0

    def get_allowed_enemies(self):
        return self.config["enemies"]
    
    def set_map(self, map_name):
        self.selected_map_name = map_name
        if map_name == "DISPLAY_LAB":
            self.current_map_id = 2
        else:
            self.current_map_id = 1
        self.config = MAP_CONFIGS[self.current_map_id]
        self.load_map_image()


    def draw(self, surface):
        if self.backdrop_image:
            surface.blit(self.backdrop_image, (0, 0))
        else:
            bg_color = self.config.get("background_color", (14, 18, 28))
            surface.fill(bg_color if isinstance(bg_color, tuple) else (14, 18, 28))

        offset_x = (set.WIDTH - self.bg_image.get_width()) // 2
        y_pos = int(self.scroll_y)

        surface.blit(self.bg_image, (offset_x, y_pos))
        if self.is_endless:
            surface.blit(self.bg_image, (offset_x, y_pos - self.bg_image.get_height()))

        if offset_x > 0:
            py.draw.line(surface, (57, 255, 20), (offset_x, 0), (offset_x, set.HEIGHT), 2)
            py.draw.line(surface, (57, 255, 20), (offset_x + self.bg_image.get_width(), 0), (offset_x + self.bg_image.get_width(), set.HEIGHT), 2)

    def draw_frame(self, surface):
        # 4. Moldura HUD por cima de tudo
        if self.frame_overlay:
            surface.blit(self.frame_overlay, (0, 0))