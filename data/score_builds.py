#!/usr/bin/env python3
"""
Terraria Fargo's Souls Mod 2.0 (Returnal) — v7 Real-Stat Scoring Engine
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

Score = kill speed (45) + chance to survive the target time (45) + debuff immunity (10), see evaluate_v3.
Weapons, armor and accessories are searched separately for each difficulty.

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
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field, replace
from functools import lru_cache
from itertools import permutations, product
from typing import Any, Dict, List, Optional, Sequence, Tuple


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
# KOD AccessoryEffectsPlayer.cs SpecialDashKey: a dash on the ability key; it has no mount check, so it also works while mounted
ABILITY_DASHES = {"The Queen's Stinger", "Supreme Deathbringer Fairy", "Betsy's Heart", "Mark of the Master", "Soul of the Master"}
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
      - Negative DR is not clamped in either mode: you take more damage.
    """
    if not is_eternity:
        return min(0.95, dr_raw)
    if dr_raw < 0.15:
        return dr_raw
    return 1.0 - (0.85 ** (dr_raw / 0.15))


# ---------------------------------------------------------------------------
# 2. Item Classification Helpers (Fargo Pact Slot, Eternity-Only, Wings)
# ---------------------------------------------------------------------------

ETERNITY_ONLY_ITEMS = {
    "Slimy Shield", "Agitating Lens", "Rotting Heart",
    "Gutted Heart", "The Queen's Stinger", "Necromantic Brew", "Deer Sinew",
    "Sparkling Adoration", "Pungent Eyeball", "Supreme Deathbringer Fairy",
    "Gelic Wings", "Remote Control", "Reinforced Plating",
    "Fused Lens", "Dubious Circuitry", "Pure Heart", "Biotonic",
    "Magical Bulb", "Lihzahrd Treasure Box", "Betsy's Heart", "Mutant Antibodies",
    "Precision Seal", "Mark of the Master", "Verdant Doomsayer Mask", "Chalice of the Moon",
    "Lithospheric Lantern", "Anabasis Cell", "Burning Desire", "Soul of the Master",
    "Mutant's Pact", "Squeaky Toy", "Nymph's Perfume",
    # v5
    "Celestial Rune", "Crystal Skull", "Deerclawps", "Dread Shell", "Freezing Lungs", "Ice Queen's Tiara", "Pumpking's Cape", "Saucer Control Console", "Wretched Pouch", "Wyvern Feather", "Rolling Cactus Staff", "Captain's Handcannon", "The Pirate Canon", "Ommatophore Staff", "Organ Pile", "Desert Eagle", "Mantis Blade",
}

# Vanilla "Expert Mode-exclusive" düşüşler: Classic dünyada elde edilemez.
EXPERT_ONLY_ITEMS = {
    "Shield of Cthulhu", "Worm Scarf", "Brain of Confusion", "Hive Pack",
    "Soaring Insignia", "Celestial Starboard",
    # Their recipes need one of the items above (KOD: AddRecipes); Mutant Mod's shop was not checked: DOĞRULANMADI
    "Bee Enchantment", "Force of Life", "Soul of Terraria", "Supersonic Soul", "Colossus Soul", "Flight Mastery Soul", "Soul of Dimensions", "Cosmic Core",
}

WINGS_SET = {
    "Fledgling Wings", "Gelic Wings", "Fairy Wings", "Harpy Wings", "Frozen Wings",
    "Flame Wings", "Butterfly Wings", "Spooky Wings", "Festive Wings", "Betsy's Wings",
    "Fishron Wings", "Empress Wings", "Celestial Starboard",
    "Fairy/Frozen Wings", "Gelic/Frozen Wings", "Gelic/Butterfly Wings",
    "Butterfly/Flame Wings", "Steampunk/Spooky Wings", "Fishron/Empress Wings",
    "Empress/Fishron Wings", "Flight Mastery Soul", "Bee Enchantment", "Force of Life",
    "Soul of Eternity", "Soul of Dimensions",  # KOD: DimensionSoul.cs has EquipType.Wings; LifeForce.cs CanAccessoryBeEquippedWith refuses two of them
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
    "Frost Enchantment": {"Snow Enchantment"},
    "Dark Artist Enchantment": {"Apprentice Enchantment"},
    "Shinobi Infiltrator Enchantment": {"Monk Enchantment"},
    "Red Riding Enchantment": {"Huntress Enchantment"},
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
    "Soul of Eternity": {"Soul of the Universe", "Soul of Dimensions", "Soul of Terraria", "Soul of the Master"},
    "Soul of the Universe": {
        "Berserker's Soul", "Sniper's Soul", "Arch Wizard's Soul", "Conjurist's Soul",
    },
    "Soul of Terraria": {
        "Force of Timber", "Force of Terra", "Force of Earth", "Force of Nature",
        "Force of Life", "Force of Death", "Force of Spirit", "Force of Will",
        "Force of Cosmos",
    },
}

# KOD (AddRecipes / Enchants[Type]): a combo's ingredients repeat an effect it already has
for _combo, _parts in {
    "Supreme Deathbringer Fairy": ["Deerclawps"],
    "Pure Heart": ["Rotting Heart", "Gutted Heart", "Pungent Eyeball"],
    "Verdant Doomsayer Mask": ["Celestial Rune"],
    "Mark of the Master": ["Pumpking's Cape", "Ice Queen's Tiara", "Saucer Control Console"],
    "Biotonic": ["Freezing Lungs", "Squeaky Toy", "Nymph's Perfume", "Sands of Time", "Tim's Concoction"],
    "Lithospheric Lantern": ["Crystal Skull", "Dread Shell", "Wretched Pouch", "Wyvern Feather", "Runic Candle", "Security Wallet"],
    "Supersonic Soul": ["Hermes Boots", "Flurry Boots", "Sailfish Boots", "Dunerider Boots", "Spectre Boots", "Lightning Boots", "Frostspark Boots",  # KOD: SupersonicSoul.cs sets accRunSpeed, plain boots add nothing
                        "Aeolus Boots", "Hallowed Pendant", "Master Ninja Gear", "Shield of Cthulhu", "Brain of Confusion", "Bundle of Horseshoe Balloons",
                        "Cloud in a Bottle", "Blizzard in a Bottle", "Sandstorm in a Bottle", "Tsunami in a Bottle", "Shiny Red Balloon"],
    "Colossus Soul": ["Devilshield", "Ankh Shield", "Worm Scarf", "Charm of Myths"],
    "Flight Mastery Soul": ["Soaring Insignia", "Celestial Starboard", "Fledgling Wings", "Flame Wings", "Frozen Wings", "Festive Wings", "Spooky Wings", "Betsy's Wings", "Fishron Wings", "Empress Wings"],
    "Cobalt Enchantment": ["Ancient Cobalt Enchantment"],
    "Obsidian Enchantment": ["Ash Wood Enchantment"],
    "Chlorophyte Enchantment": ["Jungle Enchantment"],
    "Spectre Enchantment": ["Fossil Enchantment"],
    "Valhalla Knight Enchantment": ["Squire Enchantment"],
    "Force of Timber": ["Boreal Wood Enchantment", "Rich Mahogany Enchantment", "Ebonwood Enchantment", "Shadewood Enchantment", "Palm Wood Enchantment", "Pearlwood Enchantment", "Wood Enchantment"],
    "Force of Terra": ["Copper Enchantment", "Tin Enchantment", "Iron Enchantment", "Lead Enchantment", "Silver Enchantment", "Tungsten Enchantment", "Obsidian Enchantment"],
    "Force of Earth": ["Cobalt Enchantment", "Palladium Enchantment", "Mythril Enchantment", "Orichalcum Enchantment", "Adamantite Enchantment", "Titanium Enchantment"],
    "Force of Nature": ["Crimson Enchantment", "Molten Enchantment", "Rain Enchantment", "Frost Enchantment", "Chlorophyte Enchantment", "Shroomite Enchantment"],
    "Force of Life": ["Cactus Enchantment", "Pumpkin Enchantment", "Bee Enchantment", "Spider Enchantment", "Turtle Enchantment", "Beetle Enchantment"],
    "Force of Death": ["Ninja Enchantment", "Shadow Enchantment", "Ancient Shadow Enchantment", "Crystal Assassin Enchantment", "Spooky Enchantment", "Shinobi Infiltrator Enchantment", "Dark Artist Enchantment", "Necro Enchantment"],
    "Force of Spirit": ["Forbidden Enchantment", "Hallowed Enchantment", "Ancient Hallowed Enchantment", "Tiki Enchantment", "Spectre Enchantment"],
    "Force of Will": ["Gold Enchantment", "Platinum Enchantment", "Gladiator Enchantment", "Red Riding Enchantment", "Valhalla Knight Enchantment"],
    "Force of Cosmos": ["Solar Enchantment", "Vortex Enchantment", "Nebula Enchantment", "Stardust Enchantment", "Meteor Enchantment", "Wizard Enchantment"],
    "Devilshield": ["Hero Shield", "Frozen Shield", "Paladin's Shield", "Cobalt Shield"],
    "Hallowed Pendant": ["Star Veil", "Cross Necklace"],
    "Berserker's Soul": ["Fire Gauntlet", "Yoyo Bag"],
    "Yoyo Bag": ["Yoyo Glove"],
    "Sniper's Soul": ["Recon Scope", "Shark Tooth Necklace", "Stinger Necklace"],
    "Arch Wizard's Soul": ["Celestial Emblem"],
    "Conjurist's Soul": ["Papyrus Scarab", "Pygmy Necklace"],
    "Aeolus Boots": ["Zephyrus Boots", "Amphibian Boots"],
    "Zephyrus Boots": ["Terraspark Boots", "Eurus Socks"],
    "Meteor Enchantment": ["Magiluminescence"],
}.items():
    MEGA_SOUL_CHILDREN.setdefault(_combo, set()).update(_parts)
for _ in range(5):  # a combo inside a combo brings its own ingredients (Force -> Enchantment -> Enchantment)
    for _parts in MEGA_SOUL_CHILDREN.values():
        _parts |= {g for c in _parts for g in MEGA_SOUL_CHILDREN.get(c, ())}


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


DEBUFF_SUPPORT = {"Golden Shower", "Betsy's Wrath", "Flask of Ichor", "Nimbus Rod"}
SUPPORT_ONLY_WEAPONS = set(DEBUFF_SUPPORT)  # minions and sentries are added below WEAPON_DB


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
#   no_prefix: True if the weapon cannot be reforged. No row counts its own reforge, so this one loses what the others would gain
#   dot: True if the damage counted here is itself a debuff (halved on Champion of Life); ÖLÇÜM values hold direct hits only

