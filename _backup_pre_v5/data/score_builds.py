#!/usr/bin/env python3
"""
Terraria Fargo's Souls Mod 2.0 (Returnal) — v4.2 Real-Stat Scoring Engine
=============================================================================================
Pure Terraria 1.4.4.9 + Fargo's Souls Mod 2.0 (Returnal) + Fargo's Mutant Mod (NO Calamity).

Evaluates 5 class builds (Melee, Ranged, Magic, Summoner, Mixed) BEFORE EVERY SINGLE ONE
of the 35 bosses across 4 distinct difficulties (35 x 5 x 4 = 700 evaluations):
  - classic   : Vanilla Classic (k_diff=0.50, 5/5/5 slots, Eternity OFF)
  - expert    : Vanilla Expert  (k_diff=0.75, 5/6/6 slots, Eternity OFF)
  - eternity  : Expert + Mutant's Gift (k_diff=0.75, 5/6/7 slots w/ Post-Cultist Mutant's Pact)
  - masochist : Master + Mutant's Gift (k_diff=1.00, 6/7/8 slots w/ Post-Cultist Mutant's Pact)

Where the numbers come from (see data/v4-degisiklikler.md):
  - KOD    : read from the FargosSoulsMod `2.0` branch source (Fargo content, Eternity boss multipliers and debuffs).
  - OYUN   : read from tModLoader.dll 1.4.4.9 (vanilla weapons, armor defense, boss life).
  - TAHMİN : representative boss hit damage, hits per use (`proj`), pierce/homing factors, uptimes and every `effect_dps`.
Scores are therefore a comparison aid, not a measurement: `close_options` lists the classes
that would win if one hits-per-use estimate were 25% off.

DPS, EHP, mobility and sustain are computed from the equipped weapons, armor and accessories;
no build has a hand-set rating, and the result does not depend on candidate order.

Usage:
  python data/score_builds.py
  python data/score_builds.py --json
  python data/score_builds.py --boss 35
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from dataclasses import dataclass, field, replace
from functools import lru_cache
from typing import Dict, List, Optional, Sequence, Tuple


# ---------------------------------------------------------------------------
# 1. 2.0 Difficulty Parameters & Strict Slot Caps
# ---------------------------------------------------------------------------

DIFFICULTY_KEYS: Tuple[str, ...] = ("classic", "expert", "eternity", "masochist")

DIFFICULTY_PARAMS: Dict[str, Dict[str, object]] = {
    "classic": {
        "label": "Classic",
        "def_mult": 0.50,
        "eternity_on": False,
        "is_masochist": False,
        "slots_prehm": 5,
        "slots_hm": 5,
        "slots_post_cultist": 5,
        "pact_active": False,
        "mobility_w_bonus": 0,
        "sustain_w_bonus": 0,
    },
    "expert": {
        "label": "Expert",
        "def_mult": 0.75,
        "eternity_on": False,
        "is_masochist": False,
        "slots_prehm": 5,
        "slots_hm": 6,
        "slots_post_cultist": 6,
        "pact_active": False,
        "mobility_w_bonus": 0,
        "sustain_w_bonus": 0,
    },
    "eternity": {
        "label": "Eternity",
        "def_mult": 0.75,
        "eternity_on": True,
        "is_masochist": False,
        "slots_prehm": 5,
        "slots_hm": 6,
        "slots_post_cultist": 7,  # 6 regular + 1 Mutant's Pact (Fargo-only, Post-Cultist)
        "pact_active": True,
        "mobility_w_bonus": 0,
        "sustain_w_bonus": 0,
    },
    "masochist": {
        "label": "Masochist",
        "def_mult": 1.00,
        "eternity_on": True,
        "is_masochist": True,
        "slots_prehm": 6,
        "slots_hm": 7,
        "slots_post_cultist": 8,  # 7 regular + 1 Mutant's Pact (Fargo-only, Post-Cultist)
        "pact_active": True,
        "mobility_w_bonus": 1,
        "sustain_w_bonus": 1,
    },
}


# Mounts. KOD: Terraria.Mount.Initialize / Mount.RunSpeed (tModLoader.dll) and ItemDropDatabase.
#   speed: top speed in px/tick; dash: MountData.dashSpeed when it is lower than that; air: how it stays up; hitbox: heightBoost in px (player is 42 px tall)
#   gate: first boss it can be used on; diff: easiest difficulty that drops it; flies: Low Ground dismounts it
# While mounted the game zeroes wings and rocket boots, replaces run speed and blocks dashes (Player.Update,
# Player.DashMovement, Fargo DashManager.cs), so gear mobility does not count.
MOUNT_AIR = {"infinite": 4.8, "hover": 3.6, "timed": 2.7}  # TAHMİN, on the wings' mobility scale; a number is jump height in px
MOUNT_DB: Dict[str, Dict[str, object]] = {
    "Fuzzy Carrot":        {"speed": 7.8, "air": 75, "hitbox": 20, "gate": 1, "src": "Angler görev ödülü"},
    "Slimy Saddle":        {"speed": 4.0, "air": 99, "hitbox": 20, "gate": 3, "src": "King Slime (%25, çantadan %50)"},
    "Honeyed Goggles":     {"speed": 4.0, "dash": 2.0, "air": "hover", "hitbox": 16, "gate": 8, "flies": True, "src": "Queen Bee (%5, çantadan %11)"},
    "Blessed Apple":       {"speed": 12.0, "air": 80, "hitbox": 34, "gate": 12, "src": "Unicorn (%2.5, Expert+ %3.3)"},
    "Ancient Horn":        {"speed": 8.0, "air": 160, "hitbox": 8, "gate": 12, "src": "Basilisk (%2)"},
    "Goat Skull":          {"speed": 12.0, "air": 80, "hitbox": 34, "gate": 12, "diff": "masochist", "src": "Wall of Flesh (Master, %25)"},
    "Scaly Truffle":       {"speed": 9.0, "air": "timed", "hitbox": 20, "gate": 12, "flies": True, "src": "Hardmode'da kar + Hallow/Corruption/Crimson balıkçılığı"},
    "Gelatinous Pillion":  {"speed": 5.5, "air": "timed", "hitbox": 20, "gate": 13, "flies": True, "src": "Queen Slime (%25, çantadan %50)"},
    "The Black Spot":      {"speed": 7.0, "dash": 6.0, "air": "infinite", "hitbox": 24, "gate": 13, "flies": True, "diff": "masochist", "src": "Flying Dutchman (Master, %25)"},
    "Reindeer Bells":      {"speed": 12.0, "air": "timed", "hitbox": 20, "gate": 19, "flies": True, "src": "Ice Queen (Frost Moon 15. dalga, %6.7)"},
    "Witch's Broom":       {"speed": 9.0, "air": "infinite", "hitbox": 0, "gate": 19, "flies": True, "diff": "expert", "src": "Mourning Wood (Pumpkin Moon, Expert+, en çok %20)"},
    "Hexxed Branch":       {"speed": 16.0, "air": 98, "hitbox": 25, "gate": 19, "diff": "masochist", "src": "Mourning Wood (Master, %25)"},
    "Brain Scrambler":     {"speed": 8.0, "air": 220, "hitbox": 16, "gate": 20, "src": "Scutlix (Martian Madness, %3.3)"},
    "Cosmic Car Key":      {"speed": 8.0, "air": "infinite", "hitbox": 16, "gate": 20, "flies": True, "src": "Martian Saucer (altı ödülden biri)"},
    # Mount.RunSpeed: 2 + 13.5 in the air, halved unless wet, raining, under half HP or "dripping"
    "Shrimpy Truffle":     {"speed": 7.75, "dash": 1.0, "air": "infinite", "hitbox": 14, "gate": 22, "flies": True, "diff": "expert", "src": "Duke Fishron çantası (Expert+, %100)"},
}
# KOD MutantAntibodies.cs / MarkoftheMaster.cs / MasochistSoul.cs keep a Shrimpy Truffle rider "dripping":
# full speed and Mount.UpdateEffects' +15% damage for the whole fight
FISHRON_KEEPERS = {"Mutant Antibodies", "Mark of the Master", "Soul of the Master"}
# KOD ValhallaKnightEnchant.cs / SquireEnchant.cs / WillForce.cs / TerrariaSoul.cs: mount dashSpeed x1.5 and a dash that works while mounted
MOUNT_BOOSTERS = {"Valhalla Knight Enchantment", "Force of Will", "Soul of Terraria"}
MOUNT_MARGIN = 0.5  # a smaller lead is inside the error of the TAHMİN values, so the build stays on foot
LOW_GROUND_BOSSES = {9, 19}  # KOD LowGroundBuff.cs: flying mounts are dismissed (Eternity/Masochist)


def mount_stats(name: str, accessories: Sequence[str]) -> Tuple[float, float, float]:
    """(mobility on the gear scale, damage bonus, hit-rate multiplier). The scale factors are TAHMİN."""
    m = MOUNT_DB[name]
    empowered = name == "Shrimpy Truffle" and any(a in FISHRON_KEEPERS for a in accessories)
    speed = 15.5 if empowered else float(m["speed"])  # type: ignore[arg-type]
    if any(a in MOUNT_BOOSTERS for a in accessories):
        speed = max(speed, 1.5 * float(m.get("dash", m["speed"])))  # type: ignore[arg-type]
    air = MOUNT_AIR[m["air"]] if isinstance(m["air"], str) else min(2.5, float(m["air"]) / 100.0)  # type: ignore[arg-type]
    return min(10.0, min(5.0, 0.32 * speed) + air), 0.15 if empowered else 0.0, 1.0 + 0.5 * float(m["hitbox"]) / 62.0  # type: ignore[arg-type]


def slot_cap_for(boss_index: int, diff_key: str) -> Tuple[int, bool]:
    """Return (max_slots, has_fargo_pact_slot) for a given boss index (1..35) and difficulty."""
    p = DIFFICULTY_PARAMS[diff_key]
    if boss_index <= 11:
        return int(p["slots_prehm"]), False
    if boss_index <= 23:
        return int(p["slots_hm"]), False
    # Boss #24 (Moon Lord) and Post-ML (#25..#35) are Post-Lunatic Cultist (Mutant's Pact unlocked!)
    return int(p["slots_post_cultist"]), bool(p["pact_active"])


def effective_dr(dr_raw: float, is_eternity: bool) -> float:
    """
    Verified Fargo's Souls 2.0 (HitEffectsPlayer.cs#L239-L252):
      - Classic / Expert (Eternity OFF): vanilla additive DR (capped at 95% sanity).
      - Eternity / Masochist (Eternity ON): NO 75% hard cap; past 15% DR:
            dr_eff = 1 - 0.85 ** (dr_raw / 0.15)
    """
    dr = max(0.0, dr_raw)
    if not is_eternity:
        return min(0.95, dr)
    if dr < 0.15:
        return dr
    return 1.0 - (0.85 ** (dr / 0.15))


# ---------------------------------------------------------------------------
# 2. Item Classification Helpers (Fargo Pact Slot, Eternity-Only, Wings)
# ---------------------------------------------------------------------------

ETERNITY_ONLY_ITEMS = {
    "Slimy Shield", "Agitating Lens", "Accursed Ankh", "Rotting Heart",
    "Gutted Heart", "The Queen's Stinger", "Necromantic Brew", "Deer Sinew",
    "Sparkling Adoration", "Pungent Eyeball", "Supreme Deathbringer Fairy",
    "Gelic Wings", "Remote Control", "Reinforced Plating",
    "Fused Lens", "Dubious Circuitry", "Pure Heart", "Biotonic",
    "Magical Bulb", "Lihzahrd Treasure Box", "Betsy's Heart", "Mutant Antibodies",
    "Precision Seal", "Mark of the Master", "Verdant Doomsayer Mask", "Chalice of the Moon",
    "Lithospheric Lantern", "Anabasis Cell", "Burning Desire", "Soul of the Master",
    "Mutant's Pact", "Box of Gizmos", "Squeaky Toy", "Nymph's Perfume",
}

# Vanilla "Expert Mode-exclusive" düşüşler: Classic dünyada elde edilemez.
EXPERT_ONLY_ITEMS = {
    "Shield of Cthulhu", "Worm Scarf", "Brain of Confusion", "Hive Pack",
    "Soaring Insignia", "Celestial Starboard",
}

WINGS_SET = {
    "Fledgling Wings", "Gelic Wings", "Fairy Wings", "Harpy Wings", "Frozen Wings",
    "Flame Wings", "Butterfly Wings", "Spooky Wings", "Festive Wings", "Betsy's Wings",
    "Fishron Wings", "Empress Wings", "Celestial Starboard",
    "Fairy/Frozen Wings", "Gelic/Frozen Wings", "Gelic/Butterfly Wings",
    "Butterfly/Flame Wings", "Steampunk/Spooky Wings", "Fishron/Empress Wings",
    "Empress/Fishron Wings", "Flight Mastery Soul", "Bee Enchantment", "Force of Life",
}

MEGA_SOUL_CHILDREN = {
    "Soul of the Master": {
        "Mark of the Master", "Chalice of the Moon", "Verdant Doomsayer Mask",
        "Lithospheric Lantern", "Biotonic", "Dubious Circuitry", "Pure Heart",
        "Supreme Deathbringer Fairy", "Betsy's Heart", "Precision Seal", "Mutant Antibodies",
    },
    # Combo accessories already grant their ingredients' effects (KOD: AddRecipes)
    "Supreme Deathbringer Fairy": {"Slimy Shield", "Agitating Lens", "The Queen's Stinger", "Necromantic Brew"},
    "Pure Heart": {"Gelic Wings"},
    "Dubious Circuitry": {"Fused Lens", "Remote Control", "Reinforced Plating"},
    "Verdant Doomsayer Mask": {"Magical Bulb", "Lihzahrd Treasure Box"},
    "Mark of the Master": {"Betsy's Heart", "Mutant Antibodies", "Precision Seal", "Chalice of the Moon"},
    "Burning Desire": {"Sparkling Adoration"},
    # Vanilla combos (vanilla recipes)
    "Ankh Shield": {"Bezoar", "Obsidian Shield", "Cobalt Shield"},
    "Obsidian Shield": {"Cobalt Shield"},
    "Hero Shield": {"Paladin's Shield", "Cobalt Shield"},
    "Frozen Shield": {"Paladin's Shield", "Cobalt Shield"},
    "Star Veil": {"Cross Necklace"},
    "Charm of Myths": {"Band of Regeneration"},
    "Stinger Necklace": {"Shark Tooth Necklace"},
    "Tiger Climbing Gear": {"Climbing Claws", "Shoe Spikes"},
    # Dashes do not stack
    "Master Ninja Gear": {"Tabi", "Shield of Cthulhu", "Tiger Climbing Gear", "Climbing Claws", "Shoe Spikes"},
    "Soul of Dimensions": {
        "Celestial Starboard", "Aeolus Boots", "Supersonic Soul",
        "Flight Mastery Soul", "Colossus Soul", "Empress Wings",
    },
    "Soul of the Universe": {
        "Berserker's Soul", "Sniper's Soul", "Arch Wizard's Soul", "Conjurist's Soul",
    },
    "Soul of Terraria": {
        "Force of Timber", "Force of Terra", "Force of Earth", "Force of Nature",
        "Force of Life", "Force of Death", "Force of Spirit", "Force of Will",
        "Force of Cosmos",
    },
}


def is_fargo_pact_item(name: str) -> bool:
    """True if item is allowed in the Mutant's Pact Fargo-only slot (EModeAccessorySlot.cs)."""
    n = name.strip()
    return (
        n.endswith("Enchantment")
        or n.startswith("Force of ")
        or n == "Force of Terra"
        or "Soul" in n
    )


def parse_backtick_items(text: str) -> List[str]:
    """Extract clean item names from backtick-delimited or comma/+ separated strings."""
    if not text or not text.strip():
        return []
    found = re.findall(r"`([^`]+)`", text)
    if found:
        # Filter out pure ammo annotations like (`Holy Arrows`) if parenthesized right after a weapon
        cleaned: List[str] = []
        for item in found:
            s = item.strip()
            if s and s not in cleaned:
                cleaned.append(s)
        return cleaned
    parts = [p.strip() for p in re.split(r"[,+]", text) if p.strip()]
    return parts


def parse_primary_weapons(weapons_str: str) -> Tuple[List[str], List[str]]:
    """
    Split a weapons string into (primary_weapons, support_weapons_or_ammo).
    Parenthesized backtick items like `Daedalus Stormbow` (`Holy Arrows`) are treated as ammo,
    not separate weapons.
    """
    if not weapons_str or not weapons_str.strip():
        return [], []
    # Remove parenthesized ammo notes first
    ammo_notes = re.findall(r"\(([^)]+)\)", weapons_str)
    no_parens = re.sub(r"\([^)]*\)", "", weapons_str)
    raw = parse_backtick_items(no_parens)
    primary: List[str] = []
    support: List[str] = []
    for w in raw:
        if w in SUPPORT_ONLY_WEAPONS:
            support.append(w)
        else:
            primary.append(w)
    return primary, support + ammo_notes


SUPPORT_ONLY_WEAPONS = {
    "Golden Shower", "Betsy's Wrath", "Flask of Ichor", "Nimbus Rod",
    "Houndius Shootius", "Abigail's Flower", "Flinx Staff", "Vampire Frog Staff",
    "Hornet Staff", "Imp Staff", "Blade Staff", "Sanguine Staff", "Raven Staff",
    "Xeno Staff", "Stardust Cell Staff", "Staff of Unleashed Ocean",
}


# ---------------------------------------------------------------------------
# 3. Real-Stat Databases (WEAPON_DB, ARMOR_DB, ACCESSORY_DB)
# ---------------------------------------------------------------------------
# Weapon fields:
#   dmg: base weapon damage (Terraria 1.4.4.9 / Fargo 2.0)
#   use: useTime in ticks (60 ticks = 1 sec)
#   proj: effective projectile/hit multiplier per use
#   cls: "Melee" | "Ranged" | "Magic" | "Summon"
#   crit: base crit chance (default 0.04)
#   homing: 0.0..1.0 (boosts uptime on mobile bosses; halves Adamantite Ench speed)
#   pierce: 1.0..2.2 (multiplier on multi-part/pierce bosses)
#   ammo: flat ammo damage added to base_dmg
#   apen: flat armor penetration from weapon/ammo (e.g. Ichor Bullet/Dart)
#   et_dmg: verified 2.0 Eternity damage multiplier (EModeItemBalance.cs)
#   et_spd: verified 2.0 Eternity speed multiplier (EModeItemBalance.cs)
#   adam_ex: True if exempt from Adamantite Enchantment fire rate (1.4.4 swords, spears, whips, minions)
#   dot: True if heavily DoT-reliant (penalized on Champion of Life)
#   reflect: True if projectile-reflection risk on Champion of Spirit

