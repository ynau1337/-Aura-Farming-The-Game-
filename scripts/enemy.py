import pygame
import os
import math

class Enemy(pygame.sprite.Sprite):
    death_sound = None
    def __init__(self, x, y, folder_name, hp=3, speed=2.0, damage=1, size=(80, 80), has_head=False, head_size=None, head_offset=(0, 0), hitbox_size=None):
        super().__init__()
        self.sprites_dir = os.path.join("assets", "enemy", folder_name)
        self.size = size
        self.has_head = has_head
        self.head_size = head_size
        self.head_offset = head_offset
        
        if Enemy.death_sound is None:
            sound_path = os.path.join("assets", "sound", "death.mp3")
            if os.path.exists(sound_path):
                try:
                    Enemy.death_sound = pygame.mixer.Sound(sound_path)
                    Enemy.death_sound.set_volume(0.5)
                except pygame.error:
                    Enemy.death_sound = False
            else:
                Enemy.death_sound = False
        
        self.max_hp = hp
        self.hp = hp
        self.speed = speed
        self.damage = damage
        
        self.frames = self.load_walk_frames(folder_name)
        self.anim_index = 0
        self.anim_timer = pygame.time.get_ticks()
        self.anim_speed = 90
        
        self.image = self.frames[0] if self.frames else pygame.Surface(size, pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(x, y))
        
        hb_w, hb_h = hitbox_size if hitbox_size is not None else size
        self.hitbox = pygame.Rect(0, 0, hb_w, hb_h)
        self.hitbox.center = self.rect.center
        
        self.head_image = None
        if self.has_head:
            self.load_head(folder_name)
            
        self.x = float(x)
        self.y = float(y)
        self.fancing_left = False
        self.is_dead = False
    
    def load_walk_frames(self, folder_name):
        frames = []
        if not os.path.exists(self.sprites_dir):
            surf = pygame.Surface(self.size, pygame.SRCALPHA)
            surf.fill((200, 50, 50))
            return [surf]
        for filename in sorted(os.listdir(self.sprites_dir)):
            if filename.lower().endswith(".png") and "head" not in filename.lower():
                path = os.path.join(self.sprites_dir, filename)
                try:
                    img = pygame.image.load(path).convert_alpha()
                    img = pygame.transform.scale(img, self.size)
                    frames.append(img)
                except pygame.error:
                    pass
        if not frames:
            surf = pygame.Surface(self.size, pygame.SRCALPHA)
            surf.fill((200, 50, 50))
            frames = [surf]
        return frames
    
    def load_head(self, folder_name):
        for filename in sorted(os.listdir(self.sprites_dir)):
            if "head" in filename.lower() and filename.lower().endswith(".png"):
                path = os.path.join(self.sprites_dir, filename)
                try:
                    img = pygame.image.load(path).convert_alpha()
                    if isinstance(self.head_size, tuple):
                        target_size = self.head_size
                    elif isinstance(self.head_size, (int, float)):
                        target_size = (int(self.size[0] * self.head_size), int(self.size[1] * self.head_size))
                    else:
                        target_size = (int(self.size[0] * 0.65), int(self.size[1] * 0.65))
                    self.head_image = pygame.transform.scale(img, target_size)
                    break
                except pygame.error:
                    pass
                
    def update(self, player):
        if self.is_dead:
            return
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.hypot(dx, dy)
        if dist > 0:
            self.x += (dx / dist) * self.speed
            self.y += (dy / dist) * self.speed
            self.fancing_left = dx < 0
        self.rect.center = (round(self.x), round(self.y))
        self.animate()
        
        self.rect.center = (round(self.x), round(self.y))
        self.hitbox.center = self.rect.center
        
    def take_damage(self, amount):
        if self.is_dead:
            return 
        self.hp -= amount
        if self.hp <= 0:
            self.hp = 0
            self.is_dead = True
            
            if Enemy.death_sound:
                Enemy.death_sound.play()
                
            self.kill()
            
    def animate(self):
        if len(self.frames) <= 1:
            return
        now = pygame.time.get_ticks()
        if now - self.anim_timer < self.anim_speed:
            return
        self.anim_timer = now
        self.anim_index = (self.anim_index + 1) % len(self.frames)
        
    def draw(self, surface, offset_x, offset_y):
        if not self.frames:
            return
        
        current_frame = self.frames[self.anim_index % len(self.frames)]
        if self.fancing_left:
            current_frame = pygame.transform.flip(current_frame, True, False)
            
        screen_pos = self.rect.topleft - pygame.math.Vector2(offset_x, offset_y)
        surface.blit(current_frame, screen_pos)
        
        if self.head_image:
            head_frame = self.head_image
            if self.fancing_left:
                head_frame = pygame.transform.flip(head_frame, True, False)
            
            offset_x_head, offset_y_head = self.head_offset    
            head_x = screen_pos.x + (self.size[0] - head_frame.get_width()) // 2 + offset_x_head
            head_y = screen_pos.y - int(head_frame.get_height() * 0.45) + offset_y_head
            surface.blit(head_frame, (head_x, head_y))
            
class Enemy1(Enemy):
    def __init__(self, x, y):
        super().__init__(x, y, "enemy 1", hp=2, speed=3, damage=1, size=(80, 80), has_head=False, hitbox_size=(60, 60))
        
class Enemy2(Enemy):
    def __init__(self, x, y):
        super().__init__(x, y, "enemy 2", hp=1.5, speed=4, damage=1, size=(60, 60), has_head=False, hitbox_size=(40, 40))

class Enemy3(Enemy):
    def __init__(self, x, y):
        super().__init__(x, y, "enemy 3", hp=3, speed=3, damage=1, size=(120, 80), has_head=False, hitbox_size=(100, 60))

class Enemy4(Enemy):
    def __init__(self, x, y):
        super().__init__(x, y, "enemy 4", hp=5, speed=2.5, damage=2, size=(80, 80), has_head=False, hitbox_size=(60, 60))
        
class Enemy5(Enemy):
    def __init__(self, x, y):
        super().__init__(x, y, "enemy 5", hp=5, speed=3.5, damage=1, size=(80, 80), has_head=True, head_size=(80, 80), hitbox_size=(60, 60))
        
class Enemy6(Enemy):
    def __init__(self, x, y):
        super().__init__(x, y, "enemy 6", hp=6, speed=3, damage=2, size=(80, 80), has_head=True, head_size=(85, 85), hitbox_size=(60, 80))
    
class Enemy7(Enemy):
    def __init__(self, x, y):
        super().__init__(x, y, "enemy 7", hp=4, speed=4.5, damage=3, size=(80, 80), has_head=True, head_size=(90, 90), hitbox_size=(60, 80))
        
class Enemy8(Enemy):
    def __init__(self, x, y):
        super().__init__(x, y, "enemy 8", hp=12, speed=2, damage=4, size=(220, 220), has_head=True, head_size=(120, 120), head_offset=(0,40), hitbox_size=(100, 100))