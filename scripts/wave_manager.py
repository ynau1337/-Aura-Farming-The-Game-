import pygame
import os
import random
from enemy import Enemy1, Enemy2, Enemy3, Enemy4, Enemy5, Enemy6, Enemy7, Enemy8


DIFFICULTY_PROFILES = {
    "normal": {
        "hp_mult": 1.0,
        "damage_mult": 1.0,
        "speed_mult": 1.0,
        "duration_bonus": 0.0,
        "wave20_duration_bonus": 0.0,
    },
    "hard": {
        "hp_mult": 1.5,
        "damage_mult": 1.5,
        "speed_mult": 1.2,
        "duration_bonus": 10.0,
        "wave20_duration_bonus": 15.0,
    },
}

class WaveManager:
    def __init__(self, difficulty="normal"):
        self.all_enemies = [Enemy1, Enemy2, Enemy3, Enemy4, Enemy5, Enemy6, Enemy7, Enemy8]
        self.max_waves = 20
        self.current_wave = 1
        self.difficulty = difficulty if difficulty in DIFFICULTY_PROFILES else "normal"
        
        self.wave_active = True
        self.between_waves = False
        self.victory = False
        
        self.wave_timer = 0.0
        self.wave_duration = 30.0
        
        self.spawn_timer = 0.0
        self.spawn_interval = 1.6
        
        self.active_pool = []
        self.active_weights = []
        
        sound_path = os.path.join("assets", "sound", "spawn.mp3")
        try:
            self.spawn_sound = pygame.mixer.Sound(sound_path)
            self.spawn_sound.set_volume(0.2)
        except (pygame.error, FileNotFoundError):
            self.spawn_sound = None
            
        clear_sound_path = os.path.join("assets", "sound", "win_wake.mp3")
        try:
            self.wave_clear_sound = pygame.mixer.Sound(clear_sound_path)
            self.wave_clear_sound.set_volume(0.5)
        except (pygame.error, FileNotFoundError):
            self.wave_clear_sound = None
        
        self.setup_wave(self.current_wave)
    
    def setup_wave(self, wave_num):
        self.current_wave = wave_num
        self.wave_active = True
        self.between_waves = False
        self.wave_timer = 0.0
        
        profile = DIFFICULTY_PROFILES[self.difficulty]
        self.wave_duration = 30.0 + (wave_num - 1) * 2.0 + profile["duration_bonus"]
        self.spawn_interval = max(0.45, 1.6 - (wave_num - 1) * 0.06)
        
        if wave_num <=16:
            unlocked = (wave_num + 1) // 2
            self.active_pool = self.all_enemies[:unlocked]
            
            if wave_num % 2 == 1 and unlocked > 1:
                old_weight = 50.0 / (unlocked - 1)
                self.active_weights = [old_weight] * (unlocked - 1) + [50.0]
            else:
                self.active_weights = [1.0] * unlocked
                
        elif wave_num <= 19:
            self.active_pool = self.all_enemies
            self.active_weights = [1.0] * len(self.all_enemies)
            
        else:
            self.wave_duration = 70.0 + profile["wave20_duration_bonus"]
            self.spawn_interval = 0.4
            self.active_pool = list(self.all_enemies)
            self.active_weights = [1.0] * len(self.all_enemies)
            
    def update(self, dt, enemies_group, world_w, world_h, offset_x, offset_y, screen_w, screen_h):
        if not self.wave_active:
            return
        
        self.wave_timer += dt
        if self.wave_timer >= self.wave_duration:
            self.end_wave(enemies_group)
            return
        
        self.spawn_timer += dt
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_timer = 0.0
            self.spawn_enemy(enemies_group, world_w, world_h, offset_x, offset_y, screen_w, screen_h)
    
    def spawn_enemy(self, enemies_group, world_w, world_h, offset_x, offset_y, screen_w, screen_h):
        enemy_cls = random.choices(self.active_pool, weights=self.active_weights, k=1)[0]
        
        margin = 60
        side = random.choice(["top", "bottom", "left", "right"])
        
        if side == "top":
            x = random.randint(int(offset_x), int(offset_x + screen_w))
            y = offset_y - margin
        elif side == "bottom":
            x = random.randint(int(offset_x), int(offset_x + screen_w))
            y = offset_y + screen_h + margin
        elif side == "left":
            x = offset_x - margin
            y = random.randint(int(offset_y), int(offset_y + screen_h))
        else:
            x = offset_x + screen_w + margin
            y = random.randint(int(offset_y), int(offset_y + screen_h))
            
        x = max(50, min(x, world_w - 50))
        y = max(50, min(y, world_h - 50))
        
        enemy = enemy_cls(x, y)
        profile = DIFFICULTY_PROFILES[self.difficulty]
        enemy.max_hp = enemy.max_hp * profile["hp_mult"]
        enemy.hp = enemy.max_hp
        enemy.damage = round(enemy.damage * profile["damage_mult"], 2)
        enemy.speed = enemy.speed * profile["speed_mult"]

        if self.current_wave >= 20:
            hp_mult = 5.0
            enemy.max_hp = enemy.max_hp * hp_mult
            enemy.hp = enemy.hp * hp_mult

        enemies_group.add(enemy)
        
        if self.spawn_sound:
            self.spawn_sound.play()
    
    def end_wave(self, enemies_group):
        self.wave_active = False
        enemies_group.empty()
        
        if self.wave_clear_sound:
            self.wave_clear_sound.play()
            
        if self.current_wave >= self.max_waves:
            self.victory = True
        else:
            self.between_waves = True
            
    def start_next_wave(self):
        if self.current_wave < self.max_waves:
            self.setup_wave(self.current_wave + 1)