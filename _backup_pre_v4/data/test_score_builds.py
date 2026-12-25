#!/usr/bin/env python3
"""
Automated Verification Suite for Fargo's Souls Mod 2.0 (Returnal) v3.0 Scoring Engine.
Runs all 4 mandatory engineering invariants from AGENTS.md §4.4 & Stage 2:
  1. Weapon-Swap Sensitivity Test (Copper Shortsword collapses DPS & score on 700/700)
  2. Equipment-Removal Sensitivity Test (removing armor or accessories drops score on 35/35 bosses, 0 crashes)
  3. Candidate-Order Invariance Test (shuffled candidates yield identical scores & #1 winner on 35x4 = 140)
  4. Strict Slot-Cap & Gate Test (700/700 exact caps, Mutant's Pact Fargo-only, 0 Eternity in Classic/Expert,
     0 orphan Wizard, 0 double wings, 0 duplicate Mega-Soul children)

Usage:
  python data/test_score_builds.py
"""

from __future__ import annotations

import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "data"))

import score_builds as sb


def test_1_weapon_swap_sensitivity() -> None:
    """Swapping weapons to Copper Shortsword MUST reduce DPS and score on 100% of evaluations (700/700)."""
    total = 0
    dps_changed = 0
    score_changed = 0
    failures = []

    for boss in sb.BOSSES:
        cands = sb.build_five_class_candidates(boss)
        for cand in cands:
            for diff in sb.DIFFICULTY_KEYS:
                total += 1
                base = sb.score_build(cand, boss, diff)
                swapped = sb.score_build(cand, boss, diff, override_weapons="`Copper Shortsword`")
                if float(swapped["effective_dps"]) < float(base["effective_dps"]):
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
        cands = sb.build_five_class_candidates(boss)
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
        cands = sb.build_five_class_candidates(boss)
        for diff in sb.DIFFICULTY_KEYS:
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
    total = 0
    bad_slot = 0
    bad_pact = 0
    bad_pre_cultist_hm = 0
    bad_et_in_van = 0
    orphan_wiz = 0
    double_wing = 0
    dup_mega = 0

    for boss in sb.BOSSES:
        cands = sb.build_five_class_candidates(boss)
        for cand in cands:
            for diff in sb.DIFFICULTY_KEYS:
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
                for mega, children in sb.MEGA_SOUL_CHILDREN.items():
                    if mega in accs and any(c in accs for c in children):
                        dup_mega += 1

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


def main() -> int:
    test_1_weapon_swap_sensitivity()
    test_2_equipment_removal_sensitivity()
    test_3_candidate_order_invariance()
    test_4_strict_slot_cap_and_gates()
    print("\nALL 4 AUTOMATED V3 TESTS PASSED (EXIT 0).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