# Vanilla dmg/crit/use were read from tModLoader.dll (1.4.4.9). `use` is ticks per swing or volley.
# For flails dmg is the thrown hit (2x base). For minions and held guns `use` is the hit interval (TAHMİN).
WEAPON_DB: Dict[str, Dict[str, object]] = {
    # Test / Starter weapon (must collapse DPS when swapped in!)
    "Copper Shortsword":       {"dmg": 5,   "use": 13, "proj": 1.0, "cls": "Melee",  "homing": 0.0,  "pierce": 1.0,  "adam_ex": True},
    # Pre-Hardmode Melee
    "Platinum Broadsword":     {"dmg": 16,  "use": 17, "proj": 1.1, "cls": "Melee",  "homing": 0.0,  "pierce": 1.05, "adam_ex": True},
    "Mace":                    {"dmg": 18,  "use": 45, "proj": 1.6, "cls": "Melee",  "homing": 0.0,  "pierce": 1.25, "adam_ex": True},
    "Ice Boomerang":           {"dmg": 21,  "use": 20, "proj": 1.0, "cls": "Melee",  "homing": 0.0,  "pierce": 1.0, "crit": 0.06},
    "Enchanted Sword":         {"dmg": 23,  "use": 20, "proj": 1.4, "cls": "Melee",  "homing": 0.0,  "pierce": 1.15},
    "Blade of Grass":          {"dmg": 18,  "use": 20, "proj": 1.6, "cls": "Melee",  "homing": 0.0,  "pierce": 1.25, "adam_ex": True},
    "Starfury":                {"dmg": 25,  "use": 20, "proj": 1.4, "cls": "Melee",  "homing": 0.15, "pierce": 1.15, "et_dmg": 0.80},
    "Leash of Cthulhu": {"dmg": 250, "use": 16, "proj": 2.4, "cls": "Melee", "pierce": 1.35, "adam_ex": True},  # KOD stat, TAHMİN proj; Post-ML (Eyeleash + 10 Luminite)
    "The Rotted Fork":         {"dmg": 17,  "use": 31, "proj": 1.8, "cls": "Melee",  "homing": 0.0,  "pierce": 1.55, "adam_ex": True},
    "Volcano":                 {"dmg": 40,  "use": 40, "proj": 1.7, "cls": "Melee",  "homing": 0.0,  "pierce": 1.50, "adam_ex": True},
    "Sunfury":                 {"dmg": 64,  "use": 45, "proj": 1.8, "cls": "Melee",  "homing": 0.0,  "pierce": 1.45, "adam_ex": True, "crit": 0.11},
    "Night's Edge":            {"dmg": 40,  "use": 25, "proj": 2.2, "cls": "Melee",  "homing": 0.10, "pierce": 1.65, "adam_ex": True},
    # Pre-Hardmode Ranged
    "Platinum/Gold Bow":       {"dmg": 13,  "use": 25, "proj": 1.0, "cls": "Ranged", "ammo": 10, "pierce": 1.45},
    "Demon/Tendon Bow":        {"dmg": 19,  "use": 30, "proj": 1.0, "cls": "Ranged", "ammo": 10, "pierce": 1.45},
    "Boomstick":               {"dmg": 14,  "use": 40, "proj": 3.5, "cls": "Ranged", "ammo": 7,  "pierce": 1.05},
    "Minishark":               {"dmg": 6,   "use": 8,  "proj": 1.0, "cls": "Ranged", "ammo": 7,  "pierce": 1.0},
    "Musket":                  {"dmg": 31,  "use": 32, "proj": 1.0, "cls": "Ranged", "ammo": 7,  "et_spd": 0.75, "crit": 0.11},
    "The Bee's Knees":         {"dmg": 23,  "use": 23, "proj": 2.5, "cls": "Ranged", "ammo": 5,  "homing": 0.85, "pierce": 1.15},
    "Molten Fury":             {"dmg": 31,  "use": 22, "proj": 1.0, "cls": "Ranged", "ammo": 10, "pierce": 1.30, "et_dmg": 0.75},
    "Phoenix Blaster":         {"dmg": 30,  "use": 14, "proj": 1.0, "cls": "Ranged", "ammo": 8,  "et_dmg": 0.80},
    "Hellwing Bow":            {"dmg": 22,  "use": 13, "proj": 1.3, "cls": "Ranged", "ammo": 5,  "pierce": 1.55},
    "Beenades":                {"dmg": 12,  "use": 15, "proj": 2.8, "cls": "Ranged", "homing": 0.80, "pierce": 1.30},
    "Star Cannon":             {"dmg": 55,  "use": 12, "proj": 1.0, "cls": "Ranged", "pierce": 1.55, "et_dmg": 0.60},
    # Pre-Hardmode Magic
    "Diamond Staff":           {"dmg": 23,  "use": 26, "proj": 1.1, "cls": "Magic",  "pierce": 1.20},
    "Vilethorn":               {"dmg": 10,  "use": 28, "proj": 2.4, "cls": "Magic",  "pierce": 1.80},
    "Space Gun":               {"dmg": 17,  "use": 17, "proj": 1.1, "cls": "Magic",  "pierce": 1.25},
    "Water Bolt":              {"dmg": 19,  "use": 17, "proj": 1.3, "cls": "Magic",  "pierce": 1.50},
    "Demon Scythe":            {"dmg": 35,  "use": 20, "proj": 1.6, "cls": "Magic",  "pierce": 1.65},  # 2.0: nerf REMOVED!
    # Pre-Hardmode Summon
    "Snapthorn":               {"dmg": 18,  "use": 30, "proj": 1.2, "cls": "Summon", "homing": 0.75, "pierce": 1.20, "adam_ex": True},
    "Spinal Tap":              {"dmg": 27,  "use": 30, "proj": 1.3, "cls": "Summon", "homing": 0.80, "pierce": 1.35, "adam_ex": True},
    # Hardmode Melee
    "Shadowflame Knife":       {"dmg": 38,  "use": 12, "proj": 1.25,"cls": "Melee",  "homing": 0.15, "pierce": 1.25, "crit": 0.07},
    "Drippler Crippler":       {"dmg": 110, "use": 40, "proj": 1.9, "cls": "Melee",  "pierce": 1.50, "adam_ex": True},
    "Bananarang":              {"dmg": 45,  "use": 11, "proj": 1.4, "cls": "Melee",  "pierce": 1.15},
    "True Night's Edge":       {"dmg": 70,  "use": 32, "proj": 2.6, "cls": "Melee",  "pierce": 1.70, "adam_ex": True},
    "True Excalibur":          {"dmg": 72,  "use": 18, "proj": 1.9, "cls": "Melee",  "pierce": 1.50, "adam_ex": True},
    "Terra Blade":             {"dmg": 85,  "use": 18, "proj": 2.7, "cls": "Melee",  "pierce": 1.75, "adam_ex": True},
    "The Dicer": {"dmg": 60, "use": 25, "proj": 2.2, "cls": "Melee", "pierce": 1.35, "adam_ex": True},  # KOD stat, TAHMİN proj
    "Influx Waver":            {"dmg": 100, "use": 20, "proj": 2.3, "cls": "Melee",  "pierce": 1.25},
    "Vampire Knives":          {"dmg": 29,  "use": 16, "proj": 4.2, "cls": "Melee",  "pierce": 1.05},
    "Daybreak":                {"dmg": 150, "use": 16, "proj": 1.9, "cls": "Melee",  "dot": True, "adam_ex": True},
    "Solar Eruption":          {"dmg": 105, "use": 20, "proj": 2.6, "cls": "Melee",  "pierce": 1.75, "et_dmg": 1.25, "adam_ex": True},  # 2.0 +25% buff!
    # Hardmode Ranged
    "Dart Rifle":              {"dmg": 52,  "use": 38, "proj": 2.6, "cls": "Ranged", "ammo": 10, "apen": 15, "pierce": 1.35},
    "Dart Rifle/Pistol":       {"dmg": 52,  "use": 38, "proj": 2.6, "cls": "Ranged", "ammo": 10, "apen": 15, "pierce": 1.35},
    "Onyx Blaster":            {"dmg": 24,  "use": 48, "proj": 5.2, "cls": "Ranged", "ammo": 13, "apen": 15},
    "Daedalus Stormbow":       {"dmg": 38,  "use": 19, "proj": 3.3, "cls": "Ranged", "ammo": 12, "pierce": 1.70, "et_spd": 0.70},  # 2.0 -30% spd
    "Megashark":               {"dmg": 25,  "use": 7,  "proj": 1.0, "cls": "Ranged", "ammo": 11, "homing": 0.55},
    "Super Star Shooter":      {"dmg": 60,  "use": 18, "proj": 1.7, "cls": "Ranged", "pierce": 1.85},  # 2.0: nerf REMOVED!
    "Chlorophyte Shotbow":     {"dmg": 34,  "use": 19, "proj": 2.5, "cls": "Ranged", "ammo": 12},
    "Snowman Cannon":          {"dmg": 67,  "use": 15, "proj": 1.6, "cls": "Ranged", "ammo": 65, "homing": 0.90, "pierce": 1.40},  # 2.0: nerf REMOVED!
    "Chain Gun":               {"dmg": 31,  "use": 4,  "proj": 1.0, "cls": "Ranged", "ammo": 9,  "homing": 0.50},
    "Tsunami":                 {"dmg": 53,  "use": 24, "proj": 5.0, "cls": "Ranged", "ammo": 13, "pierce": 1.25},
    "Eventide":                {"dmg": 50,  "use": 30, "proj": 4.5, "cls": "Ranged", "ammo": 12, "pierce": 1.35},
    "Vortex Beater":           {"dmg": 50,  "use": 5,  "proj": 1.25,"cls": "Ranged", "ammo": 9,  "homing": 0.65},
    "Phantasm":                {"dmg": 50,  "use": 12, "proj": 4.8, "cls": "Ranged", "ammo": 13, "et_dmg": 0.80},  # 2.0 -20% dmg
    # Hardmode Magic
    "Sky Fracture":            {"dmg": 38,  "use": 30, "proj": 3.0, "cls": "Magic",  "crit": 0.24},
    "Crystal Serpent":         {"dmg": 40,  "use": 29, "proj": 2.4, "cls": "Magic",  "pierce": 1.30},
    "Meteor Staff":            {"dmg": 50,  "use": 10, "proj": 1.3, "cls": "Magic",  "pierce": 1.40},
    "Refractor Blaster": {"dmg": 30, "use": 4, "proj": 1.5, "cls": "Magic", "pierce": 1.20},  # KOD stat, TAHMİN proj
    "Razorpine":               {"dmg": 48,  "use": 8,  "proj": 2.8, "cls": "Magic",  "et_dmg": 0.70},  # 2.0 -30% dmg
    "Blizzard Staff":          {"dmg": 58,  "use": 5,  "proj": 2.0, "cls": "Magic",  "et_dmg": 0.70, "et_spd": 0.70},  # 2.0 -30%/-30%
    "Laser Machinegun":        {"dmg": 60,  "use": 8,  "proj": 2.0, "cls": "Magic",  "et_dmg": 0.75},
    "Razorblade Typhoon":      {"dmg": 85,  "use": 40, "proj": 3.4, "cls": "Magic",  "homing": 0.95, "pierce": 1.50},
    "Nebula Blaze":            {"dmg": 130, "use": 12, "proj": 1.3, "cls": "Magic",  "homing": 0.85, "et_dmg": 0.80},  # 2.0 -20% dmg
    "Nebula Arcanum":          {"dmg": 70,  "use": 30, "proj": 3.2, "cls": "Magic",  "homing": 0.75, "pierce": 1.50, "et_dmg": 0.80},
    # Hardmode Summon
    "Cool Whip":               {"dmg": 45,  "use": 30, "proj": 1.3, "cls": "Summon", "homing": 0.85, "adam_ex": True},
    "Durendal":                {"dmg": 55,  "use": 28, "proj": 1.4, "cls": "Summon", "homing": 0.85, "adam_ex": True},
    "Morning Star":            {"dmg": 165, "use": 35, "proj": 1.1, "cls": "Summon", "homing": 0.80, "et_dmg": 0.70, "adam_ex": True, "crit": 0.14},
    "Dark Harvest":            {"dmg": 100, "use": 27, "proj": 1.5, "cls": "Summon", "homing": 0.90, "pierce": 1.30, "adam_ex": True},
    "Kaleidoscope":            {"dmg": 180, "use": 30, "proj": 1.5, "cls": "Summon", "homing": 0.95, "crit": 0.04, "adam_ex": True},
    # Post-Moon Lord Weapons
    "Zenith":                  {"dmg": 190, "use": 30, "proj": 9.5, "cls": "Melee",  "homing": 0.95, "pierce": 1.65, "adam_ex": True, "crit": 0.14},
    "Star Wrath":              {"dmg": 170, "use": 16, "proj": 3.6, "cls": "Melee",  "pierce": 1.35, "adam_ex": True},
    "S.D.M.G.":                {"dmg": 85,  "use": 5,  "proj": 1.0, "cls": "Ranged", "ammo": 15, "homing": 0.55, "reflect": True, "crit": 0.14},
    "Dragon's Breath": {"dmg": 55, "use": 45, "proj": 4.0, "cls": "Ranged", "pierce": 1.35},  # KOD stat, TAHMİN proj; Post-Betsy
    "Last Prism":              {"dmg": 100, "use": 10, "proj": 5.4, "cls": "Magic",  "pierce": 1.60, "et_dmg": 0.75, "adam_ex": True},
    "Lunar Flare":             {"dmg": 100, "use": 10, "proj": 1.9, "cls": "Magic",  "pierce": 1.45},
    "Terraprisma":             {"dmg": 90,  "use": 15, "proj": 1.0, "cls": "Summon", "homing": 1.0,  "adam_ex": True},  # TAHMİN: minyon başına ~4 vuruş/sn üst sınır
    "Stardust Dragon Staff":   {"dmg": 40,  "use": 16, "proj": 2.4, "cls": "Summon", "homing": 0.95, "pierce": 1.50, "et_dmg": 0.67, "adam_ex": True},
    "The Blender": {"dmg": 198, "use": 25, "proj": 3.2, "cls": "Melee", "homing": 0.60, "pierce": 1.50, "adam_ex": True},  # KOD stat, TAHMİN proj (alt sınır; yoyo 7 tick'te bir vurur)
    "Gemini Glaives": {"dmg": 300, "use": 60, "proj": 5.0, "cls": "Melee", "homing": 0.60, "pierce": 1.35},  # KOD stat, TAHMİN proj; Post-Abom
    "Styx Gazer": {"dmg": 1700, "use": 22, "proj": 2.0, "cls": "Melee", "pierce": 1.55, "adam_ex": True},  # KOD stat, TAHMİN proj; POST-MUTANT, hiçbir adayda kullanılamaz
    "Staff of Unleashed Ocean": {"dmg": 240, "use": 36, "proj": 1.2, "cls": "Summon", "homing": 0.95, "apen": 400, "adam_ex": True},  # KOD stat, TAHMİN proj; 1 slot, AbomBag düşüşü
    # Support Minions / Sentries (used for free passive DPS + pure Summoner scaling)
    "Abigail's Flower":        {"dmg": 6,  "use": 36, "proj": 1.0, "cls": "Summon", "homing": 0.85, "adam_ex": True},
    "Flinx Staff":             {"dmg": 8,  "use": 30, "proj": 1.0, "cls": "Summon", "homing": 0.85, "adam_ex": True},
    "Vampire Frog Staff":      {"dmg": 11,  "use": 30, "proj": 1.0, "cls": "Summon", "homing": 0.85, "adam_ex": True},
    "Hornet Staff":            {"dmg": 12,  "use": 34, "proj": 1.0, "cls": "Summon", "homing": 0.80, "adam_ex": True},
    "Imp Staff":               {"dmg": 17,  "use": 36, "proj": 1.0, "cls": "Summon", "homing": 0.80, "adam_ex": True},
    "Blade Staff":             {"dmg": 6,  "use": 15, "proj": 1.2, "cls": "Summon", "homing": 1.0,  "apen": 25, "adam_ex": True},
    "Sanguine Staff":          {"dmg": 35,  "use": 24, "proj": 1.2, "cls": "Summon", "homing": 1.0,  "adam_ex": True},
    "Raven Staff":             {"dmg": 55,  "use": 22, "proj": 1.3, "cls": "Summon", "homing": 0.95, "adam_ex": True},
    "Xeno Staff":              {"dmg": 36,  "use": 20, "proj": 1.4, "cls": "Summon", "homing": 1.0,  "et_dmg": 0.70, "adam_ex": True},
    "Stardust Cell Staff":     {"dmg": 60,  "use": 22, "proj": 1.4, "cls": "Summon", "homing": 0.95, "dot": True, "adam_ex": True},
    "Houndius Shootius":       {"dmg": 24,  "use": 40, "proj": 1.0, "cls": "Summon", "homing": 0.70, "adam_ex": True},
    "Nimbus Rod":              {"dmg": 30,  "use": 22, "proj": 1.5, "cls": "Magic",  "pierce": 1.60},
    "Golden Shower":           {"dmg": 30,  "use": 18, "proj": 1.0, "cls": "Magic",  "apen": 15},
    "Betsy's Wrath":           {"dmg": 100,  "use": 30, "proj": 1.0, "cls": "Magic",  "apen": 40},  # 25 in Eternity!
    "Eyeleash": {"dmg": 9, "use": 25, "proj": 1.8, "cls": "Melee", "pierce": 1.25, "adam_ex": True},  # KOD stat, TAHMİN proj
    "Twinrangs": {"dmg": 28, "use": 35, "proj": 2.0, "cls": "Melee", "pierce": 1.15},  # KOD stat, TAHMİN proj
    "The Big Sting": {"dmg": 484, "use": 33, "proj": 1.3, "cls": "Ranged", "ammo": 10, "crit": 0.22, "pierce": 1.15},  # KOD stat, TAHMİN proj; Post-ML
    "Dragon's Demise": {"dmg": 190, "use": 6, "proj": 1.35, "cls": "Ranged", "homing": 0.30, "pierce": 1.35},  # KOD stat, TAHMİN proj; Post-Abom
    "Nuke Fishron": {"dmg": 2000, "use": 80, "proj": 1.0, "cls": "Ranged"},  # KOD stat, TAHMİN proj; patlama kodda hasar vermiyor
    "Diffractor Blaster": {"dmg": 580, "use": 24, "proj": 1.8, "cls": "Magic", "pierce": 1.40},  # KOD stat, TAHMİN proj; Post-Abom
    "Omniscience Staff": {"dmg": 250, "use": 37, "proj": 1.0, "cls": "Summon", "homing": 0.95, "adam_ex": True},  # KOD stat, TAHMİN proj; 2 slot, proj slot başına
}


# Armor DB: defense, dr, dmg, crit, atk_spd, minions, regen, dodge, mobility, graze, hp
ARMOR_DB: Dict[str, Dict[str, object]] = {
    # Pre-Hardmode
    "Platinum Armor":          {"def": 20},
    "Gladiator Armor":         {"def": 16, "kb_imm": 1.0},
    "Jungle Armor": {"def": 17, "crit": 0.12, "cls": "Magic"},
    "Crimson Armor":           {"def": 19, "dmg": 0.09, "regen": 2.5},
    "Necro Armor": {"def": 19, "dmg": 0.15, "crit": 0.10, "cls": "Ranged"},
    "Obsidian Armor": {"def": 15, "dmg": 0.31, "atk_spd": 0.15, "minions": 1, "cls": "Summon"},
    "Molten Armor": {"def": 25, "dmg": 0.17, "crit": 0.07, "atk_spd": 0.07, "cls": "Melee"},
    "Nekomi Armor": {"def": 17, "dmg": 0.07, "crit": 0.07, "dr": 0.04, "minions": 2, "mobility": 0.5, "effect_dps": 15},  # KOD; effect_dps TAHMİN
    # Hardmode
    "Spider Armor": {"def": 20, "dmg": 0.28, "minions": 3, "cls": "Summon"},
    "Forbidden Armor": {"def": 26, "dmg": 0.25, "minions": 2, "cls": "Magic+Summon"},
    "Adamantite Armor":        {"def": 44, "dmg": 0.20, "crit": 0.15, "atk_spd": 0.10},
    "Titanium Armor": {"def": 45, "dmg": 0.19, "crit": 0.15},
    "Adamantite/Titanium Armor": {"def": 45, "dmg": 0.20, "crit": 0.15},
    "Hallowed Armor": {"def": 44, "dmg": 0.17, "crit": 0.15, "dodge": 0.12, "mobility": 0.4, "et_bonus": {"dodge": -0.04}},  # dodge ortalaması TAHMİN
    "Turtle Armor": {"def": 65, "dmg": 0.14, "crit": 0.12, "dr": 0.15, "cls": "Melee"},
    "Shroomite Armor": {"def": 51, "dmg": 0.28, "crit": 0.25, "mobility": 0.5, "cls": "Ranged"},
    "Spectre Armor": {"def": 42, "dmg": 0.25, "crit": 0.17, "cls": "Magic"},
    "Spooky Armor": {"def": 30, "dmg": 0.58, "minions": 4, "mobility": 0.5, "cls": "Summon"},
    "Beetle Armor": {"def": 73, "dmg": 0.16, "crit": 0.08, "dr": 0.25, "cls": "Melee"},
    "Gaia Armor": {"def": 50, "dmg": 0.30, "crit": 0.18, "dr": 0.04, "minions": 2, "mobility": 0.6},  # KOD; Ancient Manipulator ister, yani Post-Cultist
    # Post-Moon Lord
    "Solar Flare Armor": {"def": 78, "dmg": 0.29, "crit": 0.26, "atk_spd": 0.15, "dr": 0.20, "regen": 3.0, "cls": "Melee"},
    "Vortex Armor": {"def": 62, "dmg": 0.36, "crit": 0.27, "mobility": 0.5, "cls": "Ranged"},
    "Nebula Armor": {"def": 46, "dmg": 0.38, "crit": 0.22, "regen": 5.0, "mobility": 0.5, "cls": "Magic", "et_bonus": {"dmg": -0.08, "crit": -0.03}},  # booster ortalaması TAHMİN
    "Stardust Armor": {"def": 38, "dmg": 0.66, "minions": 5, "cls": "Summon"},
    "Eridanus Armor": {"def": 70, "dmg": 0.35, "crit": 0.30, "dr": 0.04, "minions": 4, "effect_dps": 600, "rotation": {"dmg": 0.55, "crit": 0.20, "atk_spd": 0.30}},  # KOD; effect_dps (300 tabanlı minyon) TAHMİN
    "Styx Armor": {"def": 75, "dmg": 0.55, "crit": 0.30, "dr": 0.04, "minions": 3, "effect_dps": 800},  # KOD; effect_dps TAHMİN; DR jetonları Anabasis Cell satırında
}


