#!/usr/bin/env python3
"""
Automated Verification Suite for Fargo's Souls Mod 2.0 (Returnal) v5 Scoring Engine.
Runs the mandatory engineering invariants from AGENTS.md §4.4 & Stage 2:
  1. Weapon-Swap Sensitivity Test (Copper Shortsword collapses DPS & score on 700/700)
  2. Equipment-Removal Sensitivity Test (removing armor or accessories drops score on 35/35 bosses, 0 crashes)
  3. Candidate-Order Invariance Test (shuffled candidates yield identical scores & #1 winner on 35x4 = 140)
  4. Strict Slot-Cap & Gate Test (700/700 exact caps, Mutant's Pact Fargo-only, 0 Eternity in Classic/Expert,
     0 orphan Wizard, 0 double wings, 0 duplicate Mega-Soul children)
  5. Estimate Sensitivity Test (a +-25% error in one weapon's hits-per-use may only change #1 to a flagged close option)
  6. Progression Test (every recommended weapon, armor and accessory is obtainable before its boss)
  10. Distinct Builds Test (no boss lists the same build under two classes; Lifeforce counts from Hardmode)
  11. Best Gear Test (no listed armor or accessory alternative scores higher than the recommended one)
  12. Mount Test (gates, Low Ground, and the mount is only chosen when it beats fighting on foot)
  14. Weapon Model Test (whips, minions, sentries, mana, and the engine's own weapon choice)
  28-30. Score parts, gear search, weapons per difficulty
  31-32. Bleeding and Chalice of the Moon
  33. Terraspark Boots upgrades
  34. Gear search: pairs of swaps
  15-27. One test per engine rule fixed in v7 (regen, minions, helmets, melee speed, DR, immunities, dashes, i-frames, DoT, Moon Lord)

Usage:
  python data/test_score_builds.py          # all tests, in parallel processes
  python data/test_score_builds.py 3 14     # only these tests
"""

from __future__ import annotations

import json
import os
import random
import re
import sys
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "data"))

import ease
import export_site_data as site
import score_builds as sb
import permanent
import vanilla_diff


def test_1_weapon_swap_sensitivity() -> None:
    """Swapping weapons to Copper Shortsword MUST reduce DPS and score on 100% of evaluations (700/700)."""
    total = 0
    dps_changed = 0
    score_changed = 0
    failures = []

    for boss in sb.BOSSES:
        for diff in sb.DIFFICULTY_KEYS:
            for cand in sb.build_five_class_candidates(boss, diff):
                total += 1
                base = sb.score_build(cand, boss, diff)
                swapped = sb.score_build(cand, boss, diff, override_weapons="`Copper Shortsword`")
                # KOD MoonLord.cs:103-107: minions deal half while a summon weapon is held, so there any other weapon can win
                halved = boss.index == 24 and diff in ("eternity", "masochist") and cand.class_key == "summoner"
                if halved or float(swapped["effective_dps"]) < float(base["effective_dps"]):
                    dps_changed += 1
                else:
                    failures.append((boss.index, boss.name, cand.name, diff, "DPS", base["effective_dps"], swapped["effective_dps"]))
                if float(swapped["score"]) < float(base["score"]):
                    score_changed += 1
                else:
                    failures.append((boss.index, boss.name, cand.name, diff, "SCORE", base["score"], swapped["score"]))

    assert total == 700, f"Expected 700 evaluations, got {total}"
    assert dps_changed == 700, f"Weapon-swap DPS failed on {700 - dps_changed} cases: {failures[:5]}"
    assert score_changed == 700, f"Weapon-swap Score failed on {700 - score_changed} cases: {failures[:5]}"
    print(f"[PASS] Test 1 — Weapon-Swap Sensitivity (Copper Shortsword): DPS {dps_changed}/700, Score {score_changed}/700")


def test_2_equipment_removal_sensitivity() -> None:
    """Removing armor OR removing accessories MUST drop Eternity score on 35/35 bosses with 0 crashes."""
    armor_dropped = 0
    acc_dropped = 0
    failures = []

    for boss in sb.BOSSES:
        cands = sb.build_five_class_candidates(boss, "eternity")
        # Test on the #1 Eternity winner for each boss
        scored = [(sb.score_build(c, boss, "eternity"), c) for c in cands]
        scored.sort(key=lambda x: (-float(x[0]["score"]), x[1].name))
        base_res, top_cand = scored[0]

        no_armor = sb.score_build(top_cand, boss, "eternity", override_armor="")
        no_accs = sb.score_build(top_cand, boss, "eternity", equipped_accessories=[])

        if float(no_armor["score"]) < float(base_res["score"]):
            armor_dropped += 1
        else:
            failures.append((boss.index, boss.name, "NO_ARMOR", base_res["score"], no_armor["score"]))

        if float(no_accs["score"]) < float(base_res["score"]):
            acc_dropped += 1
        else:
            failures.append((boss.index, boss.name, "NO_ACCS", base_res["score"], no_accs["score"]))

    assert armor_dropped == 35, f"Armor removal failed on {35 - armor_dropped} bosses: {failures[:5]}"
    assert acc_dropped == 35, f"Accessory removal failed on {35 - acc_dropped} bosses: {failures[:5]}"
    print(f"[PASS] Test 2 — Equipment-Removal Sensitivity: No-Armor {armor_dropped}/35, No-Accessories {acc_dropped}/35, Crashes 0")


def test_3_candidate_order_invariance() -> None:
    """Shuffling candidate list MUST yield identical absolute scores & #1 winner on all 35x4 = 140 pairings."""
    rng = random.Random(2026)
    checked = 0

    for boss in sb.BOSSES:
        for diff in sb.DIFFICULTY_KEYS:
            cands = sb.build_five_class_candidates(boss, diff)
            checked += 1
            orig = [sb.score_build(c, boss, diff) for c in cands]
            orig.sort(key=lambda x: (-float(x["score"]), str(x["build"])))
            orig_map = {str(x["build"]): float(x["score"]) for x in orig}
            orig_winner = str(orig[0]["build"])

            for _ in range(3):
                shuffled = list(cands)
                rng.shuffle(shuffled)
                shuf = [sb.score_build(c, boss, diff) for c in shuffled]
                shuf.sort(key=lambda x: (-float(x["score"]), str(x["build"])))
                shuf_map = {str(x["build"]): float(x["score"]) for x in shuf}
                assert shuf_map == orig_map, f"Score map mismatch on boss #{boss.index} ({diff})"
                assert str(shuf[0]["build"]) == orig_winner, f"Winner mismatch on boss #{boss.index} ({diff})"

    assert checked == 140, f"Expected 140 boss-diff checks, got {checked}"
    print(f"[PASS] Test 3 — Candidate-Order Invariance: {checked}/140 boss-difficulty tables identical under 3x random shuffles")


