# AGENTS.md — Terraria Fargo's Souls Mod 2.0 (*Returnal*) Rehber & Build Motoru

Bu dosya, `c:\Users\uyurc\OneDrive\Desktop\ter` deposu üzerinde çalışacak tüm yapay zekâ ajanları ve geliştiriciler için proje kapsamını, dosya haritasını, veri akışını ve **tavizsiz mühendislik/doğrulama kurallarını** tanımlar.

---

## 1. Proje Nedir?

- **Oyun & Mod Kapsamı:** Saf **Terraria + Fargo's Souls Mod 2.0 (*Returnal*) + Fargo's Mutant Mod**.
- **YASAKLI MODLAR:** **Calamity Mod** veya başka herhangi bir büyük içerik modu **YOKTUR**. Hiçbir item, boss, mekanik veya öneri Calamity kaynaklı olamaz.
- **Öncelikli Hedef:** **Eternity-first** (Expert Dünya + `Mutant's Gift`), **Multiclass / OP Meta** (her boss öncesi o aşamadaki en güçlü sınıf, silah, zırh ve Enchantment/Force/Soul kombinasyonu).
- **Çıktılar:**
  1. Markdown formatında kapsamlı Türkçe rehberler (`00-INDEX.md` .. `05-...md`).
  2. Şeffaf, matematiksel build puanlama motoru (`data/score_builds.py`) ve veri aktarım hattı (`data/export_site_data.py`).
  3. Sunucu gerektirmeyen (`file://` uyumlu, sıfır CORS) interaktif web rehberi (`site/index.html`).

---

## 2. Dizin ve Dosya Haritası

Kök dizin: `c:\Users\uyurc\OneDrive\Desktop\ter\`

### Kök Rehber Dosyaları
| Dosya | Açıklama |
|---|---|
| `00-INDEX.md` | Ana içindekiler, kapsam özeti ve başlangıç kontrol listesi. |
| `01-Sistemler-ve-Zorluklar.md` | Fargo's Souls 2.0 (*Returnal*) değişiklikleri, zorluk farkları, Enchantment → Force → Soul → `Soul of Eternity` ağacı, Graze/Parry/Toggles ve Mutant Mod QoL sistemleri. |
| `02-Pre-Hardmode-Buildler.md` | Trojan Squirrel'dan Wall of Flesh'e kadar Pre-Hardmode boss öncesi OP build rehberi. |
| `03-Hardmode-Buildler.md` | Queen Slime'dan Moon Lord'a kadar Hardmode boss öncesi OP build rehberi. |
| `04-Post-Moon-Lord-Buildler.md` | 8 Champion, Eridanus, Abominationn, Mutant ve `Soul of Eternity` Post-Moon Lord rehberi. |
| `05-Puanlama-Sistemi-ve-En-Yuksek-Puanli-Buildler.md` | Matematiksel puanlama modeli, 35 bossun ağırlık profilleri ve rakip build karşılaştırmaları. |
| `AGENTS.md` | Bu dosya — ajan çalışma kuralları ve proje rehberi. |

### Veri, Katalog ve Puanlama Motoru (`data/`)
| Dosya | Açıklama |
|---|---|
| `data/mechanics-and-formulas.md` | Doğrulanmış Terraria + Fargo's Souls 2.0 savunma, DR, dodge, i-frame, parry, graze, reforge ve slot mekanik formülleri. |
| `data/boss-matrix.md` | 35 bossun tamamı için progression sırası, HP/savunma, zayıflık/güçlülük profili ve Eternity/Masochist davranış farkları. |
| `data/item-catalog.md` | Silah, zırh, aksesuar kataloğu. `export_docs.py` üretir, **elle düzenlemeyin**. |
| `data/v2-scoring-blueprint.md` | Puanlama motoru mimari tasarım dokümanı. |
| `data/score_builds.py` | 35 boss × rakip buildler × zorluklar için Python puanlama motoru. |
| `data/ease.py` | Kolaylık notu (1-5), en rahat build seçimi, 35 bossun taktikleri ve boss sonrası yapılacaklar (`BOSS_AFTER`). Güç puanını değiştirmez. |
| `data/vanilla_diff.py` | Vanilla'dan farklar, önem sırasına göre. 01'deki blok ve sitedeki sekme buradan üretilir. |
| `data/permanent.py` | Kalıcı eşyalar ve "basmalı mı" kararı. 01'deki blok ve sitedeki kart buradan üretilir. |
| `data/test_score_builds.py` | Motorun 14 otomatik testi (paralel; `python data/test_score_builds.py 3 14` yalnız o testleri çalıştırır). |
| `data/test_site.py` | Siteyi `file://` ile Playwright'ta açar; kıyaslama paneli motorla aynı puanı vermeli. |
| `data/export_docs.py` | Rehberlerdeki `<!-- MOTOR:... -->` bloklarını ve `item-catalog.md`'yi motordan yazar. Blokların içini elle düzenlemeyin. |
| `data/v4-degisiklikler.md` | v4 sonrası değişen değerler, kaynakları ve kalan TAHMİN'ler. |
| `data/export_site_data.py` | `score_builds.py` çıktısını ve boss/eşya meta verilerini tarayıcıya hazır JS dosyalarına dönüştüren dışa aktarım betiği. |

