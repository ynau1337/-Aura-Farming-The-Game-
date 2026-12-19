import pygame
import os
import random

from upgrades import RARITY_META

class MapManager:
    def __init__(self, world_width, world_height, tile_size=100):
        self.tile_size = tile_size
        self.world_width = world_width
        self.world_height = world_height
        
        self.cols = world_width // tile_size
        self.rows = world_height // tile_size
        
        self.load_tiles()

        self.world_map = [[0 for _ in range(self.cols)] for _ in range(self.rows)]
        self.setup_custom_tiles()
        
    def load_tiles(self):
        sprites_dir = os.path.join("assets", "sprites")
        def load_sprite(filename, falback_color):
            path = os.path.join(sprites_dir, filename)
            if os.path.exists(path):
                try:
                    img = pygame.image.load(path).convert_alpha()
                    return pygame.transform.scale(img, (self.tile_size, self.tile_size))
                except pygame.error:
                    pass
            surf = pygame.Surface((self.tile_size, self.tile_size))
            surf.fill(falback_color)
            return surf
        
        self.tiles = {
            0: load_sprite("map_grass.png", (35, 45, 35)),
            1: load_sprite("map_bricks.png", (85, 85, 95)),
            2: load_sprite("map_grass_stone_01.png", (50, 60, 50)),
            3: load_sprite("map_grass_stone_02.png", (55, 65, 55)),
            4: load_sprite("map_grass_stone_03.png", (60, 70, 60)),
        }
    
    def setup_custom_tiles(self):
        ROAD = 1
        DECOR_TILES = [2, 3, 4]

        for r in range(24, 11, -1):
            self.world_map[r][12] = ROAD
            self.world_map[r][13] = ROAD

        for r in range(11, 14):
            for c in range(11, 14):
                self.world_map[r][c] = ROAD

        for r in range(10, -1, -1):
            col_shift = -1 if r < 5 else 0
            self.world_map[r][12 + col_shift] = ROAD
            self.world_map[r][13 + col_shift] = ROAD

        for c in range(10, -1, -1):
            row_shift = -1 if c < 5 else 0
            self.world_map[12 + row_shift][c] = ROAD
            self.world_map[13 + row_shift][c] = ROAD

        for c in range(14, self.cols):
            row_shift = 1 if c > 19 else 0
            self.world_map[11 + row_shift][c] = ROAD
            self.world_map[12 + row_shift][c] = ROAD

        for r in range(self.rows):
            for c in range(self.cols):
                if self.world_map[r][c] == 0:
                    near_road = False
                    for dr in (-1, 0, 1):
                        for dc in (-1, 0, 1):
                            nr, nc = r + dr, c + dc
                            if 0 <= nr < self.rows and 0 <= nc < self.cols:
                                if self.world_map[nr][nc] == ROAD:
                                    near_road = True
                    if near_road and (r + c) % 3 == 0:
                        self.world_map[r][c] = DECOR_TILES[(r * 7 + c) % len(DECOR_TILES)]
                        
        for r in range(self.rows):
            for c in range(self.cols):
                if self.world_map[r][c] == 0:
                    if abs(r - 12) <= 2 and abs(c - 12) <= 2:
                        continue
                    if random.random() < 0.15:
                        self.world_map[r][c] = random.choice([2, 3, 4])
        

    
    def draw(self, screen, offset_x, offset_y, screen_width, screen_height):
        start_col = max(0, int(offset_x // self.tile_size))
        end_col = min(self.cols, int((offset_x + screen_width) // self.tile_size) + 1)
        start_row = max(0, int(offset_y // self.tile_size))
        end_row = min(self.rows, int((offset_y + screen_height) // self.tile_size) + 1)

        for row in range(start_row, end_row):
            for col in range(start_col, end_col):
                tile_id = self.world_map[row][col]
                screen_x = col * self.tile_size - offset_x
                screen_y = row * self.tile_size - offset_y
                screen.blit(self.tiles[tile_id], (screen_x, screen_y))

        border_rect = pygame.Rect(-offset_x, -offset_y, self.world_width, self.world_height)
        pygame.draw.rect(screen, (200, 50, 50), border_rect, 4)
        
class UI:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        
        self._menu_bg_raw = None
        self._menu_bg_scaled = None
        self._menu_bg_size = None
        bg_path = os.path.join("assets", "sprites", "menu_bg.jpg")
        if os.path.exists(bg_path):
            try:
                self._menu_bg_raw = pygame.image.load(bg_path).convert()
            except pygame.error:
                self._menu_bg_raw = None
        
        font_path = os.path.join("assets", "font", "BoldPixels.ttf")
        
        if os.path.exists(font_path):
            self.font_small = pygame.font.Font(font_path, 20)
            self.font = pygame.font.Font(font_path, 26)
            self.font_bold = pygame.font.Font(font_path, 34)
        else:
            self.font = pygame.font.SysFont("Arial", 26)
            self.font_bold = pygame.font.SysFont("Arial", 32, bold=True)
            
        icon_size = (24, 24)
        hp_icon_size = (36, 36)
        sprites_dir = os.path.join("assets", "sprites")
            
        def load_icon(filename, size=icon_size):
            path = os.path.join(sprites_dir, filename)
            if os.path.exists(path):
                try:
                    img = pygame.image.load(path).convert_alpha()
                    return pygame.transform.scale(img, icon_size)
                except pygame.error:
                    pass
            surf = pygame.Surface(icon_size, pygame.SRCALPHA)
            return surf
        
        self.icons = {
            "hp": load_icon("icon_hp.png", hp_icon_size),
            "damage": load_icon("icon_damage.png"),
            "speed": load_icon("icon_speed.png"),
            "fire_rate": load_icon("icon_fire.png")
        }
        
        def load_social_icon(filename, size=(44, 44)):
            path = os.path.join(sprites_dir, filename)
            if os.path.exists(path):
                try:
                    img = pygame.image.load(path).convert_alpha()
                    return pygame.transform.scale(img, size)
                except pygame.error:
                    pass
            return pygame.Surface(size, pygame.SRCALPHA)

        self.social_icons = {
            "github": load_social_icon("icon1.png"),
            "telegram": load_social_icon("icon2.png"),
            "donate": load_social_icon("icon3.png"),
        }
        
        ui_sound_dir = os.path.join("assets", "sound", "ui")

        def load_ui_sound(filename, default_vol):
            path = os.path.join(ui_sound_dir, filename)
            if os.path.exists(path):
                try:
                    snd = pygame.mixer.Sound(path)
                    snd.set_volume(default_vol)
                    return snd
                except pygame.error:
                    pass
            return None

        self.base_ui_volumes = {
            "hover": 0.25,
            "click": 0.65,
            "back": 0.65,
            "quit": 0.7,
        }
        self.sounds = {
            "hover": load_ui_sound("hover.wav", self.base_ui_volumes["hover"]),
            "click": load_ui_sound("click.wav", self.base_ui_volumes["click"]),
            "back": load_ui_sound("back_to_menu.wav", self.base_ui_volumes["back"]),
            "quit": load_ui_sound("quit_game.wav", self.base_ui_volumes["quit"]),
        }
        
    def set_sfx_volume(self, sfx_vol):
            for key, snd in self.sounds.items():
                if snd:
                    snd.set_volume(self.base_ui_volumes[key] * sfx_vol)

    def play_sound(self, key):
            snd = self.sounds.get(key)
            if snd:
                snd.play()
        
    def draw(self, surface, player):
        hp_text = f"HP: {player.hp} / {player.max_hp}"
        items = [
            (hp_text, self.font_bold, (255, 60, 60), self.icons["hp"]),
            (f"Урон: {player.damage}", self.font, (240, 240, 240), self.icons["damage"]),
            (f"Скорость: {player.speed:.1f}", self.font, (240, 240, 240), self.icons["speed"]),
            (f"Скорострельность: {player.fire_rate}", self.font, (240, 240, 240), self.icons["fire_rate"])
        ]
        
        rendered_items = []
        for text, font_obj, color, icon in items:
            text_surf = font_obj.render(text, True, color)
            rendered_items.append((text_surf, icon))
            
        padding_x = 12
        padding_y = 10
        icon_spacing = 8
        line_spacing = 12
        
        max_w = max(icon.get_width() + icon_spacing + text_surf.get_width() for text_surf, icon in rendered_items)
        total_h = sum(max(text_surf.get_height(), icon.get_height()) for text_surf, icon in rendered_items) + line_spacing * (len(rendered_items) - 1)
        
        bg_surf = pygame.Surface((max_w + padding_x * 2, total_h + padding_y * 2), pygame.SRCALPHA)
        bg_surf.fill((20, 20, 20, 160))
        
        start_x, start_y = 15, 15
        surface.blit(bg_surf, (start_x, start_y))
        
        current_y = start_y + padding_y
        for i, (text_surf, icon) in enumerate(rendered_items):
            icon_y = current_y + (text_surf.get_height() - icon.get_height()) // 2
            surface.blit(icon, (start_x + padding_x, icon_y))
            text_x = start_x + padding_x + icon.get_width() + icon_spacing
            surface.blit(text_surf, (text_x, current_y))
            current_y += text_surf.get_height() + line_spacing
            
        return pygame.Rect(start_x, start_y, max_w + padding_x * 2, total_h + padding_y * 2)
    
    def draw_dash_counter(self, surface, player, anchor_rect=None):
        dashes_left = getattr(player, "dashes_left", 0)
        max_dashes = max(1, getattr(player, "max_dashes_per_wave", 2))
        is_dashing = getattr(player, "dash_timer", 0) > 0

        is_infinite = getattr(player, "infinite_dashes", False)
        count_text = "∞" if is_infinite else f"{dashes_left}/{max_dashes}"
        count_color = (80, 210, 255) if is_infinite else ((255, 215, 0) if dashes_left > 0 else (150, 150, 160))
        count_surf = self.font.render(count_text, True, count_color)

        title_surf = self.font.render("РЫВКИ [SHIFT]", True, (240, 240, 240))

        box_size = 22
        box_gap = 8
        pad_x = 12
        pad_y = 10

        boxes_w = max_dashes * box_size + (max_dashes - 1) * box_gap
        top_row_w = title_surf.get_width() + 10 + count_surf.get_width()
        inner_w = max(top_row_w, boxes_w)

        top_row_h = max(title_surf.get_height(), count_surf.get_height())
        total_w = inner_w + pad_x * 2
        total_h = top_row_h + 10 + box_size + pad_y * 2

        if anchor_rect is not None:
            panel_x = anchor_rect.right + 14
            panel_y = anchor_rect.top
        else:
            panel_x = 15
            panel_y = 200

        bg_surf = pygame.Surface((total_w, total_h), pygame.SRCALPHA)
        bg_surf.fill((20, 20, 20, 160))
        surface.blit(bg_surf, (panel_x, panel_y))

        title_y = panel_y + pad_y + (top_row_h - title_surf.get_height()) // 2
        count_y = panel_y + pad_y + (top_row_h - count_surf.get_height()) // 2
        surface.blit(title_surf, (panel_x + pad_x, title_y))
        surface.blit(count_surf, (panel_x + total_w - pad_x - count_surf.get_width(), count_y))

        boxes_y = panel_y + pad_y + top_row_h + 10
        boxes_x = panel_x + (total_w - boxes_w) // 2

        for i in range(max_dashes):
            cell_rect = pygame.Rect(boxes_x + i * (box_size + box_gap), boxes_y, box_size, box_size)
            if is_infinite or i < dashes_left:
                fill_col = (80, 210, 255) if (is_dashing or is_infinite) else (255, 215, 0)
                border_col = (200, 245, 255) if (is_dashing or is_infinite) else (255, 240, 150)
            else:
                fill_col = (45, 45, 55)
                border_col = (100, 100, 118)

            pygame.draw.rect(surface, fill_col, cell_rect, border_radius=5)
            pygame.draw.rect(surface, border_col, cell_rect, width=2, border_radius=5)
            
    def draw_wave_info(self, surface, wave_manager):
        wave_surf = self.font_bold.render(f"Волна {wave_manager.current_wave} / {wave_manager.max_waves}", True, (255, 255, 255))
        wave_rect = wave_surf.get_rect(midtop=(self.width // 2, 15))
        surface.blit(wave_surf, wave_rect)
        
        if wave_manager.wave_active:
            time_left = max(0, int(wave_manager.wave_duration - wave_manager.wave_timer))
            timer_color = (255, 80, 80) if time_left <= 5 else (230, 230, 230)
            timer_surf = self.font_bold.render(f"{time_left}", True, timer_color)
            timer_rect = timer_surf.get_rect(midtop=(self.width // 2, wave_rect.bottom + 6))
            surface.blit(timer_surf, timer_rect)
        
        elif wave_manager.between_waves:
            msg_surf = self.font_bold.render("Волна пройдена! Нажми [SPACE] для следующей", True, (100, 255, 120))
            msg_rect = msg_surf.get_rect(center=(self.width // 2, self.height // 2 - 120))
            surface.blit(msg_surf, msg_rect)
        
        elif wave_manager.victory:
            win_surf = self.font_bold.render("ПОБЕДА! Все 20 волн пройдены!", True, (255, 215, 0))
            win_rect = win_surf.get_rect(center=(self.width // 2, self.height // 2))
            surface.blit(win_surf, win_rect)
            
    def draw_pause_menu(self, surface, status_none=""):
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 165))
        surface.blit(overlay, (0, 0))
        
        panel_w, panel_h = 480, 335
        panel_rect = pygame.Rect(
            (self.width - panel_w) // 2,
            (self.height - panel_h) // 2,
            panel_w,
            panel_h,
        )
        pygame.draw.rect(surface, (28, 28, 34), panel_rect, border_radius=12)
        pygame.draw.rect(surface, (110, 110, 130), panel_rect, width=3, border_radius=12)
        
        title_surf = self.font_bold.render("ПАУЗА", True, (255, 215, 0))
        title_rect = title_surf.get_rect(midtop=(panel_rect.centerx, panel_rect.top + 24))
        surface.blit(title_surf, title_rect)
        
        mouse_pos = pygame.mouse.get_pos()
        rects = {}
        
        resume_rect = pygame.Rect(panel_rect.centerx - 170, title_rect.bottom + 28, 340, 50)
        rects["resume"] = resume_rect
        hovered = resume_rect.collidepoint(mouse_pos)
        pygame.draw.rect(
            surface,
            (75, 75, 95) if hovered else (48, 48, 60),
            resume_rect,
            border_radius=8,
        )
        pygame.draw.rect(
            surface,
            (255, 215, 0) if hovered else (120, 120, 140),
            resume_rect,
            width=2,
            border_radius=8,
        )
        resume_txt = self.font.render("Продолжить", True, (245, 245, 245))
        surface.blit(resume_txt, resume_txt.get_rect(center=resume_rect.center))
        
        bottom_y = resume_rect.bottom + 24
        btn_w, btn_h = 160, 48
        gap = 20
        left_x = panel_rect.centerx - btn_w - gap // 2
        right_x = panel_rect.centerx + gap // 2

        bottom_buttons = [
            ("settings", "Настройки", pygame.Rect(left_x, bottom_y, btn_w, btn_h)),
            ("menu", "В меню", pygame.Rect(right_x, bottom_y, btn_w, btn_h)),
        ]

        for key, label, rect in bottom_buttons:
            rects[key] = rect
            hovered = rect.collidepoint(mouse_pos)
            pygame.draw.rect(
                surface,
                (75, 75, 95) if hovered else (48, 48, 60),
                rect,
                border_radius=8,
            )
            pygame.draw.rect(
                surface,
                (255, 215, 0) if hovered else (120, 120, 140),
                rect,
                width=2,
                border_radius=8,
            )
            txt = self.font.render(label, True, (245, 245, 245))
            surface.blit(txt, txt.get_rect(center=rect.center))
            
        hint_surf = self.font.render("[R] — Случайный трек", True, (175, 180, 195))
        hint_rect = hint_surf.get_rect(midtop=(panel_rect.centerx, bottom_y + btn_h + 14))
        surface.blit(hint_surf, hint_rect)  

        return rects
    
    def draw_main_menu(self, surface, selected_menu_track=0):
        if self._menu_bg_raw is not None:
            if self._menu_bg_scaled is None or self._menu_bg_size != (self.width, self.height):
                scaled = pygame.transform.smoothscale(self._menu_bg_raw, (self.width, self.height)).copy()
                dim = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
                dim.fill((10, 12, 18, 145))
                scaled.blit(dim, (0, 0))
                self._menu_bg_scaled = scaled
                self._menu_bg_size = (self.width, self.height)
            surface.blit(self._menu_bg_scaled, (0, 0))
        else:
            surface.fill((18, 18, 24))
            
        title_surf = self.font_bold.render("AURA FARMING: THE GAME", True, (255, 215, 0))
        title_rect = title_surf.get_rect(center=(self.width // 2, self.height // 2 - 175))
        surface.blit(title_surf, title_rect)

        subtitle_surf = self.font.render("ARENA SURVIVAL", True, (150, 155, 170))
        subtitle_rect = subtitle_surf.get_rect(center=(self.width // 2, title_rect.bottom + 20))
        surface.blit(subtitle_surf, subtitle_rect)
        
        mouse_pos = pygame.mouse.get_pos()
        rects = {}
        
        track_label_surf = self.font.render("МУЗЫКА МЕНЮ:", True, (185, 190, 205))
        track_label_rect = track_label_surf.get_rect(center=(self.width // 2, subtitle_rect.bottom + 28))
        surface.blit(track_label_surf, track_label_rect)
        
        menu_tracks = [
            (0, "1 - Deadlock"),
            (1, "2 - Clair Obscur: Expedition 33"),
            (2, "3 - Dying Light"),
        ]
        
        track_btn_h = 38
        track_gap = 12
        track_widths = [155, 340, 185]
        total_track_w = sum(track_widths) + track_gap * (len(menu_tracks) - 1)
        cur_x = self.width // 2 - total_track_w // 2
        track_y = track_label_rect.bottom + 10

        for idx, (track_idx, label) in enumerate(menu_tracks):
            w = track_widths[idx]
            rect = pygame.Rect(cur_x, track_y, w, track_btn_h)
            cur_x += w + track_gap

            key = f"menu_track_{track_idx}"
            rects[key] = rect
            hovered = rect.collidepoint(mouse_pos)
            is_selected = (selected_menu_track == track_idx)

            if is_selected:
                bg_color = (92, 76, 28) if hovered else (72, 60, 22)
                border_color = (255, 225, 60)
                txt_color = (255, 235, 120)
            else:
                bg_color = (68, 68, 86) if hovered else (38, 38, 48)
                border_color = (220, 190, 50) if hovered else (105, 105, 125)
                txt_color = (235, 235, 240)

            pygame.draw.rect(surface, bg_color, rect, border_radius=7)
            pygame.draw.rect(surface, border_color, rect, width=2, border_radius=7)

            txt_surf = self.font.render(label, True, txt_color)
            surface.blit(txt_surf, txt_surf.get_rect(center=rect.center))
        
        btn_w, btn_h = 340, 54
        btn_x = self.width // 2 - btn_w // 2
        start_y = track_y + track_btn_h + 26
        gap = 16

        buttons = [
            ("play", "Играть"),
            ("settings", "Настройки"),
            ("quit", "Выход"),
        ]
        
        for idx, (key, label) in enumerate(buttons):
            rect = pygame.Rect(btn_x, start_y + idx * (btn_h + gap), btn_w, btn_h)
            rects[key] = rect
            hovered = rect.collidepoint(mouse_pos)

            bg_color = (82, 72, 36) if (key == "play" and hovered) else ((75, 75, 95) if hovered else (42, 42, 54))
            border_color = (255, 215, 0) if hovered else (115, 115, 135)

            pygame.draw.rect(surface, bg_color, rect, border_radius=8)
            pygame.draw.rect(surface, border_color, rect, width=2, border_radius=8)

            txt_surf = self.font.render(label, True, (245, 245, 245))
            surface.blit(txt_surf, txt_surf.get_rect(center=rect.center))

        social_items = [
            ("social_github", self.social_icons.get("github")),
            ("social_telegram", self.social_icons.get("telegram")),
            ("social_donate", self.social_icons.get("donate")),
        ]
        social_btn_size = 56
        social_gap = 12
        margin_right = 24
        margin_bottom = 24

        total_social_w = len(social_items) * social_btn_size + (len(social_items) - 1) * social_gap
        start_sx = self.width - margin_right - total_social_w
        sy = self.height - margin_bottom - social_btn_size

        for idx, (key, icon_surf) in enumerate(social_items):
            s_rect = pygame.Rect(
                start_sx + idx * (social_btn_size + social_gap),
                sy,
                social_btn_size,
                social_btn_size,
            )
            rects[key] = s_rect
            s_hover = s_rect.collidepoint(mouse_pos)

            pygame.draw.rect(
                surface,
                (72, 72, 92) if s_hover else (38, 38, 48),
                s_rect,
                border_radius=8,
            )
            pygame.draw.rect(
                surface,
                (255, 215, 0) if s_hover else (110, 110, 130),
                s_rect,
                width=2,
                border_radius=8,
            )

            if icon_surf:
                icon_rect = icon_surf.get_rect(center=s_rect.center)
                if s_hover:
                    icon_rect.y -= 2
                surface.blit(icon_surf, icon_rect)
                
        authors_title_surf = self.font.render("АВТОРЫ:", True, (255, 215, 0))
        author1_surf = self.font.render("Егор Топычканов", True, (220, 224, 235))
        author2_surf = self.font.render("Валентин Катаев", True, (220, 224, 235))

        authors_lines = [authors_title_surf, author1_surf, author2_surf]
        authors_pad_x = 14
        authors_pad_y = 10
        authors_gap_y = 4

        authors_box_w = max(s.get_width() for s in authors_lines) + authors_pad_x * 2
        authors_box_h = sum(s.get_height() for s in authors_lines) + authors_gap_y * (len(authors_lines) - 1) + authors_pad_y * 2

        authors_x = 24
        authors_y = self.height - 24 - authors_box_h
        authors_rect = pygame.Rect(authors_x, authors_y, authors_box_w, authors_box_h)

        authors_bg = pygame.Surface((authors_box_w, authors_box_h), pygame.SRCALPHA)
        authors_bg.fill((22, 22, 30, 185))
        surface.blit(authors_bg, authors_rect.topleft)
        pygame.draw.rect(surface, (85, 85, 105), authors_rect, width=2, border_radius=8)

        cur_ay = authors_rect.top + authors_pad_y
        for line_surf in authors_lines:
            surface.blit(line_surf, (authors_rect.left + authors_pad_x, cur_ay))
            cur_ay += line_surf.get_height() + authors_gap_y

        return rects
    
    def resize(self, width, height):
        self.width = width
        self.height = height
        self._menu_bg_scaled = None
        self._menu_bg_size = None
        
    def draw_settings_menu(self, surface, music_vol, sfx_vol, fullscreen, active_slider=None):
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((12, 12, 18, 215))
        surface.blit(overlay, (0, 0))
        
        panel_w, panel_h = 620, 440
        panel_rect = pygame.Rect(
            (self.width - panel_w) // 2,
            (self.height - panel_h) // 2,
            panel_w,
            panel_h,
        )
        pygame.draw.rect(surface, (28, 28, 36), panel_rect, border_radius=12)
        pygame.draw.rect(surface, (115, 115, 138), panel_rect, width=3, border_radius=12)

        title_surf = self.font_bold.render("НАСТРОЙКИ", True, (255, 215, 0))
        title_rect = title_surf.get_rect(midtop=(panel_rect.centerx, panel_rect.top + 22))
        surface.blit(title_surf, title_rect)

        mouse_pos = pygame.mouse.get_pos()
        controls = {}
        
        def draw_slider(key, label, value, y_pos):
            label_surf = self.font.render(f"{label}: {int(round(value * 100))}%", True, (240, 240, 245))
            surface.blit(label_surf, (panel_rect.left + 50, y_pos))
            
            bar_x = panel_rect.left + 50
            bar_y = y_pos + 36
            bar_w = panel_w - 100
            bar_h = 14
            track_rect = pygame.Rect(bar_x, bar_y, bar_w, bar_h)
            
            pygame.draw.rect(surface, (52, 52, 66), track_rect, border_radius=7)
            fill_w = max(0, min(bar_w, int(bar_w * value)))
            fill_rect = pygame.Rect(bar_x, bar_y, fill_w, bar_h)
            pygame.draw.rect(surface, (255, 215, 0), fill_rect, border_radius=7)

            knob_x = bar_x + fill_w
            knob_rect = pygame.Rect(knob_x - 10, bar_y - 6, 20, bar_h + 12)
            is_active = (active_slider == key) or knob_rect.collidepoint(mouse_pos) or track_rect.collidepoint(mouse_pos)
            pygame.draw.rect(
                surface,
                (255, 240, 150) if is_active else (210, 210, 225),
                knob_rect,
                border_radius=6,
            )
            
            hit_rect = pygame.Rect(bar_x - 10, bar_y - 12, bar_w + 20, bar_h + 24)
            controls[key] = {"hit": hit_rect, "track": track_rect}
            
        draw_slider("music", "Громкость музыки", music_vol, title_rect.bottom + 24)
        draw_slider("sfx", "Громкость звуков", sfx_vol, title_rect.bottom + 104)
        
        fs_y = title_rect.bottom + 196
        fs_label = self.font.render("Режим экрана", True, (240, 240, 245))
        surface.blit(fs_label, (panel_rect.left + 50, fs_y + 8))
        
        fs_rect = pygame.Rect(panel_rect.right - 270, fs_y, 220, 44)
        controls["fullscreen"] = fs_rect
        fs_hover = fs_rect.collidepoint(mouse_pos)
        pygame.draw.rect(surface, (75, 75, 95) if fs_hover else (48, 48, 60), fs_rect, border_radius=8)
        pygame.draw.rect(surface, (255, 215, 0) if fs_hover else (120, 120, 140), fs_rect, width=2, border_radius=8)
        fs_text = "Полный экран" if fullscreen else "Оконный"
        fs_txt_surf = self.font.render(fs_text, True, (245, 245, 245))
        surface.blit(fs_txt_surf, fs_txt_surf.get_rect(center=fs_rect.center))
        
        back_rect = pygame.Rect(panel_rect.centerx - 150, panel_rect.bottom - 72, 300, 48)
        controls["back"] = back_rect
        back_hover = back_rect.collidepoint(mouse_pos)
        pygame.draw.rect(surface, (75, 75, 95) if back_hover else (48, 48, 60), back_rect, border_radius=8)
        pygame.draw.rect(surface, (255, 215, 0) if back_hover else (120, 120, 140), back_rect, width=2, border_radius=8)
        back_txt = self.font.render("Назад", True, (245, 245, 245))
        surface.blit(back_txt, back_txt.get_rect(center=back_rect.center))

        return controls
    
    def draw_confirm_menu_dialog(self, surface):
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 185))
        surface.blit(overlay, (0, 0))

        panel_w, panel_h = 520, 240
        panel_rect = pygame.Rect(
            (self.width - panel_w) // 2,
            (self.height - panel_h) // 2,
            panel_w,
            panel_h,
        )
        pygame.draw.rect(surface, (30, 30, 38), panel_rect, border_radius=12)
        pygame.draw.rect(surface, (220, 80, 80), panel_rect, width=3, border_radius=12)
        
        title_surf = self.font_bold.render("ВЫЙТИ В ГЛАВНОЕ МЕНЮ?", True, (255, 215, 0))
        title_rect = title_surf.get_rect(midtop=(panel_rect.centerx, panel_rect.top + 24))
        surface.blit(title_surf, title_rect)
        
        desc_surf = self.font.render("Прогресс текущего забега будет сброшен.", True, (225, 225, 235))
        desc_rect = desc_surf.get_rect(midtop=(panel_rect.centerx, title_rect.bottom + 18))
        surface.blit(desc_surf, desc_rect)
        
        mouse_pos = pygame.mouse.get_pos()
        btn_w, btn_h = 190, 48
        gap = 24
        total_w = btn_w * 2 + gap
        start_x = panel_rect.centerx - total_w // 2
        btn_y = panel_rect.bottom - 72
        
        confirm_rect = pygame.Rect(start_x, btn_y, btn_w, btn_h)
        cancel_rect = pygame.Rect(start_x + btn_w + gap, btn_y, btn_w, btn_h)

        c_hover = confirm_rect.collidepoint(mouse_pos)
        pygame.draw.rect(
            surface,
            (130, 45, 45) if c_hover else (85, 35, 35),
            confirm_rect,
            border_radius=8,
        )
        pygame.draw.rect(
            surface,
            (255, 110, 110) if c_hover else (180, 75, 75),
            confirm_rect,
            width=2,
            border_radius=8,
        )
        confirm_txt = self.font.render("Да, выйти", True, (255, 245, 245))
        surface.blit(confirm_txt, confirm_txt.get_rect(center=confirm_rect.center))

        x_hover = cancel_rect.collidepoint(mouse_pos)
        pygame.draw.rect(
            surface,
            (75, 75, 95) if x_hover else (48, 48, 60),
            cancel_rect,
            border_radius=8,
        )
        pygame.draw.rect(
            surface,
            (255, 215, 0) if x_hover else (120, 120, 140),
            cancel_rect,
            width=2,
            border_radius=8,
        )
        cancel_txt = self.font.render("Отмена", True, (245, 245, 245))
        surface.blit(cancel_txt, cancel_txt.get_rect(center=cancel_rect.center))

        return {"confirm": confirm_rect, "cancel": cancel_rect}
    
    def draw_difficulty_dialog(self, surface, selected_difficulty="normal"):
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 185))
        surface.blit(overlay, (0, 0))

        panel_w, panel_h = 560, 220
        panel_rect = pygame.Rect(
            (self.width - panel_w) // 2,
            (self.height - panel_h) // 2,
            panel_w,
            panel_h,
        )
        pygame.draw.rect(surface, (28, 28, 36), panel_rect, border_radius=12)
        pygame.draw.rect(surface, (255, 215, 0), panel_rect, width=3, border_radius=12)

        title_surf = self.font_bold.render("ВЫБЕРИ СЛОЖНОСТЬ", True, (255, 215, 0))
        title_rect = title_surf.get_rect(midtop=(panel_rect.centerx, panel_rect.top + 26))
        surface.blit(title_surf, title_rect)

        mouse_pos = pygame.mouse.get_pos()
        btn_w, btn_h = 205, 54
        gap = 24
        total_w = btn_w * 2 + gap
        start_x = panel_rect.centerx - total_w // 2
        btn_y = panel_rect.top + 88

        normal_rect = pygame.Rect(start_x, btn_y, btn_w, btn_h)
        hard_rect = pygame.Rect(start_x + btn_w + gap, btn_y, btn_w, btn_h)

        n_hover = normal_rect.collidepoint(mouse_pos)
        pygame.draw.rect(surface, (82, 72, 36) if n_hover else (48, 48, 60), normal_rect, border_radius=8)
        pygame.draw.rect(surface, (255, 215, 0) if n_hover else (120, 120, 140), normal_rect, width=2, border_radius=8)
        n_txt = self.font.render("КАЗУАЛЫЧ", True, (245, 245, 245))
        surface.blit(n_txt, n_txt.get_rect(center=normal_rect.center))

        h_hover = hard_rect.collidepoint(mouse_pos)
        pygame.draw.rect(surface, (130, 45, 45) if h_hover else (85, 35, 35), hard_rect, border_radius=8)
        pygame.draw.rect(surface, (255, 110, 110) if h_hover else (180, 75, 75), hard_rect, width=2, border_radius=8)
        h_txt = self.font.render("ПАПИЧ", True, (245, 245, 245))
        surface.blit(h_txt, h_txt.get_rect(center=hard_rect.center))

        cancel_rect = pygame.Rect(panel_rect.centerx - 110, panel_rect.bottom - 54, 220, 40)
        c_hover = cancel_rect.collidepoint(mouse_pos)
        pygame.draw.rect(surface, (75, 75, 95) if c_hover else (42, 42, 54), cancel_rect, border_radius=8)
        pygame.draw.rect(surface, (255, 215, 0) if c_hover else (110, 110, 130), cancel_rect, width=2, border_radius=8)
        c_txt = self.font_small.render("Отмена [ESC]", True, (235, 235, 240))
        surface.blit(c_txt, c_txt.get_rect(center=cancel_rect.center))

        return {"normal": normal_rect, "hard": hard_rect, "cancel": cancel_rect}
    
    def _wrap_text(self, text, font, max_width):
        words = text.split(" ")
        lines = []
        current_line = ""
        for word in words:
            test_line = f"{current_line} {word}".strip()
            if font.size(test_line)[0] <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        if current_line:
            lines.append(current_line)
        return lines

    def draw_upgrade_selection(self, screen, upgrades, upgrade_manager, mouse_pos=None):
        if mouse_pos is None:
            mouse_pos = pygame.mouse.get_pos()

        w, h = screen.get_size()

        overlay = pygame.Surface((w, h), pygame.SRCALPHA)
        overlay.fill((10, 12, 18, 195))
        screen.blit(overlay, (0, 0))

        title_font = getattr(self, "title_font", None) or getattr(self, "font_large", None) or pygame.font.SysFont("arial", 42, bold=True)
        font_med = getattr(self, "font_medium", None) or getattr(self, "font", None) or pygame.font.SysFont("arial", 24, bold=True)
        font_small = getattr(self, "font_small", None) or pygame.font.SysFont("arial", 18)

        title_surf = title_font.render("ВЫБЕРИ УЛУЧШЕНИЕ", True, (245, 245, 250))
        screen.blit(title_surf, title_surf.get_rect(center=(w // 2, int(h * 0.13))))

        heal_surf = font_small.render("Выбор любого улучшения восстанавливает +3 HP", True, (110, 235, 145))
        screen.blit(heal_surf, heal_surf.get_rect(center=(w // 2, int(h * 0.19))))

        card_w = min(330, int(w * 0.36))
        card_h = min(430, int(h * 0.62))
        gap = max(36, int(w * 0.05))

        count = len(upgrades)
        total_w = count * card_w + max(0, count - 1) * gap
        start_x = (w - total_w) // 2
        card_y = (h - card_h) // 2 + 20

        card_rects = []
        hovered_upgrade = None

        for idx, upg in enumerate(upgrades):
            cx = start_x + idx * (card_w + gap)
            rect = pygame.Rect(cx, card_y, card_w, card_h)
            is_hovered = rect.collidepoint(mouse_pos)
            if is_hovered:
                hovered_upgrade = upg
            card_rects.append((rect, upg))

            meta = RARITY_META.get(upg.rarity, RARITY_META["common"])
            rarity_color = meta["color"]
            border_color = (255, 255, 255) if is_hovered else meta["border"]
            bg_color = (34, 38, 50) if is_hovered else (24, 27, 36)

            if is_hovered:
                glow_rect = rect.inflate(10, 10)
                pygame.draw.rect(screen, rarity_color, glow_rect, width=2, border_radius=18)

            pygame.draw.rect(screen, bg_color, rect, border_radius=14)
            pygame.draw.rect(screen, border_color, rect, width=3, border_radius=14)

            header_rect = pygame.Rect(rect.x + 3, rect.y + 3, rect.width - 6, 36)
            pygame.draw.rect(
                screen,
                (36, 40, 52),
                header_rect,
                border_top_left_radius=11,
                border_top_right_radius=11,
            )
            rarity_surf = font_small.render(meta["label"].upper(), True, rarity_color)
            screen.blit(rarity_surf, rarity_surf.get_rect(center=header_rect.center))

            icon_size = 76
            icon_surf = upgrade_manager.get_icon(upg, size=(icon_size, icon_size))
            icon_rect = icon_surf.get_rect(center=(rect.centerx, rect.y + 92))
            screen.blit(icon_surf, icon_rect)

            name_lines = self._wrap_text(upg.name, font_med, card_w - 32)
            cur_y = icon_rect.bottom + 18
            for line in name_lines[:2]:
                name_surf = font_med.render(line, True, (250, 250, 255))
                screen.blit(name_surf, name_surf.get_rect(centerx=rect.centerx, top=cur_y))
                cur_y += name_surf.get_height() + 4

            cur_y += 8
            stat_lines = self._wrap_text(upg.stat_text, font_small, card_w - 50)
            if not stat_lines:
                stat_lines = [upg.stat_text]

            line_h = font_small.get_height()
            stat_box_h = max(38, len(stat_lines) * (line_h + 4) + 12)
            stat_box = pygame.Rect(rect.x + 18, cur_y, card_w - 36, stat_box_h)
            pygame.draw.rect(screen, (18, 20, 28), stat_box, border_radius=8)
            pygame.draw.rect(screen, meta["border"], stat_box, width=1, border_radius=8)

            total_stat_text_h = len(stat_lines) * line_h + (len(stat_lines) - 1) * 4
            stat_text_y = stat_box.centery - total_stat_text_h // 2
            for s_line in stat_lines:
                stat_surf = font_small.render(s_line, True, rarity_color)
                screen.blit(stat_surf, stat_surf.get_rect(centerx=stat_box.centerx, top=stat_text_y))
                stat_text_y += line_h + 4
                
            cur_y = stat_box.bottom + 10
            desc_lines = self._wrap_text(upg.description, font_small, card_w - 36)
            max_desc_y = rect.bottom - 38
            for line in desc_lines:
                desc_surf = font_small.render(line, True, (195, 200, 212))
                if cur_y + desc_surf.get_height() > max_desc_y:
                    break
                screen.blit(desc_surf, desc_surf.get_rect(centerx=rect.centerx, top=cur_y))
                cur_y += desc_surf.get_height() + 3

            hint_color = (255, 255, 255) if is_hovered else (140, 148, 165)
            hint_surf = font_small.render(f"[{idx + 1}] Выбрать", True, hint_color)
            screen.blit(hint_surf, hint_surf.get_rect(centerx=rect.centerx, bottom=rect.bottom - 14))

        upgrade_manager.update_hover_sound(hovered_upgrade, loop=True)
        return card_rects