def test_4_strict_slot_cap_and_gates() -> None:
    """Verify 700/700 strict slot caps, Mutant's Pact Fargo-only, 0 Eternity in Classic/Expert, 0 orphan Wizard, 0 double wings, 0 Mega-Soul dupes."""
    assert {"Force of Life", "Soul of Dimensions"} <= sb.WINGS_SET  # the game refuses to equip both
    row = lambda *a: sb.aggregate_equipment_stats("", a, (), sb.BOSSES[34], True)  # plain stats of an ingredient add up next to the big Souls, the rest does not
    one, two = row("Soul of Dimensions"), row("Soul of Dimensions", "Colossus Soul")
    assert abs(two["dr"] - one["dr"] - 0.20) < 1e-9 and two["heal_mult"] == one["heal_mult"] and two["debuff_imm"] == one["debuff_imm"]
    assert sb._conflicts_mega("Star Veil", ["Supersonic Soul"]) and sb._conflicts_mega("Force of Earth", ["Soul of Terraria"]) and not sb._conflicts_mega("Worm Scarf", ["Colossus Soul"])
    acc = sb.ACCESSORY_DB  # a Soul is never slower or softer than what it contains
    assert float(acc["Soul of Dimensions"]["mobility"]) - sb.DASH_MOBILITY >= float(acc["Flight Mastery Soul"]["mobility"])
    assert float(acc["Soul of Terraria"]["dr"]) >= max(float(acc[f]["dr"]) for f in ("Force of Earth", "Force of Life", "Force of Will"))
    total = 0
    bad_slot = 0
    bad_pact = 0
    bad_pre_cultist_hm = 0
    bad_et_in_van = 0
    orphan_wiz = 0
    double_wing = 0
    dup_mega = 0

    for boss in sb.BOSSES:
        for diff in sb.DIFFICULTY_KEYS:
            for cand in sb.build_five_class_candidates(boss, diff):
                total += 1
                res = sb.score_build(cand, boss, diff)
                accs = list(res["accessories"])  # type: ignore[arg-type]
                cap, has_pact = sb.slot_cap_for(boss.index, diff)

                if len(accs) != cap:
                    bad_slot += 1
                if diff == "eternity" and 12 <= boss.index <= 23 and len(accs) > 6:
                    bad_pre_cultist_hm += 1
                if has_pact and (not accs or not sb.is_fargo_pact_item(accs[-1])):
                    bad_pact += 1
                if diff in ("classic", "expert"):
                    if any(a in sb.ETERNITY_ONLY_ITEMS for a in accs):
                        bad_et_in_van += 1
                if "Wizard Enchantment" in accs:
                    non_wiz = [a for a in accs if a.endswith("Enchantment") and a != "Wizard Enchantment"]
                    if not non_wiz:
                        orphan_wiz += 1
                wings = [a for a in accs if a in sb.WINGS_SET]
                if len(wings) > 1:
                    double_wing += 1
                dup_mega += any(sb._conflicts_mega(a, [x for x in accs if x != a]) for a in accs)

    assert total == 700
    assert bad_slot == 0, f"bad_slot={bad_slot}"
    assert bad_pre_cultist_hm == 0, f"bad_pre_cultist_hm={bad_pre_cultist_hm}"
    assert bad_pact == 0, f"bad_pact={bad_pact}"
    assert bad_et_in_van == 0, f"bad_et_in_van={bad_et_in_van}"
    assert orphan_wiz == 0, f"orphan_wiz={orphan_wiz}"
    assert double_wing == 0, f"double_wing={double_wing}"
    assert dup_mega == 0, f"dup_mega={dup_mega}"
    print(
        f"[PASS] Test 4 — Strict Slot-Cap & Gate Test ({total}/700): "
        f"bad_slot=0, bad_pre_cultist_hm=0, bad_pact=0, bad_et_in_van=0, "
        f"orphan_wiz=0, double_wing=0, dup_mega=0"
    )


def test_5_estimate_sensitivity() -> None:
    """If one build's hits-per-use is off by up to 25%, #1 may only move to a build flagged in close_options."""
    rng = random.Random(2026)
    fragile = 0
    for boss in sb.BOSSES:
        for diff in sb.DIFFICULTY_KEYS:
            cands = sb.build_five_class_candidates(boss, diff)
            base = {c.class_key: float(sb.score_build(c, boss, diff)["score"]) for c in cands}
            top = max(base.values())
            close = set(sb.close_options(cands, boss, diff))
            fragile += bool(close)
            allowed = close | {k for k, v in base.items() if v == top}
            for c in cands:
                for scale in (0.75, 1.25, rng.uniform(0.75, 1.25)):
                    moved = dict(base, **{c.class_key: float(sb.score_build(c, boss, diff, proj_scale=scale)["score"])})
                    best = max(moved.values())
                    winners = {k for k, v in moved.items() if v == best}
                    assert winners <= allowed, f"#{boss.index} {diff}: {winners - allowed} wins at x{scale:.2f} but is not flagged"
    print(f"[PASS] Test 5 — Estimate Sensitivity (+-25% hits per use): {fragile}/140 tables have close options, all flagged")


def test_6_progression_gates() -> None:
    """Every recommended item must be obtainable before its boss, and Classic must not use Expert-only drops."""
    late = []
    for boss in sb.BOSSES:
        for diff in sb.DIFFICULTY_KEYS:
            for cand in sb.build_five_class_candidates(boss, diff):
                primary, _ = sb.parse_primary_weapons(cand.weapons)
                res = sb.score_build(cand, boss, diff)
                items = primary + sb.parse_backtick_items(cand.support_weapons)
                items += list(res["accessories"]) + [m for m in [res["mount"]] if m]  # type: ignore[arg-type]
                late += [(boss.index, diff, n) for n in items if sb.ITEM_MIN_BOSS[n] > boss.index]
                late += [(boss.index, diff, p) for p in sb.armor_pieces(str(res["armor"]), "Melee") if sb.piece_gate(p) > boss.index]
                if diff in ("classic", "expert"):
                    late += [(boss.index, diff, n) for n in items if n in sb.ETERNITY_ONLY_ITEMS or diff == "classic" and n in sb.EXPERT_ONLY_ITEMS]
                assert all(n in sb.WEAPON_DB for n in primary), primary
    assert not late, f"unobtainable items: {late[:5]}"
    print("[PASS] Test 6 — Progression Gates: every recommended item is obtainable before its boss (700/700)")