### İnteraktif Web Uygulaması (`site/`)
| Dosya | Açıklama |
|---|---|
| `site/index.html` | Uygulama kabuğu (sunucusuz `file://` açılabilir). |
| `site/styles.css` | Tüm arayüz stilleri, tema ve kompakt mod düzenleri. |
| `site/app.js` | Arama, zorluk seçici, boss/build görünümü, interaktif loadout/slot değiştirici ve canlı puanlama arayüzü mantığı. |
| `site/data/guide-data.js` | `export_site_data.py` tarafından üretilen ana veri dosyası (`window.GUIDE_DATA = ...;`). **Elle düzenlemeyin.** |
| `site/data/sprites.js` | `export_site_data.py` tarafından üretilen eşya/boss görsel haritası (`window.SPRITES = ...;`). **Elle düzenlemeyin.** |

### Yedekleme
| Dizin | Açıklama |
|---|---|
| `_backup_pre_v6/` | v6 öncesi durumun yedeği (salt-okunur). |
| `_backup_pre_v5/` | v5 öncesi durumun yedeği (salt-okunur). |
| `_backup_pre_v4/` | v4 öncesi durumun yedeği (salt-okunur). |
| `_backup_pre_v3/` | v3 revizyonu öncesi çalışma alanının tam ve temiz yedeği (yalnızca salt-okunur referans/geri dönüş içindir, üzerine yazmayın). |

---

## 3. Veri Akışı ve Derleme Komutları

Proje **sıfır-CORS / `file://` mimarisi** kullanır. `site/index.html` doğrudan yerel diskten tarayıcıyla açılır; `fetch()` veya XHR yerine `<script src="data/guide-data.js">` ve `<script src="data/sprites.js">` üzerinden `window.GUIDE_DATA` ve `window.SPRITES` global nesnelerini yükler.

```text
data/mechanics-and-formulas.md
data/boss-matrix.md
data/item-catalog.md
        │
        ▼
data/score_builds.py          ──(Python içe aktarım / JSON)──▶  data/export_site_data.py
                                                                        │
                                             ┌──────────────────────────┴──────────────────────────┐
                                             ▼                                                     ▼
                                 site/data/guide-data.js                              site/data/sprites.js
                                             └──────────────────────────┬──────────────────────────┘
                                                                        ▼
                                                     site/index.html + site/app.js + site/styles.css
                                                       (Doğrudan file:// ile çalışır, sunucu gerekmez)
```

### Temel Komutlar (PowerShell, kök dizinden çalıştırın)