# Accessory DB. effect_dps: average DPS of the item's own attacks (TAHMİN, midpoint of the range derived from source).
# cls: dmg/crit/atk_spd only help that class. et_bonus: extra in Eternity/Masochist.
# Keys: def, dr, dmg, crit, atk_spd, apen, minions, hp, regen, heal_mult, overheal,
#       mobility, dodge, graze, revive, iframe, debuff_imm, precision, active_dash,
#       wiz_bonus (dict of extra stats when paired with Wizard Enchantment!)
ACCESSORY_DB: Dict[str, Dict[str, object]] = {
    # Boots
    "Hermes Boots":              {"mobility": 1.6},
    "Flurry Boots":              {"mobility": 1.6},
    "Sailfish Boots":            {"mobility": 1.6},
    "Dunerider Boots":           {"mobility": 1.65},
    "Spectre Boots":             {"mobility": 2.0},
    "Hermes/Spectre Boots":      {"mobility": 1.8},
    "Lightning Boots":           {"mobility": 2.4},
    "Lightning/Frostspark Boots":{"mobility": 2.5},
    "Frostspark Boots":          {"mobility": 2.6},
    "Terraspark Boots":          {"mobility": 2.8, "debuff_imm": 0.15},
    "Terraspark/Zephyrus Boots":   {"mobility": 3.0, "debuff_imm": 0.15},
    "Amphibian Boots":           {"mobility": 2.5},
    "Zephyrus Boots":              {"mobility": 3.2},
    "Aeolus Boots": {"mobility": 3.8},
    "Magiluminescence":          {"mobility": 1.9},
    # Jump / Wings / Flight
    "Cloud in a Bottle":         {"mobility": 1.3},
    "Blizzard in a Bottle":      {"mobility": 1.4},
    "Sandstorm in a Bottle":     {"mobility": 1.6},
    "Tsunami in a Bottle":       {"mobility": 1.35},
    "Shiny Red Balloon":         {"mobility": 1.3},
    "Bundle of Horseshoe Balloons": {"mobility": 2.5},
    "Fledgling Wings":           {"mobility": 1.7},
    "Fairy Wings":               {"mobility": 2.4},
    "Harpy Wings":               {"mobility": 2.5},
    "Frozen Wings":              {"mobility": 2.7},
    "Fairy/Frozen Wings":        {"mobility": 2.6},
    "Gelic Wings": {"mobility": 2.9, "debuff_imm": 0.05, "effect_dps": 20},
    "Gelic/Frozen Wings":        {"mobility": 2.8, "debuff_imm": 0.08},
    "Gelic/Butterfly Wings":     {"mobility": 3.0, "debuff_imm": 0.08},
    "Butterfly Wings":           {"mobility": 3.1},
    "Flame Wings":               {"mobility": 3.1},
    "Butterfly/Flame Wings":     {"mobility": 3.1},
    "Spooky Wings":              {"mobility": 3.5},
    "Festive Wings":             {"mobility": 3.4},
    "Steampunk/Spooky Wings":    {"mobility": 3.4},
    "Betsy's Wings":             {"mobility": 4.0},
    "Fishron Wings":             {"mobility": 4.1},
    "Empress Wings":             {"mobility": 4.2},
    "Fishron/Empress Wings":     {"mobility": 4.15},
    "Empress/Fishron Wings":     {"mobility": 4.15},
    "Celestial Starboard":       {"mobility": 4.8},
    "Soaring Insignia":          {"mobility": 3.2},
    # Dash
    "Climbing Claws":            {"mobility": 0.8},
    "Shoe Spikes":               {"mobility": 0.8},
    "Tiger Climbing Gear":       {"mobility": 1.2},
    "Shield of Cthulhu":         {"def": 2, "mobility": 2.2, "active_dash": 1.0},
    "The Queen's Stinger": {"apen": 7, "mobility": 2.0, "debuff_imm": 0.10, "active_dash": 1.0, "effect_dps": 20},
    "Necromantic Brew": {"def": 3, "debuff_imm": 0.10, "effect_dps": 45},
    "Tabi":                      {"mobility": 2.6, "active_dash": 1.0},
    "Master Ninja Gear":         {"mobility": 2.9, "dodge": 0.10, "active_dash": 1.0},
    "Betsy's Heart": {"mobility": 2.5, "debuff_imm": 0.20, "active_dash": 1.5, "effect_dps": 105},
    # Defense / Survival / Sustain
    "Shackle":                   {"def": 1},
    "Slimy Shield": {"def": 2, "mobility": 0.7, "debuff_imm": 0.10, "effect_dps": 15},
    "Bezoar":                    {"debuff_imm": 0.35},
    "Cobalt Shield":             {"def": 1, "debuff_imm": 0.10},
    "Obsidian Shield":           {"def": 2, "debuff_imm": 0.20},
    "Ankh Shield":               {"def": 4, "debuff_imm": 0.65},
    "Worm Scarf":                {"dr": 0.17},
    "Brain of Confusion":        {"dodge": 0.14, "crit": 0.06},
    "Cross Necklace":            {"iframe": 1.0},
    "Star Veil": {"iframe": 1.0, "effect_dps": 20},
    "Charm of Myths":            {"regen": 1.0, "heal_mult": 0.33},
    "Band of Regeneration":      {"regen": 1.0},
    "Mana Cloak": {"effect_dps": 20},
    "Frozen Shield":             {"def": 6, "dr": 0.12},
    "Hero Shield":               {"def": 10},
    "Paladin's Shield":          {"def": 6},
    "Reinforced Plating": {"def": 4, "dr": 0.04, "debuff_imm": 0.15},
    "Remote Control": {"debuff_imm": 0.15, "effect_dps": 75},
    "Fused Lens": {"debuff_imm": 0.15, "effect_dps": 20},
    "Pure Heart": {"hp": 50, "mobility": 0.9, "debuff_imm": 0.35, "effect_dps": 40},
    "Dubious Circuitry": {"debuff_imm": 0.35, "effect_dps": 70},
    "Biotonic": {"def": 4, "lifesteal": 1.0, "dodge": 0.10, "debuff_imm": 0.25, "effect_dps": 20},
    "Magical Bulb": {"regen": 2.5, "debuff_imm": 0.20, "effect_dps": 35},
    "Lihzahrd Treasure Box": {"def": 8, "mobility": 0.6, "debuff_imm": 0.20, "effect_dps": 55},
    "Supreme Deathbringer Fairy": {"dr": 0.04, "mobility": 2.6, "active_dash": 1.0, "debuff_imm": 0.35, "effect_dps": 87},
    "Chalice of the Moon": {"mobility": 1.2, "debuff_imm": 0.15, "effect_dps": 250},
    "Mutant Antibodies": {"dmg": 0.25, "regen": -1.5, "mobility": 1.0, "debuff_imm": 0.15},
    "Precision Seal": {"precision": 1.0, "debuff_imm": 0.10},
    "Agitating Lens": {"debuff_imm": 0.10},
    "Sparkling Adoration": {"graze": 0.25, "debuff_imm": 0.05},
    # Offensive Accessories
    "Shark Tooth Necklace":      {"apen": 5},
    "Stinger Necklace": {"apen": 5, "regen": 0.5, "effect_dps": 15},
    "Hive Pack": {"dmg": 0.0},
    "Warrior Emblem": {"dmg": 0.15, "cls": "Melee"},
    "Ranger Emblem": {"dmg": 0.15, "cls": "Ranged"},
    "Sorcerer Emblem": {"dmg": 0.15, "cls": "Magic"},
    "Summoner Emblem": {"dmg": 0.15, "cls": "Summon"},
    "Avenger Emblem": {"dmg": 0.12, "et_bonus": {"dmg": 0.03}},
    "Destroyer Emblem":          {"dmg": 0.10, "crit": 0.08},
    "Fire Gauntlet": {"dmg": 0.12, "atk_spd": 0.12, "cls": "Melee"},
    "Recon Scope": {"dmg": 0.10, "crit": 0.10, "cls": "Ranged"},
    "Celestial Shell":           {"def": 6, "dmg": 0.10, "crit": 0.02, "atk_spd": 0.10, "regen": 1.5},
    "Papyrus Scarab": {"dmg": 0.15, "minions": 1, "cls": "Summon"},
    # Enchantments (wiz_bonus: extra when upgraded by Wizard Enchantment)
    "Wizard Enchantment":        {"is_wizard": True},
    "Boreal Wood Enchantment": {"effect_dps": 21, "wiz_bonus": {"effect_dps": 71}},
    "Cactus Enchantment": {"effect_dps": 27, "wiz_bonus": {"effect_dps": 118}},
    "Pumpkin Enchantment": {"regen": 1.0, "effect_dps": 16, "wiz_bonus": {"regen": 1.4, "effect_dps": 36}},
    "Copper Enchantment": {"effect_dps": 20, "wiz_bonus": {"effect_dps": 52}},
    "Tin Enchantment":           {"tin_cap": 0.25, "wiz_bonus": {"tin_cap": 0.35}},  # 2.0: +5%->+25% / Wiz +35%!
    "Silver Enchantment": {"effect_dps": 10, "wiz_bonus": {"effect_dps": 15}},
    "Tungsten Enchantment": {"effect_dps": 45, "wiz_bonus": {"effect_dps": 90}},
    "Jungle Enchantment": {"mobility": 1.5, "active_dash": 0.5, "effect_dps": 20, "wiz_bonus": {"mobility": 0.7, "effect_dps": 25}},
    "Ninja Enchantment": {"effect_dps": 20, "wiz_bonus": {"effect_dps": 57}},
    "Gladiator Enchantment": {"dr": 0.08, "effect_dps": 32, "wiz_bonus": {"dr": 0.08, "effect_dps": 98}},
    "Fossil Enchantment": {"revive": 40.0, "wiz_bonus": {"revive": 200.0}},
    "Crimson Enchantment":       {"mobility": 0.9, "lifesteal": 1.8, "wiz_bonus": {"mobility": 0.5, "lifesteal": 1.2}},  # 2.0 rework!
    "Shadow Enchantment": {"effect_dps": 45, "wiz_bonus": {"effect_dps": 25}},
    "Bee Enchantment": {"mobility": 1.6, "effect_dps": 35, "wiz_bonus": {"mobility": 0.7, "effect_dps": 37}},
    "Obsidian Enchantment": {"debuff_imm": 0.10, "effect_dps": 55, "wiz_bonus": {"effect_dps": 95}},
    "Molten Enchantment": {"dmg": 0.15, "effect_dps": 25, "wiz_bonus": {"dmg": 0.10, "effect_dps": 85}},
    "Necro Enchantment": {"dmg": 0.12, "wiz_bonus": {"dmg": 0.04}},
    "Palladium Enchantment": {"regen": 1.0, "effect_dps": 27, "wiz_bonus": {"regen": 0.67, "effect_dps": 38}},
    "Cobalt Enchantment": {"mobility": 0.8, "effect_dps": 45, "wiz_bonus": {"effect_dps": 45}},
    "Mythril Enchantment":       {"atk_spd": 0.12, "wiz_bonus": {"atk_spd": 0.08}},
    "Orichalcum Enchantment": {"effect_dps": 55, "wiz_bonus": {"effect_dps": 50}},
    "Adamantite Enchantment":    {"adam_spd": 0.20, "wiz_bonus": {"adam_spd": 0.33}},  # 2.0: +20%/+33% (halved homing!)
    "Titanium Enchantment": {"dr": 0.08, "effect_dps": 27, "wiz_bonus": {"dr": 0.02, "effect_dps": 0}},
    "Forbidden Enchantment": {"effect_dps": 57, "wiz_bonus": {"effect_dps": 73}},
    "Hallowed Enchantment":      {"heal_mult": 0.10, "overheal": 100.0, "wiz_bonus": {"heal_mult": 0.05, "overheal": 50.0}},  # 2.0 rework!
    "Chlorophyte Enchantment": {"mobility": 0.6, "effect_dps": 70, "wiz_bonus": {"effect_dps": 70}},
    "Turtle Enchantment": {"atk_spd": 0.03, "wiz_bonus": {"atk_spd": 0.02}},
    "Shroomite Enchantment": {"dmg": 0.12, "crit": 0.12, "effect_dps": 110, "wiz_bonus": {"dmg": 0.13, "crit": 0.13, "effect_dps": 120}},
    "Spectre Enchantment": {"revive": 100.0, "effect_dps": 35, "wiz_bonus": {"revive": 200.0}},
    "Spooky Enchantment": {"effect_dps": 180, "wiz_bonus": {"effect_dps": 110}},
    "Beetle Enchantment": {"dr": 0.15, "effect_dps": 80, "wiz_bonus": {"dr": 0.075, "effect_dps": 40}},
    "Valhalla Knight Enchantment": {"mobility": 0.0},
    # Forces
    "Force of Timber": {"effect_dps": 500},
    "Force of Terra": {"crit": 0.12, "tin_cap": 0.35, "effect_dps": 425},
    "Force of Earth": {"dr": 0.12, "atk_spd": 0.15, "adam_spd": 0.33, "regen": 2.5, "effect_dps": 350},
    "Force of Nature": {"dmg": 0.20, "dr": 0.10, "lifesteal": 2.5, "effect_dps": 575},
    "Force of Life": {"dmg": 0.20, "dr": 0.08, "regen": 2.0, "mobility": 4.5, "effect_dps": 425},
    "Force of Death": {"mobility": 2.5, "active_dash": 1.2, "effect_dps": 850},
    "Force of Spirit": {"revive": 200.0, "heal_mult": 0.15, "overheal": 150.0, "effect_dps": 350},
    "Force of Will": {"dr": 0.10, "mobility": 1.5, "active_dash": 1.0, "effect_dps": 450},
    "Force of Cosmos": {"mobility": 1.9, "effect_dps": 1250},
    # Souls
    "Berserker's Soul": {"dmg": 0.22, "crit": 0.10, "atk_spd": 0.20, "cls": "Melee"},
    "Sniper's Soul": {"dmg": 0.22, "crit": 0.10, "apen": 5, "cls": "Ranged"},
    "Arch Wizard's Soul": {"dmg": 0.22, "crit": 0.10, "cls": "Magic"},
    "Conjurist's Soul": {"dmg": 0.22, "minions": 3, "cls": "Summon"},
    "Colossus Soul": {"def": 10, "hp": 50, "dr": 0.20, "regen": 2.0, "heal_mult": 0.33, "debuff_imm": 0.90},
    "Supersonic Soul": {"mobility": 4.5, "active_dash": 1.2, "dodge": 0.167, "iframe": 1.0},
    "Flight Mastery Soul":       {"mobility": 5.2},
    "Soul of the Universe": {"dmg": 0.50, "crit": 0.25, "atk_spd": 0.25, "minions": 3},
    "Soul of Dimensions": {"def": 12, "hp": 100, "dr": 0.20, "regen": 2.0, "heal_mult": 0.33, "mobility": 5.8, "active_dash": 1.5, "dodge": 0.167, "iframe": 1.0, "debuff_imm": 0.90, "effect_dps": 200},
    "Soul of Terraria": {"dmg": 0.20, "dr": 0.18, "regen": 2.0, "revive": 300.0, "heal_mult": 0.15, "overheal": 150.0, "atk_spd": 0.15, "adam_spd": 0.33, "tin_cap": 0.35, "effect_dps": 2000},
    "Soul of the Master": {"dmg": 0.12, "crit": 0.12, "dr": 0.05, "hp": 50, "regen": 2.5, "mobility": 3.0, "precision": 1.0, "active_dash": 1.5, "debuff_imm": 0.95, "effect_dps": 550},
    "Verdant Doomsayer Mask": {"regen": 2.5, "debuff_imm": 0.35, "effect_dps": 125},
    "Mark of the Master": {"dmg": 0.08, "crit": 0.08, "dr": 0.05, "precision": 1.0, "active_dash": 1.5, "mobility": 2.5, "debuff_imm": 0.65, "effect_dps": 340},
    "Lithospheric Lantern": {"dmg": 0.15, "dr": -0.15, "debuff_imm": 0.30, "effect_dps": 60},
    "Burning Desire": {"graze": 0.30, "debuff_imm": 0.05},
    "Anabasis Cell": {"revive": 1.0, "debuff_imm": 0.25},
}