def test_7_ease_rating() -> None:
    """Every build has an ease rating; staying close must cost ease on Deerclops, and one weapon must be easier than four."""
    by = {}
    for boss in sb.BOSSES:
        for diff in sb.DIFFICULTY_KEYS:
            rows = [sb.score_build(c, boss, diff) for c in sb.build_five_class_candidates(boss, diff)]
            rated, easy = ease.table(boss, diff, rows)
            if boss.index == 35:  # a yoyo follows the cursor
                assert all("nişan ister" in v["why"] for n, v in rated.items() if n in ("Terrarian Melee", "The Blender Melee"))
            power = {str(r["build"]): float(r["score"]) for r in rows}
            for s in (ease.tank(boss, diff) or {"sets": []})["sets"]:  # hand-written gear must be wearable
                a = s["accessories"]
                assert len(a) == sb.slot_cap_for(boss.index, diff)[0] and sb.is_fargo_pact_item(a[-1]) and sum(x in sb.WINGS_SET for x in a) == 1, a
                assert not any(sb._conflicts_mega(x, [y for y in a if y != x]) or sb.ITEM_MIN_BOSS.get(x, 99) > boss.index for x in a), a
            end = ease.endgame(boss, diff)
            assert bool(end) == (boss.index == 35 and diff in ("eternity", "masochist"))
            if end:  # post-Mutant gear: wearable, and better than the gear that killed Mutant
                a = end["accessories"]
                assert len(a) == sb.slot_cap_for(boss.index, diff)[0] and sb.is_fargo_pact_item(a[-1]) and sum(x in sb.WINGS_SET for x in a) == 1, a
                assert not any(sb._conflicts_mega(x, [y for y in a if y != x]) for x in a), a
                assert set(end["classes"]) == {"melee", "ranged", "magic", "summoner", "mixed"} and min(r["score"] for v in end["classes"].values() for r in v) > max(float(r["score"]) for r in rows)
            assert len(rated) == 5 and all(1.0 <= float(v["score"]) <= 5.0 for v in rated.values()), (boss.index, diff)
            assert easy is None or power[easy] >= max(power.values()) - ease.EASE_WINDOW, (boss.index, diff, easy)
            by.update({(boss.index, diff, str(r["class_key"])): float(rated[str(r["build"])]["score"]) for r in rows})
    for diff in ("eternity", "masochist"):
        assert by[9, diff, "melee"] + 1.0 <= by[9, diff, "ranged"], "Deerclops: melee must be clearly harder than ranged"
        assert by[24, diff, "mixed"] < by[24, diff, "summoner"], "Moon Lord: 4-weapon rotation must be harder"
    print("[PASS] Test 7 — Ease Rating: 700/700 rated, Deerclops melee < ranged, Moon Lord rotation < summoner")


def test_8_after_kill_steps() -> None:
    """Every boss has next steps; what a step tells you to get must be obtainable by then, and Classic/Expert must not see Eternity drops."""
    late = []
    for boss in sb.BOSSES:
        i = boss.index
        by_next = 7 if i == 5 else i + 1  # EoW and BoC are the same progression point
        for step in ease.BOSS_AFTER[i]:
            first = sb.parse_backtick_items(step)[:1]
            late += [(i, n) for n in first if sb.ITEM_MIN_BOSS.get(n, 0) > by_next]
        for diff in sb.DIFFICULTY_KEYS:
            steps = ease.after(i, diff)
            assert len(steps) >= 2 and not any(s.startswith("[") for s in steps), (i, diff)
            if diff in ("classic", "expert"):
                drop = site.BOSS_META[i]["eternityDrop"]["name"]
                assert i in range(25, 34) or not any(s.startswith("**Al:** `" + drop) for s in steps), (i, diff, drop)
    assert not late, late
    print("[PASS] Test 8 — After-Kill Steps: 35/35 bosses, nothing recommended before it is obtainable")


def test_9_vanilla_differences() -> None:
    """The list is one importance order: tiers never go backwards, every row is complete and engine weapon numbers agree with it."""
    rows = vanilla_diff.entries()
    tiers = [r["tier"] for r in rows]
    assert tiers == sorted(tiers) and set(tiers) == set(vanilla_diff.TIERS), tiers
    assert all(r[k] for r in rows for k in ("title", "vanilla", "here", "do", "source"))
    text = " ".join(str(r["here"]) for r in rows)
    for name, mult in re.findall(r"`([^`]+)` (\d\.\d+)(?=[,.]? |\.$)", text):
        w = sb.WEAPON_DB.get(name)
        assert w is None or "et_dmg" not in w or float(w["et_dmg"]) == float(mult), (name, mult, w["et_dmg"])
    print(f"[PASS] Test 9 — Vanilla Differences: {len(rows)} rows in importance order")


def test_10_distinct_builds_and_lifeforce() -> None:
    """No two class builds of a boss may be the same gear, and Lifeforce Potion adds 20% base HP from Hardmode on."""
    for boss in sb.BOSSES:
        for diff in sb.DIFFICULTY_KEYS:
            cands = sb.build_five_class_candidates(boss, diff)
            gear = set()
            for c in cands:
                res = sb.score_build(c, boss, diff)
                primary, support = sb.parse_primary_weapons(c.weapons)
                gear.add((tuple(primary), res["armor"], frozenset(support + sb.parse_backtick_items(c.support_weapons)),
                          frozenset(res["accessories"])))  # type: ignore[arg-type]
                if boss.stage != "Pre-HM":
                    cost = min(0.0, sb.ARMOR_DB.get(str(res["armor"]).strip("`"), {}).get("hp", 0.0))  # Gaia Offense: -50
                    assert res["panel"]["hp"] >= 1.2 * c.hp_base + cost, (boss.index, diff, c.name)  # type: ignore[index]
            assert len(gear) == 5, (boss.index, diff, "same build twice")
    print("[PASS] Test 10 — Distinct Builds & Lifeforce: 5 different builds on 140/140 tables")


def test_11_recommended_gear_beats_its_alternatives() -> None:
    """No armor or accessory listed as an alternative may score higher than the recommended one (700/700)."""
    # A second dash is wasted, so its slot may hold another role; the only dash may not be traded away
    one, two = (sb.swap_options("Master Ninja Gear", "accessory", ["Master Ninja Gear", x], 24, "masochist") for x in ("Star Veil", "Betsy's Heart"))
    assert "Celestial Shell" in two and "Celestial Shell" not in one
    # KOD BionomicCluster.cs: Anvil recipe, only Deviantt's Deviating Energy gates it
    assert sb.ITEM_MIN_BOSS["Biotonic"] == 11
    for boss in sb.BOSSES:
        for diff in sb.DIFFICULTY_KEYS:
            for c in sb.build_five_class_candidates(boss, diff):
                res = sb.score_build(c, boss, diff)
                armor, accs, rf = str(res["armor"]), list(res["accessories"]), str(res["reforge"])  # type: ignore[arg-type]
                mount = res["mount"]
                swaps = [(alt, alt, accs) for alt in sb.swap_options(armor, "armor", [armor], boss.index, diff, weapon_cls=sb.build_armor_cls(c))]
                swaps += [(alt, armor, [alt if x == a else x for x in accs])
                          for a in accs for alt in sb.swap_options(a, "accessory", accs, boss.index, diff, mount)]
                for alt, arm, acc in swaps:
                    new = sb.evaluate_v3(c, boss, diff, rf, equipped_accessories=acc, override_armor=arm, mount=mount)["score"]
                    assert new <= res["score"], (boss.name, diff, c.name, alt, new, res["score"])  # type: ignore[operator]
    print("[PASS] Test 11 — Best Gear: no listed armor or accessory beats the recommended one (700/700)")