```powershell
# 1. Puanlama motorunu çalıştır ve özet tabloyu gör
python data/score_builds.py

# 2. Puanlama motorundan ham JSON çıktısı al
python data/score_builds.py --json

# 3. Web sitesi veri dosyalarını (guide-data.js & sprites.js) yeniden üret
python data/export_site_data.py

# 4. Rehberlerdeki motor bloklarını ve item-catalog.md'yi yenile
python data/export_docs.py

# 5. Testler (14/14 ve site testi geçmeli)
python data/test_score_builds.py
python data/test_site.py
```

> **Kural:** `site/data/guide-data.js` ve `site/data/sprites.js` türetilmiş (generated) dosyalardır. Veri veya formül değişikliklerini daima `data/` altındaki kaynak dosyalarda yapıp `python data/export_site_data.py` ile yeniden üretin.

---

## 4. Kesin Mühendislik ve Doğrulama Kuralları

Bu depo üzerinde çalışan her ajan aşağıdaki kurallara **istisnasız** uymak zorundadır:

### 4.1. Wiki Doğrulama ve Kaynak Gösterme (Sıfır Tahmin)
- Her eşya statı, nerf/buff, set bonusu, boss HP/savunma değeri, aksesuar slot kuralı ve hasar/savunma formülü **mutlaka** şu resmi kaynaklardan biriyle doğrulanmalı ve yanında **tam URL kaynakçası** bulunmalıdır:
  - `https://fargosmods.wiki.gg/...`
  - `https://terraria.wiki.gg/...`
- Doğrulanamayan herhangi bir değer için **asla tahmin yürütmeyin** veya hafızadan sayı uydurmayın; açıkça **`DOĞRULANMADI`** yazın.
- Fargo's Souls 2.0 (*Returnal*) değişiklikleri ile eski 1.x veya vanilla Terraria kurallarını birbirine karıştırmayın.

### 4.2. Gerçek Stat Tabanlı Motor Kuralları (Sahte Puan Yasak)
- **DPS** ve **EHP** (Effective HP) hesaplamaları **doğrudan kuşanılan silah, zırh ve aksesuarların gerçek statlarından** (taban hasar, useTime/saldırı hızı, kritik şans, delme/hasar çarpanları, savunma, DR, maksimum HP, dodge/i-frame vb.) dinamik olarak hesaplanmalıdır.
- Silah değişimini, zırh değişimini veya boş bırakılan slotları görmezden gelen **sabit/hardcoded sahte puanlamalar kesinlikle yasaktır**.
- Bir slot boşaltıldığında veya daha zayıf/farklı bir eşya takıldığında DPS, EHP ve nihai build puanı deterministik ve anlamlı biçimde değişmelidir.