# ---------------------------------------------------------------------------
# Item progression gates: first boss index BEFORE which the item can already be owned.
# Fargo items: KOD (recipe / EModeNPCLoot). Vanilla items: standard 1.4.4 progression.
# Omniforge items open right after Moon Lord (25): its recipe needs 25 Luminite Bars (Mutant Mod 3.4.0.3).
# ---------------------------------------------------------------------------
_GATES: Dict[int, str] = {
    1: """Hermes Boots|Flurry Boots|Sailfish Boots|Dunerider Boots|Magiluminescence|Cloud in a Bottle
        |Blizzard in a Bottle|Sandstorm in a Bottle|Tsunami in a Bottle|Shiny Red Balloon|Fledgling Wings|Climbing Claws
        |Shoe Spikes|Shackle|Bezoar|Band of Regeneration|Shark Tooth Necklace|Boreal Wood Enchantment|Cactus Enchantment
        |Pumpkin Enchantment|Copper Enchantment|Tin Enchantment|Silver Enchantment|Tungsten Enchantment|Jungle Enchantment
        |Gladiator Enchantment|Platinum Armor|Gladiator Armor|Jungle Armor|Copper Shortsword|Platinum Broadsword|Mace
        |Ice Boomerang|Enchanted Sword|Blade of Grass|Starfury|Platinum/Gold Bow|Boomstick|Minishark|Diamond Staff
        |Vilethorn|Snapthorn|Abigail's Flower|Flinx Staff|Vampire Frog Staff""",
    3: "Slimy Shield|Ninja Enchantment|Demon Scythe",
    4: "Amphibian Boots|Spectre Boots|Tiger Climbing Gear|Shield of Cthulhu|Agitating Lens|Demon/Tendon Bow|The Rotted Fork|Eyeleash",
    6: "Worm Scarf|Obsidian Armor|Shadow Enchantment",
    7: """Lightning Boots|Frostspark Boots|Lightning/Frostspark Boots|Bundle of Horseshoe Balloons|Brain of Confusion|Crimson Armor
        |Molten Armor|Fossil Enchantment|Crimson Enchantment|Molten Enchantment|Obsidian Enchantment|Volcano|Musket
        |Molten Fury|Star Cannon|Space Gun|Imp Staff""",
    8: "The Queen's Stinger|Stinger Necklace|Hive Pack|Terraspark Boots|Bee Enchantment|The Bee's Knees|Beenades|Hornet Staff",
    9: """Necromantic Brew|Cobalt Shield|Obsidian Shield|Necro Enchantment|Necro Armor|Sunfury|Night's Edge|Phoenix Blaster
        |Hellwing Bow|Water Bolt|Spinal Tap""",
    10: "Houndius Shootius",
    11: "Zephyrus Boots|Supreme Deathbringer Fairy|Biotonic|Sparkling Adoration|Nekomi Armor",
    12: """Fairy Wings|Harpy Wings|Frozen Wings|Ankh Shield|Cross Necklace|Star Veil|Charm of Myths
        |Mana Cloak|Warrior Emblem|Ranger Emblem|Sorcerer Emblem|Summoner Emblem|Wizard Enchantment|Palladium Enchantment
        |Cobalt Enchantment|Mythril Enchantment|Orichalcum Enchantment|Adamantite Enchantment|Titanium Enchantment
        |Forbidden Enchantment|Spider Armor|Forbidden Armor|Adamantite Armor|Titanium Armor|Adamantite/Titanium Armor
        |Shadowflame Knife|Drippler Crippler|Bananarang|Dart Rifle|Dart Rifle/Pistol|Onyx Blaster|Daedalus Stormbow
        |Sky Fracture|Crystal Serpent|Meteor Staff|Cool Whip|Golden Shower|Nimbus Rod|Sanguine Staff""",
    13: "Gelic Wings|Blade Staff",
    15: "Remote Control|Hallowed Enchantment|Hallowed Armor|Megashark|Super Star Shooter|Durendal",
    16: "Reinforced Plating|Refractor Blaster",
    17: """Butterfly Wings|Flame Wings|Fused Lens|Aeolus Boots|Pure Heart|Dubious Circuitry|Avenger Emblem|Fire Gauntlet
        |Chlorophyte Enchantment|Turtle Enchantment|Turtle Armor|True Night's Edge|True Excalibur|Chlorophyte Shotbow|Twinrangs""",
    19: """Spooky Wings|Festive Wings|Tabi|Master Ninja Gear|Frozen Shield|Hero Shield|Paladin's Shield|Magical Bulb
        |Lithospheric Lantern|Papyrus Scarab|Shroomite Enchantment|Spectre Enchantment|Spooky Enchantment|Shroomite Armor
        |Spectre Armor|Spooky Armor|Terra Blade|The Dicer|Vampire Knives|Snowman Cannon|Chain Gun|Razorpine|Blizzard Staff
        |Morning Star|Dark Harvest|Raven Staff""",
    20: """Lihzahrd Treasure Box|Destroyer Emblem|Recon Scope|Celestial Shell|Beetle Enchantment|Valhalla Knight Enchantment
        |Beetle Armor|Shroomite Helmet + Red Riding Dress + Red Riding Leggings|Influx Waver|Laser Machinegun|Xeno Staff
        |Chlorophyte Mask + Valhalla Knight's Breastplate + Shinobi Infiltrator's Pants""",
    21: "Betsy's Wings|Betsy's Heart|Betsy's Wrath|Dragon's Breath",
    22: "Fishron Wings|Mutant Antibodies|Tsunami|Razorblade Typhoon",
    23: "Empress Wings|Soaring Insignia|Precision Seal|Eventide|Kaleidoscope|Terraprisma",
    24: """Verdant Doomsayer Mask|Gaia Armor|Daybreak|Solar Eruption|Vortex Beater|Phantasm|Nebula Blaze|Nebula Arcanum
        |Stardust Dragon Staff|Stardust Cell Staff""",
    25: """Celestial Starboard|Chalice of the Moon|Mark of the Master|Force of Timber|Force of Terra|Force of Earth|Force of Nature
        |Force of Life|Force of Death|Force of Spirit|Force of Will|Berserker's Soul|Sniper's Soul|Arch Wizard's Soul
        |Conjurist's Soul|Colossus Soul|Supersonic Soul|Flight Mastery Soul|Solar Flare Armor|Vortex Armor|Nebula Armor
        |Stardust Armor|Zenith|Star Wrath|S.D.M.G.|Last Prism|Lunar Flare|Leash of Cthulhu|The Big Sting""",
    34: "Force of Cosmos|Eridanus Armor",
    35: """Burning Desire|Anabasis Cell|Soul of the Universe|Soul of Dimensions|Soul of Terraria|Soul of the Master|Styx Armor
        |The Blender|Gemini Glaives|Dragon's Demise|Nuke Fishron|Diffractor Blaster|Omniscience Staff|Staff of Unleashed Ocean""",
    36: "Styx Gazer|Soul of Eternity",  # post-Mutant: never usable in this guide's 35 fights
}
ITEM_MIN_BOSS: Dict[str, int] = {
    name.strip(): idx for idx, names in _GATES.items() for name in names.split("|")
}
ITEM_MIN_BOSS.update({name: int(m["gate"]) for name, m in MOUNT_DB.items()})  # type: ignore[call-overload]


# ---------------------------------------------------------------------------
# 4. Data Structures & 35-Boss Matrix
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class BossProfile:
    index: int
    name: str
    stage: str               # "Pre-HM", "HM", "Post-ML"
    tier_label: str
    # HP per difficulty: (classic, expert, eternity, masochist)
    hp_by_diff: Tuple[int, int, int, int]
    # Representative Defense: (classic_expert, eternity_masochist)
    def_by_mode: Tuple[int, int]
    # Representative Raw Hit Damage: (classic, expert, eternity, masochist)
    # Note: Masochist applies 0.9f un-stat-bloat-ening (EModeGlobalNPC.cs) where wiki gives Master base
    dmg_by_diff: Tuple[int, int, int, int]
    # Boss DR: (classic_expert, eternity_masochist)
    dr_by_mode: Tuple[float, float]
    weights: Dict[str, int]
    flags: Tuple[str, ...] = ()
    time_limit: Optional[float] = None
    limit_label: Optional[str] = None
    target_ttk: float = 65.0
    breakers: Tuple[str, ...] = ()

    @property
    def raw_dmg(self) -> int:
        return self.dmg_by_diff[2]

    @property
    def boss_def(self) -> int:
        return self.def_by_mode[1]

    def get_stats(self, diff_key: str) -> Dict[str, float]:
        idx = DIFFICULTY_KEYS.index(diff_key)
        is_et = diff_key in ("eternity", "masochist")
        return {
            "hp": float(self.hp_by_diff[idx]),
            "boss_def": float(self.def_by_mode[1 if is_et else 0]),
            "raw_dmg": float(self.dmg_by_diff[idx]),
            "boss_dr": float(self.dr_by_mode[1 if is_et else 0]),
        }


@dataclass(frozen=True)
class CandidateBuild:
    name: str
    archetype: str           # "Melee", "Ranged", "Magic", "Summon", "Multiclass"
    weapons: str             # Backtick weapons (+ optional ammo in parens)
    armor: str               # Backtick armor name
    accessories: str         # Backtick base Eternity accessories (adapted strictly per diff!)
    support_weapons: str = ""  # Optional extra support weapons (minions/sentries/debuffs)
    class_key: str = ""      # "melee", "ranged", "magic", "summoner", "mixed"
    classes_covered: int = 1
    hp_base: int = 400       # Character Life Crystals / Life Fruit base HP (200/400/500)


# Fargo boss'ları (1, 4, 10, 13, 17, 25-35): KOD, FargosSoulsMod `2.0` dalı Content/Bosses/**.
# Vanilla boss'lar: önceki sürümden (WIKI + EMode çarpanları), bu sürümde yeniden doğrulanmadı.
BOSSES: List[BossProfile] = [
    # --- PRE-HARDMODE (11) ---
    BossProfile(1, "Trojan Squirrel", "Pre-HM", "Pre-Boss #1",
        (1850, 3700, 3700, 5550), (2, 2), (24, 48, 48, 64), (0.0, 0.0),
        {"burst": 6, "pierce": 9, "homing": 4, "mobility": 6, "def_dr": 6, "sustain": 5, "debuff": 2},
        flags=("multi_part",), target_ttk=45.0),
    BossProfile(2, "King Slime", "Pre-HM", "Pre-Boss #2",
        (2000, 2800, 2800, 3570), (10, 10), (40, 64, 56, 76), (0.0, 0.0),
        {"burst": 6, "pierce": 5, "homing": 5, "mobility": 7, "def_dr": 6, "sustain": 5, "debuff": 3},
        target_ttk=45.0),
    BossProfile(3, "Eye of Cthulhu", "Pre-HM", "Early Pre-HM",
        (2800, 3640, 3640, 4641), (8, 8), (20, 34, 64, 86), (0.0, 0.0),
        {"burst": 7, "pierce": 5, "homing": 6, "mobility": 8, "def_dr": 6, "sustain": 6, "debuff": 4},
        time_limit=540.0, limit_label="Şafak Despawn (540s)", target_ttk=50.0),
    BossProfile(4, "Cursed Coffin", "Pre-HM", "Post-EoC",
        (3500, 7000, 7000, 10500), (15, 15), (33, 66, 66, 89), (0.0, 0.0),
        {"burst": 7, "pierce": 5, "homing": 7, "mobility": 7, "def_dr": 7, "sustain": 7, "debuff": 4},
        target_ttk=55.0),
    BossProfile(5, "Eater of Worlds", "Pre-HM", "Evil Boss (Corruption)",
        (10050, 15120, 15120, 19224), (8, 18), (32, 54, 63, 85), (0.0, 0.18),
        {"burst": 5, "pierce": 10, "homing": 4, "mobility": 6, "def_dr": 7, "sustain": 7, "debuff": 6},
        flags=("multi_part",), target_ttk=55.0),
    BossProfile(6, "Brain of Cthulhu", "Pre-HM", "Evil Boss (Crimson)",
        (3250, 5525, 7969, 10137), (14, 14), (30, 54, 67, 90), (0.0, 0.25),
        {"burst": 6, "pierce": 8, "homing": 7, "mobility": 7, "def_dr": 6, "sustain": 6, "debuff": 6},
        flags=("multi_part",), target_ttk=55.0),
    BossProfile(7, "Queen Bee", "Pre-HM", "Mid Pre-HM",
        (3400, 4760, 4760, 6069), (12, 8), (30, 54, 72, 97), (0.0, 0.0),
        {"burst": 7, "pierce": 4, "homing": 7, "mobility": 8, "def_dr": 6, "sustain": 7, "debuff": 8},
        target_ttk=55.0),
    BossProfile(8, "Skeletron", "Pre-HM", "Late Pre-HM",
        (5600, 11920, 12940, 16498), (16, 18), (32, 70, 79, 106), (0.0, 0.0),
        {"burst": 7, "pierce": 6, "homing": 8, "mobility": 8, "def_dr": 7, "sustain": 7, "debuff": 5},
        time_limit=540.0, limit_label="Şafak 1-Shot (540s)", target_ttk=62.0),
    BossProfile(9, "Deerclops", "Pre-HM", "Late Pre-HM",
        (7000, 11900, 13090, 16689), (10, 10), (28, 52, 72, 97), (0.0, 0.0),
        {"burst": 8, "pierce": 4, "homing": 7, "mobility": 7, "def_dr": 7, "sustain": 7, "debuff": 6},
        target_ttk=65.0),
    BossProfile(10, "Deviantt (2.0)", "Pre-HM", "Pre-WoF Gatekeeper",
        (6250, 12500, 19250, 20625), (10, 10), (38, 76, 76, 103), (0.0, 0.0),
        {"burst": 7, "pierce": 5, "homing": 8, "mobility": 9, "def_dr": 7, "sustain": 8, "debuff": 6},
        target_ttk=70.0),
    BossProfile(11, "Wall of Flesh", "Pre-HM", "Pre-HM Final",
        (8000, 11200, 21280, 24419), (12, 0), (45, 75, 120, 155), (0.0, 0.22),
        {"burst": 8, "pierce": 8, "homing": 6, "mobility": 8, "def_dr": 7, "sustain": 7, "debuff": 6},
        flags=("multi_part",), time_limit=170.5, limit_label="Harita Sonu (170.5s)", target_ttk=65.0),
    # --- HARDMODE (13) ---
    BossProfile(12, "Queen Slime", "HM", "Early HM",
        (18000, 28800, 33120, 42228), (26, 26), (60, 120, 120, 162), (0.0, 0.0),
        {"burst": 7, "pierce": 6, "homing": 7, "mobility": 8, "def_dr": 7, "sustain": 7, "debuff": 6},
        target_ttk=70.0, breakers=("minion_dr_shield",)),
    BossProfile(13, "Banished Baron", "HM", "Pre-Mech",
        (25000, 50000, 50000, 75000), (15, 15), (56, 112, 112, 151), (0.0, 0.0),
        {"burst": 7, "pierce": 4, "homing": 8, "mobility": 9, "def_dr": 5, "sustain": 7, "debuff": 7},
        target_ttk=75.0, breakers=("defenseless",)),
    BossProfile(14, "The Destroyer", "HM", "Mech #1",
        (80000, 120000, 120000, 153000), (28, 28), (65, 115, 125, 165), (0.0, 0.2),
        {"burst": 6, "pierce": 10, "homing": 5, "mobility": 7, "def_dr": 8, "sustain": 7, "debuff": 6},
        time_limit=540.0, limit_label="Şafak Despawn (540s)", target_ttk=72.0, flags=("multi_part", "pierce_resist")),
    BossProfile(15, "Skeletron Prime", "HM", "Mech #2",
        (28000, 42000, 54600, 69615), (24, 28), (47, 80, 110, 150), (0.0, 0.0),
        {"burst": 8, "pierce": 6, "homing": 7, "mobility": 8, "def_dr": 8, "sustain": 7, "debuff": 7},
        time_limit=540.0, limit_label="Şafak 1-Shot (540s)", target_ttk=72.0, breakers=("defenseless",)),
    BossProfile(16, "The Twins", "HM", "Mech #3",
        (43000, 64500, 60000, 76500), (18, 22), (50, 88, 118, 158), (0.0, 0.10),
        {"burst": 8, "pierce": 5, "homing": 8, "mobility": 9, "def_dr": 7, "sustain": 7, "debuff": 7},
        time_limit=540.0, limit_label="Şafak Despawn (540s)", target_ttk=72.0),
    BossProfile(17, "Lifelight", "HM", "Post-3-Mech",
        (48000, 96000, 96000, 144000), (28, 28), (70, 140, 140, 189), (0.0, 0.0),
        {"burst": 7, "pierce": 5, "homing": 8, "mobility": 9, "def_dr": 7, "sustain": 8, "debuff": 6},
        target_ttk=78.0),
    BossProfile(18, "Plantera", "HM", "Mid-HM Gate",
        (30000, 42000, 84000, 107100), (24, 24), (60, 120, 120, 162), (0.0, 0.11),
        {"burst": 7, "pierce": 6, "homing": 7, "mobility": 8, "def_dr": 7, "sustain": 8, "debuff": 9},
        target_ttk=75.0, breakers=("ivy_venom",)),
    BossProfile(19, "Golem", "HM", "Post-Plantera",
        (60000, 90000, 160788, 204993), (24, 24), (75, 130, 132, 178), (0.0, 0.10),
        {"burst": 8, "pierce": 8, "homing": 6, "mobility": 7, "def_dr": 8, "sustain": 8, "debuff": 7},
        flags=("multi_part",), target_ttk=75.0, breakers=("defenseless",)),
    BossProfile(20, "Betsy", "HM", "Post-Golem (OOA T3)",
        (50000, 75000, 75000, 95625), (38, 38), (80, 120, 125, 175), (0.0, 0.0),
        {"burst": 8, "pierce": 6, "homing": 8, "mobility": 9, "def_dr": 7, "sustain": 7, "debuff": 7},
        time_limit=140.0, limit_label="Eternia Crystal HP (140s)", target_ttk=72.0, breakers=("crystal_gate",)),
    BossProfile(21, "Duke Fishron", "HM", "Late HM",
        (60000, 78000, 143000, 182325), (45, 45), (105, 155, 175, 245), (0.0, 0.0),
        {"burst": 8, "pierce": 4, "homing": 9, "mobility": 10, "def_dr": 6, "sustain": 7, "debuff": 8},
        target_ttk=78.0, breakers=("oceanic_maul",)),
    BossProfile(22, "Empress of Light", "HM", "Late HM",
        (70000, 98000, 127400, 162435), (50, 50), (100, 140, 184, 248), (0.0, 0.2),
        {"burst": 8, "pierce": 4, "homing": 9, "mobility": 10, "def_dr": 6, "sustain": 7, "debuff": 6},
        time_limit=540.0, limit_label="Şafak 1-Shot (540s)", target_ttk=80.0, flags=("homing_resist",)),
    BossProfile(23, "Lunatic Cultist", "HM", "Pre-Pillars",
        (32000, 48000, 112000, 142800), (42, 42), (70, 120, 145, 195), (0.0, 0.0),
        {"burst": 8, "pierce": 5, "homing": 9, "mobility": 9, "def_dr": 7, "sustain": 7, "debuff": 6},
        target_ttk=72.0, breakers=("curse_of_the_moon",)),
    BossProfile(24, "Moon Lord", "HM", "HM Final (Post-Cultist)",
        (145000, 217500, 468000, 596700), (50, 58), (80, 160, 195, 260), (0.0, 0.0),
        {"burst": 9, "pierce": 6, "homing": 8, "mobility": 9, "def_dr": 8, "sustain": 8, "debuff": 7},
        target_ttk=105.0, flags=("class_vulnerability",), breakers=("moon_bite", "curse_of_the_moon")),
    # --- POST-MOON LORD (11) ---
    BossProfile(25, "Champion of Timber", "Post-ML", "Champion #1",
        (100000, 400000, 400000, 600000), (50, 50), (110, 220, 220, 297), (0.0, 0.0),
        {"burst": 8, "pierce": 7, "homing": 8, "mobility": 9, "def_dr": 8, "sustain": 8, "debuff": 7},
        flags=("multi_part",), target_ttk=105.0),
    BossProfile(26, "Champion of Terra", "Post-ML", "Champion #2",
        (115000, 230000, 230000, 345000), (80, 80), (135, 270, 270, 364), (0.0, 0.0),
        {"burst": 8, "pierce": 9, "homing": 8, "mobility": 9, "def_dr": 8, "sustain": 8, "debuff": 7},
        flags=("multi_part",), target_ttk=95.0),
    BossProfile(27, "Champion of Earth", "Post-ML", "Champion #3",
        (320000, 640000, 640000, 960000), (80, 80), (130, 260, 260, 351), (0.0, 0.0),
        {"burst": 8, "pierce": 8, "homing": 8, "mobility": 9, "def_dr": 8, "sustain": 8, "debuff": 7},
        target_ttk=105.0),
    BossProfile(28, "Champion of Nature", "Post-ML", "Champion #4",
        (400000, 800000, 800000, 1200000), (100, 100), (105, 210, 210, 283), (0.0, 0.0),
        {"burst": 8, "pierce": 9, "homing": 8, "mobility": 9, "def_dr": 8, "sustain": 8, "debuff": 8},
        target_ttk=125.0),
    BossProfile(29, "Champion of Life", "Post-ML", "Champion #5",
        (210000, 420000, 420000, 630000), (0, 0), (142, 284, 284, 383), (0.0, 0.0),
        {"burst": 9, "pierce": 5, "homing": 8, "mobility": 9, "def_dr": 8, "sustain": 9, "debuff": 7},
        flags=("dot_resist",), target_ttk=110.0),
    BossProfile(30, "Champion of Death", "Post-ML", "Champion #6",
        (210000, 420000, 420000, 630000), (60, 60), (130, 260, 260, 351), (0.0, 0.0),
        {"burst": 8, "pierce": 8, "homing": 9, "mobility": 9, "def_dr": 8, "sustain": 8, "debuff": 8},
        target_ttk=105.0, breakers=("orb_shield",)),
    BossProfile(31, "Champion of Spirit", "Post-ML", "Champion #7",
        (300000, 600000, 600000, 900000), (40, 40), (125, 250, 250, 337), (0.0, 0.0),
        {"burst": 8, "pierce": 7, "homing": 8, "mobility": 9, "def_dr": 8, "sustain": 8, "debuff": 8},
        flags=("projectile_reflect",), target_ttk=115.0),
    BossProfile(32, "Champion of Will", "Post-ML", "Champion #8",
        (210000, 420000, 420000, 630000), (80, 80), (120, 240, 240, 324), (0.0, 0.0),
        {"burst": 8, "pierce": 6, "homing": 9, "mobility": 10, "def_dr": 8, "sustain": 9, "debuff": 7},
        target_ttk=110.0),
    BossProfile(33, "Eridanus, Champion of Cosmos", "Post-ML", "Post-ML #9",
        (500000, 1000000, 1000000, 1500000), (70, 70), (115, 230, 230, 310), (0.0, 0.1),
        {"burst": 9, "pierce": 6, "homing": 9, "mobility": 10, "def_dr": 8, "sustain": 9, "debuff": 8},
        target_ttk=125.0),
    BossProfile(34, "Abominationn", "Post-ML", "Post-ML #10",
        (700000, 2200000, 2200000, 3300000), (80, 80), (250, 250, 250, 337), (0.0, 0.0),
        {"burst": 9, "pierce": 6, "homing": 9, "mobility": 10, "def_dr": 8, "sustain": 9, "debuff": 9},
        flags=("abominable_presence",), target_ttk=145.0, breakers=("abominable_presence",)),
    BossProfile(35, "Mutant", "Post-ML", "FINAL BOSS",
        (5000000, 7500000, 7500000, 11250000), (200, 200), (400, 400, 400, 540), (0.0, 0.0),
        {"burst": 10, "pierce": 6, "homing": 10, "mobility": 10, "def_dr": 7, "sustain": 9, "debuff": 10},
        flags=("mutant_presence", "disable_dodge"), target_ttk=185.0,
        breakers=("mutant_presence", "mutant_fang", "desperation_gate")),
]


