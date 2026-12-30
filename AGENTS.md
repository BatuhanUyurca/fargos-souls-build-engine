# Terraria Fargo's Souls Mod 2.0 (*Returnal*): rehber ve build motoru

## 1. Kapsam
- Terraria + Fargo's Souls Mod 2.0 (*Returnal*) + Fargo's Mutant Mod. Calamity veya başka büyük içerik modundan eşya, boss, mekanik ya da öneri girmez.
- Öncelik Eternity (Expert Dünya + `Mutant's Gift`) ve multiclass: her boss öncesi o aşamadaki en güçlü sınıf, silah, zırh ve Enchantment/Force/Soul kombinasyonu.
- Çıktılar: Türkçe Markdown rehberler, Python puanlama motoru, sunucusuz web rehberi.

## 2. Dosyalar

| Dosya | Not |
|---|---|
| `00-INDEX.md` … `05-Puanlama-Sistemi-ve-En-Yuksek-Puanli-Buildler.md` | Rehberler. `<!-- MOTOR:... -->` bloklarını `export_docs.py` yazar. |
| `data/score_builds.py` | Puanlama motoru: 35 boss × rakip buildler × 4 zorluk. |
| `data/ease.py` | Kolaylık notu (1-5), taktikler, boss sonrası adımlar (`BOSS_AFTER`). Güç puanını değiştirmez. |
| `data/vanilla_diff.py`, `data/permanent.py` | Vanilla farkları ve kalıcı eşyalar; 01'deki bloklar ve sitedeki karşılıkları buradan üretilir. |
| `data/boss-matrix.md` | Boss sırası, HP/savunma, zayıflıklar, Eternity/Masochist farkları. MOTOR blokları içerir. |
| `data/mechanics-and-formulas.md` | Doğrulanmış savunma, DR, i-frame, parry, graze ve slot formülleri. |
| `data/v2-scoring-blueprint.md` | Motorun tasarım dokümanı. |
| `data/v4-degisiklikler.md` | v4 sonrası değişen değerler, kaynakları ve kalan `TAHMİN`'ler. |
| `site/` | `index.html`, `app.js`, `styles.css`, `i18n.js` (dil seçimi ve İngilizce metinler). |
| `README.md` | İngilizcedir. Rehberler (00-05) yalnız Türkçedir. |
| `_backup_pre_v3/` … `_backup_pre_v6/` | Salt okunur yedekler, üzerine yazma. |

Üretilen dosyalar elle düzenlenmez; `data/` altındaki kaynağı değiştirip yeniden üret:
- `export_site_data.py` → `site/data/guide-data.js`, `site/data/sprites.js`, `site/data/engine.js` (motorun kopyası; "Eşya Değiştir" paneli onu tarayıcıda Pyodide ile çalıştırır, ilk açılışta internet ister)
- `export_docs.py` → `data/item-catalog.md` ve MOTOR blokları

Site `file://` ile açılır. Veri `fetch()`/XHR ile değil, `<script src>` üzerinden `window.GUIDE_DATA` ve `window.SPRITES` olarak yüklenir.

Site metninin kaynağı Türkçedir: `index.html`, `app.js` ve `data/`. İngilizcesi `site/i18n.js` içindedir; sabit metin `WORDS`'e, motorun sayıyla birleştirdiği metin `PATTERNS`'e yazılır. `app.js`'te görünen her metin `T('...')` içine alınır. Türkçe metni değiştirince `i18n.js`'teki anahtarı da değiştir; `test_site.py` İngilizce sayfada kalan Türkçeyi yakalar.

## 3. Komutlar (kök dizinden)

```powershell
python data/score_builds.py             # özet tablo; ham çıktı için --json
python data/export_site_data.py         # site verisi; yalnız eşya değiştirme panelinin motoru: --engine-only (saniyeler)
python data/export_docs.py              # rehber blokları ve item-catalog.md
python data/test_score_builds.py        # 36 test; yalnız bazıları: ... 3 14
python data/test_site.py                # Playwright ile site testi (Türkçe ve İngilizce)
```

## 4. Kurallar