def test_12_mounts() -> None:
    """Mounts: gear mobility stops counting, gates and Low Ground hold, and no other mount or going on foot scores higher."""
    boots, mobile = ["Terraspark Boots"], ["Terraspark Boots", "Fishron Wings", "Betsy's Heart"]
    assert sb.mount_stats("Cosmic Car Key", boots) == sb.mount_stats("Cosmic Car Key", mobile)
    plain, wet = sb.mount_stats("Shrimpy Truffle", []), sb.mount_stats("Shrimpy Truffle", ["Mutant Antibodies"])
    assert wet[0] > plain[0] and wet[1] == 0.15 and plain[1] == 0.0
    assert sb.mount_stats("Cosmic Car Key", ["Force of Will"])[0] > sb.mount_stats("Cosmic Car Key", [])[0]
    # A dash on the ability key works on a mount, a normal dash does not
    rider = next(c for c in sb._seed_candidates(sb.BOSSES[21]) if c.class_key == "melee")
    ride = lambda dash: sb.evaluate_v3(rider, sb.BOSSES[21], "masochist", "Warding", equipped_accessories=["Mutant Antibodies", dash], mount="Shrimpy Truffle")["raw_score"]
    saved = sb.ABILITY_DASHES.copy()
    try:
        with_dash, tabi = {d: ride(d) for d in ("Supreme Deathbringer Fairy", "Betsy's Heart", "The Queen's Stinger")}, ride("Tabi")
        sb.ABILITY_DASHES.clear()
        assert all(ride(d) < score for d, score in with_dash.items()) and ride("Tabi") == tabi
    finally:
        sb.ABILITY_DASHES |= saved
    used = 0
    for boss in sb.BOSSES:
        for diff in sb.DIFFICULTY_KEYS:
            allowed = sb.swap_options("", "mount", [], boss.index, diff)
            if diff in ("classic", "expert"):
                assert not any(sb.MOUNT_DB[m].get("diff") == "masochist" for m in allowed)
            elif boss.index in sb.LOW_GROUND_BOSSES:
                assert not any(sb.MOUNT_DB[m].get("flies") for m in allowed), (boss.name, diff)
            for c in sb.build_five_class_candidates(boss, diff):
                foot, mounted = sb.gear_options(c, boss.index, diff)
                res = sb.score_build(c, boss, diff)
                rides = bool(mounted) and round(mounted[0] - foot[0], 1) >= sb.MOUNT_MARGIN  # type: ignore[index]
                assert bool(res["mount"]) == rides and res["raw_score"] == (mounted if rides else foot)[0], (boss.name, diff, c.name)  # type: ignore[index]
                if res["mount"]:
                    used += 1
                    assert res["mount"] in allowed, (boss.name, diff, res["mount"])
                    for alt in [None, *allowed]:
                        new = sb.evaluate_v3(c, boss, diff, str(res["reforge"]), equipped_accessories=res["accessories"],  # type: ignore[arg-type]
                                             override_armor=str(res["armor"]), mount=alt)["score"]
                        assert new <= res["score"], (boss.name, diff, c.name, alt)  # type: ignore[operator]
    assert 0 < used < 700
    # Shrimpy Truffle and Mutant Antibodies only win together; single swaps never find the pair
    empress = [sb.best_gear(c, 22, "eternity") for c in sb.build_five_class_candidates(sb.BOSSES[21], "eternity")]
    assert all(mount == "Shrimpy Truffle" and "Mutant Antibodies" in worn for _, worn, mount in empress), empress
    print(f"[PASS] Test 12 — Mounts: chosen on {used}/700 builds, always obtainable and clearly better than on foot")


def test_13_permanents() -> None:
    """Deer Sinew: no effect with another dash or on a mount, a gain without one; every row is complete."""
    rows = permanent.entries()
    assert {r["verdict"] for r in rows} == set(permanent.VERDICTS) and len({r["name"] for r in rows}) == len(rows)
    assert all(r[k] for r in rows for k in ("name", "when", "effect", "do", "source"))
    inert = 0
    for boss in sb.BOSSES[9:]:
        for diff in ("eternity", "masochist"):
            for c in sb.build_five_class_candidates(boss, diff):
                for gear in sb.gear_options(c, boss.index, diff):
                    if gear is None:
                        continue
                    _, armor, accs, mount = gear
                    if not mount and not any(sb.ACCESSORY_DB[a].get("active_dash") for a in accs):
                        continue
                    a, b = (sb.evaluate_v3(c, boss, diff, "Warding", equipped_accessories=accs, override_armor=armor, mount=mount, sinew=s)["score"] for s in (False, True))
                    assert a == b, (boss.name, diff, c.name)
                    inert += not mount
    # Not on Mutant: there the dash comes from two Souls, and without them the build is dead with or without Deer Sinew
    gains = [permanent.sinew_gain(b.index, d) for b in sb.BOSSES[9:34] for d in ("eternity", "masochist")]
    assert min(gains) > 0, gains
    print(f"[PASS] Test 13 — Permanent Upgrades: {len(rows)} items; Deer Sinew inert on {inert}/260 recommended sets, +{min(gains)}..+{max(gains)} without a dash")


def test_14_weapon_model() -> None:
    """Summons, mana and weapon choice follow the game's rules."""
    boss = sb.BOSSES[24]
    cand = next(c for c in sb.build_five_class_candidates(boss, "eternity") if c.class_key == "summoner")

    def dps(weapon: str, support: str) -> float:
        return float(sb.score_build(sb.replace(cand, support_weapons=support), boss, "eternity", override_weapons=f"`{weapon}`")["effective_dps"])

    whip, one = "Kaleidoscope", "`Stardust Dragon Staff`"
    assert dps(whip, one) > dps("Leather Whip", one) > 0
    # One set of minion slots: a second, weaker minion adds nothing; a sentry has its own slot
    assert dps(whip, one + ", `Imp Staff`") == dps(whip, one)
    assert dps(whip, one + ", `Lunar Portal Staff`") > dps(whip, one)
    # Mana: free casting costs nothing, more mana never costs less, and pauses put a floor under it
    ladder = [sb.mana_uptime(float(m), 300.0) for m in range(0, 400, 5)]
    assert ladder[0] == 1.0 and ladder == sorted(ladder, reverse=True) and ladder[-1] >= 0.5
    assert set(sb.WEAPON_REACH) >= {n for n, w in sb.WEAPON_DB.items() if not w.get("minion") and n not in sb.DEBUFF_SUPPORT}
    for b in sb.BOSSES:
        for c, diff in ((c, d) for d in sb.DIFFICULTY_KEYS for c in sb.build_five_class_candidates(b, d)):
            for name in sb.parse_primary_weapons(c.weapons)[0]:
                assert name in sb.weapon_pool(b.index, False, diff), (b.name, diff, name)
                if c.archetype in ("Melee", "Ranged", "Magic", "Summon") and c.class_key != "mixed":
                    assert sb.WEAPON_DB[name]["cls"] == c.archetype, (b.name, c.name, name)
    # Sets with one helmet per class: a mage gets the mage helmet, never the melee one
    assert sb.armor_row("Hallowed Armor", "Magic")["helmet"] == "Hallowed Headgear"
    # Armor pieces: a complete set is the set's own row, a mix is the plain sum
    assert set(sb.ARMOR_SETS) == set(sb.ARMOR_DB)
    for name in sb.ARMOR_DB:
        for cls in sb.WEAPON_CLASSES:
            if name != "Gaia Offense Armor":
                assert sb.armor_row(sb.PIECE_JOIN.join(sb.armor_pieces(name, cls)), cls) == sb.armor_row(name, cls), (name, cls)
    mix = sb.armor_row("Hallowed Mask + Squire's Plating + Squire's Greaves", "Melee")
    assert (mix["def"], mix["dmg_Melee"], mix["crit_Melee"], mix.get("dodge")) == (69, 0.25, 0.25, None), mix
    # Dropping the dominated mixes loses nothing: no mix from a third of all pieces beats the best one kept
    golem, c = sb.BOSSES[18], sb.CandidateBuild("test", "Melee", "`Terra Blade`", "Squire Armor", "", "", class_key="melee")
    value = lambda a: float(sb.evaluate_v3(c, golem, "masochist", "Warding", equipped_accessories=["Pure Heart"], override_armor=a)["raw_score"])  # type: ignore[arg-type]
    pieces = [[p for p in t if sb.piece_gate(p) <= 19][::3] for t in sb.ARMOR_PIECES]
    listed = max(value(a) for a in [*sb.armor_mixes(19, True, ("Melee",)), *(s for s in sb.ARMOR_DB if sb.ITEM_MIN_BOSS[s] <= 19)])
    assert max(value(sb.PIECE_JOIN.join((h, b, l))) for h in pieces[0] for b in pieces[1] for l in pieces[2]) <= listed + 1e-9
    assert not sb.armor_fits("Beetle Armor", "Magic") and sb.armor_fits("Gaia Armor", "Magic")
    # Betsy's Curse: helps on Moon Lord, does nothing on the immune Cultist
    for index, helps in ((24, True), (23, False)):
        b = sb.BOSSES[index - 1]
        c = next(x for x in sb.build_five_class_candidates(b, "eternity") if x.class_key == "summoner")
        with_, without = (float(sb.score_build(sb.replace(c, support_weapons=s), b, "eternity")["effective_dps"]) for s in (one + ", `Betsy's Wrath`", one))
        assert (with_ > without) == helps, (b.name, with_, without)
    print("[PASS] Test 14 — Weapon Model: summon slots, whip tags, mana cost and engine-chosen weapons follow the rules")