# ---------------------------------------------------------------------------
# 5. Strict Difficulty-Aware Accessory Adaptation (5/5/5, 5/6/6, 5/6/7, 6/7/8)
# ---------------------------------------------------------------------------

# Eternity-only (or, in Classic, Expert-only) item -> substitute. Gates come from ITEM_MIN_BOSS;
# an item without a substitute, or with one that is not obtainable yet, leaves its slot to padding.
CLASSIC_EXPERT_REPLACEMENTS: Dict[str, str] = {
    "The Queen's Stinger": "Shield of Cthulhu",
    "Necromantic Brew": "Stinger Necklace",
    "Supreme Deathbringer Fairy": "Shield of Cthulhu",
    "Gelic Wings": "Frozen Wings",
    "Remote Control": "Star Veil",
    "Reinforced Plating": "Charm of Myths",
    "Fused Lens": "Avenger Emblem",
    "Dubious Circuitry": "Ankh Shield",
    "Pure Heart": "Star Veil",
    "Biotonic": "Ankh Shield",
    "Magical Bulb": "Charm of Myths",
    "Verdant Doomsayer Mask": "Celestial Shell",
    "Lihzahrd Treasure Box": "Celestial Shell",
    "Betsy's Heart": "Master Ninja Gear",
    "Mutant Antibodies": "Destroyer Emblem",
    "Mark of the Master": "Master Ninja Gear",
    "Chalice of the Moon": "Celestial Shell",
    "Lithospheric Lantern": "Avenger Emblem",
    "Anabasis Cell": "Master Ninja Gear",
    "Soul of the Master": "Frozen Shield",
    "Celestial Starboard": "Empress Wings",
}

# Padding order: later entries are preferred. Only class-neutral items.
PAD_POOL_NORMAL = [
    "Shackle", "Band of Regeneration", "Shark Tooth Necklace", "Bezoar", "Obsidian Shield",
    "Brain of Confusion", "Slimy Shield", "Worm Scarf", "Charm of Myths", "Ankh Shield",
    "Avenger Emblem", "Hero Shield", "Celestial Shell", "Destroyer Emblem", "Frozen Shield", "Star Veil",
    "Master Ninja Gear", "Colossus Soul",
]

PAD_POOL_FARGO = [
    "Copper Enchantment", "Tungsten Enchantment", "Fossil Enchantment", "Molten Enchantment",
    "Titanium Enchantment", "Spectre Enchantment", "Beetle Enchantment",
    "Force of Nature", "Force of Death",
]


def _conflicts_mega(item: str, current: Sequence[str]) -> bool:
    for mega, children in MEGA_SOUL_CHILDREN.items():
        if mega in current and item in children:
            return True
        if item == mega and any(c in current for c in children):
            return True
    return False


WHIP_ITEMS = {"Snapthorn", "Spinal Tap", "Cool Whip", "Durendal", "Morning Star", "Dark Harvest", "Kaleidoscope"}
SUSTAIN_ITEMS = {
    "Band of Regeneration", "Charm of Myths", "Philosopher's Stone",
    "Fossil Enchantment", "Crimson Enchantment", "Hallowed Enchantment",
    "Spectre Enchantment", "Anabasis Cell", "Magical Bulb", "Gutted Heart",
    "Accursed Ankh", "Pumpkin Enchantment", "Honey Comb", "Sweetheart Necklace",
    "Mana Cloak", "Celestial Cuffs", "Shiny Stone",
}

DASH_ITEMS = {
    "Shield of Cthulhu", "Deer Sinew", "Tabi", "Master Ninja Gear",
    "Betsy's Heart", "The Queen's Stinger", "Necromantic Brew",
    "Climbing Claws", "Shoe Spikes", "Tiger Climbing Gear",
}

BOOTS_ITEMS = {
    "Hermes Boots", "Flurry Boots", "Sailfish Boots", "Dunerider Boots",
    "Spectre Boots", "Lightning Boots", "Frostspark Boots", "Terraspark Boots",
    "Hermes/Spectre Boots", "Lightning/Frostspark Boots", "Terraspark/Zephyrus Boots",
    "Amphibian Boots", "Zephyrus Boots", "Aeolus Boots", "Magiluminescence", "Supersonic Soul",
}

WINGS_JUMP_ITEMS = {
    "Cloud in a Bottle", "Blizzard in a Bottle", "Sandstorm in a Bottle", "Tsunami in a Bottle",
    "Shiny Red Balloon", "Bundle of Horseshoe Balloons", "Fledgling Wings", "Gelic Wings",
    "Fairy Wings", "Harpy Wings", "Frozen Wings", "Flame Wings", "Butterfly Wings",
    "Spooky Wings", "Festive Wings", "Betsy's Wings", "Fishron Wings", "Empress Wings",
    "Fairy/Frozen Wings", "Gelic/Frozen Wings", "Gelic/Butterfly Wings", "Butterfly/Flame Wings",
    "Steampunk/Spooky Wings", "Fishron/Empress Wings", "Empress/Fishron Wings",
    "Hoverboard", "Celestial Starboard", "Soaring Insignia", "Flight Mastery Soul",
}

DEFENSE_ITEMS = {
    "Shackle", "Lucky Horseshoe", "Cobalt Shield", "Obsidian Shield", "Ankh Shield", "Worm Scarf",
    "Brain of Confusion", "Cross Necklace", "Star Veil", "Frozen Shield", "Hero Shield",
    "Paladin's Shield", "Reinforced Plating", "Colossus Soul", "Slimy Shield",
    "Biotonic", "Dubious Circuitry", "Pure Heart", "Lihzahrd Treasure Box",
    "Bezoar", "Remote Control", "Mark of the Master", "Chalice of the Moon",
    "Verdant Doomsayer Mask", "Supreme Deathbringer Fairy",
}

DEBUFF_WEAPONS = {"Golden Shower", "Betsy's Wrath", "Flask of Ichor", "Cursed Flames", "Clinger Staff"}
SENTRY_WEAPONS = {
    "Houndius Shootius", "Nimbus Rod", "Ballista Rod", "Ballista Cane", "Ballista Staff",
    "Lightning Aura Staff", "Queen Spider Staff", "Staff of the Frost Hydra",
    "Lunar Portal Staff", "Rainbow Crystal Staff", "Spiky Ball",
}

def mount_report(build: "CandidateBuild", boss_index: int, diff_key: str) -> Optional[Dict[str, object]]:
    """Best mount for the build, whether it clearly beats fighting on foot, and what to watch out for (Turkish)."""
    foot, mounted = gear_options(build, boss_index, diff_key)
    if not mounted:
        return None
    _, _, accs, name = mounted
    delta = round(mounted[0] - foot[0], 1)
    warn = []
    if diff_key in ("eternity", "masochist"):
        if boss_index in LOW_GROUND_BOSSES:
            warn.append("Bu bossa yakınken uçan binekten düşersin, yalnız yürüyen binek işe yarar.")
        if boss_index in (23, 35):  # KOD CelestialPillar.cs, MutantPillar.cs
            warn.append("Sütun saldırısı değerse binekten düşersin.")
    if name == "Shrimpy Truffle":
        warn.append("`Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir."
                    if any(a in FISHRON_KEEPERS for a in accs) else
                    "Tam hız ve +%15 hasar yalnız suda, yağmurda veya canın yarının altındayken gelir.")
    return {"name": name, "used": delta >= MOUNT_MARGIN, "delta": delta, "warn": " ".join(warn)}


def infer_sub_role(name: str, slot: str) -> str:
    """Deterministic sub-role classifier for Role-Matched Alternatives (#91)."""
    if slot in ("armor", "mount"):
        return slot
    if slot == "support":
        if name in DEBUFF_WEAPONS:
            return "support_debuff"
        if name in WHIP_ITEMS or name == "Leather Whip":
            return "support_whip"
        if name in SENTRY_WEAPONS:
            return "support_sentry"
        return "support_minion"
    if slot == "weapon":
        return "weapon_" + str(WEAPON_DB[name]["cls"]).lower()
    # slot == "accessory"
    if name in BOOTS_ITEMS:
        return "boots"
    if name in WINGS_JUMP_ITEMS:
        return "wings_jump"
    if name in DASH_ITEMS:
        return "dash"
    if name in SUSTAIN_ITEMS:
        return "sustain"
    if name in DEFENSE_ITEMS:
        return "defense"
    if name.startswith("Force of ") or name == "Force of Terra":
        return "force"
    if name.startswith("Soul of ") or name.endswith("Soul"):
        return "soul"
    if name.endswith("Enchantment"):
        return "enchantment"
    return "offense_acc"


def swap_options(name: str, slot: str, equipped: Sequence[str], boss_index: int, diff_key: str, mount: Optional[str] = None) -> List[str]:
    """Obtainable items of the same role that may replace `name` without breaking a slot, wing, combo or Wizard rule."""
    if slot == "mount":
        rank = DIFFICULTY_KEYS.index(diff_key)
        return [
            alt for alt, m in MOUNT_DB.items()
            if alt != name and int(m["gate"]) <= boss_index and rank >= DIFFICULTY_KEYS.index(str(m.get("diff", "classic")))  # type: ignore[call-overload]
            and not (m.get("flies") and boss_index in LOW_GROUND_BOSSES and diff_key in ("eternity", "masochist"))
        ]
    db = ARMOR_DB if slot == "armor" else ACCESSORY_DB if slot == "accessory" else WEAPON_DB
    roles = {infer_sub_role(name, slot)}
    others = [x for x in equipped if x != name]
    spare_dash = "dash" in roles and any(ACCESSORY_DB.get(x, {}).get("active_dash") for x in others)
    if slot == "accessory" and (spare_dash or mount and roles & {"boots", "dash"}):
        # Boots and dashes do nothing while mounted, and only one dash works at a time, so their slot may hold anything else.
        # Wings stay as the backup.
        roles |= {"sustain", "defense", "force", "soul", "enchantment", "offense_acc"}
    has_other_wings = any(x in WINGS_SET for x in others)
    pact_slot = slot == "accessory" and slot_cap_for(boss_index, diff_key)[1] and name == equipped[-1]
    needs_ench = "Wizard Enchantment" in others and not any(x.endswith("Enchantment") and x != "Wizard Enchantment" for x in others)
    return [
        alt for alt in db
        if not (
            alt in equipped or "/" in alt and alt not in ("Platinum/Gold Bow", "Demon/Tendon Bow", "Dart Rifle/Pistol")
            or alt == "Wizard Enchantment" or ITEM_MIN_BOSS.get(alt, 99) > boss_index
            or infer_sub_role(alt, slot) not in roles
            or slot == "weapon" and alt in SUPPORT_ONLY_WEAPONS
            or slot == "support" and WEAPON_DB[alt]["cls"] != "Summon" and alt not in SUPPORT_ONLY_WEAPONS
            or diff_key in ("classic", "expert") and alt in ETERNITY_ONLY_ITEMS
            or diff_key == "classic" and alt in EXPERT_ONLY_ITEMS
            or alt in WINGS_SET and has_other_wings
            or pact_slot and not is_fargo_pact_item(alt)
            or needs_ench and not alt.endswith("Enchantment")
            or _conflicts_mega(alt, others)
        )
    ]


def adapt_accessories_for_diff(
    base_accs: Sequence[str],
    boss_index: int,
    diff_key: str,
) -> List[str]:
    """
    Strictly enforce:
      1. Exact slot cap (classic 5/5/5, expert 5/6/6, eternity 5/6/7, masochist 6/7/8).
      2. Classic & Expert: ZERO Eternity-only items; Classic: ZERO Expert-only items; no item before its gate.
      3. Post-Cultist (boss_index >= 24) Eternity & Masochist: the extra Mutant's Pact slot
         MUST be a Fargo-only item (Enchantment / Force / Soul).
      4. Zero duplicate items, zero double wings, zero orphan Wizard Enchantment, zero Mega-Soul child dupes.
    """
    is_et = diff_key in ("eternity", "masochist")
    cap, has_pact = slot_cap_for(boss_index, diff_key)

    def is_banned(name: str) -> bool:
        return (not is_et and name in ETERNITY_ONLY_ITEMS) or (diff_key == "classic" and name in EXPERT_ONLY_ITEMS)

    cleaned: List[str] = []
    has_wings = False

    for raw_item in base_accs:
        item = raw_item.strip()
        if not item:
            continue
        while is_banned(item):
            item = CLASSIC_EXPERT_REPLACEMENTS.get(item, "")
        if not item or ITEM_MIN_BOSS.get(item, 1) > boss_index:
            continue
        if item in cleaned or _conflicts_mega(item, cleaned):
            continue
        if item in WINGS_SET:
            if has_wings:
                continue
            has_wings = True
        cleaned.append(item)

    # Ensure if Mutant's Pact is active (cap=7 or 8), at least one Fargo item exists
    def pad_item(require_fargo: bool) -> Optional[str]:
        pool = PAD_POOL_FARGO if require_fargo else (PAD_POOL_FARGO + PAD_POOL_NORMAL)
        # Prefer highest unlocked tier <= boss_index
        eligible = [name for name in pool if ITEM_MIN_BOSS[name] <= boss_index]
        for name in reversed(eligible):
            if name in cleaned or _conflicts_mega(name, cleaned):
                continue
            if is_banned(name):
                continue
            if name in WINGS_SET and has_wings:
                continue
            return name
        return None

    # Trim if over cap (preserve Wizard + its paired Enchantment, and preserve at least 1 Fargo item if pact active)
    while len(cleaned) > cap:
        # Never drop the only Fargo item if pact is active; drop lowest-priority non-essential item from the end
        drop_idx = len(cleaned) - 1
        if has_pact:
            fargo_count = sum(1 for x in cleaned if is_fargo_pact_item(x))
            if fargo_count == 1 and is_fargo_pact_item(cleaned[drop_idx]):
                for i in range(len(cleaned) - 1, -1, -1):
                    if not is_fargo_pact_item(cleaned[i]):
                        drop_idx = i
                        break
        cleaned.pop(drop_idx)

    # Fix orphan Wizard Enchantment (Wizard with no other non-Wizard Enchantment)
    if "Wizard Enchantment" in cleaned:
        non_wiz_ench = [x for x in cleaned if x.endswith("Enchantment") and x != "Wizard Enchantment"]
        if not non_wiz_ench:
            cleaned = [x for x in cleaned if x != "Wizard Enchantment"]

    # Pad up to exact cap
    while len(cleaned) < cap:
        need_fargo = has_pact and not any(is_fargo_pact_item(x) for x in cleaned)
        cand = pad_item(require_fargo=need_fargo)
        if cand is None:
            cand = pad_item(require_fargo=False)
        if cand is None:
            break
        cleaned.append(cand)

    # If pact is active, ensure a Fargo item sits in the last slot (represents the Mutant's Pact slot)
    if has_pact and cleaned and not is_fargo_pact_item(cleaned[-1]):
        for i, x in enumerate(cleaned):
            if is_fargo_pact_item(x):
                cleaned.append(cleaned.pop(i))
                break

    return cleaned


# ---------------------------------------------------------------------------
# 6. Dynamic Real-Stat Aggregation & Weapon DPS Engine (v3.0)
# ---------------------------------------------------------------------------

AUTO_REFORGE_POOL: Tuple[str, ...] = (
    "Warding", "Armored", "Menacing", "Lucky", "Violent",
    "Warding/Menacing", "Lucky/Menacing",
)


def reforge_bonuses_v3(reforge: str, slots: int, stage: str, is_eternity: bool) -> Dict[str, float]:
    """
    Verified 2.0 Reforge Rework (EModeGlobalItem.cs#L89-L114):
      - Classic/Expert: Warding +4 Def, Armored +3 Def, Menacing +4% Dmg, Lucky +4% Crit, Violent +4% Melee Spd
      - Eternity/Masochist:
          Warding: Pre-HM +2 Def, HM+ +4 Def
          Armored: +3% DR (0 Def!)
          Violent: +2% universal Attack Speed (all classes!)
          Menacing: +4% Dmg
          Lucky: +4% Crit
    """
    r = reforge.lower()
    w_def = (2.0 if (is_eternity and stage == "Pre-HM") else 4.0)
    a_def = 0.0 if is_eternity else 3.0
    a_dr = 0.03 if is_eternity else 0.0
    v_spd = 0.02 if is_eternity else 0.04  # universal in 2.0, melee-only in vanilla

    out = {"def": 0.0, "dr": 0.0, "dmg": 0.0, "crit": 0.0, "atk_spd": 0.0, "melee_only_spd": 0.0 if is_eternity else 1.0}
    if "warding" in r and "menacing" in r:
        h1 = slots // 2
        h2 = slots - h1
        out["def"] = h1 * w_def
        out["dmg"] = h2 * 0.04
    elif "lucky" in r and "menacing" in r:
        h1 = slots // 2
        h2 = slots - h1
        out["crit"] = h1 * 0.04
        out["dmg"] = h2 * 0.04
    elif "warding" in r:
        out["def"] = slots * w_def
    elif "armored" in r:
        out["def"] = slots * a_def
        out["dr"] = slots * a_dr
    elif "menacing" in r:
        out["dmg"] = slots * 0.04
    elif "lucky" in r:
        out["crit"] = slots * 0.04
    elif "violent" in r:
        out["atk_spd"] = slots * v_spd
    return out


WEAPON_CLASSES: Tuple[str, ...] = ("Melee", "Ranged", "Magic", "Summon")
CLASS_KEYS: Tuple[str, ...] = ("dmg", "crit", "atk_spd")


def aggregate_equipment_stats(
    armor_name: str,
    accessories: Sequence[str],
    support_weapons: Sequence[str],
    boss: BossProfile,
    is_eternity: bool,
) -> Dict[str, float]:
    """
    Dynamically aggregate ALL combat stats strictly from equipped armor, accessories,
    and support weapons. Empty armor or removed accessories immediately reduce stats!
    """
    stats: Dict[str, float] = {
        "def": 0.0,
        "dr": 0.0,
        "dmg": 0.0,
        "crit": 0.04,
        "atk_spd": 0.0,
        "adam_spd": 0.0,
        "tin_cap": 0.0,
        "apen": 0.0,
        "minions": 1.0,  # Terraria base 1 minion slot
        "hp_bonus": 0.0,
        "regen": 0.0,
        "lifesteal": 0.0,
        "heal_mult": 1.0,
        "overheal": 0.0,
        "mobility": 1.0,  # Base character movement
        "dodge": 0.0,
        "graze": 0.0,
        "revive": 0.0,
        "iframe": 0.0,
        "debuff_imm": 0.0,
        "precision": 0.0,
        "active_dash": 0.0,
        "has_wizard_pair": 0.0,
        "has_chalice": 0.0,
        "has_cheat_death": 0.0,
        "ivy_immune": 0.0,
        "defenseless_immune": 0.0,
        "maul_immune": 0.0,
        "effect_dps": 0.0,  # pasif yan etki DPS'i (TAHMİN; aralık orta noktası)
        "rot_dmg": 0.0, "rot_crit": 0.0, "rot_atk_spd": 0.0,
    }
    for cls in WEAPON_CLASSES:
        for k in CLASS_KEYS:
            stats[f"{k}_{cls}"] = 0.0

    def add(row: Dict[str, object], keys: Sequence[str]) -> None:
        """Add a row's stats; dmg/crit/atk_spd of a class-tagged row only help that class."""
        et = row.get("et_bonus", {}) if is_eternity else {}
        classes = str(row["cls"]).split("+") if "cls" in row else []
        for k in keys:
            v = float(row.get(k, 0.0)) + float(et.get(k, 0.0))  # type: ignore[arg-type, union-attr]
            if classes and k in CLASS_KEYS:
                for c in classes:
                    stats[f"{k}_{c}"] += v
            else:
                stats[k] += v

    # 1. Armor stats
    arm_clean = armor_name.replace("`", "").strip()
    if arm_clean:
        # Match exact or strip parenthetical note
        arm_key = re.sub(r"\s*\([^)]*\)", "", arm_clean).strip()
        adata = ARMOR_DB.get(arm_key)
        if adata:
            add(adata, ("def", "dr", "dmg", "crit", "atk_spd", "minions", "regen", "dodge", "mobility", "graze", "effect_dps"))
            for k, v in adata.get("rotation", {}).items():  # type: ignore[union-attr]
                stats[f"rot_{k}"] += float(v)

    # 2. Accessories + Wizard Enchantment pairing
    acc_list = [a.replace("`", "").strip() for a in accessories if a and a.strip()]
    has_wizard = "Wizard Enchantment" in acc_list
    wizard_target: Optional[str] = None
    if has_wizard:
        w_idx = acc_list.index("Wizard Enchantment")
        # Fargo 2.0: upgrades the Enchantment immediately below it (or first non-Wizard Enchantment)
        if w_idx + 1 < len(acc_list) and acc_list[w_idx + 1].endswith("Enchantment") and acc_list[w_idx + 1] != "Wizard Enchantment":
            wizard_target = acc_list[w_idx + 1]
        else:
            for a in acc_list:
                if a.endswith("Enchantment") and a != "Wizard Enchantment":
                    wizard_target = a
                    break
        if wizard_target:
            stats["has_wizard_pair"] = 1.0

    for acc in acc_list:
        adata = ACCESSORY_DB.get(acc)
        if not adata:
            continue
        add(adata, ("def", "dr", "dmg", "crit", "atk_spd", "apen", "minions", "regen",
                    "lifesteal", "heal_mult", "overheal", "mobility", "dodge", "graze",
                    "iframe", "debuff_imm", "precision", "active_dash", "effect_dps"))
        if "hp" in adata:
            stats["hp_bonus"] += float(adata["hp"])  # type: ignore[arg-type]
        if "revive" in adata:
            stats["revive"] = max(stats["revive"], float(adata["revive"]))  # type: ignore[arg-type]
        if "tin_cap" in adata:
            stats["tin_cap"] = max(stats["tin_cap"], float(adata["tin_cap"]))  # type: ignore[arg-type]
        if "adam_spd" in adata:
            stats["adam_spd"] = max(stats["adam_spd"], float(adata["adam_spd"]))  # type: ignore[arg-type]

        # Apply verified 2.0 Wizard Enchantment upgrade!
        if acc == wizard_target and "wiz_bonus" in adata:
            wb = adata["wiz_bonus"]
            assert isinstance(wb, dict)
            for wk, wv in wb.items():
                if wk in ("tin_cap", "adam_spd", "revive"):
                    stats[wk] = max(stats[wk], float(wv))
                else:
                    stats[wk] += float(wv)

        alow = acc.lower()
        if "chalice of the moon" in alow or "mark of the master" in alow or "soul of the master" in alow:
            stats["has_chalice"] = 1.0
        if acc == "Anabasis Cell":
            stats["has_cheat_death"] = 1.0
            if armor_name.replace("`", "").strip() == "Styx Armor":
                stats["dr"] += 0.12  # KOD: en çok +0.20 (jetona bağlı); ortalama TAHMİN
        if "magical bulb" in alow or "soul of the master" in alow:
            stats["ivy_immune"] = 1.0
        if "dubious circuitry" in alow or "soul of the master" in alow:
            stats["defenseless_immune"] = 1.0
        if "mutant antibodies" in alow or "mark of the master" in alow or "soul of the master" in alow:
            stats["maul_immune"] = 1.0

    # 3. Support weapon debuffs (Ichor -15 Def, Betsy's Curse -25 Def in 2.0 Eternity / -40 in Classic/Expert)
    sup_blob = " ".join(support_weapons).lower()
    # KOD: MutantBoss.cs:107-114 (Ichor + Betsy's Curse), Golem.cs OnFirstTick (Ichor, Eternity only)
    mutant = boss is not None and boss.index == 35
    golem_et = boss is not None and boss.index == 19 and is_eternity
    if ("golden shower" in sup_blob or "ichor" in sup_blob) and not mutant and not golem_et:
        stats["apen"] += 15.0
    if "betsy's wrath" in sup_blob and not mutant:
        stats["apen"] += 25.0 if is_eternity else 40.0

    # Cap debuff immunity to 1.0 and mobility to 10.0
    stats["debuff_imm"] = min(1.0, stats["debuff_imm"])
    stats["mobility"] = min(10.0, stats["mobility"])
    return stats


def calc_weapon_dps(
    primary_weapons: Sequence[str],
    support_weapons: Sequence[str],
    eq: Dict[str, float],
    rf: Dict[str, float],
    boss: BossProfile,
    diff_key: str,
    realistic_hit_rate: float,
    classes_covered: int,
    archetype: str,
    proj_scale: float = 1.0,
) -> Dict[str, float]:
    """
    Dynamically calculate REAL Effective DPS from equipped weapons in WEAPON_DB!
    Accounts for:
      - Base weapon damage, ammo damage, useTime (60/useTime), projectiles per use
      - Verified 2.0 Eternity weapon nerfs/buffs (Zenith hit CD 50/30/15, Star Cannon -40%,
        Daedalus -30% spd, Phantasm/Nebula -20%, Stardust Dragon -33%, Last Prism -25%,
        Razorpine -30%, Solar Eruption +25%; Demon Scythe / Snowman / Super Star unnerfed!)
      - 2.0 Adamantite Enchantment (+20%/+33% fire rate, HALVED on homing, 0 on exempt weapons)
      - 2.0 Tin Enchantment (+5% -> +25%/+35% crit ramp, reset to +5% on hit, never locks base crit)
      - Enemy defense (0.50x) minus Armor Pen / Ichor / Betsy's Curse (-25 Et / -40 Van)
      - Boss DR
      - Passive effect DPS of enchantments/forces/souls (estimate)
      - Graze multiplier (resets on hit; 0.5x radius in Mutant Presence)
      - Rotating class bonus of Eridanus Armor & Moon Lord's class turns
      - Free passive support minion/sentry DPS
    """
    is_et = diff_key in ("eternity", "masochist")
    bstats = boss.get_stats(diff_key)
    boss_def = bstats["boss_def"]
    boss_dr = bstats["boss_dr"]

    # Standard combat buffs: Rage/Wrath (Pre-Evil +5% in 2.0 Et, +10% otherwise)
    potion_dmg = 0.05 if (is_et and boss.index <= 6) else 0.10
    potion_crit = 0.05 if (is_et and boss.index <= 6) else 0.10
    # Rotation set bonus (Eridanus) is only active for the class whose turn it is
    rot = min(1.0, classes_covered / 4.0)

    def dmg_for(cls: str) -> float:
        return eq["dmg"] + eq[f"dmg_{cls}"] + eq["rot_dmg"] * rot + rf["dmg"] + potion_dmg

    def crit_for(cls: str) -> float:
        return eq["crit"] + eq[f"crit_{cls}"] + eq["rot_crit"] * rot


    # 2.0 Tin Enchantment expected crit bonus (adds on top of base crit!)
    tin_bonus = 0.0
    if eq["tin_cap"] > 0.0:
        tin_uptime = max(0.25, 1.0 - realistic_hit_rate * 1.35)
        tin_bonus = 0.05 + (eq["tin_cap"] - 0.05) * tin_uptime

    # Graze multiplier (resets on hit; Mutant Presence halves graze radius -> 0.5x uptime)
    graze_cap = eq["graze"] if is_et else 0.0
    graze_uptime = max(0.20, 1.0 - realistic_hit_rate * 1.30)
    if is_et and "mutant_presence" in boss.breakers:
        graze_uptime *= 0.50
    graze_mult = 1.0 + graze_cap * graze_uptime

    is_multi = "multi_part" in boss.flags
    # KOD Destroyer.cs PierceResistance: each further hit of a projectile deals 1/1.75 of the last
    multi_gain = 0.55 if (is_et and "pierce_resist" in boss.flags) else 1.15
    boss_mob_w = boss.weights.get("mobility", 7)

    # Evaluate each primary weapon and pick the best active primary (or average rotation)
    weapon_dps_list: List[float] = []
    weapon_cls_list: List[str] = []
    avg_homing = 0.0
    avg_pierce = 1.0
    any_reflect = False
    any_dot = False

    active_list = list(primary_weapons) if primary_weapons else []
    for wname in active_list:
        w = WEAPON_DB.get(wname)
        if not w:
            # Unknown weapon fallback (very weak so missing DB entries are immediately obvious)
            w = {"dmg": 10, "use": 30, "proj": 1.0, "cls": "Melee"}

        w_cls = str(w.get("cls", "Melee"))
        total_dmg_bonus = dmg_for(w_cls)
        cls_crit = crit_for(w_cls)
        base_dmg = float(w["dmg"])  # type: ignore[arg-type]
        ammo_dmg = float(w.get("ammo", 0.0))  # type: ignore[arg-type]
        use_time = float(w["use"])  # type: ignore[arg-type]
        proj = float(w.get("proj", 1.0)) * proj_scale  # type: ignore[arg-type]
        homing = float(w.get("homing", 0.0))  # type: ignore[arg-type]
        pierce = float(w.get("pierce", 1.0))  # type: ignore[arg-type]
        w_apen = float(w.get("apen", 0.0))  # type: ignore[arg-type]
        w_crit = float(w.get("crit", 0.04))  # type: ignore[arg-type]
        adam_ex = bool(w.get("adam_ex", False))

        et_dmg = float(w.get("et_dmg", 1.0)) if is_et else 1.0  # type: ignore[arg-type]
        et_spd = float(w.get("et_spd", 1.0)) if is_et else 1.0  # type: ignore[arg-type]

        # Verified 2.0 Zenith progression hit-cooldown nerf (EModeGlobalProjectile.cs#L444-L452)
        if wname == "Zenith" and is_et:
            if boss.index <= 34:
                et_spd = 15.0 / 50.0  # -70% hit rate Pre-Abom!
            elif boss.index == 35:
                et_spd = 15.0 / 30.0  # -50% hit rate Post-Abom (vs Mutant)!

        # Attack speed bonus (2.0 Violent is universal; vanilla Violent is Melee-only)
        rf_spd = rf["atk_spd"] if (rf["melee_only_spd"] == 0.0 or w_cls == "Melee") else 0.0
        adam_bonus = 0.0
        if eq["adam_spd"] > 0.0 and not adam_ex:
            # Verified 2.0 Adamantite Enchantment: halved on homing weapons!
            adam_bonus = eq["adam_spd"] * (0.50 if homing >= 0.45 else 1.0)
        atk_spd_mult = 1.0 + eq["atk_spd"] + eq[f"atk_spd_{w_cls}"] + eq["rot_atk_spd"] * rot + rf_spd + adam_bonus

        shots_per_sec = (60.0 / max(1.0, use_time)) * atk_spd_mult * et_spd

        # Crit calculation (Summon whips get modest crit; minions only crit with Kaleidoscope tag)
        if w_cls == "Summon":
            eff_crit = min(0.35, w_crit + (cls_crit + rf["crit"] + tin_bonus) * 0.20)
        else:
            eff_crit = min(1.0, w_crit + cls_crit + rf["crit"] + potion_crit + tin_bonus)

        raw_hit = (base_dmg + ammo_dmg) * (1.0 + total_dmg_bonus) * et_dmg
        eff_enemy_def = max(0.0, boss_def - (eq["apen"] + w_apen))
        net_hit = max(1.0, raw_hit - math.ceil(eff_enemy_def * 0.5))

        # Multi-part pierce bonus & boss mobility uptime
        pierce_factor = (1.0 + (pierce - 1.0) * multi_gain) if is_multi else (1.0 + (pierce - 1.0) * 0.25)
        # Higher mobility boss penalizes low-homing / short-range weapons slightly
        uptime = min(1.0, 0.76 + 0.24 * homing + 0.015 * eq["mobility"] - 0.012 * max(0, boss_mob_w - 6))
        uptime = max(0.45, uptime)

        # Mage Mana Sickness average tax (-10% realistic DPS)
        class_tax = 0.90 if w_cls == "Magic" else 1.0

        # Summoner active minion army DPS (when main weapon is a Whip!)
        minion_army_dps = 0.0
        if w_cls == "Summon" and wname in ("Snapthorn", "Spinal Tap", "Cool Whip", "Durendal", "Morning Star", "Dark Harvest", "Kaleidoscope"):
            # Find best equipped summon minion in support_weapons or primary_weapons
            minion_candidates = [m for m in list(support_weapons) + list(active_list) if m in WEAPON_DB and WEAPON_DB[m].get("cls") == "Summon" and m != wname]
            if minion_candidates:
                best_m = WEAPON_DB[minion_candidates[0]]
                m_dmg = float(best_m["dmg"]) * (1.0 + total_dmg_bonus) * (float(best_m.get("et_dmg", 1.0)) if is_et else 1.0)  # type: ignore[arg-type]
                m_apen = float(best_m.get("apen", 0.0))  # type: ignore[arg-type]
                m_net = max(1.0, m_dmg - math.ceil(max(0.0, boss_def - eq["apen"] - m_apen) * 0.5))
                m_aps = (60.0 / float(best_m["use"])) * float(best_m.get("proj", 1.0)) * proj_scale  # type: ignore[arg-type]
                # No per-copy penalty: MinionStack is an unused localization key in Souls 2.0.0.8
                m_slots = eq["minions"] + 1.0  # +1 Summoning Potion
                whip_tag = 1.0 + (0.28 if wname in ("Kaleidoscope", "Dark Harvest") else 0.18)
                minion_army_dps = m_net * m_aps * m_slots * whip_tag * 0.92

        wdps = net_hit * proj * shots_per_sec * (1.0 + eff_crit) * pierce_factor * uptime * class_tax + minion_army_dps

        # Champion of Spirit projectile reflection penalty
        if is_et and "projectile_reflect" in boss.flags and bool(w.get("reflect", False)):
            wdps *= 0.78
            any_reflect = True
        if bool(w.get("dot", False)):
            any_dot = True

        # KOD EmpressofLight.cs: homing, non-summon projectiles deal 0.75x
        if is_et and "homing_resist" in boss.flags and homing >= 0.45 and w_cls != "Summon":
            wdps *= 0.75

        weapon_dps_list.append(wdps)
        weapon_cls_list.append(w_cls)
        avg_homing += homing
        avg_pierce += pierce

    if not weapon_dps_list:
        base_active_dps = 1.0
    else:
        # Primary weapon DPS (if rotation build with multiple primaries, take 65% best + 35% avg)
        best_w = max(weapon_dps_list)
        mean_w = sum(weapon_dps_list) / len(weapon_dps_list)
        base_active_dps = best_w if len(weapon_dps_list) == 1 else (0.65 * best_w + 0.35 * mean_w)
        if is_et and "class_vulnerability" in boss.flags:
            # KOD MoonLord.cs: the called class deals 1.75x, others 1x (no immunity outside For the
            # Worthy); summon damage while holding a summon weapon is halved outside the Summon turn.
            base_active_dps = sum(
                max(d * (1.75 if c == turn else (0.5 if c == "Summon" else 1.0)) for d, c in zip(weapon_dps_list, weapon_cls_list))
                for turn in ("Melee", "Ranged", "Magic", "Summon")
            ) / 4.0
        avg_homing /= len(weapon_dps_list)
        avg_pierce /= len(weapon_dps_list)

    # Free passive support minion/sentry DPS for non-Summoner builds
    passive_support_dps = 0.0
    if archetype != "Summon":
        for sname in support_weapons:
            sw = WEAPON_DB.get(sname)
            if not sw or sname in ("Golden Shower", "Betsy's Wrath", "Flask of Ichor"):
                continue
            s_dmg = float(sw["dmg"]) * (1.0 + dmg_for("Summon") * 0.5) * (float(sw.get("et_dmg", 1.0)) if is_et else 1.0)  # type: ignore[arg-type]
            s_net = max(1.0, s_dmg - math.ceil(max(0.0, boss_def - eq["apen"]) * 0.5))
            s_aps = (60.0 / float(sw["use"])) * float(sw.get("proj", 1.0))  # type: ignore[arg-type]
            passive_support_dps += s_net * s_aps * 0.85 * 0.55  # uptime, TAHMİN; SummonMulticlass is unused in 2.0.0.8
        if is_et and "class_vulnerability" in boss.flags:
            passive_support_dps *= 1.1875  # 1.75x during one of the four turns

    # effect_dps values are already final averages, so graze and class bonuses do not scale them
    total_dps = ((base_active_dps + passive_support_dps) * graze_mult + eq["effect_dps"]) * (1.0 - boss_dr)

    return {
        "effective_dps": round(max(1.0, total_dps), 1),
        "avg_homing": avg_homing,
        "avg_pierce": avg_pierce,
        "any_reflect": 1.0 if any_reflect else 0.0,
        "any_dot": 1.0 if any_dot else 0.0,
        "graze_mult": graze_mult,
    }


# ---------------------------------------------------------------------------
# 7. Core v3.0 Physics & Survival Evaluation (100% Order-Invariant)
# ---------------------------------------------------------------------------

def evaluate_v3(
    build: CandidateBuild,
    boss: BossProfile,
    diff_key: str,
    reforge: str,
    equipped_accessories: Optional[Sequence[str]] = None,
    override_weapons: Optional[str] = None,
    override_armor: Optional[str] = None,
    proj_scale: float = 1.0,
    mount: Optional[str] = None,
    sinew: bool = False,
) -> Dict[str, object]:
    """
    v3.0 Real-Stat Physics & Survival Scoring Engine (100% Candidate-Order Invariant).
    Computes every metric dynamically from equipped weapons, armor, and accessories.
    """
    params = DIFFICULTY_PARAMS[diff_key]
    is_et = bool(params["eternity_on"])
    is_maso = bool(params["is_masochist"])
    k_diff = float(params["def_mult"])
    bstats = boss.get_stats(diff_key)

    weps_str = build.weapons if override_weapons is None else override_weapons
    arm_str = build.armor if override_armor is None else override_armor
    primary_weps, inline_sup = parse_primary_weapons(weps_str)
    extra_sup = parse_backtick_items(build.support_weapons)
    support_weps = list(dict.fromkeys(inline_sup + extra_sup))

    if equipped_accessories is not None:
        acc_list = list(equipped_accessories)
    else:
        acc_list = adapt_accessories_for_diff(parse_backtick_items(build.accessories), boss.index, diff_key)

    slots_used = len(acc_list)
    rf = reforge_bonuses_v3(reforge, slots_used, boss.stage, is_et)
    eq = aggregate_equipment_stats(arm_str, acc_list, support_weps, boss, is_et)
    hitbox_mult = 1.0
    if mount:
        eq["mobility"], mount_dmg, hitbox_mult = mount_stats(mount, acc_list)
        eq["dmg"] += mount_dmg
        eq["active_dash"] = 1.0 if any(a in MOUNT_BOOSTERS for a in acc_list) else 0.0
    # KOD DeerSinew.cs AddDash: does nothing while mounted or with any other dash. TAHMİN: its 12 px/tick dash is worth 1.0 mobility
    sinew = sinew and not mount and eq["active_dash"] == 0.0
    if sinew:
        eq["mobility"] += 1.0
        eq["active_dash"] = 1.0

    # --- Layer 2: Real Defense, 2.0 DR Diminishing Returns, Sustain & EHP ---
    # Verified 2.0 combat buffs: Pre-HM Ironskin is +4 Def in Eternity (+8 in Vanilla/HM+)
    ironskin_def = 4.0 if (is_et and boss.stage == "Pre-HM") else 8.0
    buff_def = ironskin_def + 5.0 + 2.0  # Ironskin + Bast Statue + Well Fed
    buff_dr = 0.10  # Endurance Potion

    eff_hp = float(build.hp_base) + eq["hp_bonus"]
    if boss.stage == "Pre-HM":
        eff_hp = min(450.0, eff_hp)
    else:
        eff_hp += 0.20 * build.hp_base  # Lifeforce Potion: +20% base max HP, needs Hardmode Prismite

    eff_def = eq["def"] + rf["def"] + buff_def
    raw_dr = eq["dr"] + rf["dr"] + buff_dr
    eff_dodge = eq["dodge"]
    has_cross = eq["iframe"] > 0.0
    m_regen, m_potion, m_lifesteal = 1.0, 1.0, 1.0
    bypass_dot = 0.0

    # Verified 2.0 Eternity/Masochist boss debuffs (data/v3-audit-items-rules.md!)
    breakers = set(boss.breakers) if is_et else set()
    if is_et:
        if "defenseless" in breakers and eq["defenseless_immune"] == 0.0:
            # KOD HitEffectsPlayer.cs: each hit removes a third of its damage, up to 2/3 of defense
            eff_def -= min(eff_def * 2.0 / 3.0, bstats["raw_dmg"] / 3.0)
        if "oceanic_maul" in breakers and eq["maul_immune"] == 0.0:
            eff_def = max(0.0, eff_def - 10.0)
            raw_dr = max(0.0, raw_dr - 0.10)
            m_regen = 0.0  # Bleeding
        if "curse_of_the_moon" in breakers and eq["has_chalice"] == 0.0:
            eff_def = max(0.0, eff_def - 20.0)
            bypass_dot += 5.0  # lifeRegen -10 = 5 HP/s
        if "ivy_venom" in breakers and eq["ivy_immune"] == 0.0:
            bypass_dot += 8.0  # lifeRegen -16 = 8 HP/s
        if "moon_bite" in breakers:
            m_lifesteal = 0.0
        if "abominable_presence" in breakers:
            # VERIFIED 2.0 (AbomPresenceBuff.cs): ONLY disables lifesteal! NO Def/DR/Dodge cut!
            m_lifesteal = 0.0
        if "mutant_presence" in breakers:
            # VERIFIED 2.0 (MutantPresenceBuff.cs): NO 50% Def/DR cut!
            # Disables dodge & lifesteal, 0.8x healing (-20% heal), 0.5x graze radius!
            eff_dodge = 0.0
            m_lifesteal = 0.0
            m_potion *= 0.80
            m_regen *= 0.80

    # Apply verified 2.0 DR diminishing returns (or vanilla additive DR in Classic/Expert)
    eff_dr = effective_dr(raw_dr, is_et)

    # Realistic hit rate from equipped mobility + Precision Seal + active dash
    mobility = eq["mobility"]
    base_hit_rate = max(0.09, 0.48 - 0.033 * mobility)
    if is_maso:
        base_hit_rate *= 1.15
    if is_et and eq["precision"] > 0.0:
        base_hit_rate *= 0.65
    if eq["active_dash"] > 0.0:
        base_hit_rate *= (0.82 if eq["active_dash"] >= 1.4 else 0.90)
    realistic_hit_rate = min(0.85, max(0.05, base_hit_rate * hitbox_mult))

    # Mutant Fang (on-hit debuff in 2.0 UpdatesPlayer.cs: -10 Def, -30% DR if hit!)
    if is_et and "mutant_fang" in breakers:
        fang_uptime = min(0.55, realistic_hit_rate * 1.1)
        eff_def = max(0.0, eff_def - 10.0 * fang_uptime)
        bypass_dot += 50.0 * fang_uptime  # lifeRegen -100 = 50 HP/s
        raw_dr = max(0.0, raw_dr - 0.30 * fang_uptime)
        eff_dr = effective_dr(raw_dr, is_et)

    boss_hit = bstats["raw_dmg"]
    dmg_taken = max(1, math.floor((boss_hit - math.ceil(eff_def * k_diff)) * (1.0 - eff_dr)))
    dmg_taken_max = max(1, math.floor((1.15 * boss_hit - math.ceil(eff_def * k_diff)) * (1.0 - eff_dr)))

    # Terraria 1.4.4 1-damage i-frame exception
    if dmg_taken == 1:
        iframe_sec = 0.67 if has_cross else 0.33
    else:
        iframe_sec = 1.33 if has_cross else 0.67

    # Sustain HPS (Campfire + Heart Lantern + Honey + Regen Potion = 4.5 base)
    flat_regen = 4.5 + eq["regen"]
    base_potion_hps = (1.67 if boss.stage == "Pre-HM" else (2.50 if boss.stage == "HM" else 3.33)) * eq["heal_mult"]
    lifesteal_hps = eq["lifesteal"] * 1.15
    net_sustain_hps = round(flat_regen * m_regen + base_potion_hps * m_potion + lifesteal_hps * m_lifesteal, 2)

    max_contact_dps = (dmg_taken_max / iframe_sec) + bypass_dot
    incoming_dps = round((dmg_taken / iframe_sec) * realistic_hit_rate * (1.0 - eff_dodge) + bypass_dot, 2)

    revive_ehp = eq["revive"] + eq["overheal"] * 0.6
    overheal_hp = eq["overheal"] * 0.5
    hits_to_die = round(((eff_hp + overheal_hp) / dmg_taken) / max(0.55, 1.0 - eff_dodge), 2)
    net_drain = incoming_dps - net_sustain_hps
    ttd_sec = 999.0 if net_drain <= 0.1 else round(min(999.0, (eff_hp + revive_ehp) / net_drain), 1)

    # --- Layer 3: Real Dynamic Weapon DPS & TTK ---
    dps_info = calc_weapon_dps(
        primary_weps, support_weps, eq, rf, boss, diff_key,
        realistic_hit_rate, build.classes_covered, build.archetype, proj_scale,
    )
    effective_dps = dps_info["effective_dps"] * (0.95 if sinew else 1.0)
    boss_hp = bstats["hp"]
    ttk_sec = round(boss_hp / max(1.0, effective_dps), 1)

    # --- Layer 1: Hard Gates ---
    time_limit = boss.time_limit
    hard_fail = False
    hard_fail_reason = ""
    if time_limit is not None and ttk_sec >= time_limit:
        hard_fail = True
        hard_fail_reason = f"Süre Aşımı ({ttk_sec:.0f}s >= {time_limit:.0f}s — {boss.limit_label})"
    elif is_et and "desperation_gate" in breakers and ttd_sec < 20.0 and eq["has_cheat_death"] == 0.0:
        hard_fail = True
        hard_fail_reason = "Mutant Desperation 1-HP Fazı Hayatta Kalma Yetersiz"

    # --- Layer 2.3: Immortality Regime ---
    facetank_breakers_active = any(
        b in breakers for b in ("defenseless", "oceanic_maul", "abominable_presence", "mutant_presence", "mutant_fang", "crystal_gate", "desperation_gate")
    )
    is_immortal = (
        (dmg_taken_max <= 2)
        and (net_sustain_hps >= max_contact_dps)
        and (not facetank_breakers_active)
        and (not hard_fail)
        and (time_limit is None or ttk_sec <= 0.70 * time_limit)
    )

    # --- Layer 4: 100% Order-Invariant Absolute Score (0..100) ---
    # 1. Offense / TTK score (0..10 axis, driven strictly by real weapon DPS & TTK!)
    ttk_ratio = boss.target_ttk / max(5.0, ttk_sec)
    # Smooth log-sigmoid curve so 2x faster TTK always scores clearly higher, and Copper Shortsword collapses to ~0.3
    burst_axis = round(min(10.0, max(0.2, 10.0 * (ttk_ratio / (ttk_ratio + 0.55)))), 2)
    pierce_axis = round(min(10.0, max(0.5, burst_axis * (0.70 + 0.25 * min(1.8, dps_info["avg_pierce"])))), 2)
    homing_axis = round(min(10.0, max(0.5, burst_axis * (0.65 + 0.38 * dps_info["avg_homing"]))), 2)

    # 2. Survival / EHP & Sustain axes (0..10, driven strictly by equipped armor/accessories/reforge!)
    htd_bench = 6.5 if boss.stage == "Pre-HM" else (6.0 if boss.stage == "HM" else 5.0)
    def_dr_axis = 10.0 if is_immortal else round(min(10.0, max(0.5, 10.0 * (hits_to_die / (hits_to_die + htd_bench * 0.55)))), 2)
    sustain_ratio = (net_sustain_hps + (revive_ehp / 45.0)) / max(4.0, incoming_dps * 0.65 + 4.0)
    sustain_axis = 10.0 if is_immortal else round(min(10.0, max(1.0, 10.0 * (sustain_ratio / (sustain_ratio + 0.55)))), 2)

    # 3. Mobility axis (0..10, driven strictly by equipped boots/wings/dash/insignia!)
    mobility_axis = round(min(10.0, max(0.5, mobility * 0.92 + (0.8 if eq["active_dash"] > 0 else 0.0))), 2)

    # 4. Debuff & Synergy axes (0..10, driven strictly by equipped debuff_imm, apen, Wizard, Graze, Revive!)
    debuff_axis = round(min(10.0, max(1.0, 3.0 + eq["debuff_imm"] * 5.0 + min(2.0, eq["apen"] / 20.0))), 2)
    synergy_raw = (
        3.5
        + (1.5 if eq["has_wizard_pair"] > 0 else 0.0)
        + min(2.5, (dps_info["graze_mult"] - 1.0) * 10.0)
        + (1.2 if eq["revive"] > 0 else 0.0)
        + (1.0 if eq["precision"] > 0 else 0.0)
        + min(1.5, slots_used * 0.20)
    )
    synergy_axis = round(min(10.0, max(1.0, synergy_raw)), 2)

    axes = {
        "burst": burst_axis,
        "pierce": pierce_axis,
        "homing": homing_axis,
        "mobility": mobility_axis,
        "def_dr": def_dr_axis,
        "sustain": sustain_axis,
        "debuff": debuff_axis,
        "synergy": synergy_axis,
    }

    w = dict(boss.weights)
    if is_maso:
        w["mobility"] = min(10, w["mobility"] + 1)
        w["sustain"] = min(10, w["sustain"] + 1)
    w["synergy"] = 5

    tactical_100 = 100.0 * sum(w[k] * axes[k] for k in w) / sum(w[k] * 10.0 for k in w)

    # Physics survival-margin & TTK score (0..100)
    survival_margin = ttd_sec / max(1.0, ttk_sec)
    p_win = 1.0 / (1.0 + math.exp(-1.6 * (min(6.0, survival_margin) - 0.85)))
    s_ttk = min(1.0, (boss.target_ttk / max(8.0, ttk_sec)) ** 0.55)
    s_skill = min(1.0, 0.42 * min(1.0, hits_to_die / 6.5) + 0.35 * (mobility_axis / 10.0) + 0.23 * (1.0 if revive_ehp > 0 else 0.45))
    physics_100 = 100.0 * (0.44 * p_win + 0.36 * s_ttk + 0.20 * s_skill)

    if time_limit is not None and not hard_fail and ttk_sec > 0.85 * time_limit:
        physics_100 *= 0.82

    tactical_note = ""
    if is_et and "class_vulnerability" in boss.flags:
        tactical_note = f"Çağrılan sınıf +%75 hasar verir ({build.classes_covered} sınıf hazır)"
    elif boss.index == 28:
        tactical_note = "Gövdeye vur: kafalar yalnızca 1/5 hasar alır"
    elif boss.index == 29:
        tactical_note = "DoT hasarı yarıya iner; %33 can altında faz geçişine kadar vuruşlar 1 hasar"
    elif boss.index == 31:
        tactical_note = "Gövdeye vur: eller yalnızca 1/2 hasar alır"
    elif is_et and dps_info["any_reflect"] > 0:
        tactical_note = "Hallowed Reflect Riski (-22% Uptime)"
    elif is_et and "mutant_presence" in breakers:
        tactical_note = "2.0 Mutant Presence (Def/DR Kesilmez; Heal 0.8x, Dodge Yok)"

    if is_immortal:
        regime = "immortal"
        ttk_eff = boss.target_ttk / (boss.target_ttk + max(1.0, ttk_sec))
        total_score = round(min(99.5, 90.0 + 9.5 * ttk_eff), 1)
        tactical_note = f"Ölümsüz Facetank ({dmg_taken_max} max dmg, +{net_sustain_hps:.1f} HP/s >= {max_contact_dps:.1f} DPS)"
    elif hard_fail:
        regime = "hard_fail"
        total_score = round(min(35.0, 0.45 * tactical_100), 1)
        tactical_note = f"HARD FAIL: {hard_fail_reason}"
    else:
        regime = "normal"
        total_score = round(0.58 * physics_100 + 0.42 * tactical_100, 1)

    return {
        "build": build.name,
        "archetype": build.archetype,
        "class_key": build.class_key or CLASS_KEY_MAP.get(build.archetype, "mixed"),
        "score": total_score,
        "regime": regime,
        "is_immortal": is_immortal,
        "hard_fail": hard_fail,
        "hard_fail_reason": hard_fail_reason,
        "reforge": reforge,
        "effective_dps": effective_dps,
        "effective_def": round(eff_def, 1),
        "effective_dr": round(eff_dr, 4),
        "hits_to_die": hits_to_die,
        "dmg_taken": dmg_taken,
        "dmg_taken_max": dmg_taken_max,
        "iframe_sec": iframe_sec,
        "net_sustain_hps": net_sustain_hps,
        "incoming_dps": incoming_dps,
        "ttk_sec": ttk_sec,
        "ttd_sec": ttd_sec,
        "time_limit_sec": time_limit,
        "slots_used": slots_used,
        "accessories": acc_list,
        "armor": arm_str.replace("`", "").strip(),
        "mount": mount,
        "axes": axes,
        "note": tactical_note,
        # Inputs the site's comparison panel needs to repeat the formula above
        "panel": {
            "hp": eff_hp, "rawDr": raw_dr, "overhealHp": overheal_hp, "reviveEhp": revive_ehp,
            "hitRate": realistic_hit_rate, "dodge": eff_dodge, "bypassDot": bypass_dot,
            "iframe": 1.33 if has_cross else 0.67, "iframeOne": 0.67 if has_cross else 0.33,
            "canFacetank": not facetank_breakers_active, "htdBench": htd_bench, "targetTtk": boss.target_ttk,
            "needsTtd20": is_et and "desperation_gate" in breakers and eq["has_cheat_death"] == 0.0,
        },
    }


# Backward-compatible alias
evaluate_v2 = evaluate_v3


def _reforge_pool(build: CandidateBuild, diff_key: str) -> Tuple[str, ...]:
    is_et = diff_key in ("eternity", "masochist")
    if build.archetype == "Summon":
        return ("Warding", "Armored", "Menacing", "Violent", "Warding/Menacing") if is_et else ("Warding", "Menacing", "Warding/Menacing")
    else:
        return AUTO_REFORGE_POOL if is_et else ("Warding", "Menacing", "Lucky", "Warding/Menacing", "Lucky/Menacing")


Gear = Tuple[float, str, Tuple[str, ...], Optional[str]]  # score, armor, accessories, mount


@lru_cache(maxsize=None)
def gear_options(build: CandidateBuild, boss_index: int, diff_key: str) -> Tuple[Gear, Optional[Gear]]:
    """
    (best set on foot, best set on a mount or None when none can be used). No single same-role swap beats either.
    shortcut: one swap at a time, so a pair of swaps that only helps together is missed.
    """
    boss = BOSSES[boss_index - 1]
    pool = _reforge_pool(build, diff_key)

    def climb(armor: str, accs: List[str], mount: Optional[str]) -> Gear:
        def score(rf: str) -> float:
            return float(evaluate_v3(build, boss, diff_key, rf, equipped_accessories=accs, override_armor=armor, mount=mount)["score"])

        while True:
            rf = max(pool, key=score)
            start = top = score(rf)
            for alt in swap_options(mount, "mount", [], boss_index, diff_key) if mount else []:
                old_mount, mount = mount, alt
                new = score(rf)
                if new > top:
                    top = new
                else:
                    mount = old_mount
            for alt in swap_options(armor, "armor", [armor], boss_index, diff_key):
                old, armor = armor, alt
                new = score(rf)
                if new > top:
                    top = new
                else:
                    armor = old
            for i in range(len(accs)):
                for alt in swap_options(accs[i], "accessory", accs, boss_index, diff_key, mount):
                    old, accs[i] = accs[i], alt
                    new = score(rf)
                    if new > top:
                        top = new
                    else:
                        accs[i] = old
            if top <= start:
                return top, armor, tuple(accs), mount

    foot = climb(build.armor.strip("`"),
                 adapt_accessories_for_diff(parse_backtick_items(build.accessories), boss_index, diff_key), None)
    mounts = swap_options("", "mount", [], boss_index, diff_key)
    if not mounts:
        return foot, None
    mounted = climb(foot[1], list(foot[2]), mounts[-1])
    # The mounted set can also be a better set on foot
    return max(foot, climb(mounted[1], list(mounted[2]), None), key=lambda g: g[0]), mounted


def best_gear(build: CandidateBuild, boss_index: int, diff_key: str) -> Tuple[str, Tuple[str, ...], Optional[str]]:
    """Armor, accessories and mount (None = fight on foot) with the highest score."""
    foot, mounted = gear_options(build, boss_index, diff_key)
    return (mounted if mounted and round(mounted[0] - foot[0], 1) >= MOUNT_MARGIN else foot)[1:]


def score_build(
    build: CandidateBuild,
    boss: BossProfile,
    diff_key: str,
    equipped_accessories: Optional[Sequence[str]] = None,
    override_weapons: Optional[str] = None,
    override_armor: Optional[str] = None,
    proj_scale: float = 1.0,
) -> Dict[str, object]:
    """
    Auto-Reforge Grid Search across 2.0 Reforges (Warding, Armored, Menacing, Lucky, Violent,
    Warding/Menacing, Lucky/Menacing). Picks the mathematically optimal reforge per boss/diff.
    """
    armor, accs, mount = best_gear(build, boss.index, diff_key)
    override_armor = armor if override_armor is None else override_armor
    equipped_accessories = accs if equipped_accessories is None else equipped_accessories
    pool = _reforge_pool(build, diff_key)

    best: Optional[Dict[str, object]] = None
    worst_score = 100.0
    for rf in pool:
        res = evaluate_v3(
            build, boss, diff_key, rf,
            equipped_accessories=equipped_accessories,
            override_weapons=override_weapons,
            override_armor=override_armor,
            proj_scale=proj_scale,
            mount=mount,
        )
        sc = float(res["score"])
        if sc < worst_score:
            worst_score = sc
        if best is None or sc > float(best["score"]):
            best = res

    assert best is not None
    best["reforge_delta"] = round(float(best["score"]) - worst_score, 1)
    return best


PROJ_UNCERTAINTY = 0.25  # hits per use is estimated for nearly every weapon


def close_options(cands: Sequence[CandidateBuild], boss: BossProfile, diff_key: str) -> List[str]:
    """
    Class keys that could really be #1: they pass the winner if their own hits-per-use estimate
    is 25% too low, or if the winner's is 25% too high.
    """
    ranked = sorted(cands, key=lambda c: (-float(score_build(c, boss, diff_key)["score"]), c.name))
    winner, rivals = ranked[0], ranked[1:]
    win = float(score_build(winner, boss, diff_key)["score"])
    win_low = float(score_build(winner, boss, diff_key, proj_scale=1.0 - PROJ_UNCERTAINTY)["score"])
    return [
        c.class_key for c in rivals
        if float(score_build(c, boss, diff_key)["score"]) >= win_low
        or float(score_build(c, boss, diff_key, proj_scale=1.0 + PROJ_UNCERTAINTY)["score"]) >= win
    ]


# ---------------------------------------------------------------------------
# 8. 5-Class Candidates for All 35 Bosses (175 Builds Total)
# ---------------------------------------------------------------------------

CLASS_KEY_MAP = {
    "Melee": "melee",
    "Ranged": "ranged",
    "Magic": "magic",
    "Summon": "summoner",
    "Multiclass": "mixed",
}


def _build_name(class_key: str, weapons: str, support: str) -> str:
    """Weapon-based name; armor is left out because it can differ between difficulties."""
    primary, _ = parse_primary_weapons(weapons)
    if len(primary) > 1:
        return "4 Sınıf Rotasyonu"
    if class_key in ("melee", "ranged", "magic"):
        return f"{primary[0]} {dict(melee='Melee', ranged='Ranger', magic='Mage')[class_key]}"
    minion = next(x for x in parse_backtick_items(support) if WEAPON_DB.get(x, {}).get("cls") == "Summon")
    return f"{primary[0]} + {minion.removesuffix(' Staff')} {'Summoner' if class_key == 'summoner' else 'Hibrit'}"


def build_five_class_candidates(boss: BossProfile) -> List[CandidateBuild]:
    """
    Return 5 progression-gated CandidateBuilds (melee, ranged, magic, summoner, mixed) for the boss.
    Armor and accessories are starting points: best_gear() improves them for each difficulty.
    """
    o = boss.index
    hp = 200 if o <= 2 else (400 if o <= 11 else 500)

    def accs(*names: str) -> str:
        return ", ".join(f"`{n}`" for n in names)

    if o <= 3:
        def early(ench: str) -> str:
            last = "Slimy Shield" if o == 3 else "Sandstorm in a Bottle"
            return accs("Hermes Boots", "Fledgling Wings", "Jungle Enchantment", ench, last)
        specs = [
            ("melee", "Melee", "`Starfury`", "`Platinum Armor`", early("Tungsten Enchantment"), "`Abigail's Flower`"),
            ("ranged", "Ranged", "`Boomstick` (`Silver Bullets`)", "`Platinum Armor`", early("Tungsten Enchantment"), "`Abigail's Flower`"),
            ("magic", "Magic", "`Demon Scythe`" if o == 3 else "`Diamond Staff`", "`Jungle Armor`", early("Gladiator Enchantment"), "`Abigail's Flower`"),
            ("summoner", "Summon", "`Snapthorn`", "`Platinum Armor`", early("Cactus Enchantment"), "`Vampire Frog Staff`"),
            ("mixed", "Multiclass", "`Starfury`", "`Platinum Armor`", early("Cactus Enchantment"), "`Flinx Staff`, `Abigail's Flower`"),
        ]
    elif o <= 6:
        def evil(ench: str) -> str:
            return accs("Shield of Cthulhu", "Amphibian Boots", "Fledgling Wings", "Jungle Enchantment", ench)
        melee_w = "Enchanted Sword" if o >= 5 else "Starfury"
        specs = [
            ("melee", "Melee", f"`{melee_w}`", "`Platinum Armor`", evil("Tungsten Enchantment"), "`Vampire Frog Staff`"),
            ("ranged", "Ranged", "`Boomstick` (`Silver Bullets`)", "`Platinum Armor`", evil("Tungsten Enchantment"), "`Vampire Frog Staff`"),
            ("magic", "Magic", "`Demon Scythe`", "`Jungle Armor`", evil("Slimy Shield"), "`Vampire Frog Staff`"),
            ("summoner", "Summon", "`Snapthorn`", "`Obsidian Armor`" if o == 6 else "`Platinum Armor`",
             evil("Slimy Shield"), "`Vampire Frog Staff`"),
            ("mixed", "Multiclass", "`Demon Scythe`", "`Platinum Armor`", evil("Slimy Shield"), "`Vampire Frog Staff`, `Abigail's Flower`"),
        ]
    elif o == 7:
        core = accs("Shield of Cthulhu", "Frostspark Boots", "Bundle of Horseshoe Balloons", "Jungle Enchantment", "Fossil Enchantment")
        specs = [
            ("melee", "Melee", "`Volcano`", "`Molten Armor`", core, "`Imp Staff`"),
            ("ranged", "Ranged", "`Star Cannon`", "`Crimson Armor`", core, "`Imp Staff`"),
            ("magic", "Magic", "`Demon Scythe`", "`Jungle Armor`", core, "`Imp Staff`"),
            ("summoner", "Summon", "`Snapthorn`", "`Obsidian Armor`", core, "`Imp Staff`"),
            ("mixed", "Multiclass", "`Demon Scythe`", "`Crimson Armor`", core, "`Imp Staff`, `Vampire Frog Staff`"),
        ]
    elif o <= 10:
        core = accs("The Queen's Stinger", "Terraspark Boots", "Bundle of Horseshoe Balloons", "Bee Enchantment", "Fossil Enchantment")
        melee_w = "Volcano" if o == 8 else "Night's Edge"
        whip = "Snapthorn" if o == 8 else "Spinal Tap"
        rng_a = "Crimson Armor" if o == 8 else "Necro Armor"
        specs = [
            ("melee", "Melee", f"`{melee_w}`", "`Molten Armor`", core, "`Imp Staff`"),
            ("ranged", "Ranged", "`The Bee's Knees` (`Wooden Arrows`)", f"`{rng_a}`", core, "`Imp Staff`"),
            ("magic", "Magic", "`Demon Scythe`", "`Crimson Armor`" if o == 10 else "`Jungle Armor`", core, "`Imp Staff`"),
            ("summoner", "Summon", f"`{whip}`", "`Obsidian Armor`", core, "`Imp Staff`"),
            ("mixed", "Multiclass", "`Demon Scythe`", "`Crimson Armor`", core, "`Imp Staff`, `Vampire Frog Staff`"),
        ]
    elif o == 11:
        core = accs("Zephyrus Boots", "Supreme Deathbringer Fairy", "Jungle Enchantment", "Worm Scarf", "Crimson Enchantment")
        specs = [
            ("melee", "Melee", "`Night's Edge`", "`Crimson Armor`", core, "`Imp Staff`"),
            ("ranged", "Ranged", "`Hellwing Bow` (`Wooden Arrows`)", "`Crimson Armor`", core, "`Imp Staff`"),
            ("magic", "Magic", "`Demon Scythe`", "`Nekomi Armor`", core, "`Imp Staff`"),
            ("summoner", "Summon", "`Spinal Tap`", "`Nekomi Armor`", core, "`Imp Staff`"),
            ("mixed", "Multiclass", "`Demon Scythe`", "`Crimson Armor`", core, "`Imp Staff`, `Houndius Shootius`"),
        ]
    elif o <= 16:
        wings = "Frozen Wings" if o == 12 else "Gelic Wings"
        core = accs(wings, "Zephyrus Boots", "Supreme Deathbringer Fairy", "Sparkling Adoration", "Fossil Enchantment", "Ankh Shield")
        # Savunma silen bosslar (Defenseless), düşük savunmalı setler ve The Destroyer: can çalma + uzun i-frame daha iyi
        veil = accs(wings, "Zephyrus Boots", "Supreme Deathbringer Fairy", "Sparkling Adoration", "Fossil Enchantment" if o == 15 else "Crimson Enchantment", "Star Veil")
        if o in (13, 14, 15):
            core = veil
        arm = "Hallowed Armor" if o >= 15 else "Adamantite Armor"
        ranged_w = "`Super Star Shooter`" if o >= 15 else "`Daedalus Stormbow` (`Holy Arrows`)"
        magic_w = "Refractor Blaster" if o == 16 else "Meteor Staff"
        whip = "Durendal" if o >= 15 else "Cool Whip"
        # Karma'nın silahı diğer dört build'den farklı olmalı; yoksa best_gear() ikisini aynı build'e götürür
        mix_w = "`Bananarang`" if o <= 14 else "`Daedalus Stormbow` (`Holy Arrows`)"
        specs = [
            ("melee", "Melee", "`Drippler Crippler`", f"`{arm}`", core, "`Golden Shower`, `Sanguine Staff`"),
            ("ranged", "Ranged", ranged_w, f"`{arm}`", core, "`Golden Shower`, `Sanguine Staff`"),
            ("magic", "Magic", f"`{magic_w}`", f"`{arm}`", core, "`Golden Shower`, `Sanguine Staff`"),
            ("summoner", "Summon", f"`{whip}`", "`Hallowed Armor`" if o == 15 else "`Spider Armor`", veil, "`Sanguine Staff`, `Golden Shower`"),
            ("mixed", "Multiclass", mix_w, f"`{arm}`", core, "`Sanguine Staff`, `Golden Shower`"),
        ]
    elif o <= 18:
        def mech(last: str) -> str:
            return accs("Butterfly Wings", "Aeolus Boots", "Supreme Deathbringer Fairy", "Sparkling Adoration", "Crimson Enchantment" if o == 17 else "Fossil Enchantment", last)
        arm = "Turtle" if o == 17 else "Hallowed"
        specs = [
            ("melee", "Melee", "`True Excalibur`", "`Turtle Armor`", mech("Fire Gauntlet"), "`Golden Shower`, `Sanguine Staff`"),
            ("ranged", "Ranged", "`Daedalus Stormbow` (`Holy Arrows`)", "`Adamantite Armor`" if o == 17 else "`Hallowed Armor`", mech("Star Veil"), "`Golden Shower`, `Sanguine Staff`"),
            ("magic", "Magic", "`Refractor Blaster`", "`Hallowed Armor`", mech("Biotonic" if o == 17 else "Star Veil"), "`Golden Shower`, `Sanguine Staff`"),
            ("summoner", "Summon", "`Durendal`", "`Spider Armor`", mech("Star Veil"), "`Sanguine Staff`, `Golden Shower`"),
            ("mixed", "Multiclass", "`True Night's Edge`", "`Turtle Armor`", mech("Avenger Emblem" if o == 17 else "Star Veil"), "`Sanguine Staff`, `Golden Shower`"),
        ]
    elif o <= 20:
        core = accs("Spooky Wings", "Master Ninja Gear", "Supreme Deathbringer Fairy", "Sparkling Adoration", "Spectre Enchantment", "Biotonic")
        mage = accs("Spooky Wings", "Master Ninja Gear", "Supreme Deathbringer Fairy", "Wizard Enchantment", "Shroomite Enchantment", "Star Veil")
        minion = "`Raven Staff`" if o == 19 else "`Raven Staff`, `Golden Shower`"  # Golem Eternity'de Ichor'a bağışık
        melee_a = "Turtle Armor" if o == 19 else "Beetle Armor"
        magic_w = "Refractor Blaster" if o == 19 else "Laser Machinegun"
        specs = [
            ("melee", "Melee", "`Terra Blade`", f"`{melee_a}`", core, minion),
            ("ranged", "Ranged", "`Snowman Cannon` (`Rocket III`)", "`Shroomite Armor`", core, minion),
            ("magic", "Magic", f"`{magic_w}`", "`Spectre Armor`", mage, minion),
            ("summoner", "Summon", "`Dark Harvest`", "`Spooky Armor`", core, minion),
            ("mixed", "Multiclass", "`True Excalibur`" if o == 19 else "`Chain Gun` (`Chlorophyte Bullets`)", "`Hallowed Armor`", core, minion),
        ]
    elif o <= 22:
        core = accs("Betsy's Wings", "Betsy's Heart", "Supreme Deathbringer Fairy", "Star Veil", "Spectre Enchantment", "Sparkling Adoration")
        minion = "`Betsy's Wrath`, `Raven Staff`"
        magic_w = "Laser Machinegun"  # Empress güdümlü mermiyi %25 azaltır
        mix_a = "Beetle Armor" if o == 21 else "Hallowed Armor"
        specs = [
            ("melee", "Melee", "`Terra Blade`", "`Beetle Armor`", core, minion),
            ("ranged", "Ranged", "`Snowman Cannon` (`Rocket III`)", "`Shroomite Armor`", core, minion),
            ("magic", "Magic", f"`{magic_w}`", "`Spectre Armor`", core, minion),
            ("summoner", "Summon", "`Dark Harvest`", "`Spooky Armor`", core, "`Raven Staff`, `Betsy's Wrath`"),
            ("mixed", "Multiclass", "`Influx Waver`" if o == 21 else "`Tsunami` (`Holy Arrows`)", f"`{mix_a}`", core, "`Raven Staff`, `Betsy's Wrath`"),
        ]
    elif o == 23:
        core = accs("Empress Wings", "Betsy's Heart", "Supreme Deathbringer Fairy", "Sparkling Adoration", "Spectre Enchantment", "Star Veil")
        minion = "`Betsy's Wrath`, `Terraprisma`"
        specs = [
            ("melee", "Melee", "`Terra Blade`", "`Beetle Armor`", core, minion),
            ("ranged", "Ranged", "`Snowman Cannon` (`Rocket III`)", "`Shroomite Armor`", core, minion),
            ("magic", "Magic", "`Razorblade Typhoon`", "`Spectre Armor`", core, minion),
            ("summoner", "Summon", "`Kaleidoscope`", "`Spooky Armor`", core, "`Terraprisma`, `Betsy's Wrath`"),
            ("mixed", "Multiclass", "`Influx Waver`", "`Beetle Armor`", core, "`Terraprisma`, `Betsy's Wrath`"),
        ]
    elif o == 24:
        # Moon Lord: Mutant's Pact slotu açık (7 / 8), son slot Fargo eşyası
        core = accs("Empress Wings", "Betsy's Heart", "Supreme Deathbringer Fairy", "Sparkling Adoration", "Wizard Enchantment", "Shroomite Enchantment", "Spectre Enchantment")
        army = accs("Empress Wings", "Betsy's Heart", "Supreme Deathbringer Fairy", "Star Veil", "Verdant Doomsayer Mask", "Precision Seal", "Spectre Enchantment")
        minion = "`Betsy's Wrath`, `Terraprisma`"
        specs = [
            ("melee", "Melee", "`Solar Eruption`", "`Beetle Armor`", core, minion),
            ("ranged", "Ranged", "`Phantasm` (`Holy Arrows`)", "`Shroomite Armor`", core, minion),
            ("magic", "Magic", "`Nebula Blaze`", "`Spectre Armor`", core, minion),
            ("summoner", "Summon", "`Kaleidoscope`", "`Spooky Armor`", army, "`Terraprisma`, `Betsy's Wrath`"),
            ("mixed", "Multiclass", "`Solar Eruption` + `Phantasm` (`Holy Arrows`) + `Nebula Blaze` + `Kaleidoscope`", "`Gaia Armor`", army, "`Terraprisma`, `Betsy's Wrath`"),
        ]
    elif o <= 34:
        # Champion'lar, Eridanus ve Abominationn. Force of Life zaten kanat verir.
        def pml(*last: str) -> str:
            return accs("Force of Life", "Mark of the Master", "Colossus Soul", "Sparkling Adoration", *last, "Force of Spirit")
        flex = "Force of Cosmos" if o == 34 else "Supersonic Soul"
        ranged_w = "`The Big Sting`" if o in (28, 34) else "`S.D.M.G.` (`Luminite Bullets`)"
        minion = "`Terraprisma`, `Betsy's Wrath`"
        specs = [
            ("melee", "Melee", "`Star Wrath`", "`Solar Flare Armor`", pml(flex, "Berserker's Soul"), minion),
            ("ranged", "Ranged", ranged_w, "`Eridanus Armor`" if o == 34 else "`Vortex Armor`", pml(flex, "Sniper's Soul"), minion),
            ("magic", "Magic", "`Last Prism`", "`Eridanus Armor`" if o == 34 else "`Nebula Armor`", pml(flex, "Arch Wizard's Soul"), minion),
            ("summoner", "Summon", "`Kaleidoscope`", "`Stardust Armor`", pml("Supersonic Soul", "Conjurist's Soul"), minion),
            ("mixed", "Multiclass", "`Zenith`", "`Solar Flare Armor`", pml(flex, "Force of Nature"), minion) if o < 34 else
            ("mixed", "Multiclass", "`Star Wrath` + `The Big Sting` + `Last Prism` + `Kaleidoscope`", "`Eridanus Armor`", pml(flex, "Conjurist's Soul"), minion),
        ]
    else:
        # Mutant. Styx Gazer burada YOK: tarifi Eternal Energy ister, yani Mutant'tan sonra yapılır.
        def final(last: str) -> str:
            return accs("Soul of the Universe", "Soul of Dimensions", "Soul of Terraria", "Soul of the Master", "Burning Desire", "Anabasis Cell", last)
        minion = "`Staff of Unleashed Ocean`, `Terraprisma`"
        specs = [
            ("melee", "Melee", "`Zenith`", "`Solar Flare Armor`", final("Fire Gauntlet"), minion),
            ("ranged", "Ranged", "`Dragon's Demise`", "`Styx Armor`", final("Shroomite Enchantment"), minion),
            ("magic", "Magic", "`Diffractor Blaster`", "`Styx Armor`", final("Destroyer Emblem"), minion),
            ("summoner", "Summon", "`Kaleidoscope`", "`Eridanus Armor`", final("Papyrus Scarab"), minion),
            ("mixed", "Multiclass", "`Diffractor Blaster` + `Dragon's Demise` + `Zenith` + `Kaleidoscope`", "`Eridanus Armor`", final("Destroyer Emblem"), minion),
        ]

    out: List[CandidateBuild] = []
    for ck, arch, weps, arm, acc_str, sup in specs:
        cls_cov = 4 if (ck == "mixed" and o in (24, 34, 35)) else (2 if ck == "mixed" else 1)
        out.append(CandidateBuild(
            name=_build_name(ck, weps, sup),
            archetype=arch,
            weapons=weps,
            armor=arm,
            accessories=acc_str,
            support_weapons=sup,
            class_key=ck,
            classes_covered=cls_cov,
            hp_base=hp,
        ))
    return out


# ---------------------------------------------------------------------------
# 9. Runner & JSON / Table Output (35 Bosses x 5 Classes x 4 Difficulties = 700)
# ---------------------------------------------------------------------------

def evaluate_all() -> List[Dict[str, object]]:
    """Evaluate all 35 bosses x 5 classes x 4 difficulties (700 evaluations)."""
    assert len(BOSSES) == 35, f"Expected 35 bosses, got {len(BOSSES)}"
    results: List[Dict[str, object]] = []
    for boss in BOSSES:
        cands = build_five_class_candidates(boss)
        assert len(cands) == 5, f"Boss {boss.name} must have 5 class candidates"
        boss_entry: Dict[str, object] = {
            "index": boss.index,
            "boss": boss.name,
            "stage": boss.stage,
            "tier": boss.tier_label,
            "hp_by_diff": dict(zip(DIFFICULTY_KEYS, boss.hp_by_diff)),
            "def_by_mode": {"vanilla": boss.def_by_mode[0], "eternity": boss.def_by_mode[1]},
            "dr_by_mode": {"vanilla": boss.dr_by_mode[0], "eternity": boss.dr_by_mode[1]},
            "weights": boss.weights,
            "flags": list(boss.flags),
            "difficulties": {},
        }
        for diff_key in DIFFICULTY_KEYS:
            scored = [score_build(c, boss, diff_key) for c in cands]
            # Deterministic tie-breaker on build name guarantees 100% order-invariance
            scored.sort(key=lambda x: (-float(x["score"]), str(x["build"])))
            boss_entry["difficulties"][diff_key] = {
                "winner": scored[0]["build"],
                "winner_class": scored[0]["class_key"],
                "winner_score": scored[0]["score"],
                "winner_reforge": scored[0]["reforge"],
                "close_options": close_options(cands, boss, diff_key),
                "rankings": scored,
            }
        results.append(boss_entry)
    return results


def print_table(results: List[Dict[str, object]]) -> None:
    header = (
        f"{'#':>2} | {'Boss':<27} | {'Classic #1':<26} | {'Expert #1':<26} | "
        f"{'Eternity #1':<28} | {'Masochist #1':<28}"
    )
    print("=" * len(header))
    print("FARGO'S SOULS MOD 2.0 (RETURNAL) — v4.0 REAL-STAT ENGINE (35 BOSSES x 5 CLASSES x 4 DIFFS = 700)")
    print("=" * len(header))
    print(header)
    print("-" * len(header))
    for r in results:
        d = r["difficulties"]
        cl = f"{d['classic']['winner_class']:<8} {d['classic']['winner_score']:>4.1f} ({d['classic']['winner_reforge'][:4]})"
        ex = f"{d['expert']['winner_class']:<8} {d['expert']['winner_score']:>4.1f} ({d['expert']['winner_reforge'][:4]})"
        et = f"{d['eternity']['winner_class']:<8} {d['eternity']['winner_score']:>4.1f} ({d['eternity']['winner_reforge'][:8]})"
        ma = f"{d['masochist']['winner_class']:<8} {d['masochist']['winner_score']:>4.1f} ({d['masochist']['winner_reforge'][:8]})"
        print(f"{r['index']:>2} | {r['boss']:<27} | {cl:<26} | {ex:<26} | {et:<28} | {ma:<28}")
    print("=" * len(header))
    print(f"Total bosses: {len(results)} | Total evaluations: {len(results) * 5 * 4}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Fargo's Souls 2.0 v4.1 Real-Stat Build Scoring Engine")
    parser.add_argument("--json", action="store_true", help="Output full JSON results (700 evaluations)")
    parser.add_argument("--boss", type=int, help="Show detailed breakdown for a specific boss index (1-35)")
    args = parser.parse_args()

    results = evaluate_all()

    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
        return 0

    if args.boss is not None:
        matches = [r for r in results if r["index"] == args.boss]
        if not matches:
            print(f"Boss index {args.boss} not found.", file=sys.stderr)
            return 1
        print(json.dumps(matches[0], indent=2, ensure_ascii=False))
        return 0

    print_table(results)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