### 4.1. Kaynak
- Her eşya statı, nerf/buff, set bonusu, boss değeri, slot kuralı ve formül `https://fargosmods.wiki.gg/...` veya `https://terraria.wiki.gg/...` üzerinden doğrulanır; yanına tam URL yazılır.
- Kaynağı bulunamayan değere `DOĞRULANMADI` yaz.
- İsabet sayısı gibi koddan okunamayan motor girdileri `TAHMİN`, oyun kodu ekransız çalıştırılarak ölçülenler `ÖLÇÜM` diye işaretlenir. `close_options`, tahmin %25 şaşarsa öne geçebilecek sınıfları listeler.
- 2.0 kurallarını 1.x veya vanilla kurallarıyla karıştırma.

### 4.2. Motor
- DPS ve EHP, kuşanılan eşyaların gerçek statlarından hesaplanır; sabit puan yazılmaz. Slot boşalınca veya eşya değişince DPS, EHP ve puan buna göre değişir.
- Puan = öldürme hızı (45) + dayanma olasılığı (45) + debuff bağışıklığı (10). Aynı formül `site/app.js` `computeCustomBuildScore` içinde de vardır, ikisini birlikte değiştir. Arama yuvarlanmamış `raw_score` ile yapılır.
- Ana silahı, minyonu ve nöbetçiyi her zorluk için ayrı ayrı `_pick_weapons` seçer. Bir silahı öne çıkarmak için elle atama yapma, `WEAPON_DB` satırını kaynağıyla düzelt. Yeni silahın menzilini `WEAPON_REACH`'e ekle; melee silah saldırı hızından etkilenmiyorsa `NO_SPEED` veya `NO_MELEE_SPEED`'e de yaz.
- Yeni eşyanın `ITEM_MIN_BOSS` değerini tarifine veya düşüşüne göre gir.
- Arama karışık zırhı da dener: `armor_mixes` başka bir karışımın her değerde geçtiği karışımları eler. Karışım tam setten en az `MIX_MARGIN` (0.5) puan iyi değilse tam set önerilir. Yeni set eklerken `ARMOR_SETS` ve `ARMOR_PIECES`'i de doldur.
- Uçuş süresi (`flight_bonus`) ve her slotta bot araması yalnız Masochist'te Golem ve sonrasında açıktır (`counts_flight`).
- Sınıf başına başlığı olan setler `by_cls` ile girilir; değerler gövde ve bacağı içerir.
- `BOSSES` satırında HP, bossu öldürmek için verilmesi gereken toplam hasardır. Debuff bağışıklığı `DEBUFF_IMMUNE` tablosundadır.

### 4.3. Zorluklar ve aksesuar slotları

| Mod | Dünya | Savunma | Pre-HM | Post-WoF | Post-Cultist |
|---|---|---|---|---|---|
| Classic | Normal | 0.50x | 5 | 5 | 5 |
| Expert | Expert | 0.75x | 5 | 6 (`Demon Heart`) | 6 |
| Eternity | Expert + `Mutant's Gift` | 0.75x | 5 | 6 | 6 + 1 |
| Masochist | Master + `Mutant's Gift` | 1.00x | 6 | 7 | 7 + 1 |

- "+1", `Mutant's Pact` slotudur: Lunatic Cultist'ten düşer, yalnız Eternity/Masochist'te geçerlidir ve yalnız Fargo Enchantment/Force/Soul kabul eder (`EModeNPCLoot.cs#L219-L224`, `EModeAccessorySlot.cs#L20-L38`, [Wiki](https://fargosmods.wiki.gg/wiki/Mutant%27s_Pact)).
- Eternity drop'ları ve Soul'lar Classic/Expert build'lerine girmez.
- Masochist'te Masochist AI ve hasarı aktiftir; küresel +%10 düşman DR yoktur.

### 4.4. Testler
- Yalnız `site/` altındaki elle yazılan dosyalar veya `data/test_site.py` değiştiyse: yalnız `test_site.py`. 36 motor testini çalıştırma, site dosyalarına bakmazlar ve uzun sürerler.
- `data/` altındaki başka bir `.py` değiştiyse: 36 test ve `test_site.py`.
- `test_site.py` şunları denetlemez, site değiştiyse ayrıca bak: arama, loadout'ta tek tek eşya değiştirme.

GitHub'da aynı ayrımı `ci.yml` (motor) ve `site.yml` (site) yapar.