# Vanilla dmg/crit/use were read from tModLoader.dll (1.4.4.9). `use` is ticks per swing or volley.
# For flails dmg is the thrown hit (2x base). For minions and held guns `use` is the hit interval (TAHMİN).
WEAPON_DB: Dict[str, Dict[str, object]] = {
    # Fargo weapons that were missing; hits per use: TAHMİN from the projectile code
    "Acorn Hammer": {"dmg": 20, "use": 30, "proj": 0.7, "cls": "Melee", "adam_ex": True},  # KOD: SquirrelWorkshop/Items/AcornHammer.cs: a swing and a throw in ~83 ticks
    "Sparkthrower": {"dmg": 12, "use": 12, "proj": 0.9, "cls": "Ranged", "pierce": 1.1},  # KOD: SquirrelWorkshop/Items/Sparkthrower.cs
    "Soulpiercer": {"dmg": 30, "use": 50, "proj": 1.2, "cls": "Ranged", "pierce": 1.3, "adam_ex": True},  # KOD: CursedCoffin/SummoningMethod/Soulpiercer.cs; use 20 + reuseDelay 30
    "Ghastlight": {"dmg": 12, "use": 48, "proj": 1.0, "cls": "Summon", "homing": 0.8, "adam_ex": True, "minion": True},  # KOD: CursedCoffin/SummoningMethod/SoulLight.cs; 25-35 ticks between dashes
    # v6: missing vanilla weapons
    "Flower of Fire": {"dmg": 48, "use": 16, "proj": 0.86, "cls": "Magic", "homing": 0.0, "pierce": 1.0, "mana": 12},  # ÖLÇÜM
    "Chain Guillotines": {"dmg": 59, "use": 14, "proj": 0.97, "cls": "Melee", "homing": 0.0, "pierce": 1.15},  # ÖLÇÜM
    "Obsidian Swordfish": {"dmg": 70, "use": 20, "proj": 1.61, "cls": "Melee", "homing": 0.0, "pierce": 1.3, "crit": 0.24, "et_dmg": 0.93, "adam_ex": True},  # ÖLÇÜM; et_dmg TAHMİN: KOD SpearRework.cs, Eternity'de savuruşta tek vuruş 1.5x
    "Titanium Repeater": {"dmg": 43, "use": 17, "proj": 1.39, "cls": "Ranged", "homing": 0.0, "ammo": 13, "pierce": 1.3},  # ÖLÇÜM
    "Magic Dagger": {"dmg": 35, "use": 8, "proj": 1.03, "cls": "Magic", "homing": 0.0, "pierce": 1.0, "mana": 6},  # ÖLÇÜM
    "Flower of Frost": {"dmg": 60, "use": 12, "proj": 0.93, "cls": "Magic", "homing": 0.0, "pierce": 1.0, "mana": 11},  # ÖLÇÜM
    "Death Sickle": {"dmg": 57, "use": 24, "proj": 2.14, "cls": "Melee", "homing": 0.0, "pierce": 1.5},  # ÖLÇÜM
    "Ghastly Glaive": {"dmg": 45, "use": 27, "proj": 1.68, "cls": "Melee", "homing": 0.0, "pierce": 1.3, "et_dmg": 1.55, "adam_ex": True},  # ÖLÇÜM
    "Tome of Infinite Wisdom": {"dmg": 36, "use": 25, "proj": 4.03, "cls": "Magic", "homing": 0.0, "pierce": 1.3, "et_dmg": 1.1, "mana": 15},  # ÖLÇÜM
    "Chlorophyte Partisan": {"dmg": 49, "use": 23, "proj": 2.09, "cls": "Melee", "homing": 0.0, "pierce": 1.4, "et_dmg": 1.24, "adam_ex": True},  # ÖLÇÜM; et_dmg TAHMİN: KOD SpearRework.cs, Eternity'de savuruşta tek vuruş 1.5x
    "Venom Staff": {"dmg": 44, "use": 30, "proj": 4.61, "cls": "Magic", "homing": 0.0, "pierce": 1.4, "mana": 25},  # ÖLÇÜM
    "Seedler": {"dmg": 50, "use": 22, "proj": 4.33, "cls": "Melee", "homing": 0.0, "pierce": 1.2},  # ÖLÇÜM
    "Nail Gun": {"dmg": 85, "use": 15, "proj": 1.31, "cls": "Ranged", "homing": 0.0, "ammo": 30, "pierce": 1.2},  # ÖLÇÜM
    "Resonance Scepter": {"dmg": 70, "use": 25, "proj": 2.4, "cls": "Magic", "homing": 0.0, "pierce": 1.4, "mana": 14},  # ÖLÇÜM
    "Xenopopper": {"dmg": 45, "use": 21, "proj": 4.06, "cls": "Ranged", "homing": 0.0, "ammo": 13, "pierce": 1.0},  # ÖLÇÜM (`Ichor` mermisiyle)
    "Staff of Earth": {"dmg": 125, "use": 24, "proj": 1.0, "cls": "Magic", "homing": 0.0, "pierce": 1.4, "crit": 0.24, "mana": 18},  # ÖLÇÜM
    "Stellar Tune": {"dmg": 85, "use": 12, "proj": 2.01, "cls": "Magic", "homing": 0.3, "pierce": 1.2, "crit": 0.24, "mana": 12},  # ÖLÇÜM
    "Firecracker": {"dmg": 37, "use": 30, "proj": 2.9, "cls": "Summon", "homing": 0.0, "pierce": 1.2, "adam_ex": True, "whip": True, "tag": 0},  # OYUN dmg/use; TAHMİN proj: işaretli hedefe minyon vuruşu 2.75x patlar (26 hasarlı Spider ile)
    # Test / Starter weapon (must collapse DPS when swapped in!)
    "Copper Shortsword": {"dmg": 5, "use": 13, "proj": 0.67, "cls": "Melee", "homing": 0.0, "pierce": 1.0, "adam_ex": True},  # ÖLÇÜM
    # Pre-Hardmode Melee
    "Platinum Broadsword": {"dmg": 16, "use": 17, "proj": 1.0, "cls": "Melee", "homing": 0.0, "pierce": 1.05, "adam_ex": True},  # KOD: savuruş başına 1 temas; TAHMİN
    "Mace": {"dmg": 18, "use": 45, "proj": 1.2, "cls": "Melee", "homing": 0.0, "pierce": 1.25, "adam_ex": True},  # TAHMİN proj (fırlat-çek döngüsü)
    "Ice Boomerang": {"dmg": 21, "use": 20, "proj": 0.73, "cls": "Melee", "homing": 0.0, "pierce": 1.0, "crit": 0.06},  # ÖLÇÜM
    "Enchanted Sword": {"dmg": 23, "use": 20, "proj": 1.0, "cls": "Melee", "homing": 0.0, "pierce": 1.15},  # KOD: savuruş başına 1 temas; TAHMİN
    "Blade of Grass": {"dmg": 18, "use": 20, "proj": 1.0, "cls": "Melee", "homing": 0.0, "pierce": 1.25, "adam_ex": True},  # KOD: savuruş başına 1 temas; TAHMİN
    "Starfury": {"dmg": 25, "use": 20, "proj": 0.74, "cls": "Melee", "homing": 0.15, "pierce": 1.15, "et_dmg": 0.8},  # ÖLÇÜM
    "Leash of Cthulhu": {"dmg": 250, "use": 44, "proj": 4.7, "cls": "Melee", "homing": 0.25, "pierce": 1.4, "adam_ex": True},  # KOD: Items/Weapons/SwarmDrops/LeashofCthulhu.cs; TAHMİN proj/homing/pierce
    "The Rotted Fork": {"dmg": 17, "use": 31, "proj": 0.88, "cls": "Melee", "homing": 0.0, "pierce": 1.55, "et_dmg": 1.5, "adam_ex": True},  # ÖLÇÜM; et_dmg TAHMİN: KOD SpearRework.cs, Eternity'de savuruşta tek vuruş 1.5x
    "Volcano":                 {"dmg": 40,  "use": 40, "proj": 1.7, "cls": "Melee",  "homing": 0.0,  "pierce": 1.50, "adam_ex": True},
    "Sunfury": {"dmg": 64, "use": 45, "proj": 1.2, "cls": "Melee", "homing": 0.0, "pierce": 1.45, "adam_ex": True, "crit": 0.11},  # TAHMİN proj (fırlat-çek döngüsü)
    "Night's Edge": {"dmg": 40, "use": 25, "proj": 0.96, "cls": "Melee", "homing": 0.1, "pierce": 1.65, "adam_ex": True},  # ÖLÇÜM
    # Pre-Hardmode Ranged
    "Platinum/Gold Bow":       {"dmg": 13,  "use": 25, "proj": 1.0, "cls": "Ranged", "ammo": 10, "pierce": 1.45},
    "Demon/Tendon Bow":        {"dmg": 19,  "use": 30, "proj": 1.0, "cls": "Ranged", "ammo": 10, "pierce": 1.45},
    "Boomstick": {"dmg": 14, "use": 40, "proj": 3.24, "cls": "Ranged", "ammo": 9, "pierce": 1.05, "et_spd": 0.8},  # ÖLÇÜM; et_spd OYUN 2.0.0.17
    "Minishark": {"dmg": 6, "use": 8, "proj": 1.02, "cls": "Ranged", "ammo": 7, "pierce": 1.0},  # ÖLÇÜM
    "Musket": {"dmg": 31, "use": 32, "proj": 1.01, "cls": "Ranged", "ammo": 7, "et_spd": 0.75, "crit": 0.11},  # ÖLÇÜM
    "The Bee's Knees": {"dmg": 23, "use": 23, "proj": 2.29, "cls": "Ranged", "ammo": 5, "homing": 0.85, "pierce": 1.15},  # ÖLÇÜM
    "Molten Fury": {"dmg": 31, "use": 22, "proj": 1.4, "cls": "Ranged", "ammo": 10, "pierce": 1.3, "et_dmg": 0.85},  # ÖLÇÜM; et_dmg OYUN 2.0.0.17
    "Phoenix Blaster": {"dmg": 30, "use": 14, "proj": 1.0, "cls": "Ranged", "ammo": 8, "et_dmg": 0.8},  # ÖLÇÜM
    "Hellwing Bow": {"dmg": 22, "use": 13, "proj": 1.2, "cls": "Ranged", "ammo": 5, "pierce": 1.55},  # ÖLÇÜM
    "Beenades": {"dmg": 12, "use": 15, "proj": 2.79, "cls": "Ranged", "homing": 0.8, "pierce": 1.3},  # ÖLÇÜM
    "Star Cannon": {"dmg": 55, "use": 12, "proj": 1.05, "cls": "Ranged", "pierce": 1.55, "et_dmg": 0.6},  # ÖLÇÜM
    # Pre-Hardmode Magic
    "Diamond Staff": {"dmg": 23, "use": 26, "proj": 1.71, "cls": "Magic", "mana": 8, "pierce": 1.2},  # ÖLÇÜM
    "Vilethorn": {"dmg": 10, "use": 28, "proj": 2.22, "cls": "Magic", "mana": 10, "pierce": 1.8},  # ÖLÇÜM
    "Space Gun": {"dmg": 17, "use": 17, "proj": 1.03, "cls": "Magic", "mana": 6, "pierce": 1.25},  # ÖLÇÜM
    "Water Bolt": {"dmg": 19, "use": 17, "proj": 1.5, "cls": "Magic", "mana": 10, "pierce": 1.5},  # ÖLÇÜM
    "Demon Scythe": {"dmg": 35, "use": 20, "proj": 1.58, "cls": "Magic", "mana": 14, "pierce": 1.65},  # ÖLÇÜM; 2.0: nerf REMOVED!
    # Pre-Hardmode Summon
    "Snapthorn": {"dmg": 18, "use": 30, "proj": 1.0, "cls": "Summon", "pierce": 1.2, "adam_ex": True, "whip": True, "tag": 6},  # KOD: tek hedefe kullanım başına 1 vuruş; tag Projectile.Damage
    "Spinal Tap": {"dmg": 27, "use": 30, "proj": 1.0, "cls": "Summon", "pierce": 1.35, "adam_ex": True, "whip": True, "tag": 7},  # KOD: tek hedefe kullanım başına 1 vuruş; tag Projectile.Damage
    # Hardmode Melee
    "Shadowflame Knife": {"dmg": 38, "use": 12, "proj": 0.97, "cls": "Melee", "homing": 0.15, "pierce": 1.25, "crit": 0.07},  # ÖLÇÜM
    "Drippler Crippler": {"dmg": 110, "use": 40, "proj": 1.5, "cls": "Melee", "pierce": 1.5, "adam_ex": True},  # TAHMİN proj (fırlat-çek döngüsü)
    "Bananarang": {"dmg": 45, "use": 11, "proj": 0.99, "cls": "Melee", "pierce": 1.15},  # ÖLÇÜM
    "True Night's Edge": {"dmg": 70, "use": 32, "proj": 1.63, "cls": "Melee", "pierce": 1.7, "adam_ex": True},  # ÖLÇÜM
    "True Excalibur": {"dmg": 72, "use": 18, "proj": 1.03, "cls": "Melee", "pierce": 1.5, "adam_ex": True},  # ÖLÇÜM
    "Terra Blade": {"dmg": 85, "use": 18, "proj": 1.93, "cls": "Melee", "pierce": 1.75, "adam_ex": True},  # ÖLÇÜM
    "The Dicer": {"dmg": 60, "use": 15, "proj": 1.4, "cls": "Melee", "homing": 0.4, "pierce": 1.35, "adam_ex": True},  # KOD: Items/Weapons/BossDrops/Dicer.cs; TAHMİN proj/homing/pierce
    "Influx Waver": {"dmg": 100, "use": 20, "proj": 3.03, "cls": "Melee", "pierce": 1.25},  # ÖLÇÜM
    "Vampire Knives": {"dmg": 29, "use": 16, "proj": 4.75, "cls": "Melee", "pierce": 1.05},  # ÖLÇÜM
    "Daybreak": {"dmg": 150, "use": 16, "proj": 1.02, "cls": "Melee", "adam_ex": True},  # ÖLÇÜM
    "Solar Eruption": {"dmg": 105, "use": 20, "proj": 2.46, "cls": "Melee", "pierce": 1.75, "et_dmg": 1.25, "adam_ex": True},  # ÖLÇÜM; 2.0 +25% buff!
    # Hardmode Ranged
    "Dart Rifle":              {"dmg": 52,  "use": 38, "proj": 2.6, "cls": "Ranged", "ammo": 10, "pierce": 1.35},
    "Dart Rifle/Pistol":       {"dmg": 52,  "use": 38, "proj": 2.6, "cls": "Ranged", "ammo": 10, "pierce": 1.35},
    "Onyx Blaster": {"dmg": 24, "use": 48, "proj": 6.07, "cls": "Ranged", "ammo": 13},  # ÖLÇÜM
    "Daedalus Stormbow": {"dmg": 38, "use": 19, "proj": 2.47, "cls": "Ranged", "ammo": 12, "pierce": 1.7, "et_spd": 0.7},  # ÖLÇÜM; 2.0 -30% spd
    "Megashark": {"dmg": 25, "use": 7, "proj": 1.02, "cls": "Ranged", "ammo": 9},  # ÖLÇÜM
    "Super Star Shooter": {"dmg": 60, "use": 18, "proj": 1.72, "cls": "Ranged", "pierce": 1.85},  # ÖLÇÜM; 2.0: nerf REMOVED!
    "Chlorophyte Shotbow": {"dmg": 34, "use": 19, "proj": 3.23, "cls": "Ranged", "ammo": 12},  # ÖLÇÜM
    "Snowman Cannon": {"dmg": 67, "use": 15, "proj": 1.01, "cls": "Ranged", "ammo": 65, "homing": 0.9, "pierce": 1.4},  # ÖLÇÜM; 2.0: nerf REMOVED!
    "Chain Gun": {"dmg": 31, "use": 4, "proj": 1.01, "cls": "Ranged", "ammo": 9, "homing": 0.5},  # ÖLÇÜM
    "Tsunami": {"dmg": 53, "use": 24, "proj": 6.86, "cls": "Ranged", "ammo": 13, "pierce": 1.25},  # ÖLÇÜM
    "Eventide": {"dmg": 50, "use": 30, "proj": 7.44, "cls": "Ranged", "ammo": 12, "pierce": 1.35},  # ÖLÇÜM
    "Vortex Beater": {"dmg": 50, "use": 5, "proj": 1.46, "cls": "Ranged", "ammo": 9, "homing": 0.65},  # ÖLÇÜM
    "Phantasm": {"dmg": 50, "use": 12, "proj": 6.17, "cls": "Ranged", "ammo": 13, "et_dmg": 0.8},  # ÖLÇÜM; 2.0 -20% dmg
    # Hardmode Magic
    "Sky Fracture": {"dmg": 38, "use": 30, "proj": 3.06, "cls": "Magic", "mana": 17, "crit": 0.24},  # ÖLÇÜM
    "Crystal Serpent": {"dmg": 40, "use": 29, "proj": 2.88, "cls": "Magic", "mana": 9, "pierce": 1.3},  # ÖLÇÜM
    "Meteor Staff": {"dmg": 50, "use": 10, "proj": 1.01, "cls": "Magic", "mana": 9, "pierce": 1.4},  # ÖLÇÜM
    "Refractor Blaster": {"dmg": 30, "use": 4, "proj": 0.7, "cls": "Magic", "mana": 4},  # KOD: Items/Weapons/BossDrops/RefractorBlaster.cs; TAHMİN proj/homing/pierce
    "Razorpine": {"dmg": 48, "use": 8, "proj": 2.84, "cls": "Magic", "mana": 5, "et_dmg": 0.7},  # ÖLÇÜM; 2.0 -30% dmg
    "Blizzard Staff": {"dmg": 58, "use": 5, "proj": 1.69, "cls": "Magic", "mana": 9, "et_dmg": 0.7, "et_spd": 0.7},  # ÖLÇÜM; 2.0 -30%/-30%
    "Laser Machinegun": {"dmg": 60, "use": 8, "proj": 2.68, "cls": "Magic", "mana": 6, "et_dmg": 0.75},  # ÖLÇÜM
    "Razorblade Typhoon": {"dmg": 85, "use": 40, "proj": 4.38, "cls": "Magic", "mana": 20, "homing": 0.95, "pierce": 1.5},  # ÖLÇÜM
    "Nebula Blaze": {"dmg": 130, "use": 12, "proj": 1.43, "cls": "Magic", "mana": 12, "homing": 0.85, "et_dmg": 0.8},  # ÖLÇÜM; 2.0 -20% dmg
    "Nebula Arcanum": {"dmg": 70, "use": 30, "proj": 10.1, "cls": "Magic", "mana": 30, "homing": 0.75, "pierce": 1.5, "et_dmg": 0.8},  # ÖLÇÜM
    # Hardmode Summon
    "Cool Whip": {"dmg": 45, "use": 30, "proj": 1.0, "cls": "Summon", "adam_ex": True, "whip": True, "tag": 6},  # KOD: tek hedefe kullanım başına 1 vuruş; tag Projectile.Damage
    "Durendal": {"dmg": 55, "use": 28, "proj": 1.0, "cls": "Summon", "adam_ex": True, "whip": True, "tag": 9},  # KOD: tek hedefe kullanım başına 1 vuruş; tag Projectile.Damage
    "Morning Star": {"dmg": 165, "use": 35, "proj": 1.0, "cls": "Summon", "et_dmg": 0.7, "adam_ex": True, "whip": True, "tag": 8, "tag_crit": 0.12},  # KOD: tek hedefe kullanım başına 1 vuruş; tag Projectile.Damage
    "Dark Harvest": {"dmg": 100, "use": 27, "proj": 1.0, "cls": "Summon", "pierce": 1.3, "adam_ex": True, "whip": True, "tag": 10},  # KOD: tek hedefe kullanım başına 1 vuruş; tag Projectile.Damage
    "Kaleidoscope": {"dmg": 180, "use": 30, "proj": 1.0, "cls": "Summon", "adam_ex": True, "whip": True, "tag": 20, "tag_crit": 0.1},  # KOD: tek hedefe kullanım başına 1 vuruş; tag Projectile.Damage
    # Post-Moon Lord Weapons
    "Zenith": {"dmg": 190, "use": 30, "proj": 4.83, "cls": "Melee", "homing": 0.95, "pierce": 1.65, "adam_ex": True, "crit": 0.14},  # ÖLÇÜM
    "Star Wrath": {"dmg": 170, "use": 16, "proj": 2.28, "cls": "Melee", "pierce": 1.35, "adam_ex": True},  # ÖLÇÜM
    "S.D.M.G.": {"dmg": 85, "use": 5, "proj": 1.01, "cls": "Ranged", "ammo": 20, "homing": 0.55, "crit": 0.14},  # ÖLÇÜM
    "Dragon's Breath": {"dmg": 55, "use": 5, "proj": 0.9, "cls": "Ranged", "homing": 0.2, "pierce": 1.5, "betsy": True},  # KOD: Items/Weapons/BossDrops/DragonBreath.cs; TAHMİN proj/homing/pierce
    "Last Prism":              {"dmg": 100, "use": 10, "proj": 5.4, "cls": "Magic", "mana": 12,  "pierce": 1.60, "et_dmg": 0.75, "adam_ex": True},
    "Lunar Flare": {"dmg": 100, "use": 10, "proj": 3.01, "cls": "Magic", "mana": 9, "pierce": 1.45},  # ÖLÇÜM
    "Terraprisma": {"dmg": 90, "use": 39.47, "proj": 1.0, "cls": "Summon", "homing": 1.0, "adam_ex": True, "minion": True},  # ÖLÇÜM
    "Stardust Dragon Staff": {"dmg": 40, "use": 16, "proj": 2.4, "cls": "Summon", "homing": 0.95, "pierce": 1.5, "et_dmg": 0.67, "adam_ex": True, "minion": True},  # TAHMİN proj
    "The Blender": {"dmg": 198, "use": 7, "proj": 1.5, "cls": "Melee", "homing": 0.5, "pierce": 1.55, "adam_ex": True},  # KOD: Items/Weapons/SwarmDrops/Blender.cs; TAHMİN proj/homing/pierce
    "Gemini Glaives": {"dmg": 300, "use": 60, "proj": 8.0, "cls": "Melee", "homing": 0.85, "pierce": 1.2},  # KOD: Items/Weapons/SwarmDrops/GeminiGlaives.cs; TAHMİN proj/homing/pierce
    # POST-MUTANT, only in ease.END_GEAR. The hits are cautious TAHMİN: every one of them kills Mutant long before their error matters
    "The Penetrator": {"dmg": 1700, "use": 16, "proj": 6.0, "cls": "Melee", "adam_ex": True},  # KOD: Items/Weapons/FinalUpgrades/Penetrator.cs, sol tık kılıç
    "Phantasmal Leash of Cthulhu": {"dmg": 2800, "use": 20, "proj": 50.0, "cls": "Melee", "adam_ex": True},  # KOD: Items/Weapons/FinalUpgrades/PhantasmalLeashOfCthulhu.cs; PhantasmalFlail.cs: çevirirken hasar x50, 20 tick'te bir isabet
    "Slime Rain": {"dmg": 6000, "use": 4, "proj": 0.4, "cls": "Melee"},  # KOD: Items/Weapons/FinalUpgrades/SlimeRain.cs; 5 top 1600 px genişliğe rastgele düşer
    "Sparkling Love": {"dmg": 1700, "use": 60, "proj": 8.0, "cls": "Melee", "homing": 0.6},  # KOD: Items/Weapons/FinalUpgrades/SparklingLove.cs; balta dönmeden yenisi atılmaz
    "Sparkling Love - Summon": {"dmg": 1700, "use": 66, "proj": 8.0, "cls": "Summon", "homing": 0.8, "mana": 100},  # KOD: Items/Weapons/FinalUpgrades/SparklingLove.cs sağ tık
    "The Biggest Sting": {"dmg": 7744, "use": 6, "proj": 1.2, "cls": "Ranged", "ammo": 10},  # KOD: Items/Weapons/FinalUpgrades/TheBiggestSting.cs
    "The Guardian": {"dmg": 1499, "use": 50, "proj": 15.0, "cls": "Magic", "homing": 0.9, "mana": 100},  # KOD: Items/Weapons/SwarmDrops/GuardianTome.cs; deler, 10 sn hedefin içinden geçip döner
    "Styx Gazer": {"dmg": 1700, "use": 22, "proj": 2.0, "cls": "Melee", "pierce": 1.55, "adam_ex": True},  # KOD stat, TAHMİN proj; POST-MUTANT, hiçbir adayda kullanılamaz
    "Staff of Unleashed Ocean": {"dmg": 240, "use": 58, "proj": 0.95, "cls": "Summon", "homing": 0.95, "apen": 400, "adam_ex": True, "minion": True},  # KOD: Patreon/DemonKing/StaffOfUnleashedOcean.cs; TAHMİN proj/homing/pierce
    # Support Minions / Sentries (used for free passive DPS + pure Summoner scaling)
    "Abigail's Flower": {"dmg": 6, "use": 35.93, "proj": 1.0, "cls": "Summon", "homing": 0.85, "adam_ex": True, "minion": True},  # TAHMİN sürü hızı
    "Flinx Staff": {"dmg": 8, "use": 30.0, "proj": 1.0, "cls": "Summon", "homing": 0.85, "adam_ex": True, "minion": True, "cap": 5.0},  # TAHMİN sürü hızı
    "Vampire Frog Staff": {"dmg": 11, "use": 30.0, "proj": 1.0, "cls": "Summon", "homing": 0.85, "adam_ex": True, "minion": True, "cap": 5.0},  # TAHMİN sürü hızı
    "Hornet Staff": {"dmg": 12, "use": 46.15, "proj": 1.0, "cls": "Summon", "homing": 0.8, "adam_ex": True, "minion": True},  # ÖLÇÜM
    "Imp Staff": {"dmg": 17, "use": 48.0, "proj": 1.0, "cls": "Summon", "homing": 0.8, "adam_ex": True, "minion": True},  # ÖLÇÜM
    "Blade Staff": {"dmg": 6, "use": 12.63, "proj": 1.0, "cls": "Summon", "homing": 1.0, "apen": 25, "adam_ex": True, "minion": True},  # ÖLÇÜM
    "Sanguine Staff": {"dmg": 35, "use": 65.93, "proj": 1.0, "cls": "Summon", "homing": 1.0, "adam_ex": True, "minion": True},  # ÖLÇÜM
    "Raven Staff": {"dmg": 55, "use": 28.57, "proj": 1.0, "cls": "Summon", "homing": 0.95, "adam_ex": True, "minion": True, "cap": 4.2},  # ÖLÇÜM
    "Xeno Staff": {"dmg": 36, "use": 27.27, "proj": 1.0, "cls": "Summon", "homing": 1.0, "et_dmg": 0.7, "adam_ex": True, "minion": True},  # ÖLÇÜM
    "Stardust Cell Staff": {"dmg": 60, "use": 40.0, "proj": 1.0, "cls": "Summon", "homing": 0.95, "adam_ex": True, "minion": True},  # ÖLÇÜM
    "Houndius Shootius": {"dmg": 24, "use": 100.0, "proj": 1.0, "cls": "Summon", "homing": 0.7, "adam_ex": True, "minion": True, "sentry": True},  # ÖLÇÜM
    "Nimbus Rod":              {"dmg": 30,  "use": 22, "proj": 1.5, "cls": "Magic",  "pierce": 1.60},
    "Golden Shower":           {"dmg": 30,  "use": 18, "proj": 1.0, "cls": "Magic", "mana": 7,  "apen": 15},
    "Betsy's Wrath":           {"dmg": 100,  "use": 30, "proj": 1.0, "cls": "Magic", "mana": 14,  "betsy": True},
    "Eyeleash": {"dmg": 9, "use": 25, "proj": 1.8, "cls": "Melee", "pierce": 1.25, "adam_ex": True},  # KOD stat, TAHMİN proj
    "Twinrangs": {"dmg": 127, "use": 80, "proj": 2.5, "cls": "Melee", "homing": 0.5, "pierce": 1.2},  # KOD: Items/Weapons/BossDrops/TwinRangs.cs; TAHMİN proj/homing/pierce
    "The Big Sting": {"dmg": 484, "use": 33, "proj": 1.7, "cls": "Ranged", "crit": 0.22, "ammo": 10, "pierce": 1.2},  # KOD: Items/Weapons/SwarmDrops/TheBigSting.cs; TAHMİN proj/homing/pierce
    "Dragon's Demise": {"dmg": 190, "use": 6, "proj": 1.05, "cls": "Ranged", "homing": 0.45, "pierce": 1.5, "apen": 60},  # KOD: Items/Weapons/SwarmDrops/DragonsDemise.cs; TAHMİN proj/homing/pierce
    "Nuke Fishron": {"dmg": 2000, "use": 80, "proj": 0.95, "cls": "Ranged", "ammo": 65, "homing": 0.4, "pierce": 1.6},  # KOD: Items/Weapons/SwarmDrops/NukeFishron.cs; TAHMİN proj/homing/pierce
    "Diffractor Blaster": {"dmg": 580, "use": 6, "proj": 0.8, "cls": "Magic", "mana": 18, "pierce": 1.6},  # KOD: Items/Weapons/SwarmDrops/DiffractorBlaster.cs; TAHMİN proj/homing/pierce
    "Omniscience Staff": {"dmg": 250, "use": 61, "proj": 3.2, "cls": "Summon", "homing": 0.9, "pierce": 1.2, "adam_ex": True, "minion": True, "slots": 2},  # KOD: Items/Weapons/SwarmDrops/OmniscienceStaff.cs; TAHMİN proj/homing/pierce
    # v5: vanilla weapons that were missing (stats: tModLoader.dll)
    "Ice Blade": {"dmg": 17, "use": 19, "proj": 1.0, "cls": "Melee", "crit": 0.06},  # KOD: savuruş başına 1 temas; TAHMİN
    "Terragrim": {"dmg": 17, "use": 5, "proj": 0.69, "cls": "Melee", "pierce": 1.15, "adam_ex": True, "rare": True},  # ÖLÇÜM
    "Amazon": {"dmg": 18, "use": 10, "proj": 0.54, "cls": "Melee", "pierce": 1.2, "adam_ex": True},   # ÖLÇÜM
    "Light's Bane": {"dmg": 16, "use": 20, "proj": 1.0, "cls": "Melee", "pierce": 1.15, "apen": 5.0, "adam_ex": True},  # KOD: savuruş başına 1 temas; TAHMİN
    "Blood Butcherer": {"dmg": 22, "use": 25, "proj": 1.0, "cls": "Melee", "pierce": 1.05, "adam_ex": True},  # KOD: savuruş başına 1 temas; TAHMİN
    "Ball O' Hurt": {"dmg": 30, "use": 45, "proj": 1.2, "cls": "Melee", "pierce": 1.25, "adam_ex": True},  # TAHMİN proj (fırlat-çek döngüsü)
    "The Meatball": {"dmg": 34, "use": 45, "proj": 1.2, "cls": "Melee", "pierce": 1.25, "adam_ex": True},  # TAHMİN proj (fırlat-çek döngüsü)
    "Flamarang": {"dmg": 49, "use": 20, "proj": 0.9, "cls": "Melee", "pierce": 1.15},  # ÖLÇÜM
    "Bee Keeper": {"dmg": 30, "use": 19, "proj": 1.0, "cls": "Melee", "homing": 0.3, "pierce": 1.15},  # KOD: savuruş başına 1 temas; TAHMİN
    "Muramasa": {"dmg": 24, "use": 17, "proj": 1.0, "cls": "Melee", "pierce": 1.05, "adam_ex": True},  # KOD: savuruş başına 1 temas; TAHMİN
    "Blue Moon": {"dmg": 54, "use": 45, "proj": 1.2, "cls": "Melee", "pierce": 1.35, "adam_ex": True},  # TAHMİN proj (fırlat-çek döngüsü)
    "Cascade": {"dmg": 27, "use": 10, "proj": 0.63, "cls": "Melee", "pierce": 1.25, "adam_ex": True},  # ÖLÇÜM
    "Lucy the Axe": {"dmg": 27, "use": 14, "proj": 1.0, "cls": "Melee", "crit": 0.14, "pierce": 1.05, "et_dmg": 1.2, "adam_ex": True},  # KOD: savuruş başına 1 temas; TAHMİN
    "The Undertaker": {"dmg": 19, "use": 20, "proj": 1.0, "cls": "Ranged", "ammo": 8, "et_spd": 0.75},  # ÖLÇÜM
    "Handgun": {"dmg": 26, "use": 15, "proj": 0.99, "cls": "Ranged", "ammo": 8, "et_dmg": 0.85},  # ÖLÇÜM
    "Quad-Barrel Shotgun": {"dmg": 14, "use": 55, "proj": 7.82, "cls": "Ranged", "ammo": 8, "pierce": 1.05},  # ÖLÇÜM
    "Blowgun": {"dmg": 27, "use": 35, "proj": 1.0, "cls": "Ranged", "ammo": 10},  # ÖLÇÜM
    "Sandgun": {"dmg": 30, "use": 16, "proj": 1.4, "cls": "Ranged"},  # ÖLÇÜM
    "Blood Rain Bow": {"dmg": 14, "use": 19, "proj": 1.6, "cls": "Ranged", "ammo": 10, "pierce": 1.1},  # ÖLÇÜM
    "Pew-matic Horn": {"dmg": 20, "use": 15, "proj": 1.47, "cls": "Ranged", "ammo": 8, "et_dmg": 1.1},  # ÖLÇÜM
    "Thunder Zapper": {"dmg": 20, "use": 17, "proj": 1.04, "cls": "Magic", "mana": 7},  # ÖLÇÜM
    "Razorleaf Staff": {"dmg": 20, "use": 60, "proj": 2.5, "cls": "Magic", "mana": 14, "pierce": 1.3},  # KOD: SquirrelWorkshop/Items/RazorleafStaff.cs; TAHMİN proj/pierce
    "Ruby Staff": {"dmg": 21, "use": 28, "proj": 1.73, "cls": "Magic", "mana": 7, "pierce": 1.1, "et_dmg": 0.76},  # ÖLÇÜM; EModeGlobalProjectile.cs
    "Emerald Staff": {"dmg": 19, "use": 32, "proj": 1.78, "cls": "Magic", "mana": 6, "pierce": 1.2, "et_dmg": 1.4, "et_spd": 0.75},  # ÖLÇÜM
    "Crimson Rod": {"dmg": 12, "use": 10, "proj": 0.58, "cls": "Magic", "pierce": 1.3, "adam_ex": True},  # ÖLÇÜM
    "Gray Zapinator": {"dmg": 42, "use": 36, "proj": 1.6, "cls": "Magic", "mana": 16, "pierce": 1.2},  # ÖLÇÜM
    "Bee Gun": {"dmg": 9, "use": 12, "proj": 1.75, "cls": "Magic", "mana": 5, "homing": 0.85, "pierce": 1.1},  # ÖLÇÜM
    "Magic Missile": {"dmg": 35, "use": 22, "proj": 0.98, "cls": "Magic", "mana": 14, "homing": 0.3},  # ÖLÇÜM
    "Aqua Scepter": {"dmg": 27, "use": 8, "proj": 0.66, "cls": "Magic", "mana": 7, "pierce": 1.3},  # ÖLÇÜM
    "Book of Skulls": {"dmg": 29, "use": 26, "proj": 2.77, "cls": "Magic", "mana": 18, "homing": 0.7, "pierce": 1.15},  # ÖLÇÜM
    "Flamelash": {"dmg": 32, "use": 30, "proj": 2.03, "cls": "Magic", "mana": 21, "homing": 0.3, "pierce": 1.2, "et_dmg": 1.2},  # ÖLÇÜM
    "Weather Pain": {"dmg": 13, "use": 25, "proj": 0.89, "cls": "Magic", "mana": 30, "homing": 0.5, "pierce": 1.3, "apen": 10.0, "et_spd": 2.5, "adam_ex": True},  # ÖLÇÜM
    "Slime Staff": {"dmg": 8, "use": 30.0, "proj": 1.0, "cls": "Summon", "homing": 0.7, "adam_ex": True, "minion": True, "rare": True, "cap": 5.0},  # TAHMİN sürü hızı
    "Breaker Blade": {"dmg": 70, "use": 35, "proj": 1.0, "cls": "Melee", "pierce": 1.05, "adam_ex": True},  # KOD: savuruş başına 1 temas; TAHMİN
    "Fetid Baghnakhs": {"dmg": 60, "use": 7, "proj": 1.0, "cls": "Melee", "adam_ex": True},  # KOD: savuruş başına 1 temas; TAHMİN
    "Dao of Pow": {"dmg": 100, "use": 45, "proj": 1.2, "cls": "Melee", "pierce": 1.4, "adam_ex": True},  # TAHMİN proj (fırlat-çek döngüsü)
    "Sergeant United Shield": {"dmg": 80, "use": 36, "proj": 0.98, "cls": "Melee", "homing": 0.2, "pierce": 1.35, "et_dmg": 1.3},  # ÖLÇÜM
    "Amarok": {"dmg": 43, "use": 10, "proj": 0.65, "cls": "Melee", "pierce": 1.2, "adam_ex": True},  # ÖLÇÜM
    "Hel-Fire": {"dmg": 41, "use": 10, "proj": 0.72, "cls": "Melee", "pierce": 1.2, "adam_ex": True},  # ÖLÇÜM
    "Ice Sickle": {"dmg": 50, "use": 25, "proj": 1.96, "cls": "Melee", "pierce": 1.4},  # ÖLÇÜM
    "Yelets": {"dmg": 60, "use": 10, "proj": 0.8, "cls": "Melee", "pierce": 1.2, "adam_ex": True},  # ÖLÇÜM
    "Excalibur": {"dmg": 72, "use": 20, "proj": 0.92, "cls": "Melee", "pierce": 1.3, "adam_ex": True},  # ÖLÇÜM
    "Light Discs": {"dmg": 60, "use": 14, "proj": 1.04, "cls": "Melee", "pierce": 1.25},  # ÖLÇÜM
    "Clockwork Assault Rifle": {"dmg": 17, "use": 26, "proj": 3.05, "cls": "Ranged", "ammo": 9},  # ÖLÇÜM
    "Uzi": {"dmg": 30, "use": 9, "proj": 1.0, "cls": "Ranged", "ammo": 9},  # ÖLÇÜM
    "Shotgun": {"dmg": 24, "use": 45, "proj": 4.55, "cls": "Ranged", "ammo": 9, "pierce": 1.05},  # ÖLÇÜM
    "Gatligator": {"dmg": 21, "use": 7, "proj": 1.0, "cls": "Ranged", "ammo": 9},  # ÖLÇÜM
    "Flamethrower": {"dmg": 35, "use": 6, "proj": 0.89, "cls": "Ranged", "pierce": 1.5, "apen": 15.0},  # ÖLÇÜM
    "Hallowed Repeater": {"dmg": 50, "use": 17, "proj": 1.42, "cls": "Ranged", "ammo": 13, "pierce": 1.3},  # ÖLÇÜM
    "Phantom Phoenix": {"dmg": 32, "use": 18, "proj": 2.62, "cls": "Ranged", "ammo": 13, "pierce": 1.4},  # ÖLÇÜM
    "Laser Rifle": {"dmg": 29, "use": 12, "proj": 1.02, "cls": "Magic", "mana": 8, "pierce": 1.2},  # ÖLÇÜM
    "Life Drain": {"dmg": 35, "use": 12, "proj": 0.97, "cls": "Magic", "mana": 10, "pierce": 1.4},  # ÖLÇÜM
    "Cursed Flames": {"dmg": 55, "use": 15, "proj": 1.67, "cls": "Magic", "mana": 9, "pierce": 1.2},  # ÖLÇÜM
    "Crystal Storm": {"dmg": 32, "use": 7, "proj": 1.01, "cls": "Magic", "mana": 5},  # ÖLÇÜM
    "Frost Staff": {"dmg": 46, "use": 12, "proj": 1.06, "cls": "Magic", "mana": 12, "pierce": 1.1},  # ÖLÇÜM
    "Medusa Head": {"dmg": 40, "use": 30, "proj": 1.67, "cls": "Magic", "mana": 15, "homing": 0.6, "pierce": 1.2, "et_dmg": 2.25},  # ÖLÇÜM
    "Unholy Trident": {"dmg": 88, "use": 17, "proj": 1.14, "cls": "Magic", "mana": 19, "pierce": 1.35},  # ÖLÇÜM
    "Rainbow Rod": {"dmg": 50, "use": 25, "proj": 3.02, "cls": "Magic", "mana": 21, "homing": 0.35, "pierce": 1.25, "et_dmg": 1.2},  # ÖLÇÜM
    "Magical Harp": {"dmg": 42, "use": 12, "proj": 1.1, "cls": "Magic", "mana": 5, "pierce": 1.35},  # TAHMİN proj
    "Spider Staff": {"dmg": 26, "use": 30.0, "proj": 1.0, "cls": "Summon", "homing": 0.75, "adam_ex": True, "minion": True, "cap": 6.0},  # TAHMİN sürü hızı
    "Queen Spider Staff": {"dmg": 26, "use": 23.08, "proj": 1.0, "cls": "Summon", "homing": 0.6, "pierce": 1.1, "adam_ex": True, "minion": True, "sentry": True},  # ÖLÇÜM
    # Old One's Army sentries, sold by the Tavernkeep. Lightning Aura is missing: it never hits in the headless run (DOĞRULANMADI)
    "Ballista Rod": {"dmg": 30, "use": 187.5, "proj": 1.0, "cls": "Summon", "homing": 0.6, "adam_ex": True, "minion": True, "sentry": True},  # ÖLÇÜM
    "Ballista Cane": {"dmg": 74, "use": 187.5, "proj": 1.0, "cls": "Summon", "homing": 0.6, "adam_ex": True, "minion": True, "sentry": True},  # ÖLÇÜM
    "Ballista Staff": {"dmg": 156, "use": 187.5, "proj": 1.0, "cls": "Summon", "homing": 0.6, "adam_ex": True, "minion": True, "sentry": True},  # ÖLÇÜM
    "Flameburst Rod": {"dmg": 17, "use": 113, "proj": 1.0, "cls": "Summon", "homing": 0.6, "adam_ex": True, "minion": True, "sentry": True},  # ÖLÇÜM
    "Flameburst Cane": {"dmg": 42, "use": 113, "proj": 1.0, "cls": "Summon", "homing": 0.6, "adam_ex": True, "minion": True, "sentry": True},  # ÖLÇÜM
    "Flameburst Staff": {"dmg": 88, "use": 95, "proj": 1.0, "cls": "Summon", "homing": 0.6, "adam_ex": True, "minion": True, "sentry": True},  # ÖLÇÜM
    "Explosive Trap Rod": {"dmg": 24, "use": 88.2, "proj": 0.35, "cls": "Summon", "homing": 0.1, "adam_ex": True, "minion": True, "sentry": True},  # ÖLÇÜM; proj TAHMİN: boss menzilde kaldığı sürece
    "Explosive Trap Cane": {"dmg": 59, "use": 88.2, "proj": 0.35, "cls": "Summon", "homing": 0.1, "adam_ex": True, "minion": True, "sentry": True},  # ÖLÇÜM; proj TAHMİN: boss menzilde kaldığı sürece
    "Explosive Trap Staff": {"dmg": 126, "use": 88.2, "proj": 0.35, "cls": "Summon", "homing": 0.1, "adam_ex": True, "minion": True, "sentry": True},  # ÖLÇÜM; proj TAHMİN: boss menzilde kaldığı sürece
    "Pirate Staff": {"dmg": 40, "use": 46.15, "proj": 1.0, "cls": "Summon", "homing": 0.7, "adam_ex": True, "minion": True, "cap": 4.0},  # ÖLÇÜM
    "Optic Staff": {"dmg": 24, "use": 36.36, "proj": 1.0, "cls": "Summon", "homing": 0.9, "adam_ex": True, "minion": True, "slots": 0.5, "cap": 6.0},  # ÖLÇÜM
    "The Eye of Cthulhu": {"dmg": 115, "use": 10, "proj": 0.96, "cls": "Melee", "pierce": 1.25, "adam_ex": True},  # ÖLÇÜM
    "Kraken": {"dmg": 95, "use": 10, "proj": 0.93, "cls": "Melee", "crit": 0.14, "pierce": 1.25, "adam_ex": True},  # ÖLÇÜM
    "Paladin's Hammer": {"dmg": 90, "use": 15, "proj": 0.92, "cls": "Melee", "pierce": 1.35, "et_dmg": 1.3},  # ÖLÇÜM
    "Flower Pow": {"dmg": 130, "use": 40, "proj": 1.4, "cls": "Melee", "homing": 0.2, "pierce": 1.3, "et_dmg": 1.25, "adam_ex": True},  # TAHMİN proj (fırlat-çek döngüsü)
    "Scourge of the Corruptor": {"dmg": 70, "use": 20, "proj": 3.42, "cls": "Melee", "homing": 0.6, "pierce": 1.25},  # ÖLÇÜM
    "The Horseman's Blade": {"dmg": 150, "use": 26, "proj": 1.49, "cls": "Melee", "homing": 0.2, "pierce": 1.3, "adam_ex": True},  # ÖLÇÜM
    "Christmas Tree Sword": {"dmg": 86, "use": 22, "proj": 3.09, "cls": "Melee", "pierce": 1.15},  # ÖLÇÜM
    "North Pole": {"dmg": 80, "use": 30, "proj": 2.64, "cls": "Melee", "pierce": 1.4, "et_dmg": 1.19, "adam_ex": True},  # ÖLÇÜM; et_dmg TAHMİN: KOD SpearRework.cs, Eternity'de savuruşta tek vuruş 1.5x
    "Possessed Hatchet": {"dmg": 80, "use": 14, "proj": 1.02, "cls": "Melee", "homing": 0.8, "pierce": 1.2, "et_dmg": 1.3},  # ÖLÇÜM
    "Golem Fist": {"dmg": 90, "use": 24, "proj": 1.74, "cls": "Melee", "pierce": 1.05, "et_dmg": 1.7},  # ÖLÇÜM
    "Flying Dragon": {"dmg": 180, "use": 19, "proj": 1.09, "cls": "Melee", "pierce": 1.4},  # ÖLÇÜM
    "Sky Dragon's Fury": {"dmg": 140, "use": 30, "proj": 3.81, "cls": "Melee", "pierce": 1.4, "adam_ex": True},  # ÖLÇÜM
    "Flairon": {"dmg": 66, "use": 20, "proj": 4.31, "cls": "Melee", "homing": 0.6, "pierce": 1.2, "adam_ex": True},  # ÖLÇÜM
    "Starlight": {"dmg": 80, "use": 4, "proj": 0.8, "cls": "Melee", "crit": 0.14, "pierce": 1.3, "adam_ex": True},  # ÖLÇÜM
    "Venus Magnum": {"dmg": 50, "use": 9, "proj": 1.0, "cls": "Ranged", "ammo": 13},  # ÖLÇÜM
    "Tactical Shotgun": {"dmg": 29, "use": 34, "proj": 5.97, "cls": "Ranged", "ammo": 13, "pierce": 1.05, "et_dmg": 1.2},  # ÖLÇÜM
    "Sniper Rifle": {"dmg": 185, "use": 36, "proj": 1.08, "cls": "Ranged", "crit": 0.29, "ammo": 13, "et_dmg": 1.35},  # ÖLÇÜM
    "Rocket Launcher": {"dmg": 55, "use": 30, "proj": 2.0, "cls": "Ranged", "ammo": 65, "pierce": 1.35, "et_dmg": 1.2},  # ÖLÇÜM
    "Stake Launcher": {"dmg": 75, "use": 12, "proj": 1.0, "cls": "Ranged", "crit": 0.14, "ammo": 25, "pierce": 1.45, "et_dmg": 1.3},  # ÖLÇÜM
    "Candy Corn Rifle": {"dmg": 44, "use": 9, "proj": 1.25, "cls": "Ranged", "crit": 0.1, "ammo": 9, "pierce": 1.2, "et_dmg": 1.5},  # ÖLÇÜM
    "Piranha Gun": {"dmg": 38, "use": 14, "proj": 3.07, "cls": "Ranged", "homing": 0.8, "adam_ex": True},  # ÖLÇÜM
    "Pulse Bow": {"dmg": 80, "use": 20, "proj": 1.06, "cls": "Ranged", "crit": 0.11, "ammo": 13, "pierce": 1.5},  # ÖLÇÜM
    "Stynger": {"dmg": 45, "use": 22, "proj": 2.94, "cls": "Ranged", "ammo": 17, "pierce": 1.4, "et_dmg": 1.5},  # ÖLÇÜM
    "Celebration": {"dmg": 25, "use": 30, "proj": 2.04, "cls": "Ranged", "ammo": 65, "pierce": 1.3, "et_spd": 1.3},  # ÖLÇÜM
    "Electrosphere Launcher": {"dmg": 40, "use": 12, "proj": 1.38, "cls": "Ranged", "ammo": 65, "pierce": 1.5},  # ÖLÇÜM
    "Aerial Bane": {"dmg": 39, "use": 30, "proj": 8.32, "cls": "Ranged", "crit": 0.07, "ammo": 13, "pierce": 1.4, "et_dmg": 0.767},  # ÖLÇÜM
    "Nettle Burst": {"dmg": 35, "use": 25, "proj": 2.51, "cls": "Magic", "mana": 12, "pierce": 1.6, "apen": 10.0, "et_dmg": 1.5},  # ÖLÇÜM
    "Leaf Blower": {"dmg": 48, "use": 7, "proj": 1.02, "cls": "Magic", "mana": 5},  # ÖLÇÜM
    "Wasp Gun": {"dmg": 31, "use": 18, "proj": 2.67, "cls": "Magic", "mana": 10, "homing": 0.85, "pierce": 1.1, "apen": 10.0},  # ÖLÇÜM
    "Magnet Sphere": {"dmg": 48, "use": 20, "proj": 1.63, "cls": "Magic", "mana": 14, "homing": 0.8, "pierce": 1.2},  # ÖLÇÜM
    "Spectre Staff": {"dmg": 65, "use": 24, "proj": 2.92, "cls": "Magic", "mana": 15, "homing": 1.0, "pierce": 1.1, "et_dmg": 0.7},  # ÖLÇÜM
    "Shadowbeam Staff": {"dmg": 80, "use": 15, "proj": 0.96, "cls": "Magic", "mana": 7, "pierce": 1.5},  # ÖLÇÜM
    "Inferno Fork": {"dmg": 70, "use": 30, "proj": 3.11, "cls": "Magic", "mana": 18, "pierce": 1.6},  # ÖLÇÜM
    "Toxic Flask": {"dmg": 52, "use": 45, "proj": 5.42, "cls": "Magic", "mana": 30, "pierce": 1.7, "et_dmg": 1.2},  # ÖLÇÜM
    "Bat Scepter": {"dmg": 45, "use": 12, "proj": 2.54, "cls": "Magic", "mana": 6, "homing": 0.9, "et_dmg": 0.8},  # ÖLÇÜM
    "Rainbow Gun": {"dmg": 45, "use": 10, "proj": 0.89, "cls": "Magic", "pierce": 1.7, "adam_ex": True},  # ÖLÇÜM
    "Heat Ray": {"dmg": 90, "use": 10, "proj": 1.01, "cls": "Magic", "mana": 8},  # ÖLÇÜM
    "Charged Blaster Cannon": {"dmg": 100, "use": 10, "proj": 1.21, "cls": "Magic", "mana": 14, "pierce": 1.5, "et_dmg": 0.8},  # ÖLÇÜM
    "Bubble Gun": {"dmg": 70, "use": 9, "proj": 2.86, "cls": "Magic", "mana": 5},  # ÖLÇÜM
    "Nightglow": {"dmg": 50, "use": 36, "proj": 9.78, "cls": "Magic", "mana": 23, "homing": 1.0, "pierce": 1.2},  # ÖLÇÜM
    "Pygmy Staff": {"dmg": 40, "use": 31.58, "proj": 1.0, "cls": "Summon", "homing": 0.75, "pierce": 1.05, "adam_ex": True, "minion": True},  # ÖLÇÜM
    "Deadly Sphere Staff": {"dmg": 40, "use": 23.08, "proj": 1.0, "cls": "Summon", "homing": 0.9, "pierce": 1.1, "adam_ex": True, "minion": True},  # ÖLÇÜM
    "Staff of the Frost Hydra": {"dmg": 100, "use": 120.0, "proj": 1.0, "cls": "Summon", "homing": 0.6, "pierce": 1.1, "adam_ex": True, "minion": True, "sentry": True},  # ÖLÇÜM
    "Tempest Staff": {"dmg": 50, "use": 30.0, "proj": 1.0, "cls": "Summon", "homing": 0.9, "adam_ex": True, "minion": True},  # ÖLÇÜM
    "Terrarian": {"dmg": 190, "use": 10, "proj": 1.91, "cls": "Melee", "crit": 0.14, "homing": 0.5, "pierce": 1.3, "adam_ex": True},  # ÖLÇÜM
    "Meowmere": {"dmg": 200, "use": 13, "proj": 1.96, "cls": "Melee", "pierce": 1.4},  # ÖLÇÜM
    "Celebration Mk2": {"dmg": 50, "use": 8, "proj": 2.59, "cls": "Ranged", "ammo": 65, "homing": 0.1, "pierce": 1.4},  # ÖLÇÜM
    "Lunar Portal Staff": {"dmg": 100, "use": 10.0, "proj": 1.0, "cls": "Summon", "homing": 0.8, "pierce": 1.5, "et_dmg": 0.5, "adam_ex": True, "minion": True, "sentry": True},  # ÖLÇÜM
    "Rainbow Crystal Staff": {"dmg": 130, "use": 16.22, "proj": 1.0, "cls": "Summon", "homing": 0.85, "pierce": 1.2, "et_dmg": 0.4, "adam_ex": True, "minion": True, "sentry": True},  # ÖLÇÜM
    "Leather Whip": {"dmg": 14, "use": 30, "proj": 1.0, "cls": "Summon", "adam_ex": True, "whip": True, "tag": 4},  # KOD
    # v5: Fargo weapons that were missing
    "Splintering Chainsaw": {"dmg": 15, "use": 15, "proj": 1.3, "cls": "Melee", "pierce": 1.2, "adam_ex": True},  # KOD: Items/Weapons/Challengers/TreeChainsaw.cs; TAHMİN proj/homing/pierce
    "Acorn Cannon": {"dmg": 18, "use": 24, "proj": 1.0, "cls": "Ranged", "pierce": 1.1},  # KOD: Items/Weapons/Challengers/AcornCannon.cs; TAHMİN proj/homing/pierce
    "Boreal Staff": {"dmg": 12, "use": 36, "proj": 2.2, "cls": "Magic", "mana": 9},  # KOD: Items/Weapons/Challengers/SnowballStaff.cs; TAHMİN proj/homing/pierce
    "Dynamite Squirrel Staff": {"dmg": 8, "use": 22, "proj": 0.95, "cls": "Summon", "homing": 0.7, "adam_ex": True, "minion": True},  # KOD: Items/Weapons/Challengers/KamikazeSquirrelStaff.cs + Projectiles/Weapons/Minions/DynamiteSquirrel.cs; TAHMİN proj/homing/pierce
    "Slime King's Slasher": {"dmg": 35, "use": 33, "proj": 1.0, "cls": "Melee", "pierce": 1.3, "adam_ex": True},  # KOD: Items/Weapons/BossDrops/SlimeKingsSlasher.cs; TAHMİN proj/homing/pierce
    "Ommatophore Staff": {"dmg": 38, "use": 45, "proj": 1.9, "cls": "Magic", "mana": 20, "homing": 0.4, "pierce": 1.4},  # KOD: Items/Weapons/Escarghost/OmmatophoreStaff.cs + SpiritShotFriendly.cs; TAHMİN proj/homing/pierce
    "Organ Pile": {"dmg": 16, "use": 69, "proj": 1.0, "cls": "Summon", "homing": 0.5, "pierce": 1.1, "adam_ex": True, "minion": True},  # KOD: Items/Weapons/Escarghost/OrganPile.cs + Projectiles/Weapons/Minions/OrganPileMinions.cs; TAHMİN proj/homing/pierce
    "Desert Eagle": {"dmg": 25, "use": 50.6, "proj": 1.25, "cls": "Ranged", "ammo": 8},  # KOD: Items/Weapons/Tyrantlion/DesertEagle.cs; TAHMİN proj/homing/pierce
    "Mantis Blade": {"dmg": 45, "use": 36, "proj": 1.0, "cls": "Melee", "pierce": 1.3, "adam_ex": True},  # KOD: Items/Weapons/Tyrantlion/MantisBlade.cs; TAHMİN proj/homing/pierce
    "Gilded Sceptre": {"dmg": 13, "use": 7, "proj": 0.65, "cls": "Magic", "mana": 4, "homing": 0.8},  # KOD: Bosses/CursedCoffin/Drops/GildedSceptre.cs; TAHMİN proj/homing/pierce
    "Sisyphean Gauntlet": {"dmg": 70, "use": 100, "proj": 1.1, "cls": "Melee", "pierce": 1.2, "adam_ex": True},  # KOD: Bosses/CursedCoffin/Drops/SisypheanFist.cs; TAHMİN proj/homing/pierce
    "Spirit Longbow": {"dmg": 45, "use": 74, "proj": 1.6, "cls": "Ranged", "ammo": 10, "homing": 0.15, "pierce": 1.45},  # KOD: Bosses/CursedCoffin/Drops/SpiritLongbow.cs; TAHMİN proj/homing/pierce
    "Nekhakha": {"dmg": 10, "use": 40, "proj": 3.5, "cls": "Summon", "pierce": 1.2, "adam_ex": True, "whip": True, "tag": 0},  # KOD: Bosses/CursedCoffin/Drops/EgyptianFlail.cs; TAHMİN proj/homing/pierce
    "The Blastbiter": {"dmg": 30, "use": 25, "proj": 1.3, "cls": "Ranged", "pierce": 1.2},  # KOD: Items/Weapons/BossDrops/Blastbiter.cs; TAHMİN proj/homing/pierce
    "Mind Break": {"dmg": 14, "use": 90, "proj": 1.0, "cls": "Summon", "homing": 0.9, "adam_ex": True, "minion": True},  # KOD: Items/Weapons/BossDrops/BrainStaff.cs + CreeperMinion.cs; TAHMİN proj/homing/pierce
    "Bursting Bulb": {"dmg": 28, "use": 45, "proj": 1.9, "cls": "Magic", "mana": 20, "pierce": 1.5},  # KOD: Bosses/DragonSnatcher/Drops/BurstingBulb.cs; TAHMİN proj/homing/pierce
    "Jade Dragon": {"dmg": 12, "use": 6, "proj": 0.9, "cls": "Ranged", "pierce": 1.5, "apen": 3},  # KOD: Bosses/DragonSnatcher/Drops/JadeDragon.cs; TAHMİN proj/homing/pierce
    "Lightning Glaive": {"dmg": 16, "use": 95, "proj": 9.0, "cls": "Melee", "homing": 0.3, "pierce": 1.5, "apen": 4, "adam_ex": True},  # KOD: Items/Weapons/Challengers/TheLightningRod.cs + Misc/GlaiveLightning.cs; TAHMİN proj/homing/pierce
    "Silver Skewer": {"dmg": 52, "use": 100, "proj": 1.25, "cls": "Melee", "adam_ex": True},  # KOD: Items/Weapons/Misc/SilverSkewer.cs + Projectiles/Weapons/Misc/SilverSkewerProj.cs; TAHMİN proj/homing/pierce
    "Rocksong": {"dmg": 18, "use": 30, "proj": 1.6, "cls": "Magic", "mana": 10},  # KOD: Items/Weapons/Misc/Rocksong.cs; TAHMİN proj/homing/pierce
    "Death Bloom": {"dmg": 11, "use": 32, "proj": 0.35, "cls": "Summon", "homing": 0.1, "pierce": 1.1, "adam_ex": True, "minion": True, "sentry": True},  # KOD: Items/Weapons/Misc/DeathBloom.cs + Projectiles/Weapons/Misc/CorpseFlower.cs; TAHMİN proj/homing/pierce
    "Rolling Cactus Staff": {"dmg": 20, "use": 40, "proj": 2.1, "cls": "Magic", "mana": 14, "pierce": 1.3},  # KOD: Items/Weapons/Misc/CactusStaff.cs + CactusBall.cs; TAHMİN proj/homing/pierce
    "Vineslinger": {"dmg": 80, "use": 50, "proj": 2.6, "cls": "Melee", "homing": 0.2, "pierce": 1.5, "adam_ex": True},  # KOD: Items/Weapons/Misc/Vineslinger.cs + Projectiles/JungleMimic/VineslingerBall.cs; TAHMİN proj/homing/pierce
    "Mahoguny": {"dmg": 59, "use": 33, "proj": 2.1, "cls": "Ranged", "pierce": 1.2},  # KOD: Items/Weapons/Misc/Mahoguny.cs + Projectiles/JungleMimic/*; TAHMİN proj/homing/pierce
    "Overgrown Key": {"dmg": 47, "use": 28, "proj": 1.0, "cls": "Summon", "homing": 0.6, "pierce": 1.2, "adam_ex": True, "minion": True, "slots": 2},  # KOD: Items/Weapons/Misc/OvergrownKey.cs + Projectiles/JungleMimic/JungleMimicSummon.cs; TAHMİN proj/homing/pierce
    "Hive Staff": {"dmg": 26, "use": 60, "proj": 0.4, "cls": "Summon", "pierce": 1.3, "apen": 99, "adam_ex": True, "dot": True, "minion": True, "sentry": True},  # KOD: Items/Weapons/BossDrops/HiveStaff.cs + HiveSentry.cs, Buffs/HiveDamageBuff.cs; TAHMİN proj/homing/pierce
    "The Small Sting": {"dmg": 30, "use": 36, "proj": 1.3, "cls": "Ranged", "crit": 0.14, "ammo": 10},  # KOD: Items/Weapons/BossDrops/TheSmallSting.cs + SmallStinger.cs; TAHMİN proj/homing/pierce
    "The Bone Zone": {"dmg": 32, "use": 24, "proj": 1.5, "cls": "Ranged", "pierce": 1.2},  # KOD: Items/Weapons/BossDrops/BoneZone.cs + Bonez.cs; TAHMİN proj/homing/pierce
    "Dark Tome": {"dmg": 16, "use": 175, "proj": 18.0, "cls": "Magic", "mana": 90},  # KOD: Items/Weapons/BossDrops/DarkTome.cs + Tome.cs; TAHMİN proj/homing/pierce
    "Flesh Hand": {"dmg": 45, "use": 152, "proj": 10.5, "cls": "Magic", "mana": 70, "homing": 0.4, "pierce": 1.3},  # KOD: Items/Weapons/BossDrops/FleshHand.cs + FleshHandHeld/Hungry/Laser.cs; TAHMİN proj/homing/pierce; FleshHandHeld.cs
    "Captain's Handcannon": {"dmg": 20, "use": 9, "proj": 1.0, "cls": "Ranged", "ammo": 10, "pierce": 1.15},  # KOD: Items/Weapons/Misc/CaptainsHandcannon.cs + Cannonball.cs; TAHMİN proj/homing/pierce
    "The Pirate Canon": {"dmg": 85, "use": 40, "proj": 0.95, "cls": "Magic", "mana": 20, "crit": 0.12, "pierce": 1.2},  # KOD: Items/Weapons/Misc/PirateCanon.cs + Silver/GoldCannonball.cs; TAHMİN proj/homing/pierce
    "Slime Queen's Scepter": {"dmg": 34, "use": 41, "proj": 1.0, "cls": "Summon", "homing": 0.7, "pierce": 1.3, "adam_ex": True, "minion": True},  # KOD: Items/Weapons/BossDrops/SlimeQueenScepter.cs + GelatinMinion.cs; TAHMİN proj/homing/pierce
    "The Baron's Tusk": {"dmg": 70, "use": 30, "proj": 4.3, "cls": "Melee", "crit": 0.0, "pierce": 1.2, "adam_ex": True},  # KOD: Items/Weapons/Challengers/TheBaronsTusk.cs + BaronTuskShrapnel.cs; TAHMİN proj/homing/pierce
    "Naval Rustrifle": {"dmg": 232, "use": 59, "proj": 0.9, "cls": "Ranged", "crit": 1.0, "ammo": 26, "pierce": 1.3},  # KOD: Items/Weapons/Challengers/NavalRustrifle.cs; TAHMİN proj/homing/pierce
    "Rose Tinted Visor": {"dmg": 158, "use": 290, "proj": 5.7, "cls": "Magic", "mana": 132, "crit": 1.0},  # KOD: Items/Weapons/Challengers/RoseTintedVisor.cs + Projectiles/Deathrays/RoseTintedVisorDeathray.cs; TAHMİN proj/homing/pierce
    "Decrepit Airstrike Remote": {"dmg": 250, "use": 183, "proj": 0.9, "cls": "Summon", "pierce": 1.3},  # KOD: Items/Weapons/Challengers/DecrepitAirstrikeRemote.cs + DecrepitAirstrike*.cs; TAHMİN proj/homing/pierce
    "Destroyer Gun": {"dmg": 42, "use": 70, "proj": 5.0, "cls": "Summon", "homing": 0.4, "pierce": 1.4, "adam_ex": True},  # KOD: Items/Weapons/BossDrops/DestroyerGun.cs + DestroyerHead/Body/Tail.cs; TAHMİN proj/homing/pierce
    "Voltaic Chain": {"dmg": 69, "use": 35, "proj": 2.3, "cls": "Summon", "homing": 0.2, "pierce": 1.4, "adam_ex": True, "whip": True, "tag": 0},  # KOD: Items/Weapons/BossDrops/ElectricWhip.cs + ElectricWhipProj.cs/ElectricWhipLightning.cs; TAHMİN proj/homing/pierce
    "Tail Whip": {"dmg": 12, "use": 20, "proj": 1.0, "cls": "Summon", "adam_ex": True, "whip": True, "tag": 5},  # KOD: SquirrelWorkshop/Items/TailWhip.cs; TAHMİN proj/homing/pierce
    "The Destroyer Whip": {"dmg": 1110, "use": 45, "proj": 2.5, "cls": "Summon", "homing": 0.2, "pierce": 1.6, "adam_ex": True, "whip": True, "tag": 25, "tag_crit": 0.1},  # KOD: Items/Weapons/SwarmDrops/TheDestroyer.cs + TheDestroyerProj.cs; TAHMİN proj/homing/pierce
    "Enchanted Lifeblade": {"dmg": 250, "use": 53, "proj": 1.0, "cls": "Melee", "homing": 0.45, "pierce": 1.35, "adam_ex": True},  # KOD: Items/Weapons/Lifelight/EnchantedLifeblade.cs; TAHMİN proj/homing/pierce
    "Crystalline Congregation": {"dmg": 40, "use": 9, "proj": 1.6, "cls": "Magic", "mana": 7, "homing": 0.5, "pierce": 1.1},  # KOD: Items/Weapons/Lifelight/CrystallineCongregation.cs; TAHMİN proj/homing/pierce
    "Lightslinger": {"dmg": 22, "use": 6, "proj": 1.4, "cls": "Ranged", "ammo": 12, "pierce": 1.2},  # KOD: Items/Weapons/Lifelight/Lightslinger.cs; TAHMİN proj/homing/pierce
    "Expixive Staff": {"dmg": 22, "use": 31, "proj": 2.3, "cls": "Summon", "homing": 0.85, "adam_ex": True, "minion": True},  # KOD: Items/Weapons/Lifelight/KamikazePixieStaff.cs; TAHMİN proj/homing/pierce
    "The Rockslide": {"dmg": 100, "use": 325, "proj": 18.5, "cls": "Magic", "mana": 150, "homing": 0.3, "pierce": 1.15},  # KOD: Items/Weapons/BossDrops/RockSlide.cs; TAHMİN proj/homing/pierce; RockslideRock.cs
    "Runeflame Staff": {"dmg": 38, "use": 32.5, "proj": 3.6, "cls": "Magic", "mana": 16},  # KOD: Items/Weapons/Misc/RuneWizardStaff.cs; TAHMİN proj/homing/pierce
    "Fish Stick": {"dmg": 120, "use": 16, "proj": 1.4, "cls": "Ranged", "homing": 0.15, "pierce": 1.15},  # KOD: Items/Weapons/BossDrops/FishStick.cs; TAHMİN proj/homing/pierce
    "Prisma Regalia": {"dmg": 210, "use": 36, "proj": 1.2, "cls": "Melee", "homing": 0.1, "pierce": 1.3, "adam_ex": True},  # KOD: Items/Weapons/BossDrops/PrismaRegalia.cs; TAHMİN proj/homing/pierce
    "Hell Zone": {"dmg": 85, "use": 4, "proj": 1.5, "cls": "Ranged", "pierce": 1.5},  # KOD: Items/Weapons/SwarmDrops/HellZone.cs; TAHMİN proj/homing/pierce
    "Rockeater Launcher": {"dmg": 344, "use": 20, "proj": 1.6, "cls": "Ranged"},  # KOD: Items/Weapons/SwarmDrops/EaterLauncher.cs; TAHMİN proj/homing/pierce
    # KOD: https://github.com/Fargowilta/FargowiltasSouls/blob/dev/Content/Patreon/Sasha/MissDrakovisFishingPole.cs, one item with four modes.
    # ÖLÇÜM of its projectile code; "dmg" already holds the mode multipliers (0.7 / 0.65 / 0.45 / 0.3)
    "Miss Drakovi's Fishing Pole - Melee": {"dmg": 280, "use": 15, "proj": 2.55, "cls": "Melee", "homing": 0.0, "no_prefix": True},
    "Miss Drakovi's Fishing Pole - Ranged": {"dmg": 260, "use": 60, "proj": 11.6, "cls": "Ranged", "ammo": 9, "homing": 0.0, "no_prefix": True},  # 9 bullets + crystal shards
    "Miss Drakovi's Fishing Pole - Magic": {"dmg": 180, "use": 25, "proj": 5.15, "cls": "Magic", "mana": 45, "homing": 0.0, "no_prefix": True},
    "Miss Drakovi's Fishing Pole - Minion": {"dmg": 108, "use": 33.7, "proj": 1.0, "cls": "Summon", "homing": 0.0, "adam_ex": True, "minion": True, "no_prefix": True},
    "Big Brain Buster": {"dmg": 200, "use": 68, "proj": 0.9, "cls": "Summon", "homing": 0.6, "adam_ex": True, "minion": True},  # KOD: Items/Weapons/SwarmDrops/BigBrainBuster.cs; TAHMİN proj/homing/pierce
    "Slime Slinging Slasher": {"dmg": 845, "use": 33, "proj": 1.6, "cls": "Melee", "pierce": 1.45, "adam_ex": True},  # KOD: Items/Weapons/SwarmDrops/SlimeSlingingSlasher.cs; TAHMİN proj/homing/pierce
    "The Regurgitator": {"dmg": 130, "use": 10, "proj": 2.8, "cls": "Magic", "mana": 20, "homing": 0.3, "pierce": 1.45},  # KOD: Items/Weapons/SwarmDrops/Regurgitator.cs; TAHMİN proj/homing/pierce
    "Twilight Compendium": {"dmg": 570, "use": 50, "proj": 2.8, "cls": "Magic", "mana": 70, "homing": 0.5, "pierce": 1.4},  # KOD: Items/Weapons/SwarmDrops/TwilightTome.cs; TAHMİN proj/homing/pierce
    "Destruction Cannon": {"dmg": 275, "use": 70, "proj": 6.0, "cls": "Summon", "homing": 0.5, "pierce": 1.4, "adam_ex": True, "slots": 0},  # KOD: Items/Weapons/SwarmDrops/DestructionCannon.cs; TAHMİN proj/homing/pierce
    "The Landslide": {"dmg": 420, "use": 60, "proj": 7.0, "cls": "Magic", "mana": 24, "homing": 0.7, "pierce": 1.3},  # KOD: Items/Weapons/SwarmDrops/Landslide.cs; TAHMİN proj/homing/pierce
    "Umbra Regalia": {"dmg": 480, "use": 27, "proj": 1.5, "cls": "Melee", "homing": 0.2, "pierce": 1.3, "adam_ex": True},  # KOD: Items/Weapons/SwarmDrops/UmbraRegalia.cs; TAHMİN proj/homing/pierce
}


