# Fargo's Souls Mod 2.0 (*Returnal*) — v3.0 Puanlama Sistemi ve Her Boss İçin En Yüksek Puanlı OP Build'ler

> **Kapsam:** Saf **Terraria 1.4.4+ & Fargo's Souls Mod 2.0 (*Returnal*) + Fargo's Mutant Mod** (Calamity YOK).
> **Tekrarlanabilirlik:** Bu rehberdeki **700 değerlendirmenin tamamı** (`35 boss × 5 sınıf × 4 zorluk`) doğrudan [score_builds.py](./data/score_builds.py) v3.0 gerçek-stat fizik motorunun `python data/score_builds.py --json` çıktısından sıfır sapmayla üretilmiştir.
> **Doğrulama Kaynakları:** [v3-audit-eski-yeni-tablo.md](./data/v3-audit-eski-yeni-tablo.md) · [v3-audit-bosses.md](./data/v3-audit-bosses.md) · [v3-audit-items-rules.md](./data/v3-audit-items-rules.md)

---

## 1. v3.0 Gerçek-Stat Fizik Motoru ve Metodoloji

### 1.1. Oyuncu Savunma (Defense) ve 2.0 Azalan Verimli DR Formülü

Terraria 1.4.4+ ve saf Fargo's Souls 2.0'da oyuncu hasar aldığında **önce Defense**, ardından **DR** uygulanır. 2.0 (*Returnal*) ile **%75 sert DR tavanı kaldırılmış**, Eternity ve Masochist modlarda `%15` DR üzerinde azalan verim (diminishing returns) eğrisi getirilmiştir:

$$\text{DR}_{\text{eff}} = \begin{cases} \text{DR}_{\text{raw}} & \text{if } \text{DR}_{\text{raw}} \le 0.15 \\ 1 - 0.85^{(\text{DR}_{\text{raw}} / 0.15)} & \text{if } \text{DR}_{\text{raw}} > 0.15 \end{cases} \qquad \text{(Eternity / Masochist)}$$

$$\text{DamageTaken} = \max\!\left(1,\; \left\lfloor \left(\text{RawDamage} - \lceil \text{Defense}_{\text{eff}} \times k_{\text{diff}} \rceil \right) \times (1 - \text{DR}_{\text{eff}}) \right\rfloor \right)$$

| Zorluk Modu | Savunma Çarpanı ($k_{\text{diff}}$) | Pre-HM Slot | Pre-Cultist HM Slot | Post-Cultist / Post-ML Slot | Eternity Drop & 2.0 Kuralları |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Classic (Normal)** | **0.50x** | 5 | 5 | 5 | **KAPALI** (Vanilla toplamsal DR, Eternity eşyası yok) |
| **Expert** | **0.75x** | 5 | 6 *(`Demon Heart`)* | 6 | **KAPALI** (Vanilla toplamsal DR, Eternity eşyası yok) |
| **Eternity Mode** *(Expert + `Mutant's Gift`)* | **0.75x** | 5 | 6 *(`Demon Heart`)* | **7** *(`6 + 1 Fargo-only`, `Mutant's Pact`)* | **AÇIK** (2.0 DR eğrisi, 2.0 Reforge, 2.0 Silah Nerfleri, 2.0 AI) |
| **Masochist Mode** *(Master + `Mutant's Gift`)* | **1.00x** | 6 *(Master +1)* | 7 | **8** *(`7 + 1 Fargo-only`, `Mutant's Pact`)* | **AÇIK** (Master HP + `0.9x` hasar ölçeği, küresel +%10 düşman DR **YOK**) |

### 1.2. Dinamik Silah DPS, Dinamik Ekipman Toplama ve 2.0 Reforge Otomasyonu

- **Gerçek Silah Statlarından Dinamik DPS (`WEAPON_DB`):** Her silahın doğrulanmış taban hasarı, `useTime`, mermi/vuruş sayısı, homing/pierce çarpanı ve 2.0 Eternity çarpanı (`Zenith` Pre-Abom `0.30x` / Post-Abom `0.50x`, `Star Cannon` `0.60x`, `Daedalus Stormbow` `0.70x` hız, `Phantasm`/`Nebula` `0.80x`, `Stardust Dragon` `0.67x`, `Last Prism` `0.75x`, `Razorpine` `0.70x`, `Betsy's Curse` `-25 Def`, `Solar Eruption` `1.25x`; `Demon Scythe`, `Snowman Cannon`, `Super Star Shooter` nerfsiz!) boss defansı ve boss DR'sine karşı dinamik hesaplanır.
- **Kuşanılan Ekipmandan Dinamik Stat Toplama (`ARMOR_DB` & `ACCESSORY_DB`):** Savunma, DR, hasar/crit/hız bonusu, zırh delme, regen, mobilite, graze, dirilme ve i-frame değerlerinin tamamı kuşanılan zırh ve aksesuar listesinden dinamik toplanır.
- **5'li Otomatik Reforge Seçimi (`Warding`, `Armored`, `Menacing`, `Lucky`, `Violent`):** 2.0 Eternity/Masochist kurallarına göre (Pre-HM `Warding +2 Def`, HM+ `Warding +4 Def`, **`Armored +3% DR`**, `Violent +2%` evrensel Attack Speed, `Menacing +4% Dmg`, `Lucky +4% Crit`) her boss ve zorluk için gerçek TTK ve hayatta kalma dengesini maksimize eden reforge otomatik seçilir.
- **2.0 Endgame Presence Gerçeği:** `Abominable Presence` yalnızca lifesteal'ı kapatır; `Mutant Presence` ise **Defans/DR'yi yarıya indirmez** (dodge/lifesteal kapalı, `0.5x` graze yarıçapı, `0.8x` heal). Bu yüzden yüksek hasarlı bosslarda **`Armored` (+3% DR)** sıklıkla en yüksek puanı getirir.
- **Aday Sırasından Bağımsız Mutlak Puanlama:** 8 eksenli (7 boss ağırlığı + `Synergy`) mutlak 100 puanlık skor, rakip liste sırasından tamamen bağımsızdır (`Candidate-Order Invariant`).

---

## 2. Özet Liderlik Tablosu: 35 Boss × 4 Zorluk İçin #1 En Yüksek Puanlı Build'ler

