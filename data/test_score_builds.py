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

Usage:
  python data/test_score_builds.py          # all tests, in parallel processes
  python data/test_score_builds.py 3 14     # only these tests
"""

from __future__ import annotations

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


def test_5_estimate_sensitivity() -> None:
    """If one build's hits-per-use is off by up to 25%, #1 may only move to a build flagged in close_options."""
    rng = random.Random(2026)
    fragile = 0
    for boss in sb.BOSSES:
        cands = sb.build_five_class_candidates(boss)
        for diff in sb.DIFFICULTY_KEYS:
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
        for cand in sb.build_five_class_candidates(boss):
            primary, support = sb.parse_primary_weapons(cand.weapons)
            gear = primary + sb.parse_backtick_items(cand.support_weapons)
            for diff in sb.DIFFICULTY_KEYS:
                res = sb.score_build(cand, boss, diff)
                accs = list(res["accessories"]) + [str(res["armor"])] + [m for m in [res["mount"]] if m]  # type: ignore[arg-type]
                late += [(boss.index, diff, n) for n in gear + accs if sb.ITEM_MIN_BOSS[n] > boss.index]
                if diff == "classic":
                    late += [(boss.index, diff, n) for n in accs if n in sb.EXPERT_ONLY_ITEMS]
            for n in primary:
                assert n in sb.WEAPON_DB, n
    assert not late, f"unobtainable items: {late[:5]}"
    print("[PASS] Test 6 — Progression Gates: every recommended item is obtainable before its boss (700/700)")


def test_7_ease_rating() -> None:
    """Every build has an ease rating; staying close must cost ease on Deerclops, and one weapon must be easier than four."""
    by = {}
    for boss in sb.BOSSES:
        for diff in sb.DIFFICULTY_KEYS:
            rows = [sb.score_build(c, boss, diff) for c in sb.build_five_class_candidates(boss)]
            rated, easy = ease.table(boss, diff, rows)
            power = {str(r["build"]): float(r["score"]) for r in rows}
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
        cands = sb.build_five_class_candidates(boss)
        for diff in sb.DIFFICULTY_KEYS:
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
        for c in sb.build_five_class_candidates(boss):
            for diff in sb.DIFFICULTY_KEYS:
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
    used = 0
    for boss in sb.BOSSES:
        for diff in sb.DIFFICULTY_KEYS:
            allowed = sb.swap_options("", "mount", [], boss.index, diff)
            if diff in ("classic", "expert"):
                assert not any(sb.MOUNT_DB[m].get("diff") == "masochist" for m in allowed)
            elif boss.index in sb.LOW_GROUND_BOSSES:
                assert not any(sb.MOUNT_DB[m].get("flies") for m in allowed), (boss.name, diff)
            for c in sb.build_five_class_candidates(boss):
                foot, mounted = sb.gear_options(c, boss.index, diff)
                res = sb.score_build(c, boss, diff)
                rides = bool(mounted) and round(mounted[0] - foot[0], 1) >= sb.MOUNT_MARGIN  # type: ignore[index]
                assert bool(res["mount"]) == rides and res["score"] == (mounted if rides else foot)[0], (boss.name, diff, c.name)  # type: ignore[index]
                if res["mount"]:
                    used += 1
                    assert res["mount"] in allowed, (boss.name, diff, res["mount"])
                    for alt in [None, *allowed]:
                        new = sb.evaluate_v3(c, boss, diff, str(res["reforge"]), equipped_accessories=res["accessories"],  # type: ignore[arg-type]
                                             override_armor=str(res["armor"]), mount=alt)["score"]
                        assert new <= res["score"], (boss.name, diff, c.name, alt)  # type: ignore[operator]
    assert 0 < used < 700
    print(f"[PASS] Test 12 — Mounts: chosen on {used}/700 builds, always obtainable and clearly better than on foot")


def test_13_permanents() -> None:
    """Deer Sinew: no effect with another dash or on a mount, a gain without one; every row is complete."""
    rows = permanent.entries()
    assert {r["verdict"] for r in rows} == set(permanent.VERDICTS) and len({r["name"] for r in rows}) == len(rows)
    assert all(r[k] for r in rows for k in ("name", "when", "effect", "do", "source"))
    inert = 0
    for boss in sb.BOSSES[9:]:
        for diff in ("eternity", "masochist"):
            for c in sb.build_five_class_candidates(boss):
                for gear in sb.gear_options(c, boss.index, diff):
                    if gear is None:
                        continue
                    _, armor, accs, mount = gear
                    if not mount and not any(sb.ACCESSORY_DB[a].get("active_dash") for a in accs):
                        continue
                    a, b = (sb.evaluate_v3(c, boss, diff, "Warding", equipped_accessories=accs, override_armor=armor, mount=mount, sinew=s)["score"] for s in (False, True))
                    assert a == b, (boss.name, diff, c.name)
                    inert += not mount
    gains = [permanent.sinew_gain(b.index, d) for b in sb.BOSSES[9:] for d in ("eternity", "masochist")]
    assert min(gains) > 0, gains
    print(f"[PASS] Test 13 — Permanent Upgrades: {len(rows)} items; Deer Sinew inert on {inert}/260 recommended sets, +{min(gains)}..+{max(gains)} without a dash")


def test_14_weapon_model() -> None:
    """Summons, mana and weapon choice follow the game's rules."""
    boss = sb.BOSSES[24]
    cand = next(c for c in sb.build_five_class_candidates(boss) if c.class_key == "summoner")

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
        pool = set(sb.weapon_pool(b.index, False))
        for c in sb.build_five_class_candidates(b):
            for name in sb.parse_primary_weapons(c.weapons)[0]:
                assert name in pool and sb.ITEM_MIN_BOSS[name] <= b.index and name not in sb.ETERNITY_ONLY_ITEMS, (b.name, name)
                if c.archetype in ("Melee", "Ranged", "Magic", "Summon") and c.class_key != "mixed":
                    assert sb.WEAPON_DB[name]["cls"] == c.archetype, (b.name, c.name, name)
    # Sets with one helmet per class: a mage gets the mage helmet, never the melee one
    assert sb.armor_row("Hallowed Armor", "Magic")["helmet"] == "Hallowed Headgear"
    assert not sb.armor_fits("Beetle Armor", "Magic") and sb.armor_fits("Gaia Armor", "Magic")
    # Betsy's Curse: helps on Moon Lord, does nothing on the immune Cultist
    for index, helps in ((24, True), (23, False)):
        b = sb.BOSSES[index - 1]
        c = next(x for x in sb.build_five_class_candidates(b) if x.class_key == "summoner")
        with_, without = (float(sb.score_build(sb.replace(c, support_weapons=s), b, "eternity")["effective_dps"]) for s in (one + ", `Betsy's Wrath`", one))
        assert (with_ > without) == helps, (b.name, with_, without)
    print("[PASS] Test 14 — Weapon Model: summon slots, whip tags, mana cost and engine-chosen weapons follow the rules")


TESTS = {int(name.split("_")[1]): fn for name, fn in list(globals().items()) if name.startswith("test_")}


def run(number: int) -> None:
    TESTS[number]()


def share_gear(cands: dict, gear: dict) -> None:
    """Give a test process the builds the parent already computed."""
    sb._CANDS.update(cands)
    sb._GEAR.update(gear)


def main() -> int:
    wanted = [int(a) for a in sys.argv[1:]] or list(TESTS)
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
