import pygame
import os
import sys
import random
import cv2
import ctypes
import json
import webbrowser

from player import Player
from weapon import BloodParticle
from ui import MapManager, UI
from wave_manager import WaveManager
from enemy import Enemy
from upgrades import UpgradeManager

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
    
def find_project_root():
    start_dir = os.path.dirname(os.path.abspath(__file__))
    current = start_dir
    for _ in range(4):
        if os.path.isdir(os.path.join(current, "assets")):
            return current
        parent = os.path.dirname(current)
        if parent == current:
            break
        current = parent
    return start_dir

def main():
    pygame.init()
    
    project_root = find_project_root()
    os.chdir(project_root)
    
    music_volume = 0.5
    sfx_volume = 1.0
    fullscreen = True
    
    settings_path = os.path.join(project_root, "settings.json")
    
    def clamp01(val, default):
        if isinstance(val, (int, float)) and not isinstance(val, bool):
            return max(0.0, min(1.0, float(val)))
        return default

    def load_settings():
        nonlocal music_volume, sfx_volume, fullscreen
        if not os.path.exists(settings_path):
            return
        try:
            with open(settings_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                music_volume = clamp01(data.get("music_volume"), 0.5)
                sfx_volume = clamp01(data.get("sfx_volume"), 1.0)
                if isinstance(data.get("fullscreen"), bool):
                    fullscreen = data["fullscreen"]
        except (OSError, json.JSONDecodeError, ValueError):
            pass

    def save_settings():
        payload = {
            "music_volume": round(music_volume, 4),
            "sfx_volume": round(sfx_volume, 4),
            "fullscreen": bool(fullscreen),
        }
        try:
            with open(settings_path, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2, ensure_ascii=False)
        except OSError:
            pass

    load_settings()
    
    SCREEN_WIDTH = 1440
    SCREEN_HEIGHT = 810
    mode_flags = pygame.FULLSCREEN | pygame.SCALED if fullscreen else 0
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), mode_flags)
    pygame.display.set_caption("Aura Farming: The Game")
    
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
    
    menu_tracks = [
        os.path.join("assets", "sound", "menu_bg1.ogg"),
        os.path.join("assets", "sound", "menu_bg2.ogg"),
        os.path.join("assets", "sound", "menu_bg3.ogg"),
    ]
    selected_menu_track = 0
    
    social_links = {
        "social_github": "https://github.com/ynau1337/-Aura-Farming-The-Game-",
        "social_telegram": "https://t.me/freaKovat66",
        "social_donate": "https://www.donationalerts.com/r/freakovat66",
    }
    
    game_state = "menu"
    paused = False
    settings_open = False
    settings_return_to = "menu"
    active_slider = None
    
    confirm_menu_open = False
    confirm_buttons = {}
    hovered_ui_id = None
    
    difficulty = "normal"
    difficulty_dialog_open = False
    difficulty_buttons = {}

    def open_confirm_menu():
        nonlocal confirm_menu_open
        confirm_menu_open = True
        pygame.mouse.set_visible(True)

    def close_confirm_menu():
        nonlocal confirm_menu_open
        confirm_menu_open = False
        pygame.mouse.set_visible(True)
    
    transition_state = "none"
    transition_alpha = 0.0
    transition_speed = 900.0
    
    def begin_play_transition():
        nonlocal transition_state, transition_alpha, active_slider
        if transition_state != "none":
            return
        active_slider = None
        transition_state = "fade_out"
        transition_alpha = 0.0
        pygame.mouse.set_visible(True)
    
    def get_target_music_volume():
        if game_state == "playing" and (paused or upgrade_manager.is_ducking_music()):
            return music_volume * 0.25
        return music_volume
    
    current_music_volume = music_volume
    
    def apply_music_volume(dt=None):
        nonlocal current_music_volume
        target = get_target_music_volume()
        if dt is None:
            current_music_volume = target
        else:
            speed = 8.0 * dt
            if current_music_volume < target:   
                current_music_volume = min(target, current_music_volume + speed)
            elif current_music_volume > target:
                current_music_volume = max(target, current_music_volume - speed)
        pygame.mixer.music.set_volume(current_music_volume)
        
    def play_menu_music(track_index=None, force_restart=False):
        nonlocal selected_menu_track
        if track_index is not None:
            selected_menu_track = track_index % len(menu_tracks)
        if not menu_tracks:
            return
        track_path = menu_tracks[selected_menu_track]
        if not os.path.exists(track_path):
            return
        try:
            if force_restart or not pygame.mixer.music.get_busy():
                pygame.mixer.music.load(track_path)
                pygame.mixer.music.set_volume(music_volume)
                pygame.mixer.music.play(-1)
            else:
                pygame.mixer.music.set_volume(music_volume)
        except pygame.error:
            pass

    def play_next_track():
        nonlocal current_track_index, current_track_path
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
                    apply_music_volume()
                    pygame.mixer.music.play()
                    current_track_path = track_path
                    return
                except pygame.error:
                    pass
                
    current_track_path = None
    
    def play_random_track():
        nonlocal current_track_path
        if not playlist:
            return
        candidates = [p for p in playlist if os.path.exists(p)]
        if not candidates:
            return
        if len(candidates) > 1 and current_track_path in candidates:
            candidates.remove(current_track_path)
        track_path = random.choice(candidates)
        try:
            pygame.mixer.music.load(track_path)
            apply_music_volume()
            pygame.mixer.music.play()
            current_track_path = track_path
        except pygame.error:
            pass
                
    def set_paused(value):
        nonlocal paused
        paused = value
        pygame.mouse.set_visible(paused)
        apply_music_volume()
                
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
    ui.resize(*screen.get_size())
    wave_manager = WaveManager(difficulty=difficulty)
    
    upgrade_manager = UpgradeManager(
        sfx_volume=sfx_volume,
        pick_sound_file="pick_sound.mpeg",
    )
    choosing_upgrade = False
    upgrade_choices = []
    upgrade_card_rects = []
    
    base_shoot_vol = player.shoot_sound.get_volume() if player.shoot_sound else 0.1
    base_spawn_vol = wave_manager.spawn_sound.get_volume() if wave_manager.spawn_sound else 0.2
    base_clear_vol = wave_manager.wave_clear_sound.get_volume() if wave_manager.wave_clear_sound else 0.5
    Enemy(0, 0, "enemy 1").kill()
    base_death_vol = Enemy.death_sound.get_volume() if Enemy.death_sound else 0.5
    
    def apply_sfx_volume():
        if player.shoot_sound:
            player.shoot_sound.set_volume(base_shoot_vol * sfx_volume)
        if wave_manager.spawn_sound:
            wave_manager.spawn_sound.set_volume(base_spawn_vol * sfx_volume)
        if wave_manager.wave_clear_sound:
            wave_manager.wave_clear_sound.set_volume(base_clear_vol * sfx_volume)
        if Enemy.death_sound:
            Enemy.death_sound.set_volume(base_death_vol * sfx_volume)
        ui.set_sfx_volume(sfx_volume)
        
        upgrade_manager.set_sfx_volume(sfx_volume)
            
    apply_music_volume()        
    apply_sfx_volume()
    if game_state == "menu":
        play_menu_music(selected_menu_track, force_restart=True)
    
    def update_ui_hover(active_rects):
        nonlocal hovered_ui_id
        if transition_state != "none":
            hovered_ui_id = None
            return
        mouse_pos = pygame.mouse.get_pos()
        current_id = None
        for key, rect in active_rects:
            if rect and rect.collidepoint(mouse_pos):
                current_id = key
                break
        if current_id is not None and current_id != hovered_ui_id:
            ui.play_sound("hover")
        hovered_ui_id = current_id
    
    def toggle_fullscreen():
        nonlocal fullscreen, screen
        fullscreen = not fullscreen
        if fullscreen:
            screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN | pygame.SCALED)
        else:
            screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        w, h = screen.get_size()
        ui.resize(w, h)
        save_settings()

    def reset_run_state():
        nonlocal player, wave_manager, choosing_upgrade, upgrade_choices, upgrade_card_rects
        all_sprites.empty()
        bullets_group.empty()
        enemies_group.empty()
        particles_group.empty()

        player = Player(1250, 1250)
        all_sprites.add(player)
        wave_manager = WaveManager(difficulty=difficulty)

        upgrade_manager.reset_run()
        choosing_upgrade = False
        upgrade_choices = []
        upgrade_card_rects = []
        show_no_boss_note = False

        apply_sfx_volume()

    def start_new_run():
        nonlocal game_state, paused, settings_open, confirm_menu_open
        reset_run_state()
        paused = False
        settings_open = False
        confirm_menu_open = False
        game_state = "playing"
        pygame.mouse.set_visible(False)
        play_next_track()

    def return_to_main_menu():
        nonlocal game_state, paused, settings_open, confirm_menu_open, difficulty_dialog_open
        paused = False
        settings_open = False
        confirm_menu_open = False
        difficulty_dialog_open = False
        game_state = "menu"
        reset_run_state()
        stop_gameplay_music()
        pygame.mouse.set_visible(True)
        play_menu_music(selected_menu_track, force_restart=True)

    def open_settings(return_target):
        nonlocal settings_open, settings_return_to, active_slider
        settings_return_to = return_target
        settings_open = True
        active_slider = None
        pygame.mouse.set_visible(True)

    def close_settings():
        nonlocal settings_open, active_slider
        settings_open = False
        active_slider = None
        save_settings()
        if game_state == "playing" and not paused:
            pygame.mouse.set_visible(False)
        else:
            pygame.mouse.set_visible(True)

    def update_slider_from_pos(slider_key, track_rect, mouse_x):
        nonlocal music_volume, sfx_volume
        ratio = (mouse_x - track_rect.x) / max(1, track_rect.width)
        ratio = max(0.0, min(1.0, ratio))
        if slider_key == "music":
            music_volume = ratio
            apply_music_volume()
        elif slider_key == "sfx":
            sfx_volume = ratio
            apply_sfx_volume()
        save_settings()
    
    crosshair_img = pygame.image.load(os.path.join("assets", "sprites", "crosshair.png")).convert_alpha()
    crosshair_img = pygame.transform.scale(crosshair_img, (32, 32))
    
    menu_buttons = {}
    pause_buttons = {}
    settings_controls = {}
    show_no_boss_note = False
    
    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.USEREVENT and game_state == "playing":
                play_next_track()

            if settings_open:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    ui.play_sound("back")
                    close_settings()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    pos = event.pos
                    music_ctrl = settings_controls.get("music")
                    sfx_ctrl = settings_controls.get("sfx")
                    if music_ctrl and music_ctrl["hit"].collidepoint(pos):
                        active_slider = "music"
                        update_slider_from_pos("music", music_ctrl["track"], pos[0])
                    elif sfx_ctrl and sfx_ctrl["hit"].collidepoint(pos):
                        active_slider = "sfx"
                        update_slider_from_pos("sfx", sfx_ctrl["track"], pos[0])
                    elif settings_controls.get("fullscreen") and settings_controls["fullscreen"].collidepoint(pos):
                        ui.play_sound("click")
                        toggle_fullscreen()
                    elif settings_controls.get("back") and settings_controls["back"].collidepoint(pos):
                        ui.play_sound("back")
                        close_settings()
                elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                    active_slider = None
                elif event.type == pygame.MOUSEMOTION and active_slider:
                    ctrl = settings_controls.get(active_slider)
                    if ctrl:
                        update_slider_from_pos(active_slider, ctrl["track"], event.pos[0])
                continue

            if transition_state != "none":
                continue

            if game_state == "menu":
                if difficulty_dialog_open:
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                        ui.play_sound("back")
                        difficulty_dialog_open = False
                    elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        pos = event.pos
                        if difficulty_buttons.get("normal") and difficulty_buttons["normal"].collidepoint(pos):
                            ui.play_sound("click")
                            difficulty = "normal"
                            difficulty_dialog_open = False
                            begin_play_transition()
                        elif difficulty_buttons.get("hard") and difficulty_buttons["hard"].collidepoint(pos):
                            ui.play_sound("click")
                            difficulty = "hard"
                            difficulty_dialog_open = False
                            begin_play_transition()
                        elif difficulty_buttons.get("cancel") and difficulty_buttons["cancel"].collidepoint(pos):
                            ui.play_sound("back")
                            difficulty_dialog_open = False
                    continue
                if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                    ui.play_sound("click")
                    begin_play_transition()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    pos = event.pos
                    clicked_track = False
                    clicked_social = False
                    for s_key, url in social_links.items():
                        s_rect = menu_buttons.get(s_key)
                        if s_rect and s_rect.collidepoint(pos):
                            ui.play_sound("click")
                            webbrowser.open(url)
                            clicked_social = True
                            break
                    if clicked_social:
                        continue
                    for idx in range(3):
                        t_rect = menu_buttons.get(f"menu_track_{idx}")
                        if t_rect and t_rect.collidepoint(pos):
                            ui.play_sound("click")
                            play_menu_music(idx, force_restart=True)
                            clicked_track = True
                            break
                    if clicked_track:
                        continue
                    
                    if menu_buttons.get("play") and menu_buttons["play"].collidepoint(pos):
                        ui.play_sound("click")
                        difficulty_dialog_open = True
                    elif menu_buttons.get("settings") and menu_buttons["settings"].collidepoint(pos):
                        ui.play_sound("click")
                        open_settings("menu")
                    elif menu_buttons.get("quit") and menu_buttons["quit"].collidepoint(pos):
                        ui.play_sound("quit")
                        pygame.time.delay(180)
                        running = False

            elif game_state == "playing":
                if choosing_upgrade:
                    if event.type == pygame.KEYDOWN:
                        picked = None
                        if event.key == pygame.K_1 and len(upgrade_choices) >= 1:
                            picked = upgrade_choices[0]
                        elif event.key == pygame.K_2 and len(upgrade_choices) >= 2:
                            picked = upgrade_choices[1]

                        if picked is not None:
                            upgrade_manager.select_upgrade(picked, player)
                            if getattr(wave_manager, "current_wave", 0) == 19:
                                show_no_boss_note = True
                            choosing_upgrade = False
                            upgrade_choices = []
                            upgrade_card_rects = []
                    elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        picked = None
                        for rect, upg in upgrade_card_rects:
                            if rect.collidepoint(event.pos):
                                picked = upg
                                break

                        if picked is not None:
                            upgrade_manager.select_upgrade(picked, player)
                            if getattr(wave_manager, "current_wave", 0) == 19:
                                show_no_boss_note = True
                            choosing_upgrade = False
                            upgrade_choices = []
                            upgrade_card_rects = []
                    continue
                if confirm_menu_open:
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                        ui.play_sound("click")
                        close_confirm_menu()
                    elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        pos = event.pos
                        if confirm_buttons.get("confirm") and confirm_buttons["confirm"].collidepoint(pos):
                            ui.play_sound("back")
                            return_to_main_menu()
                        elif confirm_buttons.get("cancel") and confirm_buttons["cancel"].collidepoint(pos):
                            ui.play_sound("click")
                            close_confirm_menu()
                    continue

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        ui.play_sound("click")
                        set_paused(not paused)
                    elif not paused:
                        if event.key == pygame.K_SPACE and wave_manager.between_waves:
                            show_no_boss_note = False
                            wave_manager.start_next_wave()
                            player.reset_wave_dashes()
                        elif event.key == pygame.K_r:
                            play_random_track()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and paused:
                    pos = event.pos
                    if pause_buttons.get("resume") and pause_buttons["resume"].collidepoint(pos):
                        ui.play_sound("click")
                        set_paused(False)
                    elif pause_buttons.get("settings") and pause_buttons["settings"].collidepoint(pos):
                        ui.play_sound("click")
                        open_settings("playing")
                    elif pause_buttons.get("menu") and pause_buttons["menu"].collidepoint(pos):
                        ui.play_sound("click")
                        open_confirm_menu()
                        
        if transition_state == "fade_out":
            transition_alpha = min(255.0, transition_alpha + transition_speed * dt)
            if game_state == "menu" and pygame.mixer.music.get_busy():
                pygame.mixer.music.set_volume(music_volume * (1.0 - transition_alpha / 255.0))
            if transition_alpha >= 255.0:
                start_new_run()
                transition_state = "fade_in"
        elif transition_state == "fade_in":
            transition_alpha = max(0.0, transition_alpha - transition_speed * dt)
            if transition_alpha <= 0.0:
                transition_state = "none"

        if game_state == "menu":
            pygame.mouse.set_visible(True)
            if not pygame.mixer.music.get_busy() and transition_state == "none":
                play_menu_music(selected_menu_track, force_restart=True)
            menu_buttons = ui.draw_main_menu(screen, selected_menu_track)
            menu_buttons = ui.draw_main_menu(screen, selected_menu_track)
            if settings_open:
                settings_controls = ui.draw_settings_menu(
                    screen, music_volume, sfx_volume, fullscreen, active_slider
                )
            elif difficulty_dialog_open:
                difficulty_buttons = ui.draw_difficulty_dialog(screen, difficulty)
            if transition_state != "none":
                fade_surf = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
                fade_surf.fill((0, 0, 0, int(transition_alpha)))
                screen.blit(fade_surf, (0, 0))
            hover_targets = []
            if difficulty_dialog_open:
                for k in ("normal", "hard", "cancel"):
                    if difficulty_buttons.get(k):
                        hover_targets.append((f"diff_{k}", difficulty_buttons[k]))
            elif settings_open:
                for k in ("fullscreen", "back"):
                    if settings_controls.get(k):
                        hover_targets.append((f"settings_{k}", settings_controls[k]))
                for k in ("music", "sfx"):
                    ctrl = settings_controls.get(k)
                    if ctrl and ctrl.get("hit"):
                        hover_targets.append((f"settings_{k}", ctrl["hit"]))
            else:
                for k in ("menu_track_0", "menu_track_1", "menu_track_2", "social_github", "social_telegram", "social_donate", "play", "settings", "quit"):
                    if menu_buttons.get(k):
                        hover_targets.append((f"menu_{k}", menu_buttons[k]))
            update_ui_hover(hover_targets)
            pygame.display.flip()
            continue
        
        apply_music_volume(dt)
                
        if not paused and not settings_open and not choosing_upgrade:
            pygame.mouse.set_visible(False)
            player.update(bullets_group, enemies_group)
            bullets_group.update()
            
            player.rect.clamp_ip(pygame.Rect(0, 0, WORLD_WIDTH, WORLD_HEIGHT))
            player.x = float(player.rect.centerx)
            player.y = float(player.rect.centery)
            
            offset_x = player.rect.centerx - SCREEN_WIDTH // 2
            offset_y = player.rect.centery - SCREEN_HEIGHT // 2
            
            prev_between_waves = wave_manager.between_waves
            wave_manager.update(dt, enemies_group, WORLD_WIDTH, WORLD_HEIGHT, offset_x, offset_y, SCREEN_WIDTH, SCREEN_HEIGHT)
            if not prev_between_waves and wave_manager.between_waves and not choosing_upgrade:
                completed_wave = getattr(wave_manager, "current_wave", 1)
                if completed_wave % 2 == 1:
                    upgrade_choices = upgrade_manager.roll_two()
                    choosing_upgrade = True
            
            enemies_group.update(player)
            particles_group.update()
            
            for enemy in enemies_group:
                if enemy.is_dead:
                    continue
                hitbox = getattr(enemy, "hitbox", enemy.rect)
                for b in list(bullets_group):
                    if enemy in b.hit_enemies:
                        continue
                    if b.rect.colliderect(hitbox):
                        b.hit_enemies.add(enemy)
                        enemy.take_damage(b.damage)
                        for _ in range(random.randint(4, 6)):
                            particles_group.add(BloodParticle(hitbox.centerx, hitbox.centery))
                        if getattr(b, "pierce_left", 0) > 0:
                            b.pierce_left -= 1
                        else:
                            b.kill()

            for enemy in enemies_group:
                hitbox = getattr(enemy, "hitbox", enemy.rect)
                if not enemy.is_dead and player.rect.colliderect(hitbox):
                    if player.invulnerable_timer == 0 and player.dash_timer == 0:
                        player.take_damage(enemy.damage)
                        for _ in range(random.randint(3, 5)):
                            particles_group.add(BloodParticle(player.rect.centerx, player.rect.centery))
                    break
        
            if player.hp <= 0:
                upgrade_manager.stop_hover_sound()
                video_file = os.path.join("assets", "video", "game_over.mp4")
                play_game_over_video(screen, video_file)
                pygame.quit()
                ctypes.windll.user32.MessageBoxW(0, "ПАДИ НИЦ!!! СКЛОНИСЬ СМЕРД!!!", "Казуал: поражение", 0x10)
                sys.exit()
                
            if getattr(wave_manager, "victory", False):
                upgrade_manager.stop_hover_sound()
                pygame.quit()
                ctypes.windll.user32.MessageBoxW(
                    0,
                    "ВЫ ЗАБАНЕНЫ ЗА ЧИТЫ! Античит зафиксировал подозрительно высокую ауру после 20 волны.",
                    "VAC / Anti-Cheat Ban",
                    0x10,
                )
                sys.exit(1)
        
            if player.shake_timer > 0:
                offset_x += random.randint(-2, 2)
                offset_y += random.randint(-2, 2)
        else:
            pygame.mouse.set_visible(True)
            offset_x = player.rect.centerx - SCREEN_WIDTH // 2
            offset_y = player.rect.centery - SCREEN_HEIGHT // 2
            if not choosing_upgrade:
                upgrade_manager.stop_hover_sound()
        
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
        
        for ghost in getattr(player, "dash_afterimages", []):
            gw, gh = ghost["surf"].get_size()
            gx = ghost["x"] - gw / 2 - offset_x
            gy = ghost["y"] - gh / 2 - offset_y
            screen.blit(ghost["surf"], (gx, gy))
        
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
        
        stats_rect = ui.draw(screen, player)
        ui.draw_dash_counter(screen, player, stats_rect)
        ui.draw_wave_info(screen, wave_manager)
        
        if show_no_boss_note and game_state == "playing":
            note_font = ui.font_bold if hasattr(ui, "font_bold") else pygame.font.SysFont("arial", 28, bold=True)
            note_surf = note_font.render(
                "Босса мы не успели добавить, так что на 20 волне просто жирнющие мобы! [SPACE]",
                True,
                (255, 220, 80),
            )
            note_bg = note_surf.get_rect(center=(screen.get_width() // 2, 125)).inflate(32, 16)
            pygame.draw.rect(screen, (20, 20, 26), note_bg, border_radius=10)
            pygame.draw.rect(screen, (230, 70, 70), note_bg, 2, border_radius=10)
            screen.blit(note_surf, note_surf.get_rect(center=note_bg.center))
        
        hover_targets = []
        if settings_open:
            settings_controls = ui.draw_settings_menu(
                screen, music_volume, sfx_volume, fullscreen, active_slider
            )
            for k in ("fullscreen", "back"):
                if settings_controls.get(k):
                    hover_targets.append((f"settings_{k}", settings_controls[k]))
            for k in ("music", "sfx"):
                ctrl = settings_controls.get(k)
                if ctrl and ctrl.get("hit"):
                    hover_targets.append((f"settings_{k}", ctrl["hit"]))
        elif paused:
            pause_buttons = ui.draw_pause_menu(screen)
            if confirm_menu_open:
                confirm_buttons = ui.draw_confirm_menu_dialog(screen)
                for k in ("confirm", "cancel"):
                    if confirm_buttons.get(k):
                        hover_targets.append((f"confirm_{k}", confirm_buttons[k]))
            else:
                for k in ("resume", "settings", "menu"):
                    if pause_buttons.get(k):
                        hover_targets.append((f"pause_{k}", pause_buttons[k]))
        else:
            mouse_pos = pygame.mouse.get_pos()
            crosshair_rect = crosshair_img.get_rect(center=mouse_pos)
            screen.blit(crosshair_img, crosshair_rect)
            
        if transition_state != "none":
            fade_surf = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
            fade_surf.fill((0, 0, 0, int(transition_alpha)))
            screen.blit(fade_surf, (0, 0))
            
        if choosing_upgrade:
            pygame.mouse.set_visible(True)
            upgrade_card_rects = ui.draw_upgrade_selection(
                screen,
                upgrade_choices,
                upgrade_manager,    
                mouse_pos=pygame.mouse.get_pos(),
            )
        
        update_ui_hover(hover_targets)
            
        pygame.display.flip()
        
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()