### 4.3. Zorluk Ayrımı ve Kesin Aksesuar Slot Limitleri
Dört zorluk modu birbirine karıştırılmadan **ayrı ayrı** modellenmelidir:
1. **Classic (Normal)** — Vanilla Normal kuralları (`0.50x` savunma, Eternity kapalı, Pre-HM `5` / HM+ `5` slot).
2. **Expert** — Vanilla Expert kuralları (`0.75x` savunma, Eternity kapalı, Pre-HM `5` / Post-WoF `Demon Heart` ile `6` slot).
3. **Eternity** — Expert Dünya + `Mutant's Gift` (`0.75x` savunma, Eternity drop'ları ve AI aktif, Pre-HM `5` / Post-WoF `6` / Post-Cultist `Mutant's Pact` ile `6 + 1 Fargo-only = 7` slot).
4. **Masochist** — Master Dünya + `Mutant's Gift` (`1.00x` savunma, Master +1 slot, Pre-HM `6` / Post-WoF `7` / Post-Cultist `Mutant's Pact` ile `7 + 1 Fargo-only = 8` slot; Masochist AI/hasar aktif, küresel +%10 düşman DR **yoktur**).

- Her aşama (Pre-Hardmode / Pre-Cultist Hardmode / Post-Cultist & Post-Moon Lord) için **kesin aksesuar slot sınırları** (`5/5`, `5/6`, `5/6/7`, `6/7/8`) uygulanmalıdır.
- **`Mutant's Pact`** (+1 ekstra aksesuar slotu) **Lunatic Cultist** Eternity düşüşüdür (`EModeNPCLoot.cs#L219-L224`, [Wiki: Mutant's Pact](https://fargosmods.wiki.gg/wiki/Mutant%27s_Pact)) ve yalnızca **Eternity/Masochist** modda Post-Lunatic Cultist aşamasından itibaren aktiftir; bu ek slot **yalnızca Fargo Enchantment / Force / Soul** kabul eder (`EModeAccessorySlot.cs#L20-L38`). Pre-Cultist bosslarda asla fazladan slot verilmemelidir.
- Eternity-only drop'lar ve Soul'lar Classic/Expert (Eternity kapalı) modlarda build'e dahil edilmemelidir.

- **Silah seçimi:** Ana silahı, minyonu ve nöbetçiyi motor seçer (`_pick_weapons`). Belirli bir silahı öne çıkarmak için elle atama yapmayın, `WEAPON_DB` satırını kaynağıyla düzeltin. `ÖLÇÜM`: oyun kodu ekransız çalıştırılarak ölçüldü. Yeni silahın menzilini `WEAPON_REACH`'e ekleyin.
- **Zırh ve boss satırları:** Sınıf başına başlığı olan setler `by_cls` ile girilir (değerler gövde ve bacağı içerir). `BOSSES` satırında HP, bossu öldürmek için verilmesi gereken toplam hasardır. Debuff bağışıklığı `DEBUFF_IMMUNE` tablosundadır.
- **İlerleme kapısı:** Yeni eşya eklerken `ITEM_MIN_BOSS` değerini tarifine/düşüşüne göre girin. İsabet sayısı gibi koddan okunamayan değerler `TAHMİN` diye işaretlenir; `close_options` bu tahmin %25 şaşarsa öne geçebilecek sınıfları listeler.

### 4.4. Yayın Öncesi Zorunlu Otomatik Testler
Motor veya site değişiklikleri tamamlandı sayılmadan önce aşağıdaki **5 otomatik doğrulama** eksiksiz çalıştırılmalı ve tamamı geçmelidir:

1. **Silah Değişim Hassasiyeti Testi (Weapon-Swap Sensitivity):** Aynı build içinde silah değiştirildiğinde DPS ve toplam puanın stat farkına paralel olarak değiştiğini doğrula.
2. **Ekipman Çıkarma Hassasiyeti Testi (Equipment-Removal Sensitivity):** Zırh veya aksesuar çıkarıldığında (boş slot bırakıldığında) DPS/EHP ve puanın düştüğünü, sistemin çökmediğini doğrula.
3. **Aday Sıra Değişmezliği Testi (Candidate-Order Invariance):** Bir boss için rakip build listesinin sırası karıştırılsa bile her build'in aynı mutlak puanı aldığını ve #1 kazananın değişmediğini doğrula.
4. **Kesin Slot Sınırı Testi (Strict Slot-Cap Test):** Tüm 35 boss × tüm zorluklar boyunca hiçbir önerilen build'in o aşama/zorluk için izin verilen aksesuar slot limitini (ve `Mutant's Pact` kapısını) aşmadığını doğrula.
5. **`file://` Playwright Kontrolü:** `site/index.html` dosyasını doğrudan `file:///` protokolüyle headless Playwright tarayıcısında aç; konsol hatası (`console.error` / `pageerror`) olmadığını, zorluk geçişlerinin, aramanın, boss seçimlerinin ve etkileşimli loadout değişikliklerinin sıfır CORS hatasıyla çalıştığını doğrula.
