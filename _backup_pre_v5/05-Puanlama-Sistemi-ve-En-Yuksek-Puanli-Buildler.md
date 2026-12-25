# Fargo's Souls Mod 2.0 (*Returnal*) — v4.8 Puanlama Sistemi ve Her Boss İçin En Yüksek Puanlı OP Build'ler

> **Kapsam:** Saf **Terraria 1.4.4+ & Fargo's Souls Mod 2.0 (*Returnal*) + Fargo's Mutant Mod** (Calamity YOK).
> **Üretim:** Tablolar [score_builds.py](./data/score_builds.py) v4.8 çıktısıdır (35 boss × 5 sınıf × 4 zorluk = 700 hesap) ve `python data/export_docs.py` ile yazılır.
> **Değişiklikler ve kaynaklar:** [v4-degisiklikler.md](./data/v4-degisiklikler.md)
>
> **Puan nasıl okunur:** Hasar, hız, savunma ve can oyunun ve modun kodundan gelir. Silahın bir atışta bossa **kaç kez isabet ettiği**, delme/güdüm katkısı ve minyon vuruş aralığı **TAHMİN**dir. Puan karşılaştırma içindir, ölçüm değildir. **`≈`** işareti, bu isabet tahmini %25 şaşsa başka bir sınıfın öne geçebileceğini söyler: o bosslarda kolaylık notu yüksek olanı seç.

---

## 1. v4.8 Gerçek-Stat Fizik Motoru ve Metodoloji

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

- **Gerçek Silah Statlarından Dinamik DPS (`WEAPON_DB`):** Her silahın taban hasarı ve hızı (oyun kodu), vuruş sayısı ve homing/pierce katkısı (TAHMİN) ve 2.0 Eternity çarpanı (`Zenith` Pre-Abom `0.30x` / Post-Abom `0.50x`, `Star Cannon` `0.60x`, `Daedalus Stormbow` `0.70x` hız, `Phantasm`/`Nebula` `0.80x`, `Stardust Dragon` `0.67x`, `Last Prism` `0.75x`, `Razorpine` `0.70x`, `Betsy's Curse` `-25 Def`, `Solar Eruption` `1.25x`; `Demon Scythe`, `Snowman Cannon`, `Super Star Shooter` nerfsiz!) boss defansı ve boss DR'sine karşı dinamik hesaplanır.
- **Kuşanılan Ekipmandan Dinamik Stat Toplama (`ARMOR_DB` & `ACCESSORY_DB`):** Savunma, DR, hasar/crit/hız bonusu, zırh delme, regen, mobilite, graze, dirilme ve i-frame değerlerinin tamamı kuşanılan zırh ve aksesuar listesinden dinamik toplanır.
- **5'li Otomatik Reforge Seçimi (`Warding`, `Armored`, `Menacing`, `Lucky`, `Violent`):** 2.0 Eternity/Masochist kurallarına göre (Pre-HM `Warding +2 Def`, HM+ `Warding +4 Def`, **`Armored +3% DR`**, `Violent +2%` evrensel Attack Speed, `Menacing +4% Dmg`, `Lucky +4% Crit`) her boss ve zorluk için gerçek TTK ve hayatta kalma dengesini maksimize eden reforge otomatik seçilir.
- **2.0 Endgame Presence Gerçeği:** `Abominable Presence` yalnızca lifesteal'ı kapatır; `Mutant Presence` ise **Defans/DR'yi yarıya indirmez** (dodge/lifesteal kapalı, `0.5x` graze yarıçapı, `0.8x` heal). `Mutant Fang` ise isabet başına -10 Defense, -%30 DR ve saniyede 50 can kaybı verir.
- **İlerleme kapısı (`ITEM_MIN_BOSS`):** Tarifi ya da düşüşü o bosstan önce mümkün olmayan hiçbir eşya önerilmez.
- **Aday Sırasından Bağımsız Mutlak Puanlama:** 8 eksenli (7 boss ağırlığı + `Synergy`) mutlak 100 puanlık skor, rakip liste sırasından tamamen bağımsızdır (`Candidate-Order Invariant`).

### 1.3. Kolaylık Notu ve En Rahat Build

Güç puanı ne kadar rahat oynadığını söylemez. Bu yüzden her build'in **o bossa karşı** ayrı bir `Kolaylık` notu (1–5) vardır; güç puanını değiştirmez. Notu düşürenler: bossa göre yanlış mesafede durmak (en ağır kalem), silah değiştirmek, nişan almak, zırh yeteneğini yönetmek ve az vuruşta ölmek.

- **En rahat:** birinciden en fazla 5 puan geride olup kolaylığı en az 1 yüksek olan build. Yoksa birinciyi oyna.
- **Taktik** satırları: `[G]` modun kendi içindeki geliştirici ipucu, `[K]` boss kodu.
- Menzil sınıfları, boss tehlike dereceleri ve kesinti miktarları **TAHMİN**dir ([ease.py](./data/ease.py)); oyunda ölçülmedi.

---

## 2. Özet Liderlik Tablosu: 35 Boss × 4 Zorluk İçin #1 En Yüksek Puanlı Build'ler

