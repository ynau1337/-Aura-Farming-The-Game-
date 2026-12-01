import pygame
import os
import math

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
    def __init__(self, x, y, angle):
        super().__init__()
        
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
        self.speed = 12.0
        
        self.dx = math.cos(angle) * self.speed
        self.dy = math.sin(angle) * self.speed
        
    def update(self):
        self.x += self.dx
        self.y += self.dy
        self.rect.center = (round(self.x), round(self.y))
        
        if (
            self.rect.x < -200
            or self.rect.x > 2700
            or self.rect.y < -200
            or self.rect.y > 2700
        ):
            self.kill()