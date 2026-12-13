import pygame
import os
import random

RARITY_META = {
    "common": {
        "label": "Обычное",
        "weight": 70.0,
        "color": (195, 200, 210),
        "border": (135, 145, 160),
    },
    "rare": {
        "label": "Редкое",
        "weight": 20.0,
        "color": (70, 235, 125),
        "border": (45, 185, 95),
    },
    "epic": {
        "label": "Эпическое",
        "weight": 9.0,
        "color": (205, 110, 255),
        "border": (160, 70, 215),
    },
    "ultrarare": {
        "label": "Ультралегендарное",
        "weight": 1.0,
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
        music=None,
        stat_changes=None,
        effect_fn=None,
        unique=False,
    ):
        self.id = upgrade_id
        self.name = name
        self.rarity = rarity if rarity in RARITY_META else "common"
        self.stat_text = stat_text
        self.description = description
        self.icon = icon
        self.sound = sound
        self.music = music
        self.stat_changes = stat_changes or {}
        self.effect_fn = effect_fn
        self.unique = unique
        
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


class StatUpgrade(Upgrade):
    pass


class MemeAudioUpgrade(Upgrade):
    pass


class GameBreakerUpgrade(Upgrade):
    pass


class ImmortalUpgrade(Upgrade):
    def __init__(self, **kwargs):
        kwargs["unique"] = True
        super().__init__(**kwargs)

    def apply(self, player, context=None):
        super().apply(player, context)
        player.is_immortal = True
        player.invulnerable_timer = max(getattr(player, "invulnerable_timer", 0), 999999)


def build_default_upgrades():
    return [
        StatUpgrade(
            upgrade_id="test_common_dmg",
            name="Тест: Урон",
            rarity="common",
            stat_text="+1 урон",
            description="Тестовое обычное улучшение на урон.",
#            icon="upg_dmg.png",
            stat_changes={"damage": 1},
        ),
        StatUpgrade(
            upgrade_id="test_rare_speed",
            name="Тест: Скорость",
            rarity="rare",
            stat_text="+0.6 скорость | Музыка",
            description="Тестовое редкое улучшение: качает скорость и меняет музыку.",
#            icon="upg_speed.png",
            music="menu_bg2.ogg",
            stat_changes={"speed": 0.6},
        ),
        GameBreakerUpgrade(
            upgrade_id="test_epic_overclock",
            name="Тест: Переразгон",
            rarity="epic",
            stat_text="+3 урон, +1 скорострельность",
            description="Тестовое эпическое улучшение с мощным бустом.",
#            icon="upg_epic.png",
            stat_changes={"damage": 3, "fire_rate": 1},
        ),
        ImmortalUpgrade(
            upgrade_id="test_ultra_immortal",
            name="Тест: Неубиваемый",
            rarity="ultrarare",
            stat_text="Полная неуязвимость",
            description="Тестовое ультралегендарное улучшение неубиваемости.",
#            icon="upg_ultra.png",
        ),
    ]


class UpgradeManager:
    HEAL_ON_PICK = 3

    def __init__(self, upgrades=None, sfx_volume=1.0):
        self.all_upgrades = list(upgrades) if upgrades is not None else build_default_upgrades()
        self.picked_ids = set()
        self.sfx_volume = sfx_volume
        self._icon_cache = {}
        self._sound_cache = {}

    def reset_run(self):
        self.picked_ids.clear()
        self._sound_cache.clear()

    def set_sfx_volume(self, sfx_volume):
        self.sfx_volume = max(0.0, min(1.0, float(sfx_volume)))
        for snd in self._sound_cache.values():
            if snd:
                snd.set_volume(0.65 * self.sfx_volume)

    def _get_available_upgrades(self):
        available = []
        for upg in self.all_upgrades:
            if upg.unique and upg.id in self.picked_ids:
                continue
            available.append(upg)
        return available if available else list(self.all_upgrades)

    def roll_two(self):
        pool = self._get_available_upgrades()
        if len(pool) <= 2:
            return list(pool)

        weights = [RARITY_META[u.rarity]["weight"] for u in pool]
        first = random.choices(pool, weights=weights, k=1)[0]

        remaining = [u for u in pool if u.id != first.id]
        if not remaining:
            return [first]

        rem_weights = [RARITY_META[u.rarity]["weight"] for u in remaining]
        second = random.choices(remaining, weights=rem_weights, k=1)[0]
        return [first, second]

    def get_icon(self, upgrade, size=(72, 72)):
        key = (upgrade.icon, size)
        if key in self._icon_cache:
            return self._icon_cache[key]

        surf = pygame.Surface(size, pygame.SRCALPHA)
        meta = RARITY_META.get(upgrade.rarity, RARITY_META["common"])
        pygame.draw.rect(surf, (38, 40, 50, 220), surf.get_rect(), border_radius=10)
        pygame.draw.rect(surf, meta["border"], surf.get_rect(), width=2, border_radius=10)

        if upgrade.icon:
            candidate_paths = [
                os.path.join("assets", "sprites", "upgrades", upgrade.icon),
                os.path.join("assets", "sprites", upgrade.icon),
            ]
            for path in candidate_paths:
                if os.path.exists(path):
                    try:
                        img = pygame.image.load(path).convert_alpha()
                        surf = pygame.transform.scale(img, size)
                        break
                    except pygame.error:
                        pass

        self._icon_cache[key] = surf
        return surf

    def _play_upgrade_sound(self, upgrade):
        if not upgrade.sound or not pygame.mixer.get_init():
            return
        if upgrade.sound not in self._sound_cache:
            snd = None
            candidate_paths = [
                os.path.join("assets", "sound", "upgrades", upgrade.sound),
                os.path.join("assets", "sound", "ui", upgrade.sound),
                os.path.join("assets", "sound", upgrade.sound),
            ]
            for path in candidate_paths:
                if os.path.exists(path):
                    try:
                        snd = pygame.mixer.Sound(path)
                        snd.set_volume(0.65 * self.sfx_volume)
                        break
                    except pygame.error:
                        pass
            self._sound_cache[upgrade.sound] = snd

        snd = self._sound_cache.get(upgrade.sound)
        if snd:
            snd.play()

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
                    pygame.mixer.music.play(-1)
                except pygame.error:
                    pass
                break

    def select_upgrade(self, upgrade, player, context=None):
        if upgrade is None or player is None:
            return

        upgrade.apply(player, context)

        if hasattr(player, "heal"):
            player.heal(self.HEAL_ON_PICK)
        elif hasattr(player, "hp") and hasattr(player, "max_hp"):
            player.hp = min(player.max_hp, player.hp + self.HEAL_ON_PICK)

        self.picked_ids.add(upgrade.id)
        self._play_upgrade_sound(upgrade)
        self._play_upgrade_music(upgrade)