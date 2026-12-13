import pygame
import os
import sys
import random
import cv2
import ctypes

from player import Player
from weapon import BloodParticle
from ui import MapManager, UI
from wave_manager import WaveManager

def on_menu_settings():
    # TODO: открыть экран настроек из главного меню
    print("Главное меню: нажата кнопка Настройки")

def on_pause_settings():
    # TODO: открыть экран настроек из паузы
    print("Пауза: нажата кнопка Настройки")

def play_game_over_video(screen, video_path):
    if not os.path.exists(video_path):
        print(f"Видео не найдено по пути: {video_path}")
        return
    
    sound_path = os.path.join("assets", "sound", "game_over.mp3")
    if os.path.exists(sound_path):
        pygame.mixer.music.load(sound_path)
        pygame.mixer.music.set_volume(0.4)
        pygame.mixer.music.play()
    
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps <= 0:
        fps = 30
    clock = pygame.time.Clock()

    running_video = True
    while running_video:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame = cv2.transpose(frame)
        frame_surface = pygame.surfarray.make_surface(frame)
        frame_surface = pygame.transform.scale(frame_surface, screen.get_size())

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                cap.release()
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_ESCAPE):
                    running_video = False

        screen.blit(frame_surface, (0, 0))
        pygame.display.flip()
        clock.tick(fps)

    cap.release()
    pygame.mixer.music.stop()

