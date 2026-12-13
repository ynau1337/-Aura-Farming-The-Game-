import pygame
import os
import math

from weapon import Bullet

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        
        self.assets_dir = os.path.join("assets", "player")
        self.rest_dir = os.path.join(self.assets_dir, "rest animation")
        self.run_dir = os.path.join(self.assets_dir, "run animation")
        self.sprites_dir = os.path.join("assets", "sprites")
        
        self.load_animations()
        self.load_weapon_sprites()
        
        self.image = self.rest_frames[0]
        self.rect = self.image.get_rect(center=(x, y))
        
        self.x = float(x)
        self.y = float(y)
        
        self.max_hp = 10
        self.hp = self.max_hp
        self.speed = 4.0
        self.damage = 0.5
        self.fire_rate = 15
        self.bullet_pierce = 0
        self.multishot = 1
        self.auto_aim = False
        self.auto_aim_range = 650
        
        self.is_moving = False
        self.anim_index = 0
        self.anim_timer = 0
        self.anim_speed = 120
        self._last_moving_state = False
        self.facing_left = False
        
        self.weapon_angle = 0.0
        self.shoot_cooldown = 0
        self.shake_timer = 0
        
        self.invulnerable_timer = 0
        self.is_immortal = False
        
        self.dash_timer = 0
        self.dash_cooldown = 0
        self.dash_duration = 14
        self.dash_cooldown_max = 45
        self.dash_speed = 18.5
        self.dash_dx = 0.0
        self.dash_dy = 0.0
        
        self.max_dashes_per_wave = 2
        self.dashes_left = self.max_dashes_per_wave
        self.prev_shift_pressed = False
        self.infinite_dashes = False
        
        self.dash_afterimages = []
        
        sound_path = os.path.join("assets", "sound", "shoot.mp3")
        try:
            self.shoot_sound = pygame.mixer.Sound(sound_path)
            self.shoot_sound.set_volume(0.15)
        except (pygame.error, FileNotFoundError):
            self.shoot_sound = None
        
        self.is_shooting_anim = False
        self.weapon_anim_index = 0
        self.weapon_anim_timer = 0
        self.weapon_anim_speed = 25
    
    def load_animations(self):
        sprite_size = (96, 96)
        
        rest_filenames = [
            "player_rest01.png",
            "player_rest02.png",
            "player_rest03.png",
            "player_rest04.png",
        ]
        self.rest_frames = []
        for name in rest_filenames:
            path = os.path.join(self.rest_dir, name)
            try:
                img = pygame.image.load(path).convert_alpha()
                img = pygame.transform.scale(img, sprite_size)
                self.rest_frames.append(img)
            except (pygame.error, FileNotFoundError):
                surf = pygame.Surface(sprite_size)
                surf.fill((0, 255, 100))
                self.rest_frames.append(surf)
        
        run_filenames = [
            "player_run01.png",
            "player_run02.png",
            "player_run03.png",
            "player_run04.png",
            "player_run05.png",
            "player_run06.png",
            "player_run07.png",
        ]
        self.run_frames = []
        for name in run_filenames:
            path = os.path.join(self.run_dir, name)
            try:
                img = pygame.image.load(path).convert_alpha()
                img = pygame.transform.scale(img, sprite_size)
                self.run_frames.append(img)
            except (pygame.error, FileNotFoundError):
                surf = pygame.Surface(sprite_size)
                surf.fill((0, 255, 100))
                self.run_frames.append(surf)
    
    def load_weapon_sprites(self):
        self.weapon_frames = []
        weapon_size = (90, 50)
        
        for i in range(1, 13):
            filename = f"AK 47_SHOOT_{i:02d}.png"
            path = os.path.join(self.sprites_dir, filename)
            try:
                img = pygame.image.load(path).convert_alpha()
                self.weapon_frames.append(pygame.transform.scale(img, weapon_size))
            except (pygame.error, FileNotFoundError):
                pass
        if not self.weapon_frames:
            fallback = pygame.Surface(weapon_size)
            fallback.fill((80, 80, 80))
            self.weapon_frames = [fallback]
            
    def update(self, bullets_group, enemies_group=None):
        keys = pygame.key.get_pressed()
        dx = 0
        dy = 0
        
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            dy -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            dy += 1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            dx -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            dx += 1
            
        if dx != 0 or dy != 0:
            self.is_moving = True
            if dx != 0 and dy != 0:
                dx *= 0.7071
                dy *= 0.7071
            
        screen_w, screen_h = pygame.display.get_surface().get_size()
        screen_center_x = screen_w // 2
        screen_center_y = screen_h // 2
        
        mouse_pos = pygame.mouse.get_pos()
        rel_x = mouse_pos[0] - screen_center_x
        rel_y = mouse_pos[1] - screen_center_y
        self.weapon_angle = math.atan2(rel_y, rel_x)
        
        self.facing_left = rel_x < 0
        
        if self.invulnerable_timer > 0:
            self.invulnerable_timer -= 1
            
        shift_pressed = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
        shift_just_pressed = shift_pressed and not self.prev_shift_pressed
        self.prev_shift_pressed = shift_pressed

        can_dash = getattr(self, "infinite_dashes", False) or self.dashes_left > 0
        if shift_just_pressed and can_dash and self.dash_timer == 0:
            if not getattr(self, "infinite_dashes", False):
                self.dashes_left -= 1
            self.dash_timer = self.dash_duration
            if dx != 0.0 or dy != 0.0:
                self.dash_dx = dx
                self.dash_dy = dy
            else:
                self.dash_dx = math.cos(self.weapon_angle)
                self.dash_dy = math.sin(self.weapon_angle)
            self.invulnerable_timer = max(self.invulnerable_timer, self.dash_duration + 4)
            
        if self.dash_timer > 0:
            self.dash_timer -= 1
            self.is_moving = True
            self.x += self.dash_dx * self.dash_speed
            self.y += self.dash_dy * self.dash_speed
            
            if self.dash_timer % 2 == 0 and self.image is not None:
                ghost = self.image.copy()
                ghost.set_alpha(135)
                self.dash_afterimages.append({
                    "surf": ghost,
                    "x": self.x,
                    "y": self.y,
                    "alpha": 135.0,
                })
        else:
            self.is_moving = (dx != 0.0 or dy != 0.0)
            self.x += dx * self.speed
            self.y += dy * self.speed
            
        updated_ghosts = []
        for ghost in self.dash_afterimages:
            ghost["alpha"] -= 18.0
            if ghost["alpha"] > 0:
                ghost["surf"].set_alpha(int(ghost["alpha"]))
                updated_ghosts.append(ghost)
        self.dash_afterimages = updated_ghosts
        
        half_w = self.rect.width // 2
        half_h = self.rect.height // 2
        self.x = max(half_w, min(self.x, 2500 - half_w))
        self.y = max(half_h, min(self.y, 2500 - half_h))
        
        self.rect.center = (round(self.x), round(self.y))
        
        self.animate()
             
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
            
        if self.shake_timer > 0:
            self.shake_timer -= 1
            
        mouse_pressed = pygame.mouse.get_pressed()
        if mouse_pressed[0] and self.shoot_cooldown == 0:
            self.shoot(bullets_group, enemies_group)
            self.shoot_cooldown = max(2, int(self.fire_rate))
            
        self.animate_weapon()
        
    def shoot(self, bullets_group):
        muzzle_distance = 90
        count = max(1, int(getattr(self, "multishot", 1)))
        spread = 0.08

        for i in range(count):
            offset_angle = (i - (count - 1) / 2) * spread
            angle = self.weapon_angle + offset_angle
            spawn_x = self.rect.centerx + math.cos(angle) * muzzle_distance
            spawn_y = self.rect.centery + math.sin(angle) * muzzle_distance

            bullet = Bullet(
                spawn_x,
                spawn_y,
                angle,
                damage=self.damage,
                pierce=getattr(self, "bullet_pierce", 0),
            )
            bullets_group.add(bullet)

        if self.shoot_sound:
            self.shoot_sound.play()

        self.is_shooting_anim = True
        self.weapon_anim_index = 0
        self.weapon_anim_timer = pygame.time.get_ticks()
        self.shake_timer = 2
        
    def animate_weapon(self):
        if self.is_shooting_anim:
            now = pygame.time.get_ticks()
            if now - self.weapon_anim_timer > self.weapon_anim_speed:
                self.weapon_anim_timer = now
                self.weapon_anim_index += 1
                if self.weapon_anim_index >= len(self.weapon_frames):
                    self.weapon_anim_index = 0
                    self.is_shooting_anim = False
            
    def animate(self):
        now = pygame.time.get_ticks()
        current_frames = self.run_frames if self.is_moving else self.rest_frames
        
        if self._last_moving_state != self.is_moving:
            self.anim_index = 0
            self._last_moving_state = self.is_moving
            
        if now - self.anim_timer > self.anim_speed:
            self.anim_timer = now
            self.anim_index = (self.anim_index + 1) % len(current_frames)
        
        frame = current_frames[self.anim_index].copy()
        if self.facing_left:
            frame = pygame.transform.flip(frame, True, False)
            
        if self.dash_timer > 0:
            frame.set_alpha(165)
        elif self.invulnerable_timer > 0 and (self.invulnerable_timer // 5) % 2 == 0:
            frame.set_alpha(110)
        else:
            frame.set_alpha(255)
            
        self.image = frame
            
    def draw_weapon(self, surface):
        current_img = self.weapon_frames[self.weapon_anim_index]
        angle_deg = math.degrees(self.weapon_angle)
        
        if abs(angle_deg) > 90:
            current_img = pygame.transform.flip(current_img, False, True)
            
        rotated_weapon = pygame.transform.rotate(current_img, -angle_deg)
        
        orbit_radius = 66
        weapon_x = self.rect.centerx + math.cos(self.weapon_angle) * orbit_radius
        weapon_y = self.rect.centery + math.sin(self.weapon_angle) * orbit_radius

        weapon_rect = rotated_weapon.get_rect(center=(weapon_x, weapon_y))
        surface.blit(rotated_weapon, weapon_rect.topleft)
        
    def take_damage(self, amount):
        if getattr(self, "is_immortal", False):
            return False
        if self.invulnerable_timer > 0 or self.dash_timer > 0:
            return
        
        self.hp = max(0, self.hp - amount)
        self.invulnerable_timer = 75
        
    def heal(self, amount):
        self.hp = min(self.max_hp, self.hp + amount)
        
    def reset_wave_dashes(self):
        self.dashes_left = self.max_dashes_per_wave
        
    def apply_upgrade(self, stat, value):
        if stat == "max_hp":
            self.max_hp += value
            self.hp += value
        elif stat == "speed":
            self.speed += value
        elif stat == "damage":
            self.damage += value
        elif stat == "fire_rate":
            self.fire_rate = max(2, self.fire_rate - value)
            
    def heal(self, amount):
        if amount <= 0:
            return
        self.hp = min(self.max_hp, self.hp + amount)
        
    def _find_nearest_enemy(self, enemies_group):
        if not enemies_group:
            return None
        nearest = None
        min_dist_sq = self.auto_aim_range ** 2
        px, py = self.rect.centerx, self.rect.centery

        for enemy in enemies_group:
            if getattr(enemy, "is_dead", False):
                continue
            dx = enemy.rect.centerx - px
            dy = enemy.rect.centery - py
            dist_sq = dx * dx + dy * dy
            if dist_sq <= min_dist_sq:
                min_dist_sq = dist_sq
                nearest = enemy
        return nearest

    def shoot(self, bullets_group, enemies_group=None):
        aim_angle = self.weapon_angle
        if getattr(self, "auto_aim", False):
            target = self._find_nearest_enemy(enemies_group)
            if target is not None:
                aim_angle = math.atan2(
                    target.rect.centery - self.rect.centery,
                    target.rect.centerx - self.rect.centerx,
                )
                self.weapon_angle = aim_angle
                self.facing_left = math.cos(aim_angle) < 0

        muzzle_distance = 90
        count = max(1, int(getattr(self, "multishot", 1)))
        spread = 0.08

        for i in range(count):
            offset_angle = (i - (count - 1) / 2) * spread
            angle = aim_angle + offset_angle
            spawn_x = self.rect.centerx + math.cos(angle) * muzzle_distance
            spawn_y = self.rect.centery + math.sin(angle) * muzzle_distance

            bullet = Bullet(
                spawn_x,
                spawn_y,
                angle,
                damage=self.damage,
                pierce=getattr(self, "bullet_pierce", 0),
            )
            bullets_group.add(bullet)

        if self.shoot_sound:
            self.shoot_sound.play()

        self.is_shooting_anim = True
        self.weapon_anim_index = 0
        self.weapon_anim_timer = pygame.time.get_ticks()
        self.shake_timer = 2