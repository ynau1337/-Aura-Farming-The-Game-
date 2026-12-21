import pygame
import os
import random

RARITY_META = {
    "common": {
        "label": "Обычное",
        "weight": 85.0,
        "color": (195, 200, 210),
        "border": (135, 145, 160),
    },
    "rare": {
        "label": "Редкое",
        "weight": 11.0,
        "color": (70, 235, 125),
        "border": (45, 185, 95),
    },
    "epic": {
        "label": "Эпическое",
        "weight": 3.5,
        "color": (205, 110, 255),
        "border": (160, 70, 215),
    },
    "ultrarare": {
        "label": "Ультралегендарное",
        "weight": 0.5,
        "color": (255, 45, 110),
        "border": (255, 110, 155),
    },
}

class Upgrade:
    def __init__(
        self,
        upgrade_id,
        name,
        rarity,
        stat_text,
        description,
        icon=None,
        sound=None,
        hover_sound=None,
        music=None,
        stat_changes=None,
        effect_fn=None,
        unique=False,
        roll_weight=1.0,
    ):
        self.id = upgrade_id
        self.name = name
        self.rarity = rarity if rarity in RARITY_META else "common"
        self.stat_text = stat_text
        self.description = description
        self.icon = icon
        self.sound = sound
        self.hover_sound = hover_sound
        self.music = music
        self.stat_changes = stat_changes or {}
        self.effect_fn = effect_fn
        self.unique = unique
        self.roll_weight = float(roll_weight)
        
    def _apply_stats(self, player):
        for attr, delta in self.stat_changes.items():
            if not hasattr(player, attr):
                continue
            current = getattr(player, attr)
            new_val = current + delta
            if attr == "max_hp":
                new_val = max(1, int(new_val))
                player.hp = min(player.hp + max(0, int(delta)), new_val)
            elif attr == "max_dashes_per_wave":
                new_val = max(1, int(new_val))
                if hasattr(player, "dashes_left"):
                    player.dashes_left = min(new_val, player.dashes_left + max(0, int(delta)))
            setattr(player, attr, new_val)

    def apply(self, player, context=None):
        self._apply_stats(player)
        if callable(self.effect_fn):
            self.effect_fn(player, context) 

