#!/usr/bin/env python3
"""
Opens site/index.html over file:// in headless Chromium and checks (AGENTS.md §4.4, item 5):
no page errors, the boss header shows the raw damage of the chosen difficulty, and an unedited copy
of any build scores the same in the comparison panel as in the engine (700/700, +-0.1). Runs in Turkish and
in English; the English run also fails on any Turkish text left on the page or in the guide data.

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

CHECK = """(lang) => {
  const bad = [];
  const TURKISH = /[çğıöşüÇĞİÖŞÜ]|%\\d|(?<![\\w'])(hasar|puan|minyon|kritik|sn|ve|ile|veya|tahmin|savunma|olarak|kadar|sonra|daha|yok|var|bir|bu|en|tak|giy|dayanma|yasakla|kilitle|kilitli|kilidi|fark|uygula|temizle|kapat|zorluk|silah|aksesuar|binek|iksir)(?![\\w'])/i;
  const left = new Set();
  const look = (text) => { if (lang === 'en' && text && TURKISH.test(text)) left.add(text.trim().slice(0, 120)); };
  const scan = (root) => {
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    while (walker.nextNode()) {
      const parent = walker.currentNode.parentNode;
      if (parent.nodeName !== 'SCRIPT' && parent.id !== 'lang-btn') look(walker.currentNode.data);
    }
    root.querySelectorAll('[title], [aria-label], [placeholder]').forEach((el) => ['title', 'aria-label', 'placeholder'].forEach((a) => look(el.getAttribute(a))));
  };
  const scanData = (node) => Object.keys(node).forEach((k) => {
    if (typeof node[k] === 'string') { if (!['role', 'verdict', 'url'].includes(k)) look(node[k]); } else if (node[k]) scanData(node[k]);
  });
  let n = 0;
  document.getElementById('toggle-custom-scorer-btn').click();
  for (const diff of ['classic', 'expert', 'eternity', 'masochist']) {
    const btn = document.querySelector(`[data-diff="${diff}"]`);
    if (!btn.classList.contains('active')) btn.click();
    for (const boss of window.GUIDE_DATA.bosses) {
      document.querySelector(`[data-boss-id="${boss.id}"]`).click();
      const detail = document.getElementById('boss-detail');
      const raw = /(?:Ham Hasar|Raw Damage):\\s*(\\d+)/.exec(detail.textContent)[1];
      if (Number(raw) !== boss.rawDamageByDiff[diff]) bad.push([boss.name, diff, 'raw', raw]);
      scan(detail);
      boss.builds.forEach((b, i) => {
        document.querySelector(`[data-copy-template="${i}"]`).click();
        const got = parseFloat(document.querySelector('.custom-score-card.yours .candidate-score').textContent);
        n += 1;
        if (!(Math.abs(got - b.scores[diff].total) <= 0.11)) bad.push([boss.name, diff, b.name, got, b.scores[diff].total]);
      });
    }
  }
  document.querySelectorAll('[data-tab]').forEach((t) => t.click());
  scan(document.body);
  scanData(window.GUIDE_DATA);
  return { n, bad, left: [...left], lang: document.documentElement.lang };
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
        for lang in ("tr", "en"):
            page = browser.new_page(locale=lang)  # no saved choice, so the browser language decides
            errors = []
            console_errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" and not m.text.startswith("Failed to load resource:") else None)
            page.route(re.compile(r"^https?://"), lambda r: r.abort())  # images and fonts are optional
            page.goto(INDEX)
            res = page.evaluate(CHECK, lang)
            other = "en" if lang == "tr" else "tr"
            with page.expect_navigation():
                page.click("#lang-btn")
            toggled = page.evaluate("() => ({ lang: document.documentElement.lang, saved: localStorage.getItem('fargo2_lang_v1') })")
            page.close()
            assert not errors, (lang, errors[:5])
            assert not console_errors, (lang, console_errors[:5])
            assert res["lang"] == lang, (lang, res["lang"])
            assert toggled == {"lang": other, "saved": other}, (lang, toggled)
            assert res["n"] == 700 and not res["bad"], (lang, res["n"], len(res["bad"]), res["bad"][:8])
            assert not res["left"], ("untranslated text, add it to site/i18n.js", len(res["left"]), res["left"][:8])
            print(f"[PASS] Site over file:// ({lang}): 700/700 copied builds match the engine, raw damage follows the difficulty, language toggle works, no page/console errors")
        browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