<!-- MOTOR:leaders -->
| # | Boss | Aşama | Classic #1 | Expert #1 | Eternity #1 | Masochist #1 |
| :-: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Trojan Squirrel | Pre-HM (Pre-Boss #1) | ≈ Boomstick Ranger (`98.1` · `Warding`) | ≈ Snapthorn + Vampire Frog Summoner (`87.4` · `Warding`) | ≈ Snapthorn + Vampire Frog Summoner (`86.1` · `Warding`) | ≈ Snapthorn + Vampire Frog Summoner (`84.7` · `Warding`) |
| 2 | King Slime | Pre-HM (Pre-Boss #2) | Snapthorn + Vampire Frog Summoner (`86.6` · `Warding`) | ≈ Snapthorn + Vampire Frog Summoner (`84.9` · `Warding`) | Snapthorn + Vampire Frog Summoner (`84.5` · `Warding`) | ≈ Boomstick Ranger (`81.5` · `Warding`) |
| 3 | Eye of Cthulhu | Pre-HM (Early Pre-HM) | Demon Scythe Mage (`98.0` · `Warding/Menacing`) | Demon Scythe Mage (`97.5` · `Warding`) | ≈ Snapthorn + Vampire Frog Summoner (`83.8` · `Warding`) | Demon Scythe Mage (`82.0` · `Warding`) |
| 4 | Cursed Coffin | Pre-HM (Post-EoC) | ≈ Demon Scythe + Vampire Frog Hibrit (`85.6` · `Warding`) | ≈ Demon Scythe + Vampire Frog Hibrit (`84.7` · `Warding`) | ≈ Demon Scythe + Vampire Frog Hibrit (`84.6` · `Menacing`) | ≈ Demon Scythe + Vampire Frog Hibrit (`82.2` · `Warding`) |
| 5 | Eater of Worlds | Pre-HM (Evil Boss (Corruption)) | ≈ Demon Scythe + Vampire Frog Hibrit (`85.3` · `Warding`) | ≈ Demon Scythe + Vampire Frog Hibrit (`85.2` · `Warding`) | ≈ Demon Scythe + Vampire Frog Hibrit (`83.1` · `Menacing`) | ≈ Demon Scythe + Vampire Frog Hibrit (`75.5` · `Warding`) |
| 6 | Brain of Cthulhu | Pre-HM (Evil Boss (Crimson)) | ≈ Snapthorn + Vampire Frog Summoner (`86.7` · `Warding`) | ≈ Demon Scythe + Vampire Frog Hibrit (`87.0` · `Warding`) | ≈ Demon Scythe + Vampire Frog Hibrit (`84.4` · `Menacing`) | ≈ Demon Scythe + Vampire Frog Hibrit (`83.4` · `Warding`) |
| 7 | Queen Bee | Pre-HM (Mid Pre-HM) | ≈ Snapthorn + Imp Summoner (`88.6` · `Warding`) | ≈ Star Cannon Ranger (`88.8` · `Warding`) | ≈ Snapthorn + Imp Summoner (`87.3` · `Warding`) | ≈ Demon Scythe + Imp Hibrit (`87.2` · `Warding`) |
| 8 | Skeletron | Pre-HM (Late Pre-HM) | The Bee's Knees Ranger (`90.5` · `Warding`) | The Bee's Knees Ranger (`88.5` · `Warding`) | The Bee's Knees Ranger (`88.3` · `Menacing`) | ≈ The Bee's Knees Ranger (`86.9` · `Armored`) |
| 9 | Deerclops | Pre-HM (Late Pre-HM) | ≈ Night's Edge Melee (`97.7` · `Warding`) | ≈ The Bee's Knees Ranger (`89.4` · `Warding`) | ≈ The Bee's Knees Ranger (`88.4` · `Menacing`) | ≈ The Bee's Knees Ranger (`87.6` · `Warding`) |
| 10 | Deviantt (2.0) | Pre-HM (Pre-WoF Gatekeeper) | The Bee's Knees Ranger (`90.1` · `Warding`) | ≈ The Bee's Knees Ranger (`88.7` · `Warding`) | ≈ The Bee's Knees Ranger (`87.7` · `Menacing`) | ≈ The Bee's Knees Ranger (`87.1` · `Armored`) |
| 11 | Wall of Flesh | Pre-HM (Pre-HM Final) | ≈ Night's Edge Melee (`87.6` · `Warding`) | Night's Edge Melee (`88.0` · `Warding`) | Night's Edge Melee (`85.3` · `Armored`) | Night's Edge Melee (`80.6` · `Armored`) |
| 12 | Queen Slime | HM (Early HM) | Cool Whip + Sanguine Summoner (`88.7` · `Warding`) | ≈ Cool Whip + Sanguine Summoner (`89.7` · `Warding`) | Cool Whip + Sanguine Summoner (`91.1` · `Warding`) | Cool Whip + Sanguine Summoner (`90.8` · `Warding`) |
| 13 | Banished Baron | HM (Pre-Mech) | Cool Whip + Sanguine Summoner (`88.0` · `Warding`) | ≈ Cool Whip + Sanguine Summoner (`88.8` · `Menacing`) | Cool Whip + Sanguine Summoner (`90.1` · `Armored`) | Cool Whip + Sanguine Summoner (`88.4` · `Armored`) |
| 14 | The Destroyer | HM (Mech #1) | Daedalus Stormbow Ranger (`86.2` · `Menacing`) | Daedalus Stormbow Ranger (`86.9` · `Menacing`) | ≈ Daedalus Stormbow Ranger (`80.8` · `Menacing`) | ≈ Daedalus Stormbow Ranger (`77.9` · `Menacing`) |
| 15 | Skeletron Prime | HM (Mech #2) | ≈ Durendal + Sanguine Summoner (`88.7` · `Warding`) | ≈ Durendal + Sanguine Summoner (`90.1` · `Warding`) | Durendal + Sanguine Summoner (`89.6` · `Menacing`) | ≈ Durendal + Sanguine Summoner (`88.1` · `Armored`) |
| 16 | The Twins | HM (Mech #3) | ≈ Durendal + Sanguine Summoner (`87.2` · `Warding`) | ≈ Durendal + Sanguine Summoner (`88.6` · `Menacing`) | ≈ Refractor Blaster Mage (`89.7` · `Warding`) | ≈ Durendal + Sanguine Summoner (`89.2` · `Warding`) |
| 17 | Lifelight | HM (Post-3-Mech) | ≈ Refractor Blaster Mage (`86.5` · `Menacing`) | ≈ Refractor Blaster Mage (`84.1` · `Menacing`) | ≈ Durendal + Sanguine Summoner (`86.8` · `Warding/Menacing`) | ≈ Refractor Blaster Mage (`83.1` · `Menacing`) |
| 18 | Plantera | HM (Mid-HM Gate) | ≈ Durendal + Sanguine Summoner (`88.7` · `Warding`) | ≈ True Excalibur Melee (`89.2` · `Warding`) | ≈ Refractor Blaster Mage (`82.9` · `Warding`) | ≈ True Excalibur Melee (`77.0` · `Warding`) |
| 19 | Golem | HM (Post-Plantera) | ≈ Dark Harvest + Raven Summoner (`90.6` · `Warding`) | ≈ Dark Harvest + Raven Summoner (`89.1` · `Warding`) | ≈ Snowman Cannon Ranger (`89.9` · `Warding`) | ≈ Dark Harvest + Raven Summoner (`89.2` · `Warding`) |
| 20 | Betsy | HM (Post-Golem (OOA T3)) | ≈ Dark Harvest + Raven Summoner (`91.4` · `Warding`) | ≈ Dark Harvest + Raven Summoner (`91.1` · `Warding`) | ≈ Dark Harvest + Raven Summoner (`93.6` · `Warding`) | ≈ Dark Harvest + Raven Summoner (`92.9` · `Warding`) |
| 21 | Duke Fishron | HM (Late HM) | ≈ Dark Harvest + Raven Summoner (`91.2` · `Warding`) | ≈ Dark Harvest + Raven Summoner (`91.3` · `Warding`) | ≈ Dark Harvest + Raven Summoner (`86.5` · `Armored`) | ≈ Dark Harvest + Raven Summoner (`79.6` · `Armored`) |
| 22 | Empress of Light | HM (Late HM) | ≈ Dark Harvest + Raven Summoner (`91.1` · `Warding`) | ≈ Dark Harvest + Raven Summoner (`91.1` · `Warding`) | Dark Harvest + Raven Summoner (`90.1` · `Armored`) | Dark Harvest + Raven Summoner (`88.5` · `Armored`) |
| 23 | Lunatic Cultist | HM (Pre-Pillars) | Kaleidoscope + Terraprisma Summoner (`93.6` · `Warding`) | Kaleidoscope + Terraprisma Summoner (`92.9` · `Warding`) | Kaleidoscope + Terraprisma Summoner (`92.7` · `Armored`) | Kaleidoscope + Terraprisma Summoner (`92.2` · `Armored`) |
| 24 | Moon Lord | HM (HM Final (Post-Cultist)) | Kaleidoscope + Terraprisma Summoner (`92.2` · `Warding`) | Kaleidoscope + Terraprisma Summoner (`90.4` · `Warding`) | ≈ 4 Sınıf Rotasyonu (`86.1` · `Armored`) | ≈ 4 Sınıf Rotasyonu (`80.5` · `Armored`) |
| 25 | Champion of Timber | Post-ML (Champion #1) | Zenith + Terraprisma Hibrit (`97.3` · `Warding`) | Zenith + Terraprisma Hibrit (`96.6` · `Warding`) | ≈ Kaleidoscope + Terraprisma Summoner (`95.9` · `Armored`) | ≈ Zenith + Terraprisma Hibrit (`95.3` · `Armored`) |
| 26 | Champion of Terra | Post-ML (Champion #2) | Zenith + Terraprisma Hibrit (`97.1` · `Warding`) | Zenith + Terraprisma Hibrit (`96.9` · `Warding`) | ≈ Zenith + Terraprisma Hibrit (`96.5` · `Armored`) | ≈ Zenith + Terraprisma Hibrit (`96.0` · `Armored`) |
| 27 | Champion of Earth | Post-ML (Champion #3) | Zenith + Terraprisma Hibrit (`96.3` · `Warding`) | Zenith + Terraprisma Hibrit (`95.4` · `Menacing`) | Kaleidoscope + Terraprisma Summoner (`94.3` · `Armored`) | Kaleidoscope + Terraprisma Summoner (`93.4` · `Armored`) |
| 28 | Champion of Nature | Post-ML (Champion #4) | Zenith + Terraprisma Hibrit (`96.5` · `Menacing`) | Zenith + Terraprisma Hibrit (`95.5` · `Menacing`) | Kaleidoscope + Terraprisma Summoner (`94.5` · `Menacing`) | ≈ Kaleidoscope + Terraprisma Summoner (`93.6` · `Menacing`) |
| 29 | Champion of Life | Post-ML (Champion #5) | Zenith + Terraprisma Hibrit (`96.5` · `Warding`) | Zenith + Terraprisma Hibrit (`95.9` · `Menacing`) | Kaleidoscope + Terraprisma Summoner (`95.3` · `Armored`) | Kaleidoscope + Terraprisma Summoner (`94.5` · `Armored`) |
| 30 | Champion of Death | Post-ML (Champion #6) | Zenith + Terraprisma Hibrit (`96.7` · `Warding`) | Zenith + Terraprisma Hibrit (`96.2` · `Menacing`) | Kaleidoscope + Terraprisma Summoner (`95.5` · `Armored`) | Kaleidoscope + Terraprisma Summoner (`94.7` · `Armored`) |
| 31 | Champion of Spirit | Post-ML (Champion #7) | Zenith + Terraprisma Hibrit (`96.5` · `Warding`) | Zenith + Terraprisma Hibrit (`95.8` · `Menacing`) | Kaleidoscope + Terraprisma Summoner (`95.1` · `Armored`) | Kaleidoscope + Terraprisma Summoner (`94.2` · `Armored`) |
| 32 | Champion of Will | Post-ML (Champion #8) | Zenith + Terraprisma Hibrit (`96.7` · `Warding`) | Zenith + Terraprisma Hibrit (`96.1` · `Menacing`) | Kaleidoscope + Terraprisma Summoner (`95.5` · `Armored`) | ≈ Kaleidoscope + Terraprisma Summoner (`94.7` · `Armored`) |
| 33 | Eridanus, Champion of Cosmos | Post-ML (Post-ML #9) | Zenith + Terraprisma Hibrit (`96.1` · `Menacing`) | Zenith + Terraprisma Hibrit (`94.9` · `Menacing`) | Kaleidoscope + Terraprisma Summoner (`93.5` · `Menacing`) | ≈ Kaleidoscope + Terraprisma Summoner (`92.3` · `Armored`) |
| 34 | Abominationn | Post-ML (Post-ML #10) | Kaleidoscope + Terraprisma Summoner (`92.9` · `Menacing`) | ≈ 4 Sınıf Rotasyonu (`89.6` · `Lucky/Menacing`) | ≈ 4 Sınıf Rotasyonu (`91.0` · `Armored`) | ≈ 4 Sınıf Rotasyonu (`88.6` · `Warding/Menacing`) |
| 35 | Mutant | Post-ML (FINAL BOSS) | ≈ 4 Sınıf Rotasyonu (`89.3` · `Menacing`) | ≈ 4 Sınıf Rotasyonu (`87.8` · `Menacing`) | ≈ 4 Sınıf Rotasyonu (`85.7` · `Menacing`) | ≈ Diffractor Blaster Mage (`73.0` · `Menacing`) |
<!-- /MOTOR -->

---

## 3. 35 Boss İçin Detaylı 5-Sınıf Karşılaştırması ve #1 OP Build Reçeteleri

<!-- MOTOR:details -->
### #1. Trojan Squirrel *(Pre-HM, Pre-Boss #1)*

- HP: Classic `1,850` · Expert `3,700` · Eternity `3,700` · Masochist `5,550`
- Savunma: vanilla `2` / Eternity `2` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Snapthorn + Vampire Frog Summoner *(Summoner)* | `97.9` | `87.4` | `86.1` (Warding · 166 · 22 sn) | `84.7` (Warding · 166 · 33 sn) |
| 2 | Boomstick Ranger *(Ranged)* | `98.1` | `86.9` | `85.6` (Warding · 185 · 20 sn) | `84.3` (Warding · 185 · 30 sn) |
| 3 | Starfury + Flinx Hibrit *(Karma)* | `98.1` | `87.3` | `85.6` (Warding · 177 · 21 sn) | `84.3` (Warding · 177 · 31 sn) |
| 4 | Starfury Melee *(Melee)* | `98.1` | `87.2` | `85.5` (Warding · 170 · 22 sn) | `84.2` (Warding · 170 · 33 sn) |
| 5 | Diamond Staff Mage *(Magic)* | `97.7` | `85.8` | `84.5` (Warding · 140 · 26 sn) | `83.1` (Warding · 133 · 42 sn) |

**Eternity #1: Snapthorn + Vampire Frog Summoner** (Summoner) · `86.1` puan · `Warding` · ~166 DPS · ~22 sn

≈ **Yakın seçenekler:** Ranged, Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · orta menzil · biraz yaklaşman gerekir
- **Silah:** `Snapthorn` · **destek:** `Vampire Frog Staff`
- **Zırh:** `Platinum Armor`
- **Aksesuarlar (5):** `Magiluminescence`, `Fledgling Wings`, `Jungle Enchantment`, `Tungsten Enchantment`, `Sandstorm in a Bottle`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-4.4` puan).
- Ranged (`85.6` · kolaylık `4.0`): `Boomstick` (`Silver Bullets`) + `Abigail's Flower` · `Platinum Armor`
- Karma (`85.6` · kolaylık `4.5`): `Starfury` + `Flinx Staff`, `Abigail's Flower` · `Platinum Armor`
- Melee (`85.5` · kolaylık `4.5`): `Starfury` + `Abigail's Flower` · `Platinum Armor`
- Magic (`84.5` · kolaylık `4.5`): `Diamond Staff` + `Abigail's Flower` · `Jungle Armor`
- **Masochist #1:** Snapthorn + Vampire Frog Summoner (`84.7` · `Warding`): **`Platinum Armor`** · `Magiluminescence`, `Fledgling Wings`, `Jungle Enchantment`, `Tungsten Enchantment`, `Sandstorm in a Bottle`, `Bezoar`
- **Expert #1:** Snapthorn + Vampire Frog Summoner (`87.4` · `Warding`): **`Platinum Armor`** · `Magiluminescence`, `Fledgling Wings`, `Jungle Enchantment`, `Tungsten Enchantment`, `Sandstorm in a Bottle`
- **Classic #1:** Boomstick Ranger (`98.1` · `Warding`): **`Platinum Armor`** · `Cactus Enchantment`, `Fledgling Wings`, `Gladiator Enchantment`, `Tungsten Enchantment`, `Sandstorm in a Bottle`

**Taktik (Eternity):**

- **Yer:** birkaç kat platform kur; kafasının üstünden atlamak kolaylaşır. [G]
- **Kaçış:** zıplayıp inince yere vurur, art arda birkaç kez yapabilir. İniş noktasından çekil. [K]

**Kestikten sonra (Eternity):**

- **Al:** dört Trojan silahından biri düşer; sınıfına uygunsa hemen kullan.
- **Yap:** boş bir ev hazırla. İlk boss kesilince `Mutant` NPC taşınabilir ve boss çağırıcılarını satar.
- **Sıradaki, King Slime:** birkaç katlı platform kur ve `Hermes Boots` bul.

### #2. King Slime *(Pre-HM, Pre-Boss #2)*

- HP: Classic `2,000` · Expert `2,800` · Eternity `2,800` · Masochist `3,570`
- Savunma: vanilla `10` / Eternity `10` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Snapthorn + Vampire Frog Summoner *(Summoner)* | `86.6` | `84.9` | `84.5` (Warding · 130 · 22 sn) | `80.7` (Warding · 117 · 30 sn) |
| 2 | Boomstick Ranger *(Ranged)* | `85.7` | `84.2` | `83.8` (Warding · 154 · 18 sn) | `81.5` (Warding · 141 · 25 sn) |
| 3 | Starfury + Flinx Hibrit *(Karma)* | `86.0` | `84.5` | `83.8` (Warding · 140 · 20 sn) | `80.8` (Warding · 127 · 28 sn) |
| 4 | Starfury Melee *(Melee)* | `86.0` | `84.5` | `83.7` (Warding · 137 · 20 sn) | `80.6` (Warding · 124 · 29 sn) |
| 5 | Diamond Staff Mage *(Magic)* | `85.1` | `83.4` | `83.0` (Warding · 111 · 25 sn) | `77.6` (Warding · 98 · 36 sn) |

**Eternity #1: Snapthorn + Vampire Frog Summoner** (Summoner) · `84.5` puan · `Warding` · ~130 DPS · ~22 sn

- **Kolaylık:** `4.5/5` · orta menzil · biraz yaklaşman gerekir
- **Silah:** `Snapthorn` · **destek:** `Vampire Frog Staff`
- **Zırh:** `Platinum Armor`
- **Aksesuarlar (5):** `Magiluminescence`, `Fledgling Wings`, `Jungle Enchantment`, `Tungsten Enchantment`, `Sandstorm in a Bottle`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-9.8` puan).
- Ranged (`83.8` · kolaylık `4.0`): `Boomstick` (`Silver Bullets`) + `Abigail's Flower` · `Platinum Armor`
- Karma (`83.8` · kolaylık `3.5`): `Starfury` + `Flinx Staff`, `Abigail's Flower` · `Platinum Armor`
- Melee (`83.7` · kolaylık `3.5`): `Starfury` + `Abigail's Flower` · `Platinum Armor`
- Magic (`83.0` · kolaylık `3.5`): `Diamond Staff` + `Abigail's Flower` · `Platinum Armor`
- **Masochist #1:** Boomstick Ranger (`81.5` · `Warding`): **`Platinum Armor`** · `Magiluminescence`, `Fledgling Wings`, `Jungle Enchantment`, `Gladiator Enchantment`, `Sandstorm in a Bottle`, `Shackle`
- **Expert #1:** Snapthorn + Vampire Frog Summoner (`84.9` · `Warding`): **`Platinum Armor`** · `Magiluminescence`, `Fledgling Wings`, `Jungle Enchantment`, `Tungsten Enchantment`, `Sandstorm in a Bottle`
- **Classic #1:** Snapthorn + Vampire Frog Summoner (`86.6` · `Warding`): **`Platinum Armor`** · `Magiluminescence`, `Fledgling Wings`, `Jungle Enchantment`, `Tungsten Enchantment`, `Sandstorm in a Bottle`

**Taktik (Eternity):**

- **Yer:** yakınında kal ve az hareket et. Uzaklaştıkça daha uzun zıplar. [G]
- **Kaçış:** üç zıplamadan biri büyüktür; ritmi sayıp büyük olanı bekle. [G]

**Kestikten sonra (Eternity):**

- **Al:** `Slimy Shield`. Satma, Deviantt sonrası `Supreme Deathbringer Fairy` tarifine girer.
- **Yap:** Ninja setiyle `Ninja Enchantment` hazırla; Underworld'ün üstündeki Demon'lardan `Demon Scythe` düşür.
- **Sıradaki, Eye of Cthulhu:** gece gelir. Uzun, düz bir platform kur.

### #3. Eye of Cthulhu *(Pre-HM, Early Pre-HM)*

- HP: Classic `2,800` · Expert `3,640` · Eternity `3,640` · Masochist `4,641`
- Savunma: vanilla `8` / Eternity `8` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Snapthorn + Vampire Frog Summoner *(Summoner)* | `97.3` | `96.8` | `83.8` (Warding · 152 · 24 sn) | `78.1` (Warding · 139 · 33 sn) |
| 2 | Demon Scythe Mage *(Magic)* | `98.0` | `97.5` | `83.6` (Warding · 241 · 15 sn) | `82.0` (Warding · 224 · 21 sn) |
| 3 | Boomstick Ranger *(Ranged)* | `97.5` | `97.0` | `82.9` (Warding · 172 · 21 sn) | `78.8` (Warding · 160 · 29 sn) |
| 4 | Starfury + Flinx Hibrit *(Karma)* | `97.6` | `97.0` | `82.9` (Warding · 159 · 23 sn) | `77.9` (Warding · 146 · 32 sn) |
| 5 | Starfury Melee *(Melee)* | `97.6` | `97.0` | `82.9` (Warding · 155 · 24 sn) | `77.5` (Warding · 142 · 33 sn) |

**Eternity #1: Snapthorn + Vampire Frog Summoner** (Summoner) · `83.8` puan · `Warding` · ~152 DPS · ~24 sn

≈ **Yakın seçenekler:** Magic. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · orta menzil · biraz yaklaşman gerekir
- **Silah:** `Snapthorn` · **destek:** `Vampire Frog Staff`
- **Zırh:** `Platinum Armor`
- **Aksesuarlar (5):** `Magiluminescence`, `Fledgling Wings`, `Jungle Enchantment`, `Tungsten Enchantment`, `Slimy Shield`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-7.6` puan).
- Magic (`83.6` · kolaylık `4.0`): `Demon Scythe` + `Abigail's Flower` · `Jungle Armor`
- Ranged (`82.9` · kolaylık `4.0`): `Boomstick` (`Silver Bullets`) + `Abigail's Flower` · `Platinum Armor`
- Karma (`82.9` · kolaylık `4.5`): `Starfury` + `Flinx Staff`, `Abigail's Flower` · `Platinum Armor`
- Melee (`82.9` · kolaylık `4.5`): `Starfury` + `Abigail's Flower` · `Platinum Armor`
- **Masochist #1:** Demon Scythe Mage (`82.0` · `Warding`): **`Platinum Armor`** · `Magiluminescence`, `Fledgling Wings`, `Jungle Enchantment`, `Gladiator Enchantment`, `Slimy Shield`, `Bezoar`
- **Expert #1:** Demon Scythe Mage (`97.5` · `Warding`): **`Jungle Armor`** · `Boreal Wood Enchantment`, `Fledgling Wings`, `Tungsten Enchantment`, `Gladiator Enchantment`, `Bezoar`
- **Classic #1:** Demon Scythe Mage (`98.0` · `Warding/Menacing`): **`Jungle Armor`** · `Boreal Wood Enchantment`, `Fledgling Wings`, `Tungsten Enchantment`, `Gladiator Enchantment`, `Bezoar`

**Taktik (Eternity):**

- **Yer:** gittiği yöne nişan al ve önünü kes; arkasından vurmak zordur. [G]
- **Dikkat:** küçük gözleri bekletme, birikince baş belası olurlar. [G]

**Kestikten sonra (Eternity):**

- **Al:** `Agitating Lens`. Bunu da sakla, `Supreme Deathbringer Fairy` parçası.
- **Tak:** `Shield of Cthulhu`. İlk dash'in bu.
- **Yap:** düşen evil madeniyle (Demonite veya Crimtane) sınıfına uygun yay ya da kılıcı üret.
- **Sıradaki, Cursed Coffin:** piramidi bul ve odasını önceden temizle.

### #4. Cursed Coffin *(Pre-HM, Post-EoC)*

- HP: Classic `3,500` · Expert `7,000` · Eternity `7,000` · Masochist `10,500`
- Savunma: vanilla `15` / Eternity `15` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Demon Scythe + Vampire Frog Hibrit *(Karma)* | `85.6` | `84.7` | `84.6` (Menacing · 240 · 29 sn) | `82.2` (Warding · 184 · 57 sn) |
| 2 | Demon Scythe Mage *(Magic)* | `85.6` | `84.7` | `84.6` (Menacing · 239 · 29 sn) | `82.1` (Warding · 184 · 57 sn) |
| 3 | Boomstick Ranger *(Ranged)* | `85.0` | `83.4` | `82.7` (Menacing · 166 · 42 sn) | `78.8` (Warding · 145 · 72 sn) |
| 4 | Starfury Melee *(Melee)* | `85.4` | `83.8` | `82.4` (Warding · 127 · 55 sn) | `77.1` (Warding · 130 · 81 sn) |
| 5 | Snapthorn + Vampire Frog Summoner *(Summoner)* | `85.0` | `79.7` | `80.2` (Menacing · 98 · 71 sn) | `65.4` (Warding · 79 · 133 sn) |

**Eternity #1: Demon Scythe + Vampire Frog Hibrit** (Karma) · `84.6` puan · `Menacing` · ~240 DPS · ~29 sn

≈ **Yakın seçenekler:** Magic. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · orta menzil · nişan ister
- **Silah:** `Demon Scythe` · **destek:** `Vampire Frog Staff`, `Abigail's Flower`
- **Zırh:** `Jungle Armor`
- **Aksesuarlar (5):** `Shield of Cthulhu`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Slimy Shield`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-15.5` puan).
- Magic (`84.6` · kolaylık `4.5`): `Demon Scythe` + `Vampire Frog Staff` · `Jungle Armor`
- Ranged (`82.7` · kolaylık `4.5`): `Boomstick` (`Silver Bullets`) + `Vampire Frog Staff` · `Platinum Armor`
- Melee (`82.4` · kolaylık `4.0`): `Starfury` + `Vampire Frog Staff` · `Platinum Armor`
- Summoner (`80.2` · kolaylık `5.0`): `Snapthorn` + `Vampire Frog Staff` · `Platinum Armor`
- **Masochist #1:** Demon Scythe + Vampire Frog Hibrit (`82.2` · `Warding`): **`Platinum Armor`** · `Shield of Cthulhu`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Slimy Shield`, `Bezoar`
- **Expert #1:** Demon Scythe + Vampire Frog Hibrit (`84.7` · `Warding`): **`Jungle Armor`** · `Shield of Cthulhu`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Bezoar`
- **Classic #1:** Demon Scythe + Vampire Frog Hibrit (`85.6` · `Warding`): **`Platinum Armor`** · `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Bezoar`, `Shark Tooth Necklace`

**Taktik (Eternity):**

- **Yer:** gövdesine değmek hasar vermez, yanından geçebilirsin. Yalnızca yere çakılırken vurur. [G][K]
- **Dikkat:** çakılınca tavandan taş düşer, başının üstünü kolla. Odadan çıkarsan içeri çekilirsin. [G][K]

**Kestikten sonra (Eternity):**

- **Al:** dört silahtan biri düşer. Summoner isen `Nekhakha`, Magic isen `Gilded Sceptre` gelene kadar tekrar kesmeye değer.
- **Yap:** evil biyomunda `Shadow Orb`/`Crimson Heart` kır. Sonrasında `Goblin Army` gelebilir; yenince `Abominationn` NPC ve `Goblin Tinkerer` açılır.
- **Sıradaki, dünyanın evil bossu:** Corruption'da Eater of Worlds, Crimson'da Brain of Cthulhu.

### #5. Eater of Worlds *(Pre-HM, Evil Boss (Corruption))*

- HP: Classic `10,050` · Expert `15,120` · Eternity `15,120` · Masochist `19,224`
- Savunma: vanilla `8` / Eternity `18` · DR: `0%` / `18%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Demon Scythe + Vampire Frog Hibrit *(Karma)* | `85.3` | `85.2` | `83.1` (Menacing · 275 · 55 sn) | `75.5` (Warding · 207 · 93 sn) |
| 2 | Demon Scythe Mage *(Magic)* | `85.2` | `85.2` | `83.0` (Menacing · 274 · 55 sn) | `75.4` (Warding · 206 · 93 sn) |
| 3 | Enchanted Sword Melee *(Melee)* | `83.0` | `78.8` | `72.0` (Warding/Menacing · 129 · 118 sn) | `68.6` (Warding · 119 · 161 sn) |
| 4 | Boomstick Ranger *(Ranged)* | `83.1` | `78.9` | `71.9` (Warding/Menacing · 127 · 119 sn) | `68.4` (Warding · 117 · 164 sn) |
| 5 | Snapthorn + Vampire Frog Summoner *(Summoner)* | `81.0` | `75.1` | `68.4` (Menacing · 80 · 189 sn) | `52.7` (Warding · 63 · 306 sn) |

**Eternity #1: Demon Scythe + Vampire Frog Hibrit** (Karma) · `83.1` puan · `Menacing` · ~275 DPS · ~55 sn

≈ **Yakın seçenekler:** Magic. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.0/5` · orta menzil · biraz yaklaşman gerekir, nişan ister
- **Silah:** `Demon Scythe` · **destek:** `Vampire Frog Staff`, `Abigail's Flower`
- **Zırh:** `Jungle Armor`
- **Aksesuarlar (5):** `Shield of Cthulhu`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Slimy Shield`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-21.5` puan).
- Magic (`83.0` · kolaylık `4.0`): `Demon Scythe` + `Vampire Frog Staff` · `Jungle Armor`
- Melee (`72.0` · kolaylık `4.0`): `Enchanted Sword` + `Vampire Frog Staff` · `Platinum Armor`
- Ranged (`71.9` · kolaylık `4.0`): `Boomstick` (`Silver Bullets`) + `Vampire Frog Staff` · `Platinum Armor`
- Summoner (`68.4` · kolaylık `4.5`): `Snapthorn` + `Vampire Frog Staff` · `Platinum Armor`
- **Masochist #1:** Demon Scythe + Vampire Frog Hibrit (`75.5` · `Warding`): **`Platinum Armor`** · `Shield of Cthulhu`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Slimy Shield`, `Bezoar`
- **Expert #1:** Demon Scythe + Vampire Frog Hibrit (`85.2` · `Warding`): **`Jungle Armor`** · `Shield of Cthulhu`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Bezoar`
- **Classic #1:** Demon Scythe + Vampire Frog Hibrit (`85.3` · `Warding`): **`Jungle Armor`** · `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Bezoar`, `Shark Tooth Necklace`

**Taktik (Eternity):**

- **Yer:** dövüşü yüzeye çek, yer altında sıkışma. [G]
- **Kaçış:** saldırmadan önce dizilir; dizilişe bakıp alev ve tükürükten önce yer değiştir. [G]

**Kestikten sonra (Eternity):**

- **Al:** `Rotting Heart`, ayrıca 60 `Shadow Scale` ve 200 `Demonite Ore`. `Pure Heart` hem bunu hem Brain'in `Gutted Heart`'ını ister, sakla.
- **Yap:** `Nightmare Pickaxe` ile `Hellstone` kaz, `Molten Armor` ve `Imp Staff` yap. Düşen meteordan `Star Cannon` parçalarını topla.
- **Sıradaki, Queen Bee:** Jungle'da kovan bul, içini genişletip platform kur; `Bezoar` tak.

### #6. Brain of Cthulhu *(Pre-HM, Evil Boss (Crimson))*

- HP: Classic `3,250` · Expert `5,525` · Eternity `7,969` · Masochist `10,137`
- Savunma: vanilla `14` / Eternity `14` · DR: `0%` / `25%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Demon Scythe + Vampire Frog Hibrit *(Karma)* | `86.4` | `87.0` | `84.4` (Menacing · 263 · 30 sn) | `83.4` (Warding · 218 · 47 sn) |
| 2 | Demon Scythe Mage *(Magic)* | `86.4` | `87.0` | `84.4` (Menacing · 262 · 30 sn) | `83.4` (Warding · 217 · 47 sn) |
| 3 | Snapthorn + Vampire Frog Summoner *(Summoner)* | `86.7` | `86.0` | `81.9` (Menacing · 132 · 60 sn) | `74.6` (Warding · 112 · 91 sn) |
| 4 | Boomstick Ranger *(Ranged)* | `85.4` | `84.7` | `79.3` (Menacing · 132 · 60 sn) | `74.6` (Warding · 116 · 87 sn) |
| 5 | Enchanted Sword Melee *(Melee)* | `85.5` | `84.7` | `79.3` (Menacing · 132 · 60 sn) | `74.7` (Warding · 117 · 87 sn) |

**Eternity #1: Demon Scythe + Vampire Frog Hibrit** (Karma) · `84.4` puan · `Menacing` · ~263 DPS · ~30 sn

≈ **Yakın seçenekler:** Magic. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.0/5` · orta menzil · biraz yaklaşman gerekir, nişan ister
- **Silah:** `Demon Scythe` · **destek:** `Vampire Frog Staff`, `Abigail's Flower`
- **Zırh:** `Jungle Armor`
- **Aksesuarlar (5):** `Shield of Cthulhu`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Slimy Shield`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-15.5` puan).
- Magic (`84.4` · kolaylık `4.0`): `Demon Scythe` + `Vampire Frog Staff` · `Jungle Armor`
- Summoner (`81.9` · kolaylık `4.5`): `Snapthorn` + `Vampire Frog Staff` · `Obsidian Armor`
- Ranged (`79.3` · kolaylık `4.0`): `Boomstick` (`Silver Bullets`) + `Vampire Frog Staff` · `Platinum Armor`
- Melee (`79.3` · kolaylık `4.0`): `Enchanted Sword` + `Vampire Frog Staff` · `Platinum Armor`
- **Masochist #1:** Demon Scythe + Vampire Frog Hibrit (`83.4` · `Warding`): **`Jungle Armor`** · `Shield of Cthulhu`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Slimy Shield`, `Worm Scarf`
- **Expert #1:** Demon Scythe + Vampire Frog Hibrit (`87.0` · `Warding`): **`Jungle Armor`** · `Shield of Cthulhu`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Bezoar`
- **Classic #1:** Snapthorn + Vampire Frog Summoner (`86.7` · `Warding`): **`Obsidian Armor`** · `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Bezoar`, `Shark Tooth Necklace`

**Taktik (Eternity):**

- **Yer:** ilk fazda delici ya da alan hasarı kullan, Creeper'lar toplu gezer. [G]
- **Dikkat:** mor parıltı görünce kontrollerin karışır; o an büyük hareket yapma. [G]

**Kestikten sonra (Eternity):**

- **Al:** `Gutted Heart`, ayrıca 60 `Tissue Sample` ve 200 `Crimtane Ore`. `Pure Heart` hem bunu hem Eater'ın `Rotting Heart`'ını ister, sakla.
- **Yap:** `Deathbringer Pickaxe` ile `Hellstone` kaz, `Molten Armor` ve `Imp Staff` yap. `Crimson Enchantment` can çalma verir, uzun süre işine yarar.
- **Sıradaki, Queen Bee:** Jungle'da kovan bul, içini genişletip platform kur; `Bezoar` tak.

### #7. Queen Bee *(Pre-HM, Mid Pre-HM)*

- HP: Classic `3,400` · Expert `4,760` · Eternity `4,760` · Masochist `6,069`
- Savunma: vanilla `12` / Eternity `8` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Snapthorn + Imp Summoner *(Summoner)* | `88.6` | `88.3` | `87.3` (Warding · 193 · 25 sn) | `86.7` (Warding · 208 · 29 sn) |
| 2 | Star Cannon Ranger *(Ranged)* | `88.5` | `88.8` | `86.9` (Warding · 240 · 20 sn) | `87.2` (Warding · 240 · 25 sn) |
| 3 | Demon Scythe + Imp Hibrit *(Karma)* | `88.0` | `88.0` | `86.8` (Warding · 236 · 20 sn) | `87.2` (Warding · 236 · 26 sn) |
| 4 | Demon Scythe Mage *(Magic)* | `88.0` | `88.0` | `86.8` (Warding · 228 · 21 sn) | `87.1` (Warding · 228 · 27 sn) |
| 5 | Volcano Melee *(Melee)* | `87.4` | `87.6` | `86.2` (Warding · 189 · 25 sn) | `86.4` (Warding · 189 · 32 sn) |

**Eternity #1: Snapthorn + Imp Summoner** (Summoner) · `87.3` puan · `Warding` · ~193 DPS · ~25 sn

≈ **Yakın seçenekler:** Ranged, Karma, Magic. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · orta menzil · biraz yaklaşman gerekir
- **Silah:** `Snapthorn` · **destek:** `Imp Staff`
- **Zırh:** `Obsidian Armor`
- **Aksesuarlar (5):** `Shield of Cthulhu`, `Frostspark Boots`, `Bundle of Horseshoe Balloons`, `Jungle Enchantment`, `Fossil Enchantment`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-11.3` puan).
- Ranged (`86.9` · kolaylık `4.5`): `Star Cannon` + `Imp Staff` · `Crimson Armor`
- Karma (`86.8` · kolaylık `4.0`): `Demon Scythe` + `Imp Staff`, `Vampire Frog Staff` · `Crimson Armor`
- Magic (`86.8` · kolaylık `4.0`): `Demon Scythe` + `Imp Staff` · `Crimson Armor`
- Melee (`86.2` · kolaylık `3.5`): `Volcano` + `Imp Staff` · `Molten Armor`
- **Masochist #1:** Demon Scythe + Imp Hibrit (`87.2` · `Warding`): **`Crimson Armor`** · `Shield of Cthulhu`, `Frostspark Boots`, `Bundle of Horseshoe Balloons`, `Jungle Enchantment`, `Fossil Enchantment`, `Bezoar`
- **Expert #1:** Star Cannon Ranger (`88.8` · `Warding`): **`Crimson Armor`** · `Shield of Cthulhu`, `Frostspark Boots`, `Bundle of Horseshoe Balloons`, `Jungle Enchantment`, `Fossil Enchantment`
- **Classic #1:** Snapthorn + Imp Summoner (`88.6` · `Warding`): **`Obsidian Armor`** · `Frostspark Boots`, `Bundle of Horseshoe Balloons`, `Jungle Enchantment`, `Fossil Enchantment`, `Bezoar`

**Taktik (Eternity):**

- **Yer:** çok kaçar. Uzaktan vuruyorsan önüne nişan al, yakın silahla yanından geçerken vur. [G]
- **Dikkat:** zehirlenirsen yakındaki bal havuzuna gir. [G]

**Kestikten sonra (Eternity):**

- **Al:** `The Queen's Stinger`. Hem dash hem zırh delme verir, hemen tak.
- **Yap:** `The Bee's Knees` ve arı seti düşene kadar tekrar kes; setle `Bee Enchantment` (uçuş) yap. `Terraspark Boots`'u bitir.
- **Sıradaki, Skeletron:** gece Dungeon kapısındaki `Old Man` ile konuş.

### #8. Skeletron *(Pre-HM, Late Pre-HM)*

- HP: Classic `5,600` · Expert `11,920` · Eternity `12,940` · Masochist `16,498`
- Savunma: vanilla `16` / Eternity `18` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | The Bee's Knees Ranger *(Ranged)* | `90.5` | `88.5` | `88.3` (Menacing · 329 · 39 sn) | `86.9` (Armored · 268 · 62 sn) |
| 2 | Demon Scythe + Imp Hibrit *(Karma)* | `88.5` | `86.8` | `86.5` (Menacing · 296 · 44 sn) | `84.5` (Armored · 257 · 64 sn) |
| 3 | Demon Scythe Mage *(Magic)* | `88.5` | `86.7` | `86.4` (Menacing · 290 · 45 sn) | `84.1` (Armored · 252 · 66 sn) |
| 4 | Volcano Melee *(Melee)* | `88.0` | `86.0` | `85.4` (Warding · 216 · 60 sn) | `79.2` (Armored · 174 · 95 sn) |
| 5 | Snapthorn + Imp Summoner *(Summoner)* | `88.8` | `86.5` | `84.7` (Warding · 211 · 61 sn) | `76.8` (Warding · 148 · 111 sn) |

**Eternity #1: The Bee's Knees Ranger** (Ranged) · `88.3` puan · `Menacing` · ~329 DPS · ~39 sn

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `The Bee's Knees` (`Wooden Arrows`) · **destek:** `Imp Staff`
- **Zırh:** `Crimson Armor`
- **Aksesuarlar (5):** `The Queen's Stinger`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Fossil Enchantment`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Honeyed Goggles` (`-13.0` puan).
- Karma (`86.5` · kolaylık `4.0`): `Demon Scythe` + `Imp Staff`, `Vampire Frog Staff` · `Crimson Armor`
- Magic (`86.4` · kolaylık `4.0`): `Demon Scythe` + `Imp Staff` · `Crimson Armor`
- Melee (`85.4` · kolaylık `3.0`): `Volcano` + `Imp Staff` · `Molten Armor`
- Summoner (`84.7` · kolaylık `4.5`): `Snapthorn` + `Imp Staff` · `Obsidian Armor`
- **Masochist #1:** The Bee's Knees Ranger (`86.9` · `Armored`): **`Crimson Armor`** · `The Queen's Stinger`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Jungle Enchantment`, `Fossil Enchantment`, `Worm Scarf`
- **Expert #1:** The Bee's Knees Ranger (`88.5` · `Warding`): **`Crimson Armor`** · `Shield of Cthulhu`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Fossil Enchantment`
- **Classic #1:** The Bee's Knees Ranger (`90.5` · `Warding`): **`Crimson Armor`** · `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Jungle Enchantment`, `Fossil Enchantment`, `Bezoar`

**Taktik (Eternity):**

- **Sıra:** önce iki elini kır, kafa ondan sonra düzgün hasar alır. [G][K]
- **Dikkat:** sonradan çıkan hayalet eller ölmez, onlara vurma. Yumrukları kemik kırar, uzak dur. [G][K]

**Kestikten sonra (Eternity):**

- **Al:** `Necromantic Brew`. `Supreme Deathbringer Fairy` parçası, sakla.
- **Yap:** Dungeon'a gir. `Muramasa` ile `Night's Edge`, kemiklerle `Necro Armor`, `Shadow Key` ile Underworld sandıklarından `Hellwing Bow`.
- **Sıradaki, Deerclops:** kar biyomunda uzun, katı bir zemin hazırla ve `Warmth Potion` iç.

### #9. Deerclops *(Pre-HM, Late Pre-HM)*

- HP: Classic `7,000` · Expert `11,900` · Eternity `13,090` · Masochist `16,689`
- Savunma: vanilla `10` / Eternity `10` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | The Bee's Knees Ranger *(Ranged)* | `97.2` | `89.4` | `88.4` (Menacing · 364 · 36 sn) | `87.6` (Warding · 318 · 52 sn) |
| 2 | Night's Edge Melee *(Melee)* | `97.7` | `89.2` | `87.7` (Warding · 436 · 30 sn) | `87.0` (Warding · 436 · 38 sn) |
| 3 | Spinal Tap + Imp Summoner *(Summoner)* | `96.6` | `88.6` | `87.5` (Armored · 297 · 44 sn) | `84.6` (Armored · 332 · 50 sn) |
| 4 | Demon Scythe + Imp Hibrit *(Karma)* | `97.0` | `87.8` | `86.7` (Menacing · 328 · 40 sn) | `86.0` (Warding · 299 · 56 sn) |
| 5 | Demon Scythe Mage *(Magic)* | `96.9` | `87.7` | `86.6` (Menacing · 317 · 41 sn) | `85.9` (Warding · 289 · 58 sn) |

**Eternity #1: The Bee's Knees Ranger** (Ranged) · `88.4` puan · `Menacing` · ~364 DPS · ~36 sn

≈ **Yakın seçenekler:** Melee. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `The Bee's Knees` (`Wooden Arrows`) · **destek:** `Imp Staff`
- **Zırh:** `Crimson Armor`
- **Aksesuarlar (5):** `The Queen's Stinger`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Fossil Enchantment`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-14.8` puan). Bu bossa yakınken uçan binekten düşersin, yalnız yürüyen binek işe yarar.
- Melee (`87.7` · kolaylık `2.0`): `Night's Edge` + `Imp Staff` · `Molten Armor`
- Summoner (`87.5` · kolaylık `4.0`): `Spinal Tap` + `Imp Staff` · `Obsidian Armor`
- Karma (`86.7` · kolaylık `3.5`): `Demon Scythe` + `Imp Staff`, `Vampire Frog Staff` · `Crimson Armor`
- Magic (`86.6` · kolaylık `3.5`): `Demon Scythe` + `Imp Staff` · `Crimson Armor`
- **Masochist #1:** The Bee's Knees Ranger (`87.6` · `Warding`): **`Crimson Armor`** · `The Queen's Stinger`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Jungle Enchantment`, `Fossil Enchantment`, `Slimy Shield`
- **Expert #1:** The Bee's Knees Ranger (`89.4` · `Warding`): **`Necro Armor`** · `Shield of Cthulhu`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Fossil Enchantment`
- **Classic #1:** Night's Edge Melee (`97.7` · `Warding`): **`Molten Armor`** · `Tin Enchantment`, `Bundle of Horseshoe Balloons`, `Molten Enchantment`, `Pumpkin Enchantment`, `Obsidian Shield` · **En rahat:** The Bee's Knees Ranger

**Taktik (Eternity):**

- **Yer:** uzaktan vur. Buz dikenleri ve gölge eller gövdesinin önünden çıkar; dibindeyken üst üste yersin. [K]
- **Kaçış:** ritmi bellidir: bir, iki, çakma. Kırmızı parlayınca önünden çekil, gözünden ışın atar. [G]
- **Dikkat:** tam tepesinde durma, eller seni dondurup aşağı çeker. 1000 piksel içinde platformda duramazsın, kanca ve uçan binek çalışmaz; düz katı zemin hazırla. [K]

**Kestikten sonra (Eternity):**

- **Al:** `Deerclawps` (`Supreme Deathbringer Fairy`'nin son boss parçası) ve `Deer Sinew`.
- **Karar:** `Deer Sinew`'i bas. Başka dash takılıyken kapalıdır, zararı olmaz; dash'siz kaldığında hasarının %5'ine karşılık dash verir.
- **Yap:** `Houndius Shootius` düştüyse sentry olarak kur, bedava hasardır.
- **Sıradaki, Deviantt:** açık bir arena kur, boşluklardan geçmeye çalış.

### #10. Deviantt (2.0) *(Pre-HM, Pre-WoF Gatekeeper)*

- HP: Classic `6,250` · Expert `12,500` · Eternity `19,250` · Masochist `20,625`
- Savunma: vanilla `10` / Eternity `10` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | The Bee's Knees Ranger *(Ranged)* | `90.1` | `88.7` | `87.7` (Menacing · 364 · 53 sn) | `87.1` (Armored · 318 · 65 sn) |
| 2 | Night's Edge Melee *(Melee)* | `88.9` | `88.1` | `87.0` (Warding · 426 · 45 sn) | `86.4` (Warding · 348 · 59 sn) |
| 3 | Spinal Tap + Imp Summoner *(Summoner)* | `89.2` | `87.8` | `86.1` (Armored · 282 · 68 sn) | `81.6` (Armored · 317 · 65 sn) |
| 4 | Demon Scythe + Imp Hibrit *(Karma)* | `88.1` | `86.9` | `86.0` (Menacing · 321 · 60 sn) | `84.8` (Armored · 282 · 73 sn) |
| 5 | Demon Scythe Mage *(Magic)* | `88.0` | `86.9` | `85.9` (Menacing · 310 · 62 sn) | `84.2` (Armored · 273 · 76 sn) |

**Eternity #1: The Bee's Knees Ranger** (Ranged) · `87.7` puan · `Menacing` · ~364 DPS · ~53 sn

≈ **Yakın seçenekler:** Melee. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `The Bee's Knees` (`Wooden Arrows`) · **destek:** `Imp Staff`
- **Zırh:** `Crimson Armor`
- **Aksesuarlar (5):** `The Queen's Stinger`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Fossil Enchantment`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Honeyed Goggles` (`-13.3` puan).
- Melee (`87.0` · kolaylık `3.0`): `Night's Edge` + `Imp Staff` · `Molten Armor`
- Summoner (`86.1` · kolaylık `4.5`): `Spinal Tap` + `Imp Staff` · `Obsidian Armor`
- Karma (`86.0` · kolaylık `4.0`): `Demon Scythe` + `Imp Staff`, `Vampire Frog Staff` · `Crimson Armor`
- Magic (`85.9` · kolaylık `4.0`): `Demon Scythe` + `Imp Staff` · `Crimson Armor`
- **Masochist #1:** The Bee's Knees Ranger (`87.1` · `Armored`): **`Crimson Armor`** · `The Queen's Stinger`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Fossil Enchantment`, `Worm Scarf`
- **Expert #1:** The Bee's Knees Ranger (`88.7` · `Warding`): **`Crimson Armor`** · `Shield of Cthulhu`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Fossil Enchantment`
- **Classic #1:** The Bee's Knees Ranger (`90.1` · `Warding`): **`Crimson Armor`** · `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Jungle Enchantment`, `Fossil Enchantment`, `Bezoar`

**Taktik (Eternity):**

- **Kaçış:** baltayı hangi yanında tutuyorsa o yana kaçma. [G]
- **Dikkat:** düşen kalpler tuzaktır, toplama. Gövdesi yalnızca atılırken vurur. [G][K]

**Kestikten sonra (Eternity):**

- **Al:** `Sparkling Adoration`. Mermilere sürtündükçe hasarın artar, uzun süre çıkarma.
- **Yap:** önce `Supreme Deathbringer Fairy` (5 `Deviating Energy`). Beş parça tek slota iner.
- **Yap:** `Biotonic` (10 `Deviating Energy`, `Anvil`). Beş parçası: `Tyrantlion`, `Escarghost`, Nymph, Tim ve kötü biyomun tavşan, balık veya penguenleri.
- **Yap:** `Nekomi Armor` ve `Zephyrus Boots` (10 enerji). Bir çantadan 30 enerji çıkar; sonraki tarifler de ister, birkaç kez kes.
- **Sıradaki, Wall of Flesh:** Underworld'e uzun bir köprü kur ve çift taraflı kaçış bırak. Kesince Hardmode başlar.

### #11. Wall of Flesh *(Pre-HM, Pre-HM Final)*

- HP: Classic `8,000` · Expert `11,200` · Eternity `21,280` · Masochist `24,419`
- Savunma: vanilla `12` / Eternity `0` · DR: `0%` / `22%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Night's Edge Melee *(Melee)* | `87.6` | `88.0` | `85.3` (Armored · 503 · 42 sn) | `80.6` (Armored · 492 · 50 sn) |
| 2 | Demon Scythe + Imp Hibrit *(Karma)* | `86.8` | `87.2` | `84.1` (Armored · 378 · 56 sn) | `77.2` (Armored · 390 · 62 sn) |
| 3 | Demon Scythe Mage *(Magic)* | `86.7` | `87.1` | `83.9` (Armored · 363 · 59 sn) | `76.4` (Armored · 388 · 63 sn) |
| 4 | Hellwing Bow Ranger *(Ranged)* | `86.6` | `87.0` | `83.9` (Armored · 364 · 58 sn) | `76.4` (Armored · 388 · 63 sn) |
| 5 | Spinal Tap + Imp Summoner *(Summoner)* | `87.0` | `87.1` | `82.6` (Armored · 318 · 67 sn) | `72.4` (Armored · 318 · 77 sn) |

**Eternity #1: Night's Edge Melee** (Melee) · `85.3` puan · `Armored` · ~503 DPS · ~42 sn

- **Kolaylık:** `3.0/5` · yakından vurur · bossun dibinde durman gerekir, nişan ister
- **En rahat:** Hellwing Bow Ranger (Ranged) · kolaylık `4.5/5` · `83.9` puan
- **Silah:** `Night's Edge` · **destek:** `Imp Staff`
- **Zırh:** `Nekomi Armor`
- **Aksesuarlar (5):** `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Jungle Enchantment`, `Biotonic`, `Crimson Enchantment`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Honeyed Goggles` (`-19.4` puan).
- Karma (`84.1` · kolaylık `4.0`): `Demon Scythe` + `Imp Staff`, `Houndius Shootius` · `Crimson Armor`
- Magic (`83.9` · kolaylık `4.0`): `Demon Scythe` + `Imp Staff` · `Crimson Armor`
- Ranged (`83.9` · kolaylık `4.5`): `Hellwing Bow` (`Wooden Arrows`) + `Imp Staff` · `Crimson Armor`
- Summoner (`82.6` · kolaylık `4.5`): `Spinal Tap` + `Imp Staff` · `Nekomi Armor`
- **Masochist #1:** Night's Edge Melee (`80.6` · `Armored`): **`Crimson Armor`** · `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Jungle Enchantment`, `Biotonic`, `Crimson Enchantment`, `Brain of Confusion` · **En rahat:** Hellwing Bow Ranger
- **Expert #1:** Night's Edge Melee (`88.0` · `Warding`): **`Nekomi Armor`** · `Zephyrus Boots`, `Shield of Cthulhu`, `Bee Enchantment`, `Bezoar`, `Fossil Enchantment` · **En rahat:** Spinal Tap + Imp Summoner
- **Classic #1:** Night's Edge Melee (`87.6` · `Warding`): **`Nekomi Armor`** · `Zephyrus Boots`, `Jungle Enchantment`, `Fossil Enchantment`, `Obsidian Shield`, `Bezoar` · **En rahat:** Spinal Tap + Imp Summoner

**Taktik (Eternity):**

- **Sıra:** büyük saldırı yapmıyorken ağız yarım hasar alır; o sırada açık olan göze vur. [G][K]
- **Kaçış:** saldırıları sabit sırayla gelir. Ichor ve lanetli alev başlamadan yürümeye başla. [G]
- **Dikkat:** 2000 pikselden fazla uzaklaşırsan dil seni geri çeker. [K]

**Kestikten sonra (Eternity):**

- **İlk iş:** `Demon Heart`'ı kullan, kalıcı +1 aksesuar slotu verir.
- **Al:** `Pungent Eyeball` (`Pure Heart` parçası) ve `Mutant's Discount Card` (kullanınca `Mutant` %20 ucuz satar).
- **Yap:** `Pwnhammer` ile altarları kır, yeni madenlerle `Adamantite Armor` veya `Titanium Armor` yap. `Wizard` NPC'yi bulup `Wizard Enchantment`'ı tamamla.
- **Yap:** Hallow mimic'inden `Daedalus Stormbow`, Crimson'dan `Golden Shower` düşür.
- **Sıradaki, Queen Slime:** Hallow'da platformlu bir arena kur ve kanat tak.

### #12. Queen Slime *(HM, Early HM)*

- HP: Classic `18,000` · Expert `28,800` · Eternity `33,120` · Masochist `42,228`
- Savunma: vanilla `26` / Eternity `26` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Cool Whip + Sanguine Summoner *(Summoner)* | `88.7` | `89.7` | `91.1` (Warding · 1118 · 30 sn) | `90.8` (Warding · 1112 · 38 sn) |
| 2 | Daedalus Stormbow Ranger *(Ranged)* | `87.9` | `89.1` | `90.1` (Warding · 926 · 36 sn) | `89.6` (Warding · 940 · 45 sn) |
| 3 | Meteor Staff Mage *(Magic)* | `87.1` | `88.0` | `89.9` (Warding · 848 · 39 sn) | `89.3` (Warding · 864 · 49 sn) |
| 4 | Drippler Crippler Melee *(Melee)* | `87.0` | `87.9` | `89.8` (Warding · 823 · 40 sn) | `89.3` (Warding · 838 · 50 sn) |
| 5 | Bananarang + Sanguine Hibrit *(Karma)* | `86.9` | `87.8` | `89.7` (Warding · 787 · 42 sn) | `89.2` (Warding · 803 · 53 sn) |

**Eternity #1: Cool Whip + Sanguine Summoner** (Summoner) · `91.1` puan · `Warding` · ~1118 DPS · ~30 sn

- **Kolaylık:** `4.5/5` · orta menzil · biraz yaklaşman gerekir
- **Silah:** `Cool Whip` · **destek:** `Sanguine Staff`, `Golden Shower`
- **Zırh:** `Spider Armor`
- **Aksesuarlar (6):** `Frozen Wings`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Fossil Enchantment`, `Biotonic`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Scaly Truffle` (`-5.3` puan).
- Ranged (`90.1` · kolaylık `4.0`): `Daedalus Stormbow` (`Holy Arrows`) + `Golden Shower`, `Sanguine Staff` · `Adamantite Armor`
- Magic (`89.9` · kolaylık `4.0`): `Meteor Staff` + `Golden Shower`, `Sanguine Staff` · `Adamantite Armor`
- Melee (`89.8` · kolaylık `4.0`): `Drippler Crippler` + `Golden Shower`, `Sanguine Staff` · `Adamantite Armor`
- Karma (`89.7` · kolaylık `4.0`): `Bananarang` + `Sanguine Staff`, `Golden Shower` · `Adamantite Armor`
- **Masochist #1:** Cool Whip + Sanguine Summoner (`90.8` · `Warding`): **`Spider Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Fossil Enchantment`, `Star Veil`, `Ankh Shield`
- **Expert #1:** Cool Whip + Sanguine Summoner (`89.7` · `Warding`): **`Spider Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Shield of Cthulhu`, `Fossil Enchantment`, `Star Veil`, `Ankh Shield`
- **Classic #1:** Cool Whip + Sanguine Summoner (`88.7` · `Warding`): **`Spider Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Fossil Enchantment`, `Star Veil`, `Ankh Shield`

**Taktik (Eternity):**

- **Yer:** ilk fazda yakında kal, az hareket et ama King Slime'dakinden biraz daha açıkta dur. [G]
- **Kaçış:** kanatlanınca koşmaya başla. [G]

**Kestikten sonra (Eternity):**

- **Al:** `Gelic Wings`. Kanat ve çift zıplama verir; `Pure Heart` parçası.
- **Yap:** Crystal Assassin seti düştüyse yedek dash zırhı olarak sakla. Blood Moon'da balık tutup `Sanguine Staff` ara.
- **Sıradaki, Banished Baron:** okyanusta geçer. Savunmanı sildiği için hız ve kanat daha önemli.

### #13. Banished Baron *(HM, Pre-Mech)*

- HP: Classic `25,000` · Expert `50,000` · Eternity `50,000` · Masochist `75,000`
- Savunma: vanilla `15` / Eternity `15` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Cool Whip + Sanguine Summoner *(Summoner)* | `88.0` | `88.8` | `90.1` (Armored · 1277 · 39 sn) | `88.4` (Armored · 1273 · 59 sn) |
| 2 | Daedalus Stormbow Ranger *(Ranged)* | `86.8` | `87.9` | `88.1` (Lucky/Menacing · 1204 · 42 sn) | `86.7` (Armored · 1049 · 72 sn) |
| 3 | Meteor Staff Mage *(Magic)* | `86.0` | `86.7` | `87.9` (Warding · 963 · 52 sn) | `86.1` (Armored · 965 · 78 sn) |
| 4 | Bananarang + Sanguine Hibrit *(Karma)* | `85.8` | `86.5` | `87.7` (Warding/Menacing · 965 · 52 sn) | `85.2` (Armored · 906 · 83 sn) |
| 5 | Drippler Crippler Melee *(Melee)* | `85.8` | `86.5` | `87.7` (Warding · 897 · 56 sn) | `85.1` (Armored · 898 · 84 sn) |

**Eternity #1: Cool Whip + Sanguine Summoner** (Summoner) · `90.1` puan · `Armored` · ~1277 DPS · ~39 sn

- **Kolaylık:** `4.0/5` · orta menzil · biraz yaklaşman gerekir
- **Silah:** `Cool Whip` · **destek:** `Sanguine Staff`, `Golden Shower`
- **Zırh:** `Spider Armor`
- **Aksesuarlar (6):** `Gelic Wings`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Fossil Enchantment`, `Star Veil`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Scaly Truffle` (`-8.4` puan).
- Ranged (`88.1` · kolaylık `3.5`): `Daedalus Stormbow` (`Holy Arrows`) + `Golden Shower`, `Sanguine Staff` · `Adamantite Armor`
- Magic (`87.9` · kolaylık `3.5`): `Meteor Staff` + `Golden Shower`, `Sanguine Staff` · `Adamantite Armor`
- Karma (`87.7` · kolaylık `3.5`): `Bananarang` + `Sanguine Staff`, `Golden Shower` · `Adamantite Armor`
- Melee (`87.7` · kolaylık `3.5`): `Drippler Crippler` + `Golden Shower`, `Sanguine Staff` · `Adamantite Armor`
- **Masochist #1:** Cool Whip + Sanguine Summoner (`88.4` · `Armored`): **`Spider Armor`** · `Gelic Wings`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Crimson Enchantment`, `Star Veil`, `Ankh Shield`
- **Expert #1:** Cool Whip + Sanguine Summoner (`88.8` · `Menacing`): **`Spider Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Shield of Cthulhu`, `Fossil Enchantment`, `Star Veil`, `Ankh Shield`
- **Classic #1:** Cool Whip + Sanguine Summoner (`88.0` · `Warding`): **`Spider Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Fossil Enchantment`, `Star Veil`, `Ankh Shield`

**Taktik (Eternity):**

- **Yer:** orta mesafede kal. Uzaktayken lazer ve şok dalgası, dibindeyken dash yersin. [G]
- **Dikkat:** her isabet savunmanı siler, art arda vurulma. [K]

**Kestikten sonra (Eternity):**

- **Al:** dört silahtan biri düşer. Ranged isen `Naval Rustrifle` gelene kadar tekrar kesmeye değer.
- **Al:** `Rusted Oxygen Tank`. Takma, envanterde dururken çalışır.
- **Sıradaki, The Destroyer:** `Daedalus Stormbow` ve bol `Holy Arrow` hazırla. Uzun ve yüksek bir platform kur, gece çağır.

### #14. The Destroyer *(HM, Mech #1)*

- HP: Classic `80,000` · Expert `120,000` · Eternity `120,000` · Masochist `153,000`
- Savunma: vanilla `28` / Eternity `28` · DR: `0%` / `20%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Daedalus Stormbow Ranger *(Ranged)* | `86.2` | `86.9` | `80.8` (Menacing · 1042 · 115 sn) | `77.9` (Menacing · 1086 · 141 sn) |
| 2 | Cool Whip + Sanguine Summoner *(Summoner)* | `83.2` | `79.1` | `80.1` (Menacing · 1056 · 114 sn) | `76.1` (Warding · 891 · 172 sn) |
| 3 | Meteor Staff Mage *(Magic)* | `82.9` | `79.6` | `79.0` (Menacing · 906 · 132 sn) | `76.3` (Menacing · 946 · 162 sn) |
| 4 | Drippler Crippler Melee *(Melee)* | `82.5` | `79.8` | `78.9` (Menacing · 895 · 134 sn) | `76.1` (Menacing · 933 · 164 sn) |
| 5 | Bananarang + Sanguine Hibrit *(Karma)* | `79.6` | `76.8` | `77.5` (Menacing · 800 · 150 sn) | `74.1` (Warding/Menacing · 762 · 201 sn) |

**Eternity #1: Daedalus Stormbow Ranger** (Ranged) · `80.8` puan · `Menacing` · ~1042 DPS · ~115 sn

≈ **Yakın seçenekler:** Summoner, Magic, Melee. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Daedalus Stormbow` (`Holy Arrows`) · **destek:** `Golden Shower`, `Sanguine Staff`
- **Zırh:** `Adamantite Armor`
- **Aksesuarlar (6):** `Gelic Wings`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Fossil Enchantment`, `Star Veil`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Scaly Truffle` (`-9.6` puan).
- Summoner (`80.1` · kolaylık `4.5`): `Cool Whip` + `Sanguine Staff`, `Golden Shower` · `Spider Armor`
- Magic (`79.0` · kolaylık `4.5`): `Meteor Staff` + `Golden Shower`, `Sanguine Staff` · `Adamantite Armor`
- Melee (`78.9` · kolaylık `4.0`): `Drippler Crippler` + `Golden Shower`, `Sanguine Staff` · `Adamantite Armor`
- Karma (`77.5` · kolaylık `4.0`): `Bananarang` + `Sanguine Staff`, `Golden Shower` · `Adamantite Armor`
- **Masochist #1:** Daedalus Stormbow Ranger (`77.9` · `Menacing`): **`Adamantite Armor`** · `Gelic Wings`, `Terraspark Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Crimson Enchantment`, `Star Veil`, `Biotonic`
- **Expert #1:** Daedalus Stormbow Ranger (`86.9` · `Menacing`): **`Adamantite Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Shield of Cthulhu`, `Fossil Enchantment`, `Star Veil`, `Ankh Shield`
- **Classic #1:** Daedalus Stormbow Ranger (`86.2` · `Menacing`): **`Adamantite Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Fossil Enchantment`, `Star Veil`, `Ankh Shield`

**Taktik (Eternity):**

- **Yer:** solucana karşı delici, güçlü bir silah getir. [G]
- **Kaçış:** etrafına sarılınca içeride daire çiz; yüzünden çıkan küreler seni izler. [G]
- **Dikkat:** can %10'un altına inince sarılmayı bırakmaz. [K]

**Kestikten sonra (Eternity):**

- **Al:** `Remote Control`. `Dubious Circuitry` parçası, sakla.
- **Yap:** `Hallowed Bar` ile `Hallowed Armor`; `Soul of Might` ile `Super Star Shooter` veya `Megashark`. `Dubious Circuitry` için 5 `Soul of Might` ayır.
- **Sıradaki, Skeletron Prime:** gece çağır, kolları boş verip kafaya vur.

### #15. Skeletron Prime *(HM, Mech #2)*

- HP: Classic `28,000` · Expert `42,000` · Eternity `54,600` · Masochist `69,615`
- Savunma: vanilla `24` / Eternity `28` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Durendal + Sanguine Summoner *(Summoner)* | `88.7` | `90.1` | `89.6` (Menacing · 1411 · 39 sn) | `88.1` (Armored · 1194 · 58 sn) |
| 2 | Daedalus Stormbow + Sanguine Hibrit *(Karma)* | `88.1` | `89.8` | `88.1` (Menacing · 1018 · 54 sn) | `87.7` (Menacing · 1064 · 65 sn) |
| 3 | Super Star Shooter Ranger *(Ranged)* | `87.2` | `88.8` | `88.0` (Menacing · 1006 · 54 sn) | `86.4` (Armored · 929 · 75 sn) |
| 4 | Meteor Staff Mage *(Magic)* | `87.1` | `88.6` | `87.8` (Menacing · 941 · 58 sn) | `85.4` (Armored · 874 · 80 sn) |
| 5 | Drippler Crippler Melee *(Melee)* | `86.9` | `88.4` | `87.7` (Menacing · 914 · 60 sn) | `85.2` (Armored · 858 · 81 sn) |

**Eternity #1: Durendal + Sanguine Summoner** (Summoner) · `89.6` puan · `Menacing` · ~1411 DPS · ~39 sn

- **Kolaylık:** `4.5/5` · orta menzil · biraz yaklaşman gerekir
- **Silah:** `Durendal` · **destek:** `Sanguine Staff`, `Golden Shower`
- **Zırh:** `Spider Armor`
- **Aksesuarlar (6):** `Gelic Wings`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Fossil Enchantment`, `Star Veil`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Scaly Truffle` (`-8.2` puan).
- Karma (`88.1` · kolaylık `4.5`): `Daedalus Stormbow` (`Holy Arrows`) + `Sanguine Staff`, `Golden Shower` · `Hallowed Armor`
- Ranged (`88.0` · kolaylık `4.5`): `Super Star Shooter` + `Golden Shower`, `Sanguine Staff` · `Hallowed Armor`
- Magic (`87.8` · kolaylık `4.5`): `Meteor Staff` + `Golden Shower`, `Sanguine Staff` · `Hallowed Armor`
- Melee (`87.7` · kolaylık `4.0`): `Drippler Crippler` + `Golden Shower`, `Sanguine Staff` · `Hallowed Armor`
- **Masochist #1:** Durendal + Sanguine Summoner (`88.1` · `Armored`): **`Spider Armor`** · `Gelic Wings`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Crimson Enchantment`, `Star Veil`, `Ankh Shield`
- **Expert #1:** Durendal + Sanguine Summoner (`90.1` · `Warding`): **`Spider Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Shield of Cthulhu`, `Fossil Enchantment`, `Star Veil`, `Ankh Shield`
- **Classic #1:** Durendal + Sanguine Summoner (`88.7` · `Warding`): **`Spider Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Fossil Enchantment`, `Star Veil`, `Ankh Shield`

**Taktik (Eternity):**

- **Sıra:** kolları boş ver, kafaya vur. [G]
- **Kaçış:** ikinci kol takımı çıkınca savuruşlar önceden belli olur; izleyip boşluğa geç. [G]
- **Dikkat:** her isabet savunmanı siler. 300 pikselden yakındayken senden uzaklaşır, yakın silah boşa sallar. [K]

**Kestikten sonra (Eternity):**

- **Al:** `Refractor Blaster`. Düşmezse tekrar kes, Twins ve Lifelight'ta en iyi silahlardan.
- **Al:** `Reinforced Plating`. `Dubious Circuitry` parçası; o zamana kadar takabilirsin.
- **Sakla:** 5 `Soul of Fright`. Twins sonrası `Dubious Circuitry` ister.
- **Sıradaki, The Twins:** `Hallowed Armor` ile gir. Canları ortak, hangisi rahatsa ona vur.

### #16. The Twins *(HM, Mech #3)*

- HP: Classic `43,000` · Expert `64,500` · Eternity `60,000` · Masochist `76,500`
- Savunma: vanilla `18` / Eternity `22` · DR: `0%` / `10%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Refractor Blaster Mage *(Magic)* | `86.6` | `88.2` | `89.7` (Warding · 1066 · 56 sn) | `89.2` (Warding · 1078 · 71 sn) |
| 2 | Durendal + Sanguine Summoner *(Summoner)* | `87.2` | `88.6` | `89.3` (Warding · 1137 · 53 sn) | `89.2` (Warding · 1152 · 66 sn) |
| 3 | Daedalus Stormbow + Sanguine Hibrit *(Karma)* | `86.5` | `88.1` | `88.5` (Warding/Menacing · 862 · 70 sn) | `87.1` (Menacing · 966 · 79 sn) |
| 4 | Super Star Shooter Ranger *(Ranged)* | `85.5` | `86.3` | `88.4` (Menacing · 926 · 65 sn) | `86.8` (Menacing · 943 · 81 sn) |
| 5 | Drippler Crippler Melee *(Melee)* | `85.1` | `84.4` | `88.0` (Menacing · 831 · 72 sn) | `85.2` (Menacing · 846 · 90 sn) |

**Eternity #1: Refractor Blaster Mage** (Magic) · `89.7` puan · `Warding` · ~1066 DPS · ~56 sn

≈ **Yakın seçenekler:** Summoner. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Refractor Blaster` · **destek:** `Golden Shower`, `Sanguine Staff`
- **Zırh:** `Hallowed Armor`
- **Aksesuarlar (6):** `Gelic Wings`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Fossil Enchantment`, `Ankh Shield`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Scaly Truffle` (`-5.7` puan).
- Summoner (`89.3` · kolaylık `4.5`): `Durendal` + `Sanguine Staff`, `Golden Shower` · `Spider Armor`
- Karma (`88.5` · kolaylık `4.5`): `Daedalus Stormbow` (`Holy Arrows`) + `Sanguine Staff`, `Golden Shower` · `Hallowed Armor`
- Ranged (`88.4` · kolaylık `4.5`): `Super Star Shooter` + `Golden Shower`, `Sanguine Staff` · `Hallowed Armor`
- Melee (`88.0` · kolaylık `4.0`): `Drippler Crippler` + `Golden Shower`, `Sanguine Staff` · `Hallowed Armor`
- **Masochist #1:** Durendal + Sanguine Summoner (`89.2` · `Warding`): **`Spider Armor`** · `Gelic Wings`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Fossil Enchantment`, `Star Veil`, `Biotonic`
- **Expert #1:** Durendal + Sanguine Summoner (`88.6` · `Menacing`): **`Spider Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Shield of Cthulhu`, `Fossil Enchantment`, `Star Veil`, `Ankh Shield`
- **Classic #1:** Durendal + Sanguine Summoner (`87.2` · `Warding`): **`Spider Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Fossil Enchantment`, `Star Veil`, `Ankh Shield`

**Taktik (Eternity):**

- **Yer:** mesafeni koru, dash'lere hep çapraz açıyla git. [G]
- **Sıra:** canları ortaktır; önce birini öldürmeye çalışma, hangisi rahatsa ona vur. [K]
- **Kaçış:** büyük lazerde ışının arkasında başla, daha az dönersin. [G]

**Kestikten sonra (Eternity):**

- **İlk iş:** `Fused Lens` düşünce `Dubious Circuitry` yap: üç Mech parçası + 10 `Hallowed Bar` + üç ruhtan 5'er + 10 `Deviating Energy`.
- **Yap:** `Pickaxe Axe` ile Jungle'da `Chlorophyte` kaz. Melee isen `Turtle Armor` ve `True Excalibur`, Ranged isen `Chlorophyte Shotbow`.
- **Yap:** `Pure Heart`: `Rotting Heart` + `Gutted Heart` + `Gelic Wings` + `Pungent Eyeball` + 12 `Chlorophyte Bar` + 50 `Green Solution` + 10 enerji.
- **Sıradaki, Lifelight:** Hallow'da gündüz geçer, açık bir arena kur.

### #17. Lifelight *(HM, Post-3-Mech)*

- HP: Classic `48,000` · Expert `96,000` · Eternity `96,000` · Masochist `144,000`
- Savunma: vanilla `28` / Eternity `28` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Durendal + Sanguine Summoner *(Summoner)* | `86.1` | `83.8` | `86.8` (Warding/Menacing · 1307 · 74 sn) | `77.2` (Armored · 1278 · 113 sn) |
| 2 | Refractor Blaster Mage *(Magic)* | `86.5` | `84.1` | `86.1` (Warding/Menacing · 1220 · 79 sn) | `83.1` (Menacing · 1529 · 94 sn) |
| 3 | True Excalibur Melee *(Melee)* | `86.2` | `83.4` | `85.9` (Warding/Menacing · 1250 · 77 sn) | `81.9` (Lucky/Menacing · 1399 · 103 sn) |
| 4 | Daedalus Stormbow Ranger *(Ranged)* | `86.4` | `83.8` | `84.1` (Menacing · 1116 · 86 sn) | `77.9` (Warding · 1048 · 137 sn) |
| 5 | True Night's Edge + Sanguine Hibrit *(Karma)* | `85.5` | `80.2` | `83.0` (Warding/Menacing · 1010 · 95 sn) | `79.2` (Lucky/Menacing · 1131 · 127 sn) |

**Eternity #1: Durendal + Sanguine Summoner** (Summoner) · `86.8` puan · `Warding/Menacing` · ~1307 DPS · ~74 sn

≈ **Yakın seçenekler:** Magic, Melee. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · orta menzil · biraz yaklaşman gerekir
- **Silah:** `Durendal` · **destek:** `Sanguine Staff`, `Golden Shower`
- **Zırh:** `Spider Armor`
- **Aksesuarlar (6):** `Gelic Wings`, `Terraspark Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Crimson Enchantment`, `Star Veil`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Scaly Truffle` (`-14.3` puan).
- Magic (`86.1` · kolaylık `3.5`): `Refractor Blaster` + `Golden Shower`, `Sanguine Staff` · `Hallowed Armor`
- Melee (`85.9` · kolaylık `3.5`): `True Excalibur` + `Golden Shower`, `Sanguine Staff` · `Turtle Armor`
- Ranged (`84.1` · kolaylık `3.5`): `Daedalus Stormbow` (`Holy Arrows`) + `Golden Shower`, `Sanguine Staff` · `Adamantite Armor`
- Karma (`83.0` · kolaylık `4.0`): `True Night's Edge` + `Sanguine Staff`, `Golden Shower` · `Turtle Armor`
- **Masochist #1:** Refractor Blaster Mage (`83.1` · `Menacing`): **`Adamantite Armor`** · `Gelic Wings`, `Terraspark Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Crimson Enchantment`, `Biotonic`, `Star Veil`
- **Expert #1:** Refractor Blaster Mage (`84.1` · `Menacing`): **`Adamantite Armor`** · `Butterfly Wings`, `Terraspark Boots`, `Shield of Cthulhu`, `Crimson Enchantment`, `Ankh Shield`, `Star Veil`
- **Classic #1:** Refractor Blaster Mage (`86.5` · `Menacing`): **`Hallowed Armor`** · `Butterfly Wings`, `Aeolus Boots`, `Fossil Enchantment`, `Ankh Shield`, `Star Veil`

**Taktik (Eternity):**

- **Yer:** uzak durma, ışınları uzaktakini cezalandırır. [G]
- **Kaçış:** art arda nişanlı dash'lerde Spazmatism gibi çapraz kaç; mızrak atışında güvenli boşluklar var. [G]

**Kestikten sonra (Eternity):**

- **Al:** sınıf silahlarından biri düşer.
- **Al:** `Life Revitalizer`. Her yerde doğma noktası ayarlar; Plantera arenasında kullan.
- **Sıradaki, Plantera:** Underground Jungle'da büyük bir boşluk aç, `Plantera's Bulb`'ı arenanın yanında bul.

### #18. Plantera *(HM, Mid-HM Gate)*

- HP: Classic `30,000` · Expert `42,000` · Eternity `84,000` · Masochist `107,100`
- Savunma: vanilla `24` / Eternity `24` · DR: `0%` / `11%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Refractor Blaster Mage *(Magic)* | `88.3` | `89.1` | `82.9` (Warding · 1172 · 72 sn) | `74.3` (Warding/Menacing · 1418 · 76 sn) |
| 2 | Durendal + Sanguine Summoner *(Summoner)* | `88.7` | `88.8` | `79.2` (Warding · 1109 · 76 sn) | `71.4` (Menacing · 1445 · 74 sn) |
| 3 | True Night's Edge + Sanguine Hibrit *(Karma)* | `87.5` | `88.6` | `79.2` (Warding · 740 · 114 sn) | `72.0` (Warding · 872 · 123 sn) |
| 4 | True Excalibur Melee *(Melee)* | `88.1` | `89.2` | `78.6` (Warding · 1060 · 79 sn) | `77.0` (Warding · 1072 · 100 sn) |
| 5 | Daedalus Stormbow Ranger *(Ranged)* | `88.3` | `89.1` | `76.5` (Warding · 642 · 131 sn) | `67.9` (Lucky/Menacing · 1150 · 93 sn) |

**Eternity #1: Refractor Blaster Mage** (Magic) · `82.9` puan · `Warding` · ~1172 DPS · ~72 sn

≈ **Yakın seçenekler:** Summoner, Karma, Melee. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Refractor Blaster` · **destek:** `Golden Shower`, `Sanguine Staff`
- **Zırh:** `Adamantite Armor`
- **Aksesuarlar (6):** `Gelic Wings`, `Terraspark Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Crimson Enchantment`, `Star Veil`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Scaly Truffle` (`-14.6` puan).
- Summoner (`79.2` · kolaylık `4.5`): `Durendal` + `Sanguine Staff`, `Golden Shower` · `Spider Armor`
- Karma (`79.2` · kolaylık `4.0`): `True Night's Edge` + `Sanguine Staff`, `Golden Shower` · `Turtle Armor`
- Melee (`78.6` · kolaylık `3.0`): `True Excalibur` + `Golden Shower`, `Sanguine Staff` · `Turtle Armor`
- Ranged (`76.5` · kolaylık `4.5`): `Daedalus Stormbow` (`Holy Arrows`) + `Golden Shower`, `Sanguine Staff` · `Turtle Armor`
- **Masochist #1:** True Excalibur Melee (`77.0` · `Warding`): **`Turtle Armor`** · `Gelic Wings`, `Terraspark Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Crimson Enchantment`, `Fire Gauntlet`, `Star Veil` · **En rahat:** Refractor Blaster Mage
- **Expert #1:** True Excalibur Melee (`89.2` · `Warding`): **`Turtle Armor`** · `Butterfly Wings`, `Aeolus Boots`, `Shield of Cthulhu`, `Fossil Enchantment`, `Fire Gauntlet`, `Ankh Shield` · **En rahat:** Daedalus Stormbow Ranger
- **Classic #1:** Durendal + Sanguine Summoner (`88.7` · `Warding`): **`Spider Armor`** · `Butterfly Wings`, `Aeolus Boots`, `Fossil Enchantment`, `Ankh Shield`, `Stinger Necklace`

**Taktik (Eternity):**

- **Yer:** etrafında daire çiz. Dikenli sarmaşık çıkınca açılıp uzaktan kıvrıl. [G]
- **Dikkat:** yaprak halkası mermini tutar; delici ya da güdümlü silah işini kolaylaştırır. [G]

**Kestikten sonra (Eternity):**

- **Al:** `Magical Bulb` (zehir bağışıklığı, `Verdant Doomsayer Mask` parçası), ayrıca 200 `Chlorophyte Ore` ve 3 `Life Fruit`.
- **Yap:** Dungeon'a dön: `Ectoplasm` ile `Spectre Armor`, ayrıca `Tabi` ve `Black Belt`'ten `Master Ninja Gear`.
- **Yap:** Solar Eclipse'te `Terra Blade` parçasını; Pumpkin Moon'da `Spooky Armor`, `Dark Harvest`; Frost Moon'da `Snowman Cannon` ve `Razorpine` topla.
- **Sakla:** Pumpking'den `Pumpking's Cape`, Ice Queen'den `Ice Queen's Tiara` (ikisi de %20). `Mark of the Master` ister.
- **Sıradaki, Golem:** Jungle Temple'a gir, sunağa yaklaş (Eternity'de `Lihzahrd Blessing` almadan tuzak sökülmez), sonra tuzakları sök. `Lihzahrd Power Cell` topla.

### #19. Golem *(HM, Post-Plantera)*

- HP: Classic `60,000` · Expert `90,000` · Eternity `160,788` · Masochist `204,993`
- Savunma: vanilla `24` / Eternity `24` · DR: `0%` / `10%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Snowman Cannon Ranger *(Ranged)* | `90.6` | `89.1` | `89.9` (Warding · 2748 · 58 sn) | `89.1` (Warding · 2753 · 74 sn) |
| 2 | Dark Harvest + Raven Summoner *(Summoner)* | `90.6` | `89.1` | `89.4` (Warding · 3164 · 51 sn) | `89.2` (Warding · 3183 · 64 sn) |
| 3 | Terra Blade Melee *(Melee)* | `88.9` | `87.6` | `88.8` (Menacing · 2692 · 60 sn) | `88.2` (Menacing · 2772 · 74 sn) |
| 4 | True Excalibur + Raven Hibrit *(Karma)* | `87.3` | `85.6` | `82.5` (Menacing · 1466 · 110 sn) | `79.7` (Warding/Menacing · 1613 · 127 sn) |
| 5 | Refractor Blaster Mage *(Magic)* | `86.5` | `84.8` | `81.7` (Menacing · 1859 · 86 sn) | `78.6` (Warding/Menacing · 1834 · 112 sn) |

**Eternity #1: Snowman Cannon Ranger** (Ranged) · `89.9` puan · `Warding` · ~2748 DPS · ~58 sn

≈ **Yakın seçenekler:** Summoner, Melee. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `Snowman Cannon` (`Rocket III`) · **destek:** `Raven Staff`
- **Zırh:** `Shroomite Armor`
- **Aksesuarlar (6):** `Gelic Wings`, `Master Ninja Gear`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Spectre Enchantment`, `Dubious Circuitry`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Ancient Horn` (`-8.3` puan). Bu bossa yakınken uçan binekten düşersin, yalnız yürüyen binek işe yarar.
- Summoner (`89.4` · kolaylık `4.5`): `Dark Harvest` + `Raven Staff` · `Spooky Armor`
- Melee (`88.8` · kolaylık `4.0`): `Terra Blade` + `Raven Staff` · `Turtle Armor`
- Karma (`82.5` · kolaylık `3.5`): `True Excalibur` + `Raven Staff` · `Turtle Armor`
- Magic (`81.7` · kolaylık `4.5`): `Refractor Blaster` + `Raven Staff` · `Adamantite Armor`
- **Masochist #1:** Dark Harvest + Raven Summoner (`89.2` · `Warding`): **`Spooky Armor`** · `Gelic Wings`, `Master Ninja Gear`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Spectre Enchantment`, `Dubious Circuitry`, `Star Veil`
- **Expert #1:** Dark Harvest + Raven Summoner (`89.1` · `Warding`): **`Spooky Armor`** · `Spooky Wings`, `Master Ninja Gear`, `Spectre Enchantment`, `Ankh Shield`, `Star Veil`, `Frozen Shield`
- **Classic #1:** Dark Harvest + Raven Summoner (`90.6` · `Warding`): **`Spooky Armor`** · `Spooky Wings`, `Master Ninja Gear`, `Spectre Enchantment`, `Ankh Shield`, `Star Veil`

**Taktik (Eternity):**

- **Yer:** kafa ayrılınca ona 350 pikselden yakın durursan normal atışları durur (Masochist hariç). [K]
- **Kaçış:** saldırılarının bir kısmı zıplayıp inişine bağlı; inişi bekle. [G]
- **Dikkat:** isabetleri savunmanı siler, bağışıklık veren eşya tak. Yakınında platformda duramazsın, kanca çalışmaz. [G][K]

**Kestikten sonra (Eternity):**

- **Al:** `Lihzahrd Treasure Box`. `Verdant Doomsayer Mask` parçası; o zamana kadar takabilirsin.
- **Yap:** `Beetle Husk` ile `Beetle Armor`. Gaia için 12 `Beetle Husk` ayır.
- **Yap:** Martian Madness'i bitir (`Xeno Staff`, `Influx Waver`).
- **Sakla:** uçan dairenin düşürdüğü `Saucer Control Console` (%20), `Mark of the Master` ister.
- **Sıradaki, Betsy:** Old One's Army 3. seviye. Kristalin çevresini düz ve açık bırak.

### #20. Betsy *(HM, Post-Golem (OOA T3))*

- HP: Classic `50,000` · Expert `75,000` · Eternity `75,000` · Masochist `95,625`
- Savunma: vanilla `38` / Eternity `38` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Dark Harvest + Raven Summoner *(Summoner)* | `91.4` | `91.1` | `93.6` (Warding · 3268 · 23 sn) | `92.9` (Warding · 3272 · 29 sn) |
| 2 | Snowman Cannon Ranger *(Ranged)* | `91.0` | `90.4` | `93.1` (Warding · 2287 · 33 sn) | `92.3` (Warding · 2296 · 42 sn) |
| 3 | Terra Blade Melee *(Melee)* | `89.1` | `88.6` | `91.3` (Warding · 1568 · 48 sn) | `90.6` (Menacing · 1934 · 50 sn) |
| 4 | Chain Gun + Raven Hibrit *(Karma)* | `88.8` | `88.1` | `90.9` (Menacing · 1589 · 47 sn) | `90.1` (Menacing · 1645 · 58 sn) |
| 5 | Laser Machinegun Mage *(Magic)* | `88.6` | `86.4` | `88.1` (Warding · 1227 · 61 sn) | `87.2` (Warding · 1618 · 59 sn) |

**Eternity #1: Dark Harvest + Raven Summoner** (Summoner) · `93.6` puan · `Warding` · ~3268 DPS · ~23 sn

≈ **Yakın seçenekler:** Ranged. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · orta menzil · biraz yaklaşman gerekir
- **Silah:** `Dark Harvest` · **destek:** `Raven Staff`, `Golden Shower`
- **Zırh:** `Spooky Armor`
- **Aksesuarlar (6):** `Spooky Wings`, `Master Ninja Gear`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Spectre Enchantment`, `Ankh Shield`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Witch's Broom` (`-1.1` puan).
- Ranged (`93.1` · kolaylık `5.0`): `Snowman Cannon` (`Rocket III`) + `Raven Staff`, `Golden Shower` · `Shroomite Armor`
- Melee (`91.3` · kolaylık `4.0`): `Terra Blade` + `Raven Staff`, `Golden Shower` · `Beetle Armor`
- Karma (`90.9` · kolaylık `5.0`): `Chain Gun` (`Chlorophyte Bullets`) + `Raven Staff`, `Golden Shower` · `Shroomite Armor`
- Magic (`88.1` · kolaylık `4.5`): `Laser Machinegun` + `Raven Staff`, `Golden Shower` · `Beetle Armor`
- **Masochist #1:** Dark Harvest + Raven Summoner (`92.9` · `Warding`): **`Spooky Armor`** · `Spooky Wings`, `Master Ninja Gear`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Spectre Enchantment`, `Ankh Shield`, `Star Veil`
- **Expert #1:** Dark Harvest + Raven Summoner (`91.1` · `Warding`): **`Spooky Armor`** · `Spooky Wings`, `Valhalla Knight Enchantment`, `Spectre Enchantment`, `Ankh Shield`, `Star Veil`, `Frozen Shield` · binek `Witch's Broom`
- **Classic #1:** Dark Harvest + Raven Summoner (`91.4` · `Warding`): **`Spooky Armor`** · `Spooky Wings`, `Valhalla Knight Enchantment`, `Spectre Enchantment`, `Ankh Shield`, `Star Veil` · binek `Cosmic Car Key`

**Taktik (Eternity):**

- **Yer:** Betsy'yi üstüne çek. Kristali hedeflerken hiç hasar almaz (son faz hariç). [K]
- **Dikkat:** önce nöbetçileri kur, küçük düşmanları alan hasarıyla temizle. [G]

**Kestikten sonra (Eternity):**

- **Al:** `Betsy's Wrath`. Hangi sınıf olursan ol yanında taşı, bossun savunmasını kırar.
- **Al:** `Betsy's Heart`. Ateşli dash verir, hemen tak; sonra `Mark of the Master`'a girer.
- **Al:** `Betsy's Wings` düşene kadar tekrar kesmeye değer.
- **Sıradaki, Duke Fishron:** yer altı mantar biyomundan `Truffle Worm` yakala, okyanusta uzun platform kur.

### #21. Duke Fishron *(HM, Late HM)*

- HP: Classic `60,000` · Expert `78,000` · Eternity `143,000` · Masochist `182,325`
- Savunma: vanilla `45` / Eternity `45` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Dark Harvest + Raven Summoner *(Summoner)* | `91.2` | `91.3` | `86.5` (Armored · 3358 · 43 sn) | `79.6` (Armored · 3362 · 54 sn) |
| 2 | Snowman Cannon Ranger *(Ranged)* | `90.7` | `90.9` | `85.6` (Warding/Menacing · 1833 · 78 sn) | `76.7` (Armored · 2344 · 78 sn) |
| 3 | Terra Blade Melee *(Melee)* | `88.7` | `89.1` | `84.1` (Warding/Menacing · 1822 · 78 sn) | `73.7` (Armored · 1616 · 113 sn) |
| 4 | Influx Waver + Raven Hibrit *(Karma)* | `88.3` | `88.6` | `81.3` (Armored · 1425 · 100 sn) | `69.7` (Armored · 1367 · 133 sn) |
| 5 | Laser Machinegun Mage *(Magic)* | `87.9` | `88.4` | `74.4` (Armored · 972 · 147 sn) | `62.1` (Menacing · 1702 · 107 sn) |

**Eternity #1: Dark Harvest + Raven Summoner** (Summoner) · `86.5` puan · `Armored` · ~3358 DPS · ~43 sn

≈ **Yakın seçenekler:** Ranged, Melee. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.0/5` · orta menzil · biraz yaklaşman gerekir
- **En rahat:** Snowman Cannon Ranger (Ranged) · kolaylık `5.0/5` · `85.6` puan
- **Silah:** `Dark Harvest` · **destek:** `Raven Staff`, `Betsy's Wrath`
- **Zırh:** `Spooky Armor`
- **Aksesuarlar (6):** `Betsy's Wings`, `Master Ninja Gear`, `Supreme Deathbringer Fairy`, `Star Veil`, `Spectre Enchantment`, `Sparkling Adoration`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Witch's Broom` (`-4.1` puan).
- Ranged (`85.6` · kolaylık `5.0`): `Snowman Cannon` (`Rocket III`) + `Betsy's Wrath`, `Raven Staff` · `Beetle Armor`
- Melee (`84.1` · kolaylık `3.5`): `Terra Blade` + `Betsy's Wrath`, `Raven Staff` · `Beetle Armor`
- Karma (`81.3` · kolaylık `4.5`): `Influx Waver` + `Raven Staff`, `Betsy's Wrath` · `Beetle Armor`
- Magic (`74.4` · kolaylık `4.5`): `Laser Machinegun` + `Betsy's Wrath`, `Raven Staff` · `Beetle Armor`
- **Masochist #1:** Dark Harvest + Raven Summoner (`79.6` · `Armored`): **`Spooky Armor`** · `Butterfly Wings`, `Biotonic`, `Supreme Deathbringer Fairy`, `Star Veil`, `Spectre Enchantment`, `Sparkling Adoration`, `Master Ninja Gear` · **En rahat:** Snowman Cannon Ranger
- **Expert #1:** Dark Harvest + Raven Summoner (`91.3` · `Warding`): **`Spooky Armor`** · `Betsy's Wings`, `Valhalla Knight Enchantment`, `Star Veil`, `Spectre Enchantment`, `Ankh Shield`, `Celestial Shell` · binek `Witch's Broom`
- **Classic #1:** Dark Harvest + Raven Summoner (`91.2` · `Warding`): **`Spooky Armor`** · `Betsy's Wings`, `Master Ninja Gear`, `Ankh Shield`, `Spectre Enchantment`, `Cross Necklace`

**Taktik (Eternity):**

- **Yer:** okyanusta çok büyük bir daire çiz; uzakta durmanın cezası yok. [G]
- **Kaçış:** can azalınca sıra hep aynı: bir dash, iki dash, üç hızlı dash. [G]

**Kestikten sonra (Eternity):**

- **Al:** `Mutant Antibodies`. Elindeki silahın sınıfına +%25 hasar verir, hemen tak. `Mutant's Credit Card`'ı da kullan, `Mutant` %30 daha ucuz satar.
- **Al:** Magic isen `Razorblade Typhoon`, Ranged isen `Tsunami` gelene kadar tekrar kes.
- **Sıradaki, Empress of Light:** gece Hallow'da `Prismatic Lacewing` yakala ve öldür. Gündüze sarkarsa çok daha sert vurur.

### #22. Empress of Light *(HM, Late HM)*

- HP: Classic `70,000` · Expert `98,000` · Eternity `127,400` · Masochist `162,435`
- Savunma: vanilla `50` / Eternity `50` · DR: `0%` / `20%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Dark Harvest + Raven Summoner *(Summoner)* | `91.1` | `91.1` | `90.1` (Armored · 2602 · 49 sn) | `88.5` (Armored · 2606 · 62 sn) |
| 2 | Snowman Cannon Ranger *(Ranged)* | `90.6` | `90.6` | `88.1` (Armored · 1506 · 85 sn) | `82.0` (Armored · 1280 · 127 sn) |
| 3 | Terra Blade Melee *(Melee)* | `87.9` | `88.6` | `87.6` (Menacing · 1567 · 81 sn) | `85.4` (Menacing · 1781 · 91 sn) |
| 4 | Tsunami + Raven Hibrit *(Karma)* | `88.1` | `88.2` | `86.4` (Warding/Menacing · 1554 · 82 sn) | `80.8` (Armored · 1286 · 126 sn) |
| 5 | Laser Machinegun Mage *(Magic)* | `87.6` | `87.8` | `80.3` (Armored · 938 · 136 sn) | `75.9` (Armored · 766 · 212 sn) |

**Eternity #1: Dark Harvest + Raven Summoner** (Summoner) · `90.1` puan · `Armored` · ~2602 DPS · ~49 sn

- **Kolaylık:** `4.5/5` · orta menzil · biraz yaklaşman gerekir
- **Silah:** `Dark Harvest` · **destek:** `Raven Staff`, `Betsy's Wrath`
- **Zırh:** `Spooky Armor`
- **Aksesuarlar (6):** `Betsy's Wings`, `Master Ninja Gear`, `Supreme Deathbringer Fairy`, `Star Veil`, `Spectre Enchantment`, `Sparkling Adoration`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Witch's Broom` (`-1.6` puan).
- Ranged (`88.1` · kolaylık `5.0`): `Snowman Cannon` (`Rocket III`) + `Betsy's Wrath`, `Raven Staff` · `Shroomite Armor`
- Melee (`87.6` · kolaylık `4.0`): `Terra Blade` + `Betsy's Wrath`, `Raven Staff` · `Beetle Armor`
- Karma (`86.4` · kolaylık `4.5`): `Tsunami` (`Holy Arrows`) + `Raven Staff`, `Betsy's Wrath` · `Shroomite Armor`
- Magic (`80.3` · kolaylık `4.5`): `Laser Machinegun` + `Betsy's Wrath`, `Raven Staff` · `Hallowed Armor`
- **Masochist #1:** Dark Harvest + Raven Summoner (`88.5` · `Armored`): **`Spooky Armor`** · `Butterfly Wings`, `Biotonic`, `Supreme Deathbringer Fairy`, `Star Veil`, `Spectre Enchantment`, `Sparkling Adoration`, `Master Ninja Gear`
- **Expert #1:** Dark Harvest + Raven Summoner (`91.1` · `Warding`): **`Spooky Armor`** · `Fishron Wings`, `Valhalla Knight Enchantment`, `Star Veil`, `Spectre Enchantment`, `Ankh Shield`, `Celestial Shell` · binek `Witch's Broom`
- **Classic #1:** Dark Harvest + Raven Summoner (`91.1` · `Warding`): **`Spooky Armor`** · `Fishron Wings`, `Master Ninja Gear`, `Ankh Shield`, `Spectre Enchantment`, `Cross Necklace`

**Taktik (Eternity):**

- **Yer:** yatay hız önemli; kanat süzülmesi ya da binek kullan. Gövdesi yalnızca dash'te vurur. [G][K]
- **Kaçış:** iki sıra kılıç gelince önce birinden, sonra ötekinden geç. [G]

**Kestikten sonra (Eternity):**

- **Al:** `Precision Seal`. Hitbox'ını küçültür; `Mark of the Master` parçası.
- **Al:** `Soaring Insignia`. Uçuşun bitmez.
- **Al:** `Kaleidoscope`. Güveniyorsan bir kez de gündüz kes, `Terraprisma` düşer ve oyun sonuna kadar kullanılır.
- **Sıradaki, Lunatic Cultist:** Dungeon girişindeki dört tarikatçıyı öldür. Çevreyi önceden aç.

### #23. Lunatic Cultist *(HM, Pre-Pillars)*

- HP: Classic `32,000` · Expert `48,000` · Eternity `112,000` · Masochist `142,800`
- Savunma: vanilla `42` / Eternity `42` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Kaleidoscope + Terraprisma Summoner *(Summoner)* | `93.6` | `92.9` | `92.7` (Armored · 6226 · 18 sn) | `92.2` (Armored · 6126 · 23 sn) |
| 2 | Snowman Cannon Ranger *(Ranged)* | `93.0` | `92.3` | `89.8` (Armored · 2550 · 44 sn) | `89.1` (Warding · 2016 · 71 sn) |
| 3 | Terra Blade Melee *(Melee)* | `91.0` | `90.8` | `88.4` (Warding · 1838 · 61 sn) | `87.7` (Warding · 2033 · 70 sn) |
| 4 | Influx Waver + Terraprisma Hibrit *(Karma)* | `90.6` | `90.4` | `87.8` (Warding · 1583 · 71 sn) | `85.9` (Warding/Menacing · 1914 · 75 sn) |
| 5 | Razorblade Typhoon Mage *(Magic)* | `91.5` | `91.1` | `84.6` (Menacing · 1208 · 93 sn) | `80.3` (Warding · 1069 · 134 sn) |

**Eternity #1: Kaleidoscope + Terraprisma Summoner** (Summoner) · `92.7` puan · `Armored` · ~6226 DPS · ~18 sn

- **Kolaylık:** `4.5/5` · orta menzil · biraz yaklaşman gerekir
- **Silah:** `Kaleidoscope` · **destek:** `Terraprisma`, `Betsy's Wrath`
- **Zırh:** `Spooky Armor`
- **Aksesuarlar (6):** `Empress Wings`, `Betsy's Heart`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Spectre Enchantment`, `Biotonic`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Witch's Broom` (`-1.1` puan). Sütun saldırısı değerse binekten düşersin.
- Ranged (`89.8` · kolaylık `5.0`): `Snowman Cannon` (`Rocket III`) + `Betsy's Wrath`, `Terraprisma` · `Shroomite Armor`
- Melee (`88.4` · kolaylık `4.0`): `Terra Blade` + `Betsy's Wrath`, `Terraprisma` · `Beetle Armor`
- Karma (`87.8` · kolaylık `4.5`): `Influx Waver` + `Terraprisma`, `Betsy's Wrath` · `Beetle Armor`
- Magic (`84.6` · kolaylık `5.0`): `Razorblade Typhoon` + `Betsy's Wrath`, `Terraprisma` · `Beetle Armor`
- **Masochist #1:** Kaleidoscope + Terraprisma Summoner (`92.2` · `Armored`): **`Spooky Armor`** · `Gelic Wings`, `Biotonic`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Spectre Enchantment`, `Star Veil`, `Master Ninja Gear`
- **Expert #1:** Kaleidoscope + Terraprisma Summoner (`92.9` · `Warding`): **`Spooky Armor`** · `Empress Wings`, `Master Ninja Gear`, `Spectre Enchantment`, `Ankh Shield`, `Cross Necklace`, `Celestial Shell`
- **Classic #1:** Kaleidoscope + Terraprisma Summoner (`93.6` · `Warding`): **`Spooky Armor`** · `Empress Wings`, `Master Ninja Gear`, `Spectre Enchantment`, `Ankh Shield`, `Cross Necklace`

**Taktik (Eternity):**

- **Sıra:** klonlar aynı saldırıyı yapar ama yalnızca gerçek olan hasar alır, ona vur. [G]
- **Dikkat:** güdümlü mermi klona kaçabilir; gerçeği gözünle izle.

**Kestikten sonra (Eternity):**

- **İlk iş:** `Mutant's Pact`'i kullan. Kalıcı +1 slot verir, içine yalnızca Enchantment, Force veya Soul girer.
- **Yap:** `Ancient Manipulator`'u kur ve dört sütunu kes. Her sütundan bir silah yapacak kadar parça topla.
- **Yap:** `Gaia Armor`: 12 `Beetle Husk`, 20 `Shroomite Bar`, 20 `Spectre Bar`, 350 `Spooky Wood`.
- **Yap:** `Verdant Doomsayer Mask`: `Magical Bulb` + `Lihzahrd Treasure Box` + `Celestial Rune` + her sütundan 1 parça + 10 enerji.
- **Sıradaki, Moon Lord:** dördüncü sütundan sonra kendiliğinden gelir. Son sütunu kesmeden arenanı ve iksirlerini hazırla.

### #24. Moon Lord *(HM, HM Final (Post-Cultist))*

- HP: Classic `145,000` · Expert `217,500` · Eternity `468,000` · Masochist `596,700`
- Savunma: vanilla `50` / Eternity `58` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | 4 Sınıf Rotasyonu *(Karma)* | `90.7` | `88.9` | `86.1` (Armored · 4308 · 109 sn) | `80.5` (Armored · 4170 · 143 sn) |
| 2 | Kaleidoscope + Terraprisma Summoner *(Summoner)* | `92.2` | `90.4` | `86.1` (Armored · 4043 · 116 sn) | `77.0` (Armored · 4392 · 136 sn) |
| 3 | Solar Eruption Melee *(Melee)* | `88.5` | `86.7` | `70.5` (Menacing · 4452 · 105 sn) | `68.1` (Armored · 4529 · 132 sn) |
| 4 | Phantasm Ranger *(Ranged)* | `89.4` | `87.5` | `67.6` (Menacing · 4576 · 102 sn) | `64.4` (Menacing · 5392 · 111 sn) |
| 5 | Nebula Blaze Mage *(Magic)* | `89.6` | `87.4` | `62.8` (Menacing · 3252 · 144 sn) | `59.6` (Menacing · 3670 · 163 sn) |

**Eternity #1: 4 Sınıf Rotasyonu** (Karma) · `86.1` puan · `Armored` · ~4308 DPS · ~109 sn

≈ **Yakın seçenekler:** Summoner. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `3.0/5` · orta menzil · biraz yaklaşman gerekir, 4 silah arasında geçiş
- **En rahat:** Kaleidoscope + Terraprisma Summoner (Summoner) · kolaylık `4.5/5` · `86.1` puan
- **Silah:** `Solar Eruption` + `Phantasm` (`Holy Arrows`) + `Nebula Blaze` + `Kaleidoscope` · **destek:** `Terraprisma`, `Betsy's Wrath`
- **Zırh:** `Spooky Armor`
- **Aksesuarlar (7):** `Empress Wings`, `Master Ninja Gear`, `Supreme Deathbringer Fairy`, `Star Veil`, `Verdant Doomsayer Mask`, `Precision Seal`, `Spectre Enchantment`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Witch's Broom` (`-6.2` puan).
- Summoner (`86.1` · kolaylık `4.5`): `Kaleidoscope` + `Terraprisma`, `Betsy's Wrath` · `Spooky Armor`
- Melee (`70.5` · kolaylık `4.0`): `Solar Eruption` + `Betsy's Wrath`, `Terraprisma` · `Beetle Armor`
- Ranged (`67.6` · kolaylık `4.0`): `Phantasm` (`Holy Arrows`) + `Betsy's Wrath`, `Terraprisma` · `Gaia Armor`
- Magic (`62.8` · kolaylık `4.0`): `Nebula Blaze` + `Betsy's Wrath`, `Terraprisma` · `Gaia Armor`
- **Masochist #1:** 4 Sınıf Rotasyonu (`80.5` · `Armored`): **`Gaia Armor`** · `Gelic Wings`, `Celestial Shell`, `Supreme Deathbringer Fairy`, `Star Veil`, `Verdant Doomsayer Mask`, `Precision Seal`, `Master Ninja Gear`, `Hallowed Enchantment` · **En rahat:** Kaleidoscope + Terraprisma Summoner
- **Expert #1:** Kaleidoscope + Terraprisma Summoner (`90.4` · `Warding`): **`Spooky Armor`** · `Empress Wings`, `Master Ninja Gear`, `Star Veil`, `Papyrus Scarab`, `Spectre Enchantment`, `Ankh Shield`
- **Classic #1:** Kaleidoscope + Terraprisma Summoner (`92.2` · `Warding`): **`Spooky Armor`** · `Empress Wings`, `Master Ninja Gear`, `Ankh Shield`, `Celestial Shell`, `Spectre Enchantment`

**Taktik (Eternity):**

- **Sıra:** çağırdığı sınıfın silahı +%75 vurur, ama tek silahla da kesilir. [K]
- **Kaçış:** gözlerin bakışı hangi saldırının geleceğini belli eder; ışından önce oraya bak. [G]

**Kestikten sonra (Eternity):**

- **Al:** `Chalice of the Moon` (envanterde de çalışır) ve 150 `Luminite`.
- **İlk iş:** 25 `Luminite Bar` ile `Luminite Omniforge`. Force'lar ve sınıf Soul'ları burada yapılır.
- **Yap:** kendi sınıfının Soul'u ve `Colossus Soul`; sütun zırhını da burada tamamla.
- **Yap:** `Mark of the Master`. `Chalice of the Moon` tarifte harcanır ama etkisi kalır.
- **Sıradaki, 8 Champion:** `Ancient Manipulator`'da `Sigil of Champions` yap. Hangi biyomda kullanırsan oranın Champion'ı gelir.

### #25. Champion of Timber *(Post-ML, Champion #1)*

- HP: Classic `100,000` · Expert `400,000` · Eternity `400,000` · Masochist `600,000`
- Savunma: vanilla `50` / Eternity `50` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Kaleidoscope + Terraprisma Summoner *(Summoner)* | `96.3` | `94.6` | `95.9` (Armored · 13631 · 29 sn) | `95.1` (Armored · 15341 · 39 sn) |
| 2 | Zenith + Terraprisma Hibrit *(Karma)* | `97.3` | `96.6` | `95.9` (Menacing · 10938 · 37 sn) | `95.3` (Armored · 12764 · 47 sn) |
| 3 | Star Wrath Melee *(Melee)* | `94.9` | `93.9` | `94.8` (Armored · 14988 · 27 sn) | `94.3` (Armored · 18562 · 32 sn) |
| 4 | Last Prism Mage *(Magic)* | `94.8` | `93.4` | `94.1` (Armored · 11912 · 34 sn) | `93.5` (Armored · 15248 · 39 sn) |
| 5 | S.D.M.G. Ranger *(Ranged)* | `95.1` | `92.5` | `93.5` (Menacing · 6804 · 59 sn) | `93.0` (Armored · 7882 · 76 sn) |

**Eternity #1: Kaleidoscope + Terraprisma Summoner** (Summoner) · `95.9` puan · `Armored` · ~13631 DPS · ~29 sn

≈ **Yakın seçenekler:** Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · orta menzil · biraz yaklaşman gerekir
- **Silah:** `Kaleidoscope` · **destek:** `Terraprisma`, `Betsy's Wrath`
- **Zırh:** `Stardust Armor`
- **Aksesuarlar (7):** `Force of Life`, `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Conjurist's Soul`, `Force of Spirit`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Shrimpy Truffle` (`-0.5` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Karma (`95.9` · kolaylık `5.0`): `Zenith` + `Terraprisma`, `Betsy's Wrath` · `Solar Flare Armor`
- Melee (`94.8` · kolaylık `4.5`): `Star Wrath` + `Terraprisma`, `Betsy's Wrath` · `Solar Flare Armor`
- Magic (`94.1` · kolaylık `4.5`): `Last Prism` + `Terraprisma`, `Betsy's Wrath` · `Nebula Armor`
- Ranged (`93.5` · kolaylık `5.0`): `S.D.M.G.` (`Luminite Bullets`) + `Terraprisma`, `Betsy's Wrath` · `Vortex Armor`
- **Masochist #1:** Zenith + Terraprisma Hibrit (`95.3` · `Armored`): **`Solar Flare Armor`** · `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Force of Nature`, `Force of Spirit`, `Berserker's Soul`, `Force of Life`
- **Expert #1:** Zenith + Terraprisma Hibrit (`96.6` · `Warding`): **`Solar Flare Armor`** · `Force of Life`, `Force of Earth`, `Colossus Soul`, `Supersonic Soul`, `Force of Nature`, `Force of Spirit`
- **Classic #1:** Zenith + Terraprisma Hibrit (`97.3` · `Warding`): **`Solar Flare Armor`** · `Force of Spirit`, `Force of Life`, `Colossus Soul`, `Supersonic Soul`, `Force of Earth`

**Taktik (Eternity):**

- **Yer:** zıplayıp üstüne iner ve indiği yerde patlama zinciri açar; altında durma. [K]
- **Dikkat:** saldırı turu kancayla biter, seni kendine çeker. [K]

**Kestikten sonra (Eternity):**

- **Al:** ağaç Enchantment'ları.
- **Yap:** eksik kalan varsa tekrar kes, sonra `Force of Timber`.
- **Sıradaki:** `Sigil of Champions`'ı başka bir biyomda kullan. Önce `Force of Life`, `Force of Nature` ve `Force of Spirit`'i hedefle, motorun en çok seçtikleri bunlar.

### #26. Champion of Terra *(Post-ML, Champion #2)*

- HP: Classic `115,000` · Expert `230,000` · Eternity `230,000` · Masochist `345,000`
- Savunma: vanilla `80` / Eternity `80` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Zenith + Terraprisma Hibrit *(Karma)* | `97.1` | `96.9` | `96.5` (Armored · 9326 · 25 sn) | `96.0` (Armored · 12307 · 28 sn) |
| 2 | Kaleidoscope + Terraprisma Summoner *(Summoner)* | `96.0` | `94.9` | `96.1` (Armored · 12708 · 18 sn) | `95.7` (Armored · 14421 · 24 sn) |
| 3 | Star Wrath Melee *(Melee)* | `94.8` | `94.2` | `95.0` (Armored · 14289 · 16 sn) | `94.7` (Armored · 16036 · 22 sn) |
| 4 | Last Prism Mage *(Magic)* | `94.6` | `94.0` | `94.4` (Armored · 10652 · 22 sn) | `94.0` (Armored · 12371 · 28 sn) |
| 5 | S.D.M.G. Ranger *(Ranged)* | `94.6` | `93.3` | `94.2` (Armored · 5648 · 41 sn) | `93.7` (Armored · 7348 · 47 sn) |

**Eternity #1: Zenith + Terraprisma Hibrit** (Karma) · `96.5` puan · `Armored` · ~9326 DPS · ~25 sn

≈ **Yakın seçenekler:** Summoner. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `Zenith` · **destek:** `Terraprisma`, `Betsy's Wrath`
- **Zırh:** `Solar Flare Armor`
- **Aksesuarlar (7):** `Force of Life`, `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Force of Nature`, `Force of Spirit`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Shrimpy Truffle` (`-0.4` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Summoner (`96.1` · kolaylık `4.5`): `Kaleidoscope` + `Terraprisma`, `Betsy's Wrath` · `Stardust Armor`
- Melee (`95.0` · kolaylık `4.5`): `Star Wrath` + `Terraprisma`, `Betsy's Wrath` · `Solar Flare Armor`
- Magic (`94.4` · kolaylık `4.5`): `Last Prism` + `Terraprisma`, `Betsy's Wrath` · `Nebula Armor`
- Ranged (`94.2` · kolaylık `5.0`): `S.D.M.G.` (`Luminite Bullets`) + `Terraprisma`, `Betsy's Wrath` · `Vortex Armor`
- **Masochist #1:** Zenith + Terraprisma Hibrit (`96.0` · `Armored`): **`Solar Flare Armor`** · `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Force of Nature`, `Force of Spirit`, `Berserker's Soul`, `Force of Life`
- **Expert #1:** Zenith + Terraprisma Hibrit (`96.9` · `Warding`): **`Solar Flare Armor`** · `Force of Life`, `Worm Scarf`, `Colossus Soul`, `Supersonic Soul`, `Force of Earth`, `Force of Spirit`
- **Classic #1:** Zenith + Terraprisma Hibrit (`97.1` · `Warding`): **`Solar Flare Armor`** · `Force of Spirit`, `Force of Life`, `Colossus Soul`, `Supersonic Soul`, `Force of Nature`

**Taktik (Eternity):**

- **Yer:** temas hasarı dardır: kafanın dibi ve segmentlerin tam ortası vurur. [K]
- **Kaçış:** hücumdan önce yaklaşık 45 tik titrer, o an yana kaç. Sonra tepeden çakma ve kıvrılma gelir. [K]

**Kestikten sonra (Eternity):**

- **Al:** maden Enchantment'ları (`Copper Enchantment`, `Tin Enchantment`, `Tungsten Enchantment` ve diğerleri).
- **Yap:** `Force of Terra`.
- **Sıradaki:** yer altından inmişken Underworld'de Champion of Earth'ü çağır.

### #27. Champion of Earth *(Post-ML, Champion #3)*

- HP: Classic `320,000` · Expert `640,000` · Eternity `640,000` · Masochist `960,000`
- Savunma: vanilla `80` / Eternity `80` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Kaleidoscope + Terraprisma Summoner *(Summoner)* | `95.1` | `93.1` | `94.3` (Armored · 12708 · 50 sn) | `93.4` (Armored · 14421 · 67 sn) |
| 2 | Star Wrath Melee *(Melee)* | `93.7` | `92.1` | `93.2` (Lucky/Menacing · 13137 · 49 sn) | `92.3` (Armored · 14118 · 68 sn) |
| 3 | Zenith + Terraprisma Hibrit *(Karma)* | `96.3` | `95.4` | `93.2` (Menacing · 7670 · 83 sn) | `92.4` (Menacing · 9994 · 96 sn) |
| 4 | Last Prism Mage *(Magic)* | `93.2` | `91.4` | `91.6` (Menacing · 8859 · 72 sn) | `90.5` (Warding/Menacing · 9704 · 99 sn) |
| 5 | S.D.M.G. Ranger *(Ranged)* | `92.3` | `90.4` | `91.4` (Menacing · 6388 · 100 sn) | `89.6` (Menacing · 8447 · 114 sn) |

**Eternity #1: Kaleidoscope + Terraprisma Summoner** (Summoner) · `94.3` puan · `Armored` · ~12708 DPS · ~50 sn

- **Kolaylık:** `4.5/5` · orta menzil · biraz yaklaşman gerekir
- **Silah:** `Kaleidoscope` · **destek:** `Terraprisma`, `Betsy's Wrath`
- **Zırh:** `Stardust Armor`
- **Aksesuarlar (7):** `Force of Life`, `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Conjurist's Soul`, `Force of Spirit`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Shrimpy Truffle` (`-0.4` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Melee (`93.2` · kolaylık `4.5`): `Star Wrath` + `Terraprisma`, `Betsy's Wrath` · `Solar Flare Armor`
- Karma (`93.2` · kolaylık `5.0`): `Zenith` + `Terraprisma`, `Betsy's Wrath` · `Solar Flare Armor`
- Magic (`91.6` · kolaylık `4.5`): `Last Prism` + `Terraprisma`, `Betsy's Wrath` · `Nebula Armor`
- Ranged (`91.4` · kolaylık `5.0`): `S.D.M.G.` (`Luminite Bullets`) + `Terraprisma`, `Betsy's Wrath` · `Vortex Armor`
- **Masochist #1:** Kaleidoscope + Terraprisma Summoner (`93.4` · `Armored`): **`Stardust Armor`** · `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Conjurist's Soul`, `Force of Spirit`, `Force of Nature`, `Force of Life`
- **Expert #1:** Zenith + Terraprisma Hibrit (`95.4` · `Menacing`): **`Solar Flare Armor`** · `Force of Life`, `Force of Earth`, `Colossus Soul`, `Supersonic Soul`, `Force of Nature`, `Force of Spirit`
- **Classic #1:** Zenith + Terraprisma Hibrit (`96.3` · `Warding`): **`Solar Flare Armor`** · `Force of Spirit`, `Force of Life`, `Colossus Soul`, `Supersonic Soul`, `Force of Nature`

**Taktik (Eternity):**

- **Yer:** gövdesine değmek hasar vermez, tehlike ellerdedir. [K]
- **Kaçış:** el sırası: dash, yaprak atışı, üç çakma, kristal bomba. [K]

**Kestikten sonra (Eternity):**

- **Al:** Hardmode maden Enchantment'ları (`Adamantite Enchantment`, `Titanium Enchantment` ve diğerleri).
- **Yap:** `Force of Earth`.
- **Sıradaki:** yer altı kar biyomunda Champion of Nature.

### #28. Champion of Nature *(Post-ML, Champion #4)*

- HP: Classic `400,000` · Expert `800,000` · Eternity `800,000` · Masochist `1,200,000`
- Savunma: vanilla `100` / Eternity `100` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Kaleidoscope + Terraprisma Summoner *(Summoner)* | `95.3` | `93.4` | `94.5` (Menacing · 13742 · 58 sn) | `93.6` (Menacing · 15686 · 76 sn) |
| 2 | Star Wrath Melee *(Melee)* | `93.9` | `92.3` | `93.4` (Menacing · 12668 · 63 sn) | `92.7` (Menacing · 16005 · 75 sn) |
| 3 | Zenith + Terraprisma Hibrit *(Karma)* | `96.5` | `95.5` | `93.4` (Menacing · 9749 · 82 sn) | `92.6` (Lucky/Menacing · 9877 · 122 sn) |
| 4 | Last Prism Mage *(Magic)* | `93.5` | `91.7` | `91.7` (Menacing · 8280 · 97 sn) | `91.0` (Menacing · 10842 · 111 sn) |
| 5 | The Big Sting Ranger *(Ranged)* | `91.7` | `90.2` | `91.4` (Menacing · 8960 · 89 sn) | `90.5` (Menacing · 9307 · 129 sn) |

**Eternity #1: Kaleidoscope + Terraprisma Summoner** (Summoner) · `94.5` puan · `Menacing` · ~13742 DPS · ~58 sn

- **Kolaylık:** `4.5/5` · orta menzil · biraz yaklaşman gerekir
- **Silah:** `Kaleidoscope` · **destek:** `Terraprisma`, `Betsy's Wrath`
- **Zırh:** `Stardust Armor`
- **Aksesuarlar (7):** `Force of Life`, `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Conjurist's Soul`, `Force of Spirit`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Shrimpy Truffle` (`-0.4` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Melee (`93.4` · kolaylık `4.0`): `Star Wrath` + `Terraprisma`, `Betsy's Wrath` · `Solar Flare Armor`
- Karma (`93.4` · kolaylık `4.5`): `Zenith` + `Terraprisma`, `Betsy's Wrath` · `Solar Flare Armor`
- Magic (`91.7` · kolaylık `4.0`): `Last Prism` + `Terraprisma`, `Betsy's Wrath` · `Nebula Armor`
- Ranged (`91.4` · kolaylık `4.0`): `The Big Sting` + `Terraprisma`, `Betsy's Wrath` · `Vortex Armor`
- **Masochist #1:** Kaleidoscope + Terraprisma Summoner (`93.6` · `Menacing`): **`Stardust Armor`** · `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Conjurist's Soul`, `Force of Spirit`, `Force of Nature`, `Force of Life`
- **Expert #1:** Zenith + Terraprisma Hibrit (`95.5` · `Menacing`): **`Solar Flare Armor`** · `Force of Life`, `Force of Earth`, `Colossus Soul`, `Supersonic Soul`, `Force of Nature`, `Force of Spirit`
- **Classic #1:** Zenith + Terraprisma Hibrit (`96.5` · `Menacing`): **`Solar Flare Armor`** · `Force of Spirit`, `Force of Life`, `Colossus Soul`, `Supersonic Soul`, `Force of Nature`

**Taktik (Eternity):**

- **Yer:** 1400 pikselden fazla uzaklaşma, öfkelenip üstüne zıplar. Gövdeye değmek hasar vermez. [K]
- **Sıra:** gövdeye vur, kafalar çok az hasar alır. [K]

**Kestikten sonra (Eternity):**

- **Al:** `Crimson Enchantment`, `Molten Enchantment`, `Chlorophyte Enchantment` ve `Shroomite Enchantment` gibi parçalar.
- **Yap:** `Force of Nature`. Motorun en çok seçtiği üç Force'tan biri, hemen tak.
- **Sıradaki:** gündüz Hallow yüzeyinde Champion of Life.

### #29. Champion of Life *(Post-ML, Champion #5)*

- HP: Classic `210,000` · Expert `420,000` · Eternity `420,000` · Masochist `630,000`
- Savunma: vanilla `0` / Eternity `0` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Kaleidoscope + Terraprisma Summoner *(Summoner)* | `95.3` | `94.0` | `95.3` (Armored · 14432 · 29 sn) | `94.5` (Armored · 16139 · 39 sn) |
| 2 | Zenith + Terraprisma Hibrit *(Karma)* | `96.5` | `95.9` | `94.6` (Armored · 7324 · 57 sn) | `93.8` (Armored · 8354 · 75 sn) |
| 3 | Star Wrath Melee *(Melee)* | `94.0` | `93.0` | `93.9` (Armored · 12396 · 34 sn) | `93.4` (Armored · 14120 · 45 sn) |
| 4 | Last Prism Mage *(Magic)* | `93.6` | `92.6` | `93.0` (Armored · 9284 · 45 sn) | `92.4` (Armored · 10793 · 58 sn) |
| 5 | S.D.M.G. Ranger *(Ranged)* | `93.5` | `92.0` | `93.0` (Armored · 6341 · 66 sn) | `92.5` (Armored · 8238 · 76 sn) |

**Eternity #1: Kaleidoscope + Terraprisma Summoner** (Summoner) · `95.3` puan · `Armored` · ~14432 DPS · ~29 sn

- **Kolaylık:** `4.5/5` · orta menzil · biraz yaklaşman gerekir
- **Silah:** `Kaleidoscope` · **destek:** `Terraprisma`, `Betsy's Wrath`
- **Zırh:** `Stardust Armor`
- **Aksesuarlar (7):** `Force of Life`, `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Conjurist's Soul`, `Force of Spirit`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Shrimpy Truffle` (`-0.5` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Karma (`94.6` · kolaylık `5.0`): `Zenith` + `Terraprisma`, `Betsy's Wrath` · `Solar Flare Armor`
- Melee (`93.9` · kolaylık `4.5`): `Star Wrath` + `Terraprisma`, `Betsy's Wrath` · `Solar Flare Armor`
- Magic (`93.0` · kolaylık `4.5`): `Last Prism` + `Terraprisma`, `Betsy's Wrath` · `Nebula Armor`
- Ranged (`93.0` · kolaylık `5.0`): `S.D.M.G.` (`Luminite Bullets`) + `Terraprisma`, `Betsy's Wrath` · `Vortex Armor`
- **Masochist #1:** Kaleidoscope + Terraprisma Summoner (`94.5` · `Armored`): **`Stardust Armor`** · `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Conjurist's Soul`, `Force of Spirit`, `Force of Nature`, `Force of Life`
- **Expert #1:** Zenith + Terraprisma Hibrit (`95.9` · `Menacing`): **`Solar Flare Armor`** · `Force of Life`, `Worm Scarf`, `Colossus Soul`, `Supersonic Soul`, `Force of Nature`, `Force of Spirit`
- **Classic #1:** Zenith + Terraprisma Hibrit (`96.5` · `Warding`): **`Solar Flare Armor`** · `Force of Spirit`, `Force of Life`, `Colossus Soul`, `Supersonic Soul`, `Force of Nature`

**Taktik (Eternity):**

- **Yer:** halkanın içinde kal; dash için alttan ya da üstten gelir. [K]
- **Dikkat:** canı %33'ün altına inince geçiş bitene kadar her vuruş 1 hasar; güçlü yeteneğini o an harcama. [K]

**Kestikten sonra (Eternity):**

- **Al:** `Bee Enchantment`, `Turtle Enchantment`, `Beetle Enchantment` gibi parçalar.
- **Yap:** `Force of Life`. Kanat yerine geçer; takınca kanat slotunu başka eşyaya ver.
- **Sıradaki:** gece evil biyomunda Champion of Death.

### #30. Champion of Death *(Post-ML, Champion #6)*

- HP: Classic `210,000` · Expert `420,000` · Eternity `420,000` · Masochist `630,000`
- Savunma: vanilla `60` / Eternity `60` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Kaleidoscope + Terraprisma Summoner *(Summoner)* | `95.7` | `94.3` | `95.5` (Armored · 13324 · 32 sn) | `94.7` (Armored · 15034 · 42 sn) |
| 2 | Zenith + Terraprisma Hibrit *(Karma)* | `96.7` | `96.2` | `94.7` (Lucky · 7892 · 53 sn) | `93.9` (Menacing · 10205 · 62 sn) |
| 3 | Star Wrath Melee *(Melee)* | `94.1` | `93.1` | `94.0` (Menacing · 13401 · 31 sn) | `93.3` (Armored · 14564 · 43 sn) |
| 4 | S.D.M.G. Ranger *(Ranged)* | `93.6` | `91.9` | `92.9` (Menacing · 6666 · 63 sn) | `92.3` (Armored · 7704 · 82 sn) |
| 5 | Last Prism Mage *(Magic)* | `93.7` | `92.5` | `92.8` (Armored · 8242 · 51 sn) | `92.1` (Armored · 9604 · 66 sn) |

**Eternity #1: Kaleidoscope + Terraprisma Summoner** (Summoner) · `95.5` puan · `Armored` · ~13324 DPS · ~32 sn

- **Kolaylık:** `4.5/5` · orta menzil · biraz yaklaşman gerekir
- **Silah:** `Kaleidoscope` · **destek:** `Terraprisma`, `Betsy's Wrath`
- **Zırh:** `Stardust Armor`
- **Aksesuarlar (7):** `Force of Life`, `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Conjurist's Soul`, `Force of Spirit`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Shrimpy Truffle` (`-0.5` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Karma (`94.7` · kolaylık `5.0`): `Zenith` + `Terraprisma`, `Betsy's Wrath` · `Solar Flare Armor`
- Melee (`94.0` · kolaylık `4.5`): `Star Wrath` + `Terraprisma`, `Betsy's Wrath` · `Solar Flare Armor`
- Ranged (`92.9` · kolaylık `5.0`): `S.D.M.G.` (`Luminite Bullets`) + `Terraprisma`, `Betsy's Wrath` · `Vortex Armor`
- Magic (`92.8` · kolaylık `4.5`): `Last Prism` + `Terraprisma`, `Betsy's Wrath` · `Nebula Armor`
- **Masochist #1:** Kaleidoscope + Terraprisma Summoner (`94.7` · `Armored`): **`Stardust Armor`** · `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Conjurist's Soul`, `Force of Spirit`, `Force of Nature`, `Force of Life`
- **Expert #1:** Zenith + Terraprisma Hibrit (`96.2` · `Menacing`): **`Solar Flare Armor`** · `Force of Life`, `Worm Scarf`, `Colossus Soul`, `Supersonic Soul`, `Force of Earth`, `Force of Spirit`
- **Classic #1:** Zenith + Terraprisma Hibrit (`96.7` · `Warding`): **`Solar Flare Armor`** · `Force of Spirit`, `Force of Life`, `Colossus Soul`, `Supersonic Soul`, `Force of Nature`

**Taktik (Eternity):**

- **Kaçış:** gardiyan akınları yanlardan, ikinci fazda alttan ve üstten gelir. [K]
- **Dikkat:** tırpanlı dash dizisi patlama bırakır, geldiğin yoldan geri dönme. [K]

**Kestikten sonra (Eternity):**

- **Al:** `Ninja Enchantment`, `Necro Enchantment`, `Spooky Enchantment` gibi parçalar.
- **Yap:** `Force of Death`.
- **Sıradaki:** yer altı çölünde Champion of Spirit.

### #31. Champion of Spirit *(Post-ML, Champion #7)*

- HP: Classic `300,000` · Expert `600,000` · Eternity `600,000` · Masochist `900,000`
- Savunma: vanilla `40` / Eternity `40` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Kaleidoscope + Terraprisma Summoner *(Summoner)* | `95.4` | `93.8` | `95.1` (Armored · 13939 · 43 sn) | `94.2` (Armored · 15648 · 58 sn) |
| 2 | Zenith + Terraprisma Hibrit *(Karma)* | `96.5` | `95.8` | `94.0` (Menacing · 8018 · 75 sn) | `93.3` (Lucky/Menacing · 10561 · 85 sn) |
| 3 | Star Wrath Melee *(Melee)* | `94.1` | `92.8` | `93.7` (Menacing · 13767 · 44 sn) | `93.0` (Armored · 13610 · 66 sn) |
| 4 | Last Prism Mage *(Magic)* | `93.7` | `92.2` | `92.6` (Lucky · 10172 · 59 sn) | `91.8` (Armored · 11303 · 80 sn) |
| 5 | S.D.M.G. Ranger *(Ranged)* | `93.1` | `91.4` | `91.7` (Menacing · 5718 · 105 sn) | `90.8` (Lucky/Menacing · 7590 · 119 sn) |

**Eternity #1: Kaleidoscope + Terraprisma Summoner** (Summoner) · `95.1` puan · `Armored` · ~13939 DPS · ~43 sn

- **Kolaylık:** `4.5/5` · orta menzil · biraz yaklaşman gerekir
- **Silah:** `Kaleidoscope` · **destek:** `Terraprisma`, `Betsy's Wrath`
- **Zırh:** `Stardust Armor`
- **Aksesuarlar (7):** `Force of Life`, `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Conjurist's Soul`, `Force of Spirit`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Shrimpy Truffle` (`-0.5` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Karma (`94.0` · kolaylık `5.0`): `Zenith` + `Terraprisma`, `Betsy's Wrath` · `Solar Flare Armor`
- Melee (`93.7` · kolaylık `4.5`): `Star Wrath` + `Terraprisma`, `Betsy's Wrath` · `Solar Flare Armor`
- Magic (`92.6` · kolaylık `4.5`): `Last Prism` + `Terraprisma`, `Betsy's Wrath` · `Nebula Armor`
- Ranged (`91.7` · kolaylık `5.0`): `S.D.M.G.` (`Luminite Bullets`) + `Terraprisma`, `Betsy's Wrath` · `Vortex Armor`
- **Masochist #1:** Kaleidoscope + Terraprisma Summoner (`94.2` · `Armored`): **`Stardust Armor`** · `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Conjurist's Soul`, `Force of Spirit`, `Force of Nature`, `Force of Life`
- **Expert #1:** Zenith + Terraprisma Hibrit (`95.8` · `Menacing`): **`Solar Flare Armor`** · `Force of Life`, `Force of Earth`, `Colossus Soul`, `Supersonic Soul`, `Force of Nature`, `Force of Spirit`
- **Classic #1:** Zenith + Terraprisma Hibrit (`96.5` · `Warding`): **`Solar Flare Armor`** · `Force of Spirit`, `Force of Life`, `Colossus Soul`, `Supersonic Soul`, `Force of Nature`

**Taktik (Eternity):**

- **Yer:** elleri seni yakalar, kısa mesafede durma. [K]
- **Sıra:** gövdeye vur, eller yarım hasar alır. Yansıtma fazında mermiyi kes. [K]

**Kestikten sonra (Eternity):**

- **Al:** `Hallowed Enchantment`, `Forbidden Enchantment`, `Spectre Enchantment` gibi parçalar.
- **Yap:** `Force of Spirit`. Ölünce 200 canla diriltir; zor bosslarda çıkarma.
- **Sıradaki:** okyanusta Champion of Will, sekizin en zoru.

### #32. Champion of Will *(Post-ML, Champion #8)*

- HP: Classic `210,000` · Expert `420,000` · Eternity `420,000` · Masochist `630,000`
- Savunma: vanilla `80` / Eternity `80` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Kaleidoscope + Terraprisma Summoner *(Summoner)* | `95.6` | `94.3` | `95.5` (Armored · 12708 · 33 sn) | `94.7` (Armored · 14421 · 44 sn) |
| 2 | Zenith + Terraprisma Hibrit *(Karma)* | `96.7` | `96.1` | `94.9` (Menacing · 7670 · 55 sn) | `94.1` (Lucky/Menacing · 10105 · 62 sn) |
| 3 | Star Wrath Melee *(Melee)* | `94.1` | `93.1` | `94.0` (Armored · 11232 · 37 sn) | `93.3` (Armored · 12650 · 50 sn) |
| 4 | S.D.M.G. Ranger *(Ranged)* | `93.6` | `92.0` | `93.0` (Armored · 5622 · 75 sn) | `92.5` (Menacing · 8406 · 75 sn) |
| 5 | Last Prism Mage *(Magic)* | `93.7` | `92.5` | `92.8` (Armored · 7575 · 55 sn) | `92.1` (Armored · 8970 · 70 sn) |

**Eternity #1: Kaleidoscope + Terraprisma Summoner** (Summoner) · `95.5` puan · `Armored` · ~12708 DPS · ~33 sn

- **Kolaylık:** `4.5/5` · orta menzil · biraz yaklaşman gerekir
- **Silah:** `Kaleidoscope` · **destek:** `Terraprisma`, `Betsy's Wrath`
- **Zırh:** `Stardust Armor`
- **Aksesuarlar (7):** `Force of Life`, `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Conjurist's Soul`, `Force of Spirit`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Shrimpy Truffle` (`-0.5` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Karma (`94.9` · kolaylık `5.0`): `Zenith` + `Terraprisma`, `Betsy's Wrath` · `Solar Flare Armor`
- Melee (`94.0` · kolaylık `4.5`): `Star Wrath` + `Terraprisma`, `Betsy's Wrath` · `Solar Flare Armor`
- Ranged (`93.0` · kolaylık `5.0`): `S.D.M.G.` (`Luminite Bullets`) + `Terraprisma`, `Betsy's Wrath` · `Vortex Armor`
- Magic (`92.8` · kolaylık `4.5`): `Last Prism` + `Terraprisma`, `Betsy's Wrath` · `Nebula Armor`
- **Masochist #1:** Kaleidoscope + Terraprisma Summoner (`94.7` · `Armored`): **`Stardust Armor`** · `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Conjurist's Soul`, `Force of Spirit`, `Force of Nature`, `Force of Life`
- **Expert #1:** Zenith + Terraprisma Hibrit (`96.1` · `Menacing`): **`Solar Flare Armor`** · `Force of Life`, `Worm Scarf`, `Colossus Soul`, `Supersonic Soul`, `Force of Nature`, `Force of Spirit`
- **Classic #1:** Zenith + Terraprisma Hibrit (`96.7` · `Warding`): **`Solar Flare Armor`** · `Force of Spirit`, `Force of Life`, `Colossus Soul`, `Supersonic Soul`, `Force of Nature`

**Taktik (Eternity):**

- **Kaçış:** art arda düz dash atar, sonra bomba, mızrak ya da ateş topu gelir. Dash'e dik kaç. [K]
- **Dikkat:** 120 pikselden yakına girersen vurur ve savunmanı siler. [K]

**Kestikten sonra (Eternity):**

- **Al:** `Gladiator Enchantment`, `Valhalla Knight Enchantment` gibi parçalar.
- **Yap:** `Force of Will`. Sekiz Force da artık tamam olmalı; hepsini sakla, `Soul of Terraria` ister.
- **Sıradaki, Eridanus:** `Sigil of Champions`'ı uzay katmanında kullan.

### #33. Eridanus, Champion of Cosmos *(Post-ML, Post-ML #9)*

- HP: Classic `500,000` · Expert `1,000,000` · Eternity `1,000,000` · Masochist `1,500,000`
- Savunma: vanilla `70` / Eternity `70` · DR: `0%` / `10%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Kaleidoscope + Terraprisma Summoner *(Summoner)* | `94.7` | `92.7` | `93.5` (Menacing · 13199 · 76 sn) | `92.3` (Armored · 13255 · 113 sn) |
| 2 | Star Wrath Melee *(Melee)* | `93.1` | `91.5` | `92.2` (Menacing · 11749 · 85 sn) | `91.4` (Lucky · 13806 · 109 sn) |
| 3 | Zenith + Terraprisma Hibrit *(Karma)* | `96.1` | `94.9` | `92.0` (Menacing · 8058 · 124 sn) | `89.3` (Lucky/Menacing · 10420 · 144 sn) |
| 4 | Last Prism Mage *(Magic)* | `92.7` | `90.9` | `90.7` (Menacing · 8137 · 123 sn) | `88.1` (Lucky · 11842 · 127 sn) |
| 5 | S.D.M.G. Ranger *(Ranged)* | `91.7` | `87.5` | `89.7` (Lucky/Menacing · 7729 · 129 sn) | `85.3` (Lucky/Menacing · 7762 · 193 sn) |

**Eternity #1: Kaleidoscope + Terraprisma Summoner** (Summoner) · `93.5` puan · `Menacing` · ~13199 DPS · ~76 sn

- **Kolaylık:** `4.5/5` · orta menzil · biraz yaklaşman gerekir
- **Silah:** `Kaleidoscope` · **destek:** `Terraprisma`, `Betsy's Wrath`
- **Zırh:** `Stardust Armor`
- **Aksesuarlar (7):** `Force of Life`, `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Conjurist's Soul`, `Force of Spirit`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Shrimpy Truffle` (`-0.5` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Melee (`92.2` · kolaylık `4.5`): `Star Wrath` + `Terraprisma`, `Betsy's Wrath` · `Solar Flare Armor`
- Karma (`92.0` · kolaylık `5.0`): `Zenith` + `Terraprisma`, `Betsy's Wrath` · `Solar Flare Armor`
- Magic (`90.7` · kolaylık `4.5`): `Last Prism` + `Terraprisma`, `Betsy's Wrath` · `Nebula Armor`
- Ranged (`89.7` · kolaylık `5.0`): `S.D.M.G.` (`Luminite Bullets`) + `Terraprisma`, `Betsy's Wrath` · `Vortex Armor`
- **Masochist #1:** Kaleidoscope + Terraprisma Summoner (`92.3` · `Armored`): **`Stardust Armor`** · `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Conjurist's Soul`, `Force of Spirit`, `Force of Nature`, `Force of Life`
- **Expert #1:** Zenith + Terraprisma Hibrit (`94.9` · `Menacing`): **`Solar Flare Armor`** · `Force of Life`, `Berserker's Soul`, `Colossus Soul`, `Supersonic Soul`, `Force of Nature`, `Force of Spirit`
- **Classic #1:** Zenith + Terraprisma Hibrit (`96.1` · `Menacing`): **`Solar Flare Armor`** · `Force of Spirit`, `Force of Life`, `Colossus Soul`, `Supersonic Soul`, `Force of Earth`

**Taktik (Eternity):**

- **Dikkat:** zamanı durdurur; o başlamadan önce açık alana geç. Yumruk dizileri yakındakini yakalar. [K]
- **Kaçış:** can azalınca saldırı sırası savaşın sonuna kadar aynı kalır. [G]

**Kestikten sonra (Eternity):**

- **Al:** bir çantadan 10 `Starstep Crystal` ve `Crucible of the Cosmos` çıkar. Crucible'ı ayrıca üretme.
- **Yap:** `Eridanus Armor` (parça başına 5) ve `Force of Cosmos` (5). Hepsi 20 kristal eder: **2 kez kes.**
- **Sıradaki, Abominationn:** çok açık bir arena ve en rahat build'inle gir; ilk hedef enerji toplamak.

### #34. Abominationn *(Post-ML, Post-ML #10)*

- HP: Classic `700,000` · Expert `2,200,000` · Eternity `2,200,000` · Masochist `3,300,000`
- Savunma: vanilla `80` / Eternity `80` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | 4 Sınıf Rotasyonu *(Karma)* | `89.9` | `89.6` | `91.0` (Armored · 18223 · 121 sn) | `88.6` (Warding/Menacing · 21329 · 155 sn) |
| 2 | Kaleidoscope + Terraprisma Summoner *(Summoner)* | `92.9` | `88.5` | `90.9` (Menacing · 14358 · 153 sn) | `85.9` (Menacing · 16300 · 202 sn) |
| 3 | Star Wrath Melee *(Melee)* | `90.1` | `86.5` | `90.0` (Menacing · 15844 · 139 sn) | `86.2` (Menacing · 19151 · 172 sn) |
| 4 | Last Prism Mage *(Magic)* | `89.3` | `87.9` | `87.6` (Menacing · 12931 · 170 sn) | `81.4` (Armored · 12119 · 272 sn) |
| 5 | The Big Sting Ranger *(Ranged)* | `86.6` | `81.6` | `84.9` (Menacing · 11122 · 198 sn) | `80.6` (Armored · 11162 · 296 sn) |

**Eternity #1: 4 Sınıf Rotasyonu** (Karma) · `91.0` puan · `Armored` · ~18223 DPS · ~121 sn

≈ **Yakın seçenekler:** Summoner. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `2.0/5` · orta menzil · biraz yaklaşman gerekir, 4 silah arasında geçiş, zırhın yeteneğini yönetmen gerekir
- **En rahat:** Kaleidoscope + Terraprisma Summoner (Summoner) · kolaylık `4.0/5` · `90.9` puan
- **Silah:** `Star Wrath` + `The Big Sting` + `Last Prism` + `Kaleidoscope` · **destek:** `Terraprisma`, `Betsy's Wrath`
- **Zırh:** `Eridanus Armor`
- **Aksesuarlar (7):** `Force of Life`, `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Force of Cosmos`, `Berserker's Soul`, `Force of Spirit`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Shrimpy Truffle` (`+0.0` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Summoner (`90.9` · kolaylık `4.0`): `Kaleidoscope` + `Terraprisma`, `Betsy's Wrath` · `Stardust Armor`
- Melee (`90.0` · kolaylık `3.5`): `Star Wrath` + `Terraprisma`, `Betsy's Wrath` · `Eridanus Armor`
- Magic (`87.6` · kolaylık `3.5`): `Last Prism` + `Terraprisma`, `Betsy's Wrath` · `Eridanus Armor`
- Ranged (`84.9` · kolaylık `3.5`): `The Big Sting` + `Terraprisma`, `Betsy's Wrath` · `Eridanus Armor`
- **Masochist #1:** 4 Sınıf Rotasyonu (`88.6` · `Warding/Menacing`): **`Eridanus Armor`** · `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Force of Earth`, `Berserker's Soul`, `Force of Spirit`, `Force of Cosmos`, `Force of Life` · **En rahat:** Star Wrath Melee
- **Expert #1:** 4 Sınıf Rotasyonu (`89.6` · `Lucky/Menacing`): **`Eridanus Armor`** · `Force of Life`, `Master Ninja Gear`, `Colossus Soul`, `Force of Will`, `Arch Wizard's Soul`, `Force of Spirit` · **En rahat:** Kaleidoscope + Terraprisma Summoner
- **Classic #1:** Kaleidoscope + Terraprisma Summoner (`92.9` · `Menacing`): **`Stardust Armor`** · `Force of Spirit`, `Force of Life`, `Colossus Soul`, `Supersonic Soul`, `Conjurist's Soul`

**Taktik (Eternity):**

- **Yer:** 2000 piksellik halkanın dışına çıkma; dash seni sınırdan geçirmesin. [G][K]
- **Kaçış:** dash'ini tuşa al ya da kapat, yanlışlıkla çıkmazsın. [G]

**Kestikten sonra (Eternity):**

- **Al:** `Anabasis Cell`. Ölümcül darbede 1 canla bırakır, Mutant için tak.
- **Hesap:** bir çantadan 30 `Abominable Energy` çıkar. Dört Mega Soul 45, `Burning Desire` 10, `Styx Armor` 30 ister: hepsi için **3 kez kes.**
- **Yap:** önce `Burning Desire`, sonra `Soul of the Universe` ve `Soul of the Master`.
- **Yap:** `Styx Armor` ve sınıfının Post-Abom silahı.
- **Bil:** `Zenith`'in vuruş hızı cezası artık -%70 değil -%50.
- **Sıradaki, Mutant:** aynı arenayı kullan, önce saldırıları öğrenmek için dene.

### #35. Mutant *(Post-ML, FINAL BOSS)*

- HP: Classic `5,000,000` · Expert `7,500,000` · Eternity `7,500,000` · Masochist `11,250,000`
- Savunma: vanilla `200` / Eternity `200` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | 4 Sınıf Rotasyonu *(Karma)* | `89.3` | `87.8` | `85.7` (Menacing · 35595 · 211 sn) | `71.6` (Menacing · 23644 · 476 sn) |
| 2 | Diffractor Blaster Mage *(Magic)* | `84.6` | `80.5` | `82.5` (Menacing · 28750 · 261 sn) | `73.0` (Menacing · 26062 · 432 sn) |
| 3 | Dragon's Demise Ranger *(Ranged)* | `84.9` | `80.9` | `82.2` (Armored · 25391 · 295 sn) | `71.0` (Menacing · 21598 · 521 sn) |
| 4 | Kaleidoscope + Staff of Unleashed Ocean Summoner *(Summoner)* | `83.8` | `79.9` | `80.9` (Armored · 24238 · 309 sn) | `62.0` (Armored · 22923 · 491 sn) |
| 5 | Zenith Melee *(Melee)* | `89.3` | `86.5` | `78.3` (Menacing · 19700 · 381 sn) | `69.6` (Armored · 19100 · 589 sn) |

**Eternity #1: 4 Sınıf Rotasyonu** (Karma) · `85.7` puan · `Menacing` · ~35595 DPS · ~211 sn

≈ **Yakın seçenekler:** Magic, Ranged. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `2.0/5` · orta menzil · biraz yaklaşman gerekir, 4 silah arasında geçiş, zırhın yeteneğini yönetmen gerekir, ~5 vuruşta ölürsün
- **En rahat:** Kaleidoscope + Staff of Unleashed Ocean Summoner (Summoner) · kolaylık `4.5/5` · `80.9` puan
- **Silah:** `Diffractor Blaster` + `Dragon's Demise` + `Zenith` + `Kaleidoscope` · **destek:** `Staff of Unleashed Ocean`, `Terraprisma`
- **Zırh:** `Eridanus Armor`
- **Aksesuarlar (7):** `Soul of Dimensions`, `Soul of Terraria`, `Soul of the Master`, `Burning Desire`, `Crimson Enchantment`, `Celestial Shell`, `Soul of the Universe`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Shrimpy Truffle` (`+0.1` puan). Sütun saldırısı değerse binekten düşersin. `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Magic (`82.5` · kolaylık `3.5`): `Diffractor Blaster` + `Staff of Unleashed Ocean`, `Terraprisma` · `Styx Armor`
- Ranged (`82.2` · kolaylık `3.5`): `Dragon's Demise` + `Staff of Unleashed Ocean`, `Terraprisma` · `Styx Armor`
- Summoner (`80.9` · kolaylık `4.5`): `Kaleidoscope` + `Staff of Unleashed Ocean`, `Terraprisma` · `Stardust Armor`
- Melee (`78.3` · kolaylık `4.5`): `Zenith` + `Staff of Unleashed Ocean`, `Terraprisma` · `Solar Flare Armor`
- **Masochist #1:** Diffractor Blaster Mage (`73.0` · `Menacing`): **`Nebula Armor`** · `Soul of Dimensions`, `Soul of Terraria`, `Soul of the Master`, `Burning Desire`, `Magical Bulb`, `Celestial Shell`, `Beetle Enchantment`, `Soul of the Universe` · **En rahat:** Zenith Melee
- **Expert #1:** 4 Sınıf Rotasyonu (`87.8` · `Menacing`): **`Eridanus Armor`** · `Soul of the Universe`, `Soul of Dimensions`, `Soul of Terraria`, `Worm Scarf`, `Master Ninja Gear`, `Celestial Shell` · **En rahat:** Zenith Melee
- **Classic #1:** 4 Sınıf Rotasyonu (`89.3` · `Menacing`): **`Eridanus Armor`** · `Soul of the Universe`, `Soul of Dimensions`, `Soul of Terraria`, `Frozen Shield`, `Master Ninja Gear` · **En rahat:** Zenith Melee

**Taktik (Eternity):**

- **Yer:** gövdesine değmek hasar vermez, mermilerden kaç. 2000 piksellik halkanın dışı çok ağır can kaybettirir. [K]
- **Dikkat:** silah değiştirmek yerine hareketine bak; tek silahla oynamak burada büyük rahatlık.

**Kestikten sonra (Eternity):**

- **Al:** `Eternal Energy`. İki son tarif de 30'ar tane ister.
- **Yap:** `Soul of Eternity`: `Soul of the Universe` + `Soul of Dimensions` + `Soul of Terraria` + `Soul of the Master` + 30 `Eternal Energy`, `Crucible of the Cosmos`'ta.
- **Yap:** istersen `Styx Gazer`: 30 `Eternal Energy` + 30 `Abominable Energy` + 30 `Deviating Energy` + `Broken Hilt` + `Anabasis Cell`.
- **Sonra:** oyun bitti. Eternity'de bitirdiysen sıradaki hedef Masochist.
<!-- /MOTOR -->
