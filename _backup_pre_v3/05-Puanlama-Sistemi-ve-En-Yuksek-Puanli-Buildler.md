# Fargo's Souls Mod 2.0 (*Returnal*) — Puanlama Sistemi ve Her Boss İçin En Yüksek Puanlı OP Build'ler

> **Kapsam:** Saf **Terraria 1.4.4+ & Fargo's Souls Mod 2.0 (*Returnal*) + Fargo's Mutant Mod** (Calamity YOK).
> **Tekrarlanabilirlik:** Bu rehberdeki **315 değerlendirmenin tamamı** (35 boss × 3 aday build × 3 zorluk) doğrudan [score_builds.py](./data/score_builds.py) motoru çalıştırılarak hesaplanmıştır. Doğrulamak için terminalde `python data/score_builds.py` çalıştırabilirsiniz.
> **Veri Kaynakları:** [mechanics-and-formulas.md](./data/mechanics-and-formulas.md) · [boss-matrix.md](./data/boss-matrix.md) · [item-catalog.md](./data/item-catalog.md)

---

## 1. Matematiksel Formüller ve 100 Puanlık Değerlendirme Metodolojisi

### 1.1. Oyuncu Savunma (Defense) ve Hasar Azaltma (DR) Formülü

Terraria 1.4.4+ ve saf Fargo's Souls 2.0'da oyuncu hasar aldığında **önce Defense**, ardından **toplamsal DR** (tavan `%75`) uygulanır. Saf Fargo's Souls'ta Calamity'deki gibi *Defense Damage* mekaniği **yoktur**:

$$\text{DamageTaken} = \max\!\left(1,\; \left\lfloor \left(\text{RawDamage} - \lceil \text{Defense}_{\text{eff}} \times k_{\text{diff}} \rceil \right) \times (1 - \text{DR}_{\text{eff}}) \right\rfloor \right)$$

