#!/usr/bin/env python3
"""
Terraria Fargo's Souls Mod 2.0 (Returnal) — Transparent Build Scoring Engine
===========================================================================
Pure Fargo's Souls Mod 2.0 + Fargo's Mutant Mod (NO Calamity).

Evaluates 3 competing candidate builds BEFORE EVERY SINGLE ONE of the 35 bosses
across 3 difficulties:
  - normal_expert : Vanilla Classic/Expert rules (Eternity OFF, k_diff=0.50/0.75)
  - eternity      : Expert + Mutant's Gift (k_diff=0.75, Eternity drops ON)
  - masochist     : Master + Mutant's Gift (k_diff=1.00, +1 slot, +10% enemy DR,
                    stricter AI weights, Mutant Presence from Phase 1)

Mathematical basis:
  - data/mechanics-and-formulas.md
  - data/boss-matrix.md
  - data/item-catalog.md

Usage:
  python data/score_builds.py
  python data/score_builds.py --json
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import dataclass, field
from typing import Dict, List, Tuple


# ---------------------------------------------------------------------------
# 1. Verified Mechanics Constants (from data/mechanics-and-formulas.md)
# ---------------------------------------------------------------------------

DIFFICULTY_PARAMS: Dict[str, Dict[str, float | int | bool]] = {
    "normal_expert": {
        "label": "Normal/Expert",
        "def_mult": 0.50,          # Normal baseline (Expert is 0.75; noted in guide)
        "slots_prehm": 5,
        "slots_hm": 5,
        "eternity_drops": False,
        "enemy_dr_bonus": 0.00,
        "dmg_scale": 0.70,
        "mobility_w_bonus": 0,
        "sustain_w_bonus": 0,
    },
    "eternity": {
        "label": "Eternity",
        "def_mult": 0.75,
        "slots_prehm": 5,
        "slots_hm": 6,
        "eternity_drops": True,
        "enemy_dr_bonus": 0.00,
        "dmg_scale": 1.00,
        "mobility_w_bonus": 0,
        "sustain_w_bonus": 0,
    },
    "masochist": {
        "label": "Masochist",
        "def_mult": 1.00,
        "slots_prehm": 6,
        "slots_hm": 7,
        "eternity_drops": True,
        "enemy_dr_bonus": 0.10,    # Conservative 2.0 enemy durability factor
        "dmg_scale": 1.28,
        "mobility_w_bonus": 1,
        "sustain_w_bonus": 1,
    },
}

DR_CAP = 0.75


# ---------------------------------------------------------------------------
# 2. Data Structures
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class BossProfile:
    index: int
    name: str
    stage: str               # "Pre-HM", "HM", "Post-ML"
    tier_label: str
    raw_dmg: int             # Representative Eternity/base boss hit damage
    boss_def: int            # Representative boss defense
    weights: Dict[str, int]  # burst, pierce, homing, mobility, def_dr, sustain, debuff
    flags: Tuple[str, ...] = ()
    # Supported flags:
    #   "disable_dodge", "nullification_curse", "oceanic_maul",
    #   "dot_resist", "projectile_reflect", "abominable_presence",
    #   "mutant_presence", "neurotoxin"


@dataclass(frozen=True)
class CandidateBuild:
    name: str
    archetype: str           # e.g. "Ranged", "Melee", "Summon", "Magic", "Multiclass"
    weapons: str
    armor: str
    accessories: str
    reforge_normal: str
    reforge_eternity: str
    reforge_masochist: str
    # Quantitative combat stats (for exact Defense/DR/DPS/EHP math)
    hp: int
    defense: int             # Base armor + accessory defense before reforge
    dr: float                # Additive DR (0.0 to 0.75)
    dodge: float             # Passive dodge chance (e.g. 0.10 MNG, 0.15 Hallowed)
    dmg_bonus: float         # Additive damage bonus (e.g. 0.35 = +35%)
    crit_chance: float       # Base crit chance (0.04 to 1.00)
    armor_pen: int           # Armor pen + Ichor (15) + Betsy's Curse (40)
    graze_mult: float        # 1.00 (none), 1.25 (Sparkling Adoration), 1.30 (Abom Wand)
    has_revive: bool         # Fossil / Spectre / Abominable Wand cheat-death
    lifesteal_score: float   # 0.0 - 4.0 portion of sustain from lifesteal/regen
    # Core performance ratings (0.0 - 10.0) derived from verified item traits
    burst_base: float
    pierce_base: float
    homing_base: float
    mobility_base: float
    sustain_base: float      # Non-lifesteal + lifesteal combined baseline
    debuff_base: float
    synergy_base: float      # Slot consolidation, Wizard Enchant, Parry/Graze synergy
    # Tactical metadata
    classes_covered: int = 1
    dot_reliant: bool = False
    reflection_risk: bool = False
    eternity_dep: float = 0.0  # Score delta in Normal/Expert when Eternity drops are OFF
    masochist_edge: float = 0.0  # Extra resilience/precision edge in Masochist


# ---------------------------------------------------------------------------
# 3. Core Mathematical Formulas
# ---------------------------------------------------------------------------

def reforge_bonuses(reforge: str, slots: int) -> Tuple[int, float, float]:
    """Return (flat_defense, additive_dmg, crit_chance) from accessory reforges."""
    r = reforge.lower()
    if "warding" in r and ("menacing" in r or "lucky" in r):
        half_def = slots // 2
        half_off = slots - half_def
        if "lucky" in r:
            return half_def * 4, 0.0, half_off * 0.04
        return half_def * 4, half_off * 0.04, 0.0
    if "warding" in r:
        return slots * 4, 0.0, 0.0
    if "lucky" in r and "menacing" in r:
        half_l = slots // 2
        half_m = slots - half_l
        return 0, half_m * 0.04, half_l * 0.04
    if "lucky" in r:
        return 0, 0.0, slots * 0.04
    if "menacing" in r:
        return 0, slots * 0.04, 0.0
    return 0, 0.0, 0.0


def calc_ehp_score(
    build: CandidateBuild,
    boss: BossProfile,
    diff_key: str,
    reforge: str,
) -> Tuple[float, float, int]:
    """
    Calculate Effective HP score (0..10), Hits-To-Die, and Net Damage Taken
    using exact Terraria 1.4.4 / Fargo's Souls 2.0 formulas.
    """
    params = DIFFICULTY_PARAMS[diff_key]
    k_diff = float(params["def_mult"])
    slots = int(params["slots_prehm"] if boss.stage == "Pre-HM" else params["slots_hm"])
    r_def, _, _ = reforge_bonuses(reforge, slots)

    eff_hp = float(build.hp)
    eff_def = float(build.defense + r_def)
    eff_dr = min(DR_CAP, build.dr)
    eff_dodge = build.dodge

    is_et = diff_key in ("eternity", "masochist")

    # Apply boss-specific defense/DR/dodge debuffs (only when Eternity/Masochist active)
    if is_et:
        if "disable_dodge" in boss.flags:
            eff_dodge = 0.0
        if "nullification_curse" in boss.flags:
            eff_dodge *= 0.25  # Black Belt / passive dodge heavily restricted
        if "oceanic_maul" in boss.flags:
            eff_def *= 0.65
            eff_hp *= 0.85
        if "abominable_presence" in boss.flags:
            eff_def = max(0.0, eff_def - 15.0)
            eff_dr = max(0.0, eff_dr - 0.15)
            eff_dodge = 0.0
        if "mutant_presence" in boss.flags:
            # Eternity: Phase 2 (~60% of fight); Masochist: 100% of fight
            mp_ratio = 0.60 if diff_key == "eternity" else 1.00
            eff_def = eff_def * (1.0 - 0.50 * mp_ratio)
            eff_dr = eff_dr * (1.0 - 0.50 * mp_ratio)
            eff_dodge = eff_dodge * (1.0 - mp_ratio)
    else:
        # Normal/Expert: no Eternity drops -> slight reduction if build relies on them
        eff_dr = max(0.0, eff_dr - build.eternity_dep * 0.03)

    eff_dr = min(DR_CAP, max(0.0, eff_dr))
    boss_hit = boss.raw_dmg * float(params["dmg_scale"])

    # Terraria 1.4.4 damage formula: Defense first, then DR
    after_def = boss_hit - math.ceil(eff_def * k_diff)
    dmg_taken = max(1, math.floor(after_def * (1.0 - eff_dr)))

    hits_to_die = (eff_hp / dmg_taken) / max(0.50, 1.0 - eff_dodge)

    # Normalize hits_to_die to 0..10 using stage-appropriate benchmark
    # Pre-HM target ~6.5 hits, HM ~6.0 hits, Post-ML ~5.0 hits
    benchmark = 6.5 if boss.stage == "Pre-HM" else (6.0 if boss.stage == "HM" else 5.0)
    raw_score = 10.0 * (hits_to_die / (hits_to_die + benchmark * 0.55))
    # Bonus for flat DR & defense efficiency
    ehp_score = min(10.0, max(1.5, raw_score * 1.18))
    return round(ehp_score, 2), round(hits_to_die, 2), dmg_taken


def calc_dps_multiplier(
    build: CandidateBuild,
    boss: BossProfile,
    diff_key: str,
    reforge: str,
) -> float:
    """
    Calculate relative DPS multiplier from Reforge math, Crit, Armor Pen/Shred,
    Graze, and Masochist Enemy DR.
    """
    params = DIFFICULTY_PARAMS[diff_key]
    slots = int(params["slots_prehm"] if boss.stage == "Pre-HM" else params["slots_hm"])
    _, r_dmg, r_crit = reforge_bonuses(reforge, slots)

    total_d = build.dmg_bonus + r_dmg
    # Pure summoners rarely benefit from crit unless whip-tag; keep crit modest
    eff_crit = min(1.0, build.crit_chance + (r_crit * 0.25 if build.archetype == "Summon" else r_crit))

    # Enemy defense always uses 0.50x in Terraria
    eff_enemy_def = max(0, boss.boss_def - build.armor_pen)
    # Approximate base hit scaling by stage
    base_weapon_hit = 38.0 if boss.stage == "Pre-HM" else (85.0 if boss.stage == "HM" else 210.0)
    raw_hit = base_weapon_hit * (1.0 + total_d)
    net_hit = max(1.0, raw_hit - math.ceil(eff_enemy_def * 0.5))
    shred_factor = net_hit / max(1.0, raw_hit - math.ceil(boss.boss_def * 0.5))

    graze = build.graze_mult if bool(params["eternity_drops"]) else 1.0
    enemy_dr_factor = 1.0 - float(params["enemy_dr_bonus"])

    # Normalize around a baseline of (1 + d) * (1 + c)
    return (1.0 + total_d) * (1.0 + eff_crit) * shred_factor * graze * enemy_dr_factor


# ---------------------------------------------------------------------------
# 3b. v2.0 5-Layer Physics & Survival Engine Metadata (per Boss)
# ---------------------------------------------------------------------------

# (boss_hp_et, time_limit_sec, time_limit_reason, target_ttk, boss_dr_et, breakers_et)
BOSS_PHYSICS: Dict[int, Dict[str, object]] = {
    1:  {"hp": 1400,   "limit": None,  "limit_lbl": None,                       "target_ttk": 35,  "dr": 0.00, "breakers": ()},
    2:  {"hp": 2800,   "limit": None,  "limit_lbl": None,                       "target_ttk": 40,  "dr": 0.00, "breakers": ()},
    3:  {"hp": 3640,   "limit": 540.0, "limit_lbl": "Şafak Despawn (540s)",     "target_ttk": 45,  "dr": 0.00, "breakers": ("curse_of_the_moon",)},
    4:  {"hp": 4200,   "limit": None,  "limit_lbl": None,                       "target_ttk": 48,  "dr": 0.00, "breakers": ()},
    5:  {"hp": 10500,  "limit": None,  "limit_lbl": None,                       "target_ttk": 45,  "dr": 0.00, "breakers": ()},
    6:  {"hp": 4800,   "limit": None,  "limit_lbl": None,                       "target_ttk": 45,  "dr": 0.00, "breakers": ()},
    7:  {"hp": 4760,   "limit": None,  "limit_lbl": None,                       "target_ttk": 48,  "dr": 0.00, "breakers": ()},
    8:  {"hp": 8800,   "limit": 540.0, "limit_lbl": "Şafak 1-Shot (540s)",      "target_ttk": 55,  "dr": 0.00, "breakers": ()},
    9:  {"hp": 11900,  "limit": None,  "limit_lbl": None,                       "target_ttk": 58,  "dr": 0.00, "breakers": ()},
    10: {"hp": 10000,  "limit": None,  "limit_lbl": None,                       "target_ttk": 55,  "dr": 0.00, "breakers": ()},
    11: {"hp": 11200,  "limit": 170.5, "limit_lbl": "Harita Sonu (170.5s)",     "target_ttk": 52,  "dr": 0.00, "breakers": ()},
    12: {"hp": 28800,  "limit": None,  "limit_lbl": None,                       "target_ttk": 60,  "dr": 0.00, "breakers": ("minion_dr_shield",)},
    13: {"hp": 34000,  "limit": None,  "limit_lbl": None,                       "target_ttk": 62,  "dr": 0.00, "breakers": ("oceanic_maul",)},
    14: {"hp": 120000, "limit": 540.0, "limit_lbl": "Şafak Despawn (540s)",     "target_ttk": 62,  "dr": 0.00, "breakers": ()},
    15: {"hp": 54000,  "limit": 540.0, "limit_lbl": "Şafak 1-Shot (540s)",      "target_ttk": 65,  "dr": 0.00, "breakers": ("defenseless",)},
    16: {"hp": 64500,  "limit": 540.0, "limit_lbl": "Şafak Despawn (540s)",     "target_ttk": 65,  "dr": 0.00, "breakers": ()},
    17: {"hp": 48000,  "limit": None,  "limit_lbl": None,                       "target_ttk": 64,  "dr": 0.00, "breakers": ()},
    18: {"hp": 42000,  "limit": None,  "limit_lbl": None,                       "target_ttk": 64,  "dr": 0.00, "breakers": ("neurotoxin",)},
    19: {"hp": 62000,  "limit": None,  "limit_lbl": None,                       "target_ttk": 60,  "dr": 0.10, "breakers": ()},
    20: {"hp": 75000,  "limit": 120.0, "limit_lbl": "Eternia Crystal HP (120s)","target_ttk": 55,  "dr": 0.00, "breakers": ("mutant_nibble", "crystal_gate")},
    21: {"hp": 66000,  "limit": None,  "limit_lbl": None,                       "target_ttk": 65,  "dr": 0.00, "breakers": ("oceanic_maul",)},
    22: {"hp": 98000,  "limit": 540.0, "limit_lbl": "Şafak 1-Shot (540s)",      "target_ttk": 68,  "dr": 0.00, "breakers": ()},
    23: {"hp": 48000,  "limit": None,  "limit_lbl": None,                       "target_ttk": 58,  "dr": 0.00, "breakers": ()},
    24: {"hp": 217500, "limit": None,  "limit_lbl": None,                       "target_ttk": 85,  "dr": 0.00, "breakers": ("moon_bite", "curse_of_the_moon")},
    25: {"hp": 180000, "limit": None,  "limit_lbl": None,                       "target_ttk": 75,  "dr": 0.00, "breakers": ()},
    26: {"hp": 210000, "limit": None,  "limit_lbl": None,                       "target_ttk": 78,  "dr": 0.00, "breakers": ()},
    27: {"hp": 220000, "limit": None,  "limit_lbl": None,                       "target_ttk": 80,  "dr": 0.00, "breakers": ()},
    28: {"hp": 240000, "limit": None,  "limit_lbl": None,                       "target_ttk": 80,  "dr": 0.00, "breakers": ()},
    29: {"hp": 110000, "limit": None,  "limit_lbl": None,                       "target_ttk": 75,  "dr": 0.90, "breakers": ()},
    30: {"hp": 230000, "limit": None,  "limit_lbl": None,                       "target_ttk": 80,  "dr": 0.00, "breakers": ("orb_shield",)},
    31: {"hp": 235000, "limit": None,  "limit_lbl": None,                       "target_ttk": 82,  "dr": 0.00, "breakers": ()},
    32: {"hp": 260000, "limit": None,  "limit_lbl": None,                       "target_ttk": 84,  "dr": 0.00, "breakers": ()},
    33: {"hp": 380000, "limit": None,  "limit_lbl": None,                       "target_ttk": 92,  "dr": 0.00, "breakers": ()},
    34: {"hp": 650000, "limit": None,  "limit_lbl": None,                       "target_ttk": 100, "dr": 0.00, "breakers": ("abominable_presence", "abominable_fang")},
    35: {"hp": 1200000,"limit": None,  "limit_lbl": None,                       "target_ttk": 110, "dr": 0.00, "breakers": ("mutant_presence", "mutant_fang", "desperation_gate")},
}

AUTO_REFORGE_POOL = ["Warding", "Menacing", "Lucky", "Warding/Menacing", "Lucky/Menacing"]


def evaluate_v2(
    build: CandidateBuild,
    boss: BossProfile,
    diff_key: str,
    reforge: str,
    equipped_items: List[str] | None = None,
) -> Dict[str, object]:
    """
    v2.0 5-Layer Physics & Survival Scoring Engine:
      Layer 1: Hard Gates (Time limits, Crystal HP, Mutant Desperation)
      Layer 2: Physical Survival, 1-Dmg 20/40-tick i-frame & Immortality Regime
      Layer 3: Realistic Effective DPS & TTK (Mana Sickness, Tin reset, Eridanus,
               Champion of Life 90% DR + DoT bypass, Nullification Curse)
      Layer 4: Skill-Margin (TTD/TTK), Precision Seal 1x1 hitbox, Betsy's Heart
      Layer 5: Auto-Reforge & Leave-One-Out Ablation support
    """
    params = DIFFICULTY_PARAMS[diff_key]
    phys = BOSS_PHYSICS[boss.index]
    is_et = diff_key in ("eternity", "masochist")
    is_maso = diff_key == "masochist"
    k_diff = float(params["def_mult"])
    slots = int(params["slots_prehm"] if boss.stage == "Pre-HM" else params["slots_hm"])

    items_blob = " ".join(equipped_items) if equipped_items is not None else (build.accessories + " " + build.armor + " " + build.weapons)
    items_low = items_blob.lower()

    has_cross = ("cross necklace" in items_low) or ("star veil" in items_low)
    has_precision = is_et and any(k in items_low for k in ("precision seal", "heart of the master", "soul of the master"))
    has_betsy_dash = is_et and any(k in items_low for k in ("betsy's heart", "heart of the master", "soul of the master"))
    has_chalice = is_et and any(k in items_low for k in ("chalice of the moon", "soul of the master"))
    has_abom_wand = is_et and ("abominable wand" in items_low)
    has_bionomic = is_et and any(k in items_low for k in ("bionomic cluster", "magical bulb", "soul of the master"))
    has_tin = ("tin enchantment" in items_low) or ("terra force" in items_low)
    has_eridanus_armor = "eridanus armor" in items_low
    has_hallowed_ench = ("hallowed enchantment" in items_low) or ("force of spirit" in items_low)
    has_charm = "charm of myths" in items_low

    # --- Reforge Stats ---
    r_def, r_dmg, r_crit = reforge_bonuses(reforge, slots)

    # --- Layer 2: Defense, DR, Debuff Masks, i-frame & Sustain ---
    # Standard prepared combat buffs (Ironskin +8, Bast Statue +5, Well Fed +2 = +15 Def; Endurance Potion +10% DR)
    eff_hp = float(build.hp)
    eff_def = float(build.defense + r_def + 15)
    eff_dr = min(DR_CAP, build.dr + 0.10)
    eff_dodge = build.dodge
    m_regen, m_potion, m_lifesteal = 1.0, 1.0, 1.0
    bypass_dot = 0.0

    breakers = set(phys["breakers"]) if is_et else set()  # type: ignore[arg-type]

    if is_et:
        if "disable_dodge" in boss.flags:
            eff_dodge = 0.0
        if "nullification_curse" in boss.flags:
            eff_dodge *= 0.25
        if "defenseless" in breakers:
            eff_def = max(0.0, eff_def - 30.0)
            eff_dr = 0.0
            has_cross = False
        if "oceanic_maul" in breakers:
            eff_def = max(0.0, eff_def - 30.0)
            eff_dr = max(0.0, eff_dr - 0.30)
            eff_hp *= 0.85
        if "curse_of_the_moon" in breakers and not has_chalice:
            eff_def = max(0.0, eff_def - 10.0)
            eff_dr = max(0.0, eff_dr - 0.10)
            bypass_dot += 12.0
        if "neurotoxin" in breakers:
            bypass_dot += 18.0 if has_bionomic else 85.0
        if "moon_bite" in breakers:
            m_lifesteal = 0.0
        if "mutant_nibble" in breakers:
            m_regen, m_potion, m_lifesteal = 0.0, 0.0, 0.0
        if "abominable_presence" in breakers:
            eff_def = max(0.0, eff_def - (0.0 if has_abom_wand else 20.0))
            eff_dr = max(0.0, eff_dr - 0.15)
            eff_dodge = 0.0
            m_lifesteal = 0.0
            m_regen = 0.0 if not has_abom_wand else 0.35
            bypass_dot += 0.0 if has_abom_wand else 20.0
        if "mutant_presence" in breakers:
            mp_ratio = 0.60 if diff_key == "eternity" else 1.00
            eff_def *= (1.0 - 0.50 * mp_ratio)
            eff_dr *= (1.0 - 0.50 * mp_ratio)
            eff_dodge *= (1.0 - mp_ratio)
            m_lifesteal *= (1.0 - mp_ratio)
            m_regen *= (1.0 - 0.85 * mp_ratio)
            has_cross = False
            eff_hp *= (1.0 - 0.15 * mp_ratio)
            bypass_dot += 22.0 * mp_ratio
    else:
        eff_dr = max(0.0, eff_dr - build.eternity_dep * 0.03)

    eff_dr = min(DR_CAP, max(0.0, eff_dr))
    boss_hit = boss.raw_dmg * float(params["dmg_scale"])

    dmg_taken = max(1, math.floor((boss_hit - math.ceil(eff_def * k_diff)) * (1.0 - eff_dr)))
    dmg_taken_max = max(1, math.floor((1.15 * boss_hit - math.ceil(eff_def * k_diff)) * (1.0 - eff_dr)))

    # Terraria 1.4.4 1-Damage i-frame exception!
    if dmg_taken == 1:
        iframe_sec = 0.67 if has_cross else 0.33
    else:
        iframe_sec = 1.33 if has_cross else 0.67

    # Flat combat regen + potion HPS + lifesteal HPS
    flat_regen = 4.5  # Campfire + Heart Lantern + Honey + Regen Potion
    if "valhalla knight" in items_low:
        flat_regen += 4.0
    if "band of regeneration" in items_low or has_charm:
        flat_regen += 1.0
    if "crimson armor" in items_low or "crimson enchantment" in items_low:
        flat_regen += 1.5
    if "palladium" in items_low:
        flat_regen += 2.0
    if "celestial shell" in items_low:
        flat_regen += 1.5

    base_potion_hps = 1.67 if boss.stage == "Pre-HM" else (2.50 if boss.stage == "HM" else 3.33)
    if has_charm:
        base_potion_hps *= 1.333  # 60s -> 45s CD
    if has_hallowed_ench:
        base_potion_hps *= 1.45   # +40-70% HoT
    lifesteal_hps = build.lifesteal_score * 1.15

    net_sustain_hps = round(flat_regen * m_regen + base_potion_hps * m_potion + lifesteal_hps * m_lifesteal, 2)

    # Realistic hit rate (driven by mobility, Precision Seal 1x1 hitbox, Betsy's Heart dash)
    mobility = build.mobility_base
    if not bool(params["eternity_drops"]):
        mobility = max(1.0, mobility - build.eternity_dep * 0.45)
    if is_maso:
        mobility = min(10.0, mobility + build.masochist_edge * 0.5)

    base_hit_rate = max(0.08, 0.46 - 0.032 * mobility)
    if is_maso:
        base_hit_rate *= 1.18
    if has_precision:
        base_hit_rate *= 0.62  # Precision Seal 1x1 hitbox -> -38% hit rate!
    if has_betsy_dash:
        base_hit_rate *= 0.82  # Active i-frame dash
    realistic_hit_rate = min(0.85, max(0.05, base_hit_rate))

    max_contact_dps = (dmg_taken_max / iframe_sec) + bypass_dot
    incoming_dps = round((dmg_taken / iframe_sec) * realistic_hit_rate * (1.0 - eff_dodge) + bypass_dot, 2)

    # Revive EHP
    revive_ehp = 0.0
    if has_abom_wand:
        revive_ehp = 320.0
    elif "force of spirit" in items_low or "soul of terraria" in items_low:
        revive_ehp = 200.0
    elif "spectre enchantment" in items_low:
        revive_ehp = 150.0
    elif build.has_revive or "fossil enchantment" in items_low:
        revive_ehp = 60.0

    hits_to_die = round((eff_hp / dmg_taken) / max(0.50, 1.0 - eff_dodge), 2)
    net_drain = incoming_dps - net_sustain_hps
    ttd_sec = 999.0 if net_drain <= 0.1 else round(min(999.0, (eff_hp + revive_ehp) / net_drain), 1)

    # --- Layer 3: Realistic Effective DPS & TTK ---
    total_d = build.dmg_bonus + r_dmg
    raw_crit = min(1.0, build.crit_chance + (r_crit * 0.25 if build.archetype == "Summon" else r_crit))
    # Tin Enchantment reset-on-hit expectation!
    if has_tin:
        tin_uptime = max(0.30, 1.0 - realistic_hit_rate * 1.45)
        eff_crit = min(1.0, 0.05 + (raw_crit - 0.05) * tin_uptime)
    else:
        eff_crit = raw_crit

    # Enemy defense always 0.50x
    eff_enemy_def = max(0, boss.boss_def - build.armor_pen)
    base_weapon_hit = 38.0 if boss.stage == "Pre-HM" else (85.0 if boss.stage == "HM" else 210.0)
    raw_hit = base_weapon_hit * (1.0 + total_d)
    net_hit = max(1.0, raw_hit - math.ceil(eff_enemy_def * 0.5))
    shred_factor = net_hit / max(1.0, raw_hit - math.ceil(boss.boss_def * 0.5))

    # Multiplicative Graze (resets on hit!)
    graze_cap = build.graze_mult if bool(params["eternity_drops"]) else 1.0
    graze_uptime = max(0.25, 1.0 - realistic_hit_rate * 1.35)
    graze_eff = 1.0 + (graze_cap - 1.0) * graze_uptime

    # Eridanus Armor 4-class cycle uptime
    eridanus_eff = 1.0
    if has_eridanus_armor:
        eridanus_eff = 1.18 if build.classes_covered >= 4 else (0.98 if build.classes_covered >= 2 else 0.82)

    # Class tax: Mage Mana Sickness (-14% avg DPS)
    class_tax = 0.86 if build.archetype == "Magic" else 1.0

    # Boss Offensive Gates
    boss_gate = 1.0
    tactical_note = ""
    if is_et:
        if "nullification_curse" in boss.flags:
            nc_map = {1: 0.25, 2: 0.55, 3: 0.80, 4: 1.00}
            boss_gate *= nc_map.get(min(4, build.classes_covered), 1.0)
            tactical_note = "Full 4-Class Rotation" if build.classes_covered >= 4 else f"Nullification Curse ({int(boss_gate*100)}% uptime)"
        if "minion_dr_shield" in breakers and build.pierce_base < 7.5:
            boss_gate *= 0.82
        if "orb_shield" in breakers and build.pierce_base < 8.5:
            boss_gate *= 0.84
        if "projectile_reflect" in boss.flags and build.reflection_risk:
            boss_gate *= 0.78
            tactical_note = "Hallowed Reflect Risk (-22% Uptime)"
        if "mutant_presence" in breakers:
            tactical_note = "Mutant Presence: Graze + Revive Meta" if (graze_cap >= 1.25 and has_abom_wand) else "Mutant Presence: Def/DR/Lifesteal Cut"

    # Stage base DPS calibrated to realistic Terraria 1.4.4 / Fargo's 2.0 kill times (35-95s)
    stage_base_dps = (28.0 + boss.index * 11.0) if boss.stage == "Pre-HM" else (
        (210.0 + (boss.index - 11) * 65.0) if boss.stage == "HM" else (780.0 + (boss.index - 24) * 145.0)
    )
    offense_quality = (0.45 * build.burst_base + 0.30 * build.homing_base + 0.25 * build.pierce_base) / 8.5
    enemy_dr_factor = (1.0 - float(params["enemy_dr_bonus"])) * (1.0 - (float(phys["dr"]) if is_et else 0.0))

    # Champion of Life (Boss #29) Wiki Correction: ~90% DR, DoT bypasses DR!
    if boss.index == 29 and is_et:
        direct_dps = stage_base_dps * offense_quality * (1.0 + total_d) * (1.0 + eff_crit) * shred_factor * graze_eff * eridanus_eff * class_tax * enemy_dr_factor
        # Non-immune DoT (Force of Earth / Orichalcum / Force of Nature) bypasses 90% DR!
        dot_bypass_dps = stage_base_dps * (0.42 if ("force of earth" in items_low or "force of nature" in items_low or "orichalcum" in items_low) else 0.22)
        if build.dot_reliant:
            # Daybroken / Celled specifically immune!
            dot_bypass_dps *= 0.45
            tactical_note = "90% DR (Daybroken/Celled Bağışık)"
        else:
            tactical_note = "90% DR + Genel DoT Delici"
        effective_dps = direct_dps + dot_bypass_dps
    else:
        effective_dps = stage_base_dps * offense_quality * (1.0 + total_d) * (1.0 + eff_crit) * shred_factor * graze_eff * eridanus_eff * class_tax * boss_gate * enemy_dr_factor

    hp_scale = 0.70 if diff_key == "normal_expert" else (1.00 if diff_key == "eternity" else 1.35)
    boss_hp_eff = float(phys["hp"]) * hp_scale
    ttk_sec = round(boss_hp_eff / max(1.0, effective_dps), 1)

    # --- Layer 1: Hard Gates ---
    time_limit = float(phys["limit"]) if phys["limit"] is not None else None
    hard_fail = False
    hard_fail_reason = ""
    if time_limit is not None and ttk_sec >= time_limit:
        hard_fail = True
        hard_fail_reason = f"Süre/Amaç Aşımı ({ttk_sec:.0f}s >= {time_limit:.0f}s — {phys['limit_lbl']})"
    elif is_et and "desperation_gate" in breakers and ttd_sec < 26.0 and not has_abom_wand:
        hard_fail = True
        hard_fail_reason = "Mutant Desperation 1-HP Fazı Hayatta Kalma Yetersiz"

    # --- Layer 2.3: Immortality / Facetank Regime Override ---
    facetank_breakers_active = any(
        b in breakers for b in ("defenseless", "oceanic_maul", "neurotoxin", "mutant_nibble", "abominable_presence", "abominable_fang", "mutant_presence", "mutant_fang", "crystal_gate", "desperation_gate")
    )
    is_immortal = (
        (dmg_taken_max <= 2)
        and (net_sustain_hps >= max_contact_dps)
        and (not facetank_breakers_active)
        and (not hard_fail)
        and (time_limit is None or ttk_sec <= 0.70 * time_limit)
    )

    # --- Layer 4: Tactical Axes + Survival Margin Combined Score ---
    benchmark = 6.5 if boss.stage == "Pre-HM" else (6.0 if boss.stage == "HM" else 5.0)
    ehp_axis = 10.0 if is_immortal else min(10.0, max(1.5, 10.0 * (hits_to_die / (hits_to_die + benchmark * 0.55)) * 1.18))

    stage_base_mult = 1.35 if boss.stage == "Pre-HM" else (2.15 if boss.stage == "HM" else 3.20)
    dps_ratio = ((1.0 + total_d) * (1.0 + eff_crit) * shred_factor * graze_eff * eridanus_eff * class_tax * (1.0 - float(params["enemy_dr_bonus"]))) / stage_base_mult
    dps_delta = max(-0.8, min(1.0, (dps_ratio - 1.0) * 1.4))

    burst = min(10.0, max(1.0, (build.burst_base + dps_delta) * (boss_gate ** 0.4)))
    pierce = min(10.0, max(1.0, build.pierce_base + dps_delta * 0.5))
    homing = min(10.0, max(1.0, (build.homing_base + dps_delta * 0.4) * (boss_gate ** 0.3)))
    sustain = 10.0 if is_immortal else build.sustain_base
    debuff = build.debuff_base
    synergy = build.synergy_base

    if not bool(params["eternity_drops"]):
        sustain = max(1.0, sustain - build.eternity_dep * 0.35)
        debuff = max(1.0, debuff - build.eternity_dep * 0.40)
        synergy = max(1.0, synergy - build.eternity_dep * 0.50)
    if is_et and "mutant_presence" in breakers:
        mp_ratio = 0.60 if diff_key == "eternity" else 1.00
        sustain = max(1.5, sustain - build.lifesteal_score * mp_ratio + (2.2 if has_abom_wand else 0.0))
        synergy = max(2.0, synergy - (1.8 * mp_ratio if graze_cap < 1.25 else 0.3 * mp_ratio))
    if is_maso:
        sustain = min(10.0, sustain + build.masochist_edge * 0.4)
        synergy = min(10.0, synergy + build.masochist_edge * 0.3)

    w = dict(boss.weights)
    if is_maso:
        w["mobility"] = min(10, w["mobility"] + int(params["mobility_w_bonus"]))
        w["sustain"] = min(10, w["sustain"] + int(params["sustain_w_bonus"]))
    w["synergy"] = 4 if (is_et and "mutant_presence" in breakers) else 6

    axis_scores = {
        "burst": round(burst, 2),
        "pierce": round(pierce, 2),
        "homing": round(homing, 2),
        "mobility": round(mobility, 2),
        "def_dr": round(ehp_axis, 2),
        "sustain": round(min(10.0, sustain), 2),
        "debuff": round(debuff, 2),
        "synergy": round(synergy, 2),
    }

    tactical_100 = 100.0 * sum(w[k] * axis_scores[k] for k in w) / sum(w[k] * 10.0 for k in w)

    target_ttk = float(phys["target_ttk"])
    survival_margin = ttd_sec / max(1.0, ttk_sec)
    p_win = 1.0 / (1.0 + math.exp(-1.9 * (min(6.0, survival_margin) - 0.90)))
    s_ttk = min(1.0, (target_ttk / max(10.0, ttk_sec)) ** 0.40)
    s_skill = min(1.0, 0.42 * min(1.0, hits_to_die / 6.0) + 0.33 * (mobility / 10.0) + 0.25 * (1.0 if revive_ehp > 0 else 0.55))
    physics_100 = 100.0 * (0.50 * p_win + 0.30 * s_ttk + 0.20 * s_skill)

    # Time-limit proximity warning penalty (>85% of time limit)
    if time_limit is not None and not hard_fail and ttk_sec > 0.85 * time_limit:
        physics_100 *= 0.82

    if is_immortal:
        regime = "immortal"
        ttk_eff = min(1.0, target_ttk / max(15.0, ttk_sec))
        total_score = round(min(99.5, 92.0 + 7.5 * ttk_eff), 1)
        tactical_note = f"Ölümsüz Facetank ({dmg_taken_max} max dmg, +{net_sustain_hps:.1f} HP/s >= {max_contact_dps:.1f} DPS)"
    elif hard_fail:
        regime = "hard_fail"
        total_score = round(min(35.0, 0.45 * tactical_100), 1)
        tactical_note = f"HARD FAIL: {hard_fail_reason}"
    else:
        regime = "normal"
        total_score = round(0.55 * physics_100 + 0.45 * tactical_100, 1)

    return {
        "build": build.name,
        "archetype": build.archetype,
        "score": total_score,
        "regime": regime,
        "is_immortal": is_immortal,
        "hard_fail": hard_fail,
        "hard_fail_reason": hard_fail_reason,
        "reforge": reforge,
        "hits_to_die": hits_to_die,
        "dmg_taken": dmg_taken,
        "dmg_taken_max": dmg_taken_max,
        "iframe_sec": iframe_sec,
        "net_sustain_hps": net_sustain_hps,
        "incoming_dps": incoming_dps,
        "ttk_sec": ttk_sec,
        "ttd_sec": ttd_sec,
        "time_limit_sec": time_limit,
        "axes": axis_scores,
        "note": tactical_note,
    }


def score_build(
    build: CandidateBuild,
    boss: BossProfile,
    diff_key: str,
    equipped_items: List[str] | None = None,
) -> Dict[str, object]:
    """
    Layer 5 Auto-Reforge Grid Search: tests all 5 reforge strategies and returns
    the optimal v2.0 physics evaluation + reforgeDelta.
    """
    pool = ["Warding", "Menacing", "Warding/Menacing"] if build.archetype == "Summon" else AUTO_REFORGE_POOL
    best: Dict[str, object] | None = None
    worst_score = 100.0

    for rf in pool:
        res = evaluate_v2(build, boss, diff_key, rf, equipped_items=equipped_items)
        sc = float(res["score"])
        if sc < worst_score:
            worst_score = sc
        if best is None or sc > float(best["score"]):
            best = res

    assert best is not None
    best["reforge_delta"] = round(float(best["score"]) - worst_score, 1)
    return best


# ---------------------------------------------------------------------------
# 4. All 35 Verified Bosses & Strict Progression-Gated Candidate Builds
# ---------------------------------------------------------------------------

BOSSES: List[BossProfile] = [
    # --- PRE-HARDMODE (11) ---
    BossProfile(1, "Trojan Squirrel", "Pre-HM", "Pre-HM 1", 34, 6,
                {"burst": 5, "pierce": 9, "homing": 4, "mobility": 5, "def_dr": 6, "sustain": 4, "debuff": 2}),
    BossProfile(2, "King Slime", "Pre-HM", "Pre-HM 2", 42, 10,
                {"burst": 5, "pierce": 6, "homing": 5, "mobility": 8, "def_dr": 6, "sustain": 5, "debuff": 6}),
    BossProfile(3, "Eye of Cthulhu", "Pre-HM", "Pre-HM 3", 48, 12,
                {"burst": 6, "pierce": 5, "homing": 7, "mobility": 9, "def_dr": 5, "sustain": 5, "debuff": 5}),
    BossProfile(4, "Cursed Coffin", "Pre-HM", "Pre-HM 4", 54, 14,
                {"burst": 6, "pierce": 5, "homing": 7, "mobility": 8, "def_dr": 6, "sustain": 6, "debuff": 6}),
    BossProfile(5, "Eater of Worlds", "Pre-HM", "Pre-HM 5a", 56, 8,
                {"burst": 5, "pierce": 10, "homing": 5, "mobility": 6, "def_dr": 7, "sustain": 6, "debuff": 7}),
    BossProfile(6, "Brain of Cthulhu", "Pre-HM", "Pre-HM 5b", 58, 14,
                {"burst": 6, "pierce": 9, "homing": 7, "mobility": 7, "def_dr": 6, "sustain": 5, "debuff": 8}),
    BossProfile(7, "Queen Bee", "Pre-HM", "Pre-HM 6", 62, 16,
                {"burst": 7, "pierce": 5, "homing": 7, "mobility": 8, "def_dr": 6, "sustain": 6, "debuff": 8}),
    BossProfile(8, "Skeletron", "Pre-HM", "Pre-HM 7", 68, 18,
                {"burst": 6, "pierce": 7, "homing": 7, "mobility": 8, "def_dr": 6, "sustain": 6, "debuff": 6}),
    BossProfile(9, "Deerclops", "Pre-HM", "Pre-HM 8", 72, 18,
                {"burst": 7, "pierce": 4, "homing": 6, "mobility": 8, "def_dr": 6, "sustain": 5, "debuff": 6}),
    BossProfile(10, "Deviantt (2.0)", "Pre-HM", "Pre-HM 9", 78, 16,
                {"burst": 7, "pierce": 4, "homing": 9, "mobility": 10, "def_dr": 5, "sustain": 7, "debuff": 7}),
    BossProfile(11, "Wall of Flesh", "Pre-HM", "Pre-HM 10", 85, 18,
                {"burst": 9, "pierce": 8, "homing": 6, "mobility": 8, "def_dr": 5, "sustain": 6, "debuff": 6}),

    # --- HARDMODE (13) ---
    BossProfile(12, "Queen Slime", "HM", "HM 1", 105, 26,
                {"burst": 6, "pierce": 7, "homing": 7, "mobility": 8, "def_dr": 6, "sustain": 6, "debuff": 6}),
    BossProfile(13, "Banished Baron", "HM", "HM 2", 118, 28,
                {"burst": 7, "pierce": 5, "homing": 8, "mobility": 9, "def_dr": 4, "sustain": 6, "debuff": 8},
                flags=("oceanic_maul",)),
    BossProfile(14, "The Destroyer", "HM", "HM 3a", 125, 30,
                {"burst": 6, "pierce": 10, "homing": 5, "mobility": 7, "def_dr": 7, "sustain": 6, "debuff": 7}),
    BossProfile(15, "Skeletron Prime", "HM", "HM 3b", 132, 32,
                {"burst": 7, "pierce": 8, "homing": 7, "mobility": 8, "def_dr": 6, "sustain": 6, "debuff": 7},
                flags=("disable_dodge",)),
    BossProfile(16, "The Twins", "HM", "HM 3c", 136, 30,
                {"burst": 8, "pierce": 5, "homing": 9, "mobility": 9, "def_dr": 6, "sustain": 7, "debuff": 8}),
    BossProfile(17, "Lifelight", "HM", "HM 4", 142, 34,
                {"burst": 7, "pierce": 5, "homing": 9, "mobility": 9, "def_dr": 6, "sustain": 7, "debuff": 7}),
    BossProfile(18, "Plantera", "HM", "HM 5", 150, 36,
                {"burst": 7, "pierce": 7, "homing": 8, "mobility": 8, "def_dr": 7, "sustain": 7, "debuff": 9},
                flags=("neurotoxin",)),
    BossProfile(19, "Golem", "HM", "HM 6", 158, 40,
                {"burst": 7, "pierce": 8, "homing": 6, "mobility": 7, "def_dr": 7, "sustain": 6, "debuff": 6}),
    BossProfile(20, "Betsy", "HM", "HM 7", 168, 38,
                {"burst": 8, "pierce": 5, "homing": 8, "mobility": 9, "def_dr": 6, "sustain": 6, "debuff": 7}),
    BossProfile(21, "Duke Fishron", "HM", "HM 8", 180, 50,
                {"burst": 8, "pierce": 4, "homing": 9, "mobility": 10, "def_dr": 6, "sustain": 7, "debuff": 8}),
    BossProfile(22, "Empress of Light", "HM", "HM 9", 185, 50,
                {"burst": 8, "pierce": 3, "homing": 9, "mobility": 10, "def_dr": 5, "sustain": 7, "debuff": 6}),
    BossProfile(23, "Lunatic Cultist", "HM", "HM 10", 178, 42,
                {"burst": 8, "pierce": 5, "homing": 9, "mobility": 8, "def_dr": 6, "sustain": 6, "debuff": 7}),
    BossProfile(24, "Moon Lord", "HM", "HM 11", 210, 50,
                {"burst": 8, "pierce": 5, "homing": 9, "mobility": 9, "def_dr": 7, "sustain": 8, "debuff": 10},
                flags=("nullification_curse",)),

    # --- POST-MOON LORD (11) ---
    BossProfile(25, "Champion of Timber", "Post-ML", "Post-ML 1", 230, 55,
                {"burst": 7, "pierce": 6, "homing": 8, "mobility": 7, "def_dr": 6, "sustain": 7, "debuff": 5}),
    BossProfile(26, "Champion of Terra", "Post-ML", "Post-ML 2", 240, 60,
                {"burst": 8, "pierce": 4, "homing": 9, "mobility": 8, "def_dr": 6, "sustain": 7, "debuff": 6}),
    BossProfile(27, "Champion of Earth", "Post-ML", "Post-ML 3", 245, 65,
                {"burst": 7, "pierce": 8, "homing": 8, "mobility": 8, "def_dr": 7, "sustain": 7, "debuff": 6}),
    BossProfile(28, "Champion of Nature", "Post-ML", "Post-ML 4", 250, 60,
                {"burst": 7, "pierce": 9, "homing": 7, "mobility": 8, "def_dr": 6, "sustain": 7, "debuff": 7}),
    BossProfile(29, "Champion of Life", "Post-ML", "Post-ML 5", 260, 55,
                {"burst": 10, "pierce": 5, "homing": 8, "mobility": 9, "def_dr": 6, "sustain": 7, "debuff": 6},
                flags=("dot_resist",)),
    BossProfile(30, "Champion of Shadow (Death)", "Post-ML", "Post-ML 6", 265, 60,
                {"burst": 7, "pierce": 9, "homing": 7, "mobility": 9, "def_dr": 6, "sustain": 7, "debuff": 7}),
    BossProfile(31, "Champion of Spirit", "Post-ML", "Post-ML 7", 270, 60,
                {"burst": 7, "pierce": 8, "homing": 5, "mobility": 8, "def_dr": 6, "sustain": 7, "debuff": 6},
                flags=("projectile_reflect",)),
    BossProfile(32, "Champion of Will", "Post-ML", "Post-ML 8", 285, 65,
                {"burst": 8, "pierce": 4, "homing": 9, "mobility": 10, "def_dr": 6, "sustain": 7, "debuff": 6}),
    BossProfile(33, "Eridanus, Champion of Cosmos", "Post-ML", "Post-ML 9", 310, 70,
                {"burst": 9, "pierce": 4, "homing": 9, "mobility": 10, "def_dr": 6, "sustain": 8, "debuff": 7}),
    BossProfile(34, "Abominationn", "Post-ML", "Post-ML 10", 340, 75,
                {"burst": 9, "pierce": 4, "homing": 9, "mobility": 10, "def_dr": 6, "sustain": 9, "debuff": 8},
                flags=("abominable_presence", "disable_dodge")),
    BossProfile(35, "Mutant", "Post-ML", "Post-ML 11", 390, 80,
                {"burst": 10, "pierce": 3, "homing": 10, "mobility": 10, "def_dr": 3, "sustain": 9, "debuff": 9},
                flags=("mutant_presence", "disable_dodge")),
]


# Candidate builds per boss (3 competing builds each; strictly gated!)
CANDIDATES: Dict[int, List[CandidateBuild]] = {
    # 1. Trojan Squirrel (Pre-Boss)
    1: [
        CandidateBuild(
            "Piercing Jester Ranger", "Ranged",
            "`Platinum/Gold Bow` + `Jester's Arrow`, `Boomstick`",
            "`Platinum Armor`",
            "`Hermes Boots`, `Cloud in a Bottle`, `Jungle Enchantment`, `Boreal Wood Enchantment`, `Cactus Enchantment`",
            "Menacing", "Warding", "Warding",
            300, 20, 0.0, 0.0, 0.15, 0.14, 0, 1.0, False, 1.0,
            7.8, 9.6, 5.5, 7.8, 7.6, 5.0, 8.2, masochist_edge=0.5,
        ),
        CandidateBuild(
            "Snapthorn + Flinx Summon/Whip", "Summon",
            "`Snapthorn` + `Flinx Staff`",
            "`Platinum Armor`",
            "`Hermes Boots`, `Cloud in a Bottle`, `Jungle Enchantment`, `Cactus Enchantment`, `Silver Enchantment`",
            "Menacing", "Warding", "Warding",
            300, 20, 0.0, 0.0, 0.12, 0.04, 0, 1.0, False, 1.0,
            6.8, 8.5, 8.2, 7.6, 7.4, 5.0, 7.8,
        ),
        CandidateBuild(
            "Tungsten Tank Melee", "Melee",
            "`Platinum Broadsword` / `Mace` / `Blade of Grass`",
            "`Platinum Armor`",
            "`Hermes Boots`, `Jungle Enchantment`, `Tungsten Enchantment`, `Cactus Enchantment`, `Pumpkin Enchantment`",
            "Warding", "Warding", "Warding",
            300, 22, 0.0, 0.0, 0.10, 0.08, 12, 1.0, False, 1.5,
            6.5, 8.0, 4.0, 7.0, 6.8, 5.0, 7.4,
        ),
    ],
    # 2. King Slime (Post-Trojan Squirrel)
    2: [
        CandidateBuild(
            "Jungle-Dash Kite Ranger", "Ranged",
            "`Boomstick` / `Minishark` + `Platinum Bow` (`Frostburn/Jester's Arrow`)",
            "`Platinum Armor`",
            "`Hermes/Spectre Boots`, `Cloud in a Bottle`, `Jungle Enchantment`, `Boreal Wood Enchantment`, `Cactus Enchantment`",
            "Menacing", "Warding", "Warding",
            360, 20, 0.0, 0.0, 0.18, 0.15, 0, 1.0, False, 1.0,
            7.8, 8.2, 6.2, 8.8, 7.8, 6.8, 8.4, masochist_edge=0.6,
        ),
        CandidateBuild(
            "Snapthorn + Cactus AoE Summoner", "Summon",
            "`Snapthorn` + `Flinx Staff`",
            "`Gladiator Armor`",
            "`Spectre Boots`, `Jungle Enchantment`, `Cactus Enchantment`, `Silver Enchantment`, `Gladiator Enchantment`",
            "Menacing", "Warding", "Warding",
            360, 18, 0.0, 0.0, 0.15, 0.05, 0, 1.0, False, 1.0,
            7.0, 8.4, 8.0, 8.4, 7.5, 6.5, 8.0,
        ),
        CandidateBuild(
            "Silver Parry Melee Tank", "Melee",
            "`Blade of Grass` / `Starfury` / `Ice Blade`",
            "`Platinum Armor`",
            "`Spectre Boots`, `Jungle Enchantment`, `Silver Enchantment`, `Tungsten Enchantment`, `Pumpkin Enchantment`",
            "Warding", "Warding", "Warding",
            360, 22, 0.0, 0.0, 0.12, 0.10, 12, 1.0, False, 1.2,
            7.4, 7.8, 4.8, 7.6, 7.6, 6.2, 8.0,
        ),
    ],
    # 3. Eye of Cthulhu (Post-King Slime)
    3: [
        CandidateBuild(
            "Slimy Fast-Fall + Ninja Ranger", "Ranged",
            "`Boomstick` / `Minishark` + `Tendon/Demon Bow` (`Frostburn Arrow`)",
            "`Platinum Armor`",
            "`Spectre Boots`, `Slimy Shield`, `Jungle Enchantment`, `Ninja Enchantment`, `Cactus Enchantment`",
            "Lucky", "Warding", "Warding",
            400, 22, 0.0, 0.0, 0.18, 0.24, 0, 1.0, False, 1.0,
            8.2, 7.2, 7.4, 9.2, 8.0, 7.4, 8.8, eternity_dep=0.7, masochist_edge=0.7,
        ),
        CandidateBuild(
            "Snapthorn + Flinx + Cactus Hibrit", "Multiclass",
            "`Snapthorn` + `Flinx Staff` + `Boomstick`",
            "`Platinum Armor`",
            "`Spectre Boots`, `Slimy Shield`, `Jungle Enchantment`, `Cactus Enchantment`, `Silver Enchantment`",
            "Menacing", "Warding", "Warding",
            400, 23, 0.0, 0.0, 0.14, 0.08, 0, 1.0, False, 1.0,
            7.6, 8.2, 8.4, 8.8, 7.9, 7.0, 8.4, classes_covered=2, eternity_dep=0.6,
        ),
        CandidateBuild(
            "Jungle Mage (`Diamond Staff` / `Vilethorn`)", "Magic",
            "`Diamond Staff` / `Thunder Zapper` + `Vilethorn`",
            "`Jungle Armor`",
            "`Spectre Boots`, `Slimy Shield`, `Jungle Enchantment`, `Copper Enchantment`, `Silver Enchantment`",
            "Menacing", "Warding", "Warding",
            400, 19, 0.0, 0.0, 0.16, 0.18, 0, 1.0, False, 1.0,
            7.4, 7.8, 6.4, 8.6, 7.5, 6.8, 7.8, eternity_dep=0.5,
        ),
    ],
    # 4. Cursed Coffin (Post-EoC, Pre-Evil)
    4: [
        CandidateBuild(
            "Shield Dash + Snapthorn/Boomstick Hibrit", "Multiclass",
            "`Boomstick` + `Snapthorn` + `Flinx Staff`",
            "`Platinum Armor`",
            "`Shield of Cthulhu`, `Spectre Boots`, `Slimy Shield`, `Silver Enchantment`, `Gladiator Enchantment`",
            "Menacing", "Warding", "Warding",
            400, 25, 0.0, 0.0, 0.18, 0.12, 0, 1.0, False, 1.2,
            8.0, 7.5, 8.3, 9.0, 8.2, 7.5, 8.8, classes_covered=2, eternity_dep=0.5, masochist_edge=0.7,
        ),
        CandidateBuild(
            "Leash of Cthulhu + Silver Parry Melee", "Melee",
            "`Leash of Cthulhu` + `Blade of Grass`",
            "`Platinum Armor`",
            "`Shield of Cthulhu`, `Spectre Boots`, `Silver Enchantment`, `Tungsten Enchantment`, `Gladiator Enchantment`",
            "Warding", "Warding", "Warding",
            400, 26, 0.0, 0.0, 0.16, 0.12, 12, 1.0, False, 1.2,
            7.9, 7.4, 6.8, 8.5, 8.1, 7.0, 8.3,
        ),
        CandidateBuild(
            "Water/Gem Ricochet Mage", "Magic",
            "`Space Gun` / `Diamond Staff` + `Vilethorn`",
            "`Jungle Armor`",
            "`Shield of Cthulhu`, `Spectre Boots`, `Agitating Lens`, `Copper Enchantment`, `Silver Enchantment`",
            "Menacing", "Warding", "Warding",
            400, 20, 0.0, 0.0, 0.20, 0.18, 0, 1.0, False, 1.0,
            7.6, 7.6, 7.0, 8.4, 7.4, 7.2, 8.0, eternity_dep=0.6,
        ),
    ],
    # 5. Eater of Worlds (Post-Cursed Coffin)
    5: [
        CandidateBuild(
            "Demon Scythe + Jester Piercing Hibrit", "Multiclass",
            "`Demon Scythe` + `Demon/Tendon Bow` (`Jester's Arrow`) + `Vilethorn`",
            "`Jungle Armor`",
            "`Shield of Cthulhu`, `Spectre Boots`, `Slimy Shield`, `Cactus Enchantment`, `Silver Enchantment`",
            "Menacing", "Warding", "Warding",
            400, 22, 0.0, 0.0, 0.20, 0.18, 0, 1.0, False, 1.2,
            8.0, 9.9, 6.4, 8.5, 8.2, 7.4, 8.9, classes_covered=2, masochist_edge=0.6,
        ),
        CandidateBuild(
            "Ball O' Hurt + Blade of Grass Flail Tank", "Melee",
            "`Leash of Cthulhu` / `Ball O' Hurt` + `Blade of Grass`",
            "`Platinum Armor`",
            "`Shield of Cthulhu`, `Spectre Boots`, `Tungsten Enchantment`, `Cactus Enchantment`, `Silver Enchantment`",
            "Warding", "Warding", "Warding",
            400, 26, 0.0, 0.0, 0.14, 0.10, 12, 1.0, False, 1.4,
            7.2, 9.2, 5.2, 8.0, 8.2, 7.2, 8.2,
        ),
        CandidateBuild(
            "Vilethorn + Copper Piercing Mage", "Magic",
            "`Demon Scythe` + `Vilethorn`",
            "`Jungle Armor`",
            "`Shield of Cthulhu`, `Spectre Boots`, `Slimy Shield`, `Copper Enchantment`, `Pumpkin Enchantment`",
            "Menacing", "Warding", "Warding",
            400, 21, 0.0, 0.0, 0.18, 0.18, 0, 1.0, False, 1.2,
            8.0, 9.4, 6.0, 8.2, 7.6, 7.0, 8.2,
        ),
    ],
    # 6. Brain of Cthulhu (Post-Cursed Coffin)
    6: [
        CandidateBuild(
            "Demon Scythe + Jester AoE Hibrit", "Multiclass",
            "`Demon Scythe` + `Tendon Bow` (`Jester's Arrow`) + `Snapthorn`",
            "`Jungle Armor`",
            "`Shield of Cthulhu`, `Spectre Boots`, `Slimy Shield`, `Cactus Enchantment`, `Silver Enchantment`",
            "Menacing", "Warding", "Warding",
            400, 22, 0.0, 0.0, 0.18, 0.18, 0, 1.0, False, 1.2,
            8.3, 9.6, 8.0, 8.6, 8.0, 7.8, 8.9, classes_covered=3, masochist_edge=0.6,
        ),
        CandidateBuild(
            "Snapthorn + Vampire Frog Summoner", "Summon",
            "`Snapthorn` + `Vampire Frog Staff`",
            "`Platinum Armor`",
            "`Shield of Cthulhu`, `Spectre Boots`, `Slimy Shield`, `Cactus Enchantment`, `Gladiator Enchantment`",
            "Menacing", "Warding", "Warding",
            400, 22, 0.0, 0.0, 0.16, 0.05, 0, 1.0, False, 1.2,
            7.4, 8.8, 8.8, 8.5, 7.8, 7.6, 8.4,
        ),
        CandidateBuild(
            "Rotted Fork + Leash Knockback Melee", "Melee",
            "`The Rotted Fork` + `Leash of Cthulhu`",
            "`Platinum Armor`",
            "`Shield of Cthulhu`, `Spectre Boots`, `Tungsten Enchantment`, `Silver Enchantment`, `Gladiator Enchantment`",
            "Warding", "Warding", "Warding",
            400, 26, 0.0, 0.0, 0.14, 0.10, 12, 1.0, False, 1.2,
            7.6, 8.8, 6.2, 8.2, 8.0, 7.2, 8.0,
        ),
    ],
    # 7. Queen Bee (Post-Evil Boss — Fossil Enchantment legally unlocked via 65% Pickaxe!)
    7: [
        CandidateBuild(
            "Crimson + Star Cannon / Boomstick Hibrit", "Multiclass",
            "`Star Cannon` + `Boomstick` + `Imp Staff` / `Snapthorn`",
            "`Crimson Armor`",
            "`Shield of Cthulhu`, `Lightning/Frostspark Boots`, `Worm Scarf`, `Bezoar`, `Fossil Enchantment`",
            "Menacing", "Warding", "Warding",
            400, 25, 0.17, 0.0, 0.24, 0.14, 5, 1.0, True, 1.8,
            8.8, 7.8, 8.2, 8.8, 8.6, 9.0, 9.0, classes_covered=2, masochist_edge=0.7,
        ),
        CandidateBuild(
            "Obsidian Whip-Stack Summoner", "Summon",
            "`Snapthorn` + `Imp Staff` / `Vampire Frog Staff`",
            "`Obsidian Armor`",
            "`Shield of Cthulhu`, `Lightning Boots`, `Slimy Shield`, `Bezoar`, `Fossil Enchantment`",
            "Menacing", "Warding", "Warding",
            400, 19, 0.0, 0.0, 0.31, 0.05, 0, 1.0, True, 1.2,
            8.4, 7.6, 8.8, 8.7, 7.8, 8.8, 8.6,
        ),
        CandidateBuild(
            "Volcano + Molten Aura Tank Melee", "Melee",
            "`Volcano` + `Leash of Cthulhu`",
            "`Molten Armor`",
            "`Shield of Cthulhu`, `Lightning Boots`, `Worm Scarf`, `Molten Enchantment`, `Bezoar`",
            "Warding", "Warding", "Warding",
            400, 30, 0.17, 0.0, 0.28, 0.14, 12, 1.0, False, 1.5,
            8.2, 8.0, 5.8, 8.0, 7.6, 8.5, 8.2,
        ),
    ],
    # 8. Skeletron (Post-Queen Bee — Hive Pack + Bee Enchantment multiplier!)
    8: [
        CandidateBuild(
            "Hive Pack + Bee Enchant / Bee's Knees Ranger", "Ranged",
            "`The Bee's Knees` + `Beenades` + `Star Cannon`",
            "`Crimson Armor` (veya `Fossil Armor`)",
            "`Shield of Cthulhu`, `Terraspark Boots`, `Hive Pack`, `Bee Enchantment`, `Worm Scarf`, `Fossil Enchantment`",
            "Menacing", "Warding", "Warding",
            400, 25, 0.17, 0.0, 0.28, 0.18, 10, 1.0, True, 1.8,
            8.9, 8.8, 9.2, 9.0, 8.6, 8.4, 9.4, eternity_dep=0.6, masochist_edge=0.7,
        ),
        CandidateBuild(
            "Obsidian Whip + Hornet/Imp Summoner", "Summon",
            "`Snapthorn` + `Imp Staff` / `Hornet Staff`",
            "`Obsidian Armor`",
            "`Shield of Cthulhu`, `Terraspark Boots`, `The Queen's Stinger`, `Bee Enchantment`, `Fossil Enchantment`",
            "Menacing", "Warding", "Warding",
            400, 20, 0.0, 0.0, 0.32, 0.05, 10, 1.0, True, 1.2,
            8.0, 7.8, 9.0, 8.8, 8.0, 8.0, 8.6, eternity_dep=0.6,
        ),
        CandidateBuild(
            "Molten Aura + Volcano / Starfury Melee", "Melee",
            "`Volcano` + `Amazon` / `Leash of Cthulhu`",
            "`Molten Armor`",
            "`Shield of Cthulhu`, `Terraspark Boots`, `Worm Scarf`, `Molten Enchantment`, `Fossil Enchantment`",
            "Warding", "Warding", "Warding",
            400, 30, 0.17, 0.0, 0.28, 0.14, 12, 1.0, True, 1.4,
            8.0, 8.0, 6.2, 8.2, 8.2, 7.6, 8.3,
        ),
    ],
    # 9. Deerclops (Post-Skeletron)
    9: [
        CandidateBuild(
            "Necro + Hellwing/Star Cannon Ranger", "Ranged",
            "`Star Cannon` + `Hellwing Bow` + `The Bee's Knees`",
            "`Necro Armor`",
            "`Shield of Cthulhu`, `Terraspark Boots`, `Necromantic Brew`, `Worm Scarf`, `Fossil Enchantment`",
            "Lucky", "Warding", "Warding",
            400, 24, 0.17, 0.0, 0.28, 0.22, 10, 1.0, True, 1.4,
            9.0, 8.0, 8.2, 9.1, 8.3, 8.0, 9.0, eternity_dep=0.7, masochist_edge=0.7,
        ),
        CandidateBuild(
            "Night's Edge + Molten Aura Tank Melee", "Melee",
            "`Night's Edge` (1.4.4 Rework)",
            "`Molten Armor`",
            "`Shield of Cthulhu`, `Terraspark Boots`, `Necromantic Brew`, `Molten Enchantment`, `Worm Scarf`",
            "Warding", "Warding", "Warding",
            400, 31, 0.17, 0.0, 0.32, 0.16, 12, 1.0, False, 1.5,
            8.9, 8.8, 6.2, 8.5, 7.8, 7.8, 8.7, eternity_dep=0.6,
        ),
        CandidateBuild(
            "Spinal Tap + Obsidian Summoner", "Summon",
            "`Spinal Tap` + `Snapthorn` + `Imp Staff`",
            "`Obsidian Armor`",
            "`Shield of Cthulhu`, `Terraspark Boots`, `Necromantic Brew`, `Necro Enchantment`, `Fossil Enchantment`",
            "Menacing", "Warding", "Warding",
            400, 21, 0.0, 0.0, 0.34, 0.06, 0, 1.0, True, 1.2,
            8.2, 7.8, 8.6, 8.8, 8.0, 7.8, 8.5, eternity_dep=0.5,
        ),
    ],
    # 10. Deviantt 2.0 (Post-Deerclops, Pre-WoF — Deer Sinew / Shield Dash!)
    10: [
        CandidateBuild(
            "Shield Dash + Bee's Knees / Star Cannon Homing Ranger", "Ranged",
            "`The Bee's Knees` + `Star Cannon` + `Phoenix Blaster` (`Meteor Shot`)",
            "`Necro Armor` (veya `Molten Armor` Maso)",
            "`Shield of Cthulhu`, `Terraspark Boots`, `Necromantic Brew`, `Bee Enchantment`, `Worm Scarf`, `Fossil Enchantment`",
            "Lucky", "Warding", "Warding",
            400, 26, 0.17, 0.0, 0.28, 0.22, 10, 1.0, True, 1.6,
            8.7, 7.4, 9.2, 9.5, 8.6, 8.4, 9.3, eternity_dep=1.0, masochist_edge=0.8,
        ),
        CandidateBuild(
            "Spinal Tap + Imp/Hornet + Deer Sinew Summoner", "Summon",
            "`Spinal Tap` + `Imp Staff` + `Bee's Knees` (hibrit)",
            "`Obsidian Armor`",
            "`Terraspark Boots`, `Necromantic Brew`, `Bee Enchantment`, `Crimson Enchantment`, `Fossil Enchantment` (+ `Deer Sinew`)",
            "Menacing", "Warding", "Warding",
            400, 22, 0.0, 0.0, 0.34, 0.06, 0, 1.0, True, 1.8,
            8.2, 7.2, 9.4, 9.3, 8.4, 8.0, 8.9, classes_covered=2, eternity_dep=0.9,
        ),
        CandidateBuild(
            "Night's Edge + Silver Parry Tank", "Melee",
            "`Night's Edge` + `Sunfury`",
            "`Molten Armor`",
            "`Terraspark Boots`, `Necromantic Brew`, `Silver Enchantment`, `Worm Scarf`, `Fossil Enchantment` (+ `Deer Sinew`)",
            "Warding", "Warding", "Warding",
            400, 32, 0.17, 0.0, 0.28, 0.14, 12, 1.0, True, 1.6,
            8.4, 8.0, 6.2, 8.6, 8.4, 7.8, 8.5, eternity_dep=0.7,
        ),
    ],
    # 11. Wall of Flesh (Post-Deviantt — Nekomi, Sparkling Adoration, SDF, Zephyr Boots UNLOCKED!)
    11: [
        CandidateBuild(
            "Nekomi Graze + Hellwing/Star Cannon Multiclass", "Multiclass",
            "`Hellwing Bow` + `Star Cannon` + `Night's Edge` + `Imp Staff`",
            "`Nekomi Armor`",
            "`Zephyr Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Worm Scarf`, `Fossil Enchantment` (+ `Deer Sinew`)",
            "Menacing", "Warding", "Warding",
            400, 28, 0.22, 0.0, 0.30, 0.22, 10, 1.25, True, 2.0,
            9.4, 9.4, 8.4, 9.5, 9.0, 8.8, 9.6, classes_covered=3, eternity_dep=1.4, masochist_edge=0.9,
        ),
        CandidateBuild(
            "Necro + Beenades/Hellwing Pure Ranger", "Ranged",
            "`Hellwing Bow` + `Beenades` + `Star Cannon`",
            "`Necro Armor`",
            "`Terraspark/Zephyr Boots`, `Supreme Deathbringer Fairy`, `Bee Enchantment`, `Shark Tooth Necklace`, `Worm Scarf`",
            "Menacing", "Menacing/Warding", "Warding",
            400, 24, 0.17, 0.0, 0.32, 0.22, 15, 1.0, False, 1.4,
            9.5, 9.3, 8.0, 9.0, 7.8, 8.2, 8.8, eternity_dep=0.5,
        ),
        CandidateBuild(
            "Night's Edge + Molten Aura Melee", "Melee",
            "`Night's Edge` + `Dark Lance`",
            "`Molten Armor`",
            "`Zephyr Boots`, `Supreme Deathbringer Fairy`, `Molten Enchantment`, `Worm Scarf`, `Fossil Enchantment`",
            "Warding", "Warding", "Warding",
            400, 32, 0.17, 0.0, 0.32, 0.16, 12, 1.0, True, 1.5,
            9.0, 9.2, 6.0, 8.6, 8.4, 8.0, 8.6, eternity_dep=0.6,
        ),
    ],

    # --- HARDMODE (13) ---
    # 12. Queen Slime (Early HM — Wizard Enchantment + HM Ore Enchants UNLOCKED! Zephyr Boots, NO Aeolus yet!)
    12: [
        CandidateBuild(
            "Wizard+Adamantite Dart/Stormbow Ranger", "Ranged",
            "`Dart Rifle/Pistol` (`Ichor/Crystal Darts`) + `Daedalus Stormbow` + `Golden Shower`",
            "`Titanium Armor` (1.4 Shards)",
            "`Fairy/Frozen Wings`, `Zephyr Boots`, `Supreme Deathbringer Fairy`, `Wizard Enchantment` -> `Adamantite Enchantment`, `Worm Scarf`",
            "Lucky", "Lucky", "Warding",
            400, 52, 0.17, 0.0, 0.45, 0.34, 15, 1.0, False, 1.6,
            8.8, 9.0, 8.2, 9.0, 8.2, 8.2, 9.4, eternity_dep=0.6, masochist_edge=0.7,
        ),
        CandidateBuild(
            "Nekomi Graze + Sanguine/Blade Summon Hibrit", "Multiclass",
            "`Sanguine Staff` + `Blade Staff` + `Cool Whip` + `Dart Rifle` (`Ichor Darts`)",
            "`Nekomi Armor`",
            "`Frozen Wings`, `Zephyr Boots`, `Sparkling Adoration`, `Wizard Enchantment` -> `Palladium Enchantment`, `Supreme Deathbringer Fairy`, `Worm Scarf`",
            "Menacing", "Warding", "Warding",
            400, 46, 0.17, 0.0, 0.40, 0.22, 15, 1.25, False, 2.4,
            8.4, 8.0, 9.2, 9.1, 8.6, 8.4, 9.2, classes_covered=2, eternity_dep=1.0,
        ),
        CandidateBuild(
            "Shadowflame + Titanium Shards Melee", "Melee",
            "`Shadowflame Knife` + `Drippler Crippler` + `Golden Shower`",
            "`Titanium Armor`",
            "`Frozen Wings`, `Zephyr Boots`, `Wizard Enchantment` -> `Titanium Enchantment`, `Warrior Emblem`, `Worm Scarf`, `Supreme Deathbringer Fairy`",
            "Lucky", "Warding", "Warding",
            400, 56, 0.32, 0.0, 0.42, 0.28, 27, 1.0, False, 1.6,
            8.2, 8.4, 7.6, 8.6, 8.2, 8.4, 8.8, eternity_dep=0.5,
        ),
    ],
    # 13. Banished Baron (Post-Queen Slime, Pre-Mech — Gelic Wings UNLOCKED! Oceanic Maul!)
    13: [
        CandidateBuild(
            "Wizard+Adamantite Sanguine+Dart Homing Hibrit", "Multiclass",
            "`Sanguine Staff` + `Onyx Blaster`/`Dart Rifle` (`Ichor`) + `Golden Shower`",
            "`Titanium Armor` (veya `Frost Armor`)",
            "`Gelic Wings`, `Zephyr Boots`, `Sparkling Adoration`, `Wizard Enchantment` -> `Adamantite Enchantment`, `Supreme Deathbringer Fairy`, `Ranger Emblem`",
            "Lucky", "Lucky", "Lucky/Warding",
            400, 50, 0.10, 0.0, 0.48, 0.36, 15, 1.25, False, 1.8,
            8.9, 7.6, 9.3, 9.4, 8.4, 8.6, 9.4, classes_covered=2, eternity_dep=1.0, masochist_edge=0.8,
        ),
        CandidateBuild(
            "Wizard+Forbidden Sky Fracture Mage", "Magic",
            "`Sky Fracture` + `Crystal Serpent` + `Golden Shower`",
            "`Forbidden Armor`",
            "`Gelic Wings`, `Zephyr Boots`, `Wizard Enchantment` -> `Forbidden Enchantment`, `Sorcerer Emblem`, `Mana Cloak`, `Sparkling Adoration`",
            "Lucky", "Lucky", "Warding",
            400, 42, 0.0, 0.0, 0.50, 0.36, 15, 1.25, False, 1.6,
            8.8, 7.4, 8.4, 9.0, 7.8, 8.0, 9.0, eternity_dep=0.8,
        ),
        CandidateBuild(
            "Titanium Shards + Bananarang Melee", "Melee",
            "`Bananarang` + `Shadowflame Knife` + `Golden Shower`",
            "`Titanium Armor`",
            "`Gelic Wings`, `Zephyr Boots`, `Wizard Enchantment` -> `Titanium Enchantment`, `Warrior Emblem`, `Worm Scarf`, `Supreme Deathbringer Fairy`",
            "Lucky", "Warding", "Warding",
            400, 56, 0.32, 0.0, 0.44, 0.28, 27, 1.0, False, 1.6,
            8.2, 7.8, 7.2, 8.6, 8.0, 8.2, 8.6, eternity_dep=0.6,
        ),
    ],
    # 14. The Destroyer (Optimal 1st Mech — Post-Banished Baron, Rusted Oxygen Tank UNLOCKED!)
    14: [
        CandidateBuild(
            "Wizard+Adamantite Stormbow & Dart Piercer", "Ranged",
            "`Daedalus Stormbow` (`Holy/Jester's Arrow`) + `Dart Rifle` (`Crystal/Cursed Darts`) + `Nimbus Rod`",
            "`Adamantite Armor` (veya `Titanium Armor`)",
            "`Gelic/Frozen Wings`, `Zephyr Boots`, `Wizard Enchantment` -> `Adamantite Enchantment`, `Ranger Emblem`, `Worm Scarf`, `Rusted Oxygen Tank`",
            "Lucky", "Lucky", "Warding",
            400, 50, 0.17, 0.0, 0.52, 0.38, 15, 1.0, False, 1.6,
            8.6, 9.9, 7.0, 8.8, 8.0, 8.2, 9.5, eternity_dep=0.5, masochist_edge=0.7,
        ),
        CandidateBuild(
            "Drippler Crippler + Titanium Tank Melee", "Melee",
            "`Drippler Crippler` + `Shadowflame Knife` + `Nimbus Rod`",
            "`Titanium Armor`",
            "`Frozen Wings`, `Zephyr Boots`, `Wizard Enchantment` -> `Titanium Enchantment`, `Warrior Emblem`, `Worm Scarf`, `Star Veil`",
            "Lucky", "Warding", "Warding",
            400, 58, 0.32, 0.0, 0.45, 0.30, 12, 1.0, False, 1.8,
            8.0, 9.2, 6.2, 8.4, 8.4, 8.4, 8.8,
        ),
        CandidateBuild(
            "Wizard+Forbidden Tome/Meteor Staff Mage", "Magic",
            "`Meteor Staff` + `Nimbus Rod` + `Golden Shower`",
            "`Adamantite/Titanium Armor`",
            "`Gelic Wings`, `Zephyr Boots`, `Wizard Enchantment` -> `Forbidden Enchantment`, `Sorcerer Emblem`, `Mana Cloak`, `Worm Scarf`",
            "Lucky", "Lucky", "Warding",
            400, 46, 0.17, 0.0, 0.50, 0.36, 15, 1.0, False, 1.6,
            8.4, 9.4, 6.8, 8.5, 7.8, 7.8, 9.0,
        ),
    ],
    # 15. Skeletron Prime (Optimal 2nd Mech — Post-Destroyer: Hallowed, Essences, Megashark, Super Star Shooter, Remote Control! Dodge DISABLED!)
    15: [
        CandidateBuild(
            "Wizard+Adamantite Super Star Shooter / Megashark", "Ranged",
            "`Super Star Shooter` + `Megashark` (`Ichor/Crystal Bullets`) + `Golden Shower`",
            "`Adamantite Armor` (veya `Titanium` — Prime'da Hallowed dodge KAPALI!)",
            "`Gelic/Frozen Wings`, `Zephyr Boots`, `Wizard Enchantment` -> `Adamantite Enchantment`, `Sharpshooter's Essence`, `Remote Control`, `Worm Scarf`",
            "Lucky", "Lucky", "Warding",
            400, 54, 0.17, 0.0, 0.58, 0.42, 15, 1.0, False, 1.8,
            9.3, 9.4, 8.4, 9.1, 8.2, 8.6, 9.5, eternity_dep=0.6, masochist_edge=0.8,
        ),
        CandidateBuild(
            "Wizard+Titanium Shadowflame/Drippler Tank", "Melee",
            "`Shadowflame Knife` + `Light Disc` + `Golden Shower`",
            "`Titanium Armor`",
            "`Frozen Wings`, `Zephyr Boots`, `Wizard Enchantment` -> `Titanium Enchantment`, `Barbarian's Essence`, `Remote Control`, `Worm Scarf`",
            "Lucky", "Warding", "Warding",
            400, 58, 0.32, 0.0, 0.52, 0.34, 27, 1.0, False, 1.8,
            8.4, 8.6, 7.8, 8.8, 8.4, 8.6, 8.9, eternity_dep=0.5,
        ),
        CandidateBuild(
            "Sanguine + Durendal + Occultist Summoner", "Summon",
            "`Sanguine Staff` + `Durendal` + `Golden Shower`",
            "`Hallowed Armor` (stat) / `Spider Armor`",
            "`Gelic Wings`, `Zephyr Boots`, `Occultist's Essence`, `Wizard Enchantment` -> `Palladium Enchantment`, `Remote Control`, `Worm Scarf`",
            "Menacing", "Warding", "Warding",
            400, 44, 0.17, 0.0, 0.55, 0.08, 15, 1.0, False, 2.4,
            8.2, 7.6, 9.2, 9.0, 8.4, 8.2, 8.7, eternity_dep=0.5,
        ),
    ],
    # 16. The Twins (Optimal 3rd Mech — Post-Destroyer & Prime: Reinforced Plating +15 Def/5% DR, Refractor Blaster!)
    16: [
        CandidateBuild(
            "Hallowed Dodge + Wizard+Adamantite Megashark Ranger", "Ranged",
            "`Megashark` (`Ichor/Crystal Bullets`) + `Super Star Shooter` + `Golden Shower`",
            "`Hallowed Armor` (`Holy Protection` Dodge!)",
            "`Gelic/Frozen Wings`, `Zephyr Boots`, `Wizard Enchantment` -> `Adamantite Enchantment`, `Sharpshooter's Essence`, `Reinforced Plating`, `Sparkling Adoration`",
            "Lucky", "Lucky", "Warding",
            400, 62, 0.15, 0.15, 0.62, 0.54, 15, 1.25, False, 2.0,
            9.4, 8.0, 9.2, 9.4, 8.8, 9.0, 9.6, eternity_dep=0.9, masochist_edge=0.8,
        ),
        CandidateBuild(
            "Refractor Blaster + Hallowed Mage", "Magic",
            "`Refractor Blaster` + `Sky Fracture` + `Golden Shower`",
            "`Hallowed Armor`",
            "`Gelic Wings`, `Zephyr Boots`, `Wizard Enchantment` -> `Forbidden Enchantment`, `Apprentice's Essence`, `Reinforced Plating`, `Mana Cloak`",
            "Lucky", "Lucky", "Warding",
            400, 56, 0.15, 0.15, 0.60, 0.42, 15, 1.0, False, 1.8,
            9.2, 7.6, 8.6, 9.0, 8.2, 8.4, 9.1, eternity_dep=0.6,
        ),
        CandidateBuild(
            "Sanguine + Durendal + Hallowed Summoner", "Summon",
            "`Sanguine Staff` + `Durendal` + `Golden Shower`",
            "`Hallowed Armor`",
            "`Gelic Wings`, `Zephyr Boots`, `Occultist's Essence`, `Reinforced Plating`, `Sparkling Adoration`, `Wizard Enchantment` -> `Palladium Enchantment`",
            "Menacing", "Menacing", "Warding",
            400, 54, 0.15, 0.15, 0.58, 0.10, 15, 1.25, False, 2.4,
            8.5, 7.0, 9.5, 9.2, 8.6, 8.6, 9.0, eternity_dep=0.8,
        ),
    ],
    # 17. Lifelight (Post-All 3 Mechs — Aeolus Boots, Dubious Circuitry, Pure Heart, Chlorophyte Bullets/Armor, True Night's Edge!)
    17: [
        CandidateBuild(
            "Hallowed + Chlorophyte Megashark + Wizard+Adamantite", "Ranged",
            "`Megashark` (`Chlorophyte Bullets`) + `Chlorophyte Shotbow` + `Golden Shower`",
            "`Hallowed Armor` (`Holy Protection`)",
            "`Gelic/Butterfly Wings`, `Aeolus Boots`, `Dubious Circuitry`, `Wizard Enchantment` -> `Adamantite Enchantment`, `Pure Heart`, `Sparkling Adoration`",
            "Lucky", "Lucky", "Warding",
            480, 68, 0.22, 0.15, 0.66, 0.56, 15, 1.25, False, 2.2,
            9.3, 7.8, 9.8, 9.5, 9.0, 9.0, 9.7, eternity_dep=1.2, masochist_edge=0.9,
        ),
        CandidateBuild(
            "True Night's Edge / Twinrangs + Hallowed Melee", "Melee",
            "`True Night's Edge` + `Twinrangs` + `Golden Shower`",
            "`Hallowed Armor`",
            "`Butterfly Wings`, `Aeolus Boots`, `Dubious Circuitry`, `Wizard Enchantment` -> `Titanium Enchantment`, `Pure Heart`, `Barbarian's Essence`",
            "Lucky", "Lucky", "Warding",
            480, 74, 0.34, 0.15, 0.62, 0.38, 27, 1.0, False, 2.0,
            8.8, 8.4, 8.2, 9.0, 8.6, 8.8, 9.0, eternity_dep=1.0,
        ),
        CandidateBuild(
            "Refractor Blaster + Chlorophyte Mage", "Magic",
            "`Refractor Blaster` + `Golden Shower`",
            "`Hallowed Armor`",
            "`Butterfly Wings`, `Aeolus Boots`, `Dubious Circuitry`, `Wizard Enchantment` -> `Adamantite Enchantment`, `Pure Heart`, `Apprentice's Essence`",
            "Lucky", "Lucky", "Warding",
            480, 62, 0.22, 0.15, 0.64, 0.44, 15, 1.0, False, 2.0,
            9.0, 7.6, 8.8, 9.1, 8.4, 8.6, 9.1, eternity_dep=1.0,
        ),
    ],
    # 18. Plantera (Post-Lifelight — Neurotoxin! Post-3-Mech Terra Blade & Holy Arrows!)
    18: [
        CandidateBuild(
            "Hallowed + Chlorophyte Megashark/Shotbow + Bionomic", "Ranged",
            "`Megashark` (`Chlorophyte Bullets`) + `Chlorophyte Shotbow` (`Holy Arrows`) + `Golden Shower`",
            "`Hallowed Armor`",
            "`Butterfly/Flame Wings`, `Aeolus Boots`, `Dubious Circuitry`, `Bionomic Cluster`, `Wizard Enchantment` -> `Adamantite Enchantment`, `Pure Heart`",
            "Lucky", "Lucky", "Warding",
            500, 72, 0.24, 0.15, 0.68, 0.48, 15, 1.0, False, 2.4,
            9.2, 8.4, 9.6, 9.3, 9.0, 9.5, 9.6, eternity_dep=1.1, masochist_edge=0.9,
        ),
        CandidateBuild(
            "Terra Blade + Hallowed/Turtle Tank Melee", "Melee",
            "`Terra Blade` + `True Night's Edge` + `Golden Shower`",
            "`Turtle Armor` (veya `Hallowed Armor`)",
            "`Flame Wings`, `Aeolus Boots`, `Dubious Circuitry`, `Bionomic Cluster`, `Wizard Enchantment` -> `Tungsten Enchantment`, `Barbarian's Essence`",
            "Lucky", "Warding", "Warding",
            500, 82, 0.36, 0.15, 0.64, 0.42, 27, 1.0, False, 2.2,
            9.1, 9.5, 8.0, 8.9, 8.8, 9.2, 9.2, eternity_dep=1.0,
        ),
        CandidateBuild(
            "Sanguine + Durendal + Pure Heart Summoner", "Summon",
            "`Sanguine Staff` + `Durendal` + `Golden Shower`",
            "`Hallowed Armor`",
            "`Flame Wings`, `Aeolus Boots`, `Dubious Circuitry`, `Bionomic Cluster`, `Pure Heart`, `Occultist's Essence`",
            "Menacing", "Menacing", "Warding",
            500, 64, 0.24, 0.15, 0.62, 0.10, 15, 1.0, False, 2.4,
            8.4, 7.6, 9.4, 9.1, 8.8, 9.3, 9.0, eternity_dep=1.0,
        ),
    ],
    # 19. Golem (Post-Plantera — NO double wings! Spooky Wings + Wizard->Spectre paired!)
    19: [
        CandidateBuild(
            "Terra Blade + Wizard+Spectre Tank Melee", "Melee",
            "`Terra Blade` (1.4.4 Rework) + `The Dicer` + `Golden Shower`",
            "`Hallowed Armor` (veya `Chlorophyte`)",
            "`Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment` -> `Spectre Enchantment`, `Lump of Flesh`, `Fire Gauntlet`",
            "Lucky", "Lucky", "Warding",
            500, 76, 0.25, 0.22, 0.78, 0.48, 27, 1.0, True, 2.4,
            9.3, 9.6, 8.0, 9.2, 9.2, 8.8, 9.5, eternity_dep=0.8, masochist_edge=0.8,
        ),
        CandidateBuild(
            "Razorpine + Spectre Revive Mage", "Magic",
            "`Razorpine` + `Golden Shower`",
            "`Spectre Armor` (Mask + Hood swap)",
            "`Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment` -> `Spectre Enchantment`, `Magical Bulb`, `Apprentice's Essence`",
            "Lucky", "Lucky", "Warding",
            500, 62, 0.22, 0.10, 0.76, 0.48, 15, 1.0, True, 3.2,
            9.4, 8.0, 7.6, 9.0, 9.4, 8.8, 9.2, eternity_dep=0.7,
        ),
        CandidateBuild(
            "Snowman Cannon / Piranha Gun + Shroomite Ranger", "Ranged",
            "`Snowman Cannon` (`Rocket III`) + `Megashark` (`Chlorophyte`) + `Golden Shower`",
            "`Shroomite Armor`",
            "`Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment` -> `Shroomite Enchantment`, `Lump of Flesh`, `Sharpshooter's Essence`",
            "Lucky", "Lucky", "Warding",
            500, 68, 0.22, 0.10, 0.80, 0.52, 15, 1.0, False, 2.0,
            9.2, 9.0, 8.8, 9.0, 8.2, 8.6, 9.1, eternity_dep=0.7,
        ),
    ],
    # 20. Betsy (Post-Golem — Wizard->Beetle paired cleanly in first 6 slots!)
    20: [
        CandidateBuild(
            "Beetle Shell/Scale + Terra Blade + Wizard+Beetle Melee", "Melee",
            "`Terra Blade` + `Influx Waver` + `Golden Shower`",
            "`Beetle Armor` (Scale Mail / Shell)",
            "`Steampunk/Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment` -> `Beetle Enchantment`, `Lump of Flesh`, `Pure Heart`",
            "Lucky", "Lucky", "Warding",
            500, 88, 0.42, 0.10, 0.82, 0.50, 27, 1.0, False, 2.4,
            9.3, 8.6, 8.8, 9.4, 8.8, 9.0, 9.5, eternity_dep=0.8, masochist_edge=0.8,
        ),
        CandidateBuild(
            "Snowman Cannon + Shroomite Homing Ranger", "Ranged",
            "`Snowman Cannon` (`Rocket III`) + `Chain Gun` (`Chlorophyte`) + `Golden Shower`",
            "`Shroomite Armor`",
            "`Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment` -> `Beetle Enchantment`, `Sharpshooter's Essence`, `Lump of Flesh`",
            "Lucky", "Lucky", "Warding",
            500, 70, 0.28, 0.10, 0.84, 0.54, 15, 1.0, False, 2.0,
            9.3, 8.0, 9.4, 9.3, 8.4, 8.8, 9.3, eternity_dep=0.7,
        ),
        CandidateBuild(
            "Xeno Staff + Spooky Scythe Summoner", "Summon",
            "`Xeno Staff` + `Morning Star` / `Dark Harvest` + `Golden Shower`",
            "`Spooky Armor`",
            "`Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment` -> `Spooky Enchantment`, `Occultist's Essence`, `Papyrus Scarab`",
            "Menacing", "Menacing", "Warding",
            500, 62, 0.22, 0.10, 0.86, 0.14, 15, 1.0, False, 2.0,
            9.0, 7.6, 9.6, 9.2, 8.2, 8.6, 9.2, eternity_dep=0.6,
        ),
    ],
    # 21. Duke Fishron (Post-Betsy — Betsy's Heart i-frame dash & Betsy's Wrath -40 Def UNLOCKED!)
    21: [
        CandidateBuild(
            "Betsy's Heart + Snowman/Chain Gun + Betsy's Wrath Ranger", "Ranged",
            "`Snowman Cannon` + `Chain Gun` (`Chlorophyte`) + `Betsy's Wrath` (-40 Def!)",
            "`Shroomite Armor` (veya `Hallowed Armor` Maso)",
            "`Betsy's Wings`, `Betsy's Heart`, `Aeolus Boots`, `Wizard Enchantment` -> `Spectre Enchantment`, `Dubious Circuitry`, `Bionomic Cluster`",
            "Lucky", "Lucky", "Lucky/Warding",
            500, 72, 0.24, 0.15, 0.84, 0.54, 55, 1.0, True, 2.4,
            9.4, 7.4, 9.7, 9.8, 9.2, 9.4, 9.7, eternity_dep=1.2, masochist_edge=0.9,
        ),
        CandidateBuild(
            "Beetle + Terra Blade + Betsy's Heart Melee", "Melee",
            "`Terra Blade` + `Possessed Hatchet` + `Betsy's Wrath`",
            "`Beetle Armor` (Shell)",
            "`Betsy's Wings`, `Betsy's Heart`, `Aeolus Boots`, `Wizard Enchantment` -> `Beetle Enchantment`, `Dubious Circuitry`, `Bionomic Cluster`",
            "Lucky", "Warding", "Warding",
            500, 90, 0.45, 0.0, 0.80, 0.48, 55, 1.0, False, 2.2,
            9.0, 7.6, 9.0, 9.5, 8.8, 9.2, 9.4, eternity_dep=1.0,
        ),
        CandidateBuild(
            "Xeno Staff + Spooky + Betsy's Heart Summoner", "Summon",
            "`Xeno Staff` + `Dark Harvest` + `Betsy's Wrath`",
            "`Spooky Armor`",
            "`Betsy's Wings`, `Betsy's Heart`, `Aeolus Boots`, `Wizard Enchantment` -> `Spooky Enchantment`, `Dubious Circuitry`, `Bionomic Cluster`",
            "Menacing", "Menacing", "Warding",
            500, 64, 0.22, 0.0, 0.86, 0.12, 40, 1.0, False, 2.0,
            9.0, 7.2, 9.8, 9.6, 8.4, 9.0, 9.3, eternity_dep=1.0,
        ),
    ],
    # 22. Empress of Light (Post-Duke Fishron — Betsy's Wings hover / Shrimpy Truffle + Mutant Antibodies!)
    22: [
        CandidateBuild(
            "Graze + Razorblade Typhoon / Betsy's Wrath Mage", "Magic",
            "`Razorblade Typhoon` + `Betsy's Wrath` (-40 Def)",
            "`Spectre Armor` (Mask) / `Hallowed Armor`",
            "`Betsy's Wings`, `Betsy's Heart`, `Sparkling Adoration`, `Mutant Antibodies`, `Wizard Enchantment` -> `Tin Enchantment`, `Dubious Circuitry`",
            "Lucky", "Menacing", "Menacing/Lucky",
            500, 68, 0.22, 0.15, 0.96, 0.82, 40, 1.25, False, 2.2,
            9.5, 7.2, 9.8, 9.8, 9.0, 9.0, 9.7, eternity_dep=1.3, masochist_edge=0.9,
        ),
        CandidateBuild(
            "Tsunami + Betsy's Heart + Mutant Antibodies Ranger", "Ranged",
            "`Tsunami` (`Venom/Ichor Arrows`) + `Chain Gun` (`Chlorophyte`) + `Betsy's Wrath`",
            "`Shroomite Armor`",
            "`Betsy's Wings`, `Betsy's Heart`, `Sparkling Adoration`, `Mutant Antibodies`, `Wizard Enchantment` -> `Spectre Enchantment`, `Sharpshooter's Essence`",
            "Lucky", "Lucky", "Lucky",
            500, 70, 0.20, 0.0, 1.00, 0.58, 55, 1.25, True, 2.2,
            9.6, 7.0, 9.4, 9.7, 9.1, 8.8, 9.5, eternity_dep=1.1,
        ),
        CandidateBuild(
            "Xeno Staff + Spooky + Betsy's Heart Summoner", "Summon",
            "`Xeno Staff` + `Dark Harvest` + `Betsy's Wrath`",
            "`Spooky Armor`",
            "`Betsy's Wings`, `Betsy's Heart`, `Mutant Antibodies`, `Wizard Enchantment` -> `Spooky Enchantment`, `Dubious Circuitry`, `Sparkling Adoration`",
            "Menacing", "Menacing", "Menacing",
            500, 64, 0.22, 0.0, 1.02, 0.12, 40, 1.25, False, 2.0,
            9.2, 6.8, 9.8, 9.6, 8.4, 8.6, 9.3, eternity_dep=1.1,
        ),
    ],
    # 23. Lunatic Cultist (Post-EoL — Kaleidoscope + Dark Harvest whip-stacking!)
    23: [
        CandidateBuild(
            "Heart of the Master + Terraprisma/Tsunami Multiclass", "Multiclass",
            "`Tsunami` / `Eventide` + `Terraprisma` + `Kaleidoscope` + `Dark Harvest` + `Betsy's Wrath`",
            "`Gaia Armor` (veya `Shroomite`)",
            "`Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Wizard Enchantment` -> `Spectre Enchantment`, `Dubious Circuitry`, `Sparkling Adoration`",
            "Lucky", "Lucky", "Lucky",
            500, 78, 0.26, 0.0, 1.05, 0.62, 55, 1.25, True, 2.4,
            9.6, 8.0, 9.6, 9.8, 9.4, 9.4, 9.8, classes_covered=3, eternity_dep=1.3, masochist_edge=0.9,
        ),
        CandidateBuild(
            "Razorblade Typhoon + Heart of the Master Mage", "Magic",
            "`Razorblade Typhoon` + `Betsy's Wrath`",
            "`Spectre Armor` (Mask)",
            "`Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Wizard Enchantment` -> `Tin Enchantment`, `Dubious Circuitry`, `Apprentice's Essence`",
            "Lucky", "Menacing", "Lucky",
            500, 68, 0.24, 0.0, 0.98, 0.80, 40, 1.0, False, 2.4,
            9.3, 7.6, 9.4, 9.6, 8.8, 9.0, 9.3, eternity_dep=1.0,
        ),
        CandidateBuild(
            "Beetle + Terra Blade + Heart of the Master Melee", "Melee",
            "`Terra Blade` + `Influx Waver` + `Betsy's Wrath`",
            "`Beetle Armor` (Shell)",
            "`Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Wizard Enchantment` -> `Beetle Enchantment`, `Dubious Circuitry`, `Barbarian's Essence`",
            "Lucky", "Lucky", "Warding",
            500, 94, 0.45, 0.0, 0.92, 0.54, 55, 1.0, False, 2.2,
            9.1, 8.2, 8.8, 9.4, 8.8, 9.0, 9.2, eternity_dep=0.9,
        ),
    ],
    # 24. Moon Lord (Post-Cultist & Pillars — Phantasm + Full Terraprisma + Kaleidoscope/Dark Harvest!)
    24: [
        CandidateBuild(
            "Gaia 4-Class Pillar Rotation (Nullification Counter)", "Multiclass",
            "`Daybreak` + `Phantasm` (`Holy Arrows`) + `Nebula Blaze` + `Terraprisma` + `Kaleidoscope` + `Dark Harvest` + `Betsy's Wrath`",
            "`Gaia Armor` (All-Class Multiclass)",
            "`Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Galactic Globe`, `Wizard Enchantment` -> `Spectre Enchantment`, `Dubious Circuitry`",
            "Lucky", "Lucky", "Lucky/Warding",
            500, 84, 0.30, 0.0, 1.15, 0.66, 55, 1.0, True, 2.8,
            9.7, 8.2, 9.7, 9.8, 9.5, 9.8, 9.9, classes_covered=4, eternity_dep=1.5, masochist_edge=1.0,
        ),
        CandidateBuild(
            "Beetle Shell + Daybreak/Phantasm Dual-Class Tank", "Multiclass",
            "`Daybreak` + `Solar Eruption` + `Phantasm` + `Betsy's Wrath`",
            "`Beetle Armor` (Shell)",
            "`Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Galactic Globe`, `Wizard Enchantment` -> `Beetle Enchantment`, `Dubious Circuitry`",
            "Lucky", "Warding", "Warding",
            500, 98, 0.48, 0.0, 0.92, 0.52, 55, 1.0, False, 2.4,
            9.2, 8.0, 9.0, 9.4, 8.8, 9.2, 9.1, classes_covered=2, eternity_dep=1.1,
        ),
        CandidateBuild(
            "Shroomite + Phantasm/Vortex Mono-Ranger", "Ranged",
            "`Phantasm` (`Holy Arrows`) + `Vortex Beater` (`Chlorophyte`)",
            "`Shroomite Armor`",
            "`Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Dubious Circuitry`, `Sharpshooter's Essence`, `Recon Scope`",
            "Lucky", "Lucky", "Lucky",
            500, 74, 0.24, 0.0, 1.15, 0.68, 15, 1.0, False, 2.0,
            9.8, 7.6, 9.4, 9.4, 8.2, 8.6, 8.8, classes_covered=1, eternity_dep=0.6,
        ),
    ],

    # --- POST-MOON LORD (11: 8 Champions + Eridanus + Abominationn + Mutant) ---
    # 25. Champion of Timber (Post-ML 1 — NO orphaned Wizard!)
    25: [
        CandidateBuild(
            "Solar + Zenith + Chalice of the Moon", "Melee",
            "`Zenith` + `Betsy's Wrath` + `Terraprisma`",
            "`Solar Flare Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Galactic Globe`, `Spectre Enchantment`, `Beetle Enchantment`",
            "Lucky", "Lucky", "Lucky",
            500, 108, 0.38, 0.0, 1.25, 0.68, 55, 1.0, True, 3.0,
            9.6, 9.4, 9.5, 9.6, 9.5, 9.4, 9.6, classes_covered=2, eternity_dep=1.2, masochist_edge=0.8,
        ),
        CandidateBuild(
            "Nebula + Last Prism / Nebula Blaze Mage", "Magic",
            "`Last Prism` + `Nebula Blaze` + `Betsy's Wrath`",
            "`Nebula Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Wizard Enchantment` -> `Tin Enchantment`, `Apprentice's Essence`",
            "Lucky", "Menacing", "Lucky",
            500, 76, 0.25, 0.0, 1.30, 0.85, 40, 1.0, False, 3.4,
            9.7, 9.0, 9.0, 9.5, 9.4, 9.0, 9.3, eternity_dep=1.0,
        ),
        CandidateBuild(
            "Vortex + S.D.M.G. / Dragon's Breath Ranger", "Ranged",
            "`S.D.M.G.` (`Chlorophyte/Luminite`) + `Dragon's Breath` + `Betsy's Wrath`",
            "`Vortex Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Wizard Enchantment` -> `Adamantite Enchantment`, `Sharpshooter's Essence`",
            "Lucky", "Lucky", "Lucky",
            500, 86, 0.25, 0.0, 1.28, 0.72, 55, 1.0, False, 2.4,
            9.4, 8.2, 9.6, 9.5, 8.8, 9.0, 9.2, eternity_dep=1.0,
        ),
    ],
    # 26. Champion of Terra (Post-ML 2 — Force of Timber UNLOCKED!)
    26: [
        CandidateBuild(
            "Solar + Zenith + Chalice Head-Sniper", "Melee",
            "`Zenith` + `Terraprisma` + `Betsy's Wrath`",
            "`Solar Flare Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Timber`, `Spectre Enchantment`, `Galactic Globe`",
            "Lucky", "Lucky", "Lucky",
            500, 108, 0.38, 0.0, 1.26, 0.70, 55, 1.0, True, 3.0,
            9.6, 8.8, 9.7, 9.7, 9.5, 9.4, 9.7, classes_covered=2, eternity_dep=1.2, masochist_edge=0.9,
        ),
        CandidateBuild(
            "Vortex + S.D.M.G. / Dragon's Breath Head-Homing", "Ranged",
            "`S.D.M.G.` (`Chlorophyte`) + `Dragon's Breath` + `Betsy's Wrath`",
            "`Vortex Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Timber`, `Spectre Enchantment`, `Sharpshooter's Essence`",
            "Lucky", "Menacing", "Lucky",
            500, 86, 0.25, 0.0, 1.28, 0.85, 55, 1.0, False, 2.4,
            9.4, 7.6, 9.8, 9.6, 8.8, 9.0, 9.3, eternity_dep=1.1,
        ),
        CandidateBuild(
            "Nebula + Last Prism Burst Mage", "Magic",
            "`Last Prism` + `Lunar Flare` + `Betsy's Wrath`",
            "`Nebula Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Galactic Globe`, `Apprentice's Essence`, `Force of Timber`",
            "Lucky", "Lucky", "Lucky",
            500, 76, 0.25, 0.0, 1.32, 0.68, 40, 1.0, False, 3.4,
            9.7, 8.2, 8.8, 9.4, 9.4, 9.0, 9.2, eternity_dep=1.0,
        ),
    ],
    # 27. Champion of Earth (Post-ML 3 — Terra Force UNLOCKED! NO Slime Rain, NO Wizard on Forces!)
    27: [
        CandidateBuild(
            "Solar + Zenith + Terra Force Shield-Piercer", "Melee",
            "`Zenith` + `Terraprisma` + `Kaleidoscope` + `Betsy's Wrath`",
            "`Solar Flare Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Terra Force`, `Force of Timber`, `Spectre Enchantment`",
            "Lucky", "Menacing", "Menacing",
            500, 110, 0.38, 0.0, 1.32, 0.90, 55, 1.0, True, 3.0,
            9.7, 9.8, 9.7, 9.7, 9.5, 9.4, 9.8, classes_covered=2, eternity_dep=1.2, masochist_edge=0.9,
        ),
        CandidateBuild(
            "Stardust + Terraprisma/Dragon + Terra Force Summoner", "Summon",
            "`Terraprisma` + `Stardust Dragon Staff` + `Kaleidoscope` + `Betsy's Wrath`",
            "`Stardust Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Terra Force`, `Occultist's Essence`, `Force of Timber`",
            "Menacing", "Menacing", "Menacing",
            500, 74, 0.24, 0.0, 1.36, 0.22, 40, 1.0, False, 2.4,
            9.2, 9.0, 9.8, 9.6, 8.8, 9.2, 9.4, eternity_dep=1.1,
        ),
        CandidateBuild(
            "Nebula + Lunar Flare Sky-Piercer Mage", "Magic",
            "`Lunar Flare` + `Last Prism` + `Betsy's Wrath`",
            "`Nebula Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Terra Force`, `Galactic Globe`, `Force of Timber`",
            "Lucky", "Menacing", "Menacing",
            500, 78, 0.25, 0.0, 1.34, 0.88, 40, 1.0, False, 3.4,
            9.4, 9.2, 9.0, 9.5, 9.4, 9.0, 9.4, eternity_dep=1.0,
        ),
    ],
    # 28. Champion of Nature (Post-ML 4 — Force of Earth UNLOCKED! NO Slime Rain!)
    28: [
        CandidateBuild(
            "Solar + Zenith + Force of Earth + Terra Force", "Melee",
            "`Zenith` + `Terraprisma` + `Betsy's Wrath`",
            "`Solar Flare Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Earth`, `Terra Force`, `Spectre Enchantment`",
            "Lucky", "Menacing", "Menacing",
            500, 114, 0.48, 0.0, 1.36, 0.92, 55, 1.0, False, 3.2,
            9.7, 9.9, 9.5, 9.7, 9.4, 9.5, 9.9, eternity_dep=1.2, masochist_edge=0.9,
        ),
        CandidateBuild(
            "Nebula + Last Prism + Force of Earth Hydra-Melter", "Magic",
            "`Last Prism` + `Lunar Flare` + `Betsy's Wrath`",
            "`Nebula Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Earth`, `Terra Force`",
            "Lucky", "Menacing", "Menacing",
            500, 82, 0.35, 0.0, 1.38, 0.90, 40, 1.0, False, 3.6,
            9.8, 9.8, 8.8, 9.5, 9.5, 9.2, 9.6, eternity_dep=1.1,
        ),
        CandidateBuild(
            "Vortex + Phantasm (`Luminite`) + Force of Earth", "Ranged",
            "`Phantasm` (`Luminite Arrows`) + `S.D.M.G.` + `Betsy's Wrath`",
            "`Vortex Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Earth`, `Terra Force`",
            "Lucky", "Menacing", "Menacing",
            500, 90, 0.35, 0.0, 1.36, 0.90, 55, 1.0, False, 2.6,
            9.6, 9.5, 9.0, 9.6, 9.0, 9.2, 9.5, eternity_dep=1.0,
        ),
    ],
    # 29. Champion of Life (Post-ML 5 — Force of Nature UNLOCKED! DoT Resistance -> Pure Direct Burst!)
    29: [
        CandidateBuild(
            "Solar + Zenith + Force of Nature + Terra Force Direct Burst", "Melee",
            "`Zenith` + `Betsy's Wrath`",
            "`Solar Flare Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Nature`, `Terra Force`",
            "Lucky", "Menacing", "Menacing",
            500, 112, 0.40, 0.0, 1.44, 0.94, 55, 1.0, False, 3.2,
            9.9, 9.2, 9.6, 9.8, 9.4, 9.4, 9.9, eternity_dep=1.2, masochist_edge=0.9,
        ),
        CandidateBuild(
            "Nebula + Last Prism + Force of Nature Burst Mage", "Magic",
            "`Last Prism` + `Betsy's Wrath`",
            "`Nebula Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Nature`, `Force of Earth`",
            "Lucky", "Lucky", "Lucky",
            500, 82, 0.35, 0.0, 1.44, 0.72, 40, 1.0, False, 3.6,
            9.9, 8.8, 8.8, 9.5, 9.5, 9.2, 9.6, eternity_dep=1.1,
        ),
        CandidateBuild(
            "Solar + Daybreak/Nebula DoT Hibrit (DoT-Cezalı)", "Multiclass",
            "`Daybreak` + `Solar Eruption` + `Stardust Cell Staff`",
            "`Solar Flare Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Earth`, `Terra Force`",
            "Lucky", "Menacing", "Menacing",
            500, 112, 0.45, 0.0, 1.32, 0.88, 40, 1.0, False, 3.0,
            9.4, 8.4, 9.2, 9.6, 9.2, 9.2, 9.2, dot_reliant=True, eternity_dep=1.0,
        ),
    ],
    # 30. Champion of Shadow / Death (Post-ML 6 — Force of Life UNLOCKED! NO Slime Rain!)
    30: [
        CandidateBuild(
            "Solar + Zenith + Force of Life + Force of Earth Orb-Sweeper", "Melee",
            "`Zenith` + `Terraprisma` + `Betsy's Wrath`",
            "`Solar Flare Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Life`, `Force of Earth`, `Spectre Enchantment`",
            "Lucky", "Lucky", "Lucky",
            500, 116, 0.58, 0.0, 1.38, 0.72, 55, 1.0, False, 3.2,
            9.7, 9.9, 9.6, 9.8, 9.5, 9.5, 9.9, eternity_dep=1.2, masochist_edge=0.9,
        ),
        CandidateBuild(
            "Nebula + Lunar Flare/Last Prism + Force of Life Mage", "Magic",
            "`Lunar Flare` + `Last Prism` + `Betsy's Wrath`",
            "`Nebula Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Life`, `Force of Nature`",
            "Lucky", "Lucky", "Lucky",
            500, 84, 0.45, 0.0, 1.42, 0.72, 40, 1.0, False, 3.6,
            9.6, 9.7, 9.0, 9.6, 9.5, 9.2, 9.6, eternity_dep=1.1,
        ),
        CandidateBuild(
            "Vortex + S.D.M.G. (`Luminite`) + Force of Life Ranger", "Ranged",
            "`S.D.M.G.` (`Luminite Bullets`) + `Phantasm` + `Betsy's Wrath`",
            "`Vortex Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Life`, `Force of Earth`",
            "Lucky", "Lucky", "Lucky",
            500, 92, 0.45, 0.0, 1.38, 0.74, 55, 1.0, False, 2.8,
            9.5, 9.2, 9.2, 9.7, 9.0, 9.2, 9.5, eternity_dep=1.0,
        ),
    ],
    # 31. Champion of Spirit (Post-ML 7 — Force of Death UNLOCKED! Hallowed Shield REFLECTS projectiles!)
    31: [
        CandidateBuild(
            "Solar + Zenith + Terraprisma + Force of Death (Reflect-Safe)", "Multiclass",
            "`Zenith` (yansımaz!) + `Terraprisma` (minyon yansımaz!) + `Kaleidoscope`",
            "`Solar Flare Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Death`, `Force of Life`",
            "Lucky", "Lucky", "Lucky",
            500, 114, 0.55, 0.0, 1.44, 0.72, 15, 1.0, False, 3.0,
            9.7, 9.8, 9.6, 9.8, 9.4, 9.4, 9.9, classes_covered=2, reflection_risk=False, eternity_dep=1.2, masochist_edge=0.9,
        ),
        CandidateBuild(
            "Stardust + Terraprisma/Dragon + Force of Death Summoner", "Summon",
            "`Terraprisma` + `Stardust Dragon Staff` + `Kaleidoscope`",
            "`Stardust Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Death`, `Force of Life`",
            "Menacing", "Menacing", "Menacing",
            500, 78, 0.45, 0.0, 1.48, 0.24, 0, 1.0, False, 2.6,
            9.4, 9.2, 9.8, 9.7, 9.2, 9.2, 9.6, reflection_risk=False, eternity_dep=1.1,
        ),
        CandidateBuild(
            "Vortex + S.D.M.G. (`Chlorophyte`) Homing Ranger (Reflect Risk!)", "Ranged",
            "`S.D.M.G.` (`Chlorophyte Bullets`) + `Dragon's Breath`",
            "`Vortex Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Death`, `Force of Earth`",
            "Lucky", "Lucky", "Lucky",
            500, 92, 0.40, 0.0, 1.44, 0.74, 15, 1.0, False, 2.6,
            9.5, 8.2, 9.8, 9.7, 9.0, 9.2, 9.5, reflection_risk=True, eternity_dep=1.0,
        ),
    ],
    # 32. Champion of Will (Post-ML 8 — Force of Spirit UNLOCKED! Extreme Ram & Grid Bullet-Hell!)
    32: [
        CandidateBuild(
            "Solar + Zenith + Force of Spirit (Revive) + Force of Death", "Melee",
            "`Zenith` + `Terraprisma` + `Betsy's Wrath`",
            "`Solar Flare Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Spirit`, `Force of Death`",
            "Lucky", "Lucky", "Lucky",
            500, 114, 0.45, 0.0, 1.46, 0.74, 55, 1.0, True, 3.0,
            9.7, 8.8, 9.7, 9.9, 9.7, 9.5, 9.9, classes_covered=2, eternity_dep=1.3, masochist_edge=1.0,
        ),
        CandidateBuild(
            "Vortex + Dragon's Breath/SDMG + Force of Spirit", "Ranged",
            "`Dragon's Breath` + `S.D.M.G.` (`Chlorophyte`) + `Betsy's Wrath`",
            "`Vortex Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Spirit`, `Force of Life`",
            "Lucky", "Lucky", "Lucky",
            500, 92, 0.48, 0.0, 1.44, 0.76, 55, 1.0, True, 2.6,
            9.5, 7.8, 9.8, 9.8, 9.5, 9.4, 9.6, eternity_dep=1.2,
        ),
        CandidateBuild(
            "Nebula + Last Prism + Force of Spirit Mage", "Magic",
            "`Last Prism` + `Nebula Blaze` + `Betsy's Wrath`",
            "`Nebula Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Spirit`, `Force of Death`",
            "Lucky", "Lucky", "Lucky",
            500, 82, 0.35, 0.0, 1.48, 0.74, 40, 1.0, True, 3.6,
            9.8, 8.2, 9.2, 9.6, 9.6, 9.2, 9.6, eternity_dep=1.1,
        ),
    ],
    # 33. Eridanus, Champion of Cosmos (Post-ML 9 — ALL 8 Basic Forces UNLOCKED!)
    33: [
        CandidateBuild(
            "Solar + Zenith + Force of Spirit/Death/Life + Chalice", "Melee",
            "`Zenith` + `Terraprisma` + `Betsy's Wrath`",
            "`Solar Flare Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Spirit`, `Force of Death`, `Force of Life`",
            "Lucky", "Lucky", "Lucky",
            500, 116, 0.58, 0.0, 1.48, 0.76, 55, 1.0, True, 3.2,
            9.8, 8.8, 9.8, 9.9, 9.8, 9.6, 9.9, classes_covered=2, eternity_dep=1.3, masochist_edge=1.0,
        ),
        CandidateBuild(
            "Vortex + Dragon's Breath/SDMG + Force of Spirit/Will", "Ranged",
            "`Dragon's Breath` + `S.D.M.G.` (`Chlorophyte`) + `Betsy's Wrath`",
            "`Vortex Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Spirit`, `Force of Will`, `Force of Death`",
            "Lucky", "Lucky", "Lucky",
            500, 94, 0.45, 0.0, 1.48, 0.78, 55, 1.0, True, 2.8,
            9.6, 7.8, 9.8, 9.8, 9.6, 9.4, 9.7, eternity_dep=1.2,
        ),
        CandidateBuild(
            "Nebula + Last Prism + Force of Spirit/Earth Mage", "Magic",
            "`Last Prism` + `Nebula Blaze` + `Betsy's Wrath`",
            "`Nebula Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Spirit`, `Force of Earth`, `Force of Death`",
            "Lucky", "Lucky", "Lucky",
            500, 84, 0.45, 0.0, 1.52, 0.76, 40, 1.0, True, 3.6,
            9.8, 8.2, 9.2, 9.6, 9.6, 9.2, 9.7, eternity_dep=1.1,
        ),
    ],
    # 34. Abominationn (Post-ML 10 — Eridanus Armor & Force of Cosmos UNLOCKED! Abominable Presence: no dodge/lifesteal!)
    34: [
        CandidateBuild(
            "Eridanus 4-Class Rotation + Force of Cosmos + Graze", "Multiclass",
            "`Zenith` + `S.D.M.G.` (`Chlorophyte Bullets`) + `Last Prism` + `Terraprisma` + `Betsy's Wrath`",
            "`Eridanus Armor` (10 sn 4-Sınıf Kutsaması!)",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Cosmos`, `Force of Spirit`, `Sparkling Adoration`",
            "Lucky", "Lucky/Menacing", "Lucky/Menacing",
            500, 104, 0.42, 0.0, 1.68, 0.84, 55, 1.25, True, 2.2,
            9.9, 8.6, 9.9, 9.9, 9.5, 9.7, 10.0, classes_covered=4, eternity_dep=1.5, masochist_edge=1.0,
        ),
        CandidateBuild(
            "Solar + Zenith + Force of Cosmos + Force of Life Tank", "Melee",
            "`Zenith` + `Betsy's Wrath`",
            "`Solar Flare Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Cosmos`, `Force of Life`, `Force of Spirit`",
            "Lucky", "Lucky", "Lucky",
            500, 118, 0.62, 0.0, 1.52, 0.78, 55, 1.0, True, 2.6,
            9.6, 8.6, 9.6, 9.8, 9.4, 9.5, 9.7, eternity_dep=1.3,
        ),
        CandidateBuild(
            "Nebula + Last Prism + Force of Cosmos Mage", "Magic",
            "`Last Prism` + `Betsy's Wrath`",
            "`Nebula Armor`",
            "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Cosmos`, `Force of Spirit`, `Force of Death`",
            "Lucky", "Lucky", "Lucky",
            500, 86, 0.40, 0.0, 1.56, 0.78, 40, 1.0, True, 3.6,
            9.7, 8.2, 9.1, 9.6, 9.0, 9.2, 9.6, eternity_dep=1.2,
        ),
    ],
    # 35. Mutant (Post-ML 11 — The Blender, Styx Gazer, Gemini Glaives, NO Betsy's Wrath, NO duplicate Chalice!)
    35: [
        CandidateBuild(
            "Styx Graze + Abominable Wand + Mega Souls (Endgame Meta)", "Multiclass",
            "`Styx Gazer` + `Gemini Glaives` + `The Blender`",
            "`Styx Armor` (Graze/Tırpan Kalkanı + `Styx Gazer`!)",
            "`Soul of the Universe`, `Soul of Dimensions`, `Soul of Terraria`, `Soul of the Master`, `Abominable Wand`, `Sparkling Adoration`, `Soaring Insignia`",
            "Menacing", "Menacing", "Menacing",
            600, 130, 0.65, 0.0, 2.35, 0.95, 15, 1.30, True, 2.0,
            10.0, 9.0, 10.0, 10.0, 9.6, 9.9, 10.0, classes_covered=4, eternity_dep=1.8, masochist_edge=1.0,
        ),
        CandidateBuild(
            "Eridanus 4-Class + Abominable Wand + Mega Souls", "Multiclass",
            "`Styx Gazer` + `Gemini Glaives` + `The Blender` + `Terraprisma`",
            "`Eridanus Armor`",
            "`Soul of the Universe`, `Soul of Dimensions`, `Soul of Terraria`, `Soul of the Master`, `Abominable Wand`, `Sparkling Adoration`, `Soaring Insignia`",
            "Menacing", "Menacing", "Menacing",
            600, 122, 0.55, 0.0, 2.40, 0.92, 15, 1.30, True, 2.0,
            9.9, 8.6, 9.8, 9.9, 9.3, 9.7, 9.8, classes_covered=4, eternity_dep=1.6, masochist_edge=0.7,
        ),
        CandidateBuild(
            "Solar/Colossus Pure Tank (Mutant Presence Tuzağı!)", "Melee",
            "`The Blender` + `Styx Gazer`",
            "`Solar Flare Armor`",
            "`Soul of Dimensions`, `Soul of Terraria`, `Soul of the Master`, `Soul of the Universe`, `Soaring Insignia`, `Frozen Shield`, `Hero Shield`",
            "Warding", "Warding", "Warding",
            600, 160, 0.75, 0.15, 1.75, 0.72, 15, 1.00, False, 3.5,
            9.2, 8.6, 9.2, 9.6, 8.8, 9.2, 9.0, classes_covered=1, eternity_dep=1.2,
        ),
    ],
}


# ---------------------------------------------------------------------------
# 5. Runner & Report Generation
# ---------------------------------------------------------------------------

def evaluate_all() -> List[Dict[str, object]]:
    """Evaluate every boss across all 3 difficulties and return structured results."""
    assert len(BOSSES) == 35, f"Expected 35 bosses, got {len(BOSSES)}"
    results = []
    for boss in BOSSES:
        cands = CANDIDATES[boss.index]
        assert len(cands) == 3, f"Boss {boss.name} must have 3 candidates"
        boss_entry: Dict[str, object] = {
            "index": boss.index,
            "boss": boss.name,
            "stage": boss.stage,
            "tier": boss.tier_label,
            "weights": boss.weights,
            "flags": list(boss.flags),
            "difficulties": {},
        }
        for diff_key in ("normal_expert", "eternity", "masochist"):
            scored = [score_build(c, boss, diff_key) for c in cands]
            scored.sort(key=lambda x: float(x["score"]), reverse=True)
            boss_entry["difficulties"][diff_key] = {
                "winner": scored[0]["build"],
                "winner_score": scored[0]["score"],
                "rankings": scored,
            }
        results.append(boss_entry)
    return results


def print_table(results: List[Dict[str, object]]) -> None:
    header = (
        f"{'#':>2} | {'Boss':<28} | {'Stage':<7} | "
        f"{'Normal/Exp #1 (Score)':<38} | {'Eternity #1 (Score)':<38} | {'Masochist #1 (Score)':<38}"
    )
    print("=" * len(header))
    print("FARGO'S SOULS MOD 2.0 (RETURNAL) — 35-BOSS BUILD SCORING ENGINE RESULTS (OUT OF 100)")
    print("=" * len(header))
    print(header)
    print("-" * len(header))
    for r in results:
        d = r["difficulties"]
        ne = f"{d['normal_expert']['winner'][:30]} ({d['normal_expert']['winner_score']:.1f})"
        et = f"{d['eternity']['winner'][:30]} ({d['eternity']['winner_score']:.1f})"
        ma = f"{d['masochist']['winner'][:30]} ({d['masochist']['winner_score']:.1f})"
        print(f"{r['index']:>2} | {r['boss']:<28} | {r['stage']:<7} | {ne:<38} | {et:<38} | {ma:<38}")
    print("=" * len(header))
    print(f"Total bosses evaluated: {len(results)} | Total build-difficulty evaluations: {len(results) * 3 * 3}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Fargo's Souls 2.0 Build Scoring Engine")
    parser.add_argument("--json", action="store_true", help="Output full JSON results")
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
