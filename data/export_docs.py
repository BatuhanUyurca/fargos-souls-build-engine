#!/usr/bin/env python3
"""
Rewrite the engine-owned parts of the Markdown guides, so they cannot drift from score_builds.py:
  - `<!-- MOTOR:... -->` ... `<!-- /MOTOR -->` blocks in 01, 02, 03, 04, 05 and data/boss-matrix.md
  - data/item-catalog.md (whole file)

Text outside the markers is hand-written and never touched.
"""

from __future__ import annotations

import os
import re
from typing import Dict, List

import ease
import export_site_data as site
import permanent
import vanilla_diff
from export_site_data import sb

DIFF = {"classic": "Classic", "expert": "Expert", "eternity": "Eternity", "masochist": "Masochist"}
CLASS_TR = {"melee": "Melee", "ranged": "Ranged", "magic": "Magic", "summoner": "Summoner", "mixed": "Karma"}
MARK = re.compile(r"(<!-- MOTOR:([a-z]+) ?([0-9,]*) -->\n).*?(<!-- /MOTOR -->)", re.S)

ROWS: Dict[int, Dict[str, object]] = {}  # filled by main(): worker processes import this file again
BOSS = {b.index: b for b in sb.BOSSES}


def ticks(items: List[str]) -> str:
    return ", ".join(f"`{i}`" for i in items)


def armor_text(name: str) -> str:
    """`Set` or `Helmet` + `Body` + `Legs`"""
    return " + ".join(f"`{p}`" for p in name.split(sb.PIECE_JOIN))


def cand_of(boss: sb.BossProfile, build: str, diff_key: str = "eternity") -> sb.CandidateBuild:
    return next(c for c in sb.build_five_class_candidates(boss, diff_key) if c.name == build)


def close_text(d: Dict[str, object]) -> str:
    return ", ".join(CLASS_TR[c] for c in d["close_options"])  # type: ignore[attr-defined]


def mount_line(cand: sb.CandidateBuild, i: int, diff_key: str) -> List[str]:
    m = sb.mount_report(cand, i, diff_key)
    if not m:
        return []
    verdict = "bin, yayadan iyi" if m["used"] else "fark hata payı içinde, hangisi rahatsa. En iyi binek" if abs(m["delta"]) < sb.MOUNT_MARGIN else "yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi"
    return [f"- **Binek:** {verdict}: `{m['name']}` (`{m['delta']:+}` puan)." + (f" {m['warn']}" if m["warn"] else "")]


def recipe(i: int, head: str = "") -> str:
    """Eternity #1 of one boss: weapons, armor, accessories, plus the other difficulties in one line each."""
    boss, diffs = BOSS[i], ROWS[i]["difficulties"]
    et = diffs["eternity"]  # type: ignore[index]
    top = et["rankings"][0]
    cand = cand_of(boss, et["winner"])
    out = [f"{head}**Eternity #1: {et['winner']}** ({CLASS_TR[et['winner_class']]}) · `{et['winner_score']}` puan · `{et['winner_reforge']}` · ~{top['effective_dps']:.0f} DPS · ~{top['ttk_sec']:.0f} sn", ""]
    if et["close_options"]:
        out += [f"≈ **Yakın seçenekler:** {close_text(et)}. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.", ""]
    rated, easy = ease.table(boss, "eternity", et["rankings"])
    e = rated[et["winner"]]
    out += [f"- **Kolaylık:** `{e['score']:.1f}/5` · {e['reach']}" + (" · " + ", ".join(e["why"]) if e["why"] else "")]
    if easy:
        c, r = cand_of(boss, easy), next(x for x in et["rankings"] if x["build"] == easy)
        out.append(f"- **En rahat:** {easy} ({CLASS_TR[r['class_key']]}) · kolaylık `{rated[easy]['score']:.1f}/5` · `{r['score']}` puan")
    out += [f"- **Silah:** {cand.weapons}" + (f" · **destek:** {cand.support_weapons}" if cand.support_weapons else ""),
            f"- **Zırh:** {armor_text(top['armor'])}",
            f"- **Aksesuarlar ({len(top['accessories'])}):** {ticks(top['accessories'])}",
            *mount_line(cand, i, "eternity")]
    for r in et["rankings"][1:]:
        c = cand_of(boss, r["build"])
        out.append(f"- {CLASS_TR[r['class_key']]} (`{r['score']}` · kolaylık `{rated[r['build']]['score']:.1f}`): {c.weapons}" + (f" + {c.support_weapons}" if c.support_weapons else "") + f" · {armor_text(r['armor'])}")
    for dk in ("masochist", "expert", "classic"):
        d = diffs[dk]  # type: ignore[index]
        c = cand_of(boss, d["winner"], dk)
        out.append(f"- **{DIFF[dk]} #1:** {d['winner']} (`{d['winner_score']}` · `{d['winner_reforge']}`): {c.weapons} + {c.support_weapons} · **{armor_text(d['rankings'][0]['armor'])}** · {ticks(d['rankings'][0]['accessories'])}"
                   + (f" · binek `{d['rankings'][0]['mount']}`" if d['rankings'][0]['mount'] else ""))
        easy_d = ease.table(boss, dk, d["rankings"])[1]
        if easy_d:
            out[-1] += f" · **En rahat:** {easy_d}"
    out += ["", "**Taktik (Eternity):**", "", *(f"- {t}" for t in ease.BOSS_PLAY[i][2]),
            "", "**Kestikten sonra (Eternity):**", "", *(f"- {t}" for t in ease.after(i, "eternity"))]
    return "\n".join(out) + "\n"