# Armor DB: defense, dr, dmg, crit, atk_spd, minions, regen, dodge, mobility, graze, hp
ARMOR_DB: Dict[str, Dict[str, object]] = {
    # Vanilla rows: OYUN (Player.GrabArmorBonuses / UpdateArmorSets of tModLoader.dll, full set with set bonus).
    # by_cls: sets with one helmet per class; each entry already includes the bonuses of the body and legs.
    # all_cls: the part of those that the body and legs give to every class (OYUN, measured without a helmet).
    # Pre-Hardmode
    "Platinum Armor": {"def": 20},
    "Gladiator Armor":         {"def": 16, "kb_imm": 1.0},
    "Ninja Armor": {"def": 9, "crit": 0.09, "mobility": 0.4},
    "Shadow Armor": {"def": 19, "crit": 0.15},  # KOD: +%15 kritik seti
    "Meteor Armor": {"def": 16, "dmg": 0.27, "cls": "Magic"},
    "Fossil Armor": {"def": 13, "dmg": 0.05, "crit": 0.08, "cls": "Ranged"},
    "Bee Armor": {"def": 13, "dmg": 0.23, "minions": 2, "cls": "Summon"},
    "Jungle Armor": {"def": 17, "crit": 0.12, "cls": "Magic"},
    "Crimson Armor":           {"def": 19, "dmg": 0.09, "regen": 2.5},
    "Necro Armor": {"def": 19, "dmg": 0.15, "crit": 0.10, "cls": "Ranged"},
    "Obsidian Armor": {"def": 15, "dmg": 0.31, "atk_spd": 0.15, "minions": 1, "cls": "Summon"},
    "Molten Armor": {"def": 25, "dmg": 0.17, "crit": 0.07, "atk_spd": 0.07, "cls": "Melee"},
    "Nekomi Armor": {"def": 17, "dmg": 0.07, "crit": 0.07, "dr": 0.04, "minions": 2, "mobility": 0.5, "effect_dps": 22},  # KOD; effect_dps TAHMİN
    "Adept Armor": {"def": 15, "dmg": 0.29, "crit": 0.15, "cls": "Summon"},  # KOD: Armor/Adept/AdeptGlasses.cs (TAHMİN: crit)
    "Explorer Armor": {"def": 7, "regen": 0.6, "mobility": 0.3},  # KOD: Armor/Explorer/ExplorerBoots.cs (TAHMİN: regen, mobility)
    "Bramblemage Armor": {"def": 15, "dmg": 0.14, "effect_dps": 18, "cls": "Magic"},  # KOD: Armor/BrambleBattlemage/BrambleBattlemageHat.cs (TAHMİN: effect_dps)
    "Squirreltech Armor": {"def": 8, "mobility": 0.7},  # KOD: Armor/Squirrel/SquirrelHelmet.cs; ortalamalar TAHMİN
    # Hardmode
    "Spider Armor": {"def": 20, "dmg": 0.28, "minions": 3, "cls": "Summon"},
    "Forbidden Armor": {"def": 26, "dmg": 0.25, "minions": 2, "cls": "Magic+Summon"},
    "Cobalt Armor": {"all_cls": {"dmg": 0.03, "crit": 0.05}, "by_cls": {"Melee": {"helmet": "Cobalt Helmet", "def": 32, "dmg": 0.18, "crit": 0.05, "atk_spd": 0.15}, "Ranged": {"helmet": "Cobalt Mask", "def": 23, "dmg": 0.13, "crit": 0.15}, "Magic": {"helmet": "Cobalt Hat", "def": 21, "dmg": 0.13, "crit": 0.14}}},
    "Palladium Armor": {"all_cls": {"dmg": 0.05, "crit": 0.03}, "regen": 2.0, "by_cls": {"Melee": {"helmet": "Palladium Mask", "def": 32, "dmg": 0.17, "crit": 0.03, "atk_spd": 0.12}, "Ranged": {"helmet": "Palladium Helmet", "def": 23, "dmg": 0.14, "crit": 0.12}, "Magic": {"helmet": "Palladium Headgear", "def": 21, "dmg": 0.14, "crit": 0.12}}},  # set: vuruşta hızlı can yenileme; regen TAHMİN
    "Mythril Armor": {"all_cls": {"dmg": 0.07, "crit": 0.1}, "by_cls": {"Melee": {"helmet": "Mythril Helmet", "def": 37, "dmg": 0.17, "crit": 0.28}, "Ranged": {"helmet": "Mythril Hat", "def": 27, "dmg": 0.19, "crit": 0.17}, "Magic": {"helmet": "Mythril Hood", "def": 24, "dmg": 0.22, "crit": 0.1}}},
    "Orichalcum Armor": {"all_cls": {"dmg": 0.08, "crit": 0.06}, "effect_dps": 35, "by_cls": {"Melee": {"helmet": "Orichalcum Mask", "def": 42, "dmg": 0.19, "crit": 0.06, "atk_spd": 0.11}, "Ranged": {"helmet": "Orichalcum Helmet", "def": 30, "dmg": 0.08, "crit": 0.21}, "Magic": {"helmet": "Orichalcum Headgear", "def": 27, "dmg": 0.08, "crit": 0.24}}},  # set: yaprak 36 hasar, en çok 3/sn; effect_dps TAHMİN
    "Adamantite Armor": {"all_cls": {"dmg": 0.08, "crit": 0.07}, "by_cls": {"Melee": {"helmet": "Adamantite Helmet", "def": 50, "dmg": 0.22, "crit": 0.14, "atk_spd": 0.2}, "Ranged": {"helmet": "Adamantite Mask", "def": 36, "dmg": 0.22, "crit": 0.17}, "Magic": {"helmet": "Adamantite Headgear", "def": 32, "dmg": 0.2, "crit": 0.19}}},
    "Titanium Armor": {"all_cls": {"dmg": 0.07, "crit": 0.06}, "by_cls": {"Melee": {"helmet": "Titanium Mask", "def": 49, "dmg": 0.16, "crit": 0.15, "atk_spd": 0.09}, "Ranged": {"helmet": "Titanium Helmet", "def": 34, "dmg": 0.23, "crit": 0.13}, "Magic": {"helmet": "Titanium Headgear", "def": 30, "dmg": 0.23, "crit": 0.13}}},
    "Frost Armor": {"def": 43, "dmg": 0.26, "crit": 0.11, "atk_spd_Melee": 0.1, "cls": "Melee+Ranged"},
    "Crystal Assassin Armor": {"def": 36, "dmg": 0.15, "crit": 0.15, "atk_spd_Melee": 0.1, "mobility": 0.4},
    "Hallowed Armor": {"all_cls": {"dmg": 0.07, "crit": 0.07}, "dodge": 0.12, "mobility": 0.4, "et_bonus": {"dodge": -0.04}, "by_cls": {"Melee": {"helmet": "Hallowed Mask", "def": 50, "dmg": 0.17, "crit": 0.17, "atk_spd": 0.1}, "Ranged": {"helmet": "Hallowed Helmet", "def": 35, "dmg": 0.22, "crit": 0.15}, "Magic": {"helmet": "Hallowed Headgear", "def": 31, "dmg": 0.19, "crit": 0.19}, "Summon": {"helmet": "Hallowed Hood", "def": 27, "dmg": 0.17, "minions": 3}}},  # dodge ortalaması TAHMİN
    "Chlorophyte Armor": {"all_cls": {"dmg": 0.05, "crit": 0.15}, "effect_dps": 70, "by_cls": {"Melee": {"helmet": "Chlorophyte Mask", "def": 51, "dmg": 0.21, "crit": 0.21, "dr": 0.05}, "Ranged": {"helmet": "Chlorophyte Helmet", "def": 44, "dmg": 0.21, "crit": 0.15}, "Magic": {"helmet": "Chlorophyte Headgear", "def": 38, "dmg": 0.21, "crit": 0.15}}},  # set: yaprak kristali; effect_dps TAHMİN
    "Squire Armor": {"def": 58, "regen": 2.0, "sentries": 1, "dmg_Melee": 0.15, "crit_Melee": 0.15, "dmg_Summon": 0.3, "cls": "Melee+Summon"},
    "Monk Armor": {"def": 46, "sentries": 1, "dmg_Melee": 0.2, "crit_Melee": 0.15, "atk_spd_Melee": 0.2, "dmg_Summon": 0.3, "cls": "Melee+Summon"},
    "Huntress Armor": {"def": 36, "sentries": 1, "dmg_Ranged": 0.2, "crit_Ranged": 0.1, "dmg_Summon": 0.3, "cls": "Ranged+Summon"},
    "Apprentice Armor": {"def": 32, "sentries": 1, "dmg_Magic": 0.2, "crit_Magic": 0.2, "dmg_Summon": 0.3, "cls": "Magic+Summon"},
    "Turtle Armor": {"def": 65, "dmg": 0.14, "crit": 0.12, "dr": 0.15, "cls": "Melee"},
    "Tiki Armor": {"def": 35, "dmg": 0.3, "minions": 4, "cls": "Summon"},
    "Shroomite Armor": {"def": 51, "dmg": 0.13, "crit": 0.25, "dmg_ammo": 0.15, "mobility": 0.5, "cls": "Ranged"},  # dmg_ammo: takılan başlığın mermi türü
    "Spectre Armor": {"def": 42, "dmg": 0.25, "crit": 0.17, "cls": "Magic"},
    "Spooky Armor": {"def": 30, "dmg": 0.58, "minions": 4, "mobility": 0.5, "cls": "Summon"},
    "Beetle Armor": {"def": 73, "dmg": 0.11, "crit": 0.05, "atk_spd": 0.06, "dr": 0.25, "cls": "Melee"},  # Beetle Shell; dr: böcek ortalaması TAHMİN
    "Beetle Scale Armor": {"def": 61, "dmg": 0.34, "crit": 0.08, "atk_spd": 0.32, "cls": "Melee"},  # Beetle Scale Mail; 3 böcekten ortalama 2'si sayılır (+%20 hasar ve hız) TAHMİN
    "Valhalla Knight Armor": {"def": 68, "regen": 4.0, "sentries": 2, "dmg_Melee": 0.1, "crit_Melee": 0.2, "dmg_Summon": 0.6, "cls": "Melee+Summon"},
    "Shinobi Infiltrator Armor": {"def": 54, "sentries": 2, "dmg_Melee": 0.2, "crit_Melee": 0.25, "atk_spd_Melee": 0.2, "dmg_Summon": 0.6, "cls": "Melee+Summon"},
    "Red Riding Armor": {"def": 48, "sentries": 2, "dmg_Ranged": 0.25, "crit_Ranged": 0.2, "dmg_Summon": 0.6, "cls": "Ranged+Summon"},
    "Dark Artist Armor": {"def": 42, "sentries": 2, "dmg_Magic": 0.25, "crit_Magic": 0.25, "dmg_Summon": 0.6, "cls": "Magic+Summon"},
    "Gaia Armor": {"def": 50, "dmg": 0.30, "crit": 0.18, "dr": 0.04, "minions": 2, "mobility": 0.6},  # KOD; Ancient Manipulator ister, yani Post-Cultist
    # Post-Moon Lord
    "Solar Flare Armor": {"def": 78, "dmg": 0.29, "crit": 0.26, "atk_spd": 0.15, "dr": 0.20, "regen": 3.0, "cls": "Melee"},
    "Vortex Armor": {"def": 62, "dmg": 0.36, "crit": 0.27, "mobility": 0.5, "cls": "Ranged"},
    "Nebula Armor": {"def": 46, "dmg": 0.38, "crit": 0.16, "regen": 5.0, "mobility": 0.5, "cls": "Magic", "et_bonus": {"dmg": -0.08}},  # booster ortalaması (hasar, can) TAHMİN
    "Gaia Offense Armor": {"def": 30, "dmg": 0.6, "crit": 0.33, "dr": -0.11, "minions": 2, "apen": 20, "hp": -50, "mobility": 0.6},  # KOD: Armor/Gaia/GaiaHelmet.cs:95-100; Gaia Armor set tuşuyla saldırı modunda
    "Stardust Armor": {"def": 38, "dmg": 0.66, "minions": 5, "sentries": 1, "cls": "Summon"},
    "Eridanus Armor": {"def": 70, "dmg": 0.35, "crit": 0.30, "dr": 0.04, "minions": 4, "effect_dps": 600, "rotation": {"dmg": 0.55, "crit": 0.20, "atk_spd": 0.30}},  # KOD; effect_dps (300 tabanlı minyon) TAHMİN
    # EternalFlame/Core/Leggings.cs; revive: full HP every 120 s (FargoSoulsPlayer.cs PreKill), written for the HP Soul of Eternity gives
    "Eternal Armor": {"def": 170, "dmg": 1.70, "crit": 0.70, "dr": 0.30, "atk_spd": 0.20, "atk_spd_Melee": 0.40, "hp": 200, "regen": 7.0, "minions": 10, "sentries": 10, "revive": 4000.0, "effect_dps": 20000},  # KOD; effect_dps (900 ve 1700 tabanlı iki minyon) TAHMİN; POST-MUTANT
    "Styx Armor": {"def": 75, "dmg": 0.55, "crit": 0.30, "dr": 0.04, "minions": 3, "regen": 1.6},  # KOD; her 125 bin hasara 12 can (StyxCrown.cs), jetonların yarısı cana gider: TAHMİN; bar dolunca set tuşu can yerine büyük saldırı yapar (~800 DPS), o sayılmaz; DR jetonları Anabasis Cell satırında
}


