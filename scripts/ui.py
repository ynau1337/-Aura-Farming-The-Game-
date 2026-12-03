import pygame
import os
import random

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