def main():
    pygame.init()
    
    SCREEN_WIDTH = 1440
    SCREEN_HEIGHT = 810
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN | pygame.SCALED)
    pygame.display.set_caption("Auro Farming: The Game")
    
    pygame.mouse.set_visible(True)
    clock = pygame.time.Clock()
    FPS = 60
    
    playlist = [
        os.path.join("assets", "sound", "bg", "track1.ogg"),
        os.path.join("assets", "sound", "bg", "track2.ogg"),
        os.path.join("assets", "sound", "bg", "track3.ogg"),
        os.path.join("assets", "sound", "bg", "track4.ogg"),
        os.path.join("assets", "sound", "bg", "track5.ogg"),
        os.path.join("assets", "sound", "bg", "track6.ogg"),
        os.path.join("assets", "sound", "bg", "track7.ogg"),
        os.path.join("assets", "sound", "bg", "track8.ogg"),
        os.path.join("assets", "sound", "bg", "track9.ogg"),
        os.path.join("assets", "sound", "bg", "track10.ogg"),
        os.path.join("assets", "sound", "bg", "track11.ogg"),
        os.path.join("assets", "sound", "bg", "track12.ogg"),
        os.path.join("assets", "sound", "bg", "track13.ogg"),
        os.path.join("assets", "sound", "bg", "track14.ogg"),
        os.path.join("assets", "sound", "bg", "track15.ogg"),
        os.path.join("assets", "sound", "bg", "track16.ogg"),
        os.path.join("assets", "sound", "bg", "track17.ogg"),
    ]
    random.shuffle(playlist)
    current_track_index = 0
    music_volume = 0.3
    paused_music_volume = 0.1

    def play_next_track():
        nonlocal current_track_index
        if not playlist:
            return
        for _ in range(len(playlist)):
            if current_track_index >= len(playlist):
                random.shuffle(playlist)
                current_track_index = 0
        
            track_path = playlist[current_track_index]
            current_track_index += 1
            
            if os.path.exists(track_path):
                try:
                    pygame.mixer.music.load(track_path)
                    target_volume = paused_music_volume if paused else music_volume
                    pygame.mixer.music.set_volume(target_volume)
                    pygame.mixer.music.play()
                    return
                except pygame.error:
                    pass
                
    def start_gameplay_music():
        if not pygame.mixer.music.get_busy():
            play_next_track()
        else:
            pygame.mixer.music.set_volume(music_volume)

    def pause_gameplay_music():
        if pygame.mixer.music.get_busy():
            pygame.mixer.music.set_volume(paused_music_volume)

    def stop_gameplay_music():
        pygame.mixer.music.stop()

    pygame.mixer.music.set_endevent(pygame.USEREVENT)
    
    WORLD_WIDTH = 2500
    WORLD_HEIGHT = 2500
    
    all_sprites = pygame.sprite.Group()
    bullets_group = pygame.sprite.Group()
    enemies_group = pygame.sprite.Group()
    particles_group = pygame.sprite.Group()
    
    player = Player(1250, 1250)
    all_sprites.add(player)
    
    map_manager = MapManager(WORLD_WIDTH, WORLD_HEIGHT, tile_size=100)
    ui = UI(SCREEN_WIDTH, SCREEN_HEIGHT)
    wave_manager = WaveManager()
    
    def reset_run_state():
        nonlocal player, wave_manager
        all_sprites.empty()
        bullets_group.empty()
        enemies_group.empty()
        particles_group.empty()
        
        player = Player(1250, 1250)
        all_sprites.add(player)
        wave_manager = WaveManager()
    
    def start_new_run():
        nonlocal game_state, paused
        reset_run_state()
        paused = False
        game_state = "playing"
        pygame.mouse.set_visible(False)
        play_next_track()

    def return_to_main_menu():
        nonlocal game_state, paused
        paused = False
        game_state = "menu"
        reset_run_state()
        stop_gameplay_music()
        pygame.mouse.set_visible(True)
    
    crosshair_img = pygame.image.load(os.path.join("assets", "sprites", "crosshair.png")).convert_alpha()
    crosshair_img = pygame.transform.scale(crosshair_img, (32, 32))
    
    game_state = "menu"
    paused = False
    menu_buttons = {}
    pause_buttons = {}
    
    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.USEREVENT and game_state == "playing":
                play_next_track()

            if game_state == "menu":
                if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                    start_new_run()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    pos = event.pos
                    if menu_buttons.get("play") and menu_buttons["play"].collidepoint(pos):
                        start_new_run()
                    elif menu_buttons.get("settings") and menu_buttons["settings"].collidepoint(pos):
                        on_menu_settings()
                    elif menu_buttons.get("quit") and menu_buttons["quit"].collidepoint(pos):
                        running = False

            elif game_state == "playing":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        paused = not paused
                        pygame.mouse.set_visible(paused)
                        if paused:
                            pause_gameplay_music()
                        else:
                            start_gameplay_music()
                    elif not paused and event.key == pygame.K_SPACE and wave_manager.between_waves:
                        wave_manager.start_next_wave()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and paused:
                    pos = event.pos
                    if pause_buttons.get("resume") and pause_buttons["resume"].collidepoint(pos):
                        paused = False
                        pygame.mouse.set_visible(False)
                        start_gameplay_music()
                    elif pause_buttons.get("settings") and pause_buttons["settings"].collidepoint(pos):
                        on_pause_settings()
                    elif pause_buttons.get("menu") and pause_buttons["menu"].collidepoint(pos):
                        return_to_main_menu()
                        
        if game_state == "menu":
            pygame.mouse.set_visible(True)
            menu_buttons = ui.draw_main_menu(screen)
            pygame.display.flip()
            continue
                
        if not paused:
            pygame.mouse.set_visible(False)
            player.update(bullets_group)
            bullets_group.update()
            
            player.rect.clamp_ip(pygame.Rect(0, 0, WORLD_WIDTH, WORLD_HEIGHT))
            player.x = float(player.rect.centerx)
            player.y = float(player.rect.centery)
            
            offset_x = player.rect.centerx - SCREEN_WIDTH // 2
            offset_y = player.rect.centery - SCREEN_HEIGHT // 2
            
            wave_manager.update(dt, enemies_group, WORLD_WIDTH, WORLD_HEIGHT, offset_x, offset_y, SCREEN_WIDTH, SCREEN_HEIGHT)
            enemies_group.update(player)
            particles_group.update()
            
            hits = pygame.sprite.groupcollide(enemies_group, bullets_group, False, True)
            for enemy, hit_bullets in hits.items():
                if not enemy.is_dead:
                    for b in hit_bullets:
                        enemy.take_damage(b.damage)
                        for _ in range(random.randint(4, 6)):
                            particles_group.add(BloodParticle(enemy.rect.centerx, enemy.rect.centery))
                            
            for enemy in enemies_group:
                if not enemy.is_dead and player.rect.colliderect(enemy.rect.inflate(-30, -30)):
                    if player.invulnerable_timer == 0:
                        player.take_damage(enemy.damage)
                        for _ in range(random.randint(3, 5)):
                            particles_group.add(BloodParticle(player.rect.centerx, player.rect.centery))
                    break
        
            if player.hp <= 0:
                video_file = os.path.join("assets", "video", "game_over.mp4")
                play_game_over_video(screen, video_file)
                pygame.quit()
                ctypes.windll.user32.MessageBoxW(0, "ПАДИ НИЦ!!! СКЛОНИСЬ СМЕРД!!!", "Казуал: поражение", 0x10)
                sys.exit()
        
            if player.shake_timer > 0:
                offset_x += random.randint(-2, 2)
                offset_y += random.randint(-2, 2)
        else:
            pygame.mouse.set_visible(True)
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
            
        for enemy in enemies_group:
            enemy.draw(screen, offset_x, offset_y)
        
        for bullet in bullets_group:
            bullet.draw(screen, offset_x, offset_y)
            
        for particle in particles_group:
            particle.draw(screen, offset_x, offset_y)
        
        original_center = player.rect.center
        player.rect.center = (original_center[0] - offset_x, original_center[1] - offset_y)
        player.draw_weapon(screen)
        player.rect.center = original_center
        
        ui.draw(screen, player)
        ui.draw_wave_info(screen, wave_manager)
        
        if paused:
            pause_buttons = ui.draw_pause_menu(screen)
        else:
            mouse_pos = pygame.mouse.get_pos()
            crosshair_rect = crosshair_img.get_rect(center=mouse_pos)
            screen.blit(crosshair_img, crosshair_rect)
            
        pygame.display.flip()
        
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()