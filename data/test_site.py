#!/usr/bin/env python3
"""
Opens site/index.html over file:// in headless Chromium and checks (AGENTS.md §4.4, item 5):
no page errors, the boss header shows the raw damage of the chosen difficulty, and an unedited copy
of any build scores the same in the comparison panel as in the engine (700/700, +-0.1).

Usage:
  python data/test_site.py
"""

import json
import os
import re
from pathlib import Path

from playwright.sync_api import sync_playwright

import score_builds as sb

INDEX_DIR = Path(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site")
INDEX = (INDEX_DIR / "index.html").as_uri()

CHECK = """() => {
  const bad = [];
  let n = 0;
  document.getElementById('toggle-custom-scorer-btn').click();
  for (const diff of ['classic', 'expert', 'eternity', 'masochist']) {
    const btn = document.querySelector(`[data-diff="${diff}"]`);
    if (!btn.classList.contains('active')) btn.click();
    for (const boss of window.GUIDE_DATA.bosses) {
      document.querySelector(`[data-boss-id="${boss.id}"]`).click();
      const detail = document.getElementById('boss-detail');
      const raw = /Ham Hasar:\\s*(\\d+)/.exec(detail.textContent)[1];
      if (Number(raw) !== boss.rawDamageByDiff[diff]) bad.push([boss.name, diff, 'raw', raw]);
      boss.builds.forEach((b, i) => {
        document.querySelector(`[data-copy-template="${i}"]`).click();
        const got = parseFloat(document.querySelector('.custom-score-card.yours .candidate-score').textContent);
        n += 1;
        if (!(Math.abs(got - b.scores[diff].total) <= 0.11)) bad.push([boss.name, diff, b.name, got, b.scores[diff].total]);
      });
    }
  }
  document.querySelectorAll('[data-tab]').forEach((t) => t.click());
  return { n, bad };
}"""


def check_swap_panel() -> None:
    """The item swap panel runs a copy of the engine: it must be current, and an unchanged build must keep its score."""
    data = INDEX_DIR / "data"
    text = lambda name: re.sub(r"^//.*\n|;\s*$|window\.\w+ = ", "", (data / name).read_text(encoding="utf-8"), count=3)
    source = Path(sb.__file__).read_text(encoding="utf-8")
    assert json.loads(text("engine.js")) == source, "engine.js is old: run python data/export_site_data.py --engine-only"
    bad = []
    for boss in json.loads(text("guide-data.js"))["bosses"]:
        for b in boss["builds"]:
            for diff, g in b["byDiff"].items():
                mount = g["mount"]["name"] if g["mount"] and g["mount"]["used"] else None
                got = json.loads(sb.swap_panel(json.dumps({
                    "boss": boss["order"], "diff": diff, "classKey": b["classKey"], "weapons": g["weapons"], "support": g["supportWeapons"],
                    "armor": g["armor"], "accessories": g["accessories"], "mount": mount})))["result"]
                if round(got["raw_score"], 1) != b["scores"][diff]["total"]:
                    bad.append((boss["name"], diff, g["name"], got["raw_score"], b["scores"][diff]["total"]))
    assert not bad, (len(bad), bad[:8])
    print("[PASS] Item swap panel: engine.js is current, 700/700 unchanged builds keep the site's score")


def main() -> int:
    check_swap_panel()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.route("http*://**", lambda r: r.abort())  # images and fonts are optional
        page.goto(INDEX)
        res = page.evaluate(CHECK)
        browser.close()
    assert not errors, errors[:5]
    assert res["n"] == 700 and not res["bad"], (res["n"], len(res["bad"]), res["bad"][:8])
    print("[PASS] Site over file://: 700/700 copied builds match the engine, raw damage follows the difficulty, no page errors")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