# (helmets, body, legs) of every ARMOR_DB set; with by_cls the helmets are in the same order
ARMOR_SETS: Dict[str, Tuple[Tuple[str, ...], str, str]] = {
    "Platinum Armor": (("Platinum Helmet",), "Platinum Chainmail", "Platinum Greaves"),
    "Gladiator Armor": (("Gladiator Helmet",), "Gladiator Breastplate", "Gladiator Leggings"),
    "Ninja Armor": (("Ninja Hood",), "Ninja Shirt", "Ninja Pants"),
    "Shadow Armor": (("Shadow Helmet",), "Shadow Scalemail", "Shadow Greaves"),
    "Meteor Armor": (("Meteor Helmet",), "Meteor Suit", "Meteor Leggings"),
    "Fossil Armor": (("Fossil Helmet",), "Fossil Plate", "Fossil Greaves"),
    "Bee Armor": (("Bee Headgear",), "Bee Breastplate", "Bee Greaves"),
    "Jungle Armor": (("Jungle Hat",), "Jungle Shirt", "Jungle Pants"),
    "Crimson Armor": (("Crimson Helmet",), "Crimson Scalemail", "Crimson Greaves"),
    "Necro Armor": (("Necro Helmet",), "Necro Breastplate", "Necro Greaves"),
    "Obsidian Armor": (("Obsidian Outlaw Hat",), "Obsidian Longcoat", "Obsidian Pants"),
    "Molten Armor": (("Molten Helmet",), "Molten Breastplate", "Molten Greaves"),
    "Spider Armor": (("Spider Mask",), "Spider Breastplate", "Spider Greaves"),
    "Forbidden Armor": (("Forbidden Mask",), "Forbidden Robes", "Forbidden Treads"),
    "Cobalt Armor": (("Cobalt Helmet", "Cobalt Mask", "Cobalt Hat"), "Cobalt Breastplate", "Cobalt Leggings"),
    "Palladium Armor": (("Palladium Mask", "Palladium Helmet", "Palladium Headgear"), "Palladium Breastplate", "Palladium Leggings"),
    "Mythril Armor": (("Mythril Helmet", "Mythril Hat", "Mythril Hood"), "Mythril Chainmail", "Mythril Greaves"),
    "Orichalcum Armor": (("Orichalcum Mask", "Orichalcum Helmet", "Orichalcum Headgear"), "Orichalcum Breastplate", "Orichalcum Leggings"),
    "Adamantite Armor": (("Adamantite Helmet", "Adamantite Mask", "Adamantite Headgear"), "Adamantite Breastplate", "Adamantite Leggings"),
    "Titanium Armor": (("Titanium Mask", "Titanium Helmet", "Titanium Headgear"), "Titanium Breastplate", "Titanium Leggings"),
    "Frost Armor": (("Frost Helmet",), "Frost Breastplate", "Frost Leggings"),
    "Crystal Assassin Armor": (("Crystal Assassin Hood",), "Crystal Assassin Shirt", "Crystal Assassin Pants"),
    "Hallowed Armor": (("Hallowed Mask", "Hallowed Helmet", "Hallowed Headgear", "Hallowed Hood"), "Hallowed Plate Mail", "Hallowed Greaves"),
    "Chlorophyte Armor": (("Chlorophyte Mask", "Chlorophyte Helmet", "Chlorophyte Headgear"), "Chlorophyte Plate Mail", "Chlorophyte Greaves"),
    "Squire Armor": (("Squire's Great Helm",), "Squire's Plating", "Squire's Greaves"),
    "Monk Armor": (("Monk's Bushy Brow Bald Cap",), "Monk's Shirt", "Monk's Pants"),
    "Huntress Armor": (("Huntress's Wig",), "Huntress's Jerkin", "Huntress's Pants"),
    "Apprentice Armor": (("Apprentice's Hat",), "Apprentice's Robe", "Apprentice's Trousers"),
    "Turtle Armor": (("Turtle Helmet",), "Turtle Scale Mail", "Turtle Leggings"),
    "Tiki Armor": (("Tiki Mask",), "Tiki Shirt", "Tiki Pants"),
    "Shroomite Armor": (("Shroomite Headgear", "Shroomite Mask", "Shroomite Helmet"), "Shroomite Breastplate", "Shroomite Leggings"),
    "Spectre Armor": (("Spectre Mask",), "Spectre Robe", "Spectre Pants"),
    "Spooky Armor": (("Spooky Helmet",), "Spooky Breastplate", "Spooky Leggings"),
    "Beetle Armor": (("Beetle Helmet",), "Beetle Shell", "Beetle Leggings"),
    "Beetle Scale Armor": (("Beetle Helmet",), "Beetle Scale Mail", "Beetle Leggings"),
    "Valhalla Knight Armor": (("Valhalla Knight's Helm",), "Valhalla Knight's Breastplate", "Valhalla Knight's Greaves"),
    "Shinobi Infiltrator Armor": (("Shinobi Infiltrator's Helmet",), "Shinobi Infiltrator's Torso", "Shinobi Infiltrator's Pants"),
    "Red Riding Armor": (("Red Riding Hood",), "Red Riding Dress", "Red Riding Leggings"),
    "Dark Artist Armor": (("Dark Artist's Hat",), "Dark Artist's Robes", "Dark Artist's Leggings"),
    "Solar Flare Armor": (("Solar Flare Helmet",), "Solar Flare Breastplate", "Solar Flare Leggings"),
    "Vortex Armor": (("Vortex Helmet",), "Vortex Breastplate", "Vortex Leggings"),
    "Nebula Armor": (("Nebula Helmet",), "Nebula Breastplate", "Nebula Leggings"),
    "Stardust Armor": (("Stardust Helmet",), "Stardust Plate", "Stardust Leggings"),
    "Nekomi Armor": (("Nekomi Hood",), "Nekomi Dress", "Nekomi Skirt"),
    "Adept Armor": (("Adept Glasses",), "Adept Robe", "Adept Leggings"),
    "Explorer Armor": (("Explorer Hat",), "Explorer Vest", "Explorer Boots"),
    "Bramblemage Armor": (("Bramblemage Hat",), "Bramblemage Robe", "Bramblemage Leggings"),
    "Squirreltech Armor": (("Squirreltech Helmet",), "Squirreltech Breastplate", "Squirreltech Greaves"),
    "Gaia Armor": (("Gaia Helmet",), "Gaia Plate", "Gaia Greaves"),
    "Eridanus Armor": (("Cosmic Hat",), "Cosmic Battleplate", "Cosmic Starstompers"),
    "Eternal Armor": (("Eternal Flame",), "Eternal Core", "Eternal Leggings"),
    "Styx Armor": (("Styx Crown",), "Styx Chestplate", "Styx Leggings"),
    "Gaia Offense Armor": (("Gaia Helmet",), "Gaia Plate", "Gaia Greaves"),
}
# One piece without any set bonus. Vanilla: OYUN (Player.GrantArmorBenefits), Fargo: KOD Content/Items/Armor/**. Move speed is left out, as for most sets above.
ARMOR_PIECES: Tuple[Dict[str, Dict[str, float]], ...] = (
    {  # helmets
        "Platinum Helmet": {"def": 5},
        "Gladiator Helmet": {"def": 5},
        "Ninja Hood": {"def": 2, "crit": 0.03},
        "Shadow Helmet": {"def": 6, "crit": 0.05},
        "Meteor Helmet": {"def": 5, "dmg_Magic": 0.09},
        "Fossil Helmet": {"def": 4, "crit_Ranged": 0.04},
        "Bee Headgear": {"def": 4, "minions": 1, "dmg_Summon": 0.04},
        "Jungle Hat": {"def": 5, "crit_Magic": 0.06},
        "Crimson Helmet": {"def": 6, "dmg": 0.03},
        "Necro Helmet": {"def": 6, "dmg_Ranged": 0.05},
        "Obsidian Outlaw Hat": {"def": 4, "dmg_Summon": 0.08},
        "Molten Helmet": {"def": 8, "crit_Melee": 0.07},
        "Spider Mask": {"def": 5, "minions": 1, "dmg_Summon": 0.05},
        "Forbidden Mask": {"def": 6, "dmg_Magic": 0.15, "dmg_Summon": 0.15},
        "Cobalt Helmet": {"def": 14, "dmg_Melee": 0.15},
        "Cobalt Mask": {"def": 5, "dmg_Ranged": 0.1, "crit_Ranged": 0.1},
        "Cobalt Hat": {"def": 3, "dmg_Magic": 0.1, "crit_Magic": 0.09},
        "Palladium Mask": {"def": 14, "dmg_Melee": 0.12, "atk_spd_Melee": 0.12},
        "Palladium Helmet": {"def": 5, "dmg_Ranged": 0.09, "crit_Ranged": 0.09},
        "Palladium Headgear": {"def": 3, "dmg_Magic": 0.09, "crit_Magic": 0.09},
        "Mythril Helmet": {"def": 16, "dmg_Melee": 0.1, "crit_Melee": 0.08},
        "Mythril Hat": {"def": 6, "dmg_Ranged": 0.12, "crit_Ranged": 0.07},
        "Mythril Hood": {"def": 3, "dmg_Magic": 0.15},
        "Orichalcum Mask": {"def": 19, "dmg_Melee": 0.11, "atk_spd_Melee": 0.11},
        "Orichalcum Helmet": {"def": 7, "crit_Ranged": 0.15},
        "Orichalcum Headgear": {"def": 4, "crit_Magic": 0.18},
        "Adamantite Helmet": {"def": 22, "dmg_Melee": 0.14, "crit_Melee": 0.07},
        "Adamantite Mask": {"def": 8, "dmg_Ranged": 0.14, "crit_Ranged": 0.1},
        "Adamantite Headgear": {"def": 4, "dmg_Magic": 0.12, "crit_Magic": 0.12},
        "Titanium Mask": {"def": 23, "dmg_Melee": 0.09, "crit_Melee": 0.09, "atk_spd_Melee": 0.09},
        "Titanium Helmet": {"def": 8, "dmg_Ranged": 0.16, "crit_Ranged": 0.07},
        "Titanium Headgear": {"def": 4, "dmg_Magic": 0.16, "crit_Magic": 0.07},
        "Frost Helmet": {"def": 10, "dmg_Melee": 0.16, "dmg_Ranged": 0.16},
        "Crystal Assassin Hood": {"def": 12, "crit": 0.05},
        "Hallowed Mask": {"def": 24, "dmg_Melee": 0.1, "crit_Melee": 0.1, "atk_spd_Melee": 0.1},
        "Hallowed Helmet": {"def": 9, "dmg_Ranged": 0.15, "crit_Ranged": 0.08},
        "Hallowed Headgear": {"def": 5, "dmg_Magic": 0.12, "crit_Magic": 0.12},
        "Hallowed Hood": {"def": 1, "minions": 1, "dmg_Summon": 0.1},
        "Chlorophyte Mask": {"def": 20, "dmg_Melee": 0.16, "crit_Melee": 0.06},
        "Chlorophyte Helmet": {"def": 13, "dmg_Ranged": 0.16},
        "Chlorophyte Headgear": {"def": 7, "dmg_Magic": 0.16},
        "Squire's Great Helm": {"def": 13, "sentries": 1, "regen": 2},
        "Monk's Bushy Brow Bald Cap": {"def": 8, "sentries": 1, "atk_spd_Melee": 0.2},
        "Huntress's Wig": {"def": 7, "sentries": 1, "crit_Ranged": 0.1},
        "Apprentice's Hat": {"def": 7, "sentries": 1, "dmg_Magic": 0.1},
        "Turtle Helmet": {"def": 21, "dmg_Melee": 0.06},
        "Tiki Mask": {"def": 6, "minions": 1, "dmg_Summon": 0.1},
        "Shroomite Headgear": {"def": 11, "crit_Ranged": 0.05, "dmg_ammo": 0.15},
        "Shroomite Mask": {"def": 11, "crit_Ranged": 0.05, "dmg_ammo": 0.15},
        "Shroomite Helmet": {"def": 11, "crit_Ranged": 0.05, "dmg_ammo": 0.15},
        "Spectre Mask": {"def": 18, "dmg_Magic": 0.1, "crit_Magic": 0.1},
        "Spooky Helmet": {"def": 9, "minions": 1, "dmg_Summon": 0.11},
        "Beetle Helmet": {"def": 23, "dmg_Melee": 0.06},
        "Valhalla Knight's Helm": {"def": 20, "sentries": 2, "dmg_Melee": 0.1, "dmg_Summon": 0.1},
        "Shinobi Infiltrator's Helmet": {"def": 10, "sentries": 2, "dmg_Melee": 0.2, "dmg_Summon": 0.2},
        "Red Riding Hood": {"def": 8, "sentries": 2, "crit_Ranged": 0.1, "dmg_Summon": 0.1},
        "Dark Artist's Hat": {"def": 7, "sentries": 2, "dmg_Magic": 0.15, "dmg_Summon": 0.15},
        "Solar Flare Helmet": {"def": 24, "regen": 1, "crit_Melee": 0.26},
        "Vortex Helmet": {"def": 14, "dmg_Ranged": 0.16, "crit_Ranged": 0.07},
        "Nebula Helmet": {"def": 14, "dmg_Magic": 0.07, "crit_Magic": 0.07},
        "Stardust Helmet": {"def": 10, "minions": 1, "sentries": 1, "dmg_Summon": 0.22},
        "Nekomi Hood": {"dmg": 0.07, "minions": 1, "def": 5},
        "Adept Glasses": {"def": 3, "dmg_Summon": 0.07},
        "Explorer Hat": {"def": 2, "apen": 2},
        "Bramblemage Hat": {"def": 4, "dmg_Magic": 0.06},
        "Squirreltech Helmet": {"def": 2},
        "Gaia Helmet": {"def": 15, "dmg": 0.1, "crit": 0.06},
        "Cosmic Hat": {"def": 20, "dmg": 0.1, "crit": 0.05, "minions": 1, "sentries": 1},
        "Eternal Flame": {"def": 50, "dmg": 0.5, "crit": 0.2, "minions": 10, "sentries": 10},
        "Styx Crown": {"def": 20, "dmg": 0.1, "crit": 0.1, "minions": 3, "sentries": 1},
        "Magic Hat": {"def": 2, "dmg_Magic": 0.06, "crit_Magic": 0.06},
    },
    {  # bodies
        "Platinum Chainmail": {"def": 6},
        "Gladiator Breastplate": {"def": 6},
        "Ninja Shirt": {"def": 4, "crit": 0.03},
        "Shadow Scalemail": {"def": 7, "crit": 0.05},
        "Meteor Suit": {"def": 6, "dmg_Magic": 0.09},
        "Fossil Plate": {"def": 5, "dmg_Ranged": 0.05},
        "Bee Breastplate": {"def": 5, "minions": 1, "dmg_Summon": 0.04},
        "Jungle Shirt": {"def": 6, "dmg_Magic": 0.06},
        "Crimson Scalemail": {"def": 7, "dmg": 0.03},
        "Necro Breastplate": {"def": 7, "dmg_Ranged": 0.05},
        "Obsidian Longcoat": {"def": 6, "minions": 1},
        "Molten Breastplate": {"def": 9, "dmg_Melee": 0.07},
        "Spider Breastplate": {"def": 8, "minions": 1, "dmg_Summon": 0.05},
        "Forbidden Robes": {"def": 12, "minions": 1, "dmg_Summon": 0.1},
        "Cobalt Breastplate": {"def": 10, "crit": 0.05},
        "Palladium Breastplate": {"def": 10, "dmg": 0.03, "crit": 0.02},
        "Mythril Chainmail": {"def": 12, "dmg": 0.07},
        "Orichalcum Breastplate": {"def": 13, "crit": 0.06},
        "Adamantite Breastplate": {"def": 16, "dmg": 0.08},
        "Titanium Breastplate": {"def": 15, "dmg": 0.04, "crit": 0.03},
        "Frost Breastplate": {"def": 20, "crit_Melee": 0.11, "crit_Ranged": 0.11},
        "Crystal Assassin Shirt": {"def": 14, "dmg": 0.05},
        "Hallowed Plate Mail": {"def": 15, "crit": 0.07},
        "Chlorophyte Plate Mail": {"def": 18, "dmg": 0.05, "crit": 0.07},
        "Squire's Plating": {"def": 27, "dmg_Melee": 0.15, "dmg_Summon": 0.15},
        "Monk's Shirt": {"def": 22, "dmg_Melee": 0.2, "dmg_Summon": 0.2},
        "Huntress's Jerkin": {"def": 17, "dmg_Ranged": 0.2, "dmg_Summon": 0.2},
        "Apprentice's Robe": {"def": 15, "dmg_Magic": 0.1, "dmg_Summon": 0.2},
        "Turtle Scale Mail": {"def": 27, "dmg_Melee": 0.08, "crit_Melee": 0.08},
        "Tiki Shirt": {"def": 17, "minions": 1, "dmg_Summon": 0.1},
        "Shroomite Breastplate": {"def": 24, "dmg_Ranged": 0.13, "crit_Ranged": 0.13},
        "Spectre Robe": {"def": 14, "dmg_Magic": 0.07, "crit_Magic": 0.07},
        "Spooky Breastplate": {"def": 11, "minions": 2, "dmg_Summon": 0.11},
        "Beetle Shell": {"def": 32, "dmg_Melee": 0.05, "crit_Melee": 0.05},
        "Beetle Scale Mail": {"def": 20, "dmg_Melee": 0.08, "crit_Melee": 0.08, "atk_spd_Melee": 0.06},
        "Valhalla Knight's Breastplate": {"def": 24, "regen": 4, "dmg_Summon": 0.3},
        "Shinobi Infiltrator's Torso": {"def": 26, "crit_Melee": 0.05, "atk_spd_Melee": 0.2, "dmg_Summon": 0.2},
        "Red Riding Dress": {"def": 24, "dmg_Ranged": 0.25, "dmg_Summon": 0.25},
        "Dark Artist's Robes": {"def": 21, "dmg_Magic": 0.1, "dmg_Summon": 0.25},
        "Solar Flare Breastplate": {"def": 34, "regen": 1, "dmg_Melee": 0.29},
        "Vortex Breastplate": {"def": 28, "dmg_Ranged": 0.12, "crit_Ranged": 0.12},
        "Nebula Breastplate": {"def": 18, "dmg_Magic": 0.09, "crit_Magic": 0.09},
        "Stardust Plate": {"def": 16, "minions": 2, "dmg_Summon": 0.22},
        "Nekomi Dress": {"def": 7, "dr": 0.04},
        "Adept Robe": {"def": 7, "dmg_Summon": 0.05, "sentries": 1},
        "Explorer Vest": {"def": 3},
        "Bramblemage Robe": {"def": 6, "dmg_Magic": 0.04, "dmg_Melee": 0.04},
        "Squirreltech Breastplate": {"def": 3},
        "Gaia Plate": {"def": 20, "dmg": 0.1, "crit": 0.06, "dr": 0.04, "minions": 2},
        "Cosmic Battleplate": {"def": 30, "dmg": 0.05, "crit": 0.1, "dr": 0.04},
        "Eternal Core": {"def": 70, "dmg": 0.7, "crit": 0.3, "dr": 0.3, "hp": 200, "regen": 7.0},
        "Styx Chestplate": {"def": 35, "dmg": 0.15, "crit": 0.1, "dr": 0.04},
        "Mystic Robe": {"def": 2, "dmg_Magic": 0.06, "crit_Magic": 0.06},
        "Gi": {"def": 4, "dmg": 0.05, "crit": 0.05, "atk_spd_Melee": 0.1},
        "Flinx Fur Coat": {"def": 1, "minions": 1, "dmg_Summon": 0.05},
    },
    {  # legs
        "Vagrant Curse": {"def": 3, "dmg_Magic": 0.05},  # KOD: Armor/VagrantCurse.cs; from Cursed Urns in the Underground Desert (CursedUrn.cs)
        "Platinum Greaves": {"def": 5},
        "Gladiator Leggings": {"def": 5},
        "Ninja Pants": {"def": 3, "crit": 0.03},
        "Shadow Greaves": {"def": 6, "crit": 0.05},
        "Meteor Leggings": {"def": 5, "dmg_Magic": 0.09},
        "Fossil Greaves": {"def": 4, "crit_Ranged": 0.04},
        "Bee Greaves": {"def": 4, "dmg_Summon": 0.05},
        "Jungle Pants": {"def": 6, "crit_Magic": 0.06},
        "Crimson Greaves": {"def": 6, "dmg": 0.03},
        "Necro Greaves": {"def": 6, "dmg_Ranged": 0.05},
        "Obsidian Pants": {"def": 5, "dmg_Summon": 0.08},
        "Molten Greaves": {"def": 8, "atk_spd_Melee": 0.07},
        "Spider Greaves": {"def": 7, "minions": 1, "dmg_Summon": 0.06},
        "Forbidden Treads": {"def": 8, "minions": 1, "dmg_Magic": 0.1},
        "Cobalt Leggings": {"def": 8, "dmg": 0.03},
        "Palladium Leggings": {"def": 8, "dmg": 0.02, "crit": 0.01},
        "Mythril Greaves": {"def": 9, "crit": 0.1},
        "Orichalcum Leggings": {"def": 10, "dmg": 0.08},
        "Adamantite Leggings": {"def": 12, "crit": 0.07},
        "Titanium Leggings": {"def": 11, "dmg": 0.03, "crit": 0.03},
        "Frost Leggings": {"def": 13, "atk_spd_Melee": 0.1},
        "Crystal Assassin Pants": {"def": 10, "atk_spd_Melee": 0.1},
        "Hallowed Greaves": {"def": 11, "dmg": 0.07},
        "Chlorophyte Greaves": {"def": 13, "crit": 0.08},
        "Squire's Greaves": {"def": 18, "crit_Melee": 0.15, "dmg_Summon": 0.15},
        "Monk's Pants": {"def": 16, "crit_Melee": 0.15, "dmg_Summon": 0.1},
        "Huntress's Pants": {"def": 12, "dmg_Summon": 0.1},
        "Apprentice's Trousers": {"def": 10, "crit_Magic": 0.2, "dmg_Summon": 0.1},
        "Turtle Leggings": {"def": 17, "crit_Melee": 0.04},
        "Tiki Pants": {"def": 12, "minions": 1, "dmg_Summon": 0.1},
        "Shroomite Leggings": {"def": 16, "crit_Ranged": 0.07},
        "Spectre Pants": {"def": 10, "dmg_Magic": 0.08},
        "Spooky Leggings": {"def": 10, "minions": 1, "dmg_Summon": 0.11},
        "Beetle Leggings": {"def": 18, "atk_spd_Melee": 0.06},
        "Valhalla Knight's Greaves": {"def": 24, "crit_Melee": 0.2, "dmg_Summon": 0.2},
        "Shinobi Infiltrator's Pants": {"def": 18, "crit_Melee": 0.2, "dmg_Summon": 0.2},
        "Red Riding Leggings": {"def": 16, "crit_Ranged": 0.1, "dmg_Summon": 0.25},
        "Dark Artist's Leggings": {"def": 14, "crit_Magic": 0.25, "dmg_Summon": 0.2},
        "Solar Flare Leggings": {"def": 20, "regen": 1, "atk_spd_Melee": 0.15},
        "Vortex Leggings": {"def": 20, "dmg_Ranged": 0.08, "crit_Ranged": 0.08},
        "Nebula Leggings": {"def": 14, "dmg_Magic": 0.1},
        "Stardust Leggings": {"def": 12, "minions": 2, "dmg_Summon": 0.22},
        "Nekomi Skirt": {"def": 5, "crit": 0.07},
        "Adept Leggings": {"def": 5, "dmg_Summon": 0.07},
        "Explorer Boots": {"def": 2},
        "Bramblemage Leggings": {"def": 5, "dmg_Magic": 0.04, "dmg_Melee": 0.04},
        "Squirreltech Greaves": {"def": 3},
        "Gaia Greaves": {"def": 15, "dmg": 0.1, "crit": 0.06},
        "Cosmic Starstompers": {"def": 20, "dmg": 0.05, "crit": 0.05},
        "Eternal Leggings": {"def": 50, "dmg": 0.5, "crit": 0.2, "atk_spd_Melee": 0.4},
        "Styx Leggings": {"def": 20, "dmg": 0.1, "crit": 0.1},
    },
)
# Good single pieces that belong to no set above
LOOSE_PIECE_GATES = {"Vagrant Curse": 1, "Magic Hat": 1, "Mystic Robe": 1, "Gi": 1, "Flinx Fur Coat": 1}  # OYUN: Chest.SetupTravelShop; the coat is Snow biome crafting
PIECE_JOIN = " + "  # "Hallowed Mask + Squire's Plating + Squire's Greaves" is an armor name too, see armor_row


# How far away a weapon still works: 0 only next to the boss, 1 middle, 2 far. Vanilla: ÖLÇÜM at 60/200/400 px, Fargo: TAHMİN
WEAPON_REACH: Dict[str, int] = {w: reach for reach, ws in {
    0: "Phantasmal Leash of Cthulhu|Obsidian Swordfish|Copper Shortsword|Platinum Broadsword|Volcano|Terragrim|Blood Butcherer|Bee Keeper|Muramasa|Lucy the Axe|Breaker Blade|Fetid Baghnakhs|Sky Dragon's Fury|Splintering Chainsaw|Slime King's Slasher|Mantis Blade|Sisyphean Gauntlet|Jade Dragon|The Baron's Tusk|Slime Slinging Slasher|Blade of Grass|Light's Bane|Enchanted Sword|Ice Blade",
    1: "The Penetrator|Slime Rain|Sparkling Love|Acorn Hammer|Sparkthrower|Razorleaf Staff|Flower of Fire|Death Sickle|Ghastly Glaive|Chlorophyte Partisan|Seedler|Firecracker|Amazon|Ice Sickle|Mace|Leash of Cthulhu|The Rotted Fork|Sunfury|Night's Edge|Vilethorn|Demon Scythe|Snapthorn|Spinal Tap|Drippler Crippler|True Excalibur|The Dicer|Solar Eruption|Cool Whip|Durendal|Morning Star|Dark Harvest|Kaleidoscope|Zenith|Dragon's Breath|Gemini Glaives|Styx Gazer|Eyeleash|Dragon's Demise|Ball O' Hurt|The Meatball|Flamarang|Blue Moon|Cascade|Dao of Pow|Amarok|Hel-Fire|Yelets|Excalibur|Medusa Head|Paladin's Hammer|Flower Pow|The Horseman's Blade|Christmas Tree Sword|Starlight|Magnet Sphere|Leather Whip|Desert Eagle|Nekhakha|Lightning Glaive|Silver Skewer|Vineslinger|Decrepit Airstrike Remote|Destroyer Gun|Voltaic Chain|Tail Whip|The Destroyer Whip|Enchanted Lifeblade|Prisma Regalia|Destruction Cannon|Umbra Regalia|Beenades|Golem Fist",
    2: "Sparkling Love - Summon|The Biggest Sting|The Guardian|Soulpiercer|Miss Drakovi's Fishing Pole - Melee|Miss Drakovi's Fishing Pole - Ranged|Miss Drakovi's Fishing Pole - Magic|The Blender|Chain Guillotines|Titanium Repeater|Magic Dagger|Flower of Frost|Tome of Infinite Wisdom|Venom Staff|Nail Gun|Resonance Scepter|Xenopopper|Staff of Earth|Stellar Tune|Crimson Rod|Weather Pain|Celebration|Wasp Gun|Spectre Staff|Rainbow Gun|Terrarian|Flamethrower|Ice Boomerang|Starfury|Platinum/Gold Bow|Demon/Tendon Bow|Boomstick|Minishark|Musket|The Bee's Knees|Molten Fury|Phoenix Blaster|Hellwing Bow|Star Cannon|Diamond Staff|Space Gun|Water Bolt|Shadowflame Knife|Bananarang|True Night's Edge|Terra Blade|Influx Waver|Vampire Knives|Daybreak|Dart Rifle|Dart Rifle/Pistol|Onyx Blaster|Daedalus Stormbow|Megashark|Super Star Shooter|Chlorophyte Shotbow|Snowman Cannon|Chain Gun|Tsunami|Eventide|Vortex Beater|Phantasm|Sky Fracture|Crystal Serpent|Meteor Staff|Refractor Blaster|Razorpine|Blizzard Staff|Laser Machinegun|Razorblade Typhoon|Nebula Blaze|Nebula Arcanum|Star Wrath|S.D.M.G.|Last Prism|Lunar Flare|Twinrangs|The Big Sting|Nuke Fishron|Diffractor Blaster|The Undertaker|Handgun|Quad-Barrel Shotgun|Blowgun|Sandgun|Blood Rain Bow|Pew-matic Horn|Thunder Zapper|Ruby Staff|Emerald Staff|Gray Zapinator|Bee Gun|Magic Missile|Aqua Scepter|Book of Skulls|Flamelash|Sergeant United Shield|Light Discs|Clockwork Assault Rifle|Uzi|Shotgun|Gatligator|Hallowed Repeater|Phantom Phoenix|Laser Rifle|Life Drain|Cursed Flames|Crystal Storm|Frost Staff|Unholy Trident|Rainbow Rod|Magical Harp|The Eye of Cthulhu|Kraken|Scourge of the Corruptor|North Pole|Possessed Hatchet|Flying Dragon|Flairon|Venus Magnum|Tactical Shotgun|Sniper Rifle|Rocket Launcher|Stake Launcher|Candy Corn Rifle|Piranha Gun|Pulse Bow|Stynger|Electrosphere Launcher|Aerial Bane|Nettle Burst|Leaf Blower|Shadowbeam Staff|Inferno Fork|Toxic Flask|Bat Scepter|Heat Ray|Charged Blaster Cannon|Bubble Gun|Nightglow|Meowmere|Celebration Mk2|Acorn Cannon|Boreal Staff|Ommatophore Staff|Gilded Sceptre|Spirit Longbow|The Blastbiter|Bursting Bulb|Rocksong|Rolling Cactus Staff|Mahoguny|The Small Sting|The Bone Zone|Dark Tome|Flesh Hand|Captain's Handcannon|The Pirate Canon|Naval Rustrifle|Rose Tinted Visor|Crystalline Congregation|Lightslinger|The Rockslide|Runeflame Staff|Fish Stick|Hell Zone|Rockeater Launcher|The Regurgitator|Twilight Compendium|The Landslide",
}.items() for w in ws.split("|")}
# ÖLÇÜM at 1.5x speed. Vanilla melee speed only speeds up the swing; the mod's own attack speed shortens the use time.
# NO_SPEED: the weapon stays out and hits on its own timer, so neither helps. Fargo yoyos: TAHMİN, same as vanilla ones
NO_SPEED = set("Phantasmal Leash of Cthulhu|Cascade|Amarok|Hel-Fire|Yelets|Kraken|The Eye of Cthulhu|Terrarian|The Dicer|The Blender|Mace|Ball O' Hurt|The Meatball|Blue Moon|Sunfury|Dao of Pow|Flower Pow|Drippler Crippler|Solar Eruption|Flairon|Golem Fist|Terragrim|Starlight|Sky Dragon's Fury|Miss Drakovi's Fishing Pole - Melee|Miss Drakovi's Fishing Pole - Magic".split("|"))  # the pole's hits share a 7 tick cooldown: 1.5x speed gave only 1.1x
NO_MELEE_SPEED = set("Chain Guillotines|Death Sickle|Ice Sickle|Seedler|Ice Boomerang|Flamarang|Bananarang|Light Discs|Paladin's Hammer|Possessed Hatchet|Sergeant United Shield|Shadowflame Knife|Vampire Knives|Scourge of the Corruptor|Daybreak|Starfury|Influx Waver|Christmas Tree Sword|Flying Dragon|Star Wrath|Meowmere|Zenith".split("|"))
# ÖLÇÜM: hits with Yoyo Glove / Yoyo Bag, average of five distances. Two yoyos share one hit cooldown, so the gain is
# mostly fewer misses and a longer string. Fargo yoyos: TAHMİN, same as Terrarian
YOYO_GAIN: Dict[str, Tuple[float, float]] = {
    "Cascade": (1.17, 1.31), "Amarok": (1.24, 1.76), "Hel-Fire": (1.13, 1.54), "Yelets": (1.05, 1.08), "Kraken": (1.06, 1.10),
    "The Eye of Cthulhu": (1.07, 1.08), "Terrarian": (1.04, 1.10), "The Dicer": (1.04, 1.10), "The Blender": (1.04, 1.10),
}
NO_PREFIX = (1.15, 0.05)  # OYUN: damage and crit that Godly, Legendary, Unreal and Mythical all give (their extra speed is left out)
REACH_RISK = (1.25, 1.10, 1.0)  # TAHMİN: the closer you fight, the more often you are hit