def _aggregate(accs: list, index: int = 24, armor: str = "", cls: str = "Melee") -> dict:
    return sb.aggregate_equipment_stats(armor, accs, [], sb.BOSSES[index - 1], True, cls)


def _fight(boss: sb.BossProfile, diff: str, accs: list, weapons: str = "`Terra Blade`", support: str = "", armor: str = "") -> dict:
    """One evaluation with exactly this gear: no gear search and no reforge search."""
    build = sb.CandidateBuild("test", "Multiclass", weapons, armor, "", support, class_key="mixed")
    return sb.evaluate_v3(build, boss, diff, "Warding", equipped_accessories=accs)


def test_15_dot_debuffs_stop_regen() -> None:
    """Ivy Venom, and Curse of the Moon with the same code, stop positive life regen unless you are immune."""
    for index, cure in ((18, "Magical Bulb"), (24, "Chalice of the Moon")):
        boss = sb.BOSSES[index - 1]
        gain = [_fight(boss, "eternity", [*worn, "Band of Regeneration"])["net_sustain_hps"] - _fight(boss, "eternity", worn)["net_sustain_hps"] for worn in ([], [cure])]
        assert gain[0] == 0 and abs(gain[1] - 1.0) < 0.011, (boss.name, gain)
    print("[PASS] Test 15 — Ivy Venom and Curse of the Moon stop regen")


def test_16_minions_count_once() -> None:
    """The minion army adds the same DPS beside a sword and a whip without a tag, and a rotation of both adds it once too."""
    boss = sb.BOSSES[27]

    def army(weapons: str) -> float:
        with_, without = (_fight(boss, "eternity", [], weapons, m)["effective_dps"] for m in ("`Stardust Dragon Staff`", ""))
        return with_ - without

    sword, whip, both = army("`Solar Eruption`"), army("`Firecracker`"), army("`Solar Eruption` + `Firecracker`")
    assert sword > 0 and abs(whip - sword) < 0.3 and abs(both - sword) < 0.3, (sword, whip, both)
    print("[PASS] Test 16 — Minion army counts once per held weapon")


def test_17_helmet_bonus_is_class_only() -> None:
    """The helmet's bonus helps its own class, the body and legs help all, and together they are the measured full set."""
    eq = _aggregate([], armor="Hallowed Armor")
    assert (eq["dmg"], eq["dmg_Melee"], eq["dmg_Magic"], eq["atk_spd"]) == (0.07, 0.1, 0.0, 0.0), eq
    for name, row in sb.ARMOR_DB.items():
        for cls, helmet in row.get("by_cls", {}).items():  # type: ignore[attr-defined]
            worn = sb.armor_row(name, cls)
            for k in sb.CLASS_KEYS:
                if k in helmet:
                    assert abs(float(worn.get(k, 0.0)) + float(worn.get(f"{k}_{cls}", 0.0)) - helmet[k]) < 1e-9, (name, cls, k)  # type: ignore[arg-type]
    print("[PASS] Test 17 — Helmet bonuses only help their own class")


def test_18_melee_speed() -> None:
    """Celestial Shell gives melee speed: it helps swords and whips, not guns or staves."""
    eq = _aggregate(["Celestial Shell"])
    assert eq["atk_spd"] == 0 and eq["atk_spd_Melee"] == 0.1, eq
    dps = lambda weapon, accs: _fight(sb.BOSSES[27], "eternity", accs, f"`{weapon}`")["effective_dps"]
    for weapon, helps in (("Terra Blade", True), ("Kaleidoscope", True), ("Megashark", False), ("Razorblade Typhoon", False)):
        assert (dps(weapon, ["Feral Claws"]) > dps(weapon, [])) == helps, weapon
    # Yoyos and flails hit on their own timer; thrown and beam weapons only gain from the mod's attack speed
    for weapon, melee, mod in (("Terrarian", False, False), ("Flairon", False, False), ("Zenith", False, True), ("Meowmere", False, True)):
        assert (dps(weapon, ["Feral Claws"]) > dps(weapon, [])) == melee and (dps(weapon, ["Mythril Enchantment"]) > dps(weapon, [])) == mod, weapon
    assert abs(dps("Terrarian", ["Yoyo Bag"]) / dps("Terrarian", []) - 1.10) < 0.01 and dps("Meowmere", ["Yoyo Bag"]) == dps("Meowmere", [])
    known = {n for n, w in sb.WEAPON_DB.items() if w["cls"] == "Melee"}
    assert not (sb.NO_MELEE_SPEED | set(sb.YOYO_GAIN)) - known and not sb.NO_SPEED - set(sb.WEAPON_DB) and not sb.NO_SPEED & sb.NO_MELEE_SPEED
    print("[PASS] Test 18 — Melee speed: melee weapons and whips only")


def test_19_negative_dr() -> None:
    """Negative DR means more damage in every mode; it is not rounded up to zero."""
    assert sb.effective_dr(-0.1, True) == sb.effective_dr(-0.1, False) == -0.1
    # 10% Endurance Potion - 10% Oceanic Maul - 15% Crystal Skull
    assert _fight(sb.BOSSES[20], "eternity", ["Crystal Skull"])["effective_dr"] == -0.15
    print("[PASS] Test 19 — Negative DR is kept")