| # | Boss | Aşama | Classic #1 (Puan) | Expert #1 (Puan) | Eternity #1 (Puan · Reforge) | Masochist #1 (Puan · Reforge) |
| :-: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `Trojan Squirrel` | Pre-HM (Pre-Boss #1) | **Boomstick + Snapthorn Hibrit** (`97.6`) | **Boomstick + Snapthorn Hibrit** (`83.6`) | **Boomstick + Snapthorn Hibrit** (`81.9` · `Warding`) | **Boomstick + Snapthorn Hibrit** (`79.4` · `Warding`) |
| 2 | `King Slime` | Pre-HM (Pre-Boss #2) | **Boomstick + Snapthorn Hibrit** (`82.0`) | **Boomstick + Snapthorn Hibrit** (`80.1`) | **Boomstick + Snapthorn Hibrit** (`70.8` · `Warding`) | **Boomstick + Snapthorn Hibrit** (`61.1` · `Warding`) |
| 3 | `Eye of Cthulhu` | Pre-HM (Early Pre-HM) | **Demon Scythe / Diamond Staff Mage** (`97.7`) | **Demon Scythe / Diamond Staff Mage** (`97.1`) | **Demon Scythe / Diamond Staff Mage** (`81.4` · `Warding`) | **Demon Scythe / Diamond Staff Mage** (`76.7` · `Warding`) |
| 4 | `Cursed Coffin` | Pre-HM (Post-EoC) | **Snapthorn + Vampire Frog Summoner** (`86.2`) | **Snapthorn + Vampire Frog Summoner** (`82.7`) | **Demon Scythe + Snapthorn Hibrit** (`82.3` · `Warding`) | **Demon Scythe + Snapthorn Hibrit** (`71.1` · `Warding`) |
| 5 | `Eater of Worlds` | Pre-HM (Evil Boss (Corruption)) | **Demon Scythe + Snapthorn Hibrit** (`84.6`) | **Demon Scythe + Snapthorn Hibrit** (`82.7`) | **Demon Scythe + Snapthorn Hibrit** (`77.6` · `Warding`) | **Demon Scythe + Snapthorn Hibrit** (`63.7` · `Menacing`) |
| 6 | `Brain of Cthulhu` | Pre-HM (Evil Boss (Crimson)) | **Snapthorn + Vampire Frog Summoner** (`85.9`) | **Demon Scythe + Snapthorn Hibrit** (`84.6`) | **Demon Scythe + Snapthorn Hibrit** (`81.9` · `Menacing`) | **Demon Scythe + Snapthorn Hibrit** (`79.0` · `Warding`) |
| 7 | `Queen Bee` | Pre-HM (Mid Pre-HM) | **Demon Scythe + Imp Hibrit** (`97.6`) | **Snapthorn + Imp/Hornet Summoner** (`85.4`) | **Snapthorn + Imp/Hornet Summoner** (`83.6` · `Menacing`) | **Demon Scythe + Imp Hibrit** (`82.6` · `Warding`) |
| 8 | `Skeletron` | Pre-HM (Late Pre-HM) | **The Bee's Knees + Hive Pack Ranger** (`86.5`) | **The Bee's Knees + Hive Pack Ranger** (`82.7`) | **The Bee's Knees + Hive Pack Ranger** (`86.7` · `Lucky/Menacing`) | **The Bee's Knees + Hive Pack Ranger** (`79.4` · `Warding`) |
| 9 | `Deerclops` | Pre-HM (Late Pre-HM) | **Night's Edge + Molten Melee** (`97.7`) | **Night's Edge + Spinal Tap Hibrit** (`87.0`) | **Night's Edge + Spinal Tap Hibrit** (`86.0` · `Menacing`) | **Night's Edge + Spinal Tap Hibrit** (`85.1` · `Warding`) |
| 10 | `Deviantt (2.0)` | Pre-HM (Pre-WoF Gatekeeper) | **Night's Edge + Spinal Tap Hibrit** (`86.5`) | **Night's Edge + Spinal Tap Hibrit** (`86.4`) | **Night's Edge + Spinal Tap Hibrit** (`84.6` · `Warding`) | **Night's Edge + Spinal Tap Hibrit** (`73.0` · `Warding`) |
| 11 | `Wall of Flesh` | Pre-HM (Pre-HM Final) | **Hellwing Bow + Necro Ranger** (`85.1`) | **Night's Edge + Molten Melee** (`83.6`) | **Night's Edge + Molten Melee** (`71.6` · `Armored`) | **Night's Edge + Molten Melee** (`64.8` · `Armored`) |
| 12 | `Queen Slime` | HM (Early HM) | **Cool Whip + Sanguine Summoner** (`85.9`) | **Shadowflame / Drippler + Titanium Melee** (`82.0`) | **Wizard+Adamantite Dart + Sanguine Hibrit** (`87.9` · `Warding`) | **Wizard+Adamantite Dart + Sanguine Hibrit** (`82.7` · `Warding`) |
| 13 | `Banished Baron` | HM (Pre-Mech) | **Cool Whip + Sanguine Summoner** (`83.5`) | **Cool Whip + Sanguine Summoner** (`64.4`) | **Wizard+Adamantite Dart + Sanguine Hibrit** (`74.4` · `Warding`) | **Wizard+Adamantite Dart + Sanguine Hibrit** (`66.4` · `Warding`) |
| 14 | `The Destroyer` | HM (Mech #1) | **Wizard+Adamantite Dart/Stormbow Ranger** (`83.6`) | **Wizard+Adamantite Dart/Stormbow Ranger** (`72.5`) | **Wizard+Adamantite Dart + Sanguine Hibrit** (`82.6` · `Warding`) | **Wizard+Adamantite Dart + Sanguine Hibrit** (`69.0` · `Warding`) |
| 15 | `Skeletron Prime` | HM (Mech #2) | **Durendal + Sanguine Summoner** (`85.9`) | **Durendal + Sanguine Summoner** (`84.4`) | **Durendal + Sanguine Summoner** (`80.7` · `Warding`) | **Super Star Shooter (2.0) / Megashark Ranger** (`64.9` · `Warding`) |
| 16 | `The Twins` | HM (Mech #3) | **Durendal + Sanguine Summoner** (`84.2`) | **Durendal + Sanguine Summoner** (`81.6`) | **Durendal + Sanguine Summoner** (`77.4` · `Warding`) | **Durendal + Sanguine Summoner** (`62.7` · `Warding`) |
| 17 | `Lifelight` | HM (Post-3-Mech) | **Durendal + Sanguine Summoner** (`84.7`) | **Durendal + Sanguine Summoner** (`70.1`) | **True Night's Edge + Hallowed Melee** (`59.8` · `Warding`) | **True Night's Edge + Hallowed Melee** (`52.0` · `Lucky/Menacing`) |
| 18 | `Plantera` | HM (Mid-HM Gate) | **True Night's Edge + Hallowed Melee** (`87.0`) | **True Night's Edge + Hallowed Melee** (`85.4`) | **Durendal + Sanguine Summoner** (`60.2` · `Menacing`) | **Durendal + Sanguine Summoner** (`57.2` · `Menacing`) |
| 19 | `Golem` | HM (Post-Plantera) | **Terra Blade + Raven + Spectre Hibrit** (`90.2`) | **Terra Blade + Raven + Spectre Hibrit** (`88.5`) | **Terra Blade + Wizard+Spectre Melee** (`86.9` · `Warding`) | **Terra Blade + Wizard+Spectre Melee** (`78.1` · `Warding`) |
| 20 | `Betsy` | HM (Post-Golem (OOA T3)) | **Dark Harvest + Raven/Xeno Summoner** (`88.8`) | **Dark Harvest + Raven/Xeno Summoner** (`87.5`) | **Dark Harvest + Raven/Xeno Summoner** (`86.6` · `Warding`) | **Valhalla Mix + Terra Blade Melee** (`85.4` · `Warding`) |
| 21 | `Duke Fishron` | HM (Late HM) | **Tsunami / Snowman Cannon Ranger** (`90.8`) | **Tsunami / Snowman Cannon Ranger** (`91.4`) | **Gaia Typhoon / Snowman Graze Hibrit** (`87.7` · `Armored`) | **Gaia Typhoon / Snowman Graze Hibrit** (`70.0` · `Armored`) |
| 22 | `Empress of Light` | HM (Late HM) | **Dark Harvest + Raven Summoner** (`89.5`) | **Tsunami / Snowman Cannon Ranger** (`89.4`) | **Gaia Typhoon / Snowman Graze Hibrit** (`85.4` · `Armored`) | **Gaia Typhoon / Snowman Graze Hibrit** (`69.8` · `Armored`) |
| 23 | `Lunatic Cultist` | HM (Pre-Pillars) | **Gaia Terraprisma + Tsunami Multiclass** (`92.0`) | **Gaia Terraprisma + Tsunami Multiclass** (`92.5`) | **Gaia Terraprisma + Tsunami Multiclass** (`92.4` · `Warding`) | **Gaia Terraprisma + Tsunami Multiclass** (`91.9` · `Warding`) |
| 24 | `Moon Lord` | HM (HM Final (Post-Cultist)) | **Spooky + Kaleidoscope + Terraprisma Summoner** (`90.3`) | **Gaia 4-Class Pillar Rotation (Nullification-Proof)** (`90.4`) | **Gaia 4-Class Pillar Rotation (Nullification-Proof)** (`87.8` · `Armored`) | **Gaia 4-Class Pillar Rotation (Nullification-Proof)** (`79.6` · `Armored`) |
| 25 | `Champion of Timber` | Post-ML (Champion #1) | **Solar Zenith + Terraprisma Multiclass** (`92.5`) | **Solar Zenith + Terraprisma Multiclass** (`90.5`) | **Solar Zenith + Terraprisma Multiclass** (`90.4` · `Menacing`) | **Solar Zenith + Terraprisma Multiclass** (`84.5` · `Lucky`) |
| 26 | `Champion of Terra` | Post-ML (Champion #2) | **Solar Zenith + Terraprisma Multiclass** (`91.1`) | **Solar Zenith + Terraprisma Multiclass** (`89.7`) | **Solar Zenith + Terraprisma Multiclass** (`90.8` · `Armored`) | **Solar Zenith + Terraprisma Multiclass** (`88.2` · `Armored`) |
| 27 | `Champion of Earth` | Post-ML (Champion #3) | **Solar Zenith + Terraprisma Multiclass** (`90.5`) | **Solar Zenith + Terraprisma Multiclass** (`87.5`) | **Solar + Star Wrath (2.0 Meta) Melee** (`87.9` · `Armored`) | **Solar + Star Wrath (2.0 Meta) Melee** (`84.1` · `Armored`) |
| 28 | `Champion of Nature` | Post-ML (Champion #4) | **Solar Zenith + Terraprisma Multiclass** (`89.7`) | **Solar Zenith + Terraprisma Multiclass** (`87.9`) | **Stardust + Kaleidoscope + Terraprisma Summoner** (`80.1` · `Menacing`) | **Stardust + Kaleidoscope + Terraprisma Summoner** (`75.4` · `Menacing`) |
| 29 | `Champion of Life` | Post-ML (Champion #5) | **Solar Zenith + Terraprisma Multiclass** (`89.0`) | **Solar Zenith + Terraprisma Multiclass** (`88.1`) | **Solar Zenith + Terraprisma Multiclass** (`90.4` · `Armored`) | **Solar + Star Wrath (2.0 Meta) Melee** (`87.4` · `Armored`) |
| 30 | `Champion of Death` | Post-ML (Champion #6) | **Solar Zenith + Terraprisma Multiclass** (`91.0`) | **Solar Zenith + Terraprisma Multiclass** (`89.3`) | **Stardust + Kaleidoscope + Terraprisma Summoner** (`91.2` · `Armored`) | **Stardust + Kaleidoscope + Terraprisma Summoner** (`89.7` · `Armored`) |
| 31 | `Champion of Spirit` | Post-ML (Champion #7) | **Solar Zenith + Terraprisma Multiclass** (`88.6`) | **Solar Zenith + Terraprisma Multiclass** (`86.7`) | **Stardust + Kaleidoscope + Terraprisma Summoner** (`88.8` · `Armored`) | **Stardust + Kaleidoscope + Terraprisma Summoner** (`85.1` · `Armored`) |
| 32 | `Champion of Will` | Post-ML (Champion #8) | **Solar Zenith + Terraprisma Multiclass** (`92.6`) | **Solar Zenith + Terraprisma Multiclass** (`90.3`) | **Stardust + Kaleidoscope + Terraprisma Summoner** (`93.1` · `Armored`) | **Stardust + Kaleidoscope + Terraprisma Summoner** (`91.3` · `Armored`) |
| 33 | `Eridanus, Champion of Cosmos` | Post-ML (Post-ML #9) | **Solar Zenith + Terraprisma Multiclass** (`91.2`) | **Solar Zenith + Terraprisma Multiclass** (`77.4`) | **Stardust + Kaleidoscope + Terraprisma Summoner** (`91.0` · `Armored`) | **Stardust + Kaleidoscope + Terraprisma Summoner** (`86.2` · `Armored`) |
| 34 | `Abominationn` | Post-ML (Post-ML #10) | **Eridanus 4-Class Rotation + Force of Cosmos + Graze** (`72.7`) | **Eridanus 4-Class Rotation + Force of Cosmos + Graze** (`78.3`) | **Stardust + Kaleidoscope + Terraprisma Summoner** (`89.0` · `Menacing`) | **Stardust + Kaleidoscope + Terraprisma Summoner** (`80.1` · `Armored`) |
| 35 | `Mutant` | Post-ML (FINAL BOSS) | **Styx Graze + Abominable Wand + Mega Souls** (`92.6`) | **Stardust + Kaleidoscope + Unleashed Ocean Summoner** (`90.0`) | **Styx Graze + Abominable Wand + Mega Souls** (`92.2` · `Armored`) | **Styx Graze + Abominable Wand + Mega Souls** (`87.4` · `Armored`) |

---

## 3. 35 Boss İçin Detaylı 5-Sınıf Karşılaştırması ve #1 OP Build Reçeteleri

### Bölüm A — Pre-Hardmode (11 Boss)

#### #1. Trojan Squirrel *(Pre-HM — Pre-Boss #1)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 1,850` / `Ex 3,700` / `Et 3,700` / `Maso 5,550` · Defans `Van 2` / `Et 2` · Boss DR `Van 0%` / `Et 0%`
- **Ağırlık Profili:** Burst `6` · Pierce `9` · Homing `4` · Mobility `6` · Def/DR `6` · Sustain `5` · Debuff `2`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Boomstick + Snapthorn Hibrit** *(Multiclass)* | `97.6` (Warding) | `83.6` (Warding) | **`81.9`** (Warding · `143` DPS · `25.9s`) | **`79.4`** (Warding · `143` DPS · `38.8s`) |
| #2 | **Snapthorn + Flinx/Abigail Summoner** *(Summon)* | `97.2` (Warding) | `83.2` (Warding) | **`81.8`** (Warding · `122` DPS · `30.4s`) | **`71.9`** (Warding · `122` DPS · `45.6s`) |
| #3 | **Blade of Grass + Platinum Melee** *(Melee)* | `97.3` (Warding) | `82.8` (Warding) | **`81.3`** (Warding · `126` DPS · `29.4s`) | **`76.4`** (Warding · `126` DPS · `44.1s`) |
| #4 | **Platinum/Gold Bow + Jester's Ranger** *(Ranged)* | `96.8` (Warding) | `81.7` (Warding) | **`80.2`** (Warding · `93` DPS · `39.7s`) | **`68.9`** (Warding · `93` DPS · `59.6s`) |
| #5 | **Demon Scythe / Diamond Staff Mage** *(Magic)* | `96.6` (Warding) | `81.1` (Warding) | **`79.5`** (Warding · `85` DPS · `43.4s`) | **`60.6`** (Warding · `85` DPS · `65.1s`) |

- **Eternity #1 Kazanan (`81.9` · `Warding` · `5` slot):** **Boomstick + Snapthorn Hibrit**
  - **Silahlar:** `Boomstick` (`Silver Bullets`)
  - **Zırh:** `Platinum Armor`
  - **Eternity Aksesuarları (5):** `Hermes Boots`, `Cloud in a Bottle`, `Cactus Enchantment`, `Jungle Enchantment`, `Shackle`
  - **Masochist #1 (`79.4` · `Warding` · `6` slot):** **Boomstick + Snapthorn Hibrit** — `Hermes Boots`, `Cloud in a Bottle`, `Cactus Enchantment`, `Jungle Enchantment`, `Shackle`, `Band of Regeneration`

#### #2. King Slime *(Pre-HM — Pre-Boss #2)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 2,000` / `Ex 2,800` / `Et 2,800` / `Maso 3,570` · Defans `Van 10` / `Et 10` · Boss DR `Van 0%` / `Et 0%`
- **Ağırlık Profili:** Burst `6` · Pierce `5` · Homing `5` · Mobility `7` · Def/DR `6` · Sustain `5` · Debuff `3`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Boomstick + Snapthorn Hibrit** *(Multiclass)* | `82.0` (Warding) | `80.1` (Warding) | **`70.8`** (Warding · `110` DPS · `25.4s`) | **`61.1`** (Warding · `110` DPS · `32.4s`) |
| #2 | **Blade of Grass + Platinum Melee** *(Melee)* | `81.1` (Warding) | `78.0` (Warding) | **`66.0`** (Warding · `82` DPS · `34.1s`) | **`58.6`** (Warding · `82` DPS · `43.5s`) |
| #3 | **Snapthorn + Flinx/Abigail Summoner** *(Summon)* | `81.9` (Warding) | `77.0` (Warding) | **`65.4`** (Warding · `80` DPS · `35.0s`) | **`58.7`** (Warding · `80` DPS · `44.6s`) |
| #4 | **Demon Scythe / Diamond Staff Mage** *(Magic)* | `80.2` (Warding) | `71.0` (Warding) | **`61.2`** (Warding · `60` DPS · `46.4s`) | **`54.3`** (Menacing · `75` DPS · `47.7s`) |
| #5 | **Platinum/Gold Bow + Jester's Ranger** *(Ranged)* | `80.1` (Warding) | `73.9` (Warding) | **`60.8`** (Warding · `56` DPS · `49.6s`) | **`53.9`** (Menacing · `71` DPS · `50.3s`) |

- **Eternity #1 Kazanan (`70.8` · `Warding` · `5` slot):** **Boomstick + Snapthorn Hibrit**
  - **Silahlar:** `Boomstick` (`Silver Bullets`)
  - **Zırh:** `Platinum Armor`
  - **Eternity Aksesuarları (5):** `Hermes Boots`, `Cloud in a Bottle`, `Cactus Enchantment`, `Jungle Enchantment`, `Shackle`
  - **Masochist #1 (`61.1` · `Warding` · `6` slot):** **Boomstick + Snapthorn Hibrit** — `Hermes Boots`, `Cloud in a Bottle`, `Cactus Enchantment`, `Jungle Enchantment`, `Shackle`, `Band of Regeneration`

#### #3. Eye of Cthulhu *(Pre-HM — Early Pre-HM)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 2,800` / `Ex 3,640` / `Et 3,640` / `Maso 4,641` · Defans `Van 8` / `Et 8` · Boss DR `Van 0%` / `Et 0%`
- **Ağırlık Profili:** Burst `7` · Pierce `5` · Homing `6` · Mobility `8` · Def/DR `6` · Sustain `6` · Debuff `4`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Demon Scythe / Diamond Staff Mage** *(Magic)* | `97.7` (Warding/Menacing) | `97.1` (Warding) | **`81.4`** (Warding · `204` DPS · `17.8s`) | **`76.7`** (Warding · `204` DPS · `22.7s`) |
| #2 | **Boomstick + Snapthorn Hibrit** *(Multiclass)* | `96.9` (Warding/Menacing) | `96.1` (Warding) | **`77.8`** (Warding · `117` DPS · `31.1s`) | **`72.2`** (Warding · `117` DPS · `39.7s`) |
| #3 | **Snapthorn + Flinx/Abigail Summoner** *(Summon)* | `96.2` (Warding/Menacing) | `95.3` (Warding) | **`72.6`** (Warding · `88` DPS · `41.5s`) | **`66.2`** (Warding/Menacing · `100` DPS · `46.4s`) |
| #4 | **Blade of Grass + Platinum Melee** *(Melee)* | `96.2` (Warding/Menacing) | `95.4` (Warding) | **`72.2`** (Warding · `88` DPS · `41.6s`) | **`66.2`** (Warding · `88` DPS · `53.0s`) |
| #5 | **Platinum/Gold Bow + Jester's Ranger** *(Ranged)* | `95.4` (Warding/Menacing) | `94.5` (Warding) | **`65.9`** (Menacing · `72` DPS · `50.7s`) | **`59.0`** (Menacing · `74` DPS · `62.5s`) |

- **Eternity #1 Kazanan (`81.4` · `Warding` · `5` slot):** **Demon Scythe / Diamond Staff Mage**
  - **Silahlar:** `Demon Scythe`
  - **Zırh:** `Jungle Armor`
  - **Eternity Aksesuarları (5):** `Hermes Boots`, `Cloud in a Bottle`, `Copper Enchantment`, `Jungle Enchantment`, `Slimy Shield`
  - **Masochist #1 (`76.7` · `Warding` · `6` slot):** **Demon Scythe / Diamond Staff Mage** — `Hermes Boots`, `Cloud in a Bottle`, `Copper Enchantment`, `Jungle Enchantment`, `Slimy Shield`, `Band of Regeneration`

#### #4. Cursed Coffin *(Pre-HM — Post-EoC)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 3,000` / `Ex 6,000` / `Et 6,000` / `Maso 9,000` · Defans `Van 10` / `Et 10` · Boss DR `Van 0%` / `Et 0%`
- **Ağırlık Profili:** Burst `7` · Pierce `5` · Homing `7` · Mobility `7` · Def/DR `7` · Sustain `7` · Debuff `4`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Demon Scythe + Snapthorn Hibrit** *(Multiclass)* | `85.1` (Warding) | `82.3` (Warding) | **`82.3`** (Warding · `233` DPS · `25.8s`) | **`71.1`** (Warding · `231` DPS · `38.9s`) |
| #2 | **Demon Scythe (2.0 Unnerfed!) Mage** *(Magic)* | `85.1` (Warding) | `82.1` (Warding) | **`82.0`** (Warding · `218` DPS · `27.6s`) | **`70.2`** (Warding · `216` DPS · `41.6s`) |
| #3 | **Snapthorn + Vampire Frog Summoner** *(Summon)* | `86.2` (Warding) | `82.7` (Warding) | **`81.7`** (Warding · `175` DPS · `34.3s`) | **`68.6`** (Warding · `175` DPS · `51.4s`) |
| #4 | **Blade of Grass / Rotted Fork Melee** *(Melee)* | `83.3` (Warding) | `77.3` (Warding) | **`70.0`** (Menacing · `104` DPS · `57.9s`) | **`56.6`** (Menacing · `108` DPS · `83.7s`) |
| #5 | **Demon/Tendon Bow Piercer Ranger** *(Ranged)* | `83.2` (Warding) | `76.1` (Warding) | **`68.2`** (Warding · `79` DPS · `75.7s`) | **`55.3`** (Menacing · `98` DPS · `91.4s`) |

- **Eternity #1 Kazanan (`82.3` · `Warding` · `5` slot):** **Demon Scythe + Snapthorn Hibrit**
  - **Silahlar:** `Demon Scythe`
  - **Zırh:** `Jungle Armor`
  - **Eternity Aksesuarları (5):** `Shield of Cthulhu`, `Spectre Boots`, `Cloud in a Bottle`, `Tin Enchantment`, `Slimy Shield`
  - **Masochist #1 (`71.1` · `Warding` · `6` slot):** **Demon Scythe + Snapthorn Hibrit** — `Shield of Cthulhu`, `Spectre Boots`, `Cloud in a Bottle`, `Tin Enchantment`, `Slimy Shield`, `Band of Regeneration`

#### #5. Eater of Worlds *(Pre-HM — Evil Boss (Corruption))*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 10,050` / `Ex 15,120` / `Et 15,120` / `Maso 19,224` · Defans `Van 8` / `Et 18` · Boss DR `Van 0%` / `Et 18%`
- **Ağırlık Profili:** Burst `5` · Pierce `10` · Homing `4` · Mobility `6` · Def/DR `7` · Sustain `7` · Debuff `6`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Demon Scythe + Snapthorn Hibrit** *(Multiclass)* | `84.6` (Warding) | `82.7` (Warding) | **`77.6`** (Warding · `244` DPS · `61.9s`) | **`63.7`** (Menacing · `311` DPS · `61.9s`) |
| #2 | **Demon Scythe (2.0 Unnerfed!) Mage** *(Magic)* | `84.5` (Warding) | `82.5` (Warding) | **`76.8`** (Warding · `236` DPS · `64.2s`) | **`63.0`** (Menacing · `300` DPS · `64.1s`) |
| #3 | **Snapthorn + Vampire Frog Summoner** *(Summon)* | `83.4` (Warding) | `78.7` (Warding/Menacing) | **`61.1`** (Warding · `118` DPS · `127.6s`) | **`52.1`** (Menacing · `152` DPS · `126.3s`) |
| #4 | **Demon/Tendon Bow Piercer Ranger** *(Ranged)* | `78.2` (Menacing) | `71.6` (Warding/Menacing) | **`52.5`** (Warding · `73` DPS · `206.6s`) | **`46.4`** (Menacing · `95` DPS · `203.0s`) |
| #5 | **Blade of Grass / Rotted Fork Melee** *(Melee)* | `78.9` (Menacing) | `72.1` (Warding/Menacing) | **`50.4`** (Menacing · `84` DPS · `180.4s`) | **`45.5`** (Menacing · `88` DPS · `219.0s`) |

- **Eternity #1 Kazanan (`77.6` · `Warding` · `5` slot):** **Demon Scythe + Snapthorn Hibrit**
  - **Silahlar:** `Demon Scythe`
  - **Zırh:** `Jungle Armor`
  - **Eternity Aksesuarları (5):** `Shield of Cthulhu`, `Spectre Boots`, `Cloud in a Bottle`, `Tin Enchantment`, `Slimy Shield`
  - **Masochist #1 (`63.7` · `Menacing` · `6` slot):** **Demon Scythe + Snapthorn Hibrit** — `Shield of Cthulhu`, `Spectre Boots`, `Cloud in a Bottle`, `Tin Enchantment`, `Slimy Shield`, `Band of Regeneration`

#### #6. Brain of Cthulhu *(Pre-HM — Evil Boss (Crimson))*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 3,250` / `Ex 5,525` / `Et 7,755` / `Maso 9,885` · Defans `Van 14` / `Et 14` · Boss DR `Van 0%` / `Et 25%`
- **Ağırlık Profili:** Burst `6` · Pierce `8` · Homing `7` · Mobility `7` · Def/DR `6` · Sustain `6` · Debuff `6`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Demon Scythe + Snapthorn Hibrit** *(Multiclass)* | `85.7` (Warding) | `84.6` (Warding) | **`81.9`** (Menacing · `268` DPS · `29.0s`) | **`79.0`** (Warding · `220` DPS · `45.0s`) |
| #2 | **Demon Scythe (2.0 Unnerfed!) Mage** *(Magic)* | `85.3` (Warding) | `84.1` (Warding) | **`81.1`** (Warding · `223` DPS · `34.8s`) | **`71.9`** (Warding · `222` DPS · `44.6s`) |
| #3 | **Snapthorn + Vampire Frog Summoner** *(Summon)* | `85.9` (Warding) | `83.9` (Warding) | **`76.7`** (Warding · `125` DPS · `62.1s`) | **`62.5`** (Menacing · `156` DPS · `63.5s`) |
| #4 | **Demon/Tendon Bow Piercer Ranger** *(Ranged)* | `83.5` (Warding) | `81.2` (Warding) | **`66.2`** (Warding · `71` DPS · `108.6s`) | **`52.6`** (Menacing · `90` DPS · `109.2s`) |
| #5 | **Blade of Grass / Rotted Fork Melee** *(Melee)* | `83.3` (Menacing) | `80.9` (Warding) | **`64.8`** (Warding · `68` DPS · `114.5s`) | **`52.3`** (Menacing · `89` DPS · `110.7s`) |

- **Eternity #1 Kazanan (`81.9` · `Menacing` · `5` slot):** **Demon Scythe + Snapthorn Hibrit**
  - **Silahlar:** `Demon Scythe`
  - **Zırh:** `Crimson Armor`
  - **Eternity Aksesuarları (5):** `Shield of Cthulhu`, `Spectre Boots`, `Cloud in a Bottle`, `Tin Enchantment`, `Worm Scarf`
  - **Masochist #1 (`79.0` · `Warding` · `6` slot):** **Demon Scythe + Snapthorn Hibrit** — `Shield of Cthulhu`, `Spectre Boots`, `Cloud in a Bottle`, `Tin Enchantment`, `Worm Scarf`, `Band of Regeneration`

#### #7. Queen Bee *(Pre-HM — Mid Pre-HM)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 3,400` / `Ex 4,760` / `Et 6,666` / `Maso 8,499` · Defans `Van 12` / `Et 16` · Boss DR `Van 0%` / `Et 0%`
- **Ağırlık Profili:** Burst `7` · Pierce `4` · Homing `7` · Mobility `8` · Def/DR `6` · Sustain `7` · Debuff `8`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Snapthorn + Imp/Hornet Summoner** *(Summon)* | `86.8` (Warding) | `85.4` (Warding) | **`83.6`** (Menacing · `185` DPS · `36.1s`) | **`82.6`** (Warding · `153` DPS · `55.7s`) |
| #2 | **Demon Scythe + Imp Hibrit** *(Multiclass)* | `97.6` (Warding) | `85.2` (Warding) | **`83.5`** (Menacing · `262` DPS · `25.4s`) | **`82.6`** (Warding · `221` DPS · `38.5s`) |
| #3 | **Demon Scythe + Jungle Mage** *(Magic)* | `84.8` (Warding) | `83.6` (Warding) | **`81.9`** (Menacing · `248` DPS · `26.8s`) | **`79.0`** (Warding · `203` DPS · `41.8s`) |
| #4 | **Volcano + Molten Melee** *(Melee)* | `97.2` (Warding) | `83.7` (Warding) | **`81.9`** (Warding · `188` DPS · `35.4s`) | **`82.0`** (Warding · `188` DPS · `45.2s`) |
| #5 | **Demon/Tendon Bow + Fossil Ranger** *(Ranged)* | `84.2` (Warding) | `82.5` (Warding/Menacing) | **`77.6`** (Menacing · `91` DPS · `73.4s`) | **`72.5`** (Warding · `75` DPS · `113.6s`) |

- **Eternity #1 Kazanan (`83.6` · `Menacing` · `5` slot):** **Snapthorn + Imp/Hornet Summoner**
  - **Silahlar:** `Snapthorn`
  - **Zırh:** `Obsidian Armor`
  - **Eternity Aksesuarları (5):** `Shield of Cthulhu`, `Lightning Boots`, `Worm Scarf`, `Crimson Enchantment`, `Fossil Enchantment`
  - **Masochist #1 (`82.6` · `Warding` · `6` slot):** **Demon Scythe + Imp Hibrit** — `Shield of Cthulhu`, `Lightning Boots`, `Worm Scarf`, `Bezoar`, `Fossil Enchantment`, `Band of Regeneration`

#### #8. Skeletron *(Pre-HM — Late Pre-HM)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 5,600` / `Ex 11,920` / `Et 11,408` / `Maso 14,544` · Defans `Van 16` / `Et 18` · Boss DR `Van 0%` / `Et 0%`
- **Ağırlık Profili:** Burst `7` · Pierce `6` · Homing `8` · Mobility `8` · Def/DR `7` · Sustain `7` · Debuff `5`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **The Bee's Knees + Hive Pack Ranger** *(Ranged)* | `86.5` (Warding) | `82.7` (Warding) | **`86.7`** (Lucky/Menacing · `310` DPS · `36.8s`) | **`79.4`** (Warding · `263` DPS · `55.2s`) |
| #2 | **The Bee's Knees + Imp Hibrit** *(Multiclass)* | `85.9` (Warding) | `82.2` (Warding) | **`85.6`** (Warding · `312` DPS · `36.5s`) | **`75.5`** (Warding · `312` DPS · `46.6s`) |
| #3 | **Snapthorn + Imp/Hornet Summoner** *(Summon)* | `84.4` (Warding) | `78.6` (Warding) | **`84.0`** (Armored · `190` DPS · `60.2s`) | **`67.7`** (Menacing · `228` DPS · `63.8s`) |
| #4 | **Volcano + Molten Melee** *(Melee)* | `82.6` (Warding) | `77.9` (Warding) | **`80.7`** (Warding · `206` DPS · `55.4s`) | **`66.2`** (Lucky/Menacing · `245` DPS · `59.4s`) |
| #5 | **Demon Scythe + Jungle Mage** *(Magic)* | `82.5` (Warding) | `73.7` (Warding) | **`78.6`** (Warding · `232` DPS · `49.1s`) | **`66.3`** (Warding · `231` DPS · `63.0s`) |

- **Eternity #1 Kazanan (`86.7` · `Lucky/Menacing` · `5` slot):** **The Bee's Knees + Hive Pack Ranger**
  - **Silahlar:** `The Bee's Knees` (`Wooden Arrows`)
  - **Zırh:** `Crimson Armor`
  - **Eternity Aksesuarları (5):** `The Queen's Stinger`, `Lightning Boots`, `Worm Scarf`, `Bee Enchantment`, `Fossil Enchantment`
  - **Masochist #1 (`79.4` · `Warding` · `6` slot):** **The Bee's Knees + Hive Pack Ranger** — `The Queen's Stinger`, `Lightning Boots`, `Worm Scarf`, `Bee Enchantment`, `Fossil Enchantment`, `Bezoar`

#### #9. Deerclops *(Pre-HM — Late Pre-HM)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 7,000` / `Ex 11,900` / `Et 14,875` / `Maso 18,965` · Defans `Van 10` / `Et 10` · Boss DR `Van 0%` / `Et 0%`
- **Ağırlık Profili:** Burst `8` · Pierce `4` · Homing `7` · Mobility `7` · Def/DR `7` · Sustain `7` · Debuff `6`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Night's Edge + Spinal Tap Hibrit** *(Multiclass)* | `97.6` (Warding) | `87.0` (Warding) | **`86.0`** (Menacing · `500` DPS · `29.7s`) | **`85.1`** (Warding · `428` DPS · `44.3s`) |
| #2 | **Night's Edge + Molten Melee** *(Melee)* | `97.7` (Warding) | `86.1` (Warding) | **`84.9`** (Warding · `461` DPS · `32.3s`) | **`80.7`** (Warding · `461` DPS · `41.2s`) |
| #3 | **Hellwing Bow + Necro Ranger** *(Ranged)* | `87.3` (Warding) | `85.4` (Warding) | **`84.5`** (Menacing · `287` DPS · `51.9s`) | **`73.6`** (Warding · `245` DPS · `77.4s`) |
| #4 | **Spinal Tap + Obsidian Summoner** *(Summon)* | `87.2` (Warding) | `85.0` (Warding) | **`83.6`** (Warding · `245` DPS · `60.8s`) | **`66.9`** (Menacing · `290` DPS · `65.3s`) |
| #5 | **Demon Scythe (2.0) + Jungle Mage** *(Magic)* | `85.7` (Warding) | `83.6` (Warding) | **`82.5`** (Warding · `232` DPS · `64.3s`) | **`65.9`** (Menacing · `284` DPS · `66.9s`) |

- **Eternity #1 Kazanan (`86.0` · `Menacing` · `5` slot):** **Night's Edge + Spinal Tap Hibrit**
  - **Silahlar:** `Night's Edge`
  - **Zırh:** `Molten Armor`
  - **Eternity Aksesuarları (5):** `Necromantic Brew`, `Terraspark Boots`, `Worm Scarf`, `Crimson Enchantment`, `Fossil Enchantment`
  - **Masochist #1 (`85.1` · `Warding` · `6` slot):** **Night's Edge + Spinal Tap Hibrit** — `Necromantic Brew`, `Terraspark Boots`, `Worm Scarf`, `Crimson Enchantment`, `Fossil Enchantment`, `Obsidian Shield`

#### #10. Deviantt (2.0) *(Pre-HM — Pre-WoF Gatekeeper)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 6,000` / `Ex 12,000` / `Et 25,200` / `Maso 40,500` · Defans `Van 10` / `Et 10` · Boss DR `Van 0%` / `Et 0%`
- **Ağırlık Profili:** Burst `7` · Pierce `5` · Homing `8` · Mobility `9` · Def/DR `7` · Sustain `8` · Debuff `6`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Night's Edge + Spinal Tap Hibrit** *(Multiclass)* | `86.5` (Warding) | `86.4` (Warding) | **`84.6`** (Warding · `417` DPS · `60.4s`) | **`73.0`** (Warding · `417` DPS · `97.1s`) |
| #2 | **Night's Edge + Molten Melee** *(Melee)* | `85.2` (Warding) | `85.2` (Warding) | **`83.5`** (Warding · `449` DPS · `56.2s`) | **`65.1`** (Warding · `449` DPS · `90.3s`) |
| #3 | **Hellwing Bow + Necro Ranger** *(Ranged)* | `85.8` (Warding) | `84.9` (Warding) | **`80.1`** (Menacing · `279` DPS · `90.3s`) | **`57.1`** (Menacing · `287` DPS · `141.0s`) |
| #4 | **Demon Scythe (2.0) + Jungle Mage** *(Magic)* | `83.9` (Warding) | `83.0` (Warding) | **`73.4`** (Warding · `225` DPS · `112.0s`) | **`53.6`** (Menacing · `276` DPS · `146.8s`) |
| #5 | **Spinal Tap + Obsidian Summoner** *(Summon)* | `85.6` (Warding) | `84.4` (Warding) | **`72.7`** (Warding · `245` DPS · `103.0s`) | **`54.9`** (Menacing · `290` DPS · `139.4s`) |

- **Eternity #1 Kazanan (`84.6` · `Warding` · `5` slot):** **Night's Edge + Spinal Tap Hibrit**
  - **Silahlar:** `Night's Edge`
  - **Zırh:** `Molten Armor`
  - **Eternity Aksesuarları (5):** `Necromantic Brew`, `Terraspark Boots`, `Worm Scarf`, `Crimson Enchantment`, `Fossil Enchantment`
  - **Masochist #1 (`73.0` · `Warding` · `6` slot):** **Night's Edge + Spinal Tap Hibrit** — `Necromantic Brew`, `Terraspark Boots`, `Worm Scarf`, `Crimson Enchantment`, `Fossil Enchantment`, `Obsidian Shield`

#### #11. Wall of Flesh *(Pre-HM — Pre-HM Final)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 8,000` / `Ex 11,200` / `Et 22,400` / `Maso 31,416` · Defans `Van 12` / `Et 12` · Boss DR `Van 0%` / `Et 22%`
- **Ağırlık Profili:** Burst `8` · Pierce `8` · Homing `6` · Mobility `8` · Def/DR `7` · Sustain `7` · Debuff `6`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Night's Edge + Molten Melee** *(Melee)* | `84.8` (Warding) | `83.6` (Warding) | **`71.6`** (Armored · `588` DPS · `38.1s`) | **`64.8`** (Armored · `588` DPS · `53.4s`) |
| #2 | **Nekomi Graze + Hellwing Multiclass** *(Multiclass)* | `84.5` (Warding) | `82.5` (Warding) | **`71.0`** (Armored · `394` DPS · `56.8s`) | **`63.5`** (Menacing · `461` DPS · `68.2s`) |
| #3 | **Demon Scythe + Nekomi Graze Mage** *(Magic)* | `84.4` (Warding) | `82.2` (Warding) | **`70.2`** (Armored · `367` DPS · `61.1s`) | **`62.4`** (Lucky/Menacing · `433` DPS · `72.5s`) |
| #4 | **Hellwing Bow + Necro Ranger** *(Ranged)* | `85.1` (Warding) | `83.0` (Warding) | **`67.5`** (Armored · `322` DPS · `69.6s`) | **`59.7`** (Lucky/Menacing · `381` DPS · `82.4s`) |
| #5 | **Spinal Tap + Obsidian Summoner** *(Summon)* | `84.0` (Warding) | `73.4` (Warding) | **`64.0`** (Menacing · `353` DPS · `63.4s`) | **`57.8`** (Menacing · `358` DPS · `87.8s`) |

- **Eternity #1 Kazanan (`71.6` · `Armored` · `5` slot):** **Night's Edge + Molten Melee**
  - **Silahlar:** `Night's Edge`
  - **Zırh:** `Molten Armor`
  - **Eternity Aksesuarları (5):** `Zephyr Boots`, `Supreme Deathbringer Fairy`, `Molten Enchantment`, `Worm Scarf`, `Fossil Enchantment`
  - **Masochist #1 (`64.8` · `Armored` · `6` slot):** **Night's Edge + Molten Melee** — `Zephyr Boots`, `Supreme Deathbringer Fairy`, `Molten Enchantment`, `Worm Scarf`, `Fossil Enchantment`, `Obsidian Shield`

### Bölüm B — Hardmode (13 Boss)

#### #12. Queen Slime *(HM — Early HM)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 18,000` / `Ex 28,800` / `Et 38,880` / `Maso 49,572` · Defans `Van 26` / `Et 26` · Boss DR `Van 0%` / `Et 0%`
- **Ağırlık Profili:** Burst `7` · Pierce `6` · Homing `7` · Mobility `8` · Def/DR `7` · Sustain `7` · Debuff `6`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Wizard+Adamantite Dart + Sanguine Hibrit** *(Multiclass)* | `84.4` (Warding) | `77.0` (Warding) | **`87.9`** (Warding · `1179` DPS · `33.0s`) | **`82.7`** (Warding · `1298` DPS · `38.2s`) |
| #2 | **Cool Whip + Sanguine Summoner** *(Summon)* | `85.9` (Warding) | `80.1` (Warding) | **`78.7`** (Warding · `917` DPS · `42.4s`) | **`67.6`** (Warding · `1020` DPS · `48.6s`) |
| #3 | **Wizard+Adamantite Dart/Stormbow Ranger** *(Ranged)* | `84.4` (Warding) | `79.7` (Warding) | **`75.2`** (Warding · `1054` DPS · `36.9s`) | **`66.1`** (Warding · `1162` DPS · `42.7s`) |
| #4 | **Shadowflame / Drippler + Titanium Melee** *(Melee)* | `84.4` (Warding) | `82.0` (Warding) | **`70.5`** (Warding · `450` DPS · `86.3s`) | **`60.3`** (Lucky/Menacing · `602` DPS · `82.4s`) |
| #5 | **Wizard+Forbidden Sky Fracture Mage** *(Magic)* | `83.1` (Warding) | `66.5` (Warding) | **`63.5`** (Warding · `657` DPS · `59.2s`) | **`59.4`** (Warding · `715` DPS · `69.4s`) |

- **Eternity #1 Kazanan (`87.9` · `Warding` · `6` slot):** **Wizard+Adamantite Dart + Sanguine Hibrit**
  - **Silahlar:** `Dart Rifle/Pistol` (`Ichor/Crystal Darts`)
  - **Zırh:** `Titanium Armor`
  - **Eternity Aksesuarları (6):** `Frozen Wings`, `Zephyr Boots`, `Sparkling Adoration`, `Wizard Enchantment`, `Adamantite Enchantment`, `Supreme Deathbringer Fairy`
  - **Masochist #1 (`82.7` · `Warding` · `7` slot):** **Wizard+Adamantite Dart + Sanguine Hibrit** — `Frozen Wings`, `Zephyr Boots`, `Sparkling Adoration`, `Wizard Enchantment`, `Adamantite Enchantment`, `Supreme Deathbringer Fairy`, `Avenger Emblem`

#### #13. Banished Baron *(HM — Pre-Mech)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 32,000` / `Ex 64,000` / `Et 64,000` / `Maso 96,000` · Defans `Van 26` / `Et 26` · Boss DR `Van 0%` / `Et 0%`
- **Ağırlık Profili:** Burst `7` · Pierce `4` · Homing `8` · Mobility `9` · Def/DR `5` · Sustain `7` · Debuff `7`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Wizard+Adamantite Dart + Sanguine Hibrit** *(Multiclass)* | `81.8` (Warding) | `62.5` (Warding) | **`74.4`** (Warding · `1169` DPS · `54.7s`) | **`66.4`** (Warding · `1288` DPS · `74.6s`) |
| #2 | **Cool Whip + Sanguine Summoner** *(Summon)* | `83.5` (Warding) | `64.4` (Warding) | **`64.5`** (Armored · `919` DPS · `69.6s`) | **`58.5`** (Menacing · `1232` DPS · `77.9s`) |
| #3 | **Wizard+Adamantite Dart/Stormbow Ranger** *(Ranged)* | `81.8` (Warding) | `63.6` (Warding) | **`61.9`** (Armored · `1043` DPS · `61.3s`) | **`56.8`** (Lucky · `1383` DPS · `69.4s`) |
| #4 | **Shadowflame / Drippler + Titanium Melee** *(Melee)* | `81.6` (Warding/Menacing) | `58.1` (Menacing) | **`55.1`** (Menacing · `527` DPS · `121.5s`) | **`49.7`** (Lucky/Menacing · `596` DPS · `161.1s`) |
| #5 | **Wizard+Forbidden Sky Fracture Mage** *(Magic)* | `74.7` (Warding) | `56.0` (Lucky) | **`54.5`** (Lucky · `752` DPS · `85.2s`) | **`48.7`** (Lucky · `836` DPS · `114.8s`) |

- **Eternity #1 Kazanan (`74.4` · `Warding` · `6` slot):** **Wizard+Adamantite Dart + Sanguine Hibrit**
  - **Silahlar:** `Dart Rifle/Pistol` (`Ichor/Crystal Darts`)
  - **Zırh:** `Titanium Armor`
  - **Eternity Aksesuarları (6):** `Gelic Wings`, `Zephyr Boots`, `Sparkling Adoration`, `Wizard Enchantment`, `Adamantite Enchantment`, `Supreme Deathbringer Fairy`
  - **Masochist #1 (`66.4` · `Warding` · `7` slot):** **Wizard+Adamantite Dart + Sanguine Hibrit** — `Gelic Wings`, `Zephyr Boots`, `Sparkling Adoration`, `Wizard Enchantment`, `Adamantite Enchantment`, `Supreme Deathbringer Fairy`, `Avenger Emblem`

#### #14. The Destroyer *(HM — Mech #1)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 80,000` / `Ex 120,000` / `Et 120,000` / `Maso 153,000` · Defans `Van 28` / `Et 28` · Boss DR `Van 0%` / `Et 0%`
- **Ağırlık Profili:** Burst `6` · Pierce `10` · Homing `5` · Mobility `7` · Def/DR `8` · Sustain `7` · Debuff `6`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Wizard+Adamantite Dart + Sanguine Hibrit** *(Multiclass)* | `82.1` (Warding) | `61.9` (Warding) | **`82.6`** (Warding · `1531` DPS · `78.4s`) | **`69.0`** (Warding · `1687` DPS · `90.7s`) |
| #2 | **Wizard+Adamantite Dart/Stormbow Ranger** *(Ranged)* | `83.6` (Warding) | `72.5` (Warding) | **`63.9`** (Menacing · `1701` DPS · `70.5s`) | **`59.3`** (Lucky · `1932` DPS · `79.2s`) |
| #3 | **Cool Whip + Sanguine Summoner** *(Summon)* | `79.7` (Warding) | `57.7` (Menacing) | **`58.8`** (Menacing · `1080` DPS · `111.1s`) | **`53.6`** (Menacing · `1212` DPS · `126.2s`) |
| #4 | **Shadowflame / Drippler + Titanium Melee** *(Melee)* | `80.1` (Lucky/Menacing) | `71.7` (Warding) | **`58.0`** (Warding · `811` DPS · `148.0s`) | **`53.2`** (Lucky · `1078` DPS · `141.9s`) |
| #5 | **Wizard+Forbidden Sky Fracture Mage** *(Magic)* | `70.2` (Warding) | `55.0` (Lucky) | **`54.3`** (Lucky · `1102` DPS · `108.9s`) | **`50.0`** (Lucky · `1231` DPS · `124.2s`) |

- **Eternity #1 Kazanan (`82.6` · `Warding` · `6` slot):** **Wizard+Adamantite Dart + Sanguine Hibrit**
  - **Silahlar:** `Dart Rifle/Pistol` (`Ichor/Crystal Darts`)
  - **Zırh:** `Titanium Armor`
  - **Eternity Aksesuarları (6):** `Gelic Wings`, `Zephyr Boots`, `Sparkling Adoration`, `Wizard Enchantment`, `Adamantite Enchantment`, `Supreme Deathbringer Fairy`
  - **Masochist #1 (`69.0` · `Warding` · `7` slot):** **Wizard+Adamantite Dart + Sanguine Hibrit** — `Gelic Wings`, `Zephyr Boots`, `Sparkling Adoration`, `Wizard Enchantment`, `Adamantite Enchantment`, `Supreme Deathbringer Fairy`, `Avenger Emblem`

#### #15. Skeletron Prime *(HM — Mech #2)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 28,000` / `Ex 42,000` / `Et 58,800` / `Maso 74,970` · Defans `Van 24` / `Et 28` · Boss DR `Van 0%` / `Et 0%`
- **Ağırlık Profili:** Burst `8` · Pierce `6` · Homing `7` · Mobility `8` · Def/DR `8` · Sustain `7` · Debuff `7`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Durendal + Sanguine Summoner** *(Summon)* | `85.9` (Warding) | `84.4` (Warding) | **`80.7`** (Warding · `684` DPS · `86.0s`) | **`63.3`** (Warding · `762` DPS · `98.5s`) |
| #2 | **Super Star Shooter (2.0) / Megashark Ranger** *(Ranged)* | `84.5` (Warding) | `83.2` (Warding) | **`74.0`** (Warding · `947` DPS · `62.1s`) | **`64.9`** (Warding · `1048` DPS · `71.6s`) |
| #3 | **Hallowed Megashark + Sanguine Hibrit** *(Multiclass)* | `84.4` (Warding) | `82.9` (Warding) | **`71.0`** (Warding · `671` DPS · `87.6s`) | **`61.7`** (Lucky/Menacing · `913` DPS · `82.1s`) |
| #4 | **Shadowflame + Titanium/Hallowed Melee** *(Melee)* | `84.4` (Warding) | `83.0` (Warding/Menacing) | **`70.5`** (Warding · `526` DPS · `111.7s`) | **`58.4`** (Warding · `584` DPS · `128.3s`) |
| #5 | **Refractor / Sky Fracture Mage** *(Magic)* | `83.9` (Warding) | `82.5` (Warding) | **`68.4`** (Warding · `714` DPS · `82.3s`) | **`59.5`** (Warding · `780` DPS · `96.1s`) |

- **Eternity #1 Kazanan (`80.7` · `Warding` · `6` slot):** **Durendal + Sanguine Summoner**
  - **Silahlar:** `Durendal`
  - **Zırh:** `Hallowed Armor`
  - **Eternity Aksesuarları (6):** `Gelic Wings`, `Zephyr Boots`, `Occultist's Essence`, `Wizard Enchantment`, `Palladium Enchantment`, `Remote Control`
  - **Masochist #1 (`64.9` · `Warding` · `7` slot):** **Super Star Shooter (2.0) / Megashark Ranger** — `Gelic Wings`, `Zephyr Boots`, `Wizard Enchantment`, `Adamantite Enchantment`, `Sharpshooter's Essence`, `Remote Control`, `Avenger Emblem`

#### #16. The Twins *(HM — Mech #3)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 43,000` / `Ex 64,500` / `Et 70,500` / `Maso 89,887` · Defans `Van 18` / `Et 22` · Boss DR `Van 0%` / `Et 10%`
- **Ağırlık Profili:** Burst `8` · Pierce `5` · Homing `8` · Mobility `9` · Def/DR `7` · Sustain `7` · Debuff `7`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Durendal + Sanguine Summoner** *(Summon)* | `84.2` (Warding) | `81.6` (Menacing) | **`77.4`** (Warding · `632` DPS · `111.6s`) | **`62.7`** (Warding · `702` DPS · `128.1s`) |
| #2 | **Shadowflame + Titanium/Hallowed Melee** *(Melee)* | `83.0` (Menacing) | `78.0` (Menacing) | **`71.4`** (Warding · `479` DPS · `147.2s`) | **`56.1`** (Warding · `530` DPS · `169.4s`) |
| #3 | **Hallowed Megashark + Sanguine Hibrit** *(Multiclass)* | `83.0` (Warding) | `79.0` (Warding/Menacing) | **`69.1`** (Warding · `616` DPS · `114.4s`) | **`58.8`** (Warding · `688` DPS · `130.7s`) |
| #4 | **Refractor / Sky Fracture Mage** *(Magic)* | `82.8` (Warding) | `81.0` (Warding/Menacing) | **`68.7`** (Warding · `741` DPS · `95.2s`) | **`58.8`** (Warding · `808` DPS · `111.3s`) |
| #5 | **Super Star Shooter (2.0) / Megashark Ranger** *(Ranged)* | `83.2` (Warding) | `80.0` (Warding/Menacing) | **`65.5`** (Warding · `629` DPS · `112.1s`) | **`57.1`** (Lucky/Menacing · `833` DPS · `107.9s`) |

- **Eternity #1 Kazanan (`77.4` · `Warding` · `6` slot):** **Durendal + Sanguine Summoner**
  - **Silahlar:** `Durendal`
  - **Zırh:** `Hallowed Armor`
  - **Eternity Aksesuarları (6):** `Gelic Wings`, `Zephyr Boots`, `Occultist's Essence`, `Wizard Enchantment`, `Palladium Enchantment`, `Reinforced Plating`
  - **Masochist #1 (`62.7` · `Warding` · `7` slot):** **Durendal + Sanguine Summoner** — `Gelic Wings`, `Zephyr Boots`, `Occultist's Essence`, `Wizard Enchantment`, `Palladium Enchantment`, `Reinforced Plating`, `Avenger Emblem`

#### #17. Lifelight *(HM — Post-3-Mech)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 55,000` / `Ex 110,000` / `Et 110,000` / `Maso 165,000` · Defans `Van 28` / `Et 28` · Boss DR `Van 0%` / `Et 22%`
- **Ağırlık Profili:** Burst `7` · Pierce `5` · Homing `8` · Mobility `9` · Def/DR `7` · Sustain `8` · Debuff `6`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **True Night's Edge + Hallowed Melee** *(Melee)* | `84.3` (Menacing) | `60.5` (Menacing) | **`59.8`** (Warding · `640` DPS · `171.9s`) | **`52.0`** (Lucky/Menacing · `845` DPS · `195.2s`) |
| #2 | **Durendal + Sanguine Summoner** *(Summon)* | `84.7` (Menacing) | `70.1` (Warding) | **`59.2`** (Warding · `530` DPS · `207.7s`) | **`50.4`** (Menacing · `708` DPS · `233.0s`) |
| #3 | **Refractor Blaster + Wizard Mage** *(Magic)* | `83.6` (Warding/Menacing) | `58.5` (Menacing) | **`56.4`** (Menacing · `803` DPS · `136.9s`) | **`50.4`** (Menacing · `895` DPS · `184.4s`) |
| #4 | **Hallowed Megashark + Sanguine Hibrit** *(Multiclass)* | `83.0` (Warding/Menacing) | `56.0` (Menacing) | **`55.1`** (Warding · `480` DPS · `229.4s`) | **`49.6`** (Menacing · `662` DPS · `249.3s`) |
| #5 | **Chlorophyte Megashark Ranger** *(Ranged)* | `82.5` (Warding/Menacing) | `55.5` (Menacing) | **`54.7`** (Warding · `468` DPS · `234.8s`) | **`49.4`** (Menacing · `651` DPS · `253.5s`) |

- **Eternity #1 Kazanan (`59.8` · `Warding` · `6` slot):** **True Night's Edge + Hallowed Melee**
  - **Silahlar:** `True Night's Edge`
  - **Zırh:** `Hallowed Armor`
  - **Eternity Aksesuarları (6):** `Butterfly Wings`, `Aeolus Boots`, `Dubious Circuitry`, `Wizard Enchantment`, `Titanium Enchantment`, `Barbarian's Essence`
  - **Masochist #1 (`52.0` · `Lucky/Menacing` · `7` slot):** **True Night's Edge + Hallowed Melee** — `Butterfly Wings`, `Aeolus Boots`, `Dubious Circuitry`, `Wizard Enchantment`, `Titanium Enchantment`, `Barbarian's Essence`, `Avenger Emblem`

#### #18. Plantera *(HM — Mid-HM Gate)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 30,000` / `Ex 42,000` / `Et 71,400` / `Maso 91,035` · Defans `Van 24` / `Et 24` · Boss DR `Van 0%` / `Et 25%`
- **Ağırlık Profili:** Burst `7` · Pierce `6` · Homing `7` · Mobility `8` · Def/DR `7` · Sustain `8` · Debuff `9`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Durendal + Sanguine Summoner** *(Summon)* | `86.9` (Warding) | `85.1` (Warding) | **`60.2`** (Menacing · `625` DPS · `114.3s`) | **`57.2`** (Menacing · `701` DPS · `129.9s`) |
| #2 | **Hallowed Megashark + Sanguine Hibrit** *(Multiclass)* | `86.4` (Warding) | `76.9` (Warding) | **`59.1`** (Menacing · `592` DPS · `120.5s`) | **`56.4`** (Menacing · `668` DPS · `136.3s`) |
| #3 | **True Night's Edge + Hallowed Melee** *(Melee)* | `87.0` (Warding) | `85.4` (Warding) | **`58.9`** (Menacing · `747` DPS · `95.6s`) | **`56.7`** (Lucky/Menacing · `839` DPS · `108.5s`) |
| #4 | **Chlorophyte Megashark Ranger** *(Ranged)* | `86.3` (Warding) | `76.4` (Warding) | **`58.8`** (Menacing · `578` DPS · `123.4s`) | **`56.1`** (Menacing · `657` DPS · `138.6s`) |
| #5 | **Refractor Blaster + Wizard Mage** *(Magic)* | `86.0` (Warding) | `79.3` (Warding) | **`58.4`** (Menacing · `807` DPS · `88.5s`) | **`56.0`** (Menacing · `896` DPS · `101.6s`) |

- **Eternity #1 Kazanan (`60.2` · `Menacing` · `6` slot):** **Durendal + Sanguine Summoner**
  - **Silahlar:** `Durendal`
  - **Zırh:** `Hallowed Armor`
  - **Eternity Aksesuarları (6):** `Butterfly Wings`, `Aeolus Boots`, `Dubious Circuitry`, `Bionomic Cluster`, `Pure Heart`, `Occultist's Essence`
  - **Masochist #1 (`57.2` · `Menacing` · `7` slot):** **Durendal + Sanguine Summoner** — `Butterfly Wings`, `Aeolus Boots`, `Dubious Circuitry`, `Bionomic Cluster`, `Pure Heart`, `Occultist's Essence`, `Avenger Emblem`

#### #19. Golem *(HM — Post-Plantera)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 60,000` / `Ex 90,000` / `Et 160,788` / `Maso 204,993` · Defans `Van 24` / `Et 24` · Boss DR `Van 0%` / `Et 10%`
- **Ağırlık Profili:** Burst `8` · Pierce `8` · Homing `6` · Mobility `7` · Def/DR `8` · Sustain `8` · Debuff `7`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Terra Blade + Wizard+Spectre Melee** *(Melee)* | `90.2` (Warding) | `88.5` (Warding) | **`86.9`** (Warding · `2692` DPS · `59.7s`) | **`78.1`** (Warding · `2944` DPS · `69.6s`) |
| #2 | **Terra Blade + Raven + Spectre Hibrit** *(Multiclass)* | `90.2` (Warding) | `88.5` (Warding) | **`86.8`** (Warding · `2474` DPS · `65.0s`) | **`75.7`** (Warding · `2716` DPS · `75.5s`) |
| #3 | **Snowman Cannon (2.0 Unnerfed!) Ranger** *(Ranged)* | `88.8` (Warding) | `84.8` (Warding) | **`75.7`** (Warding · `2753` DPS · `58.4s`) | **`67.5`** (Warding · `2988` DPS · `68.6s`) |
| #4 | **Dark Harvest + Raven Summoner** *(Summon)* | `89.0` (Warding) | `85.5` (Warding) | **`75.2`** (Warding · `3711` DPS · `43.3s`) | **`68.5`** (Warding · `4335` DPS · `47.3s`) |
| #5 | **Razorpine + Spectre Mage** *(Magic)* | `88.4` (Warding) | `85.0` (Warding) | **`64.7`** (Warding · `1044` DPS · `153.9s`) | **`55.6`** (Warding · `1147` DPS · `178.8s`) |

- **Eternity #1 Kazanan (`86.9` · `Warding` · `6` slot):** **Terra Blade + Wizard+Spectre Melee**
  - **Silahlar:** `Terra Blade`
  - **Zırh:** `Chlorophyte Mask + Turtle Scale Mail + Chlorophyte Greaves`
  - **Eternity Aksesuarları (6):** `Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment`, `Spectre Enchantment`, `Lump of Flesh`
  - **Masochist #1 (`78.1` · `Warding` · `7` slot):** **Terra Blade + Wizard+Spectre Melee** — `Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment`, `Spectre Enchantment`, `Lump of Flesh`, `Papyrus Scarab`

#### #20. Betsy *(HM — Post-Golem (OOA T3))*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 50,000` / `Ex 75,000` / `Et 100,000` / `Maso 127,500` · Defans `Van 38` / `Et 38` · Boss DR `Van 0%` / `Et 0%`
- **Ağırlık Profili:** Burst `8` · Pierce `6` · Homing `8` · Mobility `9` · Def/DR `7` · Sustain `7` · Debuff `7`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Dark Harvest + Raven/Xeno Summoner** *(Summon)* | `88.8` (Warding) | `87.5` (Warding) | **`86.6`** (Warding · `3700` DPS · `27.0s`) | **`76.8`** (Warding · `4356` DPS · `29.3s`) |
| #2 | **Snowman Cannon (2.0) + Shroomite Ranger** *(Ranged)* | `88.3` (Warding) | `87.3` (Warding) | **`86.4`** (Warding · `1979` DPS · `50.5s`) | **`78.7`** (Warding · `2166` DPS · `58.9s`) |
| #3 | **Valhalla Mix + Terra Blade Melee** *(Melee)* | `87.5` (Warding) | `86.5` (Warding) | **`86.2`** (Warding · `1915` DPS · `52.2s`) | **`85.4`** (Warding · `2095` DPS · `60.9s`) |
| #4 | **Terra Blade + Raven + Beetle Hibrit** *(Multiclass)* | `86.3` (Menacing) | `85.3` (Menacing) | **`85.2`** (Menacing · `1570` DPS · `63.7s`) | **`83.4`** (Warding/Menacing · `1644` DPS · `77.5s`) |
| #5 | **Laser Machinegun / Razorpine Mage** *(Magic)* | `87.7` (Menacing) | `86.5` (Warding) | **`81.2`** (Warding/Menacing · `1060` DPS · `94.4s`) | **`64.8`** (Warding · `1082` DPS · `117.8s`) |

- **Eternity #1 Kazanan (`86.6` · `Warding` · `6` slot):** **Dark Harvest + Raven/Xeno Summoner**
  - **Silahlar:** `Dark Harvest`
  - **Zırh:** `Spooky Armor`
  - **Eternity Aksesuarları (6):** `Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment`, `Spooky Enchantment`, `Occultist's Essence`
  - **Masochist #1 (`85.4` · `Warding` · `7` slot):** **Valhalla Mix + Terra Blade Melee** — `Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment`, `Beetle Enchantment`, `Lump of Flesh`, `Papyrus Scarab`

#### #21. Duke Fishron *(HM — Late HM)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 60,000` / `Ex 78,000` / `Et 135,000` / `Maso 175,000` · Defans `Van 45` / `Et 45` · Boss DR `Van 0%` / `Et 0%`
- **Ağırlık Profili:** Burst `8` · Pierce `4` · Homing `9` · Mobility `10` · Def/DR `6` · Sustain `7` · Debuff `8`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Gaia Typhoon / Snowman Graze Hibrit** *(Multiclass)* | `88.7` (Menacing) | `89.4` (Warding) | **`87.7`** (Armored · `1719` DPS · `78.5s`) | **`70.0`** (Armored · `1893` DPS · `92.4s`) |
| #2 | **Beetle + Terra Blade Melee** *(Melee)* | `87.1` (Menacing) | `88.1` (Menacing) | **`84.2`** (Armored · `1548` DPS · `87.2s`) | **`67.2`** (Armored · `1721` DPS · `101.7s`) |
| #3 | **Tsunami / Snowman Cannon Ranger** *(Ranged)* | `90.8` (Menacing) | `91.4` (Warding) | **`81.8`** (Armored · `1824` DPS · `74.0s`) | **`68.1`** (Armored · `2006` DPS · `87.2s`) |
| #4 | **Dark Harvest + Raven Summoner** *(Summon)* | `89.1` (Warding) | `88.3` (Warding) | **`75.6`** (Armored · `3345` DPS · `40.4s`) | **`68.0`** (Armored · `3973` DPS · `44.0s`) |
| #5 | **Razorblade Typhoon / Razorpine Mage** *(Magic)* | `86.1` (Warding) | `79.6` (Warding) | **`66.1`** (Armored · `1224` DPS · `110.3s`) | **`59.2`** (Lucky/Menacing · `1598` DPS · `109.5s`) |

- **Eternity #1 Kazanan (`87.7` · `Armored` · `6` slot):** **Gaia Typhoon / Snowman Graze Hibrit**
  - **Silahlar:** `Snowman Cannon` (`Rocket III`)
  - **Zırh:** `Beetle Armor`
  - **Eternity Aksesuarları (6):** `Betsy's Wings`, `Betsy's Heart`, `Sparkling Adoration`, `Wizard Enchantment`, `Spectre Enchantment`, `Dubious Circuitry`
  - **Masochist #1 (`70.0` · `Armored` · `7` slot):** **Gaia Typhoon / Snowman Graze Hibrit** — `Betsy's Wings`, `Betsy's Heart`, `Sparkling Adoration`, `Wizard Enchantment`, `Spectre Enchantment`, `Dubious Circuitry`, `Papyrus Scarab`

#### #22. Empress of Light *(HM — Late HM)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 70,000` / `Ex 98,000` / `Et 147,000` / `Maso 187,425` · Defans `Van 50` / `Et 50` · Boss DR `Van 0%` / `Et 0%`
- **Ağırlık Profili:** Burst `8` · Pierce `4` · Homing `9` · Mobility `10` · Def/DR `6` · Sustain `7` · Debuff `6`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Gaia Typhoon / Snowman Graze Hibrit** *(Multiclass)* | `89.2` (Menacing) | `89.3` (Warding) | **`85.4`** (Armored · `1677` DPS · `87.6s`) | **`69.8`** (Armored · `1830` DPS · `102.4s`) |
| #2 | **Beetle + Terra Blade Melee** *(Melee)* | `87.2` (Menacing) | `87.7` (Lucky/Menacing) | **`84.1`** (Warding/Menacing · `1658` DPS · `88.7s`) | **`69.4`** (Armored · `1692` DPS · `110.7s`) |
| #3 | **Tsunami / Snowman Cannon Ranger** *(Ranged)* | `89.1` (Warding) | `89.4` (Warding) | **`82.4`** (Armored · `1810` DPS · `81.2s`) | **`67.9`** (Armored · `1997` DPS · `93.9s`) |
| #4 | **Dark Harvest + Raven Summoner** *(Summon)* | `89.5` (Warding) | `88.8` (Warding) | **`77.2`** (Armored · `3286` DPS · `44.7s`) | **`69.5`** (Armored · `3908` DPS · `48.0s`) |
| #5 | **Razorblade Typhoon / Razorpine Mage** *(Magic)* | `87.7` (Warding) | `81.6` (Warding) | **`72.9`** (Armored · `1512` DPS · `97.2s`) | **`64.3`** (Lucky/Menacing · `1971` DPS · `95.1s`) |

- **Eternity #1 Kazanan (`85.4` · `Armored` · `6` slot):** **Gaia Typhoon / Snowman Graze Hibrit**
  - **Silahlar:** `Razorblade Typhoon`
  - **Zırh:** `Gaia Armor`
  - **Eternity Aksesuarları (6):** `Betsy's Wings`, `Betsy's Heart`, `Sparkling Adoration`, `Wizard Enchantment`, `Spectre Enchantment`, `Dubious Circuitry`
  - **Masochist #1 (`69.8` · `Armored` · `7` slot):** **Gaia Typhoon / Snowman Graze Hibrit** — `Betsy's Wings`, `Betsy's Heart`, `Sparkling Adoration`, `Wizard Enchantment`, `Spectre Enchantment`, `Dubious Circuitry`, `Papyrus Scarab`

#### #23. Lunatic Cultist *(HM — Pre-Pillars)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 32,000` / `Ex 48,000` / `Et 79,999` / `Maso 101,999` · Defans `Van 42` / `Et 42` · Boss DR `Van 0%` / `Et 0%`
- **Ağırlık Profili:** Burst `8` · Pierce `5` · Homing `9` · Mobility `9` · Def/DR `7` · Sustain `7` · Debuff `6`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Gaia Terraprisma + Tsunami Multiclass** *(Multiclass)* | `92.0` (Warding) | `92.5` (Warding) | **`92.4`** (Warding · `2393` DPS · `33.4s`) | **`91.9`** (Warding · `2594` DPS · `39.3s`) |
| #2 | **Kaleidoscope + Terraprisma Summoner** *(Summon)* | `91.5` (Warding) | `90.6` (Warding) | **`92.2`** (Warding · `11632` DPS · `6.9s`) | **`90.8`** (Warding · `13663` DPS · `7.5s`) |
| #3 | **Tsunami + Shroomite Ranger** *(Ranged)* | `91.4` (Warding) | `90.4` (Warding) | **`91.0`** (Warding · `2293` DPS · `34.9s`) | **`90.2`** (Warding · `2482` DPS · `41.1s`) |
| #4 | **Razorblade Typhoon + Spectre Mage** *(Magic)* | `90.8` (Warding) | `89.4` (Warding) | **`89.7`** (Warding · `1893` DPS · `42.3s`) | **`88.7`** (Warding · `2054` DPS · `49.7s`) |
| #5 | **Beetle + Terra Blade Melee** *(Melee)* | `89.5` (Warding) | `89.9` (Warding/Menacing) | **`89.6`** (Menacing · `2085` DPS · `38.4s`) | **`89.0`** (Warding · `1979` DPS · `51.5s`) |

- **Eternity #1 Kazanan (`92.4` · `Warding` · `6` slot):** **Gaia Terraprisma + Tsunami Multiclass**
  - **Silahlar:** `Tsunami` (`Holy Arrows`)
  - **Zırh:** `Gaia Armor`
  - **Eternity Aksesuarları (6):** `Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Wizard Enchantment`, `Spectre Enchantment`, `Dubious Circuitry`
  - **Masochist #1 (`91.9` · `Warding` · `7` slot):** **Gaia Terraprisma + Tsunami Multiclass** — `Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Wizard Enchantment`, `Spectre Enchantment`, `Dubious Circuitry`, `Papyrus Scarab`

#### #24. Moon Lord *(HM — HM Final (Post-Cultist))*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 145,000` / `Ex 217,500` / `Et 367,500` / `Maso 468,558` · Defans `Van 50` / `Et 50` · Boss DR `Van 0%` / `Et 0%`
- **Ağırlık Profili:** Burst `9` · Pierce `6` · Homing `8` · Mobility `9` · Def/DR `8` · Sustain `8` · Debuff `7`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Gaia 4-Class Pillar Rotation (Nullification-Proof)** *(Multiclass)* | `89.9` (Warding) | `90.4` (Warding) | **`87.8`** (Armored · `4999` DPS · `73.5s`) | **`79.6`** (Armored · `6150` DPS · `76.2s`) |
| #2 | **Spooky + Kaleidoscope + Terraprisma Summoner** *(Summon)* | `90.3` (Warding) | `87.8` (Warding) | **`73.7`** (Armored · `5326` DPS · `69.0s`) | **`69.3`** (Armored · `6249` DPS · `75.0s`) |
| #3 | **Beetle + Solar Eruption (2.0 +25%) Melee** *(Melee)* | `86.9` (Warding) | `85.6` (Menacing) | **`59.8`** (Lucky · `1283` DPS · `286.5s`) | **`56.4`** (Lucky · `1433` DPS · `326.9s`) |
| #4 | **Shroomite + Vortex Beater Ranger** *(Ranged)* | `87.9` (Warding) | `76.1` (Warding) | **`57.3`** (Armored · `1267` DPS · `290.1s`) | **`53.5`** (Lucky · `1616` DPS · `290.0s`) |
| #5 | **Spectre + Razorblade Typhoon Mage** *(Magic)* | `87.1` (Menacing) | `83.9` (Warding) | **`54.1`** (Armored · `778` DPS · `472.6s`) | **`50.0`** (Armored · `840` DPS · `557.9s`) |

- **Eternity #1 Kazanan (`87.8` · `Armored` · `7` slot):** **Gaia 4-Class Pillar Rotation (Nullification-Proof)**
  - **Silahlar:** `Solar Eruption` + `Vortex Beater` (`Chlorophyte Bullets`) + `Razorblade Typhoon` + `Kaleidoscope`
  - **Zırh:** `Gaia Armor`
  - **Eternity Aksesuarları (7):** `Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Galactic Globe`, `Wizard Enchantment`, `Spectre Enchantment`, `Tin Enchantment`
  - **Masochist #1 (`79.6` · `Armored` · `8` slot):** **Gaia 4-Class Pillar Rotation (Nullification-Proof)** — `Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Galactic Globe`, `Spectre Enchantment`, `Tin Enchantment`, `Papyrus Scarab`, `Wizard Enchantment`

### Bölüm C — Post-Moon Lord / Endgame (11 Boss)

#### #25. Champion of Timber *(Post-ML — Champion #1)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 400,000` / `Ex 800,000` / `Et 800,000` / `Maso 1,200,000` · Defans `Van 50` / `Et 50` · Boss DR `Van 0%` / `Et 0%`
- **Ağırlık Profili:** Burst `8` · Pierce `7` · Homing `8` · Mobility `9` · Def/DR `8` · Sustain `8` · Debuff `7`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Solar Zenith + Terraprisma Multiclass** *(Multiclass)* | `92.5` (Warding) | `90.5` (Lucky/Menacing) | **`90.4`** (Menacing · `7972` DPS · `100.3s`) | **`84.5`** (Lucky · `8784` DPS · `136.6s`) |
| #2 | **Stardust + Kaleidoscope + Terraprisma Summoner** *(Summon)* | `90.4` (Warding) | `70.8` (Warding) | **`90.0`** (Armored · `9905` DPS · `80.8s`) | **`78.3`** (Armored · `11789` DPS · `101.8s`) |
| #3 | **Solar + Solar Eruption (2.0 Meta) Melee** *(Melee)* | `87.2` (Menacing) | `77.2` (Warding/Menacing) | **`87.1`** (Lucky/Menacing · `6724` DPS · `119.0s`) | **`81.2`** (Lucky · `7394` DPS · `162.3s`) |
| #4 | **Nebula + Lunar Flare (2.0 Unnerfed) Mage** *(Magic)* | `85.6` (Lucky/Menacing) | `56.9` (Lucky/Menacing) | **`80.9`** (Lucky/Menacing · `4902` DPS · `163.2s`) | **`75.0`** (Armored · `4554` DPS · `263.5s`) |
| #5 | **Vortex + S.D.M.G. Ranger** *(Ranged)* | `83.1` (Warding) | `55.2` (Lucky/Menacing) | **`80.2`** (Lucky/Menacing · `4428` DPS · `180.7s`) | **`59.4`** (Armored · `4123` DPS · `291.1s`) |

- **Eternity #1 Kazanan (`90.4` · `Menacing` · `7` slot):** **Solar Zenith + Terraprisma Multiclass**
  - **Silahlar:** `Zenith`
  - **Zırh:** `Solar Flare Armor`
  - **Eternity Aksesuarları (7):** `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Spectre Enchantment`, `Beetle Enchantment`, `Tin Enchantment`
  - **Masochist #1 (`84.5` · `Lucky` · `8` slot):** **Solar Zenith + Terraprisma Multiclass** — `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Beetle Enchantment`, `Tin Enchantment`, `Papyrus Scarab`, `Spectre Enchantment`

#### #26. Champion of Terra *(Post-ML — Champion #2)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 170,000` / `Ex 340,000` / `Et 340,000` / `Maso 510,000` · Defans `Van 80` / `Et 80` · Boss DR `Van 0%` / `Et 0%`
- **Ağırlık Profili:** Burst `8` · Pierce `9` · Homing `8` · Mobility `9` · Def/DR `8` · Sustain `8` · Debuff `7`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Solar Zenith + Terraprisma Multiclass** *(Multiclass)* | `91.1` (Warding) | `89.7` (Warding) | **`90.8`** (Armored · `7020` DPS · `48.4s`) | **`88.2`** (Armored · `7582` DPS · `67.3s`) |
| #2 | **Stardust + Kaleidoscope + Terraprisma Summoner** *(Summon)* | `89.4` (Warding) | `73.3` (Warding) | **`89.4`** (Armored · `9736` DPS · `34.9s`) | **`80.3`** (Armored · `11595` DPS · `44.0s`) |
| #3 | **Solar + Solar Eruption (2.0 Meta) Melee** *(Melee)* | `87.2` (Menacing) | `80.2` (Warding) | **`88.7`** (Armored · `5760` DPS · `59.0s`) | **`86.2`** (Armored · `6243` DPS · `81.7s`) |
| #4 | **Vortex + S.D.M.G. Ranger** *(Ranged)* | `84.6` (Warding) | `62.7` (Lucky/Menacing) | **`86.2`** (Armored · `3730` DPS · `91.1s`) | **`65.4`** (Armored · `4040` DPS · `126.2s`) |
| #5 | **Nebula + Lunar Flare (2.0 Unnerfed) Mage** *(Magic)* | `86.4` (Menacing) | `64.5` (Menacing) | **`85.9`** (Armored · `4126` DPS · `82.4s`) | **`77.8`** (Armored · `4465` DPS · `114.2s`) |

- **Eternity #1 Kazanan (`90.8` · `Armored` · `7` slot):** **Solar Zenith + Terraprisma Multiclass**
  - **Silahlar:** `Zenith`
  - **Zırh:** `Solar Flare Armor`
  - **Eternity Aksesuarları (7):** `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Timber`, `Beetle Enchantment`, `Tin Enchantment`
  - **Masochist #1 (`88.2` · `Armored` · `8` slot):** **Solar Zenith + Terraprisma Multiclass** — `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Beetle Enchantment`, `Tin Enchantment`, `Papyrus Scarab`, `Force of Timber`

#### #27. Champion of Earth *(Post-ML — Champion #3)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 380,000` / `Ex 760,000` / `Et 760,000` / `Maso 1,140,000` · Defans `Van 80` / `Et 80` · Boss DR `Van 0%` / `Et 0%`
- **Ağırlık Profili:** Burst `8` · Pierce `8` · Homing `8` · Mobility `9` · Def/DR `8` · Sustain `8` · Debuff `7`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Solar + Star Wrath (2.0 Meta) Melee** *(Melee)* | `87.4` (Menacing) | `80.0` (Warding) | **`87.9`** (Armored · `8833` DPS · `86.0s`) | **`84.1`** (Armored · `9484` DPS · `120.2s`) |
| #2 | **Stardust + Kaleidoscope + Terraprisma Summoner** *(Summon)* | `88.3` (Warding) | `66.8` (Warding) | **`87.7`** (Armored · `10579` DPS · `71.8s`) | **`72.0`** (Armored · `12529` DPS · `91.0s`) |
| #3 | **Solar Zenith + Terraprisma Multiclass** *(Multiclass)* | `90.5` (Warding) | `87.5` (Warding) | **`85.6`** (Lucky/Menacing · `6349` DPS · `119.7s`) | **`78.9`** (Armored · `5938` DPS · `192.0s`) |
| #4 | **Vortex + S.D.M.G. Ranger** *(Ranged)* | `83.0` (Warding) | `55.4` (Menacing) | **`79.0`** (Armored · `4294` DPS · `177.0s`) | **`56.3`** (Armored · `4615` DPS · `247.0s`) |
| #5 | **Nebula + Lunar Flare (2.0 Unnerfed) Mage** *(Magic)* | `82.7` (Menacing) | `52.9` (Menacing) | **`76.7`** (Lucky · `4092` DPS · `185.7s`) | **`62.2`** (Armored · `3818` DPS · `298.6s`) |

- **Eternity #1 Kazanan (`87.9` · `Armored` · `7` slot):** **Solar + Star Wrath (2.0 Meta) Melee**
  - **Silahlar:** `Star Wrath`
  - **Zırh:** `Solar Flare Armor`
  - **Eternity Aksesuarları (7):** `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Terra Force`, `Force of Timber`, `Tin Enchantment`
  - **Masochist #1 (`84.1` · `Armored` · `8` slot):** **Solar + Star Wrath (2.0 Meta) Melee** — `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Timber`, `Tin Enchantment`, `Papyrus Scarab`, `Terra Force`

#### #28. Champion of Nature *(Post-ML — Champion #4)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 900,000` / `Ex 1,800,000` / `Et 1,800,000` / `Maso 2,700,000` · Defans `Van 70` / `Et 70` · Boss DR `Van 35%` / `Et 35%`
- **Ağırlık Profili:** Burst `8` · Pierce `9` · Homing `8` · Mobility `9` · Def/DR `8` · Sustain `8` · Debuff `8`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Stardust + Kaleidoscope + Terraprisma Summoner** *(Summon)* | `85.3` (Menacing) | `75.3` (Warding) | **`80.1`** (Menacing · `7917` DPS · `227.3s`) | **`75.4`** (Menacing · `9439` DPS · `286.0s`) |
| #2 | **Solar Zenith + Terraprisma Multiclass** *(Multiclass)* | `89.7` (Menacing) | `87.9` (Menacing) | **`77.4`** (Lucky/Menacing · `6095` DPS · `295.3s`) | **`72.3`** (Lucky/Menacing · `6628` DPS · `407.4s`) |
| #3 | **Solar + Solar Eruption (2.0 Meta) Melee** *(Melee)* | `71.2` (Menacing) | `64.3` (Menacing) | **`74.0`** (Lucky/Menacing · `5084` DPS · `354.0s`) | **`68.6`** (Lucky/Menacing · `5543` DPS · `487.1s`) |
| #4 | **Nebula + Lunar Flare (2.0 Unnerfed) Mage** *(Magic)* | `73.3` (Menacing) | `66.7` (Menacing) | **`72.7`** (Lucky · `4809` DPS · `374.3s`) | **`65.9`** (Lucky/Menacing · `5224` DPS · `516.9s`) |
| #5 | **Vortex + S.D.M.G. Ranger** *(Ranged)* | `70.2` (Menacing) | `62.5` (Menacing) | **`69.0`** (Lucky/Menacing · `3809` DPS · `472.6s`) | **`62.0`** (Lucky/Menacing · `4148` DPS · `650.9s`) |

- **Eternity #1 Kazanan (`80.1` · `Menacing` · `7` slot):** **Stardust + Kaleidoscope + Terraprisma Summoner**
  - **Silahlar:** `Kaleidoscope`
  - **Zırh:** `Stardust Armor`
  - **Eternity Aksesuarları (7):** `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Earth`, `Terra Force`, `Force of Timber`
  - **Masochist #1 (`75.4` · `Menacing` · `8` slot):** **Stardust + Kaleidoscope + Terraprisma Summoner** — `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Terra Force`, `Force of Timber`, `Papyrus Scarab`, `Force of Earth`

#### #29. Champion of Life *(Post-ML — Champion #5)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 55,000` / `Ex 110,000` / `Et 110,000` / `Maso 220,000` · Defans `Van 0` / `Et 0` · Boss DR `Van 90%` / `Et 90%`
- **Ağırlık Profili:** Burst `9` · Pierce `5` · Homing `8` · Mobility `9` · Def/DR `8` · Sustain `9` · Debuff `7`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Solar Zenith + Terraprisma Multiclass** *(Multiclass)* | `89.0` (Menacing) | `88.1` (Menacing) | **`90.4`** (Armored · `1655` DPS · `66.5s`) | **`86.0`** (Lucky/Menacing · `2016` DPS · `109.1s`) |
| #2 | **Stardust + Kaleidoscope + Terraprisma Summoner** *(Summon)* | `81.4` (Warding) | `68.0` (Warding) | **`90.2`** (Armored · `3323` DPS · `33.1s`) | **`87.4`** (Armored · `3895` DPS · `56.5s`) |
| #3 | **Solar + Star Wrath (2.0 Meta) Melee** *(Melee)* | `85.8` (Menacing) | `82.3` (Lucky) | **`90.1`** (Armored · `2784` DPS · `39.5s`) | **`87.4`** (Armored · `2960` DPS · `74.3s`) |
| #4 | **Vortex + S.D.M.G. Ranger** *(Ranged)* | `66.3` (Warding) | `54.8` (Lucky) | **`88.2`** (Armored · `1623` DPS · `67.8s`) | **`83.0`** (Armored · `1722` DPS · `127.8s`) |
| #5 | **Nebula + Lunar Flare (2.0 Unnerfed) Mage** *(Magic)* | `77.2` (Warding) | `55.0` (Warding) | **`87.2`** (Armored · `1514` DPS · `72.6s`) | **`82.2`** (Lucky/Menacing · `1855` DPS · `118.6s`) |

- **Eternity #1 Kazanan (`90.4` · `Armored` · `7` slot):** **Solar Zenith + Terraprisma Multiclass**
  - **Silahlar:** `Zenith`
  - **Zırh:** `Solar Flare Armor`
  - **Eternity Aksesuarları (7):** `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Nature`, `Force of Earth`, `Terra Force`
  - **Masochist #1 (`87.4` · `Armored` · `8` slot):** **Solar + Star Wrath (2.0 Meta) Melee** — `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Earth`, `Terra Force`, `Papyrus Scarab`, `Force of Nature`

#### #30. Champion of Death *(Post-ML — Champion #6)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 330,000` / `Ex 660,000` / `Et 660,000` / `Maso 990,000` · Defans `Van 60` / `Et 60` · Boss DR `Van 0%` / `Et 0%`
- **Ağırlık Profili:** Burst `8` · Pierce `8` · Homing `9` · Mobility `9` · Def/DR `8` · Sustain `8` · Debuff `8`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Stardust + Kaleidoscope + Terraprisma Summoner** *(Summon)* | `89.6` (Menacing) | `80.9` (Warding) | **`91.2`** (Armored · `11690` DPS · `56.5s`) | **`89.7`** (Armored · `13771` DPS · `71.9s`) |
| #2 | **Vortex + Dragon's Breath Ranger** *(Ranged)* | `87.5` (Menacing) | `74.7` (Warding) | **`89.9`** (Lucky · `9146` DPS · `72.2s`) | **`87.3`** (Lucky · `9981` DPS · `99.2s`) |
| #3 | **Solar Zenith + Terraprisma Multiclass** *(Multiclass)* | `91.0` (Menacing) | `89.3` (Menacing) | **`89.3`** (Lucky · `6288` DPS · `105.0s`) | **`84.3`** (Lucky · `6848` DPS · `144.6s`) |
| #4 | **Nebula + Lunar Flare (2.0 Unnerfed) Mage** *(Magic)* | `83.4` (Menacing) | `74.5` (Warding) | **`85.2`** (Lucky · `5404` DPS · `122.1s`) | **`79.4`** (Lucky · `5896` DPS · `167.9s`) |
| #5 | **Solar + Solar Eruption (2.0 Meta) Melee** *(Melee)* | `83.5` (Lucky/Menacing) | `76.9` (Lucky) | **`84.6`** (Lucky · `4992` DPS · `132.2s`) | **`80.2`** (Lucky · `5452` DPS · `181.6s`) |

- **Eternity #1 Kazanan (`91.2` · `Armored` · `7` slot):** **Stardust + Kaleidoscope + Terraprisma Summoner**
  - **Silahlar:** `Kaleidoscope`
  - **Zırh:** `Stardust Armor`
  - **Eternity Aksesuarları (7):** `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Life`, `Force of Nature`, `Force of Earth`
  - **Masochist #1 (`89.7` · `Armored` · `8` slot):** **Stardust + Kaleidoscope + Terraprisma Summoner** — `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Nature`, `Force of Earth`, `Papyrus Scarab`, `Force of Life`

#### #31. Champion of Spirit *(Post-ML — Champion #7)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 630,000` / `Ex 1,260,000` / `Et 1,260,000` / `Maso 1,890,000` · Defans `Van 60` / `Et 60` · Boss DR `Van 20%` / `Et 20%`
- **Ağırlık Profili:** Burst `8` · Pierce `7` · Homing `8` · Mobility `9` · Def/DR `8` · Sustain `8` · Debuff `8`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Stardust + Kaleidoscope + Terraprisma Summoner** *(Summon)* | `83.9` (Warding) | `69.3` (Warding) | **`88.8`** (Armored · `12928` DPS · `97.5s`) | **`85.1`** (Armored · `14856` DPS · `127.2s`) |
| #2 | **Solar Zenith + Terraprisma Multiclass** *(Multiclass)* | `88.6` (Lucky) | `86.7` (Lucky) | **`80.6`** (Lucky · `6045` DPS · `208.5s`) | **`75.3`** (Lucky · `6525` DPS · `289.7s`) |
| #3 | **Vortex + Dragon's Breath Ranger** *(Ranged)* | `74.5` (Warding) | `56.4` (Lucky) | **`78.9`** (Lucky · `6002` DPS · `209.9s`) | **`72.4`** (Armored · `5479` DPS · `345.0s`) |
| #4 | **Solar + Solar Eruption (2.0 Meta) Melee** *(Melee)* | `74.4` (Menacing) | `66.4` (Lucky) | **`76.9`** (Lucky · `4827` DPS · `261.0s`) | **`71.5`** (Lucky · `5222` DPS · `361.9s`) |
| #5 | **Nebula + Lunar Flare (2.0 Unnerfed) Mage** *(Magic)* | `74.3` (Lucky) | `51.3` (Warding) | **`72.9`** (Lucky · `3990` DPS · `315.8s`) | **`66.7`** (Lucky · `4311` DPS · `438.4s`) |

- **Eternity #1 Kazanan (`88.8` · `Armored` · `7` slot):** **Stardust + Kaleidoscope + Terraprisma Summoner**
  - **Silahlar:** `Kaleidoscope`
  - **Zırh:** `Stardust Armor`
  - **Eternity Aksesuarları (7):** `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Death`, `Force of Life`, `Force of Nature`
  - **Masochist #1 (`85.1` · `Armored` · `8` slot):** **Stardust + Kaleidoscope + Terraprisma Summoner** — `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Life`, `Force of Nature`, `Papyrus Scarab`, `Force of Death`

#### #32. Champion of Will *(Post-ML — Champion #8)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 420,000` / `Ex 840,000` / `Et 840,000` / `Maso 1,260,000` · Defans `Van 80` / `Et 80` · Boss DR `Van 0%` / `Et 0%`
- **Ağırlık Profili:** Burst `8` · Pierce `6` · Homing `9` · Mobility `10` · Def/DR `8` · Sustain `9` · Debuff `7`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Stardust + Kaleidoscope + Terraprisma Summoner** *(Summon)* | `91.2` (Warding) | `75.9` (Warding) | **`93.1`** (Armored · `14926` DPS · `56.3s`) | **`91.3`** (Armored · `17222` DPS · `73.2s`) |
| #2 | **Solar + Star Wrath (2.0 Meta) Melee** *(Melee)* | `89.2` (Menacing) | `85.9` (Warding) | **`90.9`** (Lucky · `10674` DPS · `78.7s`) | **`89.4`** (Lucky · `11608` DPS · `108.6s`) |
| #3 | **Vortex + Dragon's Breath Ranger** *(Ranged)* | `89.1` (Menacing) | `66.4` (Lucky) | **`90.8`** (Lucky · `8360` DPS · `100.5s`) | **`85.3`** (Lucky · `9089` DPS · `138.6s`) |
| #4 | **Solar Zenith + Terraprisma Multiclass** *(Multiclass)* | `92.6` (Menacing) | `90.3` (Lucky) | **`89.5`** (Lucky · `6740` DPS · `124.6s`) | **`84.5`** (Lucky · `7310` DPS · `172.4s`) |
| #5 | **Nebula + Lunar Flare (2.0 Unnerfed) Mage** *(Magic)* | `82.4` (Lucky/Menacing) | `56.0` (Lucky) | **`81.5`** (Lucky · `4296` DPS · `195.5s`) | **`75.9`** (Lucky · `4669` DPS · `269.8s`) |

- **Eternity #1 Kazanan (`93.1` · `Armored` · `7` slot):** **Stardust + Kaleidoscope + Terraprisma Summoner**
  - **Silahlar:** `Kaleidoscope`
  - **Zırh:** `Stardust Armor`
  - **Eternity Aksesuarları (7):** `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Spirit`, `Force of Death`, `Force of Life`
  - **Masochist #1 (`91.3` · `Armored` · `8` slot):** **Stardust + Kaleidoscope + Terraprisma Summoner** — `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Death`, `Force of Life`, `Papyrus Scarab`, `Force of Spirit`

#### #33. Eridanus, Champion of Cosmos *(Post-ML — Post-ML #9)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 600,000` / `Ex 1,200,000` / `Et 1,200,000` / `Maso 1,800,000` · Defans `Van 70` / `Et 70` · Boss DR `Van 10%` / `Et 10%`
- **Ağırlık Profili:** Burst `9` · Pierce `6` · Homing `9` · Mobility `10` · Def/DR `8` · Sustain `9` · Debuff `8`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Stardust + Kaleidoscope + Terraprisma Summoner** *(Summon)* | `88.3` (Warding) | `67.5` (Warding) | **`91.0`** (Armored · `13710` DPS · `87.5s`) | **`86.2`** (Armored · `15803` DPS · `113.9s`) |
| #2 | **Solar + Star Wrath (2.0 Meta) Melee** *(Melee)* | `87.7` (Menacing) | `65.4` (Lucky) | **`89.3`** (Lucky · `9736` DPS · `123.3s`) | **`83.1`** (Lucky · `10579` DPS · `170.2s`) |
| #3 | **Vortex + Dragon's Breath Ranger** *(Ranged)* | `81.7` (Warding) | `58.2` (Lucky) | **`85.4`** (Lucky · `7671` DPS · `156.4s`) | **`74.3`** (Armored · `6956` DPS · `258.8s`) |
| #4 | **Solar Zenith + Terraprisma Multiclass** *(Multiclass)* | `91.2` (Menacing) | `77.4` (Warding) | **`84.4`** (Lucky · `6144` DPS · `195.3s`) | **`78.3`** (Lucky · `6658` DPS · `270.4s`) |
| #5 | **Nebula + Lunar Flare (2.0 Unnerfed) Mage** *(Magic)* | `77.8` (Menacing) | `49.7` (Lucky) | **`75.8`** (Lucky · `3955` DPS · `303.4s`) | **`67.8`** (Armored · `3590` DPS · `501.3s`) |

- **Eternity #1 Kazanan (`91.0` · `Armored` · `7` slot):** **Stardust + Kaleidoscope + Terraprisma Summoner**
  - **Silahlar:** `Kaleidoscope`
  - **Zırh:** `Stardust Armor`
  - **Eternity Aksesuarları (7):** `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Spirit`, `Force of Death`, `Force of Life`
  - **Masochist #1 (`86.2` · `Armored` · `8` slot):** **Stardust + Kaleidoscope + Terraprisma Summoner** — `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Death`, `Force of Life`, `Papyrus Scarab`, `Force of Spirit`

#### #34. Abominationn *(Post-ML — Post-ML #10)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 750,000` / `Ex 3,000,000` / `Et 3,000,000` / `Maso 5,400,000` · Defans `Van 80` / `Et 80` · Boss DR `Van 0%` / `Et 0%`
- **Ağırlık Profili:** Burst `9` · Pierce `6` · Homing `9` · Mobility `10` · Def/DR `8` · Sustain `9` · Debuff `9`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Stardust + Kaleidoscope + Terraprisma Summoner** *(Summon)* | `69.6` (Menacing) | `65.4` (Menacing) | **`89.0`** (Menacing · `19872` DPS · `151.0s`) | **`80.1`** (Armored · `20529` DPS · `263.0s`) |
| #2 | **Eridanus 4-Class Rotation + Force of Cosmos + Graze** *(Multiclass)* | `72.7` (Warding) | `78.3` (Warding) | **`87.6`** (Menacing · `16743` DPS · `179.2s`) | **`79.9`** (Menacing · `19456` DPS · `277.6s`) |
| #3 | **Vortex + Dragon's Breath + Cosmos Ranger** *(Ranged)* | `64.8` (Menacing) | `55.3` (Lucky) | **`81.6`** (Lucky · `11384` DPS · `263.5s`) | **`70.4`** (Armored · `10396` DPS · `519.4s`) |
| #4 | **Solar + Solar Eruption (2.0) + Cosmos Melee** *(Melee)* | `64.4` (Warding) | `60.9` (Lucky) | **`75.2`** (Lucky · `7022` DPS · `427.3s`) | **`64.1`** (Lucky · `7631` DPS · `707.7s`) |
| #5 | **Nebula + Lunar Flare + Cosmos Mage** *(Magic)* | `57.5` (Lucky/Menacing) | `49.1` (Warding) | **`70.1`** (Lucky · `5827` DPS · `514.9s`) | **`58.8`** (Lucky · `6328` DPS · `853.4s`) |

- **Eternity #1 Kazanan (`89.0` · `Menacing` · `7` slot):** **Stardust + Kaleidoscope + Terraprisma Summoner**
  - **Silahlar:** `Kaleidoscope`
  - **Zırh:** `Stardust Armor`
  - **Eternity Aksesuarları (7):** `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Spirit`, `Sparkling Adoration`, `Force of Cosmos`
  - **Masochist #1 (`80.1` · `Armored` · `8` slot):** **Stardust + Kaleidoscope + Terraprisma Summoner** — `Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Spirit`, `Sparkling Adoration`, `Papyrus Scarab`, `Force of Cosmos`

#### #35. Mutant *(Post-ML — FINAL BOSS)*
- **Doğrulanmış 2.0 Statlar:** HP `Cl 5,100,000` / `Ex 9,700,000` / `Et 9,700,000` / `Maso 14,550,000` · Defans `Van 255` / `Et 255` · Boss DR `Van 0%` / `Et 0%`
- **Ağırlık Profili:** Burst `10` · Pierce `6` · Homing `10` · Mobility `10` · Def/DR `7` · Sustain `9` · Debuff `10`

| Sıra (Et) | Build (Sınıf) | Classic | Expert | Eternity (Reforge · DPS · TTK) | Masochist (Reforge · DPS · TTK) |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **#1**  | **Styx Graze + Abominable Wand + Mega Souls** *(Multiclass)* | `92.6` (Menacing) | `89.1` (Menacing) | **`92.2`** (Armored · `62570` DPS · `155.0s`) | **`87.4`** (Armored · `65382` DPS · `222.5s`) |
| #2 | **Stardust + Kaleidoscope + Unleashed Ocean Summoner** *(Summon)* | `91.7` (Menacing) | `90.0` (Warding) | **`91.7`** (Armored · `85578` DPS · `113.3s`) | **`76.4`** (Armored · `97881` DPS · `148.6s`) |
| #3 | **Nebula + Styx Gazer + Mega Souls Mage** *(Magic)* | `90.9` (Menacing) | `86.3` (Lucky/Menacing) | **`90.4`** (Armored · `55107` DPS · `176.0s`) | **`74.1`** (Armored · `57930` DPS · `251.2s`) |
| #4 | **Solar + The Blender + Mega Souls Melee** *(Melee)* | `91.4` (Menacing) | `85.0` (Menacing) | **`90.0`** (Menacing · `51472` DPS · `188.5s`) | **`82.8`** (Armored · `48934` DPS · `297.3s`) |
| #5 | **Vortex + Gemini Glaives + Mega Souls Ranger** *(Ranged)* | `87.6` (Warding) | `81.7` (Menacing) | **`86.4`** (Armored · `41368` DPS · `234.5s`) | **`63.5`** (Armored · `43655` DPS · `333.3s`) |

- **Eternity #1 Kazanan (`92.2` · `Armored` · `7` slot):** **Styx Graze + Abominable Wand + Mega Souls**
  - **Silahlar:** `Styx Gazer` + `Gemini Glaives` + `The Blender`
  - **Zırh:** `Styx Armor`
  - **Eternity Aksesuarları (7):** `Soul of Dimensions`, `Soul of Terraria`, `Soul of the Master`, `Abominable Wand`, `Sparkling Adoration`, `Soaring Insignia`, `Soul of the Universe`
  - **Masochist #1 (`87.4` · `Armored` · `8` slot):** **Styx Graze + Abominable Wand + Mega Souls** — `Soul of Dimensions`, `Soul of Terraria`, `Soul of the Master`, `Abominable Wand`, `Sparkling Adoration`, `Soaring Insignia`, `Papyrus Scarab`, `Soul of the Universe`

