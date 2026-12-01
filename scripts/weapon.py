import pygame
import os
import math

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, angle):
        super().__init__()
        sprite_size = (16, 8)
        self.image = None
        
        sprites_dir = os.path.join("assets", "sprites")
        if os.path.exists(sprites_dir):
            for fname in os.listdir(sprites_dir):
                if "AK 47_Bullet" in fname.lower() and fname.lower().endswith(".png"):
                    try:
                        img = pygame.image.load(
                            os.path.join(sprites_dir, fname)
                        ).convert_alpha()
                        self.image = pygame.transform.scale(img, sprite_size)
                        break
                    except pygame.error:
                        pass
                    
        if self.image is None:
            self.image = pygame.Surface(sprite_size, pygame.SRCALPHA)
            self.image.fill((255, 215, 0))
        
        angle_deg = -math.degrees(angle)
        self.image = pygame.transform.rotate(self.image, angle_deg)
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