def build_default_upgrades():
    return [
    # Обычные:
        # 1
        Upgrade(
            upgrade_id="common_verity",
            name="Верити",
            rarity="common",
            stat_text="+0.3 скорость | меняет музыку",
            description="«Привет, я твой помощник!» — сказал жёлтый шарик перед тем, как всё пошло по кривой дорожке.",
            hover_sound="common_verity.m4a",
            music="common_verity_music.ogg",
            icon="common_verity.jpeg",
            stat_changes={"speed": 0.3},  
        ),
        # 2
        Upgrade(
            upgrade_id="common_twitch",
            name="ГИМН ТВИЧА",
            rarity="common",
            stat_text="+0.5 скорострельность | меняет музыку",
            description="Включаешь этот трек и молишься, чтобы модераторы чата не ослепли и не оглохли одновременно. Темп стрельбы чуть вырос, а репутация — на грани пермача.",
            hover_sound="common_twitch.ogg",
            music="common_twitch_music.ogg",
            icon="common_twitch.jpg",
            stat_changes={"fire_rate": -0.5},  
        ),
        # 3
        Upgrade(
            upgrade_id="common_putin",
            name="Путин",
            rarity="common",
            stat_text="Меняет музыку на гимн",
            description="Никаких лишних цифр — только чистый моральный дух и гимн на фоне. После такого даже монстры начинают бежать строем.",
            hover_sound="common_putin.m4a",
            music="common_putin_music.ogg",
            icon="common_putin.png",
            stat_changes={},  
        ),
        # 4
        Upgrade(
            upgrade_id="common_walter_white",
            name="Хайзегберг",
            rarity="common",
            stat_text="+0.5 урон | меняет музыку",
            description="«Нам нужно сварить урон. И новый саундтрек заодно».",
            hover_sound="common_walter_white.m4a",
            music="common_walter_white_music.ogg",
            icon="common_walter_white.jpg",
            stat_changes={"damage": 0.5},  
        ),
        # 5
        Upgrade(
            upgrade_id="common_fight_club",
            name="ТАЙЛЕР ДЕРДЕН",
            rarity="common",
            stat_text="+0.5 скорострельность | меняет музыку",
            description="«Первое правило игры: не говорить о «ТАЙЛЕРЕ ДЕРДЕНЕ». Второе правило: не спрашивать, кто на самом деле жмёт на курок, пока в ушах орёт новый трек.",
            hover_sound="common_fight_club.mp3",
            music="common_fight_club_music.ogg",
            icon="common_fight_club.jpg",
            stat_changes={"fire_rate": -0.5},  
        ),
        # 6
        Upgrade(
            upgrade_id="common_vaas",
            name="БЕЗУМИЕ",
            rarity="common",
            stat_text="+0.5 скорость | меняет музыку",
            description="Безумие — это точное повторение одного и того же действия... Раз за разом. В надежде на изменение. Но с этим улучшением враги просто не успеют понять, что уже сдохли.",
            hover_sound="common_vaas.ogg",
            music="common_vaas_music.ogg",
            icon="common_vaas.jpg",
            stat_changes={"speed": -0.5},  
        ),
        
    
    # Редкие:
        # 1
        Upgrade(
            upgrade_id="rare_shemelis",
            name="Шемелис",
            rarity="rare",
            stat_text="+0.5 урон | +1 скорострельность | +0.5 скорость | +3 хп",
            description="Легендарная шмотка из 2К ммр: все про неё слышали, никто не видел рецепт, но после покупки игра заканчивается.",
            hover_sound="rare_shemelis.mp3",
            icon="rare_shemelis.jpeg",
            stat_changes={"damage": 0.5, "fire_rate": -1, "max_hp": 3, "speed": 0.5},    
        ),
        # 2
        Upgrade(
            upgrade_id="rare_dynasty",
            name="ДИНАСТИЯ",
            rarity="rare",
            stat_text="+0.5 урон | +1 скорость | но -5 хп | меняет музыку",
            description="Единственная династия, где по наследству передаётся только пердящий бас, нулевой вокал и желание выключить это дерьмо на пятой секунде.",
            hover_sound="rare_dynasty.m4a",
            music="rare_dynasty_music.ogg",
            icon="rare_dynasty.jpeg",
            stat_changes={"damage": 0.5, "max_hp": -5, "speed": 1.0},
        ),
        # 3
        Upgrade(
            upgrade_id="rare_token",
            name="ПИРАТСКИЙ ЖЕТОН",
            rarity="rare",
            stat_text="+1 скорострельность | +3 хп | -потраченные нервы",
            description="Шанс выбить его из сундука был примерно 1 к 137 500 — так что если он упал здесь, ты уже сжёг весь свой удачливый лимит до 2027 года. Зато магазин звуков и статов как будто на халяву.",
            hover_sound="rare_token.mp3",
            icon="rare_token.png",
            stat_changes={"fire_rate": -1, "max_hp":3},
        ),
        # 4
        Upgrade(
            upgrade_id="rare_5opka",
            name="ПЯТЕРКА",
            rarity="rare",
            stat_text="+0.5 урон | +3 хп | 0.5 скорость | меняет музыку",
            description="ПЯТЕРКА! СЛЕЙ! ПОБЕДА!",
            hover_sound="rare_5opka.ogg",
            music="rare_5opka_music.ogg",
            icon="rare_5opka.jpeg",
            stat_changes={"damage": 0.5, "max_hp": 3, "speed": -0.5},
        ),
        # 5
        Upgrade(
            upgrade_id="rare_serega_pirat",
            name="СЕРЕГА ПИРАТ",
            rarity="rare",
            stat_text="+1 скоростьрельность | 0.5 скорость | меняет музыку | кровь из ушей",
            description="ОСТОРОЖНО! ИГРАЕТ СЕРЕГА ПИРАТ! УБЕРИТЕ ДЕТЕЙ ОТ ЭКРАНОВ!",
            hover_sound="rare_serega_pirat.ogg",
            music="rare_serega_pirat.ogg_music.ogg",
            icon="rare_serega_pirat.jpeg",
            stat_changes={"fire_rate": 1, "speed": -0.5},
        ),

        
    # Эпические:
        # 1
        Upgrade(
            upgrade_id="epic_sandevistan",
            name="Сандевистан",
            rarity="epic",
            stat_text="Бесконечные рывки [SHIFT] | меняет музыку",
            description="Имплант ускорения рефлексов: рывки больше не тратят заряды и доступны без ограничений. ЭТО БАЗОВЫЙ ИМПЛАНТ!",
            hover_sound="epic_sandevistan.m4a", 
            music="epic_sandevistan_music.ogg",
            icon="epic_sandevistan.jpg",
            effect_fn=lambda player, ctx: setattr(player, "infinite_dashes", True),
        ),
        # 2
        Upgrade(
            upgrade_id="epic_upside_down",
            name="Портал в Изнанку",
            rarity="epic",
            stat_text="Пробитие 5 врагов одной пулей | меняет музыку",
            description="Разлом Изнанки пронзает реальность: пули летят сквозь врагов, не останавливаясь на первом.",
            hover_sound="epic_upside_down.m4a",
            music="epic_upside_down_music.ogg",
            icon="epic_upside_down.jpg",
            stat_changes={"bullet_pierce": 5},
        ),
        # 3
        Upgrade(
            upgrade_id="mrbeast",
            name="Мистер Бист обновил калаш",
            rarity="epic",
            stat_text="+1 пуля за выстрел | меняет музыку",
            description="Мистер Бист выкупил оружейный завод, обновил ствольную коробку и бесплатно добавил вторую пулю к каждому выстрелу!",
            hover_sound="epic_mrbeast.m4a",
            music="epic_mrbeast_music.mp3",
            icon="epic_mrbeast.jpg",
            stat_changes={"multishot": 1},
        ),
        # 4
        Upgrade(
            upgrade_id="jarvis",
            name="Джарвис, наведись",
            rarity="epic",
            stat_text="Автозахват ближайших врагов | меняет музыку",
            description="Автоматический захват ближайших угроз в радиусе поражения.",
            hover_sound="epic_jarvis.m4a",
            music="epic_jarvis_music.ogg",
            icon="epic_jarvis.jpg",
            effect_fn=lambda player, ctx: setattr(player, "auto_aim", True),
        ),
        
        
    # Ультралегендарные:
        # 1
        Upgrade(
            upgrade_id="ultrarare_nmk",
            name="НМК",
            rarity="ultrarare",
            stat_text="+100 урона | +5 скорострельность | +2 скорость | +10000 хп",
            description="Божественный напиток, созданный священными жителями Нытвенской земли, дающий силы недоступные обычному народу.",
            hover_sound="ultrarare_nmk.m4a",
            icon="ultrarare_nmk.jpeg",
            stat_changes={"damage": 100, "fire_rate": -5, "max_hp": 10000, "speed": 2},
        ),
    ]

class UpgradeManager:
    HEAL_ON_PICK = 3
    HOVER_CHANNEL_ID = 7
    PICK_CHANNEL_ID = 6

    def __init__(self, upgrades=None, sfx_volume=1.0, pick_sound_file="pick_sound.mpeg"):
        self.all_upgrades = list(upgrades) if upgrades is not None else build_default_upgrades()
        self.picked_ids = set()
        self.sfx_volume = sfx_volume
        self.pick_sound_file = pick_sound_file
        self._icon_cache = {}
        self._sound_cache = {}
        self._pick_sound = None
        self._active_hover_id = None
        self._hover_channel = None
        self._pick_channel = None
        self._duck_until_ms = 0
        self._ensure_audio_ready()
        self._load_pick_sound()
        
    def _play_sfx_with_duck(self, snd):
        if snd is None or not self._ensure_audio_ready():
            return
        snd.play()
        duration_ms = max(250, int(snd.get_length() * 1000))
        self._duck_until_ms = max(self._duck_until_ms, pygame.time.get_ticks() + duration_ms)

    def _ensure_audio_ready(self):
        if not pygame.mixer.get_init():
            return False
        if pygame.mixer.get_num_channels() <= self.HOVER_CHANNEL_ID:
            pygame.mixer.set_num_channels(max(16, self.HOVER_CHANNEL_ID + 1, self.PICK_CHANNEL_ID + 1))
        if self._hover_channel is None:
            self._hover_channel = pygame.mixer.Channel(self.HOVER_CHANNEL_ID)
        if self._pick_channel is None:
            self._pick_channel = pygame.mixer.Channel(self.PICK_CHANNEL_ID)
        return True
    
    def _find_sound_path(self, filename):
        if not filename:
            return None
        candidate_paths = [
            os.path.join("assets", "sound", "upgrades", filename),
            os.path.join("assets", "sound", "ui", filename),
            os.path.join("assets", "sound", filename),
            filename,
        ]
        for path in candidate_paths:
            if os.path.exists(path):
                return path
        return None
    
    def _load_sound_cached(self, filename, base_volume=0.65):
        if not filename or not self._ensure_audio_ready():
            return None
        if filename not in self._sound_cache:
            snd = None
            path = self._find_sound_path(filename)
            if path:
                try:
                    snd = pygame.mixer.Sound(path)
                    snd.set_volume(base_volume * self.sfx_volume)
                except pygame.error:
                    snd = None
            self._sound_cache[filename] = snd
        return self._sound_cache.get(filename)
    
    def _load_pick_sound(self):
        if not self.pick_sound_file or not self._ensure_audio_ready():
            return
        path = self._find_sound_path(self.pick_sound_file)
        if path:
            try:
                self._pick_sound = pygame.mixer.Sound(path)
                self._pick_sound.set_volume(0.7 * self.sfx_volume)
            except pygame.error:
                self._pick_sound = None

    def reset_run(self):
        self.stop_hover_sound()
        self._duck_until_ms = 0
        self.picked_ids.clear()
        self._sound_cache.clear()
        self._load_pick_sound()

    def set_sfx_volume(self, sfx_volume):
        self.sfx_volume = max(0.0, min(1.0, float(sfx_volume)))
        for snd in self._sound_cache.values():
            if snd:
                snd.set_volume(0.65 * self.sfx_volume)
        if self._pick_sound:
            self._pick_sound.set_volume(0.7 * self.sfx_volume)
        if self._hover_channel and self._hover_channel.get_sound():
            self._hover_channel.set_volume(0.65 * self.sfx_volume)

    def is_ducking_music(self):
        if not pygame.mixer.get_init():
            return False
        return (
            self._active_hover_id is not None
            and self._hover_channel is not None
            and self._hover_channel.get_busy()
        )
            
    def stop_hover_sound(self):
        self._active_hover_id = None
        if self._hover_channel is not None:
            try:
                self._hover_channel.stop()
            except pygame.error:
                pass
            
    def update_hover_sound(self, hovered_upgrade, loop=True):
        if not self._ensure_audio_ready():
            return

        hover_id = hovered_upgrade.id if hovered_upgrade is not None else None
        if hover_id == self._active_hover_id:
            return

        self._active_hover_id = hover_id
        self._hover_channel.stop()

        if hovered_upgrade is None or not getattr(hovered_upgrade, "hover_sound", None):
            return

        snd = self._load_sound_cached(hovered_upgrade.hover_sound, base_volume=0.65)
        if snd is not None:
            snd.set_volume(0.65 * self.sfx_volume)
            self._hover_channel.play(snd, loops=-1 if loop else 0)
            
    def _play_sfx_with_duck(self, snd):
        if snd is None or not self._ensure_audio_ready():
            return
        snd.play()

    def play_pick_sound(self, upgrade=None):
        if not self._ensure_audio_ready():
            return
        if self._pick_sound is None and self.pick_sound_file:
            self._load_pick_sound()
        if self._pick_sound is not None:
            self._pick_sound.set_volume(0.7 * self.sfx_volume)
            self._play_sfx_with_duck(self._pick_sound)

    def _get_available_upgrades(self):
        available = [upg for upg in self.all_upgrades if upg.id not in self.picked_ids]
        return available

    def roll_two(self):
        pool = self._get_available_upgrades()
        if not pool:
            return []
        if len(pool) <= 2:
            return list(pool)

        weights = [float(RARITY_META[u.rarity]["weight"]) for u in pool]
        first = random.choices(pool, weights=weights, k=1)[0]

        remaining = [u for u in pool if u.id != first.id]
        if not remaining:
            return [first]

        rem_weights = [float(RARITY_META[u.rarity]["weight"]) for u in remaining]
        second = random.choices(remaining, weights=rem_weights, k=1)[0]
        return [first, second]

    def get_icon(self, upgrade, size=(96, 96)):
        key = (upgrade.icon, size)
        if key in self._icon_cache:
            return self._icon_cache[key]

        w, h = size
        meta = RARITY_META.get(upgrade.rarity, RARITY_META["common"])

        surf = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.rect(surf, (38, 40, 50, 230), surf.get_rect(), border_radius=12)

        if upgrade.icon:
            candidate_paths = [
                os.path.join("assets", "sprites", "upgrades", upgrade.icon),
                os.path.join("assets", "sprites", upgrade.icon),
            ]
            for path in candidate_paths:
                if os.path.exists(path):
                    try:
                        img = pygame.image.load(path).convert_alpha()
                        scaled = pygame.transform.smoothscale(img, size)

                        mask = pygame.Surface(size, pygame.SRCALPHA)
                        pygame.draw.rect(mask, (255, 255, 255, 255), mask.get_rect(), border_radius=12)

                        masked_img = pygame.Surface(size, pygame.SRCALPHA)
                        masked_img.blit(scaled, (0, 0))
                        masked_img.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
                        surf = masked_img
                        break
                    except pygame.error:
                        pass

        pygame.draw.rect(surf, meta["border"], surf.get_rect(), width=2, border_radius=12)
        self._icon_cache[key] = surf
        return surf

    def _play_upgrade_sound(self, upgrade):
        if not upgrade.sound or not self._ensure_audio_ready():
            return
        snd = self._load_sound_cached(upgrade.sound, base_volume=0.65)
        if snd:
            snd.set_volume(0.65 * self.sfx_volume)
            self._play_sfx_with_duck(snd)

    def _play_upgrade_music(self, upgrade):
        if not upgrade.music or not pygame.mixer.get_init():
            return
        candidate_paths = [
            os.path.join("assets", "sound", upgrade.music),
            os.path.join("assets", "sound", "upgrades", upgrade.music),
            os.path.join("assets", "sound", "bg", upgrade.music),
            upgrade.music,
        ]
        for path in candidate_paths:
            if os.path.exists(path):
                try:
                    pygame.mixer.music.load(path)
                    pygame.mixer.music.play()
                except pygame.error:
                    pass
                break

    def select_upgrade(self, upgrade, player, context=None):
        if upgrade is None or player is None:
            return

        self.stop_hover_sound()
        upgrade.apply(player, context)

        if hasattr(player, "heal"):
            player.heal(self.HEAL_ON_PICK)
        elif hasattr(player, "hp") and hasattr(player, "max_hp"):
            player.hp = min(player.max_hp, player.hp + self.HEAL_ON_PICK)

        self.picked_ids.add(upgrade.id)
        
        if upgrade.sound:
            self._play_upgrade_sound(upgrade)
        else:
            self.play_pick_sound(upgrade)

        self._play_upgrade_music(upgrade)