def leaders() -> str:
    out = ["| # | Boss | Aşama | Classic #1 | Expert #1 | Eternity #1 | Masochist #1 |", "| :-: | :--- | :--- | :--- | :--- | :--- | :--- |"]
    for i, r in ROWS.items():
        cells = []
        for dk in sb.DIFFICULTY_KEYS:
            d = r["difficulties"][dk]  # type: ignore[index]
            cells.append(f"{'≈ ' if d['close_options'] else ''}{d['winner']} (`{d['winner_score']}` · `{d['winner_reforge']}`)")
        out.append(f"| {i} | {r['boss']} | {r['stage']} ({r['tier']}) | " + " | ".join(cells) + " |")
    return "\n".join(out) + "\n"


def details() -> str:
    out: List[str] = []
    for i, r in ROWS.items():
        b = BOSS[i]
        hp = [f"{h:,}" for h in b.hp_by_diff]
        out += [f"### #{i}. {b.name} *({b.stage}, {b.tier_label})*", "",
                f"- HP: Classic `{hp[0]}` · Expert `{hp[1]}` · Eternity `{hp[2]}` · Masochist `{hp[3]}`",
                f"- Savunma: vanilla `{b.def_by_mode[0]}` / Eternity `{b.def_by_mode[1]}` · DR: `{b.dr_by_mode[0]:.0%}` / `{b.dr_by_mode[1]:.0%}`", "",
                "| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |", "| :-: | :--- | :-: | :-: | :--- | :--- |"]
        # One row per class; a cell names its build where that difficulty uses another weapon
        by = {dk: {x["class_key"]: x for x in r["difficulties"][dk]["rankings"]} for dk in sb.DIFFICULTY_KEYS}  # type: ignore[index]
        for n, (cls, e) in enumerate(by["eternity"].items(), 1):
            other = {dk: "" if by[dk][cls]["build"] == e["build"] else f" {by[dk][cls]['build']}" for dk in sb.DIFFICULTY_KEYS}
            long = [f"`{x['score']}`{other[dk]} ({x['reforge']} · {x['effective_dps']:.0f} · {x['ttk_sec']:.0f} sn)" for dk, x in (("eternity", e), ("masochist", by["masochist"][cls]))]
            out.append(f"| {n} | {e['build']} *({CLASS_TR[cls]})* | `{by['classic'][cls]['score']}`{other['classic']} | `{by['expert'][cls]['score']}`{other['expert']} | {long[0]} | {long[1]} |")
        out += ["", recipe(i)]
    return "\n".join(out)


def weights() -> str:
    axes = ("burst", "pierce", "homing", "mobility", "def_dr", "sustain", "debuff")
    out = ["| # | Boss | Aşama | Burst | Pierce/AoE | Homing | Mobility | Def/DR | Sustain | Debuff |", "| :-: | :--- | :--- | " + " | ".join([":-:"] * 7) + " |"]
    out += [f"| {b.index} | {b.name} | {b.stage} | " + " | ".join(str(b.weights[a]) for a in axes) + " |" for b in sb.BOSSES]
    return "\n".join(out) + "\n"


def vanilla() -> str:
    out: List[str] = []
    tier = 0
    for e in vanilla_diff.entries():
        if e["tier"] != tier:
            tier = int(e["tier"])  # type: ignore[call-overload]
            out += [f"### {vanilla_diff.TIERS[tier]}", ""]
        src = f"[{str(e['source']).rsplit('/', 1)[-1]}]({e['url']})" if e["url"] else e["source"]
        out += [f"**{e['n']}. {e['title']}** · {e['scope']}" + (" · 🔇 kolay kaçar" if e["silent"] else ""), "",
                f"- **Vanilla:** {e['vanilla']}", f"- **Burada:** {e['here']}", f"- **Yap:** {e['do']}", f"- Kaynak: {src}", ""]
    return "\n".join(out)


def permanents() -> str:
    out: List[str] = []
    rows = permanent.entries()
    for key, title in permanent.VERDICTS.items():
        out += [f"### {title}", "", "| Eşya | Zorluk | Nereden | Ne yapar | Karar |", "| :--- | :--- | :--- | :--- | :--- |"]
        out += [f"| `{e['name']}` | {e['scope']} | {e['when']} | {e['effect']} | {e['do']} Kaynak: "
                + (f"[{str(e['source']).rsplit('/', 1)[-1]}]({e['url']})" if e["url"] else str(e["source"])) + " |"
                for e in rows if e["verdict"] == key]
        out.append("")
    return "\n".join(out)