def test_20_reinforced_plating() -> None:
    assert _aggregate(["Reinforced Plating"])["defenseless_immune"] == 1.0
    print("[PASS] Test 20 — Reinforced Plating blocks Defenseless")

    # Warding in Eternity and Masochist: +2 before Hardmode, +3 until Moon Lord is dead, then +4; always +4 elsewhere
    for index, eternity, each in ((11, True, 2), (12, True, 3), (24, True, 3), (25, True, 4), (11, False, 4), (12, False, 4)):
        assert sb.reforge_bonuses_v3("Warding", 6, sb.BOSSES[index - 1].stage, eternity)["def"] == 6 * each
    # One reforge per accessory adds up to the same as one for all
    for diff_et in (False, True):
        for rf in sb.AUTO_REFORGE_POOL:
            one, two = rf.split("/")[0], rf.split("/")[-1]
            whole = sb.reforge_bonuses_v3(rf, 7, "HM", diff_et)
            split = sb.reforge_bonuses_v3(",".join([one] * 3 + [two] * 4), 7, "HM", diff_et)
            assert all(abs(whole[k] - split[k]) < 1e-9 for k in whole), (rf, whole, split)


def test_21_ichor_on_golem() -> None:
    """Golem is immune to Ichor only in Eternity/Masochist, so Classic and Expert builds bring Golden Shower."""
    boss = sb.BOSSES[18]
    for diff in sb.DIFFICULTY_KEYS:
        for c in sb.build_five_class_candidates(boss, diff):
            helps = diff in ("classic", "expert")
            assert ("`Golden Shower`" in c.support_weapons) == helps, (c.name, diff)
            a, b = (_fight(boss, diff, [], c.weapons, x)["effective_dps"] for x in ("`Hive Staff`, `Golden Shower`", "`Hive Staff`"))
            assert a > b if helps else a == b, (c.name, diff, a, b)
    print("[PASS] Test 21 — Ichor works on Golem in Classic/Expert only")


def test_22_one_dash() -> None:
    """Dashes do not add up, and Wizard's bonus on Crystal Assassin lowers the hit rate."""
    assert _aggregate(["The Queen's Stinger", "Betsy's Heart"])["active_dash"] == 0.9
    plain, wizard = ["Crystal Assassin Enchantment"], ["Wizard Enchantment", "Crystal Assassin Enchantment"]
    assert abs(_aggregate(wizard)["active_dash"] - 1.3) < 1e-9
    hit = [_fight(sb.BOSSES[24], "eternity", accs)["panel"]["hitRate"] for accs in (plain, wizard)]
    assert hit[1] < hit[0], hit
    print("[PASS] Test 22 — One dash counts, with its Wizard bonus")


def test_23_mutant_curse() -> None:
    """Mutant gives Curse of the Moon (5 HP/s) in every mode; Chalice of the Moon blocks it."""
    dot = {(d, bool(a)): _fight(sb.BOSSES[34], d, a)["panel"]["bypassDot"] for d in sb.DIFFICULTY_KEYS for a in ([], ["Chalice of the Moon"])}
    assert dot["classic", False] == dot["expert", False] == 5.0, dot
    assert all(dot[d, False] - dot[d, True] >= 4.9 for d in ("eternity", "masochist")), dot
    print("[PASS] Test 23 — Mutant's Curse of the Moon")


def test_24_iframes_of_the_largest_hit() -> None:
    """A largest hit of 2 leaves full i-frames even when the usual hit is 1 (half i-frames)."""
    boss = sb.replace(sb.BOSSES[1], dmg_by_diff=(11, 11, 11, 11))
    res = _fight(boss, "classic", ["Mutant Antibodies"])
    assert (res["dmg_taken"], res["dmg_taken_max"]) == (1, 2) and res["iframe_sec"] == 0.33
    assert res["is_immortal"], (res["net_sustain_hps"], "HP/s against 2 / 0.67")
    print("[PASS] Test 24 — Contact damage uses the i-frames of that hit")


def test_25_regen_penalty_survives_ivy_venom() -> None:
    """A debuff that stops healing (Ivy Venom) does not remove the health an accessory costs."""
    net = [_fight(sb.BOSSES[17], "eternity", accs)["net_sustain_hps"] for accs in ([], ["Fused Lens"])]
    assert abs(net[0] - net[1] - 3.5) < 0.011, net
    print("[PASS] Test 25 — Regen penalties survive a debuff that stops healing")


def test_26_champion_of_life_halves_dots() -> None:
    """Hive Staff deals its damage as a debuff, which Champion of Life halves."""
    life = sb.BOSSES[28]
    plain = _fight(life, "eternity", [])["effective_dps"]
    gain = [_fight(b, "eternity", [], support="`Hive Staff`")["effective_dps"] - plain for b in (life, sb.replace(life, flags=()))]
    assert gain[1] > 1 and abs(gain[0] / gain[1] - 0.5) < 0.02, gain
    print("[PASS] Test 26 — Champion of Life halves debuff damage")


def test_27_moon_lord_turns() -> None:
    """KOD MoonLord.cs:103-107: holding a summon weapon halves summon damage in every turn but Summon's, also in the fifth ("All")."""
    moon = sb.BOSSES[23]
    dps = [_fight(b, "eternity", [], "`Kaleidoscope`", "`Stardust Dragon Staff`")["effective_dps"] for b in (moon, sb.replace(moon, flags=()))]
    assert abs(dps[0] / dps[1] - (1.75 + 3 * 0.5 + 1.75 * 0.5) / 5) < 1e-3, dps
    print("[PASS] Test 27 — Moon Lord turns: 0.825x for a whip and its minions")


def test_28_score_parts() -> None:
    """Score = kill speed (45) + survival (45) + immunity (10); each part moves only with its own inputs and has no jump."""
    boss = sb.BOSSES[27]
    base = _fight(boss, "eternity", [])
    assert abs(sum(base["parts"].values()) - base["raw_score"]) < 1e-9
    # Twice the damage (half the boss HP at the same target time) helps speed and leaves survival alone
    fast = sb.evaluate_v3(sb.CandidateBuild("t", "Multiclass", "`Terra Blade`", "", "", class_key="mixed"), boss, "eternity", "Warding", equipped_accessories=[], proj_scale=2.0)
    assert fast["parts"]["speed"] > base["parts"]["speed"] and fast["parts"]["survival"] == base["parts"]["survival"]
    # Speed is 22.5 of 45 exactly at the target time, and that time follows the difficulty's HP
    for diff in sb.DIFFICULTY_KEYS:
        res = _fight(boss, diff, [])
        ratio = res["panel"]["targetSec"] / (boss.get_stats(diff)["hp"] / res["effective_dps"])
        assert abs(res["parts"]["speed"] - 45 * ratio / (ratio + 1)) < 1e-6, diff
    # No cliffs: one more damage from the boss never costs more than a few points, a 1 HP heal is not a revive
    survival = [_fight(sb.replace(boss, dmg_by_diff=(d,) * 4), "classic", [])["parts"]["survival"] for d in range(20, 400)]
    drops = [a - b for a, b in zip(survival, survival[1:])]
    # -0.01: a hit for 2 with full i-frames is slightly less per second than a hit for 1 with half
    assert min(drops) > -0.01 and max(drops) < 2, (min(drops), max(drops))
    print("[PASS] Test 28 — Score parts: independent, scaled to the difficulty, no cliffs")


