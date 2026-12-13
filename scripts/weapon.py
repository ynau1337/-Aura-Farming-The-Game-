import pygame
import os
import math
import random

def add_outline(image, outline_color=(0, 0, 0), thickness=2):
    mask = pygame.mask.from_surface(image)
    outline_points = mask.outline()
    
    w, h = image.get_size()
    outlined_surf = pygame.Surface((w + thickness * 2, h + thickness * 2), pygame.SRCALPHA)
    
    if len(outline_points) > 1:
        for dx in range(-thickness, thickness + 1):
            for dy in range(-thickness, thickness + 1):
                if dx != 0 or dy != 0:
                    shifted_points = [(x + thickness + dx, y + thickness + dy) for x, y in outline_points]
                    pygame.draw.polygon(outlined_surf, outline_color, shifted_points)
                    
    outlined_surf.blit(image, (thickness, thickness))
    return outlined_surf

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, angle, damage=1, pierce=0):
        super().__init__()
        self.damage = damage
        self.pierce_left = max(0, int(pierce))
        self.hit_enemies = set()
        
        sprite_size = (16, 8)
        base_image = None
        
        sprites_dir = os.path.join("assets", "sprites")
        if os.path.exists(sprites_dir):
            for fname in os.listdir(sprites_dir):
                if "AK 47_Bullet" in fname.lower() and fname.lower().endswith(".png"):
                    try:
                        img = pygame.image.load(
                            os.path.join(sprites_dir, fname)
                        ).convert_alpha()
                        base_image = pygame.transform.scale(img, sprite_size)
                        break
                    except pygame.error:
                        pass
                    
        if base_image is None:
            base_image = pygame.Surface(sprite_size, pygame.SRCALPHA)
            base_image.fill((255, 215, 0))
            
        outlined_image = add_outline(base_image, outline_color=(0, 0, 0), thickness=2)
        
        angle_deg = -math.degrees(angle)
        self.image = pygame.transform.rotate(outlined_image, angle_deg)
        self.rect = self.image.get_rect(center=(x, y))
        
        self.x = float(x)
        self.y = float(y)
        self.speed = 11.0
        
        self.dx = math.cos(angle) * self.speed
        self.dy = math.sin(angle) * self.speed
        
        self.history = []
        
    def update(self):
        self.x += self.dx
        self.y += self.dy
        self.rect.center = (round(self.x), round(self.y))
        
        self.history.append((self.x, self.y))
        if len(self.history) > 6:
            self.history.pop(0)
        
        if (
            self.rect.x <= 0
            or self.rect.x >= 2500
            or self.rect.y <= 0
            or self.rect.y >= 2500
        ):
            self.kill()
            
    def draw(self, surface, offset_x, offset_y):
        for i, pos in enumerate(self.history):
            radius = int(1 +  (i / len(self.history)) * 3) if len(self.history) > 0 else 1
            trail_x = pos[0] - offset_x
            trail_y = pos[1] - offset_y
            pygame.draw.circle(surface, (255, 200, 100), (int(trail_x), int(trail_y)), radius)
        screen_pos = self.rect.topleft - pygame.math.Vector2(offset_x, offset_y)
        surface.blit(self.image, screen_pos)
        
class BloodParticle(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.size = random.randint(4, 8)
        self.image = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        
        pygame.draw.circle(self.image, (210, 20, 20), (self.size, self.size), self.size)
        
        self.rect = self.image.get_rect(center=(x, y))
        self.x = float(x)
        self.y = float(y)
        
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(2.0, 5.0)
        self.dx = math.cos(angle) * speed
        self.dy = math.sin(angle) * speed
        
        self.lifetime = random.randint(12, 20)
        
    def update(self):
        self.x += self.dx
        self.y += self.dy
        self.rect.center = (round(self.x), round(self.y))
        
        self.dx *= 0.8
        self.dy *= 0.8
        
        self.lifetime -= 1
        if self.lifetime <= 0:
            self.kill()
    
    def draw(self, surface, offset_x, offset_y):
        screen_pos = self.rect.topleft - pygame.math.Vector2(offset_x, offset_y)
        surface.blit(self.image, screen_pos)