def render(kind: str, arg: str) -> str:
    if kind == "build":
        ids = [int(x) for x in arg.split(",")]
        return "\n".join(recipe(i, f"{BOSS[i].name}: " if len(ids) > 1 else "") for i in ids)
    return {"leaders": leaders, "details": details, "weights": weights, "vanilla": vanilla, "permanent": permanents, "endgame": endgame}[kind]()


def endgame() -> str:
    out = []
    for dk in ("eternity", "masochist"):
        e = ease.endgame(BOSS[35], dk)
        assert e
        out += [f"**{DIFF[dk]}:** `{e['armor']}` + {ticks(e['accessories'])}", "",
                "| Sınıf | Silah | Nasıl | Reforge | Puan |", "| :--- | :--- | :--- | :--- | ---: |"]
        out += [f"| {CLASS_TR[k]} | `{r['weapon']}` | {r['how']} | {r['reforge']} | {r['score']:.1f} |" for k, rows in e["classes"].items() if k != "mixed" for r in rows] + [""]
    return "\n".join(out)


def catalog() -> str:
    def gate(name: str) -> str:
        first = sb.ITEM_MIN_BOSS.get(name)
        return f"#{first} {BOSS[first].name}" if first in BOSS else "başlangıç"

    def table(names: List[str], gated: bool = True) -> List[str]:
        rows = ["| Eşya | İlk kullanılabildiği boss | Motorun kullandığı değer |", "| :--- | :--- | :--- |"]
        return rows + [f"| `{n}` | {gate(n)} | {site.describe(n)} |" for n in names]

    acc = list(sb.ACCESSORY_DB)
    ench = [a for a in acc if a.endswith("Enchantment")]
    force = [a for a in acc if a.startswith("Force of")]
    soul = [a for a in acc if "Soul" in a.split() and a not in force]
    rest = [a for a in acc if a not in ench + force + soul]
    out = ["# Eşya Kataloğu (Fargo's Souls 2.0)", "",
           "> Bu dosyayı `python data/export_docs.py` üretir, elle düzenleme. Değerler puanlama motorundaki tabloların kendisidir.", ">",
           "> - Fargo eşyaları: mod kaynak kodu, `2.0` dalı ([FargosSoulsMod](https://github.com/Fargo-Team/FargosSoulsMod/tree/7d8653d009d03c83a36133ddb79130ef495935e7)).",
           "> - Vanilla silahların hasarı, hızı ve manası yerel `tModLoader.dll`'den okundu. Vanilla zırh set bonusları ve aksesuarlar, oyunun `Player` kodu ekransız çalıştırılarak okundu; `ACCESSORY_DB`'de `WIKI` notu olanlar hariç.",
           "> - Binekler: hız ve hitbox oyunun kendi kodundan (`Terraria.Mount.Initialize`), düşme oranı `ItemDropDatabase`'den okundu.",
           "> - Vanilla silahların çoğunda kullanım başına isabet, oyunun kendi kodu ekransız çalıştırılarak **ÖLÇÜLDÜ** (60, 200 ve 400 piksel). Fargo silahlarında, topuzlarda ve birkaç silahta isabet **TAHMİN**'dir; hangisi olduğu `score_builds.py` satırındaki notta yazar.",
           "> - Efekt DPS'i ve mobilite puanı **TAHMİN**'dir.", ""]
    for title, names in (("Silahlar", list(sb.WEAPON_DB)), ("Zırhlar", list(sb.ARMOR_DB)), ("Enchantment'lar", ench), ("Force'lar", force), ("Soul'lar", soul), ("Diğer aksesuarlar", rest), ("Binekler", list(sb.MOUNT_DB))):
        out += [f"## {title} ({len(names)})", "", *table(names), ""]
    return "\n".join(out)


def main() -> None:
    ROWS.update({int(r["index"]): r for r in sb.evaluate_all()})  # type: ignore[call-overload]
    names = ["01-Sistemler-ve-Zorluklar.md", "02-Pre-Hardmode-Buildler.md", "03-Hardmode-Buildler.md", "04-Post-Moon-Lord-Buildler.md",
             "05-Puanlama-Sistemi-ve-En-Yuksek-Puanli-Buildler.md", "data/boss-matrix.md"]
    covered = set()
    for name in names:
        path = os.path.join(site.ROOT, name)
        with open(path, encoding="utf-8") as f:
            text = f.read()
        covered |= {int(x) for m in MARK.finditer(text) if m[2] == "build" for x in m[3].split(",")}
        text, n = MARK.subn(lambda m: m[1] + render(m[2], m[3]) + m[4], text)
        assert n, f"{name}: MOTOR işareti yok"
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print(f"[OK] {name}: {n} blok")
    assert covered == set(BOSS), f"rehberlerde bloğu olmayan bosslar: {sorted(set(BOSS) - covered)}"
    with open(os.path.join(site.ROOT, "data", "item-catalog.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(catalog())
    print("[OK] data/item-catalog.md")


if __name__ == "__main__":
    main()