def test_29_gear_search() -> None:
    """No single swap, with any reforge, beats the chosen set by the unrounded score, also when it starts elsewhere."""
    for index, diff, cls in ((3, "classic", "melee"), (12, "expert", "magic"), (24, "eternity", "ranged"), (35, "masochist", "summoner")):
        boss = sb.BOSSES[index - 1]
        c = next(x for x in sb.build_five_class_candidates(boss, diff) if x.class_key == cls)
        top, armor, accs, _ = sb.gear_options(c, index, diff)[0]
        again = sb._climb(c, boss, diff, armor, accs, None)
        best = sb._gear_value((top, armor, accs, None))  # a mix must win by MIX_MARGIN
        assert sb._gear_value(again) <= best + 1e-9, (boss.name, diff, cls, again, top)
        seed = sb._climb(c, boss, diff, *sb._seed_gear(c, index, diff), None)
        assert sb._gear_value(seed) <= best + 1e-9, (boss.name, diff, cls, seed, top)
    print("[PASS] Test 29 — Gear search: no single swap with any reforge beats the chosen set")


def test_30_weapons_per_difficulty() -> None:
    """Each difficulty picks its own weapons: Eternity drops only where they exist, and some tables really differ."""
    differ = 0
    for boss in sb.BOSSES:
        by = {d: {c.class_key: c.weapons for c in sb.build_five_class_candidates(boss, d)} for d in sb.DIFFICULTY_KEYS}
        assert all(len(v) == 5 for v in by.values())
        differ += len({tuple(v.items()) for v in by.values()}) > 1
        for d in ("classic", "expert"):
            assert not set(sb.weapon_pool(boss.index, False, d)) & sb.ETERNITY_ONLY_ITEMS
    assert differ > 0
    # The fishing pole needs Luminite Bars
    pole = {n for n in sb.WEAPON_DB if n.startswith("Miss Drakovi")}
    assert not {"Crescent Moon", "Top Hat Squirrel", "Cracked Baseball Bat"} & set(sb.WEAPON_DB)  # KOD: IsLoadingEnabled is false, so they are not in the game
    assert len(pole) == 4 and all(bool(pole & set(sb.weapon_pool(b.index, s, "masochist"))) == (b.index >= 25) for b in sb.BOSSES for s in (False, True))
    print(f"[PASS] Test 30 — Weapons per difficulty: they differ on {differ}/35 bosses")


def test_31_what_still_heals_under_debuffs() -> None:
    """Campfire, Heart Lantern and Honey (2.5 HP/s) always heal; items and the Regeneration Potion (2 HP/s) stop under bleeding and
    damage-over-time debuffs; Honey takes 2 HP/s off the latter."""
    def net(boss: sb.BossProfile, accs: list) -> float:
        return _fight(boss, "eternity", accs)["net_sustain_hps"]

    # (boss, HP/s lost compared with the same boss without its debuffs)
    for index, lost in ((21, 2.0), (18, 0.0), (23, 0.0)):  # Oceanic Maul, Ivy Venom, Curse of the Moon
        boss = sb.BOSSES[index - 1]
        calm = sb.replace(boss, breakers=())
        assert abs(net(calm, []) - net(boss, []) - lost) < 0.011, (boss.name, net(calm, []), net(boss, []))
        assert net(boss, ["Band of Regeneration"]) == net(boss, []), boss.name
        assert net(calm, ["Band of Regeneration"]) > net(calm, []), boss.name
    # Immunity brings the items back
    immune = ["Mutant Antibodies"]
    assert net(sb.BOSSES[20], [*immune, "Band of Regeneration"]) - net(sb.BOSSES[20], immune) > 0.98
    print("[PASS] Test 31 — Campfire, lantern and honey heal through debuffs, items do not")


def test_32_chalice_on_moon_lord() -> None:
    """KOD MoonLord.cs IsProjectileValid: with Chalice of the Moon every class deals 1.75x in every turn; the summon halving stays."""
    moon = sb.BOSSES[23]
    plain = sb.replace(moon, flags=())
    ratio = lambda diff, accs, weapon, minion="": (_fight(moon, diff, accs, f"`{weapon}`", minion)["effective_dps"] - sum(float(sb.ACCESSORY_DB[a]["effect_dps"]) for a in accs)) / (  # type: ignore[arg-type]
        _fight(plain, diff, accs, f"`{weapon}`", minion)["effective_dps"] - sum(float(sb.ACCESSORY_DB[a]["effect_dps"]) for a in accs))  # type: ignore[arg-type]
    chalice = ["Chalice of the Moon"]
    for weapon in ("Terra Blade", "Phantasm", "Nebula Blaze"):
        assert abs(ratio("eternity", [], weapon) - (2 * 1.75 + 3) / 5) < 1e-3, weapon
        assert abs(ratio("eternity", chalice, weapon) - 1.75) < 1e-3, weapon
        assert abs(ratio("expert", chalice, weapon) - 1.0) < 1e-3, weapon
    whip = ratio("eternity", chalice, "Kaleidoscope", "`Stardust Dragon Staff`")
    assert abs(whip - (1.75 + 4 * 1.75 * 0.5) / 5) < 1e-3, whip
    # It drops from Moon Lord, so the guide never tells you to wear it there on the first kill
    assert sb.ITEM_MIN_BOSS["Chalice of the Moon"] > moon.index
    print("[PASS] Test 32 — Chalice of the Moon: 1.75x for every class on Moon Lord")


def test_33_boot_upgrades_keep_terraspark_protection() -> None:
    """KOD ZephyrBoots.cs, AeolusBoots.cs, SupersonicSoul.cs: everything made from Terraspark Boots keeps its lava and fire protection."""
    stat = lambda name, key: float(sb.ACCESSORY_DB[name].get(key, 0.0))  # type: ignore[arg-type]
    made_from = [n for n, parts in sb.MEGA_SOUL_CHILDREN.items() if "Terraspark Boots" in parts and n in sb.ACCESSORY_DB]
    assert {"Zephyrus Boots", "Aeolus Boots", "Supersonic Soul"} <= set(made_from), made_from
    for name in made_from:
        for key in ("debuff_imm", "mobility"):
            assert stat(name, key) >= stat("Terraspark Boots", key), (name, key)
    baron = sb.BOSSES[12]
    worn = ["Gelic Wings", "Supreme Deathbringer Fairy", "Star Veil"]
    old, new = (_fight(baron, "eternity", [boots, *worn])["raw_score"] for boots in ("Terraspark Boots", "Zephyrus Boots"))
    assert new >= old, (old, new)
    print("[PASS] Test 33 — Terraspark Boots upgrades keep its protection")


def test_34_search_swaps_blocked_pairs() -> None:
    """Pure Heart is made from Gelic Wings, so it only fits when the wings change in the same step; one swap at a time gets stuck."""
    plantera = sb.BOSSES[17]
    build = sb.CandidateBuild("test", "Melee", "`Twinrangs`", "`Squire Armor`", "", "`Expixive Staff`, `Queen Spider Staff`", class_key="melee")
    stuck = ["Gelic Wings", "Aeolus Boots", "Supreme Deathbringer Fairy", "Star Veil", "Biotonic", "Reinforced Plating"]
    start = max(float(sb.evaluate_v3(build, plantera, "eternity", rf, equipped_accessories=stuck, override_armor="Squire Armor")["raw_score"]) for rf in sb._reforge_pool(build, "eternity"))  # type: ignore[arg-type]
    score, _, accs, _ = sb._climb(build, plantera, "eternity", "Squire Armor", stuck, None)
    assert "Pure Heart" in accs and "Gelic Wings" not in accs and score > start + 1.0, (start, score, accs)
    print("[PASS] Test 34 — Gear search swaps blocked pairs")


