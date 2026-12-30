# Fargo's Souls 2.0 Build Guide and Scoring Engine

[![CI](https://github.com/BatuhanUyurca/fargos-souls-build-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/BatuhanUyurca/fargos-souls-build-engine/actions/workflows/ci.yml)

**Live guide (GitHub Pages):** [batuhanuyurca.github.io/fargos-souls-build-engine](https://batuhanuyurca.github.io/fargos-souls-build-engine/) — runs in the browser, no need to clone the repo. Available in English and Turkish.

A Python engine that **computes** the strongest gear before each boss in Terraria's Fargo's Souls 2.0 (*Returnal*) mod, and a serverless web guide that shows the results.

![Score comparison of the five classes for Moon Lord](docs/build-karsilastirma.png)

## What it does

- **700 builds:** 35 bosses × 5 class setups × 4 difficulties. Weapons, armor, accessories and reforges are searched separately for each difficulty.
- **Swap Items panel:** change an item and DPS, survival chance and score are recomputed. The engine runs in your browser.
- **Guide:** boss tactics, an ease rating, changes from vanilla, a defense calculator and an item tree.

![Swap Items panel](docs/esya-degistir.png)

## How it works

```
data/score_builds.py ──► export_site_data.py ──► site/data/*.js ──► site/index.html
   (engine + data)   └─► export_docs.py ───────► Markdown guides
```

The score is out of 100:

| Part | Weight |
|---|---:|
| Kill speed | 45 |
| Survival chance | 45 |
| Debuff immunity | 10 |

Main technical decisions:

- **No hand-written scores.** DPS and survivability come from the stats of the equipped items. If a suggestion is wrong, the source data gets fixed, not the score.
- **One engine, two environments.** The same Python file that runs on the command line runs in the browser through Pyodide. The site test checks that the copy is current and that all 700 builds get the same score.
- **Generated documents.** The site data and the tables in the guides are written by the engine, never by hand.
- **No server.** The site is plain HTML, CSS and JavaScript, and opens straight from disk.

## Running it

To see the site, open `site/index.html` in a browser. Item images, fonts and the Swap Items panel need internet access.

The engine uses only the Python standard library (tested with Python 3.13):

```powershell
python data/score_builds.py             # summary table; searches 700 builds, can take 15 minutes
python data/score_builds.py --boss 35   # same calculation, details for one boss
python data/export_site_data.py         # regenerate the site data
python data/export_docs.py              # regenerate the guides
```

Tests:

```powershell
python data/test_score_builds.py        # 36 engine tests
pip install playwright
playwright install chromium
python data/test_site.py                # site test in a browser, in both languages
```

## How reliable is the data?

Values come from the mod's source code, the game files and the wikis, and match Souls 2.0.0.17. Inputs that can't be read from code (such as how many hits some weapons land) are marked `TAHMİN` (estimate), and values without a source `DOĞRULANMADI` (unverified). Scores are for comparison; they are not in-game measurements. Where a 25% error in a hit estimate could change the winner, the engine lists the other classes as "Close options".

Formulas: [mechanics-and-formulas.md](data/mechanics-and-formulas.md) · Changes and sources: [v4-degisiklikler.md](data/v4-degisiklikler.md) (both in Turkish)

## Guides

The Markdown guides are in Turkish. The site has the boss tactics, builds and mechanics in English too.

[Contents](00-INDEX.md) · [Systems and difficulties](01-Sistemler-ve-Zorluklar.md) · [Pre-Hardmode](02-Pre-Hardmode-Buildler.md) · [Hardmode](03-Hardmode-Buildler.md) · [Post-Moon Lord](04-Post-Moon-Lord-Buildler.md) · [Scoring](05-Puanlama-Sistemi-ve-En-Yuksek-Puanli-Buildler.md)

---

This is an unofficial fan project, not affiliated with Re-Logic or the Fargo team. Item images are loaded from [terraria.wiki.gg](https://terraria.wiki.gg) and [fargosmods.wiki.gg](https://fargosmods.wiki.gg). Licensed under the [MIT License](LICENSE).
