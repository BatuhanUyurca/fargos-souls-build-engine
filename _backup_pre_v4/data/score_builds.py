#!/usr/bin/env python3
"""
Terraria Fargo's Souls Mod 2.0 (Returnal) — v3.0 Real-Stat Physics & Ablation Scoring Engine
=============================================================================================
Pure Terraria 1.4.4.9 + Fargo's Souls Mod 2.0 (Returnal) + Fargo's Mutant Mod (NO Calamity).

Evaluates 5 class builds (Melee, Ranged, Magic, Summoner, Mixed) BEFORE EVERY SINGLE ONE
of the 35 bosses across 4 distinct difficulties (35 x 5 x 4 = 700 evaluations):
  - classic   : Vanilla Classic (k_diff=0.50, 5/5/5 slots, Eternity OFF)
  - expert    : Vanilla Expert  (k_diff=0.75, 5/6/6 slots, Eternity OFF)
  - eternity  : Expert + Mutant's Gift (k_diff=0.75, 5/6/7 slots w/ Post-Cultist Mutant's Pact)
  - masochist : Master + Mutant's Gift (k_diff=1.00, 6/7/8 slots w/ Post-Cultist Mutant's Pact)

All mechanics, 2.0 DR diminishing returns, 2.0 Enchantments, 2.0 Weapon nerfs/buffs,
2.0 Reforges, 2.0 Presence debuffs, and 35-boss HP/Def/DR/Damage values are verified
against data/v3-audit-eski-yeni-tablo.md, data/v3-audit-bosses.md, and
data/v3-audit-items-rules.md.

ZERO hardcoded fake weapon/armor ratings:
  - DPS is computed dynamically from WEAPON_DB (base_dmg, use_time, projectiles, ammo, 2.0 nerfs).
  - EHP, DR, Crit, Attack Speed, Mobility, Sustain, Revive, and Debuff Immunity are summed
    dynamically from ARMOR_DB + ACCESSORY_DB for the exact equipped items.
  - Scoring is 100% absolute and Candidate-Order Invariant.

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
from typing import Dict, List, Optional, Sequence, Tuple


# ---------------------------------------------------------------------------
# 1. Verified 2.0 Difficulty Parameters & Strict Slot Caps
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
    "Slimy Shield", "Agitating Lens", "Accursed Ankh", "Darkened Heart",
    "Gutted Heart", "The Queen's Stinger", "Necromantic Brew", "Deer Sinew",
    "Sparkling Adoration", "Pungent Eyeball", "Supreme Deathbringer Fairy",
    "Gelic Wings", "Rusted Oxygen Tank", "Remote Control", "Reinforced Plating",
    "Fused Lens", "Dubious Circuitry", "Pure Heart", "Bionomic Cluster",
    "Magical Bulb", "Lihzahrd Treasure Box", "Betsy's Heart", "Mutant Antibodies",
    "Precision Seal", "Heart of the Master", "Galactic Globe", "Chalice of the Moon",
    "Lump of Flesh", "Abominable Wand", "Soul of the Master", "Mutant's Pact",
    "Box of Gizmos", "Squeaky Toy", "Nymph's Perfume",
}

WINGS_SET = {
    "Fledgling Wings", "Gelic Wings", "Fairy Wings", "Harpy Wings", "Frozen Wings",
    "Flame Wings", "Butterfly Wings", "Spooky Wings", "Festive Wings", "Betsy's Wings",
    "Fishron Wings", "Empress Wings", "Celestial Starboard",
    "Fairy/Frozen Wings", "Gelic/Frozen Wings", "Gelic/Butterfly Wings",
    "Butterfly/Flame Wings", "Steampunk/Spooky Wings", "Fishron/Empress Wings",
    "Empress/Fishron Wings", "Flight Mastery Soul",
}

MEGA_SOUL_CHILDREN = {
    "Soul of the Master": {
        "Heart of the Master", "Chalice of the Moon", "Galactic Globe",
        "Bionomic Cluster", "Dubious Circuitry", "Pure Heart",
        "Supreme Deathbringer Fairy", "Betsy's Heart", "Precision Seal",
    },
    "Soul of Dimensions": {
        "Celestial Starboard", "Aeolus Boots", "Supersonic Soul",
        "Flight Mastery Soul", "Colossus Soul", "Empress Wings",
    },
    "Soul of the Universe": {
        "Berserker's Soul", "Sniper's Soul", "Arch Wizard's Soul", "Conjurist's Soul",
    },
    "Soul of Terraria": {
        "Force of Timber", "Terra Force", "Force of Earth", "Force of Nature",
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
        or n == "Terra Force"
        or "Soul" in n
        or n.endswith("Essence")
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
# 3. Verified Real-Stat Databases (WEAPON_DB, ARMOR_DB, ACCESSORY_DB)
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

WEAPON_DB: Dict[str, Dict[str, object]] = {
    # Test / Starter weapon (must collapse DPS when swapped in!)
    "Copper Shortsword":       {"dmg": 5,   "use": 13, "proj": 1.0, "cls": "Melee",  "homing": 0.0,  "pierce": 1.0,  "adam_ex": True},
    # Pre-Hardmode Melee
    "Platinum Broadsword":     {"dmg": 16,  "use": 19, "proj": 1.1, "cls": "Melee",  "homing": 0.0,  "pierce": 1.05, "adam_ex": True},
    "Mace":                    {"dmg": 18,  "use": 36, "proj": 1.6, "cls": "Melee",  "homing": 0.0,  "pierce": 1.25, "adam_ex": True},
    "Ice Boomerang":           {"dmg": 21,  "use": 16, "proj": 1.0, "cls": "Melee",  "homing": 0.0,  "pierce": 1.0},
    "Enchanted Sword":         {"dmg": 23,  "use": 21, "proj": 1.4, "cls": "Melee",  "homing": 0.0,  "pierce": 1.15},
    "Blade of Grass":          {"dmg": 18,  "use": 20, "proj": 1.6, "cls": "Melee",  "homing": 0.0,  "pierce": 1.25, "adam_ex": True},
    "Starfury":                {"dmg": 25,  "use": 20, "proj": 1.4, "cls": "Melee",  "homing": 0.15, "pierce": 1.15, "et_dmg": 0.80},
    "Leash of Cthulhu":        {"dmg": 34,  "use": 26, "proj": 1.6, "cls": "Melee",  "homing": 0.10, "pierce": 1.35, "adam_ex": True},
    "The Rotted Fork":         {"dmg": 17,  "use": 25, "proj": 1.8, "cls": "Melee",  "homing": 0.0,  "pierce": 1.55, "adam_ex": True},
    "Volcano":                 {"dmg": 40,  "use": 34, "proj": 1.7, "cls": "Melee",  "homing": 0.0,  "pierce": 1.50, "adam_ex": True},
    "Sunfury":                 {"dmg": 64,  "use": 42, "proj": 1.8, "cls": "Melee",  "homing": 0.0,  "pierce": 1.45, "adam_ex": True},
    "Night's Edge":            {"dmg": 40,  "use": 21, "proj": 2.2, "cls": "Melee",  "homing": 0.10, "pierce": 1.65, "adam_ex": True},
    # Pre-Hardmode Ranged
    "Platinum/Gold Bow":       {"dmg": 13,  "use": 25, "proj": 1.0, "cls": "Ranged", "ammo": 10, "pierce": 1.45},
    "Demon/Tendon Bow":        {"dmg": 19,  "use": 25, "proj": 1.0, "cls": "Ranged", "ammo": 10, "pierce": 1.45},
    "Boomstick":               {"dmg": 14,  "use": 42, "proj": 3.5, "cls": "Ranged", "ammo": 7,  "pierce": 1.05},
    "Minishark":               {"dmg": 6,   "use": 8,  "proj": 1.0, "cls": "Ranged", "ammo": 7,  "pierce": 1.0},
    "Musket":                  {"dmg": 31,  "use": 36, "proj": 1.0, "cls": "Ranged", "ammo": 7,  "et_spd": 0.75},
    "The Bee's Knees":         {"dmg": 23,  "use": 23, "proj": 2.5, "cls": "Ranged", "ammo": 5,  "homing": 0.85, "pierce": 1.15},
    "Molten Fury":             {"dmg": 31,  "use": 22, "proj": 1.0, "cls": "Ranged", "ammo": 10, "pierce": 1.30, "et_dmg": 0.75},
    "Phoenix Blaster":         {"dmg": 33,  "use": 14, "proj": 1.0, "cls": "Ranged", "ammo": 8,  "et_dmg": 0.80},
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
    "Snapthorn":               {"dmg": 18,  "use": 24, "proj": 1.2, "cls": "Summon", "homing": 0.75, "pierce": 1.20, "adam_ex": True},
    "Spinal Tap":              {"dmg": 27,  "use": 28, "proj": 1.3, "cls": "Summon", "homing": 0.80, "pierce": 1.35, "adam_ex": True},
    # Hardmode Melee
    "Shadowflame Knife":       {"dmg": 38,  "use": 11, "proj": 1.25,"cls": "Melee",  "homing": 0.15, "pierce": 1.25},
    "Drippler Crippler":       {"dmg": 110, "use": 40, "proj": 1.9, "cls": "Melee",  "pierce": 1.50, "adam_ex": True},
    "Bananarang":              {"dmg": 45,  "use": 11, "proj": 1.4, "cls": "Melee",  "pierce": 1.15},
    "True Night's Edge":       {"dmg": 70,  "use": 32, "proj": 2.6, "cls": "Melee",  "pierce": 1.70, "adam_ex": True},
    "True Excalibur":          {"dmg": 72,  "use": 18, "proj": 1.9, "cls": "Melee",  "pierce": 1.50, "adam_ex": True},
    "Terra Blade":             {"dmg": 85,  "use": 18, "proj": 2.7, "cls": "Melee",  "pierce": 1.75, "adam_ex": True},
    "The Dicer":               {"dmg": 76,  "use": 22, "proj": 1.8, "cls": "Melee",  "pierce": 1.35},
    "Influx Waver":            {"dmg": 100, "use": 20, "proj": 2.3, "cls": "Melee",  "pierce": 1.25},
    "Vampire Knives":          {"dmg": 29,  "use": 16, "proj": 4.2, "cls": "Melee",  "pierce": 1.05},
    "Daybreak":                {"dmg": 150, "use": 15, "proj": 1.9, "cls": "Melee",  "dot": True, "adam_ex": True},
    "Solar Eruption":          {"dmg": 105, "use": 20, "proj": 2.6, "cls": "Melee",  "pierce": 1.75, "et_dmg": 1.25, "adam_ex": True},  # 2.0 +25% buff!
    # Hardmode Ranged
    "Dart Rifle":              {"dmg": 52,  "use": 24, "proj": 2.6, "cls": "Ranged", "ammo": 10, "apen": 15, "pierce": 1.35},
    "Dart Rifle/Pistol":       {"dmg": 52,  "use": 24, "proj": 2.6, "cls": "Ranged", "ammo": 10, "apen": 15, "pierce": 1.35},
    "Onyx Blaster":            {"dmg": 24,  "use": 48, "proj": 5.2, "cls": "Ranged", "ammo": 13, "apen": 15},
    "Daedalus Stormbow":       {"dmg": 38,  "use": 19, "proj": 3.3, "cls": "Ranged", "ammo": 12, "pierce": 1.70, "et_spd": 0.70},  # 2.0 -30% spd
    "Megashark":               {"dmg": 25,  "use": 7,  "proj": 1.0, "cls": "Ranged", "ammo": 11, "homing": 0.55},
    "Super Star Shooter":      {"dmg": 60,  "use": 18, "proj": 1.7, "cls": "Ranged", "pierce": 1.85},  # 2.0: nerf REMOVED!
    "Chlorophyte Shotbow":     {"dmg": 34,  "use": 19, "proj": 2.5, "cls": "Ranged", "ammo": 12},
    "Snowman Cannon":          {"dmg": 67,  "use": 19, "proj": 1.6, "cls": "Ranged", "ammo": 65, "homing": 0.90, "pierce": 1.40},  # 2.0: nerf REMOVED!
    "Chain Gun":               {"dmg": 31,  "use": 4,  "proj": 1.0, "cls": "Ranged", "ammo": 9,  "homing": 0.50},
    "Tsunami":                 {"dmg": 53,  "use": 24, "proj": 5.0, "cls": "Ranged", "ammo": 13, "pierce": 1.25},
    "Eventide":                {"dmg": 50,  "use": 22, "proj": 4.5, "cls": "Ranged", "ammo": 12, "pierce": 1.35},
    "Vortex Beater":           {"dmg": 50,  "use": 5,  "proj": 1.25,"cls": "Ranged", "ammo": 9,  "homing": 0.65},
    "Phantasm":                {"dmg": 50,  "use": 12, "proj": 4.8, "cls": "Ranged", "ammo": 13, "et_dmg": 0.80},  # 2.0 -20% dmg
    # Hardmode Magic
    "Sky Fracture":            {"dmg": 38,  "use": 20, "proj": 3.0, "cls": "Magic",  "crit": 0.24},
    "Crystal Serpent":         {"dmg": 40,  "use": 29, "proj": 2.4, "cls": "Magic",  "pierce": 1.30},
    "Meteor Staff":            {"dmg": 50,  "use": 10, "proj": 1.3, "cls": "Magic",  "pierce": 1.40},
    "Refractor Blaster":       {"dmg": 44,  "use": 12, "proj": 1.9, "cls": "Magic",  "pierce": 1.30},
    "Razorpine":               {"dmg": 48,  "use": 9,  "proj": 2.8, "cls": "Magic",  "et_dmg": 0.70},  # 2.0 -30% dmg
    "Blizzard Staff":          {"dmg": 58,  "use": 7,  "proj": 2.0, "cls": "Magic",  "et_dmg": 0.70, "et_spd": 0.70},  # 2.0 -30%/-30%
    "Laser Machinegun":        {"dmg": 60,  "use": 8,  "proj": 2.0, "cls": "Magic",  "et_dmg": 0.75},
    "Razorblade Typhoon":      {"dmg": 85,  "use": 30, "proj": 3.4, "cls": "Magic",  "homing": 0.95, "pierce": 1.50},
    "Nebula Blaze":            {"dmg": 130, "use": 12, "proj": 1.3, "cls": "Magic",  "homing": 0.85, "et_dmg": 0.80},  # 2.0 -20% dmg
    "Nebula Arcanum":          {"dmg": 70,  "use": 30, "proj": 3.2, "cls": "Magic",  "homing": 0.75, "pierce": 1.50, "et_dmg": 0.80},
    # Hardmode Summon
    "Cool Whip":               {"dmg": 45,  "use": 30, "proj": 1.3, "cls": "Summon", "homing": 0.85, "adam_ex": True},
    "Durendal":                {"dmg": 55,  "use": 28, "proj": 1.4, "cls": "Summon", "homing": 0.85, "adam_ex": True},
    "Morning Star":            {"dmg": 165, "use": 35, "proj": 1.1, "cls": "Summon", "homing": 0.80, "et_dmg": 0.70, "adam_ex": True},
    "Dark Harvest":            {"dmg": 100, "use": 27, "proj": 1.5, "cls": "Summon", "homing": 0.90, "pierce": 1.30, "adam_ex": True},
    "Kaleidoscope":            {"dmg": 180, "use": 28, "proj": 1.5, "cls": "Summon", "homing": 0.95, "crit": 0.10, "adam_ex": True},
    # Post-Moon Lord Weapons
    "Zenith":                  {"dmg": 190, "use": 30, "proj": 9.5, "cls": "Melee",  "homing": 0.95, "pierce": 1.65, "adam_ex": True},
    "Star Wrath":              {"dmg": 170, "use": 16, "proj": 3.6, "cls": "Melee",  "pierce": 1.35, "adam_ex": True},
    "S.D.M.G.":                {"dmg": 85,  "use": 5,  "proj": 1.0, "cls": "Ranged", "ammo": 15, "homing": 0.55, "reflect": True},
    "Dragon's Breath":         {"dmg": 115, "use": 9,  "proj": 2.3, "cls": "Ranged", "homing": 0.75, "pierce": 1.35, "reflect": True},
    "Last Prism":              {"dmg": 100, "use": 10, "proj": 5.4, "cls": "Magic",  "pierce": 1.60, "et_dmg": 0.75, "adam_ex": True},
    "Lunar Flare":             {"dmg": 100, "use": 20, "proj": 3.8, "cls": "Magic",  "pierce": 1.45},
    "Terraprisma":             {"dmg": 90,  "use": 15, "proj": 1.6, "cls": "Summon", "homing": 1.0,  "adam_ex": True},
    "Stardust Dragon Staff":   {"dmg": 40,  "use": 16, "proj": 2.4, "cls": "Summon", "homing": 0.95, "pierce": 1.50, "et_dmg": 0.67, "adam_ex": True},
    "The Blender":             {"dmg": 215, "use": 18, "proj": 5.5, "cls": "Melee",  "homing": 0.85, "pierce": 1.50, "adam_ex": True},
    "Gemini Glaives":          {"dmg": 190, "use": 14, "proj": 4.8, "cls": "Ranged", "homing": 0.85, "pierce": 1.45},
    "Styx Gazer":              {"dmg": 265, "use": 18, "proj": 6.0, "cls": "Magic",  "homing": 0.95, "pierce": 1.55, "adam_ex": True},
    "Staff of Unleashed Ocean":{"dmg": 165, "use": 14, "proj": 3.4, "cls": "Summon", "homing": 0.95, "adam_ex": True},
    # Support Minions / Sentries (used for free passive DPS + pure Summoner scaling)
    "Abigail's Flower":        {"dmg": 10,  "use": 36, "proj": 1.0, "cls": "Summon", "homing": 0.85, "adam_ex": True},
    "Flinx Staff":             {"dmg": 10,  "use": 30, "proj": 1.0, "cls": "Summon", "homing": 0.85, "adam_ex": True},
    "Vampire Frog Staff":      {"dmg": 14,  "use": 30, "proj": 1.0, "cls": "Summon", "homing": 0.85, "adam_ex": True},
    "Hornet Staff":            {"dmg": 14,  "use": 34, "proj": 1.0, "cls": "Summon", "homing": 0.80, "adam_ex": True},
    "Imp Staff":               {"dmg": 17,  "use": 36, "proj": 1.0, "cls": "Summon", "homing": 0.80, "adam_ex": True},
    "Blade Staff":             {"dmg": 10,  "use": 15, "proj": 1.2, "cls": "Summon", "homing": 1.0,  "apen": 25, "adam_ex": True},
    "Sanguine Staff":          {"dmg": 35,  "use": 24, "proj": 1.2, "cls": "Summon", "homing": 1.0,  "adam_ex": True},
    "Raven Staff":             {"dmg": 55,  "use": 22, "proj": 1.3, "cls": "Summon", "homing": 0.95, "adam_ex": True},
    "Xeno Staff":              {"dmg": 36,  "use": 20, "proj": 1.4, "cls": "Summon", "homing": 1.0,  "et_dmg": 0.70, "adam_ex": True},
    "Stardust Cell Staff":     {"dmg": 60,  "use": 22, "proj": 1.4, "cls": "Summon", "homing": 0.95, "dot": True, "adam_ex": True},
    "Houndius Shootius":       {"dmg": 24,  "use": 40, "proj": 1.0, "cls": "Summon", "homing": 0.70, "adam_ex": True},
    "Nimbus Rod":              {"dmg": 36,  "use": 20, "proj": 1.5, "cls": "Magic",  "pierce": 1.60},
    "Golden Shower":           {"dmg": 30,  "use": 18, "proj": 1.0, "cls": "Magic",  "apen": 15},
    "Betsy's Wrath":           {"dmg": 65,  "use": 20, "proj": 1.0, "cls": "Magic",  "apen": 40},  # 25 in Eternity!
}


# Armor DB: defense, dr, dmg, crit, atk_spd, minions, regen, dodge, mobility, graze, hp
ARMOR_DB: Dict[str, Dict[str, float]] = {
    # Pre-Hardmode
    "Platinum Armor":          {"def": 20},
    "Gladiator Armor":         {"def": 16, "kb_imm": 1.0},
    "Jungle Armor":            {"def": 17, "dmg": 0.06, "crit": 0.12},
    "Crimson Armor":           {"def": 19, "dmg": 0.09, "regen": 2.5},
    "Necro Armor":             {"def": 19, "dmg": 0.15, "crit": 0.10},
    "Obsidian Armor":          {"def": 15, "dmg": 0.31, "atk_spd": 0.15, "minions": 1},
    "Molten Armor":            {"def": 25, "dmg": 0.17, "crit": 0.07, "atk_spd": 0.07},
    "Nekomi Armor":            {"def": 20, "dmg": 0.12, "crit": 0.07, "mobility": 0.8, "graze": 0.12},
    "Wizard Hat + Diamond Robe + Jungle Pants": {"def": 11, "dmg": 0.15, "crit": 0.16},
    # Hardmode
    "Spider Armor":            {"def": 20, "dmg": 0.28, "minions": 3},
    "Forbidden Armor":         {"def": 26, "dmg": 0.25, "minions": 2},
    "Adamantite Armor":        {"def": 44, "dmg": 0.20, "crit": 0.15, "atk_spd": 0.10},
    "Titanium Armor":          {"def": 45, "dmg": 0.19, "crit": 0.15, "dr": 0.05},
    "Adamantite/Titanium Armor": {"def": 45, "dmg": 0.20, "crit": 0.15, "dr": 0.04},
    "Adamantite Mask + Frost Breastplate + Mythril Greaves": {"def": 45, "dmg": 0.16, "crit": 0.23, "atk_spd": 0.14},
    "Titanium Mask + Frost Breastplate + Titanium Greaves":  {"def": 47, "dmg": 0.16, "crit": 0.22, "atk_spd": 0.12},
    "Hallowed Armor":          {"def": 44, "dmg": 0.17, "crit": 0.15, "dodge": 0.12, "mobility": 0.4},
    "Chlorophyte Mask + Turtle Scale Mail + Chlorophyte Greaves": {"def": 62, "dmg": 0.24, "crit": 0.22},
    "Turtle Armor":            {"def": 65, "dmg": 0.14, "crit": 0.12, "dr": 0.15},
    "Shroomite Armor":         {"def": 51, "dmg": 0.28, "crit": 0.25, "mobility": 0.5},
    "Shroomite Helmet + Red Riding Dress + Red Riding Leggings": {"def": 50, "dmg": 0.30, "crit": 0.32, "mobility": 0.6},
    "Spectre Armor":           {"def": 42, "dmg": 0.25, "crit": 0.17, "regen": 2.0},
    "Spooky Armor":            {"def": 30, "dmg": 0.58, "minions": 4, "mobility": 0.5},
    "Beetle Armor":            {"def": 73, "dmg": 0.16, "crit": 0.08, "dr": 0.25},
    "Chlorophyte Mask + Valhalla Knight's Breastplate + Shinobi Infiltrator's Pants": {"def": 68, "dmg": 0.36, "crit": 0.26, "regen": 4.0, "mobility": 0.6},
    "Gaia Armor":              {"def": 66, "dmg": 0.35, "crit": 0.20, "dr": 0.10, "minions": 2, "mobility": 0.6},
    # Post-Moon Lord
    "Solar Flare Armor":       {"def": 78, "dmg": 0.29, "crit": 0.26, "atk_spd": 0.15, "dr": 0.20, "regen": 3.0},
    "Vortex Armor":            {"def": 62, "dmg": 0.36, "crit": 0.27, "mobility": 0.5},
    "Nebula Armor":            {"def": 46, "dmg": 0.38, "crit": 0.22, "regen": 5.0, "mobility": 0.5},
    "Stardust Armor":          {"def": 38, "dmg": 0.66, "minions": 5},
    "Eridanus Armor":          {"def": 82, "dmg": 0.55, "crit": 0.30, "dr": 0.12, "minions": 3, "mobility": 0.9},
    "Styx Armor":              {"def": 96, "dmg": 0.70, "crit": 0.35, "dr": 0.18, "minions": 3, "mobility": 1.2, "graze": 0.20, "hp": 100},
}


# Accessory DB: Verified 1.4.4.9 & Fargo's Souls 2.0 stats!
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
    "Terraspark/Zephyr Boots":   {"mobility": 3.0, "debuff_imm": 0.15},
    "Amphibian Boots":           {"mobility": 2.5},
    "Zephyr Boots":              {"mobility": 3.2},
    "Aeolus Boots":              {"mobility": 3.8, "atk_spd": 0.05},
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
    "Gelic Wings":               {"mobility": 2.9, "debuff_imm": 0.10},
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
    "Rusted Oxygen Tank":        {"mobility": 2.2, "debuff_imm": 0.15},
    # Dash
    "Climbing Claws":            {"mobility": 0.8},
    "Shoe Spikes":               {"mobility": 0.8},
    "Tiger Climbing Gear":       {"mobility": 1.2},
    "Shield of Cthulhu":         {"def": 2, "mobility": 2.2, "active_dash": 1.0},
    "The Queen's Stinger":       {"apen": 10, "mobility": 2.4, "debuff_imm": 0.25, "active_dash": 1.0},
    "Necromantic Brew":          {"mobility": 2.5, "dr": 0.05, "debuff_imm": 0.20, "active_dash": 1.0},
    "Tabi":                      {"mobility": 2.6, "active_dash": 1.0},
    "Master Ninja Gear":         {"mobility": 2.9, "dodge": 0.10, "active_dash": 1.0},
    "Betsy's Heart":             {"mobility": 3.2, "apen": 15, "active_dash": 1.5},
    # Defense / Survival / Sustain
    "Shackle":                   {"def": 1},
    "Slimy Shield":              {"def": 2, "mobility": 0.9, "debuff_imm": 0.15},
    "Bezoar":                    {"debuff_imm": 0.35},
    "Cobalt Shield":             {"def": 1, "debuff_imm": 0.10},
    "Obsidian Shield":           {"def": 2, "debuff_imm": 0.20},
    "Ankh Shield":               {"def": 4, "debuff_imm": 0.65},
    "Worm Scarf":                {"dr": 0.17},
    "Brain of Confusion":        {"dodge": 0.14, "crit": 0.06},
    "Cross Necklace":            {"iframe": 1.0},
    "Star Veil":                 {"iframe": 1.0, "dmg": 0.03},
    "Charm of Myths":            {"regen": 1.0, "heal_mult": 0.33},
    "Band of Regeneration":      {"regen": 1.0},
    "Mana Cloak":                {"dmg": 0.05, "regen": 0.5},
    "Frozen Shield":             {"def": 6, "dr": 0.12},
    "Hero Shield":               {"def": 10},
    "Paladin's Shield":          {"def": 6},
    "Reinforced Plating":        {"def": 15, "dr": 0.05, "debuff_imm": 0.35},
    "Remote Control":            {"def": 4, "dr": 0.05, "debuff_imm": 0.25, "dmg": 0.04},
    "Fused Lens":                {"crit": 0.12, "atk_spd": 0.08, "debuff_imm": 0.25},
    "Pure Heart":                {"hp": 50, "def": 6, "debuff_imm": 0.55},
    "Dubious Circuitry":         {"def": 15, "dr": 0.10, "crit": 0.10, "debuff_imm": 0.55},
    "Bionomic Cluster":          {"def": 6, "regen": 2.0, "debuff_imm": 0.75},
    "Magical Bulb":              {"regen": 2.5, "debuff_imm": 0.50},
    "Lihzahrd Treasure Box":     {"def": 6, "debuff_imm": 0.40, "mobility": 0.8},
    "Supreme Deathbringer Fairy":{"def": 6, "apen": 10, "dmg": 0.08, "mobility": 2.2, "debuff_imm": 0.45, "active_dash": 1.0},
    "Galactic Globe":            {"def": 12, "dr": 0.08, "regen": 3.0, "debuff_imm": 0.80, "dmg": 0.08},
    "Chalice of the Moon":       {"def": 14, "dr": 0.10, "dmg": 0.12, "debuff_imm": 0.85, "regen": 2.5},
    "Heart of the Master":       {"def": 12, "dr": 0.10, "dmg": 0.20, "mobility": 2.8, "precision": 1.0, "active_dash": 1.5, "debuff_imm": 0.75},
    "Mutant Antibodies":         {"dmg": 0.20, "debuff_imm": 0.45, "mobility": 1.2},
    "Precision Seal":            {"precision": 1.0, "mobility": 1.4},
    "Lump of Flesh":             {"def": 8, "dmg": 0.12, "apen": 10},
    "Agitating Lens":            {"dmg": 0.10, "mobility": 0.6, "debuff_imm": 0.20},
    "Sparkling Adoration":       {"graze": 0.25, "mobility": 0.6},
    "Abominable Wand":           {"graze": 0.30, "revive": 320.0, "debuff_imm": 0.85, "dmg": 0.12},
    # Offensive Accessories
    "Shark Tooth Necklace":      {"apen": 5},
    "Stinger Necklace":          {"apen": 5, "dmg": 0.04, "regen": 0.5},
    "Hive Pack":                 {"dmg": 0.10},
    "Warrior Emblem":            {"dmg": 0.15},
    "Ranger Emblem":             {"dmg": 0.15},
    "Sorcerer Emblem":           {"dmg": 0.15},
    "Summoner Emblem":           {"dmg": 0.15},
    "Avenger Emblem":            {"dmg": 0.15},  # Verified 2.0 buff (+12% -> +15%)!
    "Destroyer Emblem":          {"dmg": 0.10, "crit": 0.08},
    "Fire Gauntlet":             {"dmg": 0.12, "atk_spd": 0.12},
    "Recon Scope":               {"dmg": 0.10, "crit": 0.10},
    "Celestial Shell":           {"def": 6, "dmg": 0.10, "crit": 0.02, "atk_spd": 0.10, "regen": 1.5},
    "Papyrus Scarab":            {"dmg": 0.15, "minions": 1},
    "Barbarian's Essence":       {"dmg": 0.18, "crit": 0.05, "atk_spd": 0.10},
    "Sharpshooter's Essence":    {"dmg": 0.18, "crit": 0.08},
    "Apprentice's Essence":      {"dmg": 0.18, "crit": 0.05},
    "Occultist's Essence":       {"dmg": 0.18, "minions": 1},
    # Verified 2.0 Enchantments (with exact Wizard/Force upgrade bonuses!)
    "Wizard Enchantment":        {"is_wizard": True},
    "Boreal Wood Enchantment":   {"dmg": 0.05, "wiz_bonus": {"dmg": 0.06}},
    "Cactus Enchantment":        {"def": 2, "dmg": 0.06, "wiz_bonus": {"dmg": 0.07}},
    "Pumpkin Enchantment":       {"dmg": 0.06, "regen": 0.8, "wiz_bonus": {"dmg": 0.06, "regen": 0.8}},
    "Copper Enchantment":        {"dmg": 0.06, "wiz_bonus": {"dmg": 0.08}},
    "Tin Enchantment":           {"tin_cap": 0.25, "wiz_bonus": {"tin_cap": 0.35}},  # 2.0: +5%->+25% / Wiz +35%!
    "Silver Enchantment":        {"def": 3, "dmg": 0.09, "dr": 0.05, "wiz_bonus": {"dmg": 0.09, "dr": 0.05}},  # 2.0: 2x parry boost
    "Tungsten Enchantment":      {"dmg": 0.10, "wiz_bonus": {"dmg": 0.08}},
    "Jungle Enchantment":        {"mobility": 1.5, "dmg": 0.04, "wiz_bonus": {"mobility": 0.7, "dmg": 0.05}},
    "Ninja Enchantment":         {"crit": 0.06, "mobility": 1.1, "wiz_bonus": {"crit": 0.06, "mobility": 0.6}},
    "Gladiator Enchantment":     {"dmg": 0.08, "def": 3, "wiz_bonus": {"dmg": 0.07, "def": 3}},
    "Fossil Enchantment":        {"revive": 40.0, "regen": 0.8, "wiz_bonus": {"revive": 200.0, "regen": 1.0}},
    "Crimson Enchantment":       {"mobility": 0.9, "lifesteal": 1.8, "wiz_bonus": {"mobility": 0.5, "lifesteal": 1.2}},  # 2.0 rework!
    "Shadow Enchantment":        {"dmg": 0.10, "wiz_bonus": {"dmg": 0.08}},  # 2.0 Shadow Orbs rework!
    "Bee Enchantment":           {"mobility": 1.6, "dmg": 0.09, "wiz_bonus": {"mobility": 0.7, "dmg": 0.08}},  # 2.0 flight+flowers!
    "Obsidian Enchantment":      {"dmg": 0.10, "debuff_imm": 0.25, "wiz_bonus": {"dmg": 0.08}},
    "Molten Enchantment":        {"dmg": 0.15, "wiz_bonus": {"dmg": 0.10}},  # 2.0: +15% / Wiz +25%!
    "Necro Enchantment":         {"dmg": 0.11, "wiz_bonus": {"dmg": 0.07}},
    "Palladium Enchantment":     {"regen": 2.5, "wiz_bonus": {"regen": 2.5}},
    "Cobalt Enchantment":        {"dmg": 0.10, "mobility": 0.8, "wiz_bonus": {"dmg": 0.08}},
    "Mythril Enchantment":       {"atk_spd": 0.12, "wiz_bonus": {"atk_spd": 0.08}},
    "Orichalcum Enchantment":    {"dmg": 0.11, "wiz_bonus": {"dmg": 0.08}},
    "Adamantite Enchantment":    {"adam_spd": 0.20, "wiz_bonus": {"adam_spd": 0.33}},  # 2.0: +20%/+33% (halved homing!)
    "Titanium Enchantment":      {"dr": 0.15, "debuff_imm": 0.25, "wiz_bonus": {"dr": 0.10, "debuff_imm": 0.15}},
    "Forbidden Enchantment":     {"dmg": 0.15, "wiz_bonus": {"dmg": 0.10}},
    "Hallowed Enchantment":      {"heal_mult": 0.10, "overheal": 100.0, "wiz_bonus": {"heal_mult": 0.05, "overheal": 50.0}},  # 2.0 rework!
    "Chlorophyte Enchantment":   {"dmg": 0.12, "wiz_bonus": {"dmg": 0.08}},
    "Turtle Enchantment":        {"def": 8, "dr": 0.10, "wiz_bonus": {"dr": 0.08}},
    "Shroomite Enchantment":     {"dmg": 0.14, "crit": 0.08, "wiz_bonus": {"dmg": 0.08, "crit": 0.06}},
    "Spectre Enchantment":       {"revive": 100.0, "regen": 1.5, "dmg": 0.06, "wiz_bonus": {"revive": 200.0, "regen": 1.5, "dmg": 0.06}},
    "Spooky Enchantment":        {"dmg": 0.14, "minions": 1, "wiz_bonus": {"dmg": 0.08}},
    "Beetle Enchantment":        {"dr": 0.15, "dmg": 0.05, "wiz_bonus": {"dr": 0.075, "dmg": 0.04}},  # 2.0: 6/9 beetles x 2.5% DR, NO flight!
    "Valhalla Knight Enchantment":{"mobility": 1.5, "active_dash": 0.8, "wiz_bonus": {"mobility": 0.8}},  # 2.0: NO +15 Def/heal!
    # Verified 2.0 Forces
    "Force of Timber":           {"def": 4, "dmg": 0.18, "regen": 1.0},
    "Terra Force":               {"def": 6, "tin_cap": 0.35, "dmg": 0.22, "dr": 0.08},
    "Force of Earth":            {"def": 8, "dr": 0.25, "regen": 4.0, "adam_spd": 0.33, "debuff_imm": 0.35},
    "Force of Nature":           {"dmg": 0.34, "crit": 0.10, "lifesteal": 2.5, "mobility": 1.0},
    "Force of Life":             {"def": 10, "dr": 0.25, "dmg": 0.20, "regen": 2.0, "mobility": 1.5},
    "Force of Death":            {"dmg": 0.32, "crit": 0.10, "minions": 2, "mobility": 1.2},
    "Force of Spirit":           {"revive": 220.0, "heal_mult": 0.15, "overheal": 150.0, "dmg": 0.24, "regen": 2.5},
    "Force of Will":             {"def": 8, "dmg": 0.26, "mobility": 1.8, "active_dash": 1.0},
    "Force of Cosmos":           {"def": 12, "dr": 0.12, "dmg": 0.42, "crit": 0.18, "atk_spd": 0.12, "minions": 2, "regen": 3.0},
    # Verified 2.0 Souls
    "Berserker's Soul":          {"dmg": 0.35, "crit": 0.15, "atk_spd": 0.22},
    "Sniper's Soul":             {"dmg": 0.35, "crit": 0.18, "apen": 15},
    "Arch Wizard's Soul":        {"dmg": 0.35, "crit": 0.15},
    "Conjurist's Soul":          {"dmg": 0.35, "minions": 3, "atk_spd": 0.15},
    "Colossus Soul":             {"hp": 100, "def": 20, "dr": 0.20, "regen": 3.0, "debuff_imm": 0.90},
    "Supersonic Soul":           {"mobility": 4.5, "active_dash": 1.2},
    "Flight Mastery Soul":       {"mobility": 5.2},
    "Soul of the Universe":      {"dmg": 0.65, "crit": 0.25, "atk_spd": 0.25, "apen": 20, "minions": 3},
    "Soul of Dimensions":        {"hp": 100, "def": 24, "dr": 0.22, "mobility": 5.8, "regen": 3.5, "debuff_imm": 0.90, "active_dash": 1.5},
    "Soul of Terraria":          {"def": 18, "dr": 0.30, "dmg": 0.58, "crit": 0.25, "atk_spd": 0.20, "revive": 250.0, "heal_mult": 0.15, "overheal": 150.0, "regen": 4.0},
    "Soul of the Master":        {"def": 22, "dr": 0.22, "dmg": 0.35, "crit": 0.15, "mobility": 3.2, "precision": 1.0, "active_dash": 1.5, "debuff_imm": 0.95, "regen": 4.0},
}


# ---------------------------------------------------------------------------
# 4. Data Structures & Verified 35-Boss Matrix (from data/v3-audit-bosses.md)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class BossProfile:
    index: int
    name: str
    stage: str               # "Pre-HM", "HM", "Post-ML"
    tier_label: str
    # Verified HP per difficulty: (classic, expert, eternity, masochist)
    hp_by_diff: Tuple[int, int, int, int]
    # Verified representative Defense: (classic_expert, eternity_masochist)
    def_by_mode: Tuple[int, int]
    # Verified representative Raw Hit Damage: (classic, expert, eternity, masochist)
    # Note: Masochist applies 0.9f un-stat-bloat-ening (EModeGlobalNPC.cs) where wiki gives Master base
    dmg_by_diff: Tuple[int, int, int, int]
    # Verified Boss DR: (classic_expert, eternity_masochist)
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


# Verified 35-Boss Table (100% aligned with data/v3-audit-bosses.md!)
BOSSES: List[BossProfile] = [
    # --- PRE-HARDMODE (11) ---
    BossProfile(1, "Trojan Squirrel", "Pre-HM", "Pre-Boss #1",
        (1850, 3700, 3700, 5550), (2, 2), (24, 48, 48, 65), (0.0, 0.0),
        {"burst": 6, "pierce": 9, "homing": 4, "mobility": 6, "def_dr": 6, "sustain": 5, "debuff": 2},
        flags=("multi_part",), target_ttk=45.0),
    BossProfile(2, "King Slime", "Pre-HM", "Pre-Boss #2",
        (2000, 2800, 2800, 3570), (10, 10), (40, 64, 64, 86), (0.0, 0.0),
        {"burst": 6, "pierce": 5, "homing": 5, "mobility": 7, "def_dr": 6, "sustain": 5, "debuff": 3},
        target_ttk=45.0),
    BossProfile(3, "Eye of Cthulhu", "Pre-HM", "Early Pre-HM",
        (2800, 3640, 3640, 4641), (8, 8), (20, 34, 34, 49), (0.0, 0.0),
        {"burst": 7, "pierce": 5, "homing": 6, "mobility": 8, "def_dr": 6, "sustain": 6, "debuff": 4},
        time_limit=540.0, limit_label="Şafak Despawn (540s)", target_ttk=50.0, breakers=("curse_of_the_moon",)),
    BossProfile(4, "Cursed Coffin", "Pre-HM", "Post-EoC",
        (3000, 6000, 6000, 9000), (10, 10), (35, 70, 70, 95), (0.0, 0.0),
        {"burst": 7, "pierce": 5, "homing": 7, "mobility": 7, "def_dr": 7, "sustain": 7, "debuff": 4},
        target_ttk=55.0),
    BossProfile(5, "Eater of Worlds", "Pre-HM", "Evil Boss (Corruption)",
        (10050, 15120, 15120, 19224), (8, 18), (32, 54, 64, 86), (0.0, 0.18),
        {"burst": 5, "pierce": 10, "homing": 4, "mobility": 6, "def_dr": 7, "sustain": 7, "debuff": 6},
        flags=("multi_part",), target_ttk=55.0),
    BossProfile(6, "Brain of Cthulhu", "Pre-HM", "Evil Boss (Crimson)",
        (3250, 5525, 7755, 9885), (14, 14), (30, 54, 64, 88), (0.0, 0.25),
        {"burst": 6, "pierce": 8, "homing": 7, "mobility": 7, "def_dr": 6, "sustain": 6, "debuff": 6},
        flags=("multi_part",), target_ttk=55.0),
    BossProfile(7, "Queen Bee", "Pre-HM", "Mid Pre-HM",
        (3400, 4760, 6666, 8499), (12, 16), (30, 54, 58, 78), (0.0, 0.0),
        {"burst": 7, "pierce": 4, "homing": 7, "mobility": 8, "def_dr": 6, "sustain": 7, "debuff": 8},
        target_ttk=55.0),
    BossProfile(8, "Skeletron", "Pre-HM", "Late Pre-HM",
        (5600, 11920, 11408, 14544), (16, 18), (32, 70, 70, 96), (0.0, 0.0),
        {"burst": 7, "pierce": 6, "homing": 8, "mobility": 8, "def_dr": 7, "sustain": 7, "debuff": 5},
        time_limit=540.0, limit_label="Şafak 1-Shot (540s)", target_ttk=62.0),
    BossProfile(9, "Deerclops", "Pre-HM", "Late Pre-HM",
        (7000, 11900, 14875, 18965), (10, 10), (28, 52, 62, 92), (0.0, 0.0),
        {"burst": 8, "pierce": 4, "homing": 7, "mobility": 7, "def_dr": 7, "sustain": 7, "debuff": 6},
        target_ttk=65.0),
    BossProfile(10, "Deviantt (2.0)", "Pre-HM", "Pre-WoF Gatekeeper",
        (6000, 12000, 25200, 40500), (10, 10), (64, 64, 64, 96), (0.0, 0.0),
        {"burst": 7, "pierce": 5, "homing": 8, "mobility": 9, "def_dr": 7, "sustain": 8, "debuff": 6},
        target_ttk=70.0),
    BossProfile(11, "Wall of Flesh", "Pre-HM", "Pre-HM Final",
        (8000, 11200, 22400, 31416), (12, 12), (45, 75, 120, 155), (0.0, 0.22),
        {"burst": 8, "pierce": 8, "homing": 6, "mobility": 8, "def_dr": 7, "sustain": 7, "debuff": 6},
        flags=("multi_part",), time_limit=170.5, limit_label="Harita Sonu (170.5s)", target_ttk=65.0),
    # --- HARDMODE (13) ---
    BossProfile(12, "Queen Slime", "HM", "Early HM",
        (18000, 28800, 38880, 49572), (26, 26), (60, 120, 120, 162), (0.0, 0.0),
        {"burst": 7, "pierce": 6, "homing": 7, "mobility": 8, "def_dr": 7, "sustain": 7, "debuff": 6},
        target_ttk=70.0, breakers=("minion_dr_shield",)),
    BossProfile(13, "Banished Baron", "HM", "Pre-Mech",
        (32000, 64000, 64000, 96000), (26, 26), (70, 140, 140, 180), (0.0, 0.0),
        {"burst": 7, "pierce": 4, "homing": 8, "mobility": 9, "def_dr": 5, "sustain": 7, "debuff": 7},
        flags=("oceanic_maul",), target_ttk=75.0, breakers=("oceanic_maul",)),
    BossProfile(14, "The Destroyer", "HM", "Mech #1",
        (80000, 120000, 120000, 153000), (28, 28), (65, 115, 125, 165), (0.0, 0.0),
        {"burst": 6, "pierce": 10, "homing": 5, "mobility": 7, "def_dr": 8, "sustain": 7, "debuff": 6},
        flags=("multi_part",), time_limit=540.0, limit_label="Şafak Despawn (540s)", target_ttk=72.0),
    BossProfile(15, "Skeletron Prime", "HM", "Mech #2",
        (28000, 42000, 58800, 74970), (24, 28), (47, 80, 110, 150), (0.0, 0.0),
        {"burst": 8, "pierce": 6, "homing": 7, "mobility": 8, "def_dr": 8, "sustain": 7, "debuff": 7},
        flags=("disable_dodge",), time_limit=540.0, limit_label="Şafak 1-Shot (540s)", target_ttk=72.0, breakers=("defenseless",)),
    BossProfile(16, "The Twins", "HM", "Mech #3",
        (43000, 64500, 70500, 89887), (18, 22), (50, 88, 118, 158), (0.0, 0.10),
        {"burst": 8, "pierce": 5, "homing": 8, "mobility": 9, "def_dr": 7, "sustain": 7, "debuff": 7},
        time_limit=540.0, limit_label="Şafak Despawn (540s)", target_ttk=72.0),
    BossProfile(17, "Lifelight", "HM", "Post-3-Mech",
        (55000, 110000, 110000, 165000), (28, 28), (70, 140, 140, 189), (0.0, 0.22),
        {"burst": 7, "pierce": 5, "homing": 8, "mobility": 9, "def_dr": 7, "sustain": 8, "debuff": 6},
        target_ttk=78.0),
    BossProfile(18, "Plantera", "HM", "Mid-HM Gate",
        (30000, 42000, 71400, 91035), (24, 24), (60, 120, 120, 162), (0.0, 0.25),
        {"burst": 7, "pierce": 6, "homing": 7, "mobility": 8, "def_dr": 7, "sustain": 8, "debuff": 9},
        flags=("neurotoxin",), target_ttk=75.0, breakers=("neurotoxin",)),
    BossProfile(19, "Golem", "HM", "Post-Plantera",
        (60000, 90000, 160788, 204993), (24, 24), (75, 130, 145, 195), (0.0, 0.10),
        {"burst": 8, "pierce": 8, "homing": 6, "mobility": 7, "def_dr": 8, "sustain": 8, "debuff": 7},
        flags=("multi_part",), target_ttk=75.0),
    BossProfile(20, "Betsy", "HM", "Post-Golem (OOA T3)",
        (50000, 75000, 100000, 127500), (38, 38), (80, 120, 125, 175), (0.0, 0.0),
        {"burst": 8, "pierce": 6, "homing": 8, "mobility": 9, "def_dr": 7, "sustain": 7, "debuff": 7},
        time_limit=140.0, limit_label="Eternia Crystal HP (140s)", target_ttk=72.0, breakers=("crystal_gate",)),
    BossProfile(21, "Duke Fishron", "HM", "Late HM",
        (60000, 78000, 135000, 175000), (45, 45), (105, 155, 175, 245), (0.0, 0.0),
        {"burst": 8, "pierce": 4, "homing": 9, "mobility": 10, "def_dr": 6, "sustain": 7, "debuff": 8},
        flags=("oceanic_maul",), target_ttk=78.0, breakers=("oceanic_maul",)),
    BossProfile(22, "Empress of Light", "HM", "Late HM",
        (70000, 98000, 147000, 187425), (50, 50), (100, 140, 184, 248), (0.0, 0.0),
        {"burst": 8, "pierce": 4, "homing": 9, "mobility": 10, "def_dr": 6, "sustain": 7, "debuff": 6},
        time_limit=540.0, limit_label="Şafak 1-Shot (540s)", target_ttk=80.0),
    BossProfile(23, "Lunatic Cultist", "HM", "Pre-Pillars",
        (32000, 48000, 79999, 101999), (42, 42), (70, 120, 145, 195), (0.0, 0.0),
        {"burst": 8, "pierce": 5, "homing": 9, "mobility": 9, "def_dr": 7, "sustain": 7, "debuff": 6},
        target_ttk=72.0),
    BossProfile(24, "Moon Lord", "HM", "HM Final (Post-Cultist)",
        (145000, 217500, 367500, 468558), (50, 50), (80, 160, 195, 260), (0.0, 0.0),
        {"burst": 9, "pierce": 6, "homing": 8, "mobility": 9, "def_dr": 8, "sustain": 8, "debuff": 7},
        flags=("nullification_curse",), target_ttk=105.0, breakers=("moon_bite", "curse_of_the_moon")),
    # --- POST-MOON LORD (11) ---
    BossProfile(25, "Champion of Timber", "Post-ML", "Champion #1",
        (400000, 800000, 800000, 1200000), (50, 50), (125, 250, 250, 338), (0.0, 0.0),
        {"burst": 8, "pierce": 7, "homing": 8, "mobility": 9, "def_dr": 8, "sustain": 8, "debuff": 7},
        flags=("multi_part",), target_ttk=105.0),
    BossProfile(26, "Champion of Terra", "Post-ML", "Champion #2",
        (170000, 340000, 340000, 510000), (80, 80), (140, 280, 280, 378), (0.0, 0.0),
        {"burst": 8, "pierce": 9, "homing": 8, "mobility": 9, "def_dr": 8, "sustain": 8, "debuff": 7},
        flags=("multi_part",), target_ttk=95.0),
    BossProfile(27, "Champion of Earth", "Post-ML", "Champion #3",
        (380000, 760000, 760000, 1140000), (80, 80), (130, 260, 260, 351), (0.0, 0.0),
        {"burst": 8, "pierce": 8, "homing": 8, "mobility": 9, "def_dr": 8, "sustain": 8, "debuff": 7},
        target_ttk=105.0),
    BossProfile(28, "Champion of Nature", "Post-ML", "Champion #4",
        (900000, 1800000, 1800000, 2700000), (70, 70), (110, 220, 220, 297), (0.35, 0.35),
        {"burst": 8, "pierce": 9, "homing": 8, "mobility": 9, "def_dr": 8, "sustain": 8, "debuff": 8},
        flags=("multi_part",), target_ttk=125.0),
    BossProfile(29, "Champion of Life", "Post-ML", "Champion #5",
        (55000, 110000, 110000, 220000), (0, 0), (160, 320, 320, 432), (0.90, 0.90),
        {"burst": 9, "pierce": 5, "homing": 8, "mobility": 9, "def_dr": 8, "sustain": 9, "debuff": 7},
        flags=("dot_resist",), target_ttk=110.0),
    BossProfile(30, "Champion of Death", "Post-ML", "Champion #6",
        (330000, 660000, 660000, 990000), (60, 60), (130, 260, 260, 351), (0.0, 0.0),
        {"burst": 8, "pierce": 8, "homing": 9, "mobility": 9, "def_dr": 8, "sustain": 8, "debuff": 8},
        target_ttk=105.0, breakers=("orb_shield",)),
    BossProfile(31, "Champion of Spirit", "Post-ML", "Champion #7",
        (630000, 1260000, 1260000, 1890000), (60, 60), (125, 250, 250, 338), (0.20, 0.20),
        {"burst": 8, "pierce": 7, "homing": 8, "mobility": 9, "def_dr": 8, "sustain": 8, "debuff": 8},
        flags=("projectile_reflect",), target_ttk=115.0),
    BossProfile(32, "Champion of Will", "Post-ML", "Champion #8",
        (420000, 840000, 840000, 1260000), (80, 80), (120, 240, 240, 324), (0.0, 0.0),
        {"burst": 8, "pierce": 6, "homing": 9, "mobility": 10, "def_dr": 8, "sustain": 9, "debuff": 7},
        target_ttk=110.0),
    BossProfile(33, "Eridanus, Champion of Cosmos", "Post-ML", "Post-ML #9",
        (600000, 1200000, 1200000, 1800000), (70, 70), (150, 300, 300, 405), (0.10, 0.10),
        {"burst": 9, "pierce": 6, "homing": 9, "mobility": 10, "def_dr": 8, "sustain": 9, "debuff": 8},
        target_ttk=125.0),
    BossProfile(34, "Abominationn", "Post-ML", "Post-ML #10",
        (750000, 3000000, 3000000, 5400000), (80, 80), (260, 260, 260, 351), (0.0, 0.0),
        {"burst": 9, "pierce": 6, "homing": 9, "mobility": 10, "def_dr": 8, "sustain": 9, "debuff": 9},
        flags=("abominable_presence",), target_ttk=145.0, breakers=("abominable_presence",)),
    BossProfile(35, "Mutant", "Post-ML", "FINAL BOSS",
        (5100000, 9700000, 9700000, 14550000), (255, 255), (488, 488, 488, 659), (0.0, 0.0),
        {"burst": 10, "pierce": 6, "homing": 10, "mobility": 10, "def_dr": 7, "sustain": 9, "debuff": 10},
        flags=("mutant_presence", "disable_dodge"), target_ttk=185.0,
        breakers=("mutant_presence", "mutant_fang", "desperation_gate")),
]


# ---------------------------------------------------------------------------
# 5. Strict Difficulty-Aware Accessory Adaptation (5/5/5, 5/6/6, 5/6/7, 6/7/8)
# ---------------------------------------------------------------------------

CLASSIC_EXPERT_REPLACEMENTS: Dict[str, Tuple[str, int]] = {
    "Slimy Shield": ("Shackle", 1),
    "Agitating Lens": ("Shark Tooth Necklace", 4),
    "Accursed Ankh": ("Band of Regeneration", 4),
    "Darkened Heart": ("Worm Scarf", 5),
    "Gutted Heart": ("Brain of Confusion", 6),
    "The Queen's Stinger": ("Stinger Necklace", 7),
    "Necromantic Brew": ("Shield of Cthulhu", 8),
    "Sparkling Adoration": ("Avenger Emblem", 10),
    "Supreme Deathbringer Fairy": ("Obsidian Shield", 10),
    "Gelic Wings": ("Frozen Wings", 12),
    "Rusted Oxygen Tank": ("Amphibian Boots", 13),
    "Remote Control": ("Star Veil", 14),
    "Reinforced Plating": ("Charm of Myths", 15),
    "Fused Lens": ("Destroyer Emblem", 16),
    "Dubious Circuitry": ("Ankh Shield", 17),
    "Pure Heart": ("Star Veil", 13),
    "Bionomic Cluster": ("Ankh Shield", 17),
    "Magical Bulb": ("Charm of Myths", 18),
    "Lihzahrd Treasure Box": ("Celestial Shell", 19),
    "Betsy's Heart": ("Master Ninja Gear", 20),
    "Mutant Antibodies": ("Destroyer Emblem", 21),
    "Heart of the Master": ("Master Ninja Gear", 22),
    "Galactic Globe": ("Celestial Shell", 20),
    "Chalice of the Moon": ("Frozen Shield", 24),
    "Lump of Flesh": ("Warrior Emblem", 19),
    "Abominable Wand": ("Master Ninja Gear", 34),
    "Soul of the Master": ("Frozen Shield", 34),
}

PAD_POOL_NORMAL = [
    ("Shark Tooth Necklace", 1), ("Shackle", 1), ("Band of Regeneration", 1),
    ("Bezoar", 7), ("Obsidian Shield", 9), ("Worm Scarf", 6), ("Charm of Myths", 12),
    ("Star Veil", 12), ("Ankh Shield", 12), ("Avenger Emblem", 12), ("Destroyer Emblem", 19),
    ("Celestial Shell", 19), ("Master Ninja Gear", 19), ("Frozen Shield", 19), ("Hero Shield", 19),
    ("Recon Scope", 19), ("Fire Gauntlet", 19), ("Papyrus Scarab", 19),
]

PAD_POOL_FARGO = [
    ("Boreal Wood Enchantment", 1), ("Cactus Enchantment", 1), ("Copper Enchantment", 1),
    ("Tin Enchantment", 1), ("Tungsten Enchantment", 1), ("Silver Enchantment", 1),
    ("Fossil Enchantment", 7), ("Molten Enchantment", 7), ("Necro Enchantment", 9),
    ("Titanium Enchantment", 12), ("Palladium Enchantment", 12), ("Hallowed Enchantment", 15),
    ("Chlorophyte Enchantment", 17), ("Spectre Enchantment", 19), ("Beetle Enchantment", 20),
    ("Force of Timber", 26), ("Terra Force", 27), ("Force of Earth", 27),
    ("Force of Nature", 27), ("Force of Life", 27), ("Force of Death", 27),
    ("Force of Spirit", 27), ("Force of Will", 27), ("Force of Cosmos", 28),
    ("Berserker's Soul", 35), ("Colossus Soul", 35),
]


def _conflicts_mega(item: str, current: Sequence[str]) -> bool:
    for mega, children in MEGA_SOUL_CHILDREN.items():
        if mega in current and item in children:
            return True
        if item == mega and any(c in current for c in children):
            return True
    return False


def adapt_accessories_for_diff(
    base_accs: Sequence[str],
    boss_index: int,
    diff_key: str,
) -> List[str]:
    """
    Strictly enforce:
      1. Exact slot cap (classic 5/5/5, expert 5/6/6, eternity 5/6/7, masochist 6/7/8).
      2. Classic & Expert: ZERO Eternity-only items.
      3. Post-Cultist (boss_index >= 24) Eternity & Masochist: the extra Mutant's Pact slot
         MUST be a Fargo-only item (Enchantment / Force / Soul / Essence).
      4. Zero duplicate items, zero double wings, zero orphan Wizard Enchantment, zero Mega-Soul child dupes.
    """
    is_et = diff_key in ("eternity", "masochist")
    cap, has_pact = slot_cap_for(boss_index, diff_key)

    cleaned: List[str] = []
    has_wings = False

    for raw_item in base_accs:
        item = raw_item.strip()
        if not item:
            continue
        if not is_et and item in ETERNITY_ONLY_ITEMS:
            rep, min_o = CLASSIC_EXPERT_REPLACEMENTS.get(item, ("Worm Scarf", 6))
            if min_o <= boss_index:
                item = rep
            else:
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
        eligible = [name for name, min_o in pool if min_o <= boss_index]
        for name in reversed(eligible):
            if name in cleaned or _conflicts_mega(name, cleaned):
                continue
            if not is_et and name in ETERNITY_ONLY_ITEMS:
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
        "has_abom_wand": 0.0,
        "has_bionomic": 0.0,
        "has_eridanus": 0.0,
    }

    # 1. Armor stats
    arm_clean = armor_name.replace("`", "").strip()
    if arm_clean:
        # Match exact or strip parenthetical note
        arm_key = re.sub(r"\s*\([^)]*\)", "", arm_clean).strip()
        adata = ARMOR_DB.get(arm_key)
        if adata:
            for k in ("def", "dr", "dmg", "crit", "atk_spd", "minions", "regen", "dodge", "mobility", "graze"):
                if k in adata:
                    stats[k] += float(adata[k])
            if "hp" in adata:
                stats["hp_bonus"] += float(adata["hp"])
        if "Eridanus Armor" in arm_key:
            stats["has_eridanus"] = 1.0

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
        for k in ("def", "dr", "dmg", "crit", "atk_spd", "apen", "minions", "regen",
                  "lifesteal", "heal_mult", "overheal", "mobility", "dodge", "graze",
                  "iframe", "debuff_imm", "precision", "active_dash"):
            if k in adata:
                stats[k] += float(adata[k])  # type: ignore[arg-type]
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
        if "chalice of the moon" in alow or "soul of the master" in alow:
            stats["has_chalice"] = 1.0
        if "abominable wand" in alow:
            stats["has_abom_wand"] = 1.0
        if "bionomic cluster" in alow or "magical bulb" in alow or "soul of the master" in alow:
            stats["has_bionomic"] = 1.0

    # 3. Support weapon debuffs (Ichor -15 Def, Betsy's Curse -25 Def in 2.0 Eternity / -40 in Classic/Expert)
    sup_blob = " ".join(support_weapons).lower()
    if "golden shower" in sup_blob or "ichor" in sup_blob:
        stats["apen"] += 15.0
    if "betsy's wrath" in sup_blob:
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
      - Boss DR (incl. Champion of Life 90% DR + DoT bypass)
      - Graze multiplier (resets on hit; 0.5x radius in Mutant Presence)
      - Eridanus Armor 4-class cycle bonus & Nullification Curse gate
      - Free passive support minion/sentry DPS (with 2.0 SummonMulticlass scaling)
    """
    is_et = diff_key in ("eternity", "masochist")
    bstats = boss.get_stats(diff_key)
    boss_def = bstats["boss_def"]
    boss_dr = bstats["boss_dr"]

    total_dmg_bonus = eq["dmg"] + rf["dmg"]
    # Standard combat buffs: Rage/Wrath (Pre-Evil +5% in 2.0 Et, +10% otherwise)
    potion_dmg = 0.05 if (is_et and boss.index <= 6) else 0.10
    potion_crit = 0.05 if (is_et and boss.index <= 6) else 0.10
    total_dmg_bonus += potion_dmg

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

    # Eridanus Armor 4-class synergy
    eridanus_mult = 1.0
    if eq["has_eridanus"] > 0.0:
        eridanus_mult = 1.18 if classes_covered >= 4 else (1.02 if classes_covered >= 2 else 0.88)

    # Nullification Curse (Moon Lord Eternity)
    boss_gate = 1.0
    if is_et and "nullification_curse" in boss.flags:
        nc_map = {1: 0.45, 2: 0.72, 3: 0.88, 4: 1.00}
        boss_gate *= nc_map.get(min(4, classes_covered), 1.0)

    is_multi = "multi_part" in boss.flags
    boss_mob_w = boss.weights.get("mobility", 7)

    # Evaluate each primary weapon and pick the best active primary (or average rotation)
    weapon_dps_list: List[float] = []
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
        base_dmg = float(w["dmg"])  # type: ignore[arg-type]
        ammo_dmg = float(w.get("ammo", 0.0))  # type: ignore[arg-type]
        use_time = float(w["use"])  # type: ignore[arg-type]
        proj = float(w.get("proj", 1.0))  # type: ignore[arg-type]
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
        atk_spd_mult = 1.0 + eq["atk_spd"] + rf_spd + adam_bonus

        shots_per_sec = (60.0 / max(1.0, use_time)) * atk_spd_mult * et_spd

        # Crit calculation (Summon whips get modest crit; minions only crit with Kaleidoscope tag)
        if w_cls == "Summon":
            eff_crit = min(0.35, w_crit + (eq["crit"] + rf["crit"] + tin_bonus) * 0.20)
        else:
            eff_crit = min(1.0, w_crit + eq["crit"] + rf["crit"] + potion_crit + tin_bonus)

        raw_hit = (base_dmg + ammo_dmg) * (1.0 + total_dmg_bonus) * et_dmg
        eff_enemy_def = max(0.0, boss_def - (eq["apen"] + w_apen))
        net_hit = max(1.0, raw_hit - math.ceil(eff_enemy_def * 0.5))

        # Multi-part pierce bonus & boss mobility uptime
        pierce_factor = (1.0 + (pierce - 1.0) * 1.15) if is_multi else (1.0 + (pierce - 1.0) * 0.25)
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
                m_aps = (60.0 / float(best_m["use"])) * float(best_m.get("proj", 1.0))  # type: ignore[arg-type]
                # 2.0 MinionStack diminishing returns past 3 copies (softened)
                m_slots = eq["minions"] + 1.0  # +1 Summoning Potion
                eff_slots = m_slots if (not is_et or m_slots <= 3.0) else (3.0 + (m_slots - 3.0) * 0.78)
                whip_tag = 1.0 + (0.28 if wname in ("Kaleidoscope", "Dark Harvest") else 0.18)
                minion_army_dps = m_net * m_aps * eff_slots * whip_tag * 0.92

        wdps = net_hit * proj * shots_per_sec * (1.0 + eff_crit) * pierce_factor * uptime * class_tax + minion_army_dps

        # Champion of Spirit projectile reflection penalty
        if is_et and "projectile_reflect" in boss.flags and bool(w.get("reflect", False)):
            wdps *= 0.78
            any_reflect = True
        if bool(w.get("dot", False)):
            any_dot = True

        weapon_dps_list.append(wdps)
        avg_homing += homing
        avg_pierce += pierce

    if not weapon_dps_list:
        base_active_dps = 1.0
    else:
        # Primary weapon DPS (if rotation build with multiple primaries, take 65% best + 35% avg)
        best_w = max(weapon_dps_list)
        mean_w = sum(weapon_dps_list) / len(weapon_dps_list)
        base_active_dps = best_w if len(weapon_dps_list) == 1 else (0.65 * best_w + 0.35 * mean_w)
        avg_homing /= len(weapon_dps_list)
        avg_pierce /= len(weapon_dps_list)

    # Free passive support minion/sentry DPS for non-Summoner builds (with 2.0 SummonMulticlass penalty)
    passive_support_dps = 0.0
    if archetype != "Summon":
        for sname in support_weapons:
            sw = WEAPON_DB.get(sname)
            if not sw or sname in ("Golden Shower", "Betsy's Wrath", "Flask of Ichor"):
                continue
            s_dmg = float(sw["dmg"]) * (1.0 + total_dmg_bonus * 0.5) * (float(sw.get("et_dmg", 1.0)) if is_et else 1.0)  # type: ignore[arg-type]
            s_net = max(1.0, s_dmg - math.ceil(max(0.0, boss_def - eq["apen"]) * 0.5))
            s_aps = (60.0 / float(sw["use"])) * float(sw.get("proj", 1.0))  # type: ignore[arg-type]
            multiclass_tax = 0.65 if is_et else 0.85  # 2.0 SummonMulticlass scaling
            passive_support_dps += s_net * s_aps * multiclass_tax * 0.55

    # Boss DR + Champion of Life 90% DR / DoT bypass
    if boss.index == 29 and is_et:
        direct_dps = (base_active_dps + passive_support_dps) * graze_mult * eridanus_mult * (1.0 - boss_dr)
        # Non-immune DoT bypasses 90% DR; Daybroken/Celled immune!
        dot_bypass = base_active_dps * (0.08 if any_dot else 0.16)
        total_dps = direct_dps + dot_bypass
    else:
        total_dps = (base_active_dps + passive_support_dps) * graze_mult * eridanus_mult * boss_gate * (1.0 - boss_dr)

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

    # --- Layer 2: Real Defense, 2.0 DR Diminishing Returns, Sustain & EHP ---
    # Verified 2.0 combat buffs: Pre-HM Ironskin is +4 Def in Eternity (+8 in Vanilla/HM+)
    ironskin_def = 4.0 if (is_et and boss.stage == "Pre-HM") else 8.0
    buff_def = ironskin_def + 5.0 + 2.0  # Ironskin + Bast Statue + Well Fed
    buff_dr = 0.10  # Endurance Potion

    eff_hp = float(build.hp_base) + eq["hp_bonus"] + (100.0 if boss.stage != "Pre-HM" else 0.0)
    # Cap Pre-HM Lifeforce/Life Crystals realistically (400 Pre-HM, 500 HM, 600 Post-ML w/ Lifeforce)
    if boss.stage == "Pre-HM":
        eff_hp = min(450.0, float(build.hp_base) + eq["hp_bonus"])
    else:
        eff_hp = float(build.hp_base) + eq["hp_bonus"]

    eff_def = eq["def"] + rf["def"] + buff_def
    raw_dr = eq["dr"] + rf["dr"] + buff_dr
    eff_dodge = eq["dodge"]
    has_cross = eq["iframe"] > 0.0
    m_regen, m_potion, m_lifesteal = 1.0, 1.0, 1.0
    bypass_dot = 0.0

    # Verified 2.0 Eternity/Masochist boss debuffs (data/v3-audit-items-rules.md!)
    breakers = set(boss.breakers) if is_et else set()
    if is_et:
        if "disable_dodge" in boss.flags:
            eff_dodge = 0.0
        if "nullification_curse" in boss.flags:
            eff_dodge *= 0.25
        if "defenseless" in breakers and eq["debuff_imm"] < 0.35:
            eff_def = max(0.0, eff_def - 20.0)
        if "oceanic_maul" in breakers:
            eff_def = max(0.0, eff_def - 20.0)
            eff_hp *= 0.88
        if "curse_of_the_moon" in breakers and eq["has_chalice"] == 0.0:
            eff_def = max(0.0, eff_def - 10.0)
            bypass_dot += 10.0
        if "neurotoxin" in breakers:
            bypass_dot += 14.0 if eq["has_bionomic"] > 0.0 else 65.0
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
    realistic_hit_rate = min(0.85, max(0.05, base_hit_rate))

    # Mutant Fang (on-hit debuff in 2.0 UpdatesPlayer.cs: -10 Def, -30% DR if hit!)
    if is_et and "mutant_fang" in breakers:
        fang_uptime = min(0.55, realistic_hit_rate * 1.1)
        eff_def = max(0.0, eff_def - 10.0 * fang_uptime)
        eff_dr = effective_dr(max(0.0, raw_dr - 0.30 * fang_uptime), is_et)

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
    hits_to_die = round(((eff_hp + eq["overheal"] * 0.5) / dmg_taken) / max(0.55, 1.0 - eff_dodge), 2)
    net_drain = incoming_dps - net_sustain_hps
    ttd_sec = 999.0 if net_drain <= 0.1 else round(min(999.0, (eff_hp + revive_ehp) / net_drain), 1)

    # --- Layer 3: Real Dynamic Weapon DPS & TTK ---
    dps_info = calc_weapon_dps(
        primary_weps, support_weps, eq, rf, boss, diff_key,
        realistic_hit_rate, build.classes_covered, build.archetype,
    )
    effective_dps = dps_info["effective_dps"]
    boss_hp = bstats["hp"]
    ttk_sec = round(boss_hp / max(1.0, effective_dps), 1)

    # --- Layer 1: Hard Gates ---
    time_limit = boss.time_limit
    hard_fail = False
    hard_fail_reason = ""
    if time_limit is not None and ttk_sec >= time_limit:
        hard_fail = True
        hard_fail_reason = f"Süre Aşımı ({ttk_sec:.0f}s >= {time_limit:.0f}s — {boss.limit_label})"
    elif is_et and "desperation_gate" in breakers and ttd_sec < 20.0 and eq["has_abom_wand"] == 0.0:
        hard_fail = True
        hard_fail_reason = "Mutant Desperation 1-HP Fazı Hayatta Kalma Yetersiz"

    # --- Layer 2.3: Immortality Regime ---
    facetank_breakers_active = any(
        b in breakers for b in ("defenseless", "oceanic_maul", "neurotoxin", "abominable_presence", "mutant_presence", "mutant_fang", "crystal_gate", "desperation_gate")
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
    if is_et and "nullification_curse" in boss.flags:
        tactical_note = "Full 4-Class Rotation" if build.classes_covered >= 4 else f"Nullification Curse ({build.classes_covered} sınıf)"
    elif is_et and boss.index == 29:
        tactical_note = "90% DR (DoT Bağışıklığı)" if dps_info["any_dot"] > 0 else "90% DR Direkt Burst"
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
        "axes": axes,
        "note": tactical_note,
    }


# Backward-compatible alias
evaluate_v2 = evaluate_v3


def score_build(
    build: CandidateBuild,
    boss: BossProfile,
    diff_key: str,
    equipped_accessories: Optional[Sequence[str]] = None,
    override_weapons: Optional[str] = None,
    override_armor: Optional[str] = None,
) -> Dict[str, object]:
    """
    Auto-Reforge Grid Search across 2.0 Reforges (Warding, Armored, Menacing, Lucky, Violent,
    Warding/Menacing, Lucky/Menacing). Picks the mathematically optimal reforge per boss/diff.
    """
    is_et = diff_key in ("eternity", "masochist")
    if build.archetype == "Summon":
        pool = ("Warding", "Armored", "Menacing", "Violent", "Warding/Menacing") if is_et else ("Warding", "Menacing", "Warding/Menacing")
    else:
        pool = AUTO_REFORGE_POOL if is_et else ("Warding", "Menacing", "Lucky", "Warding/Menacing", "Lucky/Menacing")

    best: Optional[Dict[str, object]] = None
    worst_score = 100.0
    for rf in pool:
        res = evaluate_v3(
            build, boss, diff_key, rf,
            equipped_accessories=equipped_accessories,
            override_weapons=override_weapons,
            override_armor=override_armor,
        )
        sc = float(res["score"])
        if sc < worst_score:
            worst_score = sc
        if best is None or sc > float(best["score"]):
            best = res

    assert best is not None
    best["reforge_delta"] = round(float(best["score"]) - worst_score, 1)
    return best


# ---------------------------------------------------------------------------
# 8. Verified 2.0 5-Class Candidates for All 35 Bosses (175 Builds Total)
# ---------------------------------------------------------------------------

CLASS_KEY_MAP = {
    "Melee": "melee",
    "Ranged": "ranged",
    "Magic": "magic",
    "Summon": "summoner",
    "Multiclass": "mixed",
}


def build_five_class_candidates(boss: BossProfile) -> List[CandidateBuild]:
    """
    Return 5 verified 2.0 progression-gated CandidateBuilds (melee, ranged, magic, summoner, mixed)
    for the given boss. Updated for 2.0 nerfs/buffs (Zenith Pre-Abom nerf -> Solar Eruption/Daybreak/Star Wrath,
    Demon Scythe/Snowman/Super Star unnerfed, Pre-Cultist HM Eternity <= 6 slots, Post-Cultist Mutant's Pact 7/8).
    """
    o = boss.index
    hp = 200 if o <= 2 else (400 if o <= 11 else 500)

    if o <= 3:
        boots = "`Hermes Boots`"
        wings = "`Cloud in a Bottle`"
        acc_def = "`Slimy Shield`" if o >= 3 else "`Shackle`"
        specs = [
            ("melee", "Melee", "Blade of Grass + Platinum Melee", "`Blade of Grass`", "`Platinum Armor`",
             f"{boots}, {wings}, `Tungsten Enchantment`, `Jungle Enchantment`, {acc_def}", "`Abigail's Flower`"),
            ("ranged", "Ranged", "Platinum/Gold Bow + Jester's Ranger", "`Platinum/Gold Bow` (`Jester's Arrows`)", "`Platinum Armor`",
             f"{boots}, {wings}, `Boreal Wood Enchantment`, `Jungle Enchantment`, {acc_def}", "`Abigail's Flower`"),
            ("magic", "Magic", "Demon Scythe / Diamond Staff Mage", "`Demon Scythe`" if o >= 3 else "`Diamond Staff`", "`Jungle Armor`",
             f"{boots}, {wings}, `Copper Enchantment`, `Jungle Enchantment`, {acc_def}", "`Abigail's Flower`"),
            ("summoner", "Summon", "Snapthorn + Flinx/Abigail Summoner", "`Snapthorn`", "`Gladiator Armor`",
             f"{boots}, {wings}, `Cactus Enchantment`, `Jungle Enchantment`, {acc_def}", "`Flinx Staff`"),
            ("mixed", "Multiclass", "Boomstick + Snapthorn Hibrit", "`Boomstick` (`Silver Bullets`)", "`Platinum Armor`",
             f"{boots}, {wings}, `Cactus Enchantment`, `Jungle Enchantment`, {acc_def}", "`Snapthorn`, `Flinx Staff`"),
        ]
    elif o <= 6:
        boots = "`Spectre Boots`"
        dash = "`Shield of Cthulhu`"
        acc_def = "`Worm Scarf`" if o == 6 else "`Slimy Shield`"
        specs = [
            ("melee", "Melee", "Blade of Grass / Rotted Fork Melee", "`The Rotted Fork`" if o >= 5 else "`Blade of Grass`", "`Platinum Armor`",
             f"{dash}, {boots}, `Cloud in a Bottle`, `Tungsten Enchantment`, {acc_def}", "`Vampire Frog Staff`"),
            ("ranged", "Ranged", "Demon/Tendon Bow Piercer Ranger", "`Demon/Tendon Bow` (`Jester's Arrows`)", "`Platinum Armor`",
             f"{dash}, {boots}, `Cloud in a Bottle`, `Shark Tooth Necklace`, {acc_def}", "`Vampire Frog Staff`"),
            ("magic", "Magic", "Demon Scythe (2.0 Unnerfed!) Mage", "`Demon Scythe`", "`Jungle Armor`",
             f"{dash}, {boots}, `Cloud in a Bottle`, `Tin Enchantment`, {acc_def}", "`Vampire Frog Staff`"),
            ("summoner", "Summon", "Snapthorn + Vampire Frog Summoner", "`Snapthorn`", "`Obsidian Armor`",
             f"{dash}, {boots}, `Cloud in a Bottle`, `Cactus Enchantment`, {acc_def}", "`Vampire Frog Staff`"),
            ("mixed", "Multiclass", "Demon Scythe + Snapthorn Hibrit", "`Demon Scythe`", "`Crimson Armor`" if o >= 6 else "`Jungle Armor`",
             f"{dash}, {boots}, `Cloud in a Bottle`, `Tin Enchantment`, {acc_def}", "`Snapthorn`, `Vampire Frog Staff`"),
        ]
    elif o <= 8:
        boots = "`Lightning Boots`"
        dash = "`The Queen's Stinger`" if o == 8 else "`Shield of Cthulhu`"
        specs = [
            ("melee", "Melee", "Volcano + Molten Melee", "`Volcano`", "`Molten Armor`",
             f"{dash}, {boots}, `Worm Scarf`, `Molten Enchantment`, `Fossil Enchantment`", "`Imp Staff`"),
            ("ranged", "Ranged", "The Bee's Knees Ranger", "`The Bee's Knees` (`Wooden Arrows`)", "`Crimson Armor`",
             f"{dash}, {boots}, `Worm Scarf`, `Bee Enchantment`", "`Imp Staff`") if o == 8 else
            ("ranged", "Ranged", "Demon/Tendon Bow + Fossil Ranger", "`Demon/Tendon Bow` (`Frostburn Arrows`)", "`Crimson Armor`",
             f"{dash}, {boots}, `Worm Scarf`, `Bezoar`, `Fossil Enchantment`", "`Imp Staff`"),
            ("magic", "Magic", "Demon Scythe + Jungle Mage", "`Demon Scythe`", "`Jungle Armor`",
             f"{dash}, {boots}, `Worm Scarf`, `Tin Enchantment`, `Fossil Enchantment`", "`Imp Staff`"),
            ("summoner", "Summon", "Snapthorn + Imp/Hornet Summoner", "`Snapthorn`", "`Obsidian Armor`",
             f"{dash}, {boots}, `Worm Scarf`, `Crimson Enchantment`, `Fossil Enchantment`", "`Imp Staff`"),
            ("mixed", "Multiclass", "The Bee's Knees + Imp Hibrit" if o == 8 else "Demon Scythe + Imp Hibrit",
             "`The Bee's Knees` (`Wooden Arrows`)" if o == 8 else "`Demon Scythe`", "`Molten Armor`",
             f"{dash}, {boots}, `Worm Scarf`, `Bezoar`, `Fossil Enchantment`", "`Imp Staff`, `Snapthorn`"),
        ]
        # Fix 5-acc string for o == 8 ranged
        if o == 8:
            specs[1] = ("ranged", "Ranged", "The Bee's Knees + Hive Pack Ranger", "`The Bee's Knees` (`Wooden Arrows`)", "`Crimson Armor`",
                        f"{dash}, {boots}, `Worm Scarf`, `Bee Enchantment`, `Fossil Enchantment`", "`Imp Staff`")
    elif o <= 10:
        boots = "`Terraspark Boots`"
        dash = "`Necromantic Brew`"
        specs = [
            ("melee", "Melee", "Night's Edge + Molten Melee", "`Night's Edge`", "`Molten Armor`",
             f"{dash}, {boots}, `Worm Scarf`, `Molten Enchantment`, `Fossil Enchantment`", "`Imp Staff`, `Houndius Shootius`"),
            ("ranged", "Ranged", "Hellwing Bow + Necro Ranger", "`Hellwing Bow` (`Wooden Arrows`)", "`Necro Armor`",
             f"{dash}, {boots}, `Worm Scarf`, `Bee Enchantment`, `Fossil Enchantment`", "`Imp Staff`"),
            ("magic", "Magic", "Demon Scythe (2.0) + Jungle Mage", "`Demon Scythe`", "`Jungle Armor`",
             f"{dash}, {boots}, `Worm Scarf`, `Tin Enchantment`, `Fossil Enchantment`", "`Imp Staff`"),
            ("summoner", "Summon", "Spinal Tap + Obsidian Summoner", "`Spinal Tap`", "`Obsidian Armor`",
             f"{dash}, {boots}, `Worm Scarf`, `Necro Enchantment`, `Fossil Enchantment`", "`Imp Staff`"),
            ("mixed", "Multiclass", "Night's Edge + Spinal Tap Hibrit", "`Night's Edge`", "`Molten Armor`",
             f"{dash}, {boots}, `Worm Scarf`, `Crimson Enchantment`, `Fossil Enchantment`", "`Spinal Tap`, `Imp Staff`"),
        ]
    elif o == 11:
        # Wall of Flesh (Post-Deviantt: Nekomi Armor + Sparkling Adoration + Zephyr Boots!)
        specs = [
            ("melee", "Melee", "Night's Edge + Molten Melee", "`Night's Edge`", "`Molten Armor`",
             "`Zephyr Boots`, `Supreme Deathbringer Fairy`, `Molten Enchantment`, `Worm Scarf`, `Fossil Enchantment`", "`Imp Staff`"),
            ("ranged", "Ranged", "Hellwing Bow + Necro Ranger", "`Hellwing Bow` (`Wooden Arrows`)", "`Necro Armor`",
             "`Zephyr Boots`, `Supreme Deathbringer Fairy`, `Bee Enchantment`, `Worm Scarf`, `Fossil Enchantment`", "`Imp Staff`"),
            ("magic", "Magic", "Demon Scythe + Nekomi Graze Mage", "`Demon Scythe`", "`Nekomi Armor`",
             "`Zephyr Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Worm Scarf`, `Fossil Enchantment`", "`Imp Staff`"),
            ("summoner", "Summon", "Spinal Tap + Obsidian Summoner", "`Spinal Tap`", "`Obsidian Armor`",
             "`Zephyr Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Necro Enchantment`, `Fossil Enchantment`", "`Imp Staff`"),
            ("mixed", "Multiclass", "Nekomi Graze + Hellwing Multiclass", "`Hellwing Bow` (`Wooden Arrows`)", "`Nekomi Armor`",
             "`Zephyr Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Worm Scarf`, `Fossil Enchantment`", "`Spinal Tap`, `Imp Staff`"),
        ]
    elif o <= 14:
        # Early HM: Queen Slime (12), Banished Baron (13), Destroyer (14) — Pre-Cultist MAX 6 Eternity slots!
        wings = "`Gelic Wings`" if o >= 13 else "`Frozen Wings`"
        ranged_w = "`Daedalus Stormbow` (`Holy Arrows`)" if o == 14 else "`Dart Rifle/Pistol` (`Ichor/Crystal Darts`)"
        specs = [
            ("melee", "Melee", "Shadowflame / Drippler + Titanium Melee", "`Drippler Crippler`" if o == 14 else "`Shadowflame Knife`", "`Titanium Armor`",
             f"{wings}, `Zephyr Boots`, `Wizard Enchantment`, `Titanium Enchantment`, `Warrior Emblem`, `Worm Scarf`", "`Golden Shower`, `Sanguine Staff`"),
            ("ranged", "Ranged", "Wizard+Adamantite Dart/Stormbow Ranger", ranged_w, "`Adamantite Armor`",
             f"{wings}, `Zephyr Boots`, `Wizard Enchantment`, `Adamantite Enchantment`, `Ranger Emblem`, `Worm Scarf`", "`Golden Shower`, `Sanguine Staff`"),
            ("magic", "Magic", "Wizard+Forbidden Sky Fracture Mage", "`Meteor Staff`" if o == 14 else "`Sky Fracture`", "`Forbidden Armor`",
             f"{wings}, `Zephyr Boots`, `Wizard Enchantment`, `Forbidden Enchantment`, `Sorcerer Emblem`, `Mana Cloak`", "`Golden Shower`, `Nimbus Rod`"),
            ("summoner", "Summon", "Cool Whip + Sanguine Summoner", "`Cool Whip`", "`Spider Armor`",
             f"{wings}, `Zephyr Boots`, `Wizard Enchantment`, `Palladium Enchantment`, `Sparkling Adoration`, `Worm Scarf`", "`Sanguine Staff`, `Golden Shower`"),
            ("mixed", "Multiclass", "Wizard+Adamantite Dart + Sanguine Hibrit", "`Dart Rifle/Pistol` (`Ichor/Crystal Darts`)", "`Titanium Armor`",
             f"{wings}, `Zephyr Boots`, `Sparkling Adoration`, `Wizard Enchantment`, `Adamantite Enchantment`, `Supreme Deathbringer Fairy`", "`Sanguine Staff`, `Golden Shower`"),
        ]
    elif o <= 16:
        # Skeletron Prime (15), The Twins (16) — Super Star Shooter UNNERFED in 2.0!
        arm_def = "`Hallowed Armor`" if o == 16 else "`Titanium Armor`"
        extra_acc = "`Reinforced Plating`" if o == 16 else "`Remote Control`"
        specs = [
            ("melee", "Melee", "Shadowflame + Titanium/Hallowed Melee", "`Shadowflame Knife`", arm_def,
             f"`Gelic Wings`, `Zephyr Boots`, `Wizard Enchantment`, `Titanium Enchantment`, `Barbarian's Essence`, {extra_acc}", "`Golden Shower`, `Sanguine Staff`"),
            ("ranged", "Ranged", "Super Star Shooter (2.0) / Megashark Ranger", "`Super Star Shooter`" if o == 15 else "`Megashark` (`Ichor Bullets`)", arm_def,
             f"`Gelic Wings`, `Zephyr Boots`, `Wizard Enchantment`, `Adamantite Enchantment`, `Sharpshooter's Essence`, {extra_acc}", "`Golden Shower`, `Sanguine Staff`"),
            ("magic", "Magic", "Refractor / Sky Fracture Mage", "`Refractor Blaster`" if o == 16 else "`Sky Fracture`", arm_def,
             f"`Gelic Wings`, `Zephyr Boots`, `Wizard Enchantment`, `Forbidden Enchantment`, `Apprentice's Essence`, {extra_acc}", "`Golden Shower`, `Nimbus Rod`"),
            ("summoner", "Summon", "Durendal + Sanguine Summoner", "`Durendal`", "`Hallowed Armor`",
             f"`Gelic Wings`, `Zephyr Boots`, `Occultist's Essence`, `Wizard Enchantment`, `Palladium Enchantment`, {extra_acc}", "`Sanguine Staff`, `Golden Shower`"),
            ("mixed", "Multiclass", "Hallowed Megashark + Sanguine Hibrit", "`Megashark` (`Ichor Bullets`)", arm_def,
             f"`Gelic Wings`, `Zephyr Boots`, `Wizard Enchantment`, `Adamantite Enchantment`, `Sparkling Adoration`, {extra_acc}", "`Sanguine Staff`, `Golden Shower`"),
        ]
    elif o <= 18:
        # Lifelight (17), Plantera (18)
        specs = [
            ("melee", "Melee", "True Night's Edge + Hallowed Melee", "`True Night's Edge`", "`Hallowed Armor`",
             "`Butterfly Wings`, `Aeolus Boots`, `Dubious Circuitry`, `Wizard Enchantment`, `Titanium Enchantment`, `Barbarian's Essence`", "`Golden Shower`, `Sanguine Staff`"),
            ("ranged", "Ranged", "Chlorophyte Megashark Ranger", "`Megashark` (`Chlorophyte Bullets`)", "`Hallowed Armor`",
             "`Butterfly Wings`, `Aeolus Boots`, `Dubious Circuitry`, `Wizard Enchantment`, `Adamantite Enchantment`, `Bionomic Cluster`", "`Golden Shower`, `Sanguine Staff`"),
            ("magic", "Magic", "Refractor Blaster + Wizard Mage", "`Refractor Blaster`", "`Hallowed Armor`",
             "`Butterfly Wings`, `Aeolus Boots`, `Dubious Circuitry`, `Wizard Enchantment`, `Tin Enchantment`, `Apprentice's Essence`", "`Golden Shower`, `Nimbus Rod`"),
            ("summoner", "Summon", "Durendal + Sanguine Summoner", "`Durendal`", "`Hallowed Armor`",
             "`Butterfly Wings`, `Aeolus Boots`, `Dubious Circuitry`, `Bionomic Cluster`, `Pure Heart`, `Occultist's Essence`", "`Sanguine Staff`, `Golden Shower`"),
            ("mixed", "Multiclass", "Hallowed Megashark + Sanguine Hibrit", "`Megashark` (`Chlorophyte Bullets`)", "`Hallowed Armor`",
             "`Butterfly Wings`, `Aeolus Boots`, `Dubious Circuitry`, `Bionomic Cluster`, `Wizard Enchantment`, `Tin Enchantment`", "`Sanguine Staff`, `Golden Shower`"),
        ]
    elif o == 19:
        # Golem (Post-Plantera: Terra Blade + Snowman Cannon UNNERFED in 2.0!)
        specs = [
            ("melee", "Melee", "Terra Blade + Wizard+Spectre Melee", "`Terra Blade`", "`Chlorophyte Mask + Turtle Scale Mail + Chlorophyte Greaves`",
             "`Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment`, `Spectre Enchantment`, `Lump of Flesh`", "`Golden Shower`, `Raven Staff`"),
            ("ranged", "Ranged", "Snowman Cannon (2.0 Unnerfed!) Ranger", "`Snowman Cannon` (`Rocket III`)", "`Shroomite Armor`",
             "`Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment`, `Shroomite Enchantment`, `Sharpshooter's Essence`", "`Golden Shower`, `Raven Staff`"),
            ("magic", "Magic", "Razorpine + Spectre Mage", "`Razorpine`", "`Spectre Armor`",
             "`Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment`, `Spectre Enchantment`, `Apprentice's Essence`", "`Golden Shower`, `Nimbus Rod`"),
            ("summoner", "Summon", "Dark Harvest + Raven Summoner", "`Dark Harvest`", "`Spooky Armor`",
             "`Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment`, `Spooky Enchantment`, `Occultist's Essence`", "`Raven Staff`, `Golden Shower`"),
            ("mixed", "Multiclass", "Terra Blade + Raven + Spectre Hibrit", "`Terra Blade`", "`Hallowed Armor`",
             "`Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment`, `Spectre Enchantment`, `Lump of Flesh`", "`Raven Staff`, `Golden Shower`"),
        ]
    elif o == 20:
        # Betsy (Post-Golem)
        specs = [
            ("melee", "Melee", "Valhalla Mix + Terra Blade Melee", "`Terra Blade`", "`Chlorophyte Mask + Valhalla Knight's Breastplate + Shinobi Infiltrator's Pants`",
             "`Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment`, `Beetle Enchantment`, `Lump of Flesh`", "`Golden Shower`, `Xeno Staff`"),
            ("ranged", "Ranged", "Snowman Cannon (2.0) + Shroomite Ranger", "`Snowman Cannon` (`Rocket III`)", "`Shroomite Helmet + Red Riding Dress + Red Riding Leggings`",
             "`Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment`, `Beetle Enchantment`, `Sharpshooter's Essence`", "`Golden Shower`, `Xeno Staff`"),
            ("magic", "Magic", "Laser Machinegun / Razorpine Mage", "`Razorpine`", "`Spectre Armor`",
             "`Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment`, `Spectre Enchantment`, `Apprentice's Essence`", "`Golden Shower`, `Nimbus Rod`"),
            ("summoner", "Summon", "Dark Harvest + Raven/Xeno Summoner", "`Dark Harvest`", "`Spooky Armor`",
             "`Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment`, `Spooky Enchantment`, `Occultist's Essence`", "`Raven Staff`, `Golden Shower`"),
            ("mixed", "Multiclass", "Terra Blade + Raven + Beetle Hibrit", "`Terra Blade`", "`Beetle Armor`",
             "`Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment`, `Beetle Enchantment`, `Pure Heart`", "`Raven Staff`, `Golden Shower`"),
        ]
    elif o <= 22:
        # Duke Fishron (21), Empress of Light (22) — Post-Betsy (Betsy's Heart + Betsy's Wrath!)
        specs = [
            ("melee", "Melee", "Beetle + Terra Blade Melee", "`Terra Blade`", "`Beetle Armor`",
             "`Betsy's Wings`, `Betsy's Heart`, `Aeolus Boots`, `Wizard Enchantment`, `Beetle Enchantment`, `Dubious Circuitry`", "`Betsy's Wrath`, `Raven Staff`"),
            ("ranged", "Ranged", "Tsunami / Snowman Cannon Ranger", "`Tsunami` (`Venom Arrows`)" if o == 22 else "`Snowman Cannon` (`Rocket III`)", "`Shroomite Armor`",
             "`Betsy's Wings`, `Betsy's Heart`, `Aeolus Boots`, `Wizard Enchantment`, `Spectre Enchantment`, `Dubious Circuitry`", "`Betsy's Wrath`, `Raven Staff`"),
            ("magic", "Magic", "Razorblade Typhoon / Razorpine Mage", "`Razorblade Typhoon`" if o == 22 else "`Razorpine`", "`Spectre Armor`",
             "`Betsy's Wings`, `Betsy's Heart`, `Sparkling Adoration`, `Wizard Enchantment`, `Spectre Enchantment`, `Dubious Circuitry`", "`Betsy's Wrath`, `Nimbus Rod`"),
            ("summoner", "Summon", "Dark Harvest + Raven Summoner", "`Dark Harvest`", "`Spooky Armor`",
             "`Betsy's Wings`, `Betsy's Heart`, `Aeolus Boots`, `Wizard Enchantment`, `Spooky Enchantment`, `Dubious Circuitry`", "`Raven Staff`, `Betsy's Wrath`"),
            ("mixed", "Multiclass", "Gaia Typhoon / Snowman Graze Hibrit", "`Razorblade Typhoon`" if o == 22 else "`Snowman Cannon` (`Rocket III`)", "`Gaia Armor`" if o == 22 else "`Beetle Armor`",
             "`Betsy's Wings`, `Betsy's Heart`, `Sparkling Adoration`, `Wizard Enchantment`, `Spectre Enchantment`, `Dubious Circuitry`", "`Raven Staff`, `Betsy's Wrath`"),
        ]
    elif o == 23:
        # Lunatic Cultist (Post-EoL: Empress Wings, Soaring Insignia, Heart of the Master, Terraprisma!)
        specs = [
            ("melee", "Melee", "Beetle + Terra Blade Melee", "`Terra Blade`", "`Beetle Armor`",
             "`Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Wizard Enchantment`, `Beetle Enchantment`, `Dubious Circuitry`", "`Betsy's Wrath`, `Terraprisma`"),
            ("ranged", "Ranged", "Tsunami + Shroomite Ranger", "`Tsunami` (`Holy Arrows`)", "`Shroomite Armor`",
             "`Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Wizard Enchantment`, `Spectre Enchantment`, `Sharpshooter's Essence`", "`Betsy's Wrath`, `Terraprisma`"),
            ("magic", "Magic", "Razorblade Typhoon + Spectre Mage", "`Razorblade Typhoon`", "`Spectre Armor`",
             "`Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Wizard Enchantment`, `Tin Enchantment`, `Apprentice's Essence`", "`Betsy's Wrath`, `Terraprisma`"),
            ("summoner", "Summon", "Kaleidoscope + Terraprisma Summoner", "`Kaleidoscope`", "`Spooky Armor`",
             "`Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Wizard Enchantment`, `Spooky Enchantment`, `Occultist's Essence`", "`Terraprisma`, `Betsy's Wrath`"),
            ("mixed", "Multiclass", "Gaia Terraprisma + Tsunami Multiclass", "`Tsunami` (`Holy Arrows`)", "`Gaia Armor`",
             "`Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Wizard Enchantment`, `Spectre Enchantment`, `Dubious Circuitry`", "`Terraprisma`, `Kaleidoscope`, `Betsy's Wrath`"),
        ]
    elif o == 24:
        # Moon Lord (Post-Cultist: Mutant's Pact ACTIVE -> 7 Eternity / 8 Masochist slots, last Fargo-only!)
        # Solar Eruption (+25% 2.0 buff!) & Vortex Beater (unnerfed!) compete with nerfed Phantasm/Nebula!
        specs = [
            ("melee", "Melee", "Beetle + Solar Eruption (2.0 +25%) Melee", "`Solar Eruption`", "`Beetle Armor`",
             "`Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Galactic Globe`, `Wizard Enchantment`, `Beetle Enchantment`, `Spectre Enchantment`", "`Betsy's Wrath`, `Terraprisma`"),
            ("ranged", "Ranged", "Shroomite + Vortex Beater Ranger", "`Vortex Beater` (`Chlorophyte Bullets`)", "`Shroomite Armor`",
             "`Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Galactic Globe`, `Recon Scope`, `Sharpshooter's Essence`, `Spectre Enchantment`", "`Betsy's Wrath`, `Terraprisma`"),
            ("magic", "Magic", "Spectre + Razorblade Typhoon Mage", "`Razorblade Typhoon`", "`Spectre Armor`",
             "`Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Galactic Globe`, `Wizard Enchantment`, `Spectre Enchantment`, `Apprentice's Essence`", "`Betsy's Wrath`, `Terraprisma`"),
            ("summoner", "Summon", "Spooky + Kaleidoscope + Terraprisma Summoner", "`Kaleidoscope`", "`Spooky Armor`",
             "`Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Galactic Globe`, `Wizard Enchantment`, `Spooky Enchantment`, `Occultist's Essence`", "`Terraprisma`, `Betsy's Wrath`"),
            ("mixed", "Multiclass", "Gaia 4-Class Pillar Rotation (Nullification-Proof)",
             "`Solar Eruption` + `Vortex Beater` (`Chlorophyte Bullets`) + `Razorblade Typhoon` + `Kaleidoscope`", "`Gaia Armor`",
             "`Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Galactic Globe`, `Wizard Enchantment`, `Spectre Enchantment`, `Tin Enchantment`", "`Terraprisma`, `Betsy's Wrath`"),
        ]
    elif o <= 33:
        # 8 Champions (25..32) + Eridanus (33)
        # In 2.0 Eternity, Zenith is -70% hit rate Pre-Abom -> Solar Eruption (+25% buff) / Star Wrath / S.D.M.G. / Lunar Flare / Terraprisma shine!
        unlocked_forces = [
            f for f, min_o in [
                ("Force of Spirit", 32), ("Force of Death", 31), ("Force of Life", 30),
                ("Force of Nature", 29), ("Force of Earth", 28), ("Terra Force", 27), ("Force of Timber", 26),
            ] if min_o <= o
        ]
        f1 = f"`{unlocked_forces[0]}`" if len(unlocked_forces) >= 1 else "`Spectre Enchantment`"
        f2 = f"`{unlocked_forces[1]}`" if len(unlocked_forces) >= 2 else "`Beetle Enchantment`"
        f3 = f"`{unlocked_forces[2]}`" if len(unlocked_forces) >= 3 else "`Tin Enchantment`"
        accs_pml = f"`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, {f1}, {f2}, {f3}"
        # On Spirit (31), S.D.M.G. has reflect risk; on Life (29), Solar Eruption/Star Wrath direct burst shines
        melee_w = "`Solar Eruption`" if o in (25, 26, 28, 30, 31) else "`Star Wrath`"
        ranged_w = "`Dragon's Breath`" if o >= 30 else "`S.D.M.G.` (`Luminite Bullets`)"
        magic_w = "`Lunar Flare`"  # Unnerfed in 2.0 (Last Prism is -25%!)
        specs = [
            ("melee", "Melee", f"Solar + {melee_w.strip('`')} (2.0 Meta) Melee", melee_w, "`Solar Flare Armor`",
             accs_pml, "`Terraprisma`, `Betsy's Wrath`"),
            ("ranged", "Ranged", f"Vortex + {ranged_w.split('`')[1]} Ranger", ranged_w, "`Vortex Armor`",
             accs_pml, "`Terraprisma`, `Betsy's Wrath`"),
            ("magic", "Magic", "Nebula + Lunar Flare (2.0 Unnerfed) Mage", magic_w, "`Nebula Armor`",
             accs_pml, "`Terraprisma`, `Betsy's Wrath`"),
            ("summoner", "Summon", "Stardust + Kaleidoscope + Terraprisma Summoner", "`Kaleidoscope`", "`Stardust Armor`",
             accs_pml, "`Terraprisma`, `Betsy's Wrath`"),
            ("mixed", "Multiclass", "Solar Zenith + Terraprisma Multiclass", "`Zenith`", "`Solar Flare Armor`",
             accs_pml, "`Terraprisma`, `Kaleidoscope`, `Betsy's Wrath`"),
        ]
    elif o == 34:
        # Abominationn (Post-Eridanus: Eridanus Armor + Force of Cosmos UNLOCKED!)
        accs_abom = "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Cosmos`, `Force of Spirit`, `Sparkling Adoration`"
        specs = [
            ("melee", "Melee", "Solar + Solar Eruption (2.0) + Cosmos Melee", "`Solar Eruption`", "`Solar Flare Armor`",
             accs_abom, "`Terraprisma`, `Betsy's Wrath`"),
            ("ranged", "Ranged", "Vortex + Dragon's Breath + Cosmos Ranger", "`Dragon's Breath`", "`Vortex Armor`",
             accs_abom, "`Terraprisma`, `Betsy's Wrath`"),
            ("magic", "Magic", "Nebula + Lunar Flare + Cosmos Mage", "`Lunar Flare`", "`Nebula Armor`",
             accs_abom, "`Terraprisma`, `Betsy's Wrath`"),
            ("summoner", "Summon", "Stardust + Kaleidoscope + Terraprisma Summoner", "`Kaleidoscope`", "`Stardust Armor`",
             accs_abom, "`Terraprisma`, `Betsy's Wrath`"),
            ("mixed", "Multiclass", "Eridanus 4-Class Rotation + Force of Cosmos + Graze",
             "`Solar Eruption` + `Dragon's Breath` + `Lunar Flare` + `Kaleidoscope`", "`Eridanus Armor`",
             accs_abom, "`Terraprisma`, `Betsy's Wrath`"),
        ]
    else:
        # Mutant (Boss #35 — Post-Abominationn: Styx Armor, Styx Gazer, Gemini Glaives, The Blender, Mega Souls, Abominable Wand!)
        accs_mut = "`Soul of the Universe`, `Soul of Dimensions`, `Soul of Terraria`, `Soul of the Master`, `Abominable Wand`, `Sparkling Adoration`, `Soaring Insignia`"
        specs = [
            ("melee", "Melee", "Solar + The Blender + Mega Souls Melee", "`The Blender`", "`Solar Flare Armor`",
             accs_mut, "`Staff of Unleashed Ocean`"),
            ("ranged", "Ranged", "Vortex + Gemini Glaives + Mega Souls Ranger", "`Gemini Glaives`", "`Vortex Armor`",
             accs_mut, "`Staff of Unleashed Ocean`"),
            ("magic", "Magic", "Nebula + Styx Gazer + Mega Souls Mage", "`Styx Gazer`", "`Nebula Armor`",
             accs_mut, "`Staff of Unleashed Ocean`"),
            ("summoner", "Summon", "Stardust + Kaleidoscope + Unleashed Ocean Summoner", "`Kaleidoscope`", "`Stardust Armor`",
             accs_mut, "`Staff of Unleashed Ocean`, `Terraprisma`"),
            ("mixed", "Multiclass", "Styx Graze + Abominable Wand + Mega Souls",
             "`Styx Gazer` + `Gemini Glaives` + `The Blender`", "`Styx Armor`",
             accs_mut, "`Staff of Unleashed Ocean`"),
        ]

    out: List[CandidateBuild] = []
    for ck, arch, name, weps, arm, accs, sup in specs:
        cls_cov = 4 if (ck == "mixed" and o in (24, 34, 35)) else (2 if ck == "mixed" else 1)
        out.append(CandidateBuild(
            name=name,
            archetype=arch,
            weapons=weps,
            armor=arm,
            accessories=accs,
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
    print("FARGO'S SOULS MOD 2.0 (RETURNAL) — v3.0 REAL-STAT ENGINE (35 BOSSES x 5 CLASSES x 4 DIFFS = 700)")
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
    parser = argparse.ArgumentParser(description="Fargo's Souls 2.0 v3.0 Real-Stat Build Scoring Engine")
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