def test_35_flight_time() -> None:
    """Pure Heart and Chalice lengthen wing time only, boots add less with wings, and only Masochist from Golem on counts it."""
    assert sb.flight_bonus(["Aeolus Boots"]) == sb.flight_bonus(["Spooky Wings"]) == 0.0
    assert sb.flight_bonus(["Pure Heart", "Aeolus Boots"]) < 0.0 < sb.flight_bonus(["Pure Heart", "Spooky Wings"])
    assert sb.flight_bonus(["Spooky Wings", "Aeolus Boots"]) < 0.0
    assert sb.flight_bonus(["Flight Mastery Soul", "Chalice of the Moon"]) < sb.flight_bonus(["Spooky Wings", "Chalice of the Moon"])
    assert [sb.counts_flight(*x) for x in ((18, "masochist"), (19, "masochist"), (35, "masochist"), (19, "eternity"))] == [False, True, True, False]
    worn = ["Spooky Wings", "Star Veil", "Pure Heart"]
    for diff, found in (("masochist", True), ("eternity", False)):
        assert ("Aeolus Boots" in sb.swap_options("Star Veil", "accessory", worn, 19, diff, wide=True)) == found
    assert "Zephyrus Boots" not in sb.swap_options("Star Veil", "accessory", [*worn, "Aeolus Boots"], 19, "masochist", wide=True)
    # A slot that took boots can go back to a dash, or the search gets stuck on a worse set
    assert "Master Ninja Gear" in sb.swap_options("Aeolus Boots", "accessory", ["Spooky Wings", "Aeolus Boots"], 19, "masochist", wide=True)
    print("[PASS] Test 35 — Flight time joins wings, boots and Pure Heart")


def test_36_swap_advice() -> None:
    """The panel's advice: Mutant Antibodies for the wings leads to its mount, then to dropping the idle dash; the reader's own picks stay."""
    gear = {"boss": 23, "diff": "masochist", "classKey": "melee", "weapons": ["Influx Waver"], "support": ["Terraprisma"], "armor": "Beetle Armor",
            "accessories": ["Mutant Antibodies", "Supreme Deathbringer Fairy", "Pure Heart", "Precision Seal", "Biotonic", "Star Veil", "Shinobi Infiltrator Enchantment"],
            "mount": None, "keep": {"weapons": [], "support": [], "armor": [], "accessories": [0], "mount": []}, "banned": []}

    def advise(**changes: object) -> list:
        return json.loads(sb.swap_advice(json.dumps({**gear, **changes})))["steps"]

    def apply(steps: list, start: dict) -> dict:
        out = json.loads(json.dumps(start))
        for s in steps:
            if s["slot"] < 0:
                out[s["key"]] = s["new"] or None
            else:
                out[s["key"]][s["slot"]] = s["new"]
        return out

    steps = advise()
    assert steps[0]["new"] == "Shrimpy Truffle" and any(s["old"] == "Shinobi Infiltrator Enchantment" and s["idle"] for s in steps), steps
    assert ("accessories", 0) not in [(s["key"], s["slot"]) for s in steps]
    got = json.loads(sb.swap_panel(json.dumps(apply(steps, gear))))["result"]["raw_score"]
    assert abs(got - steps[-1]["score"]) < 1e-9
    everything = {"weapons": [0], "support": [0], "armor": [0, 1, 2], "accessories": list(range(7)), "mount": [0]}
    assert all(s["key"] == "reforges" for s in advise(keep=everything))
    assert all(s["key"] != "mount" for s in advise(keep={**gear["keep"], "mount": [0]}))  # type: ignore[dict-item]
    # A weak weapon, an empty support slot, a weak armor and a bad reforge each get a better one
    assert any(s["key"] == "weapons" for s in advise(weapons=["Terra Blade"]))
    assert any(s["key"] == "support" and s["new"] for s in advise(support=[""]))
    assert any(s["key"] == "armor" for s in advise(armor="Hallowed Armor"))
    assert any(s["key"] == "reforges" for s in advise(keep=everything, reforges=["Lucky"] + [""] * 6))
    # Banned items leave the build and never come back
    banned = ["Shrimpy Truffle", "Devilshield", "Star Veil", "Influx Waver", "Beetle Shell", "Terraprisma"]
    steps = advise(banned=banned)
    end = apply(steps, {**gear, "armor": json.loads(sb.swap_panel(json.dumps(gear)))["armor"]})
    left = [*end["weapons"], *end["support"], *end["armor"], *end["accessories"], end["mount"]]
    assert not set(banned) & set(left) and "Mutant Antibodies" in left, left
    assert advise(mount="Shrimpy Truffle", banned=["Shrimpy Truffle"])[0]["key"] == "mount"
    # The same three Gaia pieces have two modes, and the panel names the one it scored
    gaia = {**gear, "boss": 24, "armor": "Gaia Armor"}
    out = json.loads(sb.swap_panel(json.dumps(gaia)))
    seed = next(c for c in sb._seed_candidates(sb.BOSSES[23]) if c.class_key == "melee")
    build = sb.replace(seed, weapons="`Influx Waver`", support_weapons="`Terraprisma`")
    points = {name: max(float(sb.evaluate_v3(build, sb.BOSSES[23], "masochist", rf, equipped_accessories=gear["accessories"], override_armor=name)["raw_score"])  # type: ignore[arg-type]
                        for rf in sb._reforge_pool(build, "masochist")) for name in ("Gaia Armor", "Gaia Offense Armor")}
    assert out["set"] == max(points, key=points.get) and out["result"]["raw_score"] == max(points.values()), (out["set"], points)  # type: ignore[arg-type]
    print("[PASS] Test 36 — Swap advice follows the reader's change")


TESTS = {int(name.split("_")[1]): fn for name, fn in list(globals().items()) if name.startswith("test_")}


def run(number: int) -> None:
    TESTS[number]()


def share_gear(cands: dict, gear: dict) -> None:
    """Give a test process the builds the parent already computed."""
    sb._CANDS.update(cands)
    sb._GEAR.update(gear)


def main() -> int:
    wanted = [int(a) for a in sys.argv[1:]] or list(TESTS)
    if set(wanted) & {*range(1, 15), 21, 29, 30}:  # the others bring their own gear
        sb.warm_gear()
    if len(wanted) == 1:
        run(wanted[0])
    else:
        with ProcessPoolExecutor(min(len(wanted), max(1, (os.cpu_count() or 2) // 2)), initializer=share_gear, initargs=(sb._CANDS, sb._GEAR)) as pool:
            jobs = {n: pool.submit(run, n) for n in wanted}
        failed = [n for n, job in jobs.items() if job.exception()]
        for n in failed:
            print(f"[FAIL] Test {n}: {jobs[n].exception()!r}")
        if failed:
            return 1
    print(f"\n{len(wanted)}/{len(TESTS)} TESTS PASSED (EXIT 0).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