| Zorluk Modu | Savunma Çarpanı ($k_{\text{diff}}$) | Pre-HM / HM Slot | Eternity Drop'ları | Özel Motor Kuralı |
| :--- | :---: | :---: | :---: | :--- |
| **Normal / Expert** *(Eternity KAPALI)* | **0.50x** *(Normal baz; Expert 0.75x)* | 5 / 5 *(Expert: 6)* | **KAPALI** | Eternity boss drop'ları ve özel debuff'lar devre dışı |
| **Eternity Mode** *(Expert + `Mutant's Gift`)* | **0.75x** | 5 / 6 | **AÇIK** | 2.0 boss AI, `Nullification Curse`, `Mutant Presence` (Faz 2) |
| **Masochist Mode** *(Master + `Mutant's Gift`)* | **1.00x** | 6 / 7 | **AÇIK** | +1 Master slot, +%10 düşman DR katsayısı, `Mobility`/`Sustain` ağırlığı +1, `Mutant Presence` (Faz 1'den itibaren!) |

### 1.2. Düşman Savunması, Zırh Delme ve Reforge Kırılma Matematiği

- **Düşman Savunması:** Tüm zorluklarda her zaman **0.50x** çalışır:
  $$\text{EnemyDef}_{\text{eff}} = \max(0,\; \text{EnemyDef} - \text{ArmorPen} - \text{DefShred}), \qquad \text{DamageDealt} = \max\!\left(1,\; \text{RawDamage} - \lceil \text{EnemyDef}_{\text{eff}} \times 0.5 \rceil\right)$$
- **`Ichor` (-15 Def) + `Betsy's Curse` (-40 Def):** Birlikte **-55 Defense** (+27.5 düz hasar/vuruş; kritiklerde +55 hasar/vuruş) kırar. Hardmode ortasından itibaren `Golden Shower` ve Post-Betsy'den itibaren `Betsy's Wrath` tüm sınıflarda yan silah olarak puan çarpanını ciddi biçimde yükseltir.
- **`Warding` vs `Menacing` vs `Lucky` Kuralı:** Toplamsal hasar bonusu $d$ ve kritik şansı $c$ ($c \le 1.0$) için beklenen DPS çarpanı:
  $$\text{DPS}_{\text{mult}} \propto (1 + d) \times (1 + c) \times \text{ShredFactor} \times \text{GrazeMult} \times (1 - \text{EnemyDR})$$
  - **Pre-Hardmode:** Boss vuruşları 34–85 ham hasar bandında olduğundan **Eternity (-15/vuruş)** ve **Masochist (-24/vuruş)** modlarında **`Warding`** devasa EHP (Hits-To-Die) kazandırır; Normal modda (`0.50x`) `Menacing`/`Lucky` öne geçebilir.
  - **Hardmode:** $d$ değeri `%50–%100+` bandına çıktığı için $d > c$ olur ve kritik atabilen sınıflarda **`Lucky`** (özellikle zırhlı bosslara karşı 2x kritik avantajıyla) `Menacing`'i geçer. Masochist'te `Warding` (`1.0x`, 7 slot = -28/vuruş) hâlâ çok güçlüdür.
  - **Post-Moon Lord & Mutant:** `Abominable Presence` (-15 Def/-15% DR) ve **`Mutant Presence` (Def ×0.5, DR ×0.5)** nedeniyle `Warding` verimi çöker; meta **`Lucky`** (%100 crit'e kadar) ve **`Menacing`** (Summoner, `Tin Enchantment`/`Terra Force` veya %100 crit üstü) üzerine kurulur.

### 1.3. Dodge, I-Frame, Parry, Graze ve Özel Boss Cezaları

- **`Hallowed Armor` vs `Hallowed Enchantment`:** `Holy Protection` (30 sn CD dodge) yalnızca **1.4 `Hallowed Armor` set bonusudur**; `Hallowed Enchantment` dodge vermez (iksir iyileştirmesini +%40 artırır ve mermi iten şok dalgası yayar). `Titanium Armor` da 1.4'te Shadow Dodge değil `Titanium Shards` verir.
- **Parry (`Silver Enchantment`):** 0.33 sn pencere, 100 düz blok, ~1.67 sn CD ve sonraki saldırıyı katlayan `Striking Moment` buff'ı.
- **Graze (`Sparkling Adoration` 1.25x → `Abominable Wand` 1.30x):** Mermileri sıyırarak çarpımsal hasar artışı sağlar; `Nekomi Armor` ve `Styx Armor` ile doğrudan sinerji yapar.
- **Motorun Uyguladığı Kritik Boss Cezaları (Eternity/Masochist):**
  1. **Skeletron Prime:** Pasif dodge `0.0` (etkisiz).
  2. **Banished Baron (`Oceanic Maul`):** Efektif Defense ×0.65, Max HP ×0.85.
  3. **Moon Lord (`Nullification Curse`):** Tek sınıflı build'lere **-%28 Burst / -%25 Homing / -%35 Debuff** cezası; 4-sınıf Multiclass rotasyonuna sinerji bonusu.
  4. **Champion of Life (DoT Direnci):** DoT odaklı build'lere **-%18 Burst** cezası.
  5. **Champion of Spirit (Hallowed Yansıtması):** Kontrolsüz homing mermilere **-%20 Homing / -%15 Sustain** riski; `Zenith` ve minyonlar yansımaz.
  6. **Abominationn (`Abominable Presence`):** -15 Def, -15% DR, Dodge = 0, Lifesteal iptal (Revive ödüllendirilir).
  7. **Mutant (`Mutant Presence`):** Eternity'de Faz 2 (%60 ağırlık), Masochist'te **tüm savaş (%100)** boyunca Def ×0.5, DR ×0.5, Dodge = 0, Lifesteal = 0, Soul toggle sinerjisi düşer; **Graze + Cheat-Death Revive (`Abominable Wand`) + Saf DPS** tek geçerli metadır.

### 1.4. 8 Eksenli 100 Puanlık Ağırlıklı Skor Formülü

Her build, [boss-matrix.md](./data/boss-matrix.md) içindeki 7 boss ağırlığı (`Burst DPS`, `Piercing/AoE`, `Homing/Uptime`, `Mobility/Dash`, `Defense/DR [EHP]`, `Sustain/Revive`, `Debuff Immunity`) ve 8. eksen olan **`Slot Consolidation & Synergy`** (ağırlık `6`; `Mutant Presence` altında `4`) üzerinden puanlanır:

$$\text{Score}_{100} = 100 \times \frac{\sum_{i=1}^{8} w_i \cdot s_i}{\sum_{i=1}^{8} w_i \cdot 10}$$

Burada `Defense/DR` skoru $s_{\text{def}}$ doğrudan **Hits-To-Die** ($\text{EHP} / \text{DamageTaken}$) formülünden, `Burst/Pierce/Homing` skorları ise $\text{DPS}_{\text{mult}}$ çarpanından dinamik olarak türetilir.

---

## 2. Özet Liderlik Tablosu: 35 Boss İçin #1 En Yüksek Puanlı Build'ler

| # | Boss | Aşama | Normal/Expert #1 (Puan) | Eternity #1 (Puan) | Masochist #1 (Puan) |
| :-: | :--- | :--- | :--- | :--- | :--- |
| 1 | `Trojan Squirrel` | Pre-HM 1 | **Piercing Jester Ranger** (`81.0`) | **Piercing Jester Ranger** (`81.4`) | **Piercing Jester Ranger** (`81.5`) |
| 2 | `King Slime` | Pre-HM 2 | **Jungle-Dash Kite Ranger** (`79.8`) | **Jungle-Dash Kite Ranger** (`79.7`) | **Jungle-Dash Kite Ranger** (`80.3`) |
| 3 | `Eye of Cthulhu` | Pre-HM 3 | **Slimy Fast-Fall + Ninja Ranger** (`81.3`) | **Slimy Fast-Fall + Ninja Ranger** (`82.5`) | **Slimy Fast-Fall + Ninja Ranger** (`83.2`) |
| 4 | `Cursed Coffin` | Pre-HM 4 | **Shield Dash + Snapthorn/Boomstick Hibrit** (`82.2`) | **Shield Dash + Snapthorn/Boomstick Hibrit** (`83.0`) | **Shield Dash + Snapthorn/Boomstick Hibrit** (`83.6`) |
| 5 | `Eater of Worlds` | Pre-HM 5a | **Jester/Vilethorn Piercing Specialist** (`83.4`) | **Jester/Vilethorn Piercing Specialist** (`83.0`) | **Jester/Vilethorn Piercing Specialist** (`83.1`) |
| 6 | `Brain of Cthulhu` | Pre-HM 5b | **Demon Scythe + Jester AoE Hibrit** (`85.1`) | **Demon Scythe + Jester AoE Hibrit** (`84.6`) | **Demon Scythe + Jester AoE Hibrit** (`84.6`) |
| 7 | `Queen Bee` | Pre-HM 6 | **Molten + Star Cannon / Boomstick Hibrit** (`87.0`) | **Molten + Star Cannon / Boomstick Hibrit** (`86.5`) | **Molten + Star Cannon / Boomstick Hibrit** (`86.8`) |
| 8 | `Skeletron` | Pre-HM 7 | **Bee Enchant + Bee's Knees / Beenades Ranger** (`86.9`) | **Bee Enchant + Bee's Knees / Beenades Ranger** (`88.0`) | **Bee Enchant + Bee's Knees / Beenades Ranger** (`88.3`) |
| 9 | `Deerclops` | Pre-HM 8 | **Necro + Hellwing/Star Cannon Ranger** (`85.4`) | **Necro + Hellwing/Star Cannon Ranger** (`86.1`) | **Necro + Hellwing/Star Cannon Ranger** (`86.4`) |
| 10 | `Deviantt (2.0)` | Pre-HM 9 | **Deer Sinew + Bee's Knees / Star Cannon Homing Ranger** (`87.1`) | **Deer Sinew + Bee's Knees / Star Cannon Homing Ranger** (`88.6`) | **Deer Sinew + Bee's Knees / Star Cannon Homing Ranger** (`89.1`) |
| 11 | `Wall of Flesh` | Pre-HM 10 | **Nekomi Graze + Hellwing/Star Cannon Multiclass** (`89.6`) | **Nekomi Graze + Hellwing/Star Cannon Multiclass** (`92.6`) | **Nekomi Graze + Hellwing/Star Cannon Multiclass** (`93.3`) |
| 12 | `Queen Slime` | HM 1 | **Wizard+Adamantite Dart/Stormbow Ranger** (`84.8`) | **Nekomi Graze + Sanguine/Blade Summon Hibrit** (`85.8`) | **Wizard+Adamantite Dart/Stormbow Ranger** (`85.7`) |
| 13 | `Banished Baron` | HM 2 | **Wizard+Tin/Adamantite Sanguine+Dart Homing Hibrit** (`85.4`) | **Wizard+Tin/Adamantite Sanguine+Dart Homing Hibrit** (`87.7`) | **Wizard+Tin/Adamantite Sanguine+Dart Homing Hibrit** (`88.0`) |
| 14 | `The Destroyer` | HM 3a | **Wizard+Adamantite Stormbow & Dart Piercer** (`84.4`) | **Wizard+Adamantite Stormbow & Dart Piercer** (`84.6`) | **Wizard+Adamantite Stormbow & Dart Piercer** (`84.5`) |
| 15 | `Skeletron Prime` | HM 3b | **Wizard+Adamantite Super Star Shooter / Megashark** (`86.8`) | **Wizard+Adamantite Super Star Shooter / Megashark** (`87.4`) | **Wizard+Adamantite Super Star Shooter / Megashark** (`87.4`) |
| 16 | `The Twins` | HM 3c | **Hallowed Dodge + Wizard+Tin Megashark/Onyx Ranger** (`88.6`) | **Hallowed Dodge + Wizard+Tin Megashark/Onyx Ranger** (`90.1`) | **Hallowed Dodge + Wizard+Tin Megashark/Onyx Ranger** (`91.0`) |
| 17 | `Lifelight` | HM 4 | **Hallowed + Chlorophyte Megashark + Wizard+Tin** (`89.6`) | **Hallowed + Chlorophyte Megashark + Wizard+Tin** (`91.7`) | **Hallowed + Chlorophyte Megashark + Wizard+Tin** (`93.0`) |
| 18 | `Plantera` | HM 5 | **Hallowed + Chlorophyte Megashark/Shotbow + Bionomic** (`89.2`) | **Hallowed + Chlorophyte Megashark/Shotbow + Bionomic** (`90.9`) | **Hallowed + Chlorophyte Megashark/Shotbow + Bionomic** (`91.1`) |
| 19 | `Golem` | HM 6 | **Terra Blade + Wizard+Spectre Tank Melee** (`89.9`) | **Terra Blade + Wizard+Spectre Tank Melee** (`90.7`) | **Terra Blade + Wizard+Spectre Tank Melee** (`90.6`) |
| 20 | `Betsy` | HM 7 | **Beetle Shell/Scale + Terra Blade + Wizard+Beetle Melee** (`90.0`) | **Beetle Shell/Scale + Terra Blade + Wizard+Beetle Melee** (`91.1`) | **Beetle Shell/Scale + Terra Blade + Wizard+Beetle Melee** (`91.2`) |
| 21 | `Duke Fishron` | HM 8 | **Betsy's Heart + Snowman/Chain Gun + Betsy's Wrath Ranger** (`90.5`) | **Betsy's Heart + Snowman/Chain Gun + Betsy's Wrath Ranger** (`92.5`) | **Betsy's Heart + Snowman/Chain Gun + Betsy's Wrath Ranger** (`92.9`) |
| 22 | `Empress of Light` | HM 9 | **Graze + Razorblade Typhoon / Betsy's Wrath Mage** (`89.8`) | **Graze + Razorblade Typhoon / Betsy's Wrath Mage** (`92.2`) | **Graze + Razorblade Typhoon / Betsy's Wrath Mage** (`92.7`) |
| 23 | `Lunatic Cultist` | HM 10 | **Heart of the Master + Terraprisma/Tsunami Multiclass** (`90.6`) | **Heart of the Master + Terraprisma/Tsunami Multiclass** (`92.6`) | **Heart of the Master + Terraprisma/Tsunami Multiclass** (`92.9`) |
| 24 | `Moon Lord` | HM 11 | **Gaia 4-Class Pillar Rotation (Nullification Counter)** (`90.2`) | **Gaia 4-Class Pillar Rotation (Nullification Counter)** (`93.0`) | **Gaia 4-Class Pillar Rotation (Nullification Counter)** (`93.3`) |
| 25 | `Champion of Timber` | Post-ML 1 | **Solar + Zenith + Chalice of the Moon** (`91.3`) | **Solar + Zenith + Chalice of the Moon** (`93.1`) | **Solar + Zenith + Chalice of the Moon** (`93.5`) |
| 26 | `Champion of Terra` | Post-ML 2 | **Solar + Zenith + Chalice Head-Sniper** (`91.3`) | **Solar + Zenith + Chalice Head-Sniper** (`93.2`) | **Solar + Zenith + Chalice Head-Sniper** (`93.7`) |
| 27 | `Champion of Earth` | Post-ML 3 | **Solar + Zenith + Terra Force Shield-Piercer** (`92.1`) | **Solar + Zenith + Terra Force Shield-Piercer** (`93.7`) | **Solar + Zenith + Terra Force Shield-Piercer** (`94.0`) |
| 28 | `Champion of Nature` | Post-ML 4 | **Solar + Zenith + Force of Earth + Terra Force** (`92.7`) | **Solar + Zenith + Force of Earth + Terra Force** (`94.7`) | **Solar + Zenith + Force of Earth + Terra Force** (`94.9`) |
| 29 | `Champion of Life` | Post-ML 5 | **Solar + Zenith + Force of Nature + Terra Force Direct Burst** (`92.0`) | **Solar + Zenith + Force of Nature + Terra Force Direct Burst** (`94.0`) | **Solar + Zenith + Force of Nature + Terra Force Direct Burst** (`94.1`) |
| 30 | `Champion of Shadow (Death)` | Post-ML 6 | **Solar + Zenith + Force of Life + Force of Earth Orb-Sweeper** (`93.4`) | **Solar + Zenith + Force of Life + Force of Earth Orb-Sweeper** (`95.4`) | **Solar + Zenith + Force of Life + Force of Earth Orb-Sweeper** (`95.6`) |
| 31 | `Champion of Spirit` | Post-ML 7 | **Solar + Zenith + Terraprisma + Force of Death (Reflect-Safe)** (`92.6`) | **Solar + Zenith + Terraprisma + Force of Death (Reflect-Safe)** (`94.6`) | **Solar + Zenith + Terraprisma + Force of Death (Reflect-Safe)** (`94.8`) |
| 32 | `Champion of Will` | Post-ML 8 | **Solar + Zenith + Force of Spirit (Revive) + Force of Death** (`91.9`) | **Solar + Zenith + Force of Spirit (Revive) + Force of Death** (`94.2`) | **Solar + Zenith + Force of Spirit (Revive) + Force of Death** (`94.0`) |
| 33 | `Eridanus, Champion of Cosmos` | Post-ML 9 | **Solar + Zenith + Force of Spirit/Death/Life + Chalice** (`92.7`) | **Solar + Zenith + Force of Spirit/Death/Life + Chalice** (`95.1`) | **Solar + Zenith + Force of Spirit/Death/Life + Chalice** (`94.9`) |
| 34 | `Abominationn` | Post-ML 10 | **Solar + Zenith + Force of Cosmos + Force of Life Tank** (`91.4`) | **Eridanus 4-Class Rotation + Force of Cosmos + Graze** (`92.2`) | **Eridanus 4-Class Rotation + Force of Cosmos + Graze** (`92.4`) |
| 35 | `Mutant` | Post-ML 11 | **Styx Graze + Abominable Wand + Mega Souls (Endgame Meta)** (`93.4`) | **Styx Graze + Abominable Wand + Mega Souls (Endgame Meta)** (`97.1`) | **Styx Graze + Abominable Wand + Mega Souls (Endgame Meta)** (`96.5`) |

> **Zorluklar Arası Kazanan Değişimine Dikkat:** Örneğin **#12 `Queen Slime`** savaşında Normal/Expert ve Masochist'te `Wizard+Adamantite Dart/Stormbow Ranger` kazanırken Eternity'de `Nekomi Graze + Sanguine/Blade Summon Hibrit` öne geçer; **#34 `Abominationn`** savaşında ise Normal/Expert'te `Solar + Zenith + Force of Cosmos` kazanırken Eternity ve Masochist'te `Eridanus 4-Class Rotation + Force of Cosmos + Graze` #1 olur!

---

## 3. Pre-Hardmode Bossları (1–11)

### 1. `Trojan Squirrel` (Pre-HM 1)

- **Güçlülük / Tehditler:** Erken oyunda zıplama temas hasarı ve yoğun palamut/sincap salvosu
- **Zayıflık / Karşı Oyun:** Çoklu hitbox (baş + yan kollar), saldırı animasyonunda yön kilidi
- **Ağırlık Profili (0–10):** Burst `5` · Pierce/AoE `9` · Homing `4` · Mobility `5` · Def/DR `6` · Sustain `4` · Debuff `2`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Piercing Jester Ranger** 🏆 | Ranged | `81.0` | **`81.4`** (16.7 vuruş) | **`81.5`** (15.8 vuruş) | #1 Eternity Meta |
| **Snapthorn + Flinx Summon/Whip** | Summon | `78.5` | **`79.0`** (16.7 vuruş) | **`78.2`** (15.0 vuruş) | Alternatif |
| **Tungsten Tank Melee** | Melee | `72.3` | **`72.3`** (23.1 vuruş) | **`71.8`** (23.1 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `81.4/100`):** **Piercing Jester Ranger**
- **Silahlar:** `Platinum/Gold Bow` + `Jester's Arrow`, `Boomstick`
- **Zırh:** `Fossil Armor` (veya `Platinum Armor`)
- **Aksesuarlar:** `Hermes Boots`, `Cloud in a Bottle`, `Jungle Enchantment`, `Boreal Wood Enchantment`, `Fossil Enchantment`
- **Reforge:** Normal/Expert: `Menacing` · Eternity: `Warding` · Masochist: `Warding`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda aynı çekirdek dizilim doğrudan çalışır (`Menacing` reforge). | **Masochist (+1 Master Slot):** Aynı kazanan (`81.5`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Warding` reforge eklenir.

### 2. `King Slime` (Pre-HM 2)

- **Güçlülük / Tehditler:** Zıplama sonrası mermi yağmuru, %50 altı spike halkası, `Slimed` yavaşlatması
- **Zayıflık / Karşı Oyun:** Uzun düz platformda tek yönlü kite + AoE slime temizliği
- **Ağırlık Profili (0–10):** Burst `5` · Pierce/AoE `6` · Homing `5` · Mobility `8` · Def/DR `6` · Sustain `5` · Debuff `6`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Jungle-Dash Kite Ranger** 🏆 | Ranged | `79.8` | **`79.7`** (12.4 vuruş) | **`80.3`** (10.9 vuruş) | #1 Eternity Meta |
| **Snapthorn + Cactus AoE Summoner** | Summon | `78.9` | **`78.8`** (12.4 vuruş) | **`78.3`** (10.9 vuruş) | Alternatif |
| **Silver Parry Melee Tank** | Melee | `74.6` | **`74.4`** (15.0 vuruş) | **`73.8`** (13.3 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `79.7/100`):** **Jungle-Dash Kite Ranger**
- **Silahlar:** `Boomstick` / `Minishark` + `Platinum Bow` (`Frostburn/Jester's Arrow`)
- **Zırh:** `Fossil Armor`
- **Aksesuarlar:** `Hermes/Spectre Boots`, `Cloud in a Bottle`, `Jungle Enchantment`, `Boreal Wood Enchantment`, `Fossil Enchantment`
- **Reforge:** Normal/Expert: `Menacing` · Eternity: `Warding` · Masochist: `Warding`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda aynı çekirdek dizilim doğrudan çalışır (`Menacing` reforge). | **Masochist (+1 Master Slot):** Aynı kazanan (`80.3`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Warding` reforge eklenir.

### 3. `Eye of Cthulhu` (Pre-HM 3)

- **Güçlülük / Tehditler:** Faz 2 M-şekilli dash zincirleri, `Demon Sight` izleri, `Berserked`
- **Zayıflık / Karşı Oyun:** Dikey kaçış + `Slimy Shield` fast-fall + `Cactus` ile Servant temizliği
- **Ağırlık Profili (0–10):** Burst `6` · Pierce/AoE `5` · Homing `7` · Mobility `9` · Def/DR `5` · Sustain `5` · Debuff `5`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Slimy Fast-Fall + Ninja Ranger** 🏆 | Ranged | `81.3` | **`82.5`** (11.8 vuruş) | **`83.2`** (9.8 vuruş) | #1 Eternity Meta |
| **Snapthorn + Flinx + Cactus Hibrit** | Multiclass | `81.0` | **`82.2`** (12.9 vuruş) | **`81.5`** (10.8 vuruş) | Alternatif |
| **Jungle Mage (`Diamond Staff` / `Vilethorn`)** | Magic | `76.2` | **`77.0`** (11.8 vuruş) | **`76.4`** (9.8 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `82.5/100`):** **Slimy Fast-Fall + Ninja Ranger**
- **Silahlar:** `Boomstick` / `Minishark` + `Tendon/Demon Bow` (`Frostburn Arrow`)
- **Zırh:** `Fossil Armor` (veya `Platinum Armor`)
- **Aksesuarlar:** `Spectre Boots`, `Slimy Shield`, `Jungle Enchantment`, `Ninja Enchantment`, `Fossil Enchantment`
- **Reforge:** Normal/Expert: `Lucky` · Eternity: `Warding` · Masochist: `Warding`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda Eternity drop'ları yerine eşdeğer vanilla/Enchantment aksesuarları + `Lucky` reforge tercih edilir. | **Masochist (+1 Master Slot):** Aynı kazanan (`83.2`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Warding` reforge eklenir.

### 4. `Cursed Coffin` (Pre-HM 4)

- **Güçlülük / Tehditler:** Kapalı piramit arenası (kaçışta kum duvarı/geri çekme) ve dar alanda temas hasarı
- **Zayıflık / Karşı Oyun:** Piramit içi platform düzeni + `Shield of Cthulhu` dash + homing/hibrit uptime
- **Ağırlık Profili (0–10):** Burst `6` · Pierce/AoE `5` · Homing `7` · Mobility `8` · Def/DR `6` · Sustain `6` · Debuff `6`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Shield Dash + Snapthorn/Boomstick Hibrit** 🏆 | Multiclass | `82.2` | **`83.0`** (10.5 vuruş) | **`83.6`** (8.9 vuruş) | #1 Eternity Meta |
| **Leash of Cthulhu + Silver Parry Melee** | Melee | `79.5` | **`79.1`** (10.8 vuruş) | **`78.4`** (9.1 vuruş) | Alternatif |
| **Water/Gem Ricochet Mage** | Magic | `76.6` | **`77.5`** (9.5 vuruş) | **`76.8`** (8.0 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `83.0/100`):** **Shield Dash + Snapthorn/Boomstick Hibrit**
- **Silahlar:** `Boomstick` + `Snapthorn` + `Flinx Staff`
- **Zırh:** `Platinum Armor`
- **Aksesuarlar:** `Shield of Cthulhu`, `Spectre Boots`, `Slimy Shield`, `Fossil Enchantment`, `Gladiator Enchantment`
- **Reforge:** Normal/Expert: `Menacing` · Eternity: `Warding` · Masochist: `Warding`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda Eternity drop'ları yerine eşdeğer vanilla/Enchantment aksesuarları + `Menacing` reforge tercih edilir. | **Masochist (+1 Master Slot):** Aynı kazanan (`83.6`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Warding` reforge eklenir.

### 5. `Eater of Worlds` (Pre-HM 5a)

- **Güçlülük / Tehditler:** Koordineli segment atışları, agresif bölünme ve `Rotting` debuff'ı
- **Zayıflık / Karşı Oyun:** Ekstrem Piercing/AoE zafiyeti (`Jester's Arrow`, `Vilethorn`, `Demon Scythe`)
- **Ağırlık Profili (0–10):** Burst `5` · Pierce/AoE `10` · Homing `5` · Mobility `6` · Def/DR `7` · Sustain `6` · Debuff `7`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Jester/Vilethorn Piercing Specialist** 🏆 | Ranged | `83.4` | **`83.0`** (9.8 vuruş) | **`83.1`** (8.2 vuruş) | #1 Eternity Meta |
| **Demon Scythe Piercing Mage** | Magic | `80.7` | **`80.2`** (9.1 vuruş) | **`79.2`** (7.5 vuruş) | Alternatif |
| **Ball O' Hurt + Blade of Grass Flail Tank** | Melee | `79.8` | **`79.2`** (10.0 vuruş) | **`78.4`** (8.3 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `83.0/100`):** **Jester/Vilethorn Piercing Specialist**
- **Silahlar:** `Demon/Tendon Bow` (`Jester's Arrow`) + `Spiky Ball` + `Vilethorn`
- **Zırh:** `Platinum Armor` (veya `Fossil Armor`)
- **Aksesuarlar:** `Shield of Cthulhu`, `Spectre Boots`, `Slimy Shield`, `Cactus Enchantment`, `Fossil Enchantment`
- **Reforge:** Normal/Expert: `Menacing` · Eternity: `Warding` · Masochist: `Warding`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda aynı çekirdek dizilim doğrudan çalışır (`Menacing` reforge). | **Masochist (+1 Master Slot):** Aynı kazanan (`83.1`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Warding` reforge eklenir.

### 6. `Brain of Cthulhu` (Pre-HM 5b)

- **Güçlülük / Tehditler:** Kavisli `Ichor`/`Confused` mermileri, Faz 2 illüzyonları ve `Bloodthirsty`
- **Zayıflık / Karşı Oyun:** Faz 1 `Creeper` sürüsüne geniş AoE + Faz 2 ışık halkası okuması/homing
- **Ağırlık Profili (0–10):** Burst `6` · Pierce/AoE `9` · Homing `7` · Mobility `7` · Def/DR `6` · Sustain `5` · Debuff `8`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Demon Scythe + Jester AoE Hibrit** 🏆 | Multiclass | `85.1` | **`84.6`** (9.1 vuruş) | **`84.6`** (7.7 vuruş) | #1 Eternity Meta |
| **Snapthorn + Vampire Frog Summoner** | Summon | `82.5` | **`82.0`** (8.3 vuruş) | **`81.2`** (7.0 vuruş) | Alternatif |
| **Rotted Fork + Leash Knockback Melee** | Melee | `79.0` | **`78.5`** (9.3 vuruş) | **`77.8`** (7.8 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `84.6/100`):** **Demon Scythe + Jester AoE Hibrit**
- **Silahlar:** `Demon Scythe` + `Tendon Bow` (`Jester's Arrow`) + `Snapthorn`
- **Zırh:** `Platinum Armor`
- **Aksesuarlar:** `Shield of Cthulhu`, `Spectre Boots`, `Slimy Shield`, `Cactus Enchantment`, `Fossil Enchantment`
- **Reforge:** Normal/Expert: `Menacing` · Eternity: `Warding` · Masochist: `Warding`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda aynı çekirdek dizilim doğrudan çalışır (`Menacing` reforge). | **Masochist (+1 Master Slot):** Aynı kazanan (`84.6`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Warding` reforge eklenir.

### 7. `Queen Bee` (Pre-HM 6)

- **Güçlülük / Tehditler:** Kapalı Jungle arenasında agresif dash zincirleri, `Infested`/`Poisoned`
- **Zayıflık / Karşı Oyun:** Çok katlı yeraltı arenası + `Bezoar` + fast-fall ile yatay dash kaçışı
- **Ağırlık Profili (0–10):** Burst `7` · Pierce/AoE `5` · Homing `7` · Mobility `8` · Def/DR `6` · Sustain `6` · Debuff `8`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Molten + Star Cannon / Boomstick Hibrit** 🏆 | Multiclass | `87.0` | **`86.5`** (10.5 vuruş) | **`86.8`** (8.7 vuruş) | #1 Eternity Meta |
| **Obsidian Whip-Stack Summoner** | Summon | `84.6` | **`84.0`** (7.5 vuruş) | **`83.0`** (6.2 vuruş) | Alternatif |
| **Volcano + Molten Aura Tank Melee** | Melee | `80.2` | **`79.7`** (10.8 vuruş) | **`78.7`** (8.9 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `86.5/100`):** **Molten + Star Cannon / Boomstick Hibrit**
- **Silahlar:** `Star Cannon` + `Boomstick` + `Imp Staff` / `Snapthorn`
- **Zırh:** `Molten Armor` (veya `Crimson/Shadow Armor`)
- **Aksesuarlar:** `Shield of Cthulhu`, `Lightning/Frostspark Boots`, `Slimy Shield`, `Worm Scarf`/`Brain of Confusion`, `Bezoar` + `Fossil Enchantment`
- **Reforge:** Normal/Expert: `Menacing` · Eternity: `Warding` · Masochist: `Warding`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda aynı çekirdek dizilim doğrudan çalışır (`Menacing` reforge). | **Masochist (+1 Master Slot):** Aynı kazanan (`86.8`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Warding` reforge eklenir.

### 8. `Skeletron` (Pre-HM 7)

- **Güçlülük / Tehditler:** Bağımsız el koordinasyonu, kemik dalgaları ve `Lethargic` debuff'ı
- **Zayıflık / Karşı Oyun:** Önce iki eli piercing/homing ile indirip kafa etrafında daire çizmek
- **Ağırlık Profili (0–10):** Burst `6` · Pierce/AoE `7` · Homing `7` · Mobility `8` · Def/DR `6` · Sustain `6` · Debuff `6`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Bee Enchant + Bee's Knees / Beenades Ranger** 🏆 | Ranged | `86.9` | **`88.0`** (8.9 vuruş) | **`88.3`** (7.4 vuruş) | #1 Eternity Meta |
| **Obsidian Whip + Hornet/Imp Summoner** | Summon | `82.5` | **`83.1`** (6.6 vuruş) | **`82.1`** (5.3 vuruş) | Alternatif |
| **Molten Aura + Volcano / Starfury Melee** | Melee | `80.0` | **`79.4`** (9.1 vuruş) | **`78.5`** (7.5 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `88.0/100`):** **Bee Enchant + Bee's Knees / Beenades Ranger**
- **Silahlar:** `The Bee's Knees` + `Beenades` + `Star Cannon`
- **Zırh:** `Molten Armor` (veya `Fossil Armor`)
- **Aksesuarlar:** `Shield of Cthulhu`, `Terraspark Boots`, `The Queen's Stinger`, `Bee Enchantment`, `Worm Scarf`/`Fossil Enchantment`
- **Reforge:** Normal/Expert: `Menacing` · Eternity: `Warding` · Masochist: `Warding`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda Eternity drop'ları yerine eşdeğer vanilla/Enchantment aksesuarları + `Menacing` reforge tercih edilir. | **Masochist (+1 Master Slot):** Aynı kazanan (`88.3`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Warding` reforge eklenir.

### 9. `Deerclops` (Pre-HM 8)

- **Güçlülük / Tehditler:** Platform cezası, karanlıkta `Shadow Hand` ve buz dalgaları
- **Zayıflık / Karşı Oyun:** İyi aydınlatılmış **katı zemin** (platformsuz!) + yüksek tek hedef burst
- **Ağırlık Profili (0–10):** Burst `7` · Pierce/AoE `4` · Homing `6` · Mobility `8` · Def/DR `6` · Sustain `5` · Debuff `6`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Necro + Hellwing/Star Cannon Ranger** 🏆 | Ranged | `85.4` | **`86.1`** (7.5 vuruş) | **`86.4`** (6.2 vuruş) | #1 Eternity Meta |
| **Night's Edge + Molten Aura Tank Melee** | Melee | `81.6` | **`82.3`** (8.3 vuruş) | **`81.3`** (6.9 vuruş) | Alternatif |
| **Spinal Tap + Obsidian Summoner** | Summon | `81.7` | **`82.0`** (6.1 vuruş) | **`81.1`** (4.9 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `86.1/100`):** **Necro + Hellwing/Star Cannon Ranger**
- **Silahlar:** `Star Cannon` + `Hellwing Bow` + `The Bee's Knees`
- **Zırh:** `Necro Armor`
- **Aksesuarlar:** `Shield of Cthulhu`, `Terraspark Boots`, `Necromantic Brew`, `Worm Scarf`, `Fossil Enchantment`
- **Reforge:** Normal/Expert: `Lucky` · Eternity: `Warding` · Masochist: `Warding`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda Eternity drop'ları yerine eşdeğer vanilla/Enchantment aksesuarları + `Lucky` reforge tercih edilir. | **Masochist (+1 Master Slot):** Aynı kazanan (`86.4`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Warding` reforge eklenir.

### 10. `Deviantt (2.0)` (Pre-HM 9)

- **Güçlülük / Tehditler:** 2.0 Touhou bullet-hell, **sahte can kalpleri** ve `Lovestruck`
- **Zayıflık / Karşı Oyun:** `Deer Sinew` yerleşik dash + homing/otonom DPS ile gözü karakterde tutmak
- **Ağırlık Profili (0–10):** Burst `7` · Pierce/AoE `4` · Homing `9` · Mobility `10` · Def/DR `5` · Sustain `7` · Debuff `7`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Deer Sinew + Bee's Knees / Star Cannon Homing Ranger** 🏆 | Ranged | `87.1` | **`88.6`** (6.9 vuruş) | **`89.1`** (5.6 vuruş) | #1 Eternity Meta |
| **Spinal Tap + Imp/Hornet + Deer Sinew Summoner** | Summon | `83.9` | **`85.2`** (5.5 vuruş) | **`84.3`** (4.4 vuruş) | Alternatif |
| **Night's Edge + Silver Parry Tank** | Melee | `79.0` | **`80.1`** (7.3 vuruş) | **`79.4`** (6.1 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `88.6/100`):** **Deer Sinew + Bee's Knees / Star Cannon Homing Ranger**
- **Silahlar:** `The Bee's Knees` + `Star Cannon` + `Phoenix Blaster` (`Meteor Shot`)
- **Zırh:** `Necro Armor` (veya `Molten Armor` Maso)
- **Aksesuarlar:** `Terraspark Boots`, `Necromantic Brew`, `Bee Enchantment`, `Worm Scarf`, `Fossil Enchantment` (+ `Deer Sinew` kalıcı!)
- **Reforge:** Normal/Expert: `Lucky` · Eternity: `Warding` · Masochist: `Warding`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda Eternity drop'ları yerine eşdeğer vanilla/Enchantment aksesuarları + `Lucky` reforge tercih edilir. | **Masochist (+1 Master Slot):** Aynı kazanan (`89.1`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Warding` reforge eklenir.

### 11. `Wall of Flesh` (Pre-HM 10)

- **Güçlülük / Tehditler:** Mesafe kısıtlaması (`Tongue`), dönüşümlü göz zayıflığı + `Deathray`, `The Hungry`
- **Zayıflık / Karşı Oyun:** Uzun `Instabridge` + delici burst (`Hellwing`/`Star Cannon`) + `Nekomi` Graze
- **Ağırlık Profili (0–10):** Burst `9` · Pierce/AoE `8` · Homing `6` · Mobility `8` · Def/DR `5` · Sustain `6` · Debuff `6`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Nekomi Graze + Hellwing/Star Cannon Multiclass** 🏆 | Multiclass | `89.6` | **`92.6`** (6.6 vuruş) | **`93.3`** (5.3 vuruş) | #1 Eternity Meta |
| **Necro + Beenades/Hellwing Pure Ranger** | Ranged | `87.2` | **`87.6`** (5.3 vuruş) | **`86.6`** (4.8 vuruş) | Alternatif |
| **Night's Edge + Molten Aura Melee** | Melee | `83.3` | **`84.0`** (6.5 vuruş) | **`83.1`** (5.3 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `92.6/100`):** **Nekomi Graze + Hellwing/Star Cannon Multiclass**
- **Silahlar:** `Hellwing Bow` + `Star Cannon` + `Night's Edge` + `Imp Staff`
- **Zırh:** `Nekomi Armor`
- **Aksesuarlar:** `Zephyr Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Worm Scarf`, `Fossil Enchantment` (+ `Deer Sinew`)
- **Reforge:** Normal/Expert: `Menacing` · Eternity: `Warding` · Masochist: `Warding`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda Eternity boss drop'ları kapalıdır; `Menacing` reforge ile Eternity aksesuarları yerine sınıf Emblem'i, `Worm Scarf`/`Brain of Confusion`, `Ankh Shield` veya `Wizard Enchantment` + temel Enchantment kullanılır. | **Masochist (+1 Master Slot):** Aynı kazanan (`93.3`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Warding` reforge eklenir.

## 4. Hardmode Bossları (12–24)

### 12. `Queen Slime` (HM 1)

- **Güçlülük / Tehditler:** Faz 2 uçuşta kristal yağmuru, `Sparkle Slimed` ve `Illuminated`
- **Zayıflık / Karşı Oyun:** Erken HM kanatları + `Wizard Enchantment` Force yükseltmesi + AoE
- **Ağırlık Profili (0–10):** Burst `6` · Pierce/AoE `7` · Homing `7` · Mobility `8` · Def/DR `6` · Sustain `6` · Debuff `6`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Nekomi Graze + Sanguine/Blade Summon Hibrit** 🏆 | Multiclass | `83.4` | **`85.8`** (5.5 vuruş) | **`84.8`** (4.4 vuruş) | #1 Eternity Meta |
| **Wizard+Adamantite Dart/Stormbow Ranger** | Ranged | `84.8` | **`85.4`** (4.7 vuruş) | **`85.7`** (4.7 vuruş) | Alternatif |
| **Shadowflame + Titanium Shards Melee** | Melee | `82.3` | **`82.7`** (7.3 vuruş) | **`81.9`** (6.0 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `85.8/100`):** **Nekomi Graze + Sanguine/Blade Summon Hibrit**
- **Silahlar:** `Sanguine Staff` + `Cool Whip` + `Dart Rifle` (`Ichor Darts`)
- **Zırh:** `Forbidden Armor` (veya `Titanium`)
- **Aksesuarlar:** `Frozen Wings`, `Aeolus Boots`, `Sparkling Adoration`, `Wizard Enchantment` -> `Palladium Enchantment`, `Supreme Deathbringer Fairy`, `Worm Scarf`
- **Reforge:** Normal/Expert: `Menacing` · Eternity: `Warding` · Masochist: `Warding`
- **Zorluk Uyarlaması:** **Normal/Expert #1 Değişir:** **Wizard+Adamantite Dart/Stormbow Ranger** (`84.8`) — `Dart Rifle/Pistol` (`Ichor/Crystal Darts`) + `Daedalus Stormbow` + `Golden Shower` / `Titanium Armor` (1.4 Shards) | **Masochist #1 Değişir:** **Wizard+Adamantite Dart/Stormbow Ranger** (`85.7`) — `Dart Rifle/Pistol` (`Ichor/Crystal Darts`) + `Daedalus Stormbow` + `Golden Shower` / `Titanium Armor` (1.4 Shards) (`Warding`)

### 13. `Banished Baron` (HM 2)

- **Güçlülük / Tehditler:** `Oceanic Maul` (zırh + max HP kırma!), nükleer torpido, Faz 2 girdap duvarı
- **Zayıflık / Karşı Oyun:** Zırh yığmak yerine maksimum mobilite + homing uptime (`Oceanic Maul` karşıtı)
- **Aktif Motor Kuralları (Eternity/Masochist):** `Oceanic Maul` (Zırh & Max HP Kırma)
- **Ağırlık Profili (0–10):** Burst `7` · Pierce/AoE `5` · Homing `8` · Mobility `9` · Def/DR `4` · Sustain `6` · Debuff `8`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Wizard+Tin/Adamantite Sanguine+Dart Homing Hibrit** 🏆 | Multiclass | `85.4` | **`87.7`** (2.8 vuruş) | **`88.0`** (2.3 vuruş) | #1 Eternity Meta |
| **Wizard+Forbidden Sky Fracture Mage** | Magic | `81.3` | **`83.1`** (2.5 vuruş) | **`81.7`** (2.1 vuruş) | Alternatif |
| **Titanium Shards + Bananarang Melee** | Melee | `79.7` | **`79.7`** (4.2 vuruş) | **`79.0`** (3.3 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `87.7/100`):** **Wizard+Tin/Adamantite Sanguine+Dart Homing Hibrit**
- **Silahlar:** `Sanguine Staff` + `Onyx Blaster`/`Dart Rifle` (`Ichor`) + `Golden Shower`
- **Zırh:** `Titanium Armor` (veya `Frost Armor`)
- **Aksesuarlar:** `Gelic Wings`, `Aeolus Boots`, `Sparkling Adoration`, `Wizard Enchantment` -> `Adamantite Enchantment`, `Supreme Deathbringer Fairy`, `Ranger Emblem`
- **Reforge:** Normal/Expert: `Lucky` · Eternity: `Lucky` · Masochist: `Lucky/Warding`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda Eternity drop'ları yerine eşdeğer vanilla/Enchantment aksesuarları + `Lucky` reforge tercih edilir. | **Masochist (+1 Master Slot):** Aynı kazanan (`88.0`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Lucky/Warding` reforge eklenir.

### 14. `The Destroyer` (HM 3a)

- **Güçlülük / Tehditler:** Sabit kampı cezalandıran lazer ızgaraları, `Probe` sürüsü ve `Lightning Rod`
- **Zayıflık / Karşı Oyun:** Ekstrem Piercing/AoE (`Daedalus Stormbow` + `Dart Rifle` + `Nimbus Rod`)
- **Ağırlık Profili (0–10):** Burst `6` · Pierce/AoE `10` · Homing `5` · Mobility `7` · Def/DR `7` · Sustain `6` · Debuff `7`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Wizard+Adamantite Stormbow & Dart Piercer** 🏆 | Ranged | `84.4` | **`84.6`** (3.7 vuruş) | **`84.5`** (3.5 vuruş) | #1 Eternity Meta |
| **Drippler Crippler + Titanium Tank Melee** | Melee | `82.7` | **`81.9`** (5.6 vuruş) | **`80.9`** (4.4 vuruş) | Alternatif |
| **Wizard+Forbidden Tome/Meteor Staff Mage** | Magic | `82.4` | **`81.4`** (3.6 vuruş) | **`80.2`** (3.3 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `84.6/100`):** **Wizard+Adamantite Stormbow & Dart Piercer**
- **Silahlar:** `Daedalus Stormbow` (`Holy/Jester's Arrow`) + `Dart Rifle` (`Crystal/Cursed Darts`) + `Nimbus Rod`
- **Zırh:** `Adamantite Armor` (veya `Titanium Armor`)
- **Aksesuarlar:** `Gelic/Frozen Wings`, `Aeolus Boots`, `Wizard Enchantment` -> `Adamantite Enchantment`, `Ranger Emblem`, `Worm Scarf`, `Rusted Oxygen Tank`
- **Reforge:** Normal/Expert: `Lucky` · Eternity: `Lucky` · Masochist: `Warding`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda Eternity drop'ları yerine eşdeğer vanilla/Enchantment aksesuarları + `Lucky` reforge tercih edilir. | **Masochist (+1 Master Slot):** Aynı kazanan (`84.5`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Warding` reforge eklenir.

### 15. `Skeletron Prime` (HM 3b)

- **Güçlülük / Tehditler:** 4 kol eşzamanlı saldırı, kafatası halkaları, `Defenseless` + dodge yasağı
- **Zayıflık / Karşı Oyun:** Delici/çoklu-kol hasarı + `Ichor` defans kırma; **Eternity'de dodge KAPALI!**
- **Aktif Motor Kuralları (Eternity/Masochist):** Pasif Dodge KAPALI
- **Ağırlık Profili (0–10):** Burst `7` · Pierce/AoE `8` · Homing `7` · Mobility `8` · Def/DR `6` · Sustain `6` · Debuff `7`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Wizard+Adamantite Super Star Shooter / Megashark** 🏆 | Ranged | `86.8` | **`87.4`** (3.5 vuruş) | **`87.4`** (3.2 vuruş) | #1 Eternity Meta |
| **Wizard+Titanium Shadowflame/Drippler Tank** | Melee | `83.6` | **`83.7`** (5.1 vuruş) | **`82.8`** (4.1 vuruş) | Alternatif |
| **Sanguine + Durendal + Occultist Summoner** | Summon | `81.4` | **`81.7`** (3.8 vuruş) | **`80.9`** (3.0 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `87.4/100`):** **Wizard+Adamantite Super Star Shooter / Megashark**
- **Silahlar:** `Super Star Shooter` + `Megashark` (`Ichor/Crystal Bullets`) + `Golden Shower`
- **Zırh:** `Adamantite Armor` (veya `Titanium` — Prime'da Hallowed dodge KAPALI!)
- **Aksesuarlar:** `Gelic/Frozen Wings`, `Aeolus Boots`, `Wizard Enchantment` -> `Adamantite Enchantment`, `Sharpshooter's Essence`, `Ground Stick`, `Worm Scarf`
- **Reforge:** Normal/Expert: `Lucky` · Eternity: `Lucky` · Masochist: `Warding`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda Eternity drop'ları yerine eşdeğer vanilla/Enchantment aksesuarları + `Lucky` reforge tercih edilir. | **Masochist (+1 Master Slot):** Aynı kazanan (`87.4`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Warding` reforge eklenir.

### 16. `The Twins` (HM 3c)

- **Güçlülük / Tehditler:** Senkronize kaçış kapatma, Faz 2 dash + lazer çapraz ateşi, `Cursed Inferno`/`Ichor`
- **Zayıflık / Karşı Oyun:** Tek göze odaklanma (Focus Fire) + `Hallowed Armor` `Holy Protection` + `Tin` crit
- **Ağırlık Profili (0–10):** Burst `8` · Pierce/AoE `5` · Homing `9` · Mobility `9` · Def/DR `6` · Sustain `7` · Debuff `8`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Hallowed Dodge + Wizard+Tin Megashark/Onyx Ranger** 🏆 | Ranged | `88.6` | **`90.1`** (4.1 vuruş) | **`91.0`** (3.8 vuruş) | #1 Eternity Meta |
| **Sanguine + Durendal + Hallowed Summoner** | Summon | `83.8` | **`85.7`** (3.9 vuruş) | **`84.7`** (3.6 vuruş) | Alternatif |
| **Refractor Blaster + Hallowed Mage** | Magic | `84.5` | **`85.1`** (3.9 vuruş) | **`83.9`** (3.6 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `90.1/100`):** **Hallowed Dodge + Wizard+Tin Megashark/Onyx Ranger**
- **Silahlar:** `Megashark` (`Ichor/Crystal Bullets`) + `Super Star Shooter` + `Golden Shower`
- **Zırh:** `Hallowed Armor` (`Holy Protection` Dodge!)
- **Aksesuarlar:** `Gelic/Frozen Wings`, `Aeolus Boots`, `Wizard Enchantment` -> `Tin Enchantment`, `Sharpshooter's Essence`, `Reinforced Plating`, `Sparkling Adoration`
- **Reforge:** Normal/Expert: `Lucky` · Eternity: `Menacing` · Masochist: `Warding`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda Eternity drop'ları yerine eşdeğer vanilla/Enchantment aksesuarları + `Lucky` reforge tercih edilir. | **Masochist (+1 Master Slot):** Aynı kazanan (`91.0`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Warding` reforge eklenir.

### 17. `Lifelight` (HM 4)

- **Güçlülük / Tehditler:** Yoğun ışık rünleri, takipçi yaşam bombaları ve sıkı bullet-hell
- **Zayıflık / Karşı Oyun:** `Chlorophyte Bullets` homing uptime + `Dubious Circuitry` & `Pure Heart`
- **Ağırlık Profili (0–10):** Burst `7` · Pierce/AoE `5` · Homing `9` · Mobility `9` · Def/DR `6` · Sustain `7` · Debuff `7`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Hallowed + Chlorophyte Megashark + Wizard+Tin** 🏆 | Ranged | `89.6` | **`91.7`** (5.2 vuruş) | **`93.0`** (4.8 vuruş) | #1 Eternity Meta |
| **True Night's Edge / Twinrangs + Hallowed Melee** | Melee | `85.3` | **`87.0`** (6.3 vuruş) | **`85.8`** (5.9 vuruş) | Alternatif |
| **Refractor Blaster + Chlorophyte Mage** | Magic | `85.0` | **`86.6`** (5.0 vuruş) | **`85.4`** (4.6 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `91.7/100`):** **Hallowed + Chlorophyte Megashark + Wizard+Tin**
- **Silahlar:** `Megashark` (`Chlorophyte Bullets`) + `Chlorophyte Shotbow` + `Golden Shower`
- **Zırh:** `Hallowed Armor` (`Holy Protection`)
- **Aksesuarlar:** `Gelic/Butterfly Wings`, `Aeolus Boots`, `Dubious Circuitry`, `Pure Heart`, `Wizard Enchantment` -> `Tin Enchantment`, `Sparkling Adoration`
- **Reforge:** Normal/Expert: `Lucky` · Eternity: `Menacing` · Masochist: `Warding`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda Eternity boss drop'ları kapalıdır; `Lucky` reforge ile Eternity aksesuarları yerine sınıf Emblem'i, `Worm Scarf`/`Brain of Confusion`, `Ankh Shield` veya `Wizard Enchantment` + temel Enchantment kullanılır. | **Masochist (+1 Master Slot):** Aynı kazanan (`93.0`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Warding` reforge eklenir.

### 18. `Plantera` (HM 5)

- **Güçlülük / Tehditler:** Zehir → **100 DPS `Neurotoxin`** birikmesi, zıplayan diken topları ve dar alan
- **Zayıflık / Karşı Oyun:** Dev kare Jungle arenası + dairesel kiting + `Bionomic Cluster` debuff koruması
- **Aktif Motor Kuralları (Eternity/Masochist):** `Neurotoxin` (100 DPS Zehir Birikimi)
- **Ağırlık Profili (0–10):** Burst `7` · Pierce/AoE `7` · Homing `8` · Mobility `8` · Def/DR `7` · Sustain `7` · Debuff `9`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Hallowed + Chlorophyte Megashark/Shotbow + Bionomic** 🏆 | Ranged | `89.2` | **`90.9`** (5.2 vuruş) | **`91.1`** (4.8 vuruş) | #1 Eternity Meta |
| **True Night's Edge + Turtle/Hallowed Tank Melee** | Melee | `86.5` | **`87.9`** (7.5 vuruş) | **`86.9`** (6.1 vuruş) | Alternatif |
| **Sanguine + Durendal + Pure Heart Summoner** | Summon | `84.8` | **`86.3`** (5.0 vuruş) | **`85.4`** (4.6 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `90.9/100`):** **Hallowed + Chlorophyte Megashark/Shotbow + Bionomic**
- **Silahlar:** `Megashark` (`Chlorophyte Bullets`) + `Chlorophyte Shotbow` (`Ichor Arrows`) + `Golden Shower`
- **Zırh:** `Hallowed Armor`
- **Aksesuarlar:** `Butterfly/Flame Wings`, `Aeolus Boots`, `Dubious Circuitry`, `Bionomic Cluster`, `Wizard Enchantment` -> `Adamantite Enchantment`, `Pure Heart`
- **Reforge:** Normal/Expert: `Lucky` · Eternity: `Lucky` · Masochist: `Warding`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda Eternity drop'ları yerine eşdeğer vanilla/Enchantment aksesuarları + `Lucky` reforge tercih edilir. | **Masochist (+1 Master Slot):** Aynı kazanan (`91.1`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Warding` reforge eklenir.

### 19. `Golem` (HM 6)

- **Güçlülük / Tehditler:** Dar tapınak odasında senkronize yumruk-lazer-zıplama ve doğal %10 DR
- **Zayıflık / Karşı Oyun:** Tuzakları sök + üst platform + `Terra Blade` piercing ile yumruk+kafa+gövde
- **Ağırlık Profili (0–10):** Burst `7` · Pierce/AoE `8` · Homing `6` · Mobility `7` · Def/DR `7` · Sustain `6` · Debuff `6`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Terra Blade + Wizard+Spectre Tank Melee** 🏆 | Melee | `89.9` | **`90.7`** (5.5 vuruş) | **`90.6`** (5.0 vuruş) | #1 Eternity Meta |
| **Snowman Cannon / Piranha Gun + Shroomite Ranger** | Ranged | `87.1` | **`87.8`** (4.4 vuruş) | **`86.1`** (4.0 vuruş) | Alternatif |
| **Razorpine + Spectre Revive Mage** | Magic | `85.9` | **`86.4`** (4.3 vuruş) | **`85.2`** (3.8 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `90.7/100`):** **Terra Blade + Wizard+Spectre Tank Melee**
- **Silahlar:** `Terra Blade` (1.4.4 Rework) + `The Dicer` + `Golden Shower`
- **Zırh:** `Hallowed Armor` (veya `Chlorophyte`)
- **Aksesuarlar:** `Hoverboard`/`Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Lump of Flesh`, `Wizard Enchantment` -> `Spectre Enchantment`, `Barbarian's Essence`
- **Reforge:** Normal/Expert: `Lucky` · Eternity: `Lucky` · Masochist: `Warding`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda Eternity drop'ları yerine eşdeğer vanilla/Enchantment aksesuarları + `Lucky` reforge tercih edilir. | **Masochist (+1 Master Slot):** Aynı kazanan (`90.6`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Warding` reforge eklenir.

### 20. `Betsy` (HM 7)

- **Güçlülük / Tehditler:** Hızlı dash + süpüren alev duvarları, `Betsy's Curse` ve `Eternia Crystal` savunması
- **Zayıflık / Karşı Oyun:** Yüksek dikey uçuş + `Beetle` DR/uçuş veya homing burst ile kristalden uzak tutmak
- **Ağırlık Profili (0–10):** Burst `8` · Pierce/AoE `5` · Homing `8` · Mobility `9` · Def/DR `6` · Sustain `6` · Debuff `7`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Beetle Shell/Scale + Terra Blade + Wizard+Beetle Melee** 🏆 | Melee | `90.0` | **`91.1`** (6.0 vuruş) | **`91.2`** (5.4 vuruş) | #1 Eternity Meta |
| **Snowman Cannon + Shroomite Homing Ranger** | Ranged | `88.7` | **`89.5`** (4.4 vuruş) | **`88.1`** (3.9 vuruş) | Alternatif |
| **Xeno Staff + Spooky Scythe Summoner** | Summon | `86.0` | **`86.5`** (4.0 vuruş) | **`85.4`** (3.5 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `91.1/100`):** **Beetle Shell/Scale + Terra Blade + Wizard+Beetle Melee**
- **Silahlar:** `Terra Blade` + `Influx Waver` + `Golden Shower`
- **Zırh:** `Beetle Armor` (Scale Mail / Shell)
- **Aksesuarlar:** `Steampunk/Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Lump of Flesh`, `Wizard Enchantment` -> `Beetle Enchantment`, `Pure Heart`
- **Reforge:** Normal/Expert: `Lucky` · Eternity: `Lucky` · Masochist: `Warding`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda Eternity drop'ları yerine eşdeğer vanilla/Enchantment aksesuarları + `Lucky` reforge tercih edilir. | **Masochist (+1 Master Slot):** Aynı kazanan (`91.2`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Warding` reforge eklenir.

### 21. `Duke Fishron` (HM 8)

- **Güçlülük / Tehditler:** Çok hızlı dash zincirleri, `Cthulhunado`, görünmez Faz 3, `Feral Bite`
- **Zayıflık / Karşı Oyun:** `Betsy's Heart` i-frame dash + `Betsy's Wrath` (-40 Def) + ritmik dikey kaçış
- **Ağırlık Profili (0–10):** Burst `8` · Pierce/AoE `4` · Homing `9` · Mobility `10` · Def/DR `6` · Sustain `7` · Debuff `8`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Betsy's Heart + Snowman/Chain Gun + Betsy's Wrath Ranger** 🏆 | Ranged | `90.5` | **`92.5`** (4.1 vuruş) | **`92.9`** (3.4 vuruş) | #1 Eternity Meta |
| **Beetle + Terra Blade + Betsy's Heart Melee** | Melee | `89.1` | **`90.4`** (5.8 vuruş) | **`89.2`** (4.6 vuruş) | Alternatif |
| **Xeno Staff + Spooky + Betsy's Heart Summoner** | Summon | `86.6` | **`88.2`** (3.3 vuruş) | **`87.0`** (2.9 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `92.5/100`):** **Betsy's Heart + Snowman/Chain Gun + Betsy's Wrath Ranger**
- **Silahlar:** `Snowman Cannon` + `Chain Gun` (`Chlorophyte`) + `Betsy's Wrath` (-40 Def!)
- **Zırh:** `Shroomite Armor` (veya `Hallowed Armor` Maso)
- **Aksesuarlar:** `Betsy's Wings`, `Betsy's Heart`, `Aeolus Boots`, `Dubious Circuitry`, `Wizard Enchantment` -> `Spectre Enchantment`, `Bionomic Cluster`
- **Reforge:** Normal/Expert: `Lucky` · Eternity: `Lucky` · Masochist: `Lucky/Warding`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda Eternity boss drop'ları kapalıdır; `Lucky` reforge ile Eternity aksesuarları yerine sınıf Emblem'i, `Worm Scarf`/`Brain of Confusion`, `Ankh Shield` veya `Wizard Enchantment` + temel Enchantment kullanılır. | **Masochist (+1 Master Slot):** Aynı kazanan (`92.9`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Lucky/Warding` reforge eklenir.

### 22. `Empress of Light` (HM 9)

- **Güçlülük / Tehditler:** Üst üste binen `Everlasting Rainbow`, `Sun Dance` lazerleri ve `Smite`
- **Zayıflık / Karşı Oyun:** Okunabilir bullet-hell = **Graze cenneti** (`1.25x`) + `Betsy's Heart` + homing
- **Ağırlık Profili (0–10):** Burst `8` · Pierce/AoE `3` · Homing `9` · Mobility `10` · Def/DR `5` · Sustain `7` · Debuff `6`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Graze + Razorblade Typhoon / Betsy's Wrath Mage** 🏆 | Magic | `89.8` | **`92.2`** (3.8 vuruş) | **`92.7`** (3.0 vuruş) | #1 Eternity Meta |
| **Tsunami + Betsy's Heart + Mutant Antibodies Ranger** | Ranged | `88.9` | **`90.8`** (3.2 vuruş) | **`90.1`** (2.5 vuruş) | Alternatif |
| **Xeno Staff + Spooky + Betsy's Heart Summoner** | Summon | `86.8` | **`89.4`** (3.2 vuruş) | **`88.5`** (2.5 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `92.2/100`):** **Graze + Razorblade Typhoon / Betsy's Wrath Mage**
- **Silahlar:** `Razorblade Typhoon` + `Betsy's Wrath` (-40 Def)
- **Zırh:** `Spectre Armor` (Mask) / `Hallowed Armor`
- **Aksesuarlar:** `Fishron Wings`, `Betsy's Heart`, `Sparkling Adoration`, `Mutant Antibodies`, `Wizard Enchantment` -> `Tin Enchantment`, `Dubious Circuitry`
- **Reforge:** Normal/Expert: `Lucky` · Eternity: `Menacing` · Masochist: `Menacing/Lucky`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda Eternity boss drop'ları kapalıdır; `Lucky` reforge ile Eternity aksesuarları yerine sınıf Emblem'i, `Worm Scarf`/`Brain of Confusion`, `Ankh Shield` veya `Wizard Enchantment` + temel Enchantment kullanılır. | **Masochist (+1 Master Slot):** Aynı kazanan (`92.7`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Menacing/Lucky` reforge eklenir.

### 23. `Lunatic Cultist` (HM 10)

- **Güçlülük / Tehditler:** Elemental büyü yağmuru, gölge klon ritüelleri, `Phantasmal Deathray`, `Marked for Death`
- **Zayıflık / Karşı Oyun:** `Heart of the Master` + `Betsy's Wrath` + tek hedef burst (klonlara dikkat!)
- **Ağırlık Profili (0–10):** Burst `8` · Pierce/AoE `5` · Homing `9` · Mobility `8` · Def/DR `6` · Sustain `6` · Debuff `7`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Heart of the Master + Terraprisma/Tsunami Multiclass** 🏆 | Multiclass | `90.6` | **`92.6`** (3.7 vuruş) | **`92.9`** (2.9 vuruş) | #1 Eternity Meta |
| **Beetle + Terra Blade + Heart of the Master Melee** | Melee | `89.0` | **`90.2`** (5.4 vuruş) | **`89.1`** (4.8 vuruş) | Alternatif |
| **Razorblade Typhoon + Heart of the Master Mage** | Magic | `88.4` | **`89.7`** (3.5 vuruş) | **`89.0`** (2.7 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `92.6/100`):** **Heart of the Master + Terraprisma/Tsunami Multiclass**
- **Silahlar:** `Tsunami` / `Eventide` + `Terraprisma` + `Kaleidoscope` + `Betsy's Wrath`
- **Zırh:** `Gaia Armor` (veya `Shroomite`)
- **Aksesuarlar:** `Fishron/Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Dubious Circuitry`, `Wizard Enchantment` -> `Spectre Enchantment`, `Sparkling Adoration`
- **Reforge:** Normal/Expert: `Lucky` · Eternity: `Lucky` · Masochist: `Lucky`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda Eternity boss drop'ları kapalıdır; `Lucky` reforge ile Eternity aksesuarları yerine sınıf Emblem'i, `Worm Scarf`/`Brain of Confusion`, `Ankh Shield` veya `Wizard Enchantment` + temel Enchantment kullanılır. | **Masochist (+1 Master Slot):** Aynı kazanan (`92.9`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Lucky` reforge eklenir.

### 24. `Moon Lord` (HM 11)

- **Güçlülük / Tehditler:** **`Nullification Curse` (sınıf kilidi!)**, `Curse of the Moon`, 3 `True Eye` + `Deathray`
- **Zayıflık / Karşı Oyun:** **Gerçek 4-Sınıf Multiclass Rotasyonu** (`Gaia Armor` + 4 Pillar silahı + `Betsy's Wrath`)
- **Aktif Motor Kuralları (Eternity/Masochist):** `Nullification Curse` (Sınıf Kilidi)
- **Ağırlık Profili (0–10):** Burst `8` · Pierce/AoE `5` · Homing `9` · Mobility `9` · Def/DR `7` · Sustain `8` · Debuff `10`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Gaia 4-Class Pillar Rotation (Nullification Counter)** 🏆 | Multiclass | `90.2` | **`93.0`** (3.2 vuruş) | **`93.3`** (2.6 vuruş) | Full 4-Class Rotation Bonus |
| **Beetle Shell + Daybreak/Vortex Dual-Class Tank** | Multiclass | `88.0` | **`87.0`** (5.0 vuruş) | **`86.0`** (4.0 vuruş) | Nullification Curse (-12% dual-class) |
| **Shroomite + Phantasm/Vortex Mono-Ranger** | Ranged | `86.0` | **`74.5`** (2.9 vuruş) | **`74.1`** (2.2 vuruş) | Nullification Curse (-28% mono-class) |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `93.0/100`):** **Gaia 4-Class Pillar Rotation (Nullification Counter)**
- **Silahlar:** `Daybreak` + `Vortex Beater` (`Chlorophyte`) + `Nebula Blaze` + `Terraprisma`/`Stardust Dragon` + `Betsy's Wrath`
- **Zırh:** `Gaia Armor` (All-Class Multiclass)
- **Aksesuarlar:** `Empress/Fishron Wings`, `Soaring Insignia`, `Heart of the Master`, `Galactic Globe`, `Dubious Circuitry`, `Wizard Enchantment` -> `Spectre Enchantment` (+ `Mutant's Pact`!)
- **Reforge:** Normal/Expert: `Lucky` · Eternity: `Lucky` · Masochist: `Lucky/Warding`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda Eternity boss drop'ları kapalıdır; `Lucky` reforge ile Eternity aksesuarları yerine sınıf Emblem'i, `Worm Scarf`/`Brain of Confusion`, `Ankh Shield` veya `Wizard Enchantment` + temel Enchantment kullanılır. | **Masochist (+1 Master Slot):** Aynı kazanan (`93.3`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Lucky/Warding` reforge eklenir.

## 5. Post-Moon Lord Bossları: 8 Champion, Eridanus, Abominationn ve Mutant (25–35)

### 25. `Champion of Timber` (Post-ML 1)

- **Güçlülük / Tehditler:** Faz 2 `Death from Above` lazer yağmuru ve **hareket hızına göre ölçeklenen ceza**
- **Zayıflık / Karşı Oyun:** Faz 2'de panik koşusu yerine **sakin düz yürüyüş** + lazerde blok/boss altı
- **Ağırlık Profili (0–10):** Burst `7` · Pierce/AoE `6` · Homing `8` · Mobility `7` · Def/DR `6` · Sustain `7` · Debuff `5`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Solar + Zenith + Chalice of the Moon** 🏆 | Melee | `91.3` | **`93.1`** (3.5 vuruş) | **`93.5`** (2.8 vuruş) | #1 Eternity Meta |
| **Nebula + Last Prism / Nebula Blaze Mage** | Magic | `88.8` | **`90.0`** (2.6 vuruş) | **`89.1`** (2.0 vuruş) | Alternatif |
| **Vortex + S.D.M.G. / Dragon's Breath Ranger** | Ranged | `87.9` | **`89.2`** (2.7 vuruş) | **`88.1`** (2.1 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `93.1/100`):** **Solar + Zenith + Chalice of the Moon**
- **Silahlar:** `Zenith` + `Betsy's Wrath` + `Terraprisma`
- **Zırh:** `Solar Flare Armor`
- **Aksesuarlar:** `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Galactic Globe`, `Wizard Enchantment` -> `Spectre Enchantment`
- **Reforge:** Normal/Expert: `Lucky` · Eternity: `Lucky` · Masochist: `Lucky`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda Eternity boss drop'ları kapalıdır; `Lucky` reforge ile Eternity aksesuarları yerine sınıf Emblem'i, `Worm Scarf`/`Brain of Confusion`, `Ankh Shield` veya `Wizard Enchantment` + temel Enchantment kullanılır. | **Masochist (+1 Master Slot):** Aynı kazanan (`93.5`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Lucky` reforge eklenir.

### 26. `Champion of Terra` (Post-ML 2)

- **Güçlülük / Tehditler:** Sadece **Kafa** tam hasar alır (gövde aşırı zırhlı), kıvrılıp hapsetme + lazer
- **Zayıflık / Karşı Oyun:** Harita katmanıyla kafayı takip et + tek hedef burst + `Betsy's Heart` dash
- **Ağırlık Profili (0–10):** Burst `8` · Pierce/AoE `4` · Homing `9` · Mobility `8` · Def/DR `6` · Sustain `7` · Debuff `6`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Solar + Zenith + Chalice Head-Sniper** 🏆 | Melee | `91.3` | **`93.2`** (3.3 vuruş) | **`93.7`** (2.6 vuruş) | #1 Eternity Meta |
| **Vortex + S.D.M.G. / Dragon's Breath Head-Homing** | Ranged | `88.1` | **`89.7`** (2.6 vuruş) | **`88.8`** (2.0 vuruş) | Alternatif |
| **Nebula + Last Prism Burst Mage** | Magic | `87.4` | **`88.8`** (2.5 vuruş) | **`88.0`** (1.9 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `93.2/100`):** **Solar + Zenith + Chalice Head-Sniper**
- **Silahlar:** `Zenith` + `Terraprisma` + `Betsy's Wrath`
- **Zırh:** `Solar Flare Armor`
- **Aksesuarlar:** `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Galactic Globe`, `Wizard Enchantment` -> `Spectre Enchantment`
- **Reforge:** Normal/Expert: `Lucky` · Eternity: `Lucky` · Masochist: `Lucky`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda Eternity boss drop'ları kapalıdır; `Lucky` reforge ile Eternity aksesuarları yerine sınıf Emblem'i, `Worm Scarf`/`Brain of Confusion`, `Ankh Shield` veya `Wizard Enchantment` + temel Enchantment kullanılır. | **Masochist (+1 Master Slot):** Aynı kazanan (`93.7`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Lucky` reforge eklenir.

### 27. `Champion of Earth` (Post-ML 3)

- **Güçlülük / Tehditler:** Hasar almayan iki dev yumruk **minyon olmayan oyuncu mermilerini fiziksel bloklar!**
- **Zayıflık / Karşı Oyun:** Blok/kalkan aşan duvar-delen silahlar (`Zenith`, `Lunar Flare`) veya minyonlar
- **Ağırlık Profili (0–10):** Burst `7` · Pierce/AoE `8` · Homing `8` · Mobility `8` · Def/DR `7` · Sustain `7` · Debuff `6`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Solar + Zenith + Terra Force Shield-Piercer** 🏆 | Melee | `92.1` | **`93.7`** (3.3 vuruş) | **`94.0`** (2.5 vuruş) | #1 Eternity Meta |
| **Nebula + Lunar Flare Sky-Piercer Mage** | Magic | `88.7` | **`89.9`** (2.5 vuruş) | **`89.0`** (1.9 vuruş) | Alternatif |
| **Stardust + Terraprisma/Dragon + Terra Force Summoner** | Summon | `87.0` | **`88.4`** (2.4 vuruş) | **`87.4`** (1.9 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `93.7/100`):** **Solar + Zenith + Terra Force Shield-Piercer**
- **Silahlar:** `Zenith` + `Slime Rain` + `Terraprisma` + `Betsy's Wrath`
- **Zırh:** `Solar Flare Armor`
- **Aksesuarlar:** `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Terra Force`, `Wizard Enchantment` -> `Spectre Enchantment`
- **Reforge:** Normal/Expert: `Lucky` · Eternity: `Menacing` · Masochist: `Menacing`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda Eternity boss drop'ları kapalıdır; `Lucky` reforge ile Eternity aksesuarları yerine sınıf Emblem'i, `Worm Scarf`/`Brain of Confusion`, `Ankh Shield` veya `Wizard Enchantment` + temel Enchantment kullanılır. | **Masochist (+1 Master Slot):** Aynı kazanan (`94.0`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Menacing` reforge eklenir.

### 28. `Champion of Nature` (Post-ML 4)

- **Güçlülük / Tehditler:** Eternity'de **çift başlı eşzamanlı saldırı**, dönen deathray ve aura enrage sınırı
- **Zayıflık / Karşı Oyun:** Ekstrem 6-başlı Piercing/AoE zafiyeti (`Zenith`, `Last Prism`) + aura içinde kalmak
- **Ağırlık Profili (0–10):** Burst `7` · Pierce/AoE `9` · Homing `7` · Mobility `8` · Def/DR `6` · Sustain `7` · Debuff `7`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Solar + Zenith + Force of Earth + Terra Force** 🏆 | Melee | `92.7` | **`94.7`** (3.9 vuruş) | **`94.9`** (3.0 vuruş) | #1 Eternity Meta |
| **Nebula + Last Prism + Force of Earth Hydra-Melter** | Magic | `90.4` | **`92.0`** (2.8 vuruş) | **`91.2`** (2.2 vuruş) | Alternatif |
| **Vortex + Phantasm (`Luminite`) + Force of Earth** | Ranged | `90.1` | **`91.6`** (2.9 vuruş) | **`90.7`** (2.2 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `94.7/100`):** **Solar + Zenith + Force of Earth + Terra Force**
- **Silahlar:** `Zenith` + `Slime Rain` + `Betsy's Wrath`
- **Zırh:** `Solar Flare Armor`
- **Aksesuarlar:** `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Earth`, `Terra Force`
- **Reforge:** Normal/Expert: `Lucky` · Eternity: `Menacing` · Masochist: `Menacing`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda Eternity boss drop'ları kapalıdır; `Lucky` reforge ile Eternity aksesuarları yerine sınıf Emblem'i, `Worm Scarf`/`Brain of Confusion`, `Ankh Shield` veya `Wizard Enchantment` + temel Enchantment kullanılır. | **Masochist (+1 Master Slot):** Aynı kazanan (`94.9`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Menacing` reforge eklenir.

### 29. `Champion of Life` (Post-ML 5)

- **Güçlülük / Tehditler:** Kalıcı ateş çemberi arenası ve **ağır DoT direnci** (`Daybroken`/`Celled` işlemez)
- **Zayıflık / Karşı Oyun:** Düşük HP havuzuna saf doğrudan **Burst DPS** (`Zenith`, `Last Prism`)
- **Aktif Motor Kuralları (Eternity/Masochist):** Ağır DoT Direnci
- **Ağırlık Profili (0–10):** Burst `10` · Pierce/AoE `5` · Homing `8` · Mobility `9` · Def/DR `6` · Sustain `7` · Debuff `6`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Solar + Zenith + Force of Nature + Terra Force Direct Burst** 🏆 | Melee | `92.0` | **`94.0`** (3.1 vuruş) | **`94.1`** (2.4 vuruş) | #1 Eternity Meta |
| **Nebula + Last Prism + Force of Nature Burst Mage** | Magic | `89.4` | **`91.0`** (2.7 vuruş) | **`90.2`** (2.1 vuruş) | Alternatif |
| **Solar + Daybreak/Nebula DoT Hibrit (DoT-Cezalı)** | Multiclass | `89.8` | **`88.2`** (3.4 vuruş) | **`87.4`** (2.7 vuruş) | DoT Resistance (-18% Burst) |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `94.0/100`):** **Solar + Zenith + Force of Nature + Terra Force Direct Burst**
- **Silahlar:** `Zenith` + `Betsy's Wrath`
- **Zırh:** `Solar Flare Armor`
- **Aksesuarlar:** `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Nature`, `Terra Force`
- **Reforge:** Normal/Expert: `Lucky` · Eternity: `Menacing` · Masochist: `Menacing`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda Eternity boss drop'ları kapalıdır; `Lucky` reforge ile Eternity aksesuarları yerine sınıf Emblem'i, `Worm Scarf`/`Brain of Confusion`, `Ankh Shield` veya `Wizard Enchantment` + temel Enchantment kullanılır. | **Masochist (+1 Master Slot):** Aynı kazanan (`94.1`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Menacing` reforge eklenir.

### 30. `Champion of Shadow (Death)` (Post-ML 6)

- **Güçlülük / Tehditler:** Kalkan küreleri temizlenmeden **hasar almaz**, gölge klon dash zincirleri
- **Zayıflık / Karşı Oyun:** Geniş AoE/Piercing (`Zenith`, `Lunar Flare`) ile kalkan kürelerini anında silmek
- **Ağırlık Profili (0–10):** Burst `7` · Pierce/AoE `9` · Homing `7` · Mobility `9` · Def/DR `6` · Sustain `7` · Debuff `7`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Solar + Zenith + Force of Life + Force of Earth Orb-Sweeper** 🏆 | Melee | `93.4` | **`95.4`** (4.4 vuruş) | **`95.6`** (3.4 vuruş) | #1 Eternity Meta |
| **Nebula + Lunar Flare/Last Prism + Force of Life Mage** | Magic | `91.0` | **`92.7`** (3.1 vuruş) | **`91.9`** (2.4 vuruş) | Alternatif |
| **Vortex + S.D.M.G. (`Luminite`) + Force of Life Ranger** | Ranged | `90.3` | **`91.8`** (3.2 vuruş) | **`90.9`** (2.5 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `95.4/100`):** **Solar + Zenith + Force of Life + Force of Earth Orb-Sweeper**
- **Silahlar:** `Zenith` + `Slime Rain` + `Betsy's Wrath`
- **Zırh:** `Solar Flare Armor`
- **Aksesuarlar:** `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Life`, `Force of Earth`
- **Reforge:** Normal/Expert: `Lucky` · Eternity: `Lucky` · Masochist: `Lucky`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda Eternity boss drop'ları kapalıdır; `Lucky` reforge ile Eternity aksesuarları yerine sınıf Emblem'i, `Worm Scarf`/`Brain of Confusion`, `Ankh Shield` veya `Wizard Enchantment` + temel Enchantment kullanılır. | **Masochist (+1 Master Slot):** Aynı kazanan (`95.6`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Lucky` reforge eklenir.

### 31. `Champion of Spirit` (Post-ML 7)

- **Güçlülük / Tehditler:** **Hallowed Kalkan Yansıtması** (homing mermileri sana geri döndürür!) + can çalan Grab
- **Zayıflık / Karşı Oyun:** **Yansımayan** `Zenith` + `Terraprisma` minyonları; yansıtma aurasında mermi kes
- **Aktif Motor Kuralları (Eternity/Masochist):** Hallowed Mermi Yansıtması
- **Ağırlık Profili (0–10):** Burst `7` · Pierce/AoE `8` · Homing `5` · Mobility `8` · Def/DR `6` · Sustain `7` · Debuff `6`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Solar + Zenith + Terraprisma + Force of Death (Reflect-Safe)** 🏆 | Multiclass | `92.6` | **`94.6`** (4.0 vuruş) | **`94.8`** (3.1 vuruş) | #1 Eternity Meta |
| **Stardust + Terraprisma/Dragon + Force of Death Summoner** | Summon | `89.1` | **`90.8`** (3.0 vuruş) | **`89.8`** (2.3 vuruş) | Alternatif |
| **Vortex + S.D.M.G. (`Chlorophyte`) Homing Ranger (Reflect Risk!)** | Ranged | `88.6` | **`86.4`** (2.8 vuruş) | **`85.4`** (2.2 vuruş) | Hallowed Reflect Risk (-20% Homing) |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `94.6/100`):** **Solar + Zenith + Terraprisma + Force of Death (Reflect-Safe)**
- **Silahlar:** `Zenith` (yansımaz!) + `Terraprisma` (minyon yansımaz!) + `Kaleidoscope`
- **Zırh:** `Solar Flare Armor`
- **Aksesuarlar:** `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Death`, `Force of Life`
- **Reforge:** Normal/Expert: `Lucky` · Eternity: `Lucky` · Masochist: `Lucky`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda Eternity boss drop'ları kapalıdır; `Lucky` reforge ile Eternity aksesuarları yerine sınıf Emblem'i, `Worm Scarf`/`Brain of Confusion`, `Ankh Shield` veya `Wizard Enchantment` + temel Enchantment kullanılır. | **Masochist (+1 Master Slot):** Aynı kazanan (`94.8`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Lucky` reforge eklenir.

### 32. `Champion of Will` (Post-ML 8)

- **Güçlülük / Tehditler:** Aralıksız çapraz ram hücumları ve yoğun mermi ızgaraları (grid)
- **Zayıflık / Karşı Oyun:** Sıkı dairesel döngü + `Betsy's Heart` dash + `Force of Spirit` dirilme güvencesi
- **Ağırlık Profili (0–10):** Burst `8` · Pierce/AoE `4` · Homing `9` · Mobility `10` · Def/DR `6` · Sustain `7` · Debuff `6`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Solar + Zenith + Force of Spirit (Revive) + Force of Death** 🏆 | Melee | `91.9` | **`94.2`** (3.0 vuruş) | **`94.0`** (2.4 vuruş) | #1 Eternity Meta |
| **Vortex + Dragon's Breath/SDMG + Force of Spirit** | Ranged | `90.6` | **`92.6`** (3.0 vuruş) | **`91.8`** (2.4 vuruş) | Alternatif |
| **Nebula + Last Prism + Force of Spirit Mage** | Magic | `89.2` | **`90.9`** (2.4 vuruş) | **`90.0`** (1.9 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `94.2/100`):** **Solar + Zenith + Force of Spirit (Revive) + Force of Death**
- **Silahlar:** `Zenith` + `Terraprisma` + `Betsy's Wrath`
- **Zırh:** `Solar Flare Armor`
- **Aksesuarlar:** `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Spirit`, `Force of Death`
- **Reforge:** Normal/Expert: `Lucky` · Eternity: `Lucky` · Masochist: `Lucky`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda Eternity boss drop'ları kapalıdır; `Lucky` reforge ile Eternity aksesuarları yerine sınıf Emblem'i, `Worm Scarf`/`Brain of Confusion`, `Ankh Shield` veya `Wizard Enchantment` + temel Enchantment kullanılır. | **Masochist (+1 Master Slot):** Aynı kazanan (`94.0`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Lucky` reforge eklenir.

### 33. `Eridanus, Champion of Cosmos` (Post-ML 9)

- **Güçlülük / Tehditler:** 4 Pillar fazı (Solar dash, Vortex sapma, Nebula küre, **Stardust time-stop**)
- **Zayıflık / Karşı Oyun:** `Chalice of the Moon` yerçekimi kontrolü + `Stardust` zaman durdurma koridoru
- **Ağırlık Profili (0–10):** Burst `9` · Pierce/AoE `4` · Homing `9` · Mobility `10` · Def/DR `6` · Sustain `8` · Debuff `7`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Solar + Zenith + Force of Spirit/Death/Life + Chalice** 🏆 | Melee | `92.7` | **`95.1`** (3.6 vuruş) | **`94.9`** (2.8 vuruş) | #1 Eternity Meta |
| **Vortex + Dragon's Breath/SDMG + Force of Spirit/Will** | Ranged | `90.6` | **`92.6`** (2.6 vuruş) | **`91.8`** (2.0 vuruş) | Alternatif |
| **Nebula + Last Prism + Force of Spirit/Earth Mage** | Magic | `89.7` | **`91.6`** (2.6 vuruş) | **`90.7`** (2.0 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `95.1/100`):** **Solar + Zenith + Force of Spirit/Death/Life + Chalice**
- **Silahlar:** `Zenith` + `Terraprisma` + `Betsy's Wrath`
- **Zırh:** `Solar Flare Armor`
- **Aksesuarlar:** `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Spirit`, `Force of Death`, `Force of Life`
- **Reforge:** Normal/Expert: `Lucky` · Eternity: `Lucky` · Masochist: `Lucky`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda Eternity boss drop'ları kapalıdır; `Lucky` reforge ile Eternity aksesuarları yerine sınıf Emblem'i, `Worm Scarf`/`Brain of Confusion`, `Ankh Shield` veya `Wizard Enchantment` + temel Enchantment kullanılır. | **Masochist (+1 Master Slot):** Aynı kazanan (`94.9`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Lucky` reforge eklenir.

### 34. `Abominationn` (Post-ML 10)

- **Güçlülük / Tehditler:** Kaçılamayan dar arena, ekran boyu tırpanlar, **`Abominable Presence` (-15 Def/DR, dodge/lifesteal KAPALI)**
- **Zayıflık / Karşı Oyun:** `Eridanus Armor` 4-sınıf rotasyonu + `Precision Seal` + `Graze` + `Force of Spirit` revive
- **Aktif Motor Kuralları (Eternity/Masochist):** `Abominable Presence` (-15 Def/-15% DR, Dodge & Lifesteal KAPALI), Pasif Dodge KAPALI
- **Ağırlık Profili (0–10):** Burst `9` · Pierce/AoE `4` · Homing `9` · Mobility `10` · Def/DR `6` · Sustain `9` · Debuff `8`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Eridanus 4-Class Rotation + Force of Cosmos + Graze** 🏆 | Multiclass | `90.7` | **`92.2`** (1.8 vuruş) | **`92.4`** (1.4 vuruş) | #1 Eternity Meta |
| **Solar + Zenith + Force of Cosmos + Force of Life Tank** | Melee | `91.4` | **`91.8`** (2.5 vuruş) | **`90.8`** (1.9 vuruş) | Alternatif |
| **Nebula + Last Prism + Force of Cosmos Mage** | Magic | `87.9` | **`87.0`** (1.6 vuruş) | **`85.9`** (1.3 vuruş) | Alternatif |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `92.2/100`):** **Eridanus 4-Class Rotation + Force of Cosmos + Graze**
- **Silahlar:** `Zenith` + `S.D.M.G.`/`Dragon's Breath` + `Last Prism` + `Terraprisma` + `Betsy's Wrath`
- **Zırh:** `Eridanus Armor` (10 sn 4-Sınıf Kutsaması!)
- **Aksesuarlar:** `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Cosmos`, `Force of Spirit`, `Sparkling Adoration`
- **Reforge:** Normal/Expert: `Lucky` · Eternity: `Lucky/Menacing` · Masochist: `Lucky/Menacing`
- **Zorluk Uyarlaması:** **Normal/Expert #1 Değişir:** **Solar + Zenith + Force of Cosmos + Force of Life Tank** (`91.4`) — `Zenith` + `Betsy's Wrath` / `Solar Flare Armor` | **Masochist (+1 Master Slot):** Aynı kazanan (`92.4`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Lucky/Menacing` reforge eklenir.

### 35. `Mutant` (Post-ML 11)

- **Güçlülük / Tehditler:** **`Mutant Presence`** (Eternity P2 / Masochist tamamı: **Def ×0.5, DR ×0.5, Dodge/Lifesteal/Soul Toggles KAPALI!**) + `Mutant Fang`
- **Zayıflık / Karşı Oyun:** **`Styx Armor` + `Graze` (`1.30x`) + `Abominable Wand` Cheat-Death + `Precision Seal`**
- **Aktif Motor Kuralları (Eternity/Masochist):** `Mutant Presence` (Def ×0.5, DR ×0.5, Dodge/Lifesteal/Soul Toggles KAPALI), Pasif Dodge KAPALI
- **Ağırlık Profili (0–10):** Burst `10` · Pierce/AoE `3` · Homing `10` · Mobility `10` · Def/DR `3` · Sustain `9` · Debuff `9`

| Aday Build | Sınıf | Normal/Exp Puan | Eternity Puan (HTD) | Masochist Puan (HTD) | Not |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Styx Graze + Abominable Wand + Mega Souls (Endgame Meta)** 🏆 | Multiclass | `93.4` | **`97.1`** (2.4 vuruş) | **`96.5`** (1.4 vuruş) | Mutant Presence: Graze + Revive Meta |
| **Eridanus 4-Class + Abominable Wand + Mega Souls** | Multiclass | `92.3` | **`96.1`** (2.1 vuruş) | **`95.3`** (1.3 vuruş) | Mutant Presence: Graze + Revive Meta |
| **Solar/Colossus Pure Tank (Mutant Presence Tuzağı!)** | Melee | `90.4` | **`87.9`** (2.9 vuruş) | **`83.2`** (1.6 vuruş) | Mutant Presence: Def/Lifesteal/Toggles Cut |

**#1 En Yüksek Puanlı Build (Eternity Kazananı — `97.1/100`):** **Styx Graze + Abominable Wand + Mega Souls (Endgame Meta)**
- **Silahlar:** `Styx Gazer` + `Gemini Glaives` + `Zenith` + `Betsy's Wrath`
- **Zırh:** `Styx Armor` (Graze/Tırpan Kalkanı + `Styx Gazer`!)
- **Aksesuarlar:** `Soul of the Universe`, `Soul of Dimensions`, `Soul of Terraria`, `Soul of the Master`, `Abominable Wand`, `Sparkling Adoration`, `Chalice of the Moon`
- **Reforge:** Normal/Expert: `Menacing` · Eternity: `Menacing` · Masochist: `Menacing`
- **Zorluk Uyarlaması:** **Normal/Expert:** Normal/Expert modda Eternity boss drop'ları kapalıdır; `Menacing` reforge ile Eternity aksesuarları yerine sınıf Emblem'i, `Worm Scarf`/`Brain of Confusion`, `Ankh Shield` veya `Wizard Enchantment` + temel Enchantment kullanılır. | **Masochist (+1 Master Slot):** Aynı kazanan (`96.5`); ekstra Master slotuna defansif/mobilite sigortası (`Worm Scarf`/`Bionomic Cluster`/`Precision Seal`) ve `Menacing` reforge eklenir.

---

## 6. İlerleme Kapısı (Progression Gate) Doğrulama Özeti

Bu rehberdeki hiçbir boss build'i, o boss'un kendisinden veya daha sonraki bir aşamadan düşen eşyaları kullanmaz:
- `Deer Sinew` (kalıcı consumable): Yalnızca **Deerclops sonrası** (#10 Deviantt ve sonrası).
- `Nekomi Armor`, `Sparkling Adoration`, `Supreme Deathbringer Fairy`, `Zephyr Boots`: Yalnızca **Deviantt sonrası** (#11 Wall of Flesh ve sonrası).
- `Wizard Enchantment` (`Crystal Ball`) ve HM Maden Enchantment'ları: Yalnızca **Hardmode** (#12 Queen Slime ve sonrası).
- `Hallowed Armor/Enchantment` ve 4 `Essence`: Yalnızca **1. Mech Boss (Destroyer) sonrası** (#15 Skeletron Prime ve sonrası).
- `Dubious Circuitry`, `Chlorophyte`, `Turtle`: Yalnızca **3 Mech Boss sonrası** (#17 Lifelight ve sonrası).
- `Betsy's Heart` ve `Betsy's Wrath`: Yalnızca **Betsy sonrası** (#21 Duke Fishron ve sonrası).
- `Heart of the Master`: Yalnızca **EoL + Duke + Betsy + Event'ler sonrası** (#23 Lunatic Cultist ve sonrası).
- `Mutant's Pact` ve `Galactic Globe`: Yalnızca **Lunatic Cultist / Pillar sonrası** (#24 Moon Lord ve sonrası).
- `Chalice of the Moon` ve **9 `Force`** (`Crucible of the Cosmos`): Yalnızca **Post-Moon Lord** (#25–#35; her Force kendi Champion'ı yenildikten sonra!).
- `Eridanus Armor` ve `Force of Cosmos`: Yalnızca **Eridanus sonrası** (#34 Abominationn ve #35 Mutant).
- `Styx Armor`, `Styx Gazer`, `Gemini Glaives`, `Abominable Wand` ve **Mega Soul'lar** (`Soul of Terraria`/`Universe`/`Dimensions`/`Master` + Class/Utility Soul'lar): Yalnızca **Post-Abominationn** (#35 Mutant).
- `Soul of Eternity`, `Mutant Eye`, `The Penetrator`: **Post-Mutant** (hiçbir boss öncesi build'de kullanılmaz).
