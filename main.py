import pygame
import sys

from player import Player
from ui import MapManager

def main():
    pygame.init()
    
    SCREEN_WIDTH = 800
    SCREEN_HEIGHT = 600
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    SCREEN_WIDTH, SCREEN_HEIGHT = screen.get_size()
    pygame.display.set_caption("Auro Farming: The Game")
    clock = pygame.time.Clock()
    FPS = 60
    
    WORLD_WIDTH = 2500
    WORLD_HEIGHT = 2500
    
    all_sprites = pygame.sprite.Group()
    bullets_group = pygame.sprite.Group()
    
    player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
    all_sprites.add(player)
    
    map_manager = MapManager(WORLD_WIDTH, WORLD_HEIGHT, tile_size=100)
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
            
        player.update(bullets_group)
        bullets_group.update()
        
        player.rect.clamp_ip(pygame.Rect(0, 0, WORLD_WIDTH, WORLD_HEIGHT))
        player.x = float(player.rect.centerx)
        player.y = float(player.rect.centery)
        
        offset_x = player.rect.centerx - SCREEN_WIDTH // 2
        offset_y = player.rect.centery - SCREEN_HEIGHT // 2
        
        screen.fill((30, 30, 30))
        map_manager.draw(screen, offset_x, offset_y, SCREEN_WIDTH, SCREEN_HEIGHT)
        
        tile_size = 100
        start_x = int(offset_x // tile_size) * tile_size
        start_y = int(offset_y // tile_size) * tile_size
        for x in range(start_x, start_x + SCREEN_WIDTH + tile_size, tile_size):
            pygame.draw.line(screen, (45, 55, 45), (x - offset_x, 0), (x - offset_x, SCREEN_HEIGHT))
        for y in range(start_y, start_y + SCREEN_HEIGHT + tile_size, tile_size):
            pygame.draw.line(screen, (45, 55, 45), (0, y - offset_y), (SCREEN_WIDTH, y - offset_y))
            
        border_rect = pygame.Rect(-offset_x, -offset_y, WORLD_WIDTH, WORLD_HEIGHT)
        pygame.draw.rect(screen, (200, 50, 50), border_rect, 4)
        
        for sprite in all_sprites:
            screen_pos = sprite.rect.topleft - pygame.math.Vector2(offset_x, offset_y)
            screen.blit(sprite.image, screen_pos)
        
        for bullet in bullets_group:
            screen_pos = bullet.rect.topleft - pygame.math.Vector2(offset_x, offset_y)
            screen.blit(bullet.image, screen_pos)
        
        original_center = player.rect.center
        player.rect.center = (original_center[0] - offset_x, original_center[1] - offset_y)
        player.draw_weapon(screen)
        player.rect.center = original_center
        
        pygame.display.flip()
        clock.tick(FPS)
        
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()