# Ammo behind each `ammo` value (KOD: useAmmo), shown next to the weapon
WEAPON_AMMO: Dict[str, str] = {w: ammo for ammo, ws in {
    "Jester's Arrow": "Platinum/Gold Bow|Demon/Tendon Bow|Molten Fury|Blood Rain Bow|Spirit Longbow",
    "Musket Balls": "Minishark|Musket",
    "Wooden Arrows": "The Bee's Knees|Hellwing Bow",
    "Meteor Shot": "Phoenix Blaster|The Undertaker|Handgun|Quad-Barrel Shotgun|Pew-matic Horn|Desert Eagle",
    "Fallen Stars": "Star Cannon|Super Star Shooter",
    "Ichor Darts": "Dart Rifle|Dart Rifle/Pistol|The Big Sting",
    "Nails": "Nail Gun",
    "Ichor Bullets": "Xenopopper|Onyx Blaster|Venus Magnum|Tactical Shotgun|Sniper Rifle|Naval Rustrifle|Lightslinger",
    "Holy Arrows": "Titanium Repeater|Daedalus Stormbow|Chlorophyte Shotbow|Tsunami|Eventide|Phantasm|Hallowed Repeater|Phantom Phoenix|Pulse Bow|Aerial Bane",
    "Crystal Bullets": "Miss Drakovi's Fishing Pole - Ranged|Megashark|Clockwork Assault Rifle|Uzi|Shotgun|Gatligator|Captain's Handcannon",
    "Rocket III": "Snowman Cannon|Nuke Fishron|Rocket Launcher|Celebration|Electrosphere Launcher|Celebration Mk2",
    "Chlorophyte Bullets": "Chain Gun|Vortex Beater",
    "Luminite Bullets": "S.D.M.G.",
    "Poison Darts": "Blowgun|The Small Sting",
    "Sand Blocks": "Sandgun",
    "Gel": "Sparkthrower|Flamethrower|Dragon's Breath|Dragon's Demise|Jade Dragon",
    "Acorn": "Mahoguny|Acorn Cannon",
    "Rocket I": "Rockeater Launcher",  # KOD EaterLauncher.cs: fires its own damage, so the rocket's does not count and the cheapest will do
    "Stakes": "Stake Launcher",
    "Candy Corn": "Candy Corn Rifle",
    "Stynger Bolts": "Stynger",
    "Silver Bullets": "Boomstick",
}.items() for w in ws.split("|")}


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
    "Zephyrus Boots":              {"mobility": 3.2, "debuff_imm": 0.15},  # KOD: Accessories/Eternity/ZephyrBoots.cs: the lava and fire protection of Terraspark Boots
    "Aeolus Boots": {"mobility": 3.8, "debuff_imm": 0.15},  # KOD: Accessories/Eternity/AeolusBoots.cs, same
    "Magiluminescence":          {"mobility": 1.2},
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
    "Gelic Wings": {"mobility": 2.9, "debuff_imm": 0.05, "effect_dps": 10},  # KOD: Accessories/Eternity/GelicWings.cs; ortalamalar TAHMİN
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
    "The Queen's Stinger": {"apen": 3, "mobility": 1.0, "debuff_imm": 0.1, "active_dash": 0.9, "effect_dps": 9},  # KOD: Accessories/Eternity/QueenStinger.cs:46-48; ortalamalar TAHMİN
    "Necromantic Brew": {"def": 3, "debuff_imm": 0.10, "effect_dps": 45},
    "Tabi":                      {"mobility": 2.6, "active_dash": 1.0},
    "Master Ninja Gear":         {"mobility": 2.9, "dodge": 0.10, "active_dash": 1.0},
    "Betsy's Heart": {"mobility": 1.4, "debuff_imm": 0.2, "active_dash": 0.9, "effect_dps": 50},  # KOD: Accessories/Eternity/BetsysHeart.cs:47,; ortalamalar TAHMİN
    # Defense / Survival / Sustain
    "Shackle":                   {"def": 1},
    "Slimy Shield": {"def": 2, "mobility": 0.7, "debuff_imm": 0.1, "effect_dps": 4},  # KOD: Accessories/Eternity/SlimyShield.cs; ortalamalar TAHMİN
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
    "Reinforced Plating": {"def": 7, "dr": 0.055, "debuff_imm": 0.15},  # KOD: Accessories/Eternity/ReinforcedPlating.cs:24-47; ortalamalar TAHMİN
    "Remote Control": {"debuff_imm": 0.15, "effect_dps": 75},
    "Fused Lens": {"debuff_imm": 0.15, "effect_dps": 24, "crit": 0.15, "atk_spd": 0.15, "apen": 15, "regen": -3.5, "def": -20},  # KOD: Accessories/Eternity/FusedLens.cs:46-95,; ortalamalar TAHMİN
    "Pure Heart": {"apen": 14, "hp": 50, "mobility": 0.9, "debuff_imm": 0.35, "effect_dps": 40},  # KOD: Accessories/Eternity/PureHeart.cs
    "Dubious Circuitry": {"debuff_imm": 0.35, "effect_dps": 80, "crit": 0.12, "atk_spd": 0.2, "dr": 0.03, "regen": -5.0, "def": -10},  # KOD: Accessories/Eternity/DubiousCircuitry.cs; ortalamalar TAHMİN
    "Biotonic": {"def": 4, "lifesteal": 1.0, "dodge": 0.1, "debuff_imm": 0.25, "effect_dps": 5},  # KOD: Accessories/Eternity/BionomicCluster.cs
    "Magical Bulb": {"regen": 1.5, "debuff_imm": 0.2, "effect_dps": 110},  # KOD: Accessories/Eternity/MagicalBulb.cs
    "Lihzahrd Treasure Box": {"def": 8, "mobility": 0.6, "debuff_imm": 0.20, "effect_dps": 55},
    "Supreme Deathbringer Fairy": {"dr": 0.03, "mobility": 1.6, "active_dash": 0.9, "debuff_imm": 0.35, "effect_dps": 65, "atk_spd": 0.08},  # KOD: Accessories/Eternity/SupremeDeathbringerFairy.cs; ortalamalar TAHMİN
    "Chalice of the Moon": {"mobility": 1.2, "debuff_imm": 0.15, "effect_dps": 250},
    "Mutant Antibodies": {"dmg": 0.25, "regen": -0.7, "mobility": 1.0, "debuff_imm": 0.15},  # KOD: Accessories/Eternity/MutantAntibodies.cs:31-33; ortalamalar TAHMİN
    "Precision Seal": {"precision": 1.0, "debuff_imm": 0.10},
    "Agitating Lens": {"debuff_imm": 0.1, "atk_spd": 0.11, "dr": -0.06, "def": -6},  # KOD: Accessories/Eternity/AgitatingLens.cs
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
    "Feral Claws": {"atk_spd_Melee": 0.12},  # OYUN
    "Yoyo Glove": {"yoyo": 1},  # OYUN; see YOYO_GAIN
    "Yoyo Bag": {"yoyo": 2},  # OYUN: Yoyo Glove + string + counterweight
    "Berserker's Glove": {"def": 8, "atk_spd_Melee": 0.12},  # OYUN
    "Flesh Knuckles": {"def": 8},  # OYUN
    "Putrid Scent": {"dmg": 0.05, "crit": 0.05},  # OYUN
    "Magic Quiver": {"dmg_arrow": 0.10},  # OYUN
    "Celestial Emblem": {"dmg": 0.15, "cls": "Magic"},  # OYUN
    "Eye of the Golem": {"crit": 0.10},  # OYUN
    "Pygmy Necklace": {"minions": 1},  # OYUN
    "Necromantic Scroll": {"dmg": 0.10, "minions": 1, "cls": "Summon"},  # OYUN
    "Hercules Beetle": {"dmg": 0.15, "cls": "Summon"},  # OYUN
    "Apprentice's Scarf": {"dmg": 0.10, "sentries": 1, "cls": "Summon"},  # WIKI
    "Recon Scope": {"dmg": 0.10, "crit": 0.10, "cls": "Ranged"},
    "Celestial Shell":           {"def": 6, "dmg": 0.10, "crit": 0.02, "atk_spd_Melee": 0.10, "regen": 1.5},  # OYUN: skyStoneEffects writes meleeSpeed
    "Papyrus Scarab": {"dmg": 0.15, "minions": 1, "cls": "Summon"},
    # Enchantments (wiz_bonus: extra when upgraded by Wizard Enchantment)
    "Wizard Enchantment":        {"is_wizard": True},
    "Boreal Wood Enchantment": {"effect_dps": 11, "wiz_bonus": {"effect_dps": 34}},  # KOD: Accessories/Enchantments/BorealWoodEnchant.cs; ortalamalar TAHMİN
    "Cactus Enchantment": {"effect_dps": 8, "wiz_bonus": {"effect_dps": 60}},  # KOD: Accessories/Enchantments/CactusEnchant.cs; ortalamalar TAHMİN
    "Pumpkin Enchantment": {"regen": 1.0, "effect_dps": 6, "wiz_bonus": {"regen": 1.4, "effect_dps": 12}},  # KOD: Accessories/Enchantments/PumpkinEnchant.cs:67-82; ortalamalar TAHMİN
    "Copper Enchantment": {"effect_dps": 14, "wiz_bonus": {"effect_dps": 30}},  # KOD: Accessories/Enchantments/CopperEnchant.cs; ortalamalar TAHMİN
    "Tin Enchantment":           {"tin_cap": 0.25, "wiz_bonus": {"tin_cap": 0.35}},  # 2.0: +5%->+25% / Wiz +35%!
    "Silver Enchantment": {"effect_dps": 10, "wiz_bonus": {"effect_dps": 15}},
    "Tungsten Enchantment": {"effect_dps": 7, "wiz_bonus": {"effect_dps": 31}},  # KOD: Accessories/Enchantments/TungstenEnchant.cs
    "Jungle Enchantment": {"mobility": 1.5, "active_dash": 1.0, "effect_dps": 11, "wiz_bonus": {"mobility": 0.7, "effect_dps": 12}},  # KOD: Accessories/Enchantments/JungleEnchant.cs:88-106
    "Ninja Enchantment": {"effect_dps": 8, "wiz_bonus": {"effect_dps": 33}},  # KOD: Accessories/Enchantments/NinjaEnchant.cs; ortalamalar TAHMİN
    "Gladiator Enchantment": {"dr": 0.05, "effect_dps": 13, "wiz_bonus": {"dr": 0.05, "effect_dps": 43}},  # KOD: Accessories/Enchantments/GladiatorEnchant.cs:113-215,; ortalamalar TAHMİN
    "Fossil Enchantment": {"revive": 40.0, "wiz_bonus": {"revive": 200.0}, "regen": 1.0},  # KOD: Accessories/Enchantments/FossilEnchant.cs; ortalamalar TAHMİN
    "Crimson Enchantment": {"mobility": 0.5, "lifesteal": 0.8, "wiz_bonus": {"mobility": 0.3, "lifesteal": 1.6}},  # KOD: Accessories/Enchantments/CrimsonEnchant.cs:54-60; ortalamalar TAHMİN
    "Shadow Enchantment": {"effect_dps": 28, "wiz_bonus": {"effect_dps": 13}},  # KOD: ShadowEnchant.cs; ortalamalar TAHMİN
    "Bee Enchantment": {"mobility": 1.6, "effect_dps": 15, "wiz_bonus": {"mobility": 0.7, "effect_dps": 37}, "regen": 0.8},  # KOD: Accessories/Enchantments/BeeEnchant.cs; ortalamalar TAHMİN
    "Obsidian Enchantment": {"debuff_imm": 0.1, "effect_dps": 17, "wiz_bonus": {"effect_dps": 65}},  # KOD: Accessories/Enchantments/ObsidianEnchant.cs; ortalamalar TAHMİN
    "Molten Enchantment": {"dmg": 0.09, "effect_dps": 12, "wiz_bonus": {"dmg": 0.06, "effect_dps": 45}},  # KOD: MoltenAmplifyBuff.cs; ortalamalar TAHMİN
    "Necro Enchantment": {"dmg": 0.12, "wiz_bonus": {"dmg": 0.04}},
    "Palladium Enchantment": {"regen": 1.0, "effect_dps": 12, "wiz_bonus": {"regen": 0.67, "effect_dps": 13}},  # KOD: Accessories/Enchantments/PalladiumEnchant.cs; ortalamalar TAHMİN
    "Cobalt Enchantment": {"mobility": 0.8, "effect_dps": 25, "wiz_bonus": {"effect_dps": 25}},  # KOD: CobaltEnchant.cs; ortalamalar TAHMİN
    "Mythril Enchantment": {"atk_spd": 0.08, "wiz_bonus": {"atk_spd": 0.05}},
    "Orichalcum Enchantment": {"effect_dps": 21, "wiz_bonus": {"effect_dps": 9}},
    "Adamantite Enchantment":    {"adam_spd": 0.20, "wiz_bonus": {"adam_spd": 0.33}},  # 2.0: +20%/+33% (halved homing!)
    "Titanium Enchantment": {"dr": 0.08, "effect_dps": 27, "wiz_bonus": {"dr": 0.02, "effect_dps": 0}},
    "Forbidden Enchantment": {"effect_dps": 40, "wiz_bonus": {"effect_dps": 55}},  # KOD: Accessories/Enchantments/ForbiddenEnchant.cs; ortalamalar TAHMİN
    "Hallowed Enchantment":      {"heal_mult": 0.10, "overheal": 100.0, "wiz_bonus": {"heal_mult": 0.05, "overheal": 50.0}},  # 2.0 rework!
    "Chlorophyte Enchantment": {"mobility": 0.6, "effect_dps": 42, "wiz_bonus": {"effect_dps": 55}, "active_dash": 1.0},  # KOD: ChlorophyteEnchant.cs
    "Turtle Enchantment": {"atk_spd": 0.03, "wiz_bonus": {"atk_spd": 0.02}, "mobility": 0.8},  # KOD: Accessories/Enchantments/TurtleEnchant.cs; ortalamalar TAHMİN
    "Shroomite Enchantment": {"effect_dps": 45, "wiz_bonus": {"dmg": 0.043, "crit": 0.043, "effect_dps": 30}, "dmg": 0.04, "crit": 0.04},  # KOD: MushroomPowerBuff.cs; ortalamalar TAHMİN
    "Spectre Enchantment": {"revive": 100.0, "effect_dps": 35, "wiz_bonus": {"revive": 200.0, "effect_dps": 35}},  # KOD: Accessories/Enchantments/SpectreEnchant.cs; ortalamalar TAHMİN
    "Spooky Enchantment": {"effect_dps": 90, "wiz_bonus": {"effect_dps": 55}},  # KOD: SpookyEnchant.cs; ortalamalar TAHMİN
    "Beetle Enchantment": {"dr": 0.11, "effect_dps": 80, "wiz_bonus": {"dr": 0.055, "effect_dps": 40}},  # KOD: Accessories/Enchantments/BeetleEnchant.cs; ortalamalar TAHMİN
    "Valhalla Knight Enchantment": {"mobility": 0.0},
    # Forces
    "Force of Timber": {"effect_dps": 500},
    "Force of Terra": {"crit": 0.03, "effect_dps": 650},  # KOD: Accessories/Forces/TerraForce.cs:51-134; ortalamalar TAHMİN
    "Force of Earth": {"dr": 0.12, "atk_spd": 0.08, "adam_spd": 0.15, "regen": 2.5, "effect_dps": 150},  # KOD: Accessories/Forces/EarthForce.cs:81-182; ortalamalar TAHMİN
    "Force of Nature": {"dmg": 0.2, "lifesteal": 2.5, "effect_dps": 575},  # KOD: NatureForce.cs:45
    "Force of Life": {"dmg": 0.2, "dr": 0.08, "mobility": 4.5, "effect_dps": 425},  # KOD: Accessories/Forces/LifeForce.cs:44-63,
    "Force of Death": {"mobility": 2.5, "active_dash": 1.2, "effect_dps": 850},
    "Force of Spirit": {"revive": 200.0, "heal_mult": 0.15, "overheal": 150.0, "effect_dps": 350},
    "Force of Will": {"dr": 0.1, "mobility": 0.3, "effect_dps": 800},  # KOD: Accessories/Forces/WillForce.cs:33-54,; ortalamalar TAHMİN
    "Force of Cosmos": {"mobility": 1.9, "effect_dps": 1500},  # KOD: Accessories/Forces/CosmoForce.cs:78-140; ortalamalar TAHMİN
    # Souls
    "Berserker's Soul": {"dmg": 0.22, "crit": 0.10, "atk_spd": 0.20, "cls": "Melee", "yoyo": 2},  # KOD: Accessories/Souls/BerserkerSoul.cs
    "Sniper's Soul": {"dmg": 0.22, "crit": 0.10, "apen": 5, "cls": "Ranged"},
    "Arch Wizard's Soul": {"dmg": 0.22, "crit": 0.10, "cls": "Magic"},
    "Conjurist's Soul": {"dmg": 0.22, "minions": 3, "cls": "Summon"},
    "Colossus Soul": {"def": 10, "hp": 50, "dr": 0.20, "regen": 2.0, "heal_mult": 0.33, "debuff_imm": 0.90},
    "Supersonic Soul": {"mobility": 4.5, "active_dash": 1.2, "dodge": 0.167, "iframe": 1.0, "debuff_imm": 0.15},  # KOD: Accessories/Souls/SupersonicSoul.cs:96-99, same
    "Flight Mastery Soul":       {"mobility": 5.2},
    "Soul of the Universe": {"dmg": 0.50, "crit": 0.25, "atk_spd": 0.25, "minions": 3, "yoyo": 2},
    # DimensionSoul.cs runs FlightMasterySoul.AddEffects: its 5.2 mobility + DASH_MOBILITY 2.5 for the dash
    "Soul of Dimensions": {"def": 12, "hp": 100, "dr": 0.2, "regen": 2.0, "heal_mult": 0.33, "mobility": 7.7, "active_dash": 1.5, "dodge": 0.167, "iframe": 1.0, "debuff_imm": 0.9, "effect_dps": 20},  # KOD: Accessories/Souls/DimensionSoul.cs; ortalamalar TAHMİN
    # TerrariaSoul.cs runs every Force's UpdateAccessory: Earth 0.12 + Ambrosia 0.08 + GladiatorSpirit 0.10 DR, the dash of Death, the speed of Cosmos and Will.
    # It replaces the Force attacks with Terra Bolts (effect_dps) and gives no wings; Nature's +20% damage comes from an attack it turns off.
    "Soul of Terraria": {"dmg": 0.2, "dr": 0.30, "regen": 2.5, "lifesteal": 2.5, "mobility": 4.7, "active_dash": 1.2, "revive": 300.0, "heal_mult": 0.15, "overheal": 150.0, "atk_spd": 0.08, "adam_spd": 0.15, "crit": 0.03, "effect_dps": 2000},  # KOD: Accessories/Souls/TerrariaSoul.cs; ortalamalar TAHMİN
    # 0.05 DR of its own + Reinforced Plating 0.04 + Deerclawps 0.03; Pure Heart's armor penetration, Squeaky Toy's dodge, Nymph's Perfume's healing
    "Soul of the Master": {"dmg": 0.12, "crit": 0.24, "dr": 0.12, "def": 7, "apen": 14, "dodge": 0.1, "lifesteal": 1.0, "hp": 50, "regen": 2.5, "mobility": 3.0, "precision": 1.0, "active_dash": 1.5, "debuff_imm": 0.95, "effect_dps": 1500, "atk_spd": 0.2},  # KOD: Accessories/Souls/MasochistSoul.cs:93-94,; ortalamalar TAHMİN
    # EternitySoul.cs: its own 100 def, 250% damage, 100% crit and speed, 20 minion and 10 sentry slots, max HP x5, 0.4 DR and 8 life regen;
    # the rest is the Terraria and Master rows above plus the movement of Dimensions, with one dash
    "Soul of Eternity": {"def": 107, "hp_mult": 5.0, "hp": 50, "dr": 0.82, "regen": 9.0, "heal_mult": 0.48, "dmg": 2.82, "crit": 1.27, "atk_spd": 1.28, "adam_spd": 0.15, "apen": 14, "minions": 20, "sentries": 10, "yoyo": 2,
                         "mobility": 10.4, "active_dash": 1.5, "dodge": 0.267, "iframe": 1.0, "lifesteal": 3.5, "revive": 300.0, "overheal": 150.0, "precision": 1.0, "debuff_imm": 1.0, "effect_dps": 3520},  # KOD: Accessories/Souls/EternitySoul.cs; ortalamalar TAHMİN
    "Verdant Doomsayer Mask": {"regen": 1.5, "debuff_imm": 0.35, "effect_dps": 125},  # KOD: Accessories/Eternity/VerdantDoomsayerMask.cs
    "Mark of the Master": {"dmg": 0.08, "crit": 0.08, "dr": 0.05, "precision": 1.0, "active_dash": 0.9, "mobility": 1.6, "debuff_imm": 0.65, "effect_dps": 340},  # KOD: Accessories/Eternity/MarkoftheMaster.cs; ortalamalar TAHMİN
    "Lithospheric Lantern": {"debuff_imm": 0.30, "effect_dps": 60},
    "Burning Desire": {"graze": 0.30, "debuff_imm": 0.05},
    "Anabasis Cell": {"revive": 1.0, "debuff_imm": 0.25},
    # v5: Fargo items that were missing
    "Ancient Cobalt Enchantment": {"mobility": 0.6, "effect_dps": 5, "wiz_bonus": {"mobility": 0.4, "effect_dps": 18}},  # KOD: Accessories/Enchantments/AncientCobaltEnchant.cs; ortalamalar TAHMİN
    "Ancient Hallowed Enchantment": {"effect_dps": 90, "wiz_bonus": {"effect_dps": 70}},  # KOD: Accessories/Enchantments/AncientHallowEnchant.cs (TAHMİN: effect_dps, wiz_bonus.effect_dps)
    "Ancient Shadow Enchantment": {"effect_dps": 16, "wiz_bonus": {"effect_dps": 64}},  # KOD: Accessories/Enchantments/AncientShadowEnchant.cs (TAHMİN: effect_dps, wiz_bonus.effect_dps)
    "Apprentice Enchantment": {"effect_dps": 35, "wiz_bonus": {"effect_dps": 17}},  # KOD: Accessories/Enchantments/ApprenticeEnchant.cs (TAHMİN: effect_dps, wiz_bonus.effect_dps)
    "Dark Artist Enchantment": {"effect_dps": 100, "wiz_bonus": {"effect_dps": 60}},  # KOD: Accessories/Enchantments/DarkArtistEnchant.cs (TAHMİN: effect_dps, wiz_bonus.effect_dps)
    "Ash Wood Enchantment": {"debuff_imm": 0.05, "effect_dps": 6, "wiz_bonus": {"effect_dps": 12}},  # KOD: Accessories/Enchantments/AshWoodEnchant.cs (TAHMİN: debuff_imm, effect_dps, wiz_bonus.effect_dps)
    "Crystal Assassin Enchantment": {"mobility": 2.2, "active_dash": 1.0, "crit": 0.02, "wiz_bonus": {"active_dash": 0.3}},  # KOD: Accessories/Enchantments/CrystalAssassinEnchant.cs (TAHMİN: mobility, active_dash, crit, wiz_bonus.active_dash)
    "Ebonwood Enchantment": {"dr": 0.05, "effect_dps": 6, "wiz_bonus": {"dr": 0.04, "effect_dps": 14}},  # KOD: Accessories/Enchantments/EbonwoodEnchant.cs (TAHMİN: dr, effect_dps, wiz_bonus.dr, wiz_bonus.effect_dps)
    "Snow Enchantment": {"effect_dps": 10, "wiz_bonus": {"effect_dps": 30}},  # KOD: Accessories/Enchantments/SnowEnchant.cs (TAHMİN: effect_dps, wiz_bonus.effect_dps)
    "Frost Enchantment": {"effect_dps": 60, "wiz_bonus": {"effect_dps": 40}},  # KOD: Accessories/Enchantments/FrostEnchant.cs (TAHMİN: effect_dps, wiz_bonus.effect_dps)
    "Huntress Enchantment": {"effect_dps": 100, "wiz_bonus": {"effect_dps": 70}},  # KOD: Accessories/Enchantments/HuntressEnchant.cs:85-125; ortalamalar TAHMİN
    "Red Riding Enchantment": {"effect_dps": 220, "wiz_bonus": {"effect_dps": 60}},  # KOD: Accessories/Enchantments/RedRidingEnchant.cs:62-85; ortalamalar TAHMİN
    "Iron Enchantment": {"dr": 0.025, "wiz_bonus": {"dr": 0.025}},  # KOD: Accessories/Enchantments/IronEnchant.cs:92-96; ortalamalar TAHMİN
    "Lead Enchantment": {"debuff_imm": 0.1, "effect_dps": 8, "wiz_bonus": {"debuff_imm": 0.05, "effect_dps": 16}},  # KOD: Accessories/Enchantments/LeadEnchant.cs (TAHMİN: debuff_imm, wiz_bonus.debuff_imm)
    "Meteor Enchantment": {"mobility": 1.2, "effect_dps": 7, "wiz_bonus": {"effect_dps": 25}},  # KOD: Accessories/Enchantments/MeteorEnchant.cs (TAHMİN: mobility, effect_dps, wiz_bonus.effect_dps)
    "Monk Enchantment": {"mobility": 2.0, "active_dash": 1.2, "effect_dps": 50, "wiz_bonus": {"effect_dps": 75}},  # KOD: Accessories/Enchantments/MonkEnchant.cs (TAHMİN: mobility, active_dash, effect_dps, wiz_bonus.effect_dps)
    "Shinobi Infiltrator Enchantment": {"mobility": 2.3, "active_dash": 1.4, "effect_dps": 110, "wiz_bonus": {"effect_dps": 65}},  # KOD: Accessories/Enchantments/ShinobiEnchant.cs (TAHMİN: mobility, active_dash, effect_dps, wiz_bonus.effect_dps)
    "Nebula Enchantment": {"dmg": 0.1, "regen": 1.5, "effect_dps": 450, "wiz_bonus": {"effect_dps": 300}},  # KOD: Accessories/Enchantments/NebulaEnchant.cs (TAHMİN: dmg, regen, effect_dps, wiz_bonus.effect_dps)
    "Solar Enchantment": {"dr": 0.1, "effect_dps": 950, "wiz_bonus": {"effect_dps": 620}},  # KOD: Accessories/Enchantments/SolarEnchant.cs; ortalamalar TAHMİN
    "Stardust Enchantment": {"dodge": 0.04, "effect_dps": 40},  # KOD: Accessories/Enchantments/StardustEnchant.cs (TAHMİN: dodge, effect_dps)
    "Vortex Enchantment": {"effect_dps": 290, "wiz_bonus": {"effect_dps": 290}},  # KOD: Accessories/Enchantments/VortexEnchant.cs; ortalamalar TAHMİN
    "Palm Wood Enchantment": {"effect_dps": 11, "wiz_bonus": {"effect_dps": 186}},  # KOD: Accessories/Enchantments/PalmWoodEnchant.cs; ortalamalar TAHMİN
    "Pearlwood Enchantment": {"crit": 0.04, "effect_dps": 12, "wiz_bonus": {"crit": 0.03, "effect_dps": 12}},  # KOD: Accessories/Enchantments/PearlwoodEnchant.cs (TAHMİN: crit, effect_dps, wiz_bonus.crit, wiz_bonus.effect_dps)
    "Rich Mahogany Enchantment": {"dr": 0.03, "mobility": 0.4, "wiz_bonus": {"dr": 0.06}},  # KOD: Accessories/Enchantments/RichMahoganyEnchant.cs (TAHMİN: dr, mobility, wiz_bonus.dr)
    "Shadewood Enchantment": {"effect_dps": 12, "wiz_bonus": {"effect_dps": 30, "apen": 5}},  # KOD: Accessories/Enchantments/ShadewoodEnchant.cs (TAHMİN: effect_dps, wiz_bonus.effect_dps, wiz_bonus.apen)
    "Rain Enchantment": {"dodge": 0.03, "mobility": 0.2},  # KOD: Accessories/Enchantments/RainEnchant.cs (TAHMİN: dodge, mobility)
    "Spider Enchantment": {"crit": 0.08, "effect_dps": 60, "wiz_bonus": {"crit": 0.07, "effect_dps": 25}},  # KOD: Accessories/Enchantments/SpiderEnchant.cs (TAHMİN: effect_dps, wiz_bonus.effect_dps)
    "Squire Enchantment": {"mobility": 0.3, "wiz_bonus": {"mobility": 0.3}},  # KOD: Accessories/Enchantments/SquireEnchant.cs (TAHMİN: mobility, wiz_bonus.mobility)
    "Tiki Enchantment": {"dmg": 0.06, "cls": "Summon", "wiz_bonus": {"dmg": 0.04}},  # KOD: FargoGlobalItem.cs:266-291,; ortalamalar TAHMİN
    "Celestial Rune": {"debuff_imm": 0.1, "effect_dps": 80},  # KOD: Accessories/Eternity/CelestialRune.cs (TAHMİN: debuff_imm, effect_dps)
    "Crystal Skull": {"dmg": 0.15, "dr": -0.15, "debuff_imm": 0.05, "effect_dps": 8},  # KOD: Accessories/Eternity/CrystalSkull.cs (TAHMİN: debuff_imm, effect_dps)
    "Deerclawps": {"mobility": 0.3, "dr": 0.03, "debuff_imm": 0.1, "effect_dps": 15},  # KOD: Accessories/Eternity/Deerclawps.cs (TAHMİN: mobility, dr, debuff_imm, effect_dps)
    "Dread Shell": {"def": 2, "dodge": 0.03, "debuff_imm": 0.1, "effect_dps": 35, "dmg": 0.08},  # KOD: BloodDrinkerBuff.cs; ortalamalar TAHMİN
    "Eurus Socks": {"mobility": 1.2},  # KOD: Accessories/Eternity/EurusSock.cs (TAHMİN: mobility)
    "Freezing Lungs": {"def": 4, "debuff_imm": 0.05, "effect_dps": 4},  # KOD: AccessoryEffectsPlayer.cs:100-113; ortalamalar TAHMİN
    "Gutted Heart": {"hp": 40, "dodge": 0.02},  # KOD: Accessories/Eternity/GuttedHeart.cs (TAHMİN: hp, dodge)
    "Rotting Heart": {"mobility": 0.3, "effect_dps": 25},  # KOD: Accessories/Eternity/RottingHeart.cs (TAHMİN: mobility, effect_dps)
    "Pungent Eyeball": {"apen": 10, "debuff_imm": 0.05},  # KOD: Accessories/Eternity/PungentEyeball.cs (TAHMİN: apen, debuff_imm)
    "Ice Queen's Tiara": {"def": 5, "dr": 0.05, "dodge": 0.03, "effect_dps": 50},  # KOD: Accessories/Eternity/IceQueensTiara.cs (TAHMİN: dodge, effect_dps)
    "Pumpking's Cape": {"crit": 0.1, "lifesteal": 0.5, "dodge": 0.03},  # KOD: Accessories/Eternity/PumpkingsCape.cs (TAHMİN: lifesteal, dodge)
    "Saucer Control Console": {"debuff_imm": 0.1, "effect_dps": 130},  # KOD: Accessories/Eternity/SaucerControlConsole.cs (TAHMİN: debuff_imm, effect_dps)
    "Nymph's Perfume": {"lifesteal": 1.0, "debuff_imm": 0.05},  # KOD: Accessories/Eternity/NymphsPerfume.cs (TAHMİN: debuff_imm)
    "Squeaky Toy": {"dodge": 0.1},  # KOD: Accessories/Eternity/SqueakyToy.cs
    "Wretched Pouch": {"dr": -0.05, "debuff_imm": 0.05, "effect_dps": 60},  # KOD: Accessories/Eternity/WretchedPouch.cs (TAHMİN: dr, debuff_imm, effect_dps)
    "Wyvern Feather": {"mobility": 0.8, "debuff_imm": 0.1},  # KOD: Accessories/Eternity/WyvernFeather.cs (TAHMİN: mobility, debuff_imm)
    "Devilshield": {"def": 10, "dr": 0.12},  # KOD: Accessories/Devilshield.cs (TAHMİN: dr)
    "Hallowed Pendant": {"iframe": 1.0, "effect_dps": 15},  # KOD: Accessories/HallowedPendant.cs (TAHMİN: effect_dps)
    "Cosmic Core": {"dmg": 0.1, "debuff_imm": 0.05},  # KOD: Accessories/Expert/UniverseCore.cs (TAHMİN: dmg, debuff_imm)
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
        |Ice Boomerang|Enchanted Sword|Blade of Grass|Starfury|Platinum/Gold Bow|Boomstick|Minishark|Diamond Staff|Feral Claws
        |Vilethorn|Snapthorn|Abigail's Flower|Flinx Staff|Vampire Frog Staff""",
    3: "Ninja Armor|Slimy Shield|Ninja Enchantment|Demon Scythe",
    4: "Amphibian Boots|Spectre Boots|Tiger Climbing Gear|Shield of Cthulhu|Agitating Lens|Demon/Tendon Bow|The Rotted Fork|Eyeleash",
    6: "Shadow Armor|Worm Scarf|Obsidian Armor|Shadow Enchantment",
    7: """Lightning Boots|Frostspark Boots|Lightning/Frostspark Boots|Bundle of Horseshoe Balloons|Brain of Confusion|Crimson Armor
        |Molten Armor|Fossil Enchantment|Crimson Enchantment|Molten Enchantment|Obsidian Enchantment|Volcano|Musket
        |Molten Fury|Star Cannon|Space Gun|Imp Staff|Meteor Armor|Fossil Armor|Apprentice's Scarf""",
    8: "The Queen's Stinger|Stinger Necklace|Hive Pack|Terraspark Boots|Bee Enchantment|The Bee's Knees|Beenades|Hornet Staff|Bee Armor|Pygmy Necklace",
    9: """Necromantic Brew|Cobalt Shield|Obsidian Shield|Necro Enchantment|Necro Armor|Sunfury|Night's Edge|Phoenix Blaster
        |Hellwing Bow|Water Bolt|Spinal Tap|Flower of Fire""",
    10: "Houndius Shootius",
    11: "Zephyrus Boots|Supreme Deathbringer Fairy|Biotonic|Sparkling Adoration|Nekomi Armor",
    12: """Fairy Wings|Harpy Wings|Frozen Wings|Ankh Shield|Cross Necklace|Star Veil|Charm of Myths
        |Mana Cloak|Warrior Emblem|Ranger Emblem|Sorcerer Emblem|Summoner Emblem|Wizard Enchantment|Palladium Enchantment
        |Cobalt Enchantment|Mythril Enchantment|Orichalcum Enchantment|Adamantite Enchantment|Titanium Enchantment
        |Forbidden Enchantment|Spider Armor|Forbidden Armor|Adamantite Armor|Titanium Armor|Cobalt Armor|Palladium Armor|Mythril Armor|Orichalcum Armor|Frost Armor
        |Chain Guillotines|Obsidian Swordfish|Titanium Repeater|Magic Dagger|Flower of Frost|Firecracker|Magic Quiver|Berserker's Glove|Yoyo Glove|Yoyo Bag|Flesh Knuckles|Putrid Scent
        |Shadowflame Knife|Drippler Crippler|Bananarang|Dart Rifle|Dart Rifle/Pistol|Onyx Blaster|Daedalus Stormbow
        |Sky Fracture|Crystal Serpent|Meteor Staff|Cool Whip|Golden Shower|Nimbus Rod|Sanguine Staff""",
    13: "Crystal Assassin Armor|Gelic Wings|Blade Staff",
    15: "Remote Control|Hallowed Enchantment|Hallowed Armor|Megashark|Super Star Shooter|Durendal|Death Sickle|Ghastly Glaive|Tome of Infinite Wisdom|Squire Armor|Monk Armor|Huntress Armor|Apprentice Armor",
    16: "Reinforced Plating|Refractor Blaster",
    17: """Butterfly Wings|Flame Wings|Fused Lens|Aeolus Boots|Pure Heart|Dubious Circuitry|Avenger Emblem|Fire Gauntlet
        |Chlorophyte Enchantment|Turtle Enchantment|Turtle Armor|True Night's Edge|True Excalibur|Chlorophyte Shotbow|Twinrangs
        |Chlorophyte Armor|Chlorophyte Partisan|Venom Staff|Celestial Emblem""",
    19: """Spooky Wings|Festive Wings|Tabi|Master Ninja Gear|Frozen Shield|Hero Shield|Paladin's Shield|Magical Bulb
        |Lithospheric Lantern|Papyrus Scarab|Shroomite Enchantment|Spectre Enchantment|Spooky Enchantment|Shroomite Armor
        |Spectre Armor|Spooky Armor|Terra Blade|The Dicer|Vampire Knives|Snowman Cannon|Chain Gun|Razorpine|Blizzard Staff
        |Morning Star|Dark Harvest|Raven Staff|Seedler|Nail Gun|Resonance Scepter|Tiki Armor|Necromantic Scroll|Hercules Beetle""",
    20: """Lihzahrd Treasure Box|Destroyer Emblem|Recon Scope|Celestial Shell|Beetle Enchantment|Valhalla Knight Enchantment
        |Beetle Armor|Shroomite Helmet + Red Riding Dress + Red Riding Leggings|Influx Waver|Laser Machinegun|Xeno Staff|Xenopopper|Staff of Earth
        |Beetle Scale Armor|Valhalla Knight Armor|Shinobi Infiltrator Armor|Red Riding Armor|Dark Artist Armor|Eye of the Golem
        |Chlorophyte Mask + Valhalla Knight's Breastplate + Shinobi Infiltrator's Pants""",
    21: "Betsy's Wings|Betsy's Heart|Betsy's Wrath|Dragon's Breath",
    22: "Fishron Wings|Mutant Antibodies|Tsunami|Razorblade Typhoon",
    23: "Empress Wings|Soaring Insignia|Precision Seal|Eventide|Stellar Tune|Kaleidoscope|Terraprisma",
    24: """Verdant Doomsayer Mask|Gaia Armor|Gaia Offense Armor|Daybreak|Solar Eruption|Vortex Beater|Phantasm|Nebula Blaze|Nebula Arcanum
        |Stardust Dragon Staff|Stardust Cell Staff""",
    25: """Celestial Starboard|Chalice of the Moon|Mark of the Master|Force of Timber|Force of Terra|Force of Earth|Force of Nature
        |Force of Life|Force of Death|Force of Spirit|Force of Will|Berserker's Soul|Sniper's Soul|Arch Wizard's Soul
        |Conjurist's Soul|Colossus Soul|Supersonic Soul|Flight Mastery Soul|Solar Flare Armor|Vortex Armor|Nebula Armor
        |Stardust Armor|Zenith|Star Wrath|S.D.M.G.|Last Prism|Lunar Flare|Leash of Cthulhu|The Big Sting""",
    34: "Force of Cosmos|Eridanus Armor",
    35: """Burning Desire|Anabasis Cell|Soul of the Universe|Soul of Dimensions|Soul of Terraria|Soul of the Master|Styx Armor
        |The Blender|Gemini Glaives|Dragon's Demise|Nuke Fishron|Diffractor Blaster|Omniscience Staff|Staff of Unleashed Ocean""",
    # post-Mutant: never in the 35 fights' own builds, only in ease.END_GEAR
    36: "Styx Gazer|Soul of Eternity|Eternal Armor|The Penetrator|Phantasmal Leash of Cthulhu|Slime Rain|Sparkling Love|Sparkling Love - Summon|The Biggest Sting|The Guardian",
}
ITEM_MIN_BOSS: Dict[str, int] = {
    name.strip(): idx for idx, names in _GATES.items() for name in names.split("|")
}
for _idx, _names in {  # v5 additions
    1: "Acorn Hammer|Sparkthrower|Soulpiercer|Ghastlight|Razorleaf Staff|Ice Blade|Terragrim|Amazon|Sandgun|Blood Rain Bow|Thunder Zapper|Ruby Staff|Emerald Staff|Slime Staff|Leather Whip|Silver Skewer|Death Bloom|Rolling Cactus Staff|Tail Whip|Ancient Cobalt Enchantment|Ash Wood Enchantment|Ebonwood Enchantment|Snow Enchantment|Iron Enchantment|Lead Enchantment|Palm Wood Enchantment|Rich Mahogany Enchantment|Shadewood Enchantment|Rain Enchantment|Crystal Skull|Eurus Socks|Nymph's Perfume|Squeaky Toy|Explorer Armor|Squirreltech Armor",
    2: "Splintering Chainsaw|Acorn Cannon|Boreal Staff|Dynamite Squirrel Staff",
    3: "Slime King's Slasher",
    4: "Light's Bane|Blood Butcherer|Ball O' Hurt|The Undertaker|Crimson Rod|Gray Zapinator|Ommatophore Staff|Organ Pile|Desert Eagle|Mantis Blade|Rocksong|Ancient Shadow Enchantment|Freezing Lungs|Bramblemage Armor",
    5: "Gilded Sceptre|Sisyphean Gauntlet|Spirit Longbow|Nekhakha",
    6: "The Blastbiter|Lightning Glaive|Rotting Heart|Adept Armor",
    7: "Ballista Rod|Flameburst Rod|Explosive Trap Rod|The Meatball|Flamarang|Mind Break|Bursting Bulb|Jade Dragon|Dark Tome|Meteor Enchantment|Gutted Heart",
    8: "Bee Keeper|Blowgun|Bee Gun|Hive Staff|The Small Sting",
    9: "Muramasa|Blue Moon|Cascade|Handgun|Quad-Barrel Shotgun|Magic Missile|Aqua Scepter|Book of Skulls|Flamelash|The Bone Zone",
    10: "Lucy the Axe|Pew-matic Horn|Weather Pain|Deerclawps",
    12: "Breaker Blade|Fetid Baghnakhs|Dao of Pow|Sergeant United Shield|Amarok|Hel-Fire|Ice Sickle|Clockwork Assault Rifle|Uzi|Shotgun|Gatligator|Laser Rifle|Life Drain|Cursed Flames|Crystal Storm|Frost Staff|Medusa Head|Spider Staff|Queen Spider Staff|Pirate Staff|Vineslinger|Mahoguny|Overgrown Key|Flesh Hand|Captain's Handcannon|The Pirate Canon|Runeflame Staff|Frost Enchantment|Pearlwood Enchantment|Spider Enchantment|Dread Shell|Pungent Eyeball|Wretched Pouch|Wyvern Feather",
    13: "Slime Queen's Scepter|Crystal Assassin Enchantment",
    14: "The Baron's Tusk|Naval Rustrifle|Rose Tinted Visor|Decrepit Airstrike Remote",
    15: "Ballista Cane|Flameburst Cane|Explosive Trap Cane|Yelets|Excalibur|Light Discs|Flamethrower|Hallowed Repeater|Phantom Phoenix|Unholy Trident|Destroyer Gun|Voltaic Chain|Ancient Hallowed Enchantment|Apprentice Enchantment|Huntress Enchantment|Monk Enchantment|Squire Enchantment|Hallowed Pendant",
    16: "Refractor Blaster",
    17: "Rainbow Rod|Magical Harp|Optic Staff|Twinrangs",
    18: "Enchanted Lifeblade|Crystalline Congregation|Lightslinger|Expixive Staff",
    19: "The Eye of Cthulhu|Kraken|Paladin's Hammer|Flower Pow|Scourge of the Corruptor|The Horseman's Blade|Christmas Tree Sword|North Pole|Venus Magnum|Tactical Shotgun|Sniper Rifle|Rocket Launcher|Stake Launcher|Candy Corn Rifle|Piranha Gun|Pulse Bow|Nettle Burst|Leaf Blower|Wasp Gun|Magnet Sphere|Spectre Staff|Shadowbeam Staff|Inferno Fork|Toxic Flask|Bat Scepter|Rainbow Gun|Pygmy Staff|Deadly Sphere Staff|Staff of the Frost Hydra|The Dicer|Tiki Enchantment|Ice Queen's Tiara|Pumpking's Cape",
    20: "Ballista Staff|Flameburst Staff|Explosive Trap Staff|Possessed Hatchet|Golem Fist|Stynger|Celebration|Electrosphere Launcher|Heat Ray|Charged Blaster Cannon|The Rockslide|Dark Artist Enchantment|Shinobi Infiltrator Enchantment|Saucer Control Console|Devilshield",
    21: "Flying Dragon|Sky Dragon's Fury|Aerial Bane|Dragon's Breath|Red Riding Enchantment",
    22: "Flairon|Bubble Gun|Tempest Staff|Fish Stick",
    23: "Starlight|Nightglow|Prisma Regalia",
    24: "Celestial Rune",
    25: "Miss Drakovi's Fishing Pole - Melee|Miss Drakovi's Fishing Pole - Ranged|Miss Drakovi's Fishing Pole - Magic|Miss Drakovi's Fishing Pole - Minion|Terrarian|Meowmere|Celebration Mk2|Lunar Portal Staff|Rainbow Crystal Staff|Hell Zone|Rockeater Launcher|Big Brain Buster|Slime Slinging Slasher|The Regurgitator|Twilight Compendium|Leash of Cthulhu|The Big Sting|Nebula Enchantment|Solar Enchantment|Stardust Enchantment|Vortex Enchantment",
    34: "Cosmic Core",
    35: "The Destroyer Whip|Destruction Cannon|The Landslide|Umbra Regalia|The Blender|Gemini Glaives|Dragon's Demise|Nuke Fishron|Diffractor Blaster|Omniscience Staff|Staff of Unleashed Ocean",
}.items():
    ITEM_MIN_BOSS.update(dict.fromkeys(_names.split("|"), _idx))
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
    # TAHMİN: share of the fight you can stay close / at middle range / far (the direction is KOD: how far the boss keeps away)
    reach_uptime: Tuple[float, float, float] = (0.65, 0.85, 1.0)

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
# Vanilla boss'lar: OYUN (NPC.SetDefaults) + EMode kodu (Content/Bosses/VanillaEternity).
# HP: ölene kadar verilmesi gereken toplam hasar (Mutant Eternity'de faz 1 can barının 1/3'ünü alır, sonra tam dolar; Deviantt Masochist'te yarıda dolar).
# def ve DR: fazlara göre ortalama.
BOSSES: List[BossProfile] = [
    # --- PRE-HARDMODE (11) ---
    BossProfile(1, "Trojan Squirrel", "Pre-HM", "Pre-Boss #1",
        (1850, 3700, 3700, 5550), (2, 2), (24, 48, 48, 64), (0.0, 0.0),
        {"burst": 6, "pierce": 9, "homing": 4, "mobility": 6, "def_dr": 6, "sustain": 5, "debuff": 2},
        flags=("multi_part",), target_ttk=45.0, reach_uptime=(0.85, 0.95, 1)),
    BossProfile(2, "King Slime", "Pre-HM", "Pre-Boss #2",
        (2000, 2800, 2800, 3570), (10, 10), (40, 64, 59, 80), (0.0, 0.0),
        {"burst": 6, "pierce": 5, "homing": 5, "mobility": 7, "def_dr": 6, "sustain": 5, "debuff": 3},
        target_ttk=45.0, reach_uptime=(0.85, 0.95, 1)),
    BossProfile(3, "Eye of Cthulhu", "Pre-HM", "Early Pre-HM",
        (2800, 3640, 3640, 4641), (5, 12), (20, 34, 64, 86), (0.0, 0.0),
        {"burst": 7, "pierce": 5, "homing": 6, "mobility": 8, "def_dr": 6, "sustain": 6, "debuff": 4},
        time_limit=540.0, limit_label="Şafak Despawn (540s)", target_ttk=50.0, reach_uptime=(0.55, 0.85, 1)),
    BossProfile(4, "Cursed Coffin", "Pre-HM", "Post-EoC",
        (3500, 7000, 7000, 10500), (15, 15), (35, 70, 70, 94), (0.0, 0.0),
        {"burst": 7, "pierce": 5, "homing": 7, "mobility": 7, "def_dr": 7, "sustain": 7, "debuff": 4},
        target_ttk=55.0),
    BossProfile(5, "Eater of Worlds", "Pre-HM", "Evil Boss (Corruption)",
        (10050, 15120, 15120, 19224), (5, 6), (22, 48, 72, 97), (0.0, 0.0),
        {"burst": 5, "pierce": 10, "homing": 4, "mobility": 6, "def_dr": 7, "sustain": 7, "debuff": 6},
        flags=("multi_part",), target_ttk=55.0),
    BossProfile(6, "Brain of Cthulhu", "Pre-HM", "Evil Boss (Crimson)",
        (3250, 5525, 7969, 10137), (11, 6), (30, 54, 72, 97), (0.0, 0.12),
        {"burst": 6, "pierce": 8, "homing": 7, "mobility": 7, "def_dr": 6, "sustain": 6, "debuff": 6},
        flags=("multi_part",), target_ttk=55.0, reach_uptime=(0.55, 0.85, 1)),
    BossProfile(7, "Queen Bee", "Pre-HM", "Mid Pre-HM",
        (3400, 4760, 4760, 6069), (12, 8), (30, 54, 76, 102), (0.0, 0.0),
        {"burst": 7, "pierce": 4, "homing": 7, "mobility": 8, "def_dr": 6, "sustain": 7, "debuff": 8},
        target_ttk=55.0, reach_uptime=(0.6, 0.85, 1)),
    BossProfile(8, "Skeletron", "Pre-HM", "Late Pre-HM",
        (5600, 11920, 10210, 13018), (11, 11), (32, 70, 79, 106), (0.0, 0.0),
        {"burst": 7, "pierce": 6, "homing": 8, "mobility": 8, "def_dr": 7, "sustain": 7, "debuff": 5},
        time_limit=540.0, limit_label="Şafak 1-Shot (540s)", target_ttk=62.0, reach_uptime=(0.45, 0.85, 1)),
    BossProfile(9, "Deerclops", "Pre-HM", "Late Pre-HM",
        (7000, 11900, 13090, 16689), (10, 10), (28, 52, 72, 97), (0.0, 0.0),
        {"burst": 8, "pierce": 4, "homing": 7, "mobility": 7, "def_dr": 7, "sustain": 7, "debuff": 6},
        target_ttk=65.0, reach_uptime=(0.75, 0.9, 1)),
    BossProfile(10, "Deviantt (2.0)", "Pre-HM", "Pre-WoF Gatekeeper",
        (6250, 12500, 19250, 30938), (10, 10), (40, 80, 80, 108), (0.0, 0.0),
        {"burst": 7, "pierce": 5, "homing": 8, "mobility": 9, "def_dr": 7, "sustain": 8, "debuff": 6},
        target_ttk=70.0),
    BossProfile(11, "Wall of Flesh", "Pre-HM", "Pre-HM Final",
        (8000, 11200, 22400, 25704), (6, 6), (45, 75, 120, 155), (0.0, 0.0),
        {"burst": 8, "pierce": 8, "homing": 6, "mobility": 8, "def_dr": 7, "sustain": 7, "debuff": 6},
        time_limit=170.5, limit_label="Harita Sonu (170.5s)", target_ttk=65.0),
    # --- HARDMODE (13) ---
    BossProfile(12, "Queen Slime", "HM", "Early HM",
        (18000, 28800, 33120, 42228), (26, 26), (60, 120, 120, 162), (0.0, 0.0),
        {"burst": 7, "pierce": 6, "homing": 7, "mobility": 8, "def_dr": 7, "sustain": 7, "debuff": 6},
        target_ttk=70.0),
    BossProfile(13, "Banished Baron", "HM", "Pre-Mech",
        (25000, 50000, 50000, 75000), (15, 15), (56, 112, 112, 151), (0.0, 0.0),
        {"burst": 7, "pierce": 4, "homing": 8, "mobility": 9, "def_dr": 5, "sustain": 7, "debuff": 7},
        target_ttk=75.0, breakers=("defenseless",)),
    BossProfile(14, "The Destroyer", "HM", "Mech #1",
        (80000, 120000, 120000, 153000), (28, 28), (65, 115, 125, 165), (0.0, 0.27),
        {"burst": 6, "pierce": 10, "homing": 5, "mobility": 7, "def_dr": 8, "sustain": 7, "debuff": 6},
        time_limit=540.0, limit_label="Şafak Despawn (540s)", target_ttk=72.0, flags=("multi_part", "pierce_resist")),
    BossProfile(15, "Skeletron Prime", "HM", "Mech #2",
        (28000, 42000, 54600, 69615), (33, 33), (47, 80, 110, 150), (0.0, 0.0),
        {"burst": 8, "pierce": 6, "homing": 7, "mobility": 8, "def_dr": 8, "sustain": 7, "debuff": 7},
        time_limit=540.0, limit_label="Şafak 1-Shot (540s)", target_ttk=72.0, breakers=("defenseless",), reach_uptime=(0.45, 0.85, 1)),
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
        target_ttk=75.0, breakers=("ivy_venom",), reach_uptime=(0.55, 0.85, 1)),
    BossProfile(19, "Golem", "HM", "Post-Plantera",
        (60000, 90000, 160788, 204993), (24, 24), (75, 130, 132, 178), (0.0, 0.07),
        {"burst": 8, "pierce": 8, "homing": 6, "mobility": 7, "def_dr": 8, "sustain": 8, "debuff": 7},
        flags=("multi_part_vanilla",), target_ttk=75.0, breakers=("defenseless",), reach_uptime=(0.75, 0.9, 1)),
    BossProfile(20, "Betsy", "HM", "Post-Golem (OOA T3)",
        (50000, 75000, 75000, 95625), (38, 38), (80, 120, 125, 175), (0.0, 0.0),
        {"burst": 8, "pierce": 6, "homing": 8, "mobility": 9, "def_dr": 7, "sustain": 7, "debuff": 7},
        target_ttk=72.0, breakers=("crystal_gate",)),
    BossProfile(21, "Duke Fishron", "HM", "Late HM",
        (60000, 78000, 143000, 182325), (42, 50), (105, 155, 155, 210), (0.0, 0.0),
        {"burst": 8, "pierce": 4, "homing": 9, "mobility": 10, "def_dr": 6, "sustain": 7, "debuff": 8},
        target_ttk=78.0, breakers=("oceanic_maul",), reach_uptime=(0.6, 0.85, 1)),
    BossProfile(22, "Empress of Light", "HM", "Late HM",
        (70000, 98000, 127400, 162435), (55, 55), (100, 140, 154, 208), (0.0, 0.2),
        {"burst": 8, "pierce": 4, "homing": 9, "mobility": 10, "def_dr": 6, "sustain": 7, "debuff": 6},
        time_limit=540.0, limit_label="Şafak 1-Shot (540s)", target_ttk=80.0, flags=("homing_resist",), reach_uptime=(0.55, 0.85, 1)),
    BossProfile(23, "Lunatic Cultist", "HM", "Pre-Pillars",
        (32000, 48000, 112000, 142800), (35, 42), (70, 120, 145, 195), (0.0, 0.07),
        {"burst": 8, "pierce": 5, "homing": 9, "mobility": 9, "def_dr": 7, "sustain": 7, "debuff": 6},
        flags=("homing_resist",), target_ttk=72.0, breakers=("curse_of_the_moon",), reach_uptime=(0.45, 0.85, 1)),
    BossProfile(24, "Moon Lord", "HM", "HM Final (Post-Cultist)",
        (145000, 217500, 468000, 596700), (50, 58), (80, 160, 195, 260), (0.0, 0.0),
        {"burst": 9, "pierce": 6, "homing": 8, "mobility": 9, "def_dr": 8, "sustain": 8, "debuff": 7},
        target_ttk=105.0, flags=("class_vulnerability",), breakers=("moon_bite", "curse_of_the_moon")),
    # --- POST-MOON LORD (11) ---
    BossProfile(25, "Champion of Timber", "Post-ML", "Champion #1",
        (100000, 400000, 400000, 600000), (50, 50), (110, 220, 220, 297), (0.0, 0.0),
        {"burst": 8, "pierce": 7, "homing": 8, "mobility": 9, "def_dr": 8, "sustain": 8, "debuff": 7},
        target_ttk=105.0),
    BossProfile(26, "Champion of Terra", "Post-ML", "Champion #2",
        (115000, 230000, 230000, 345000), (80, 80), (135, 270, 270, 364), (0.0, 0.0),
        {"burst": 8, "pierce": 9, "homing": 8, "mobility": 9, "def_dr": 8, "sustain": 8, "debuff": 7},
        target_ttk=95.0),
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
        target_ttk=105.0),
    BossProfile(31, "Champion of Spirit", "Post-ML", "Champion #7",
        (300000, 600000, 600000, 900000), (40, 40), (125, 250, 250, 337), (0.0, 0.0),
        {"burst": 8, "pierce": 7, "homing": 8, "mobility": 9, "def_dr": 8, "sustain": 8, "debuff": 8},
        target_ttk=115.0),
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
        (5000000, 7500000, 10000000, 15000000), (200, 200), (400, 400, 400, 540), (0.0, 0.0),
        {"burst": 10, "pierce": 6, "homing": 10, "mobility": 10, "def_dr": 7, "sustain": 9, "debuff": 10},
        flags=("mutant_presence", "disable_dodge"), target_ttk=185.0,
        breakers=("mutant_presence", "mutant_fang", "curse_of_the_moon", "desperation_gate")),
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


# Plain stats a Soul's ingredient still adds next to that Soul; its other effects do not repeat.
# KOD: the Souls add them straight to the player (ColossusSoul.cs, Devilshield.cs, ArchWizardsSoul.cs, BerserkerSoul.cs, SnipersSoul.cs,
# ConjuristsSoul.cs, MarkoftheMaster.cs, PureHeart.cs, SpiderEnchant.cs) and nothing refuses the pair; vanilla accessories: OYUN
STACKING_STATS: Dict[str, Tuple[str, ...]] = {
    "Colossus Soul": ("def", "hp", "dr", "regen"), "Devilshield": ("def", "dr"), "Frozen Shield": ("def", "dr"), "Hero Shield": ("def",), "Ankh Shield": ("def",),
    "Worm Scarf": ("dr",), "Charm of Myths": ("regen",), "Mark of the Master": ("dmg", "crit", "dr"), "Pure Heart": ("hp",), "Spider Enchantment": ("crit",),
    "Arch Wizard's Soul": ("dmg", "crit"), "Berserker's Soul": ("dmg", "crit", "atk_spd"), "Sniper's Soul": ("dmg", "crit", "apen"), "Conjurist's Soul": ("dmg",),
    "Celestial Emblem": ("dmg",), "Fire Gauntlet": ("dmg", "atk_spd"), "Recon Scope": ("dmg", "crit"), "Papyrus Scarab": ("dmg", "minions"),
    "Pygmy Necklace": ("minions",), "Shark Tooth Necklace": ("apen",), "Stinger Necklace": ("apen",),
}


def _conflicts_mega(item: str, current: Sequence[str]) -> bool:
    """An ingredient of a worn accessory may not be worn with it, unless plain stats of it still add up."""
    for mega, children in MEGA_SOUL_CHILDREN.items():
        if mega in current and item in children and item not in STACKING_STATS:
            return True
        if item == mega and any(c in current and c not in STACKING_STATS for c in children):
            return True
    return False


def _accessory_row(acc: str, worn: Sequence[str]) -> Dict[str, object]:
    """What the accessory adds: only its plain stats when something else worn already contains it."""
    row = ACCESSORY_DB.get(acc, {})
    if acc in STACKING_STATS and any(m in worn and acc in parts for m, parts in MEGA_SOUL_CHILDREN.items()):
        return {k: v for k, v in row.items() if k == "cls" or k in STACKING_STATS[acc]}
    return row


WHIP_ITEMS = {n for n, w in WEAPON_DB.items() if w.get("whip")}
SUPPORT_ONLY_WEAPONS |= {n for n, w in WEAPON_DB.items() if w.get("minion")}
SUSTAIN_ITEMS = {
    "Band of Regeneration", "Charm of Myths", "Philosopher's Stone",
    "Fossil Enchantment", "Crimson Enchantment", "Hallowed Enchantment",
    "Spectre Enchantment", "Anabasis Cell", "Magical Bulb", "Gutted Heart",
    "Accursed Ankh", "Pumpkin Enchantment", "Honey Comb", "Sweetheart Necklace",
    "Mana Cloak", "Celestial Cuffs", "Shiny Stone", "Nymph's Perfume",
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
    "Amphibian Boots", "Zephyrus Boots", "Aeolus Boots", "Magiluminescence", "Supersonic Soul", "Eurus Socks",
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
    "Devilshield", "Hallowed Pendant", "Ice Queen's Tiara", "Freezing Lungs", "Squeaky Toy", "Dread Shell",
    "Bezoar", "Remote Control", "Mark of the Master", "Chalice of the Moon",
    "Verdant Doomsayer Mask", "Supreme Deathbringer Fairy",
}

DEBUFF_WEAPONS = {"Golden Shower", "Betsy's Wrath", "Flask of Ichor", "Cursed Flames", "Clinger Staff"}
SENTRY_WEAPONS = {
    "Houndius Shootius", "Nimbus Rod", "Ballista Rod", "Ballista Cane", "Ballista Staff",
    "Lightning Aura Staff", "Queen Spider Staff", "Staff of the Frost Hydra",
    "Lunar Portal Staff", "Rainbow Crystal Staff", "Spiky Ball",
} | {n for n, w in WEAPON_DB.items() if w.get("sentry")}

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


# shortcut: only the Masochist builds from Golem on use flight time and look for boots in any slot; drop the check when the other builds are computed again
def counts_flight(boss_index: int, diff_key: str) -> bool:
    return diff_key == "masochist" and boss_index >= 19


# Boots with rockets. OYUN Player.Update: 7 x 10 frames of rocket alone, but only 7 x 6 frames more wing time when worn with wings
ROCKET_BOOTS = {"Spectre Boots", "Lightning Boots", "Frostspark Boots", "Terraspark Boots", "Zephyrus Boots", "Aeolus Boots"}
RUN_BOOTS = BOOTS_ITEMS - {"Magiluminescence", "Supersonic Soul"}  # their run speeds do not add up


def flight_bonus(accessories: Sequence[str]) -> float:
    """
    Mobility to add because wings, boots and flight time bonuses change each other (each row in ACCESSORY_DB is the item worn alone).
    TAHMİN: a wing's mobility grows in proportion to its flight time; 170 frames is Spooky Wings.
    """
    wing = max((float(ACCESSORY_DB[a].get("mobility", 0.0)) for a in accessories if a in WINGS_SET), default=0.0)  # type: ignore[arg-type]
    endless = "Flight Mastery Soul" in accessories or "Soaring Insignia" in accessories
    longer = 0.0 if endless else wing
    bonus = 0.0
    if "Pure Heart" in accessories:
        bonus += 0.3 * longer - 0.6  # KOD PureHeart.cs#L59: +30% wing time; 0.3 of its 0.9 is run speed
    if "Chalice of the Moon" in accessories:
        bonus += longer - 1.2  # KOD ChaliceofTheMoon.cs#L65: +100% wing time and no other mobility
    if wing and any(a in ROCKET_BOOTS for a in accessories):
        bonus -= wing * (70 - 42) / 170
    return bonus


def swap_options(name: str, slot: str, equipped: Sequence[str], boss_index: int, diff_key: str, mount: Optional[str] = None, wide: bool = False, weapon_cls: Optional[str] = None, any_role: bool = False) -> List[str]:
    """
    Obtainable items of the same role that may replace `name` without breaking a slot, wing, combo or Wizard rule.
    wide: any role may take the slot, except that boots, wings and the only dash stay (best_gear uses this).
    weapon_cls: only armor with bonuses for this class (see build_armor_cls).
    any_role: every obtainable item that fits the slot (swap_panel uses this).
    """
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
    if slot == "accessory" and (spare_dash or mount and roles & {"boots", "dash"} or wide and not roles & {"boots", "wings_jump", "dash"}):
        # Boots and normal dashes do nothing while mounted, and only one dash works at a time, so their slot may hold anything else.
        # Wings stay as the backup.
        roles |= {"sustain", "defense", "force", "soul", "enchantment", "offense_acc"} | ({"dash"} if mount else set())  # some dashes work on a mount
    if wide and slot == "accessory" and not mount and counts_flight(boss_index, diff_key) and "wings_jump" not in roles and roles != {"dash"} and not any(x in RUN_BOOTS for x in others):
        roles |= {"boots", "dash", "sustain", "defense", "force", "soul", "enchantment", "offense_acc"}
    has_other_wings = any(x in WINGS_SET for x in others)
    pact_slot = slot == "accessory" and slot_cap_for(boss_index, diff_key)[1] and name == equipped[-1]
    needs_ench = "Wizard Enchantment" in others and not any(x.endswith("Enchantment") and x != "Wizard Enchantment" for x in others)
    return [
        alt for alt in db
        if not (
            alt in equipped or "/" in alt and alt not in ("Platinum/Gold Bow", "Demon/Tendon Bow", "Dart Rifle/Pistol")
            or alt == "Wizard Enchantment" or ITEM_MIN_BOSS.get(alt, 99) > boss_index
            or not any_role and infer_sub_role(alt, slot) not in roles
            or slot == "armor" and weapon_cls is not None and not armor_fits(alt, weapon_cls)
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


def build_armor_cls(build: "CandidateBuild") -> Optional[str]:
    """A class build wears its own class's armor; the mixed build may wear anything."""
    return None if build.class_key == "mixed" else build.archetype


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


ANY_REFORGE = "*"  # not a real reforge: the best of each bonus, so no real one scores higher


@lru_cache(maxsize=None)
def reforge_bonuses_v3(reforge: str, slots: int, stage: str, is_eternity: bool) -> Dict[str, float]:
    """
    Verified 2.0 Reforge Rework (EModeGlobalItem.cs#L93-L125, 2.0.0.15):
      - Classic/Expert: Warding +4 Def, Armored +3 Def, Menacing +4% Dmg, Lucky +4% Crit, Violent +4% Melee Spd
      - Eternity/Masochist:
          Warding: Pre-HM +2 Def, Hardmode +3 Def, after Moon Lord +4 Def
          Armored: +3% DR (0 Def!)
          Violent: +2% universal Attack Speed (all classes!)
          Menacing: +4% Dmg
          Lucky: +4% Crit
    A comma list ("Warding,Lucky,...") gives each accessory its own reforge.
    """
    if "," in reforge:
        each = [reforge_bonuses_v3(r, 1, stage, is_eternity) for r in reforge.split(",")]
        return {k: each[0][k] if k == "melee_only_spd" else round(sum(e[k] for e in each), 6) for k in each[0]}
    if reforge == ANY_REFORGE:
        each = [reforge_bonuses_v3(r, slots, stage, is_eternity) for r in AUTO_REFORGE_POOL]
        return {k: max(e[k] for e in each) for k in each[0]}
    r = reforge.lower()
    w_def = {"Pre-HM": 2.0, "HM": 3.0}.get(stage, 4.0) if is_eternity else 4.0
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


DASH_MOBILITY = 2.5  # TAHMİN: the most a dash alone adds on the mobility scale
WEAPON_CLASSES: Tuple[str, ...] = ("Melee", "Ranged", "Magic", "Summon")
CLASS_KEYS: Tuple[str, ...] = ("dmg", "crit", "atk_spd")
SUFFIXED_KEYS = {f"{k}_{c}" for k in CLASS_KEYS for c in WEAPON_CLASSES} | {"dmg_ammo", "dmg_arrow"}


def matching_sets(pieces: Sequence[str]) -> List[str]:
    """ARMOR_DB sets these three pieces complete (Gaia has two rows, one per mode)."""
    return [s for s, (helmets, body, legs) in ARMOR_SETS.items() if pieces[0] in helmets and tuple(pieces[1:]) == (body, legs)]


def armor_pieces(name: str, weapon_cls: str) -> List[str]:
    """Helmet, body and legs of a set (with the helmet armor_row uses for this class) or of a mix."""
    if PIECE_JOIN in name:
        return name.split(PIECE_JOIN)
    helmets, body, legs = ARMOR_SETS[name]
    by_cls = list(ARMOR_DB[name].get("by_cls", {}))  # type: ignore[call-overload]
    return [helmets[by_cls.index(weapon_cls) if weapon_cls in by_cls else 0], body, legs]


@lru_cache(maxsize=None)
def armor_row(name: str, weapon_cls: str) -> Dict[str, object]:
    """
    Three pieces joined with PIECE_JOIN: the whole set's row when they are one, else the sum of the pieces.
    Armor stats with the helmet made for the weapon's class (the first helmet when there is none).
    What the helmet adds to dmg/crit/atk_spd only helps its own class; the body and legs (all_cls) help every class.
    """
    if PIECE_JOIN in name:
        pieces = [p.strip() for p in name.split("+")]  # an empty first or last slot has lost its outer space
        for match in matching_sets(pieces):
            classes = list(ARMOR_DB[match].get("by_cls", {}))  # type: ignore[call-overload]
            return armor_row(match, classes[ARMOR_SETS[match][0].index(pieces[0])] if classes else weapon_cls)
        total: Dict[str, object] = {}
        for table, piece in zip(ARMOR_PIECES, pieces):
            for k, v in (table[piece] if piece else {}).items():  # "" = empty slot
                total[k] = round(float(total.get(k, 0.0)) + v, 3)  # type: ignore[arg-type]
        return total
    row = ARMOR_DB[name]
    helmets: Dict[str, Dict[str, object]] = row.get("by_cls", {})  # type: ignore[assignment]
    if not helmets:
        return row
    cls = weapon_cls if weapon_cls in helmets else next(iter(helmets))
    helmet, shared = helmets[cls], row["all_cls"]
    own = {k: round(float(helmet[k]) - float(shared.get(k, 0.0)), 3) for k in CLASS_KEYS if k in helmet}  # type: ignore[arg-type, attr-defined]
    return {**row, **{k: v for k, v in helmet.items() if k not in CLASS_KEYS}, **shared, **{f"{k}_{cls}": v for k, v in own.items() if v}}  # type: ignore[dict-item]


def armor_fits(name: str, weapon_cls: str) -> bool:
    """True when the set has bonuses for this class or for every class."""
    row = ARMOR_DB[name]
    return weapon_cls in (row.get("by_cls") or str(row.get("cls", weapon_cls)).split("+"))  # type: ignore[operator]


def piece_gate(piece: str) -> int:
    """First boss before which the piece can be worn."""
    gates = [ITEM_MIN_BOSS[s] for s, (helmets, body, legs) in ARMOR_SETS.items() if piece in (*helmets, body, legs)]
    return min(gates, default=LOOSE_PIECE_GATES.get(piece, 99))


@lru_cache(maxsize=None)
def is_mix(armor: str) -> bool:
    return PIECE_JOIN in armor and not matching_sets(armor.split(PIECE_JOIN))


def _undominated(rows: Dict[str, Dict[str, float]]) -> List[str]:
    """Names whose stats no other row matches or beats everywhere (the first of two equal rows stays)."""
    keys = sorted({k for r in rows.values() for k in r})
    left: List[Tuple[str, Tuple[float, ...]]] = []
    for name, r in sorted(rows.items(), key=lambda x: -sum(x[1].values())):  # what dominates a row has a larger sum, so it comes first
        v = tuple(round(r.get(k, 0.0), 4) for k in keys)
        if not any(all(a >= b for a, b in zip(w, v)) for _, w in left):
            left.append((name, v))
    return [name for name, _ in left]


@lru_cache(maxsize=None)
def armor_mixes(boss_index: int, is_eternity: bool, classes: Tuple[str, ...]) -> List[str]:
    """
    Every obtainable mix of three pieces (and set with another class's helmet) that could be the best for weapons of these
    classes: one that no other mix or set beats in every stat. More of any stat is never worse in evaluate_v3.
    """
    helps = {*classes, "Summon"}  # every build has a minion

    def useful(row: Dict[str, float]) -> Dict[str, float]:
        out = {k: float(v) for k, v in row.items() if k not in CLASS_KEYS and k not in SUFFIXED_KEYS and (k not in ("dmg_ammo", "dmg_arrow") or "Ranged" in helps)}
        out.update({f"{k}_{c}": row.get(k, 0.0) + row.get(f"{k}_{c}", 0.0) for k in CLASS_KEYS for c in helps})
        out["atk_spd_Melee"] = row.get("atk_spd", 0.0) + row.get("atk_spd_Melee", 0.0)  # whips use it too
        return out

    slots = [_undominated({p: useful(r) for p, r in table.items() if piece_gate(p) <= boss_index}) for table in ARMOR_PIECES]
    sets = [s for s in ARMOR_DB if ITEM_MIN_BOSS[s] <= boss_index]
    names = {*sets, *(PIECE_JOIN.join(x) for x in product(*slots)), *(PIECE_JOIN.join((h, *ARMOR_SETS[s][1:])) for s in sets for h in ARMOR_SETS[s][0])}
    boss = BOSSES[boss_index - 1]
    rows = {n: useful(aggregate_equipment_stats(n, [], [], boss, is_eternity, classes[0])) for n in sorted(names)}
    return [n for n in _undominated(rows) if n not in ARMOR_DB]


# KOD: MutantBoss.cs:107-114, Golem.cs:59 and BrainofCthulhu.cs:125 (Ichor, Eternity only).
# OYUN: The Destroyer and Lunatic Cultist are immune to every regular debuff in all modes.
DEBUFF_IMMUNE: Dict[str, Dict[bool, set]] = {
    "ichor": {False: {14, 23, 35}, True: {6, 14, 19, 23, 35}},
    "betsy": {False: {14, 23, 35}, True: {14, 23, 35}},
}


def debuff_immune(boss: BossProfile, debuff: str, is_eternity: bool) -> bool:
    return boss.index in DEBUFF_IMMUNE[debuff][is_eternity]


def aggregate_equipment_stats(
    armor_name: str,
    accessories: Sequence[str],
    support_weapons: Sequence[str],
    boss: BossProfile,
    is_eternity: bool,
    weapon_cls: str = "Melee",
    flight: bool = False,
) -> Dict[str, float]:
    """
    Dynamically aggregate ALL combat stats strictly from equipped armor, accessories,
    and support weapons. Empty armor or removed accessories immediately reduce stats!
    weapon_cls picks the helmet of armor sets that have one per class.
    """
    stats: Dict[str, float] = {
        "def": 0.0,
        "dr": 0.0,
        "dmg": 0.0,
        "crit": 0.0,  # the base 4% is already in each weapon's own crit
        "atk_spd": 0.0,
        "adam_spd": 0.0,
        "tin_cap": 0.0,
        "apen": 0.0,
        "minions": 1.0,  # Terraria base 1 minion slot
        "sentries": 1.0,
        "ichor": 0.0,
        "dmg_ammo": 0.0, "dmg_arrow": 0.0,  # only for arrows/bullets/rockets, only for arrows
        "hp_bonus": 0.0,
        "hp_mult": 1.0,
        "regen": 0.0,
        "regen_loss": 0.0,  # negative regen: debuffs that stop healing do not remove it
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
        "yoyo": 0.0,  # 1 Yoyo Glove, 2 Yoyo Bag
    }
    for cls in WEAPON_CLASSES:
        for k in CLASS_KEYS:
            stats[f"{k}_{cls}"] = 0.0

    def add(row: Dict[str, object], keys: Sequence[str]) -> None:
        """Add a row's stats; dmg/crit/atk_spd of a class-tagged row only help that class."""
        et = row.get("et_bonus", {}) if is_eternity else {}
        classes = str(row["cls"]).split("+") if "cls" in row else []
        for k in keys:
            if k not in row and k not in et:  # type: ignore[operator]
                continue
            v = float(row.get(k, 0.0)) + float(et.get(k, 0.0))  # type: ignore[arg-type, union-attr]
            if classes and k in CLASS_KEYS:
                for c in classes:
                    stats[f"{k}_{c}"] += v
            else:
                stats["regen_loss" if k == "regen" and v < 0 else k] += v
        for k in SUFFIXED_KEYS & row.keys():  # e.g. dmg_Melee: one row with different bonuses per class
            stats[k] += float(row[k])  # type: ignore[arg-type]

    # 1. Armor stats
    arm_clean = armor_name.replace("`", "").strip()
    if arm_clean:
        # Match exact or strip parenthetical note
        arm_key = re.sub(r"\s*\([^)]*\)", "", arm_clean).strip()
        if arm_key in ARMOR_DB or PIECE_JOIN in arm_key:
            adata = armor_row(arm_key, weapon_cls)
            add(adata, ("def", "dr", "dmg", "crit", "atk_spd", "minions", "sentries", "regen", "lifesteal", "dodge", "mobility", "graze", "effect_dps", "apen"))
            stats["hp_bonus"] += float(adata.get("hp", 0.0))  # type: ignore[arg-type]
            stats["revive"] = max(stats["revive"], float(adata.get("revive", 0.0)))  # type: ignore[arg-type]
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
        adata = _accessory_row(acc, acc_list)
        if not adata:
            continue
        add(adata, ("def", "dr", "dmg", "crit", "atk_spd", "apen", "minions", "sentries", "regen",
                    "lifesteal", "heal_mult", "overheal", "mobility", "dodge", "graze",
                    "iframe", "debuff_imm", "precision", "active_dash", "effect_dps"))
        if "hp" in adata:
            stats["hp_bonus"] += float(adata["hp"])  # type: ignore[arg-type]
        stats["hp_mult"] = max(stats["hp_mult"], float(adata.get("hp_mult", 1.0)))  # type: ignore[arg-type]
        stats["yoyo"] = max(stats["yoyo"], float(adata.get("yoyo", 0.0)))  # type: ignore[arg-type]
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
                elif "cls" in adata and wk in CLASS_KEYS:
                    for c in str(adata["cls"]).split("+"):
                        stats[f"{wk}_{c}"] += float(wv)
                else:
                    stats[wk] += float(wv)

        alow = acc.lower() + (" soul of the master" if acc == "Soul of Eternity" else "")  # EternitySoul.cs runs MasochistSoul
        if "chalice of the moon" in alow or "mark of the master" in alow or "soul of the master" in alow:
            stats["has_chalice"] = 1.0
        if acc == "Anabasis Cell":
            stats["has_cheat_death"] = 1.0
            if armor_name.replace("`", "").strip() in ("Styx Armor", PIECE_JOIN.join(armor_pieces("Styx Armor", "Melee"))):  # the swap panel names the pieces
                stats["dr"] += 0.12  # KOD: en çok +0.20 (jetona bağlı); ortalama TAHMİN
        if "magical bulb" in alow or "soul of the master" in alow:
            stats["ivy_immune"] = 1.0
        if acc == "Reinforced Plating" or "dubious circuitry" in alow or "soul of the master" in alow:
            stats["defenseless_immune"] = 1.0
        if "mutant antibodies" in alow or "mark of the master" in alow or "soul of the master" in alow:
            stats["maul_immune"] = 1.0

    # 3. Support weapon debuffs (Ichor -15 Def, Betsy's Curse -25 Def in 2.0 Eternity / -40 in Classic/Expert)
    sup_blob = " ".join(support_weapons).lower()
    if ("golden shower" in sup_blob or "ichor" in sup_blob) and not debuff_immune(boss, "ichor", is_eternity):
        stats["apen"] += 15.0
        stats["ichor"] = 1.0
    if "betsy's wrath" in sup_blob and not debuff_immune(boss, "betsy", is_eternity):
        stats["apen"] += 25.0 if is_eternity else 40.0

    # Only one dash works at a time, so the dash share of the other dash items is wasted
    dashes = {a: float(ACCESSORY_DB[a]["active_dash"]) for a in acc_list if ACCESSORY_DB.get(a, {}).get("active_dash")}  # type: ignore[arg-type]
    shares = [min(DASH_MOBILITY, float(ACCESSORY_DB[a].get("mobility", 0.0))) for a, power in dashes.items() if power >= 1.0]  # type: ignore[arg-type]
    stats["mobility"] -= sum(shares) - max(shares, default=0.0)
    if wizard_target in dashes:
        dashes[wizard_target] += float(ACCESSORY_DB[wizard_target].get("wiz_bonus", {}).get("active_dash", 0.0))  # type: ignore[attr-defined]
    stats["active_dash"] = max(dashes.values(), default=0.0)

    if flight:
        stats["mobility"] += flight_bonus(acc_list)

    # Cap debuff immunity to 1.0 and mobility to 10.0
    stats["debuff_imm"] = min(1.0, stats["debuff_imm"])
    stats["mobility"] = min(10.0, stats["mobility"])
    return stats


# OYUN: Player.UpdateBuffs. Well Fed gives +5% damage, +2% crit, +5% melee (and whip) speed
BUFF_DMG, BUFF_CRIT, BUFF_MELEE_SPD = 0.05, 0.02, 0.05
ARROWS = {"Jester's Arrow", "Wooden Arrows", "Holy Arrows"}
MANA_REGEN = 60.0  # TAHMİN: mana per second while not casting, with 200 mana and a Mana Regeneration Potion (Player.UpdateManaRegen)


def mana_uptime(mana_per_sec: float, potion: float) -> float:
    """
    Share of magic damage that is left once the weapon's mana has to be paid for.
    A potion adds 5 s of Mana Sickness (at most 10 s) and every second left costs 5% damage (Player.manaSickTime).
    The player either drinks whenever empty, or every 5 s and stops casting for the rest; the better one counts.
    """
    per_sec = mana_per_sec / potion
    if per_sec <= 0.2:  # the sickness of one potion ends before the next one
        return 1.0 - 0.625 * per_sec
    always = 0.5 + 0.025 / per_sec
    pauses = 0.875 * (0.2 * potion + MANA_REGEN) / (mana_per_sec + MANA_REGEN)
    return max(always, pauses)


def calc_weapon_dps(
    primary_weapons: Sequence[str],
    support_weapons: Sequence[str],
    eq: Dict[str, float],
    rf: Dict[str, float],
    boss: BossProfile,
    diff_key: str,
    realistic_hit_rate: float,
    classes_covered: int,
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
    hardmode = boss.stage != "Pre-HM"
    # Rotation set bonus (Eridanus) is only active for the class whose turn it is
    rot = min(1.0, classes_covered / 4.0)

    magic_buff = 0.25 if hardmode else 0.20  # Magic Power Potion, plus the Crystal Ball in Hardmode

    def dmg_for(cls: str) -> float:
        return eq["dmg"] + eq[f"dmg_{cls}"] + eq["rot_dmg"] * rot + rf["dmg"] + potion_dmg + BUFF_DMG + (magic_buff if cls == "Magic" else 0.0)

    def crit_for(cls: str) -> float:
        return eq["crit"] + eq[f"crit_{cls}"] + eq["rot_crit"] * rot

    def army_dps(name: str, whip: Optional[Dict[str, object]]) -> float:
        """DPS of all minion slots filled with one minion, plus the held whip's tag bonuses."""
        m = WEAPON_DB.get(name)
        if not m or not m.get("minion"):
            return 0.0
        sentry = bool(m.get("sentry", False))
        # +1 Summoning Potion, +1 Bewitching Table (Dungeon, so after Skeletron)
        count = eq["sentries"] if sentry else math.floor((eq["minions"] + 1.0 + (boss.index >= 9)) / float(m.get("slots", 1.0)))  # type: ignore[arg-type]
        dmg = float(m["dmg"]) * (1.0 + dmg_for("Summon")) * (float(m.get("et_dmg", 1.0)) if is_et else 1.0)  # type: ignore[arg-type]
        if m.get("no_prefix"):
            dmg /= NO_PREFIX[0]
        tag = float(whip.get("tag", 0.0)) if whip else 0.0  # type: ignore[arg-type]
        defense = max(0.0, boss_def - eq["apen"] - float(m.get("apen", 0.0)))  # type: ignore[arg-type]
        net = max(1.0, dmg + tag * float(m.get("tag_mult", 1.0)) - math.ceil(defense * 0.5))  # type: ignore[arg-type]
        if whip:
            net *= 1.0 + float(whip.get("tag_crit", 0.0))  # type: ignore[arg-type]
        hits = count * 60.0 / float(m["use"]) * float(m.get("proj", 1.0))  # type: ignore[arg-type]
        if pierce_resist and not sentry:
            net *= 0.6  # KOD Destroyer.cs PierceResistance: summon projectiles with unlimited pierce
        if m.get("dot") and "dot_resist" in boss.flags:
            net *= 0.5  # KOD LifeChampion.cs UpdateLifeRegen, in every mode
        # Minions that share hit immunity cannot land more than `cap` hits per second together
        return net * min(hits, float(m.get("cap", 1e9))) * proj_scale * 0.92  # type: ignore[arg-type]

    def support_dps(whip: Optional[Dict[str, object]]) -> float:
        """The best minion fills the minion slots and the best sentry the sentry slot."""
        by_kind = {False: 0.0, True: 0.0}
        for m in support_weapons:
            kind = bool(WEAPON_DB.get(m, {}).get("sentry"))
            by_kind[kind] = max(by_kind[kind], army_dps(m, whip))
        return sum(by_kind.values())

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

    is_multi = "multi_part" in boss.flags or (not is_et and "multi_part_vanilla" in boss.flags)
    pierce_resist = is_et and "pierce_resist" in boss.flags
    # KOD Destroyer.cs PierceResistance: each further hit of a projectile deals 1/1.75 of the last
    multi_gain = 0.55 if pierce_resist else 1.15
    boss_mob_w = boss.weights.get("mobility", 7)

    # Evaluate each primary weapon and pick the best active primary (or average rotation)
    hands: List[Tuple[float, float, str]] = []  # (weapon DPS, minion army DPS while it is held, class)
    avg_homing = 0.0
    avg_pierce = 0.0

    active_list = list(primary_weapons) if primary_weapons else []
    for wname in active_list:
        w = WEAPON_DB.get(wname)
        if not w:
            # Unknown weapon fallback (very weak so missing DB entries are immediately obvious)
            w = {"dmg": 10, "use": 30, "proj": 1.0, "cls": "Melee"}

        w_cls = str(w.get("cls", "Melee"))
        total_dmg_bonus = dmg_for(w_cls)
        cls_crit = crit_for(w_cls)
        ammo_kind = WEAPON_AMMO.get(wname, "")
        if ammo_kind in ARROWS:
            total_dmg_bonus += eq["dmg_arrow"] + 0.10  # Archery Potion
        if ammo_kind in ARROWS or "Bullet" in ammo_kind or ammo_kind in ("Meteor Shot", "Rocket III"):
            total_dmg_bonus += eq["dmg_ammo"]
        base_dmg = float(w["dmg"])  # type: ignore[arg-type]
        ammo_dmg = float(w.get("ammo", 0.0))  # type: ignore[arg-type]
        use_time = float(w["use"])  # type: ignore[arg-type]
        proj = float(w.get("proj", 1.0)) * proj_scale  # type: ignore[arg-type]
        homing = float(w.get("homing", 0.0))  # type: ignore[arg-type]
        pierce = float(w.get("pierce", 1.0))  # type: ignore[arg-type]
        w_apen = float(w.get("apen", 0.0))  # type: ignore[arg-type]
        if w.get("betsy") and "Betsy's Wrath" not in support_weapons and not debuff_immune(boss, "betsy", is_et):
            w_apen += 25.0 if is_et else 40.0  # KOD FargoSoulsGlobalNPC.cs:1404
        if ammo_kind.startswith("Ichor") and not eq["ichor"] and not debuff_immune(boss, "ichor", is_et):
            w_apen += 15.0  # Ichor does not stack with Golden Shower
        if w_cls == "Melee" and hardmode:
            w_apen += 12.0  # Sharpening Station
        w_crit = float(w.get("crit", 0.04)) - (NO_PREFIX[1] if w.get("no_prefix") else 0.0)  # type: ignore[arg-type]
        if w.get("no_prefix"):
            base_dmg /= NO_PREFIX[0]
        adam_ex = bool(w.get("adam_ex", False))

        et_dmg = float(w.get("et_dmg", 1.0)) if is_et else 1.0  # type: ignore[arg-type]
        et_spd = float(w.get("et_spd", 1.0)) if is_et else 1.0  # type: ignore[arg-type]

        # Verified 2.0 Zenith progression hit-cooldown nerf (EModeGlobalProjectile.cs#L444-L452)
        if wname == "Zenith" and is_et:
            if boss.index <= 34:
                et_spd = 0.70  # hit cooldown 15 -> 50 ticks; ÖLÇÜM: later blades still land, so not 15/50
            elif boss.index == 35:
                et_spd = 0.77  # hit cooldown 15 -> 30 ticks (Post-Abom); ÖLÇÜM

        # Attack speed bonus (2.0 Violent is universal; vanilla Violent is Melee-only)
        rf_spd = rf["atk_spd"] if (rf["melee_only_spd"] == 0.0 or w_cls == "Melee") else 0.0
        adam_bonus = 0.0
        if eq["adam_spd"] > 0.0 and not adam_ex:
            # Verified 2.0 Adamantite Enchantment: halved on homing weapons!
            adam_bonus = eq["adam_spd"] * (0.50 if homing >= 0.45 else 1.0)
        rf_spd += BUFF_MELEE_SPD if w_cls == "Melee" or w.get("whip") else 0.0
        # OYUN SummonMeleeSpeedDamageClass: whips inherit all melee attack speed
        atk_spd_mult = 1.0 + eq["atk_spd"] + eq["atk_spd_Melee" if w.get("whip") else f"atk_spd_{w_cls}"] + eq["rot_atk_spd"] * rot + rf_spd + adam_bonus

        if wname in NO_SPEED:
            atk_spd_mult = 1.0
        elif wname in NO_MELEE_SPEED:
            atk_spd_mult = 1.0 + eq["atk_spd"] + eq["rot_atk_spd"] * rot + adam_bonus + (rf["atk_spd"] if rf["melee_only_spd"] == 0.0 else 0.0)
        if wname in YOYO_GAIN and eq["yoyo"]:
            proj *= YOYO_GAIN[wname][int(eq["yoyo"]) - 1]

        shots_per_sec = (60.0 / max(1.0, use_time)) * atk_spd_mult * et_spd

        # Whips and minions cannot crit in vanilla; only a whip's tag crit does (see army_dps)
        eff_crit = 0.0 if w_cls == "Summon" else min(1.0, w_crit + cls_crit + rf["crit"] + potion_crit + BUFF_CRIT + (0.02 if w_cls == "Magic" and hardmode else 0.0) + tin_bonus)

        raw_hit = (base_dmg + ammo_dmg) * (1.0 + total_dmg_bonus) * et_dmg
        eff_enemy_def = max(0.0, boss_def - (eq["apen"] + w_apen))
        net_hit = max(1.0, raw_hit - math.ceil(eff_enemy_def * 0.5))

        # Multi-part pierce bonus & boss mobility uptime
        pierce_factor = (1.0 + (pierce - 1.0) * multi_gain) if is_multi else 1.0  # a single target cannot be pierced twice
        # Higher mobility boss penalizes low-homing / short-range weapons slightly
        uptime = min(1.0, 0.76 + 0.24 * homing + 0.015 * eq["mobility"] - 0.012 * max(0, boss_mob_w - 6))
        uptime = max(0.45, uptime) * boss.reach_uptime[WEAPON_REACH.get(wname, 2)]

        if pierce_resist and w.get("whip"):
            net_hit *= 0.6
        elif pierce_resist and w_cls == "Melee" and WEAPON_REACH.get(wname) == 0 and adam_ex:
            net_hit *= 0.7  # KOD Destroyer.cs SafeModifyHitByItem: hits of the blade itself

        # Mana Potion (100) before Hardmode, Super Mana Potion (300) after
        class_tax = mana_uptime(float(w.get("mana", 0.0)) * shots_per_sec, 100.0 if boss.stage == "Pre-HM" else 300.0)  # type: ignore[arg-type]

        wdps = net_hit * proj * shots_per_sec * (1.0 + eff_crit) * pierce_factor * uptime * class_tax
        if w.get("minion"):
            wdps = army_dps(wname, None)

        # Lunatic Cultist: OYUN ProjectileID.Sets.CultistIsResistantTo, in all modes (the list is read here as "homing").
        # KOD EmpressofLight.cs: homing, non-summon projectiles deal 0.75x
        if (is_et or boss.index == 23) and "homing_resist" in boss.flags and homing >= 0.45 and w_cls != "Summon":
            wdps *= 0.75

        # The minion army fights whatever weapon is held; a held whip's tag adds to every minion hit
        hands.append((wdps, 0.0 if w.get("minion") else support_dps(w), w_cls))
        avg_homing += homing
        avg_pierce += pierce

    if hands:
        avg_homing /= len(hands)
        avg_pierce /= len(hands)
    else:
        hands = [(1.0, support_dps(None), "")]
    if is_et and "class_vulnerability" in boss.flags:
        # KOD MoonLord.cs:78-107: five turns; the called class (all of them in the fifth) deals 1.75x, others 1x (no immunity outside
        # For the Worthy); with Chalice of the Moon worn every turn counts as "All"; summon damage while holding a summon weapon is halved outside the Summon turn, so in the fifth one too.
        def turn_mult(cls: str, held: str, turn: str) -> float:
            return (1.75 if turn in (cls, "All") or eq["has_chalice"] else 1.0) * (0.5 if cls == held == "Summon" != turn else 1.0)

        base_active_dps = sum(
            max(d * turn_mult(c, c, turn) + army * turn_mult("Summon", c, turn) for d, army, c in hands)
            for turn in ("Melee", "Ranged", "Magic", "Summon", "All")
        ) / 5.0
    else:
        # A rotation takes 65% best + 35% average; for one weapon both are the same
        totals = [d + army for d, army, _ in hands]
        base_active_dps = 0.65 * max(totals) + 0.35 * sum(totals) / len(totals)

    # effect_dps values are already final averages, so graze and class bonuses do not scale them
    total_dps = (base_active_dps * graze_mult + eq["effect_dps"]) * (1.0 - boss_dr)

    return {
        "effective_dps": round(max(1.0, total_dps), 1),
        "avg_homing": avg_homing,
        "avg_pierce": avg_pierce,
        "graze_mult": graze_mult,
    }


# ---------------------------------------------------------------------------
# 7. Core v3.0 Physics & Survival Evaluation (100% Order-Invariant)
# ---------------------------------------------------------------------------

_LAST_WORN: Dict[str, Any] = {}  # equipment totals of the last evaluation: trying every reforge on one set adds them up once
PROJ_UNCERTAINTY = 0.25  # hits per use is estimated for nearly every weapon
SKILL_SPREAD = 0.7  # TAHMİN: how much players differ in damage taken, as a log-normal spread


def _logistic(z: float) -> float:
    return 1.0 / (1.0 + math.exp(-1.7 * z))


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
    main = WEAPON_DB.get(primary_weps[0], {}) if primary_weps else {}
    worn = (arm_str, tuple(acc_list), tuple(support_weps), diff_key, str(main.get("cls", "Melee")))
    if _LAST_WORN.get("key") != worn or _LAST_WORN.get("boss") is not boss:
        _LAST_WORN.update(key=worn, boss=boss, eq=aggregate_equipment_stats(arm_str, acc_list, support_weps, boss, is_et, worn[-1], counts_flight(boss.index, diff_key)))
    eq = dict(_LAST_WORN["eq"])
    hitbox_mult = 1.0
    if mount:
        eq["mobility"], mount_dmg, hitbox_mult = mount_stats(mount, acc_list)
        eq["dmg"] += mount_dmg
        eq["active_dash"] = 1.0 if any(a in MOUNT_BOOSTERS for a in acc_list) else 0.9 if any(a in ABILITY_DASHES for a in acc_list) else 0.0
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
    eff_hp *= eq["hp_mult"]

    eff_def = eq["def"] + rf["def"] + buff_def
    raw_dr = eq["dr"] + rf["dr"] + buff_dr
    eff_dodge = eq["dodge"]
    has_cross = eq["iframe"] > 0.0
    m_regen, m_potion, m_lifesteal = 1.0, 1.0, 1.0  # m_regen: item and Regeneration Potion regen only
    m_heal = 1.0
    dot_share = 0.0  # share of the time a damage-over-time debuff is on you
    bypass_dot = 0.0

    # Verified 2.0 Eternity/Masochist boss debuffs (data/v3-audit-items-rules.md!)
    # KOD MutantBoss.cs:4060: Mutant's Curse of the Moon is the one debuff here without an Eternity check
    breakers = set(boss.breakers) if is_et else {"curse_of_the_moon"} if boss.index == 35 else set()
    if breakers:
        if "defenseless" in breakers and eq["defenseless_immune"] == 0.0:
            # KOD HitEffectsPlayer.cs: each hit removes a third of its damage, up to 2/3 of defense
            eff_def -= min(eff_def * 2.0 / 3.0, bstats["raw_dmg"] / 3.0)
        if "oceanic_maul" in breakers and eq["maul_immune"] == 0.0:
            eff_def = max(0.0, eff_def - 10.0)
            raw_dr -= 0.10
            # OYUN Player.UpdateLifeRegen: bleeding keeps lifeRegenTime at 0; KOD EModePlayer.cs UpdateBadLifeRegen:
            # Eternity multiplies item and potion regen by lifeRegenTime / 5 s, so by 0
            m_regen = 0.0
        if "curse_of_the_moon" in breakers and eq["has_chalice"] == 0.0:
            eff_def = max(0.0, eff_def - 20.0)
            bypass_dot += 5.0  # lifeRegen -10 = 5 HP/s
            m_regen, dot_share = 0.0, 1.0  # KOD UpdatesPlayer.cs DamageOverTime, like Ivy Venom
        if "ivy_venom" in breakers and eq["ivy_immune"] == 0.0:
            bypass_dot += 8.0  # lifeRegen -16 = 8 HP/s
            m_regen, dot_share = 0.0, 1.0  # KOD UpdatesPlayer.cs DamageOverTime: positive regen so far is set to 0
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
            m_heal *= 0.80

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
        # TAHMİN: 0.90 for a plain dash down to 0.82 for the best one (1.4)
        base_hit_rate *= 0.90 - 0.20 * min(0.4, max(0.0, eq["active_dash"] - 1.0))
    reach_risk = sum(REACH_RISK[WEAPON_REACH.get(w, 2)] for w in primary_weps) / len(primary_weps) if primary_weps else 1.0
    realistic_hit_rate = min(0.85, max(0.05, base_hit_rate * hitbox_mult * reach_risk))

    # Mutant Fang (on-hit debuff in 2.0 UpdatesPlayer.cs: -10 Def, -30% DR if hit!)
    if is_et and "mutant_fang" in breakers:
        fang_uptime = min(0.55, realistic_hit_rate * 1.1)
        eff_def = max(0.0, eff_def - 10.0 * fang_uptime)
        bypass_dot += 50.0 * fang_uptime  # lifeRegen -100 = 50 HP/s
        m_regen *= 1.0 - fang_uptime  # same DamageOverTime
        dot_share = max(dot_share, fang_uptime)
        raw_dr -= 0.30 * fang_uptime
        eff_dr = effective_dr(raw_dr, is_et)

    boss_hit = bstats["raw_dmg"]
    dmg_taken = max(1, math.floor((boss_hit - math.ceil(eff_def * k_diff)) * (1.0 - eff_dr)))
    dmg_taken_max = max(1, math.floor((1.15 * boss_hit - math.ceil(eff_def * k_diff)) * (1.0 - eff_dr)))

    def iframe_for(dmg: int) -> float:
        """Terraria 1.4.4: a hit for 1 damage gives half the i-frames."""
        return (0.67 if has_cross else 0.33) if dmg == 1 else (1.33 if has_cross else 0.67)

    iframe_sec = iframe_for(dmg_taken)

    # OYUN Player.UpdateLifeRegen: the game adds Campfire 0.5, Heart Lantern 1 and Honey 1 after those debuffs, so they always heal,
    # and Honey takes 2 HP/s off a debuff's damage. Regeneration Potion (2) and items come before and stop.
    regen_hps = 2.5 + 2.0 * dot_share + (2.0 + eq["regen"]) * m_regen
    base_potion_hps = (1.67 if boss.stage == "Pre-HM" else (2.50 if boss.stage == "HM" else 3.33)) * eq["heal_mult"]
    lifesteal_hps = eq["lifesteal"] * 1.15
    net_sustain_hps = round(regen_hps * m_heal + eq["regen_loss"] + base_potion_hps * m_potion + lifesteal_hps * m_lifesteal, 2)

    max_contact_dps = (dmg_taken_max / iframe_for(dmg_taken_max)) + bypass_dot
    incoming_dps = round((dmg_taken / iframe_sec) * realistic_hit_rate * (1.0 - eff_dodge) + bypass_dot, 2)

    revive_ehp = eq["revive"] + eq["overheal"] * 0.6
    overheal_hp = eq["overheal"] * 0.5
    hits_to_die = round(((eff_hp + overheal_hp) / dmg_taken) / max(0.55, 1.0 - eff_dodge), 2)
    net_drain = incoming_dps - net_sustain_hps
    ttd_sec = 999.0 if net_drain <= 0.1 else round(min(999.0, (eff_hp + revive_ehp) / net_drain), 1)

    # --- Layer 3: Real Dynamic Weapon DPS & TTK ---
    dps_info = calc_weapon_dps(
        primary_weps, support_weps, eq, rf, boss, diff_key,
        realistic_hit_rate, build.classes_covered, proj_scale,
    )
    effective_dps = dps_info["effective_dps"] * (0.95 if sinew else 1.0)
    boss_hp = bstats["hp"]
    ttk = boss_hp / max(1.0, effective_dps)
    ttk_sec = round(ttk, 1)

    # --- Layer 1: Hard Gates ---
    time_limit = boss.time_limit
    hard_fail = False
    hard_fail_reason = ""
    if time_limit is not None and ttk >= time_limit:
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

    # --- Layer 4: score = kill speed (45) + survival (45) + debuff immunity (10). 45/45/10 are TAHMİN. ---
    # Bigger bosses of a harder difficulty may take longer; target_ttk is for Eternity HP
    target_sec = boss.target_ttk * boss_hp / boss.hp_by_diff[2]
    speed = target_sec / ttk
    # Chance to last target_sec: how many times more damage you could take than you will, against skill and few-hit luck.
    # It ignores your own kill time, so DPS counts only in the first part.
    margin = (eff_hp + revive_ehp + max(0.0, net_sustain_hps) * target_sec) / (max(0.1, incoming_dps) * target_sec)
    p_win = _logistic(math.log(margin) / math.sqrt(SKILL_SPREAD ** 2 + 1.0 / max(0.5, hits_to_die)))
    # The kill time itself is an estimate, so a tight time limit costs points before it is passed
    in_time = 1.0 if time_limit is None else _logistic(math.log(time_limit / ttk) / PROJ_UNCERTAINTY)
    parts = {"speed": in_time * 45.0 * speed / (speed + 1.0), "survival": in_time * 45.0 * p_win, "immunity": in_time * 10.0 * eq["debuff_imm"]}
    raw_score = min(35.0, sum(parts.values())) if hard_fail else sum(parts.values())
    total_score = round(raw_score, 1)

    # --- Axes (0..10): shown on the site, not part of the score ---
    # 1. Offense / TTK score (0..10 axis, driven strictly by real weapon DPS & TTK!)
    ttk_ratio = boss.target_ttk / max(5.0, ttk_sec)
    # Smooth log-sigmoid curve so 2x faster TTK always scores clearly higher, and Copper Shortsword collapses to ~0.3
    burst_axis = round(min(10.0, max(0.2, 10.0 * (ttk_ratio / (ttk_ratio + 0.55)))), 2)
    pierce_axis = round(min(10.0, max(0.5, burst_axis * (0.70 + 0.25 * min(1.8, dps_info["avg_pierce"])))), 2)
    homing_axis = round(min(10.0, max(0.5, burst_axis * (0.65 + 0.38 * dps_info["avg_homing"]))), 2)

    # 2. Survival / EHP & Sustain axes (0..10, driven strictly by equipped armor/accessories/reforge!)
    htd_bench = 6.5 if boss.stage == "Pre-HM" else (6.0 if boss.stage == "HM" else 5.0)
    def_dr_axis = round(min(10.0, max(0.5, 10.0 * (hits_to_die / (hits_to_die + htd_bench * 0.55)))), 2)
    sustain_ratio = max(0.0, net_sustain_hps + (revive_ehp / 45.0)) / max(4.0, incoming_dps * 0.65 + 4.0)
    sustain_axis = round(min(10.0, max(1.0, 10.0 * (sustain_ratio / (sustain_ratio + 0.55)))), 2)

    # 3. Mobility axis (0..10, driven strictly by equipped boots/wings/dash/insignia!)
    mobility_axis = round(min(10.0, max(0.5, mobility * 0.92 + (0.8 if eq["active_dash"] > 0 else 0.0))), 2)

    # 4. Debuff axis (0..10). Wizard, graze, revive and Precision Seal already count in DPS, EHP and hit rate.
    debuff_axis = round(min(10.0, max(1.0, 3.0 + eq["debuff_imm"] * 5.0 + min(2.0, eq["apen"] / 20.0))), 2)
    axes = {
        "burst": burst_axis,
        "pierce": pierce_axis,
        "homing": homing_axis,
        "mobility": mobility_axis,
        "def_dr": def_dr_axis,
        "sustain": sustain_axis,
        "debuff": debuff_axis,
    }

    tactical_note = ""
    if is_et and "class_vulnerability" in boss.flags:
        tactical_note = ("`Chalice of the Moon` etkisiyle her sınıf her turda +%75 hasar verir" if eq["has_chalice"]
                         else f"Çağrılan sınıf +%75 hasar verir ({build.classes_covered} sınıf hazır)")
    elif boss.index == 28:
        tactical_note = "Gövdeye vur: kafalar yalnızca 1/5 hasar alır"
    elif boss.index == 29:
        tactical_note = "DoT hasarı yarıya iner; %33 can altında faz geçişine kadar vuruşlar 1 hasar"
    elif boss.index == 31:
        tactical_note = "Gövdeye vur: eller yalnızca 1/2 hasar alır"
    elif is_et and "mutant_presence" in breakers:
        tactical_note = "2.0 Mutant Presence (Def/DR Kesilmez; Heal 0.8x, Dodge Yok)"

    if is_immortal:
        regime = "immortal"
        tactical_note = f"Ölümsüz Facetank ({dmg_taken_max} max dmg, +{net_sustain_hps:.1f} HP/s >= {max_contact_dps:.1f} DPS)"
    elif hard_fail:
        regime = "hard_fail"
        tactical_note = f"HARD FAIL: {hard_fail_reason}"
    else:
        regime = "normal"

    return {
        "build": build.name,
        "archetype": build.archetype,
        "class_key": build.class_key or CLASS_KEY_MAP.get(build.archetype, "mixed"),
        "score": total_score,
        "raw_score": raw_score,  # for comparing builds; "score" is rounded for display
        "parts": parts,
        "p_win": p_win,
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
            "hp": eff_hp, "def": eff_def, "rawDr": raw_dr, "overhealHp": overheal_hp, "reviveEhp": revive_ehp,
            "hitRate": realistic_hit_rate, "dodge": eff_dodge, "bypassDot": bypass_dot,
            "iframe": 1.33 if has_cross else 0.67, "iframeOne": 0.67 if has_cross else 0.33,
            "targetSec": target_sec, "debuffImm": eq["debuff_imm"], "mobility": mobility,
            "skillSpread": SKILL_SPREAD, "projUncertainty": PROJ_UNCERTAINTY,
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


Gear = Tuple[float, str, Tuple[str, ...], Optional[str]]  # unrounded score, armor, accessories, mount
GearPair = Tuple[Gear, Optional[Gear]]  # best on foot, best on a mount


_GEAR: Dict[Tuple[CandidateBuild, int, str], GearPair] = {}


def gear_options(build: CandidateBuild, boss_index: int, diff_key: str) -> GearPair:
    key = (build, boss_index, diff_key)
    if key not in _GEAR:
        _GEAR[key] = _find_gear(build, boss_index, diff_key)
    return _GEAR[key]


def _table_gear(table: Tuple[int, str]) -> Tuple[Tuple[int, str], List[CandidateBuild], List[GearPair]]:
    boss_index, diff_key = table
    cands = build_five_class_candidates(BOSSES[boss_index - 1], diff_key)
    return table, cands, [gear_options(c, boss_index, diff_key) for c in cands]


def warm_gear() -> None:
    """Fill the gear cache for all 700 builds on several CPU cores; the results are the same as one by one."""
    tables = [(b.index, d) for b in reversed(BOSSES) for d in DIFFICULTY_KEYS]  # late bosses take longest
    if len(_CANDS) == len(tables):
        return
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 2) // 2)) as pool:
        for table, cands, gear in pool.map(_table_gear, tables):
            _CANDS[table] = cands
            _GEAR.update({(c, *table): g for c, g in zip(cands, gear)})


PAIR_WIDTH = 5
ARMOR_WIDTH = 20  # armors tried with every reforge before the last round, which tries them all
# A mix must beat a full set by this much: some set bonuses are not in the engine (Squire's Ballista panic is worth 0.2-0.4 points)
MIX_MARGIN = 0.5


def _gear_value(gear: Gear) -> float:
    return gear[0] - MIX_MARGIN * is_mix(gear[1])


def _climb(build: CandidateBuild, boss: BossProfile, diff_key: str, armor: str, accs: Sequence[str], mount: Optional[str], goal: str = "", thorough: bool = True) -> Gear:
    """
    Swap one item at a time while the unrounded score rises (or only one of its parts, named by goal).
    thorough: a last round tries every swap with every reforge, so no single swap beats the result, then pairs of swaps.
    """
    pool = _reforge_pool(build, diff_key)
    worn = list(accs)

    def points(rf: str) -> float:
        res = evaluate_v3(build, boss, diff_key, rf, equipped_accessories=worn, override_armor=armor, mount=mount)
        return float(res["parts"][goal] if goal else res["raw_score"]) - MIX_MARGIN * is_mix(armor)  # type: ignore[index, arg-type]

    classes = tuple(dict.fromkeys(str(WEAPON_DB[w]["cls"]) for w in parse_primary_weapons(build.weapons)[0]))
    armors = [a for a in ARMOR_DB if ITEM_MIN_BOSS[a] <= boss.index and (build_armor_cls(build) is None or armor_fits(a, build_armor_cls(build)))]
    armors += armor_mixes(boss.index, diff_key in ("eternity", "masochist"), classes)

    top, reforge = max((points(rf), rf) for rf in pool)
    last_round = False

    def better() -> bool:
        nonlocal top, reforge
        if last_round and points(ANY_REFORGE) < top - 0.01:
            return False
        new = points(reforge), reforge
        if last_round or new[0] > top - 1.0:  # a swap far behind is not worth the other reforges until the last round
            new = max(new, *((points(rf), rf) for rf in pool if rf != reforge))
        if new[0] <= top + 1e-9:
            return False
        top, reforge = new
        return True

    def in_armor(alt: str) -> float:
        nonlocal armor
        old, armor = armor, alt
        found = points(reforge)
        armor = old
        return found

    def options(i: int) -> List[str]:
        return swap_options(worn[i], "accessory", worn, boss.index, diff_key, mount, wide=True)

    def swap_pair() -> bool:
        """Two swaps that only help together: two of the best single swaps, or an item that a worn one blocks (one is made from the other) and a swap for that one."""
        nonlocal top
        before = list(worn)
        free = [options(i) for i in range(len(worn))]
        best = []
        for i, old in enumerate(before):
            tried = []
            for alt in free[i]:
                worn[i] = alt
                tried.append((points(reforge), alt))
            worn[i] = old
            best.append([alt for _, alt in sorted(tried, reverse=True)[:PAIR_WIDTH]])
        for i, k in permutations(range(len(before)), 2):
            worn[k] = ""
            blocked = [alt for alt in options(i) if alt not in free[i] and alt != before[k]]
            worn[k] = before[k]
            for alt in blocked + (best[i] if i < k else []):
                worn[i] = alt
                allowed = options(k)
                for other in best[k]:
                    if other in allowed:
                        worn[k] = other
                        if points(reforge) > top + 1e-9:
                            top = points(reforge)
                            return True
                worn[:] = before
        return False

    shortlist = sorted(armors, key=in_armor, reverse=True)[:5 * ARMOR_WIDTH]
    while True:
        start = top
        for alt in swap_options(mount, "mount", [], boss.index, diff_key) if mount else []:
            old_mount, mount = mount, alt
            if not better():
                mount = old_mount
        for alt in armors if last_round else sorted(shortlist, key=in_armor, reverse=True)[:ARMOR_WIDTH]:
            old, armor = armor, alt
            if not better():
                armor = old
        for i in range(len(worn)):
            for alt in swap_options(worn[i], "accessory", worn, boss.index, diff_key, mount, wide=True):
                old, worn[i] = worn[i], alt
                if not better():
                    worn[i] = old
        if top > start:
            last_round = False
        elif goal or not thorough:
            return top + MIX_MARGIN * is_mix(armor), armor, tuple(worn), mount
        elif not last_round:
            last_round = True
        elif swap_pair():
            last_round = False
        else:
            return top + MIX_MARGIN * is_mix(armor), armor, tuple(worn), mount


def _seed_gear(build: CandidateBuild, boss_index: int, diff_key: str) -> Tuple[str, Tuple[str, ...]]:
    return build.armor.strip("`"), tuple(adapt_accessories_for_diff(parse_backtick_items(build.accessories), boss_index, diff_key))


def _with_mount(build: CandidateBuild, boss: BossProfile, diff_key: str, foot: Gear, thorough: bool = True) -> GearPair:
    mounts = swap_options("", "mount", [], boss.index, diff_key)
    if not mounts:
        return foot, None
    mounted = _climb(build, boss, diff_key, foot[1], foot[2], mounts[-1], thorough=thorough)
    worn = list(foot[2])
    wings = [i for i, a in enumerate(worn) if infer_sub_role(a, "accessory") == "wings_jump"]
    if "Shrimpy Truffle" in mounts and wings and diff_key in ("eternity", "masochist") and not FISHRON_KEEPERS & set(worn):
        # Shrimpy Truffle and Mutant Antibodies only win together, so single swaps never find them: start from the pair
        worn[wings[0]] = "Mutant Antibodies"
        mounted = max(mounted, _climb(build, boss, diff_key, foot[1], worn, "Shrimpy Truffle", thorough=thorough), key=_gear_value)
    # The mounted set can also be a better set on foot
    return max(foot, _climb(build, boss, diff_key, mounted[1], mounted[2], None, thorough=thorough), key=_gear_value), mounted


# Only one of Force of Life and Soul of Dimensions fits (both are wings), and single swaps do not get from one to the other
MUTANT_STARTS = (
    ("Force of Life", "Colossus Soul", "Supersonic Soul", "Soul of the Master", "Force of Earth", "Soul of the Universe", "Force of Spirit", "Solar Enchantment"),
    ("Soul of Dimensions", "Soul of Terraria", "Mark of the Master", "Supreme Deathbringer Fairy", "Celestial Shell", "Soul of the Universe", "Verdant Doomsayer Mask"),
    ("Soul of Dimensions", "Soul of Terraria", "Soul of the Master", "Celestial Shell", "Burning Desire", "Anabasis Cell", "Soul of the Universe"),
    ("Soul of Dimensions", "Soul of Terraria", "Soul of the Master", "Colossus Soul", "Worm Scarf", "Celestial Shell", "Devilshield", "Soul of the Universe"),
)


def _find_gear(build: CandidateBuild, boss_index: int, diff_key: str) -> GearPair:
    """
    (best set on foot, best set on a mount or None when none can be used).
    Climbs from three sets: the seed, and the sets the same search finds for kill speed alone and for survival alone.
    shortcut: a pair of swaps is only tried among the PAIR_WIDTH best per slot; widen it if a better set is found by hand.
    """
    boss = BOSSES[boss_index - 1]
    armor, accs = _seed_gear(build, boss_index, diff_key)
    starts = [(armor, accs), *(_climb(build, boss, diff_key, armor, accs, None, goal)[1:3] for goal in ("speed", "survival"))]
    if boss_index == 35 and diff_key in ("eternity", "masochist"):
        starts += [(armor, tuple(adapt_accessories_for_diff(x, boss_index, diff_key))) for x in MUTANT_STARTS]
    foot = max((_climb(build, boss, diff_key, a, x, None) for a, x in starts), key=_gear_value)
    return _with_mount(build, boss, diff_key, foot)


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
        if best is None or float(res["raw_score"]) > float(best["raw_score"]):  # type: ignore[arg-type]
            best = res

    assert best is not None
    best["reforge_delta"] = round(float(best["score"]) - worst_score, 1)
    return best


ADVICE_STEPS, ADVICE_MARGIN = 4, 0.2  # a smaller gain is not worth an item change


def _panel_build(q: Dict[str, object]) -> CandidateBuild:
    seed = next(c for c in _seed_candidates(BOSSES[q["boss"] - 1]) if c.class_key == q["classKey"])  # type: ignore[operator]
    return replace(seed, weapons=" + ".join(map(weapon_text, q["weapons"])), support_weapons=", ".join(f"`{n}`" for n in q["support"] if n))  # type: ignore[arg-type, attr-defined]


def swap_panel(request: str) -> str:
    """
    For the site's item swap panel, which runs this file in the browser: JSON in, JSON out.
    in: boss, diff, classKey, weapons, support, armor, accessories ("" = empty slot), mount (null = on foot);
        armor is a set name or [helmet, body, legs]; reforges: one per accessory slot, "" = whatever scores best
    out: result with the best reforge, the armor pieces, the set they complete ("" = none), and what may go into each slot
    """
    q = json.loads(request)
    boss, dk = BOSSES[q["boss"] - 1], q["diff"]
    build = seed = _panel_build(q)
    pins = [r for a, r in zip(q["accessories"], q.get("reforges") or [""] * len(q["accessories"])) if a]

    def per_slot(rf: str) -> List[str]:
        """The chosen reforges; the open slots share `rf` ("A/B" = first half A, the rest B)."""
        parts, open_slots = rf.split("/"), pins.count("")
        fill = iter([parts[0]] * (open_slots // 2 if len(parts) > 1 else open_slots) + [parts[-1]] * open_slots)
        return [p or next(fill) for p in pins]

    def reforged(rf: str) -> str:
        return ",".join(per_slot(rf)) if any(pins) and len(pins) > 1 else per_slot(rf)[0] if any(pins) else rf

    armor = q["armor"] if isinstance(q["armor"], list) else armor_pieces(q["armor"], str(WEAPON_DB[q["weapons"][0]]["cls"]))
    sets = matching_sets(armor)
    names = sets if len(sets) > 1 else [PIECE_JOIN.join(armor)]
    res = max((evaluate_v3(build, boss, dk, rf, equipped_accessories=[a for a in q["accessories"] if a], override_armor=name, mount=q["mount"])
               for name in names for rf in dict.fromkeys(map(reforged, _reforge_pool(build, dk)))), key=lambda r: float(r["raw_score"]))  # type: ignore[arg-type]

    def options(slot: str, names: Sequence[str]) -> List[List[str]]:
        worn = [n or f"empty {i}" for i, n in enumerate(names)]  # the engine finds a slot by its item, so empty slots need distinct names
        any_role = slot != "weapon" or seed.class_key == "mixed"
        return [sorted(alt for alt in swap_options(n, slot, worn, boss.index, dk, q["mount"], weapon_cls=build_armor_cls(seed), any_role=any_role)
                       if slot != "support" or alt not in WHIP_ITEMS or n in WHIP_ITEMS) for n in worn]

    return json.dumps({
        "armor": armor,
        "set": res["armor"] if sets else "",  # Gaia Armor has two modes: the one that was scored
        "reforges": str(res["reforge"]).split(",") if any(pins) else per_slot(str(res["reforge"])),  # of the filled slots, in order
        "reforgeOptions": {r: reforge_bonuses_v3(r, 1, boss.stage, dk in ("eternity", "masochist")) for r in AUTO_REFORGE_POOL if "/" not in r},
        "result": {k: res[k] for k in ("raw_score", "reforge", "effective_dps", "ttk_sec", "effective_def", "effective_dr", "dmg_taken", "hits_to_die",
                                       "net_sustain_hps", "p_win", "hard_fail_reason")}
                  | {"hp": res["panel"]["hp"], "mobility": res["panel"]["mobility"], "debuff_imm": res["panel"]["debuffImm"]},  # type: ignore[index]
        "options": {"weapons": options("weapon", q["weapons"]), "support": options("support", q["support"]), "armor": [sorted(p for p in table if piece_gate(p) <= boss.index) for table in ARMOR_PIECES],
                    "accessories": options("accessory", q["accessories"]), "mount": [sorted(swap_options("", "mount", [], boss.index, dk))]},
    })


def swap_advice(request: str) -> str:
    """
    For the same panel: what to change next, given what the reader already changed. JSON in, JSON out.
    in: the swap_panel request plus keep: for each key (weapons, support, armor, accessories, mount) the slots the reader locked,
        and banned: item names never to suggest; one that is worn is replaced first, even when that costs points
    out: steps: up to ADVICE_STEPS changes, each the best one after those before it: key, slot, old, new, score, idle
        (idle: wings, boots or a normal dash that do not work on the mount), then one with key "reforges" when others beat the ones
        in use, chosen by the reader or not; armor and reforges change as a list ("" = the panel picks).
        reforges: what all filled accessories carry in the end
    shortcut: one change at a time, from the best item and from each mount, and armor changes by a full set or one piece;
        other pairs that only win together are missed. The full search takes minutes.
    """
    q = json.loads(request)
    boss, dk, keep, banned = BOSSES[q["boss"] - 1], q["diff"], q["keep"], set(q["banned"])
    main_cls = str(WEAPON_DB[q["weapons"][0]]["cls"])
    sets = [armor_pieces(n, main_cls) for n in swap_options("", "armor", [], boss.index, dk, weapon_cls=build_armor_cls(_panel_build(q)), any_role=True)]
    pieces = [[p for p in table if piece_gate(p) <= boss.index] for table in ARMOR_PIECES]
    Gear = Dict[str, Any]
    Change = Tuple[str, int, Any]  # key, slot, new

    def panel(gear: Gear) -> Gear:
        out = json.loads(swap_panel(json.dumps(gear)))
        out["value"] = out["result"]["raw_score"] - MIX_MARGIN * (not out["set"])  # like the full search: a mix must clearly beat a set
        return out

    def after(gear: Gear, change: Change) -> Gear:
        key, i, new = change
        return {**gear, key: new if key in ("mount", "armor", "reforges") else [new if k == i else a for k, a in enumerate(gear[key])]}

    def quick(gear: Gear, reforges: Sequence[str]) -> float:
        """Score with one reforge per accessory slot, without trying others."""
        worn = [(a, r) for a, r in zip(gear["accessories"], reforges) if a]
        rf = ",".join(r for _, r in worn) if len(worn) > 1 else worn[0][1] if worn else "Warding"
        build, names = _panel_build(gear), matching_sets(gear["armor"])
        return max(float(evaluate_v3(build, boss, dk, rf, equipped_accessories=[a for a, _ in worn], override_armor=name, mount=gear["mount"])["raw_score"])  # type: ignore[arg-type]
                   for name in names or [PIECE_JOIN.join(gear["armor"])]) - MIX_MARGIN * (not names)

    def per_slot(gear: Gear, out: Gear) -> List[str]:
        given = iter(out["reforges"])
        return [next(given) if a else "Warding" for a in gear["accessories"]]

    def best_change(gear: Gear, out: Gear, changes: Sequence[Change]) -> Change:
        reforges = per_slot(gear, out)
        ranked = sorted(changes, key=lambda ch: quick(after(gear, ch), reforges), reverse=True)
        return max(ranked[:5], key=lambda ch: panel(after(gear, ch))["value"])

    def banned_slots(gear: Gear) -> set:
        slots = {(key, i) for key in ("weapons", "support", "accessories") for i, n in enumerate(gear[key]) if n in banned and i not in keep[key]}
        return slots | ({("armor", -1)} if any(p in banned and i not in keep["armor"] for i, p in enumerate(gear["armor"])) else set())

    def all_changes(gear: Gear, done: set, any_role: bool = False) -> List[Change]:
        mount, worn = gear["mount"], [a or f"empty {i}" for i, a in enumerate(gear["accessories"])]
        wingless = not mount and not any(infer_sub_role(a, "accessory") == "wings_jump" for a in worn)
        out: List[Change] = [("accessories", i, alt) for i, a in enumerate(worn) if i not in keep["accessories"] and ("accessories", i) not in done
                             for alt in swap_options(a, "accessory", worn, boss.index, dk, mount, wide=True, any_role=wingless or any_role)]
        hybrid = q["classKey"] == "mixed" and len(gear["weapons"]) == 1
        for key, slot in (("weapons", "weapon"), ("support", "support")):
            held = [n or f"empty {i}" for i, n in enumerate(gear[key])]
            out += [(key, i, alt) for i, n in enumerate(held) if i not in keep[key] and (key, i) not in done
                    for alt in swap_options(n, slot, held, boss.index, dk, any_role=hybrid and key == "weapons")
                    if not WEAPON_DB[alt].get("rare") and (alt not in WHIP_ITEMS or key == "weapons" and not hybrid or n in WHIP_ITEMS)]
        if ("armor", -1) not in done:
            now = gear["armor"]
            tries = sets + [[p if k == i else old for k, old in enumerate(now)] for i in range(3) for p in pieces[i]]
            out += [("armor", -1, t) for t in tries if t != now and all(t[i] == now[i] for i in keep["armor"])]
        return [ch for ch in out if not banned.intersection([p for i, p in enumerate(ch[2]) if i not in keep["armor"]] if ch[0] == "armor" else [ch[2]])]

    def climb(gear: Gear, out: Gear, first: Optional[Change]) -> Tuple[Gear, Gear, List[Gear]]:
        steps: List[Gear] = []
        stuck: set = set()  # banned, but nothing can replace it
        free = 0
        while free < ADVICE_STEPS:
            bad = set() if first else banned_slots(gear) - stuck
            changes = [first] if first else [ch for any_role in (False, True) for ch in all_changes(gear, set(), any_role) if ch[:2] in bad] if bad else (
                all_changes(gear, {(s["key"], s["slot"]) for s in steps}))
            if bad and not changes:
                changes = [(key, i, "") for key, i in bad if key in ("support", "accessories")]
                if not changes:
                    stuck |= bad
                    continue
            if not changes:
                break
            key, i, new = change = best_change(gear, out, changes)
            then = panel(after(gear, change))
            if not first and not bad and min(then["value"] - out["value"], then["result"]["raw_score"] - out["result"]["raw_score"]) < ADVICE_MARGIN:
                break
            old = gear[key] if i < 0 else gear[key][i]
            idle = key == "accessories" and bool(gear["mount"] and old) and old not in ABILITY_DASHES and bool(
                infer_sub_role(old, "accessory") in ("boots", "wings_jump", "dash") or ACCESSORY_DB.get(old, {}).get("active_dash"))
            steps.append({"key": key, "slot": i, "old": old or "", "new": new or "", "score": then["result"]["raw_score"], "idle": idle})
            free += not bad
            gear, out, first = after(gear, change), then, None
        return gear, out, steps

    start = panel(q)
    q["armor"] = start["armor"]
    must = bool(banned_slots(q)) or not keep["mount"] and q["mount"] in banned
    firsts: List[Optional[Change]] = [] if not keep["mount"] and q["mount"] in banned else [None]
    if not keep["mount"]:
        mounts: List[Change] = [("mount", -1, m) for m in swap_options("", "mount", [], boss.index, dk) if m != q["mount"] and m not in banned]
        firsts += [best_change(q, start, mounts)] if mounts else []
        firsts += [("mount", -1, None)] if q["mount"] else []
    gear, out, steps = max((climb(q, start, first) for first in firsts), key=lambda found: (-len(banned_slots(found[0])), found[1]["value"]))
    if not must and out["value"] < start["value"] + ADVICE_MARGIN:
        gear, out, steps = q, start, []

    # The panel tries one reforge or two halves; here each slot may differ
    best = per_slot(gear, out)
    top = plain = quick(gear, best)
    while True:
        tries = {tuple(r if k == i else old for k, old in enumerate(best)) for i, a in enumerate(gear["accessories"]) if a
                 for r in AUTO_REFORGE_POOL if "/" not in r}
        found = max(((quick(gear, t), t) for t in sorted(tries)), default=(top, ()))
        if found[0] <= top + 1e-9:
            break
        top, best = found[0], list(found[1])
    if top >= plain + ADVICE_MARGIN:
        old = gear.get("reforges") or []
        out, new = max(((panel(after(gear, ("reforges", -1, new))), new) for new in ([""] * len(best), [r if a else "" for a, r in zip(gear["accessories"], best)])),
                       key=lambda found: round(found[0]["result"]["raw_score"], 2))  # on a tie the first: the panel picks
        steps.append({"key": "reforges", "slot": -1, "old": old, "new": new, "score": out["result"]["raw_score"], "idle": False})
    return json.dumps({"steps": steps, "reforges": out["reforges"]})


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
    primary = [w.split(" - ")[0] for w in parse_primary_weapons(weapons)[0]]
    if len(primary) > 1:
        return "4 Sınıf Rotasyonu"
    if class_key in ("melee", "ranged", "magic"):
        return f"{primary[0]} {dict(melee='Melee', ranged='Ranger', magic='Mage')[class_key]}"
    minion = next(x for x in parse_backtick_items(support) if WEAPON_DB.get(x, {}).get("cls") == "Summon").split(" - ")[0]
    return f"{primary[0]} + {minion.removesuffix(' Staff')} {'Summoner' if class_key == 'summoner' else 'Hibrit'}"


def weapon_text(name: str) -> str:
    return f"`{name}` (`{WEAPON_AMMO[name]}`)" if name in WEAPON_AMMO else f"`{name}`"


_CANDS: Dict[Tuple[int, str], List[CandidateBuild]] = {}


def build_five_class_candidates(boss: BossProfile, diff_key: str) -> List[CandidateBuild]:
    key = (boss.index, diff_key)
    if key not in _CANDS:
        _CANDS[key] = _pick_weapons(_seed_candidates(boss), boss, diff_key)
    return _CANDS[key]


def weapon_pool(boss_index: int, support: bool, diff_key: str) -> List[str]:
    """Weapons (or minions and sentries) obtainable before the boss on this difficulty, without very rare drops."""
    closed = {"classic": ETERNITY_ONLY_ITEMS | EXPERT_ONLY_ITEMS, "expert": ETERNITY_ONLY_ITEMS}.get(diff_key, set())
    return [
        n for n, w in WEAPON_DB.items()
        if ITEM_MIN_BOSS.get(n, 99) <= boss_index and bool(w.get("minion")) == support and not w.get("rare")
        and n not in closed and n not in DEBUFF_SUPPORT and "/" not in n
    ]


def _pick_weapons(seeds: List[CandidateBuild], boss: BossProfile, diff_key: str) -> List[CandidateBuild]:
    """
    Give each class its best weapon, minion and sentry on this difficulty; "mixed" gets the best weapon no other class uses.
    All weapons are compared in the starting gear, then the best four again, each in its own best gear,
    then minion, sentry and weapon once more in the winner's gear.
    shortcut: a weapon that needs its own different gear to win is missed when it is fifth or lower in the starting gear.
    """
    minions = [n for n in weapon_pool(boss.index, True, diff_key) if not WEAPON_DB[n].get("sentry")]
    sentries = [n for n in weapon_pool(boss.index, True, diff_key) if WEAPON_DB[n].get("sentry")]
    weapons = weapon_pool(boss.index, False, diff_key)
    is_et = diff_key in ("eternity", "masochist")

    def rank(b: CandidateBuild) -> Tuple[float, float, str]:
        res = evaluate_v3(b, boss, diff_key, "Menacing")
        return float(res["raw_score"]), float(res["effective_dps"]), b.weapons  # type: ignore[arg-type]

    out: List[CandidateBuild] = []
    best_of: Dict[str, str] = {}
    for seed in seeds:
        debuffs = [x for x in parse_backtick_items(seed.support_weapons) if x in DEBUFF_SUPPORT
                   and not debuff_immune(boss, "betsy" if x == "Betsy's Wrath" else "ichor", is_et)]
        rotation = len(parse_primary_weapons(seed.weapons)[0]) > 1

        def with_gear(names: Sequence[str], sup: Sequence[str]) -> CandidateBuild:
            return replace(seed, weapons=" + ".join(map(weapon_text, names)), support_weapons=", ".join(f"`{x}`" for x in [*sup, *debuffs]))

        if rotation:
            options = [list(best_of.values())]
        elif seed.class_key == "mixed":
            options = [[w] for w in weapons if w not in best_of.values() and WEAPON_DB[w]["cls"] != "Summon"]
        else:
            options = [[w] for w in weapons if WEAPON_DB[w]["cls"] == seed.archetype]
        sup = [minions[0]]
        for _ in range(2):  # the best minion depends on the whip and the other way round
            names = max(options, key=lambda ns: rank(with_gear(ns, sup)))
            minion = max(minions, key=lambda m: rank(with_gear(names, [m])))
            sup = [minion, *([max(sentries, key=lambda t: rank(with_gear(names, [minion, t])))] if sentries else [])]
        finalists = sorted(options, key=lambda ns: rank(with_gear(ns, sup)), reverse=True)[:4]
        armor, accs = _seed_gear(seed, boss.index, diff_key)
        found = []
        for ns in finalists:
            b = with_gear(ns, sup)
            pair = _with_mount(b, boss, diff_key, _climb(b, boss, diff_key, armor, accs, None, thorough=False), thorough=False)
            found.append((max(g[0] for g in pair if g), ns, pair[0]))
            armor, accs = pair[0][1:3]  # the next weapon starts from this set, which is close to its own best
        _, names, (_, armor, accs, _) = max(found, key=lambda f: f[:2])

        def in_gear(ns: Sequence[str], support: Sequence[str]) -> float:
            b = with_gear(ns, support)
            return max(float(evaluate_v3(b, boss, diff_key, rf, equipped_accessories=accs, override_armor=armor)["raw_score"]) for rf in _reforge_pool(b, diff_key))  # type: ignore[arg-type]

        # The starting gear chose the minion, sentry and finalists: choose each once more in the gear that was found
        sup = [max(minions, key=lambda m: in_gear(names, [m, *sup[1:]])), *sup[1:]]
        if sentries:
            sup = [sup[0], max(sentries, key=lambda t: in_gear(names, [sup[0], t]))]
        names = max(options, key=lambda ns: in_gear(ns, sup))
        if not rotation and seed.class_key != "mixed":
            best_of[seed.class_key] = names[0]
        picked = with_gear(names, sup)
        out.append(replace(picked, name=_build_name(seed.class_key, picked.weapons, picked.support_weapons)))
    return out


def _seed_candidates(boss: BossProfile) -> List[CandidateBuild]:
    """
    Starting gear of the 5 classes (melee, ranged, magic, summoner, mixed). _pick_weapons() replaces the weapons;
    here they only say whether the build is a 4-class rotation and which debuff weapon supports it.
    Armor and accessories are starting points: best_gear() improves them for each difficulty.
    """
    o = boss.index
    hp = 200 if o <= 2 else (400 if o <= 14 else 500)  # Life Fruit grows only after the first Mech Boss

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
        minion = "`Raven Staff`, `Golden Shower`"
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
    warm_gear()
    assert len(BOSSES) == 35, f"Expected 35 bosses, got {len(BOSSES)}"
    results: List[Dict[str, object]] = []
    for boss in BOSSES:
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
            cands = build_five_class_candidates(boss, diff_key)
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
    print("FARGO'S SOULS MOD 2.0 (RETURNAL) — v7 REAL-STAT ENGINE (35 BOSSES x 5 CLASSES x 4 DIFFS = 700)")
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
    parser = argparse.ArgumentParser(description="Fargo's Souls 2.0 v7 Real-Stat Build Scoring Engine")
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
