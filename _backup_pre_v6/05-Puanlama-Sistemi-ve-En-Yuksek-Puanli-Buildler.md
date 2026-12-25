# Fargo's Souls Mod 2.0 (*Returnal*) — v5 Puanlama Sistemi ve Her Boss İçin En Yüksek Puanlı OP Build'ler

> **Kapsam:** Saf **Terraria 1.4.4+ & Fargo's Souls Mod 2.0 (*Returnal*) + Fargo's Mutant Mod** (Calamity YOK).
> **Üretim:** Tablolar [score_builds.py](./data/score_builds.py) v5 çıktısıdır (35 boss × 5 sınıf × 4 zorluk = 700 hesap) ve `python data/export_docs.py` ile yazılır.
> **Değişiklikler ve kaynaklar:** [v4-degisiklikler.md](./data/v4-degisiklikler.md)
>
> **Puan nasıl okunur:** Hasar, hız, savunma ve can oyunun ve modun kodundan gelir. Vanilla silahların çoğunda bir kullanımın **kaç kez isabet ettiği** oyunun kendi koduyla ölçüldü. Fargo silahlarının isabeti, delme/güdüm katkısı ve silah menzilinin dövüşe etkisi **TAHMİN**dir. Bir eşyanın ne kadar zor düştüğü puana girmez. Puan karşılaştırma içindir, ölçüm değildir. **`≈`** işareti, bu isabet tahmini %25 şaşsa başka bir sınıfın öne geçebileceğini söyler: o bosslarda kolaylık notu yüksek olanı seç.

---

## 1. v5 Gerçek-Stat Fizik Motoru ve Metodoloji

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

- **Gerçek Silah Statlarından Dinamik DPS (`WEAPON_DB`):** Her silahın taban hasarı ve hızı (oyun kodu), vuruş sayısı (vanilla'nın çoğu ölçüm, Fargo TAHMİN), mana maliyeti, menzili ve 2.0 Eternity çarpanı (`Zenith` Pre-Abom `0.70x` / Post-Abom `0.77x`, `Star Cannon` `0.60x`, `Daedalus Stormbow` `0.70x` hız, `Phantasm`/`Nebula` `0.80x`, `Stardust Dragon` `0.67x`, `Last Prism` `0.75x`, `Razorpine` `0.70x`, `Betsy's Curse` `-25 Def`, `Solar Eruption` `1.25x`; `Demon Scythe`, `Snowman Cannon`, `Super Star Shooter` nerfsiz!) boss defansı ve boss DR'sine karşı dinamik hesaplanır.
- **Kuşanılan Ekipmandan Dinamik Stat Toplama (`ARMOR_DB` & `ACCESSORY_DB`):** Savunma, DR, hasar/crit/hız bonusu, zırh delme, regen, mobilite, graze, dirilme ve i-frame değerlerinin tamamı kuşanılan zırh ve aksesuar listesinden dinamik toplanır.
- **5'li Otomatik Reforge Seçimi (`Warding`, `Armored`, `Menacing`, `Lucky`, `Violent`):** 2.0 Eternity/Masochist kurallarına göre (Pre-HM `Warding +2 Def`, HM+ `Warding +4 Def`, **`Armored +3% DR`**, `Violent +2%` evrensel Attack Speed, `Menacing +4% Dmg`, `Lucky +4% Crit`) her boss ve zorluk için gerçek TTK ve hayatta kalma dengesini maksimize eden reforge otomatik seçilir.
- **2.0 Endgame Presence Gerçeği:** `Abominable Presence` yalnızca lifesteal'ı kapatır; `Mutant Presence` ise **Defans/DR'yi yarıya indirmez** (dodge/lifesteal kapalı, `0.5x` graze yarıçapı, `0.8x` heal). `Mutant Fang` ise isabet başına -10 Defense, -%30 DR ve saniyede 50 can kaybı verir.
- **Silahı da motor seçer:** Her sınıf için o bosstan önce alınabilen bütün silahlar denenir, ilk dördü kendi en iyi donanımıyla yeniden yarışır. Seçim Eternity'de yapılır, öbür zorluklar aynı silahı kullanır.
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
| 1 | Trojan Squirrel | Pre-HM (Pre-Boss #1) | ≈ Sandgun Ranger (`98.4` · `Warding`) | ≈ Sandgun Ranger (`87.9` · `Warding`) | ≈ Sandgun Ranger (`86.6` · `Warding`) | ≈ Sandgun Ranger (`85.7` · `Warding`) |
| 2 | King Slime | Pre-HM (Pre-Boss #2) | ≈ Sandgun Ranger (`86.3` · `Warding`) | ≈ Sandgun Ranger (`85.1` · `Warding`) | ≈ Sandgun Ranger (`84.6` · `Warding`) | ≈ Sandgun Ranger (`84.1` · `Warding`) |
| 3 | Eye of Cthulhu | Pre-HM (Early Pre-HM) | ≈ Sandgun Ranger (`98.1` · `Warding/Menacing`) | ≈ Sandgun Ranger (`97.6` · `Warding`) | ≈ Sandgun Ranger (`83.7` · `Warding`) | ≈ Sandgun Ranger (`82.6` · `Warding`) |
| 4 | Cursed Coffin | Pre-HM (Post-EoC) | ≈ Sandgun Ranger (`86.0` · `Warding`) | ≈ Sandgun Ranger (`84.5` · `Warding`) | ≈ Sandgun Ranger (`84.4` · `Menacing`) | Sandgun Ranger (`82.6` · `Warding`) |
| 5 | Eater of Worlds | Pre-HM (Evil Boss (Corruption)) | ≈ Demon Scythe Mage (`84.9` · `Warding`) | ≈ Demon Scythe Mage (`84.1` · `Warding`) | ≈ Demon Scythe Mage (`79.0` · `Menacing`) | ≈ Demon Scythe Mage (`71.3` · `Warding`) |
| 6 | Brain of Cthulhu | Pre-HM (Evil Boss (Crimson)) | ≈ Lightning Glaive Melee (`86.6` · `Warding`) | ≈ Demon Scythe Mage (`86.3` · `Warding`) | ≈ Demon Scythe Mage (`83.6` · `Menacing`) | ≈ Demon Scythe Mage (`80.8` · `Warding`) |
| 7 | Queen Bee | Pre-HM (Mid Pre-HM) | ≈ Star Cannon Ranger (`88.6` · `Warding`) | Star Cannon Ranger (`88.8` · `Warding`) | ≈ Star Cannon Ranger (`86.9` · `Warding`) | ≈ Star Cannon Ranger (`87.2` · `Warding`) |
| 8 | Skeletron | Pre-HM (Late Pre-HM) | The Bee's Knees Ranger (`91.1` · `Warding`) | The Bee's Knees Ranger (`88.6` · `Warding`) | The Bee's Knees Ranger (`88.4` · `Menacing`) | The Bee's Knees Ranger (`87.0` · `Armored`) |
| 9 | Deerclops | Pre-HM (Late Pre-HM) | ≈ The Bee's Knees Ranger (`97.4` · `Warding`) | ≈ The Bee's Knees Ranger (`89.4` · `Warding`) | ≈ The Bee's Knees Ranger (`88.5` · `Menacing`) | ≈ The Bee's Knees Ranger (`87.6` · `Warding`) |
| 10 | Deviantt (2.0) | Pre-HM (Pre-WoF Gatekeeper) | The Bee's Knees Ranger (`90.6` · `Warding`) | The Bee's Knees Ranger (`88.7` · `Warding`) | ≈ The Bee's Knees Ranger (`87.8` · `Menacing`) | ≈ The Bee's Knees Ranger (`87.4` · `Armored`) |
| 11 | Wall of Flesh | Pre-HM (Pre-HM Final) | ≈ The Bee's Knees Ranger (`89.1` · `Warding`) | ≈ Star Cannon + Dynamite Squirrel Hibrit (`89.3` · `Warding`) | ≈ Star Cannon + Dynamite Squirrel Hibrit (`84.3` · `Armored`) | ≈ Star Cannon + Dynamite Squirrel Hibrit (`77.6` · `Armored`) |
| 12 | Queen Slime | HM (Early HM) | ≈ Cursed Flames + Pirate Hibrit (`89.4` · `Warding`) | ≈ Cursed Flames + Pirate Hibrit (`88.9` · `Warding`) | ≈ Medusa Head Mage (`90.7` · `Warding`) | ≈ Medusa Head Mage (`90.1` · `Warding`) |
| 13 | Banished Baron | HM (Pre-Mech) | ≈ The Bee's Knees Ranger (`89.9` · `Warding`) | ≈ Fetid Baghnakhs Melee (`87.8` · `Warding`) | ≈ Medusa Head Mage (`89.1` · `Menacing`) | ≈ Fetid Baghnakhs Melee (`87.6` · `Armored`) |
| 14 | The Destroyer | HM (Mech #1) | ≈ Daedalus Stormbow + Pirate Hibrit (`88.2` · `Menacing`) | ≈ Daedalus Stormbow + Pirate Hibrit (`85.2` · `Menacing`) | ≈ Naval Rustrifle Ranger (`81.4` · `Menacing`) | ≈ Naval Rustrifle Ranger (`78.4` · `Menacing`) |
| 15 | Skeletron Prime | HM (Mech #2) | ≈ Naval Rustrifle + Pirate Hibrit (`90.4` · `Warding`) | ≈ Naval Rustrifle + Pirate Hibrit (`89.9` · `Warding`) | ≈ Medusa Head Mage (`88.6` · `Menacing`) | ≈ Naval Rustrifle + Pirate Hibrit (`88.1` · `Menacing`) |
| 16 | The Twins | HM (Mech #3) | ≈ Phantom Phoenix Ranger (`88.9` · `Warding`) | ≈ Phantom Phoenix Ranger (`88.4` · `Warding/Menacing`) | ≈ Naval Rustrifle + Pirate Hibrit (`89.1` · `Warding`) | ≈ Phantom Phoenix Ranger (`88.4` · `Menacing`) |
| 17 | Lifelight | HM (Post-3-Mech) | ≈ Chlorophyte Shotbow Ranger (`89.0` · `Menacing`) | ≈ Chlorophyte Shotbow Ranger (`83.7` · `Menacing`) | ≈ Rainbow Rod Mage (`87.5` · `Menacing`) | ≈ Rainbow Rod Mage (`82.0` · `Menacing`) |
| 18 | Plantera | HM (Mid-HM Gate) | ≈ Crystalline Congregation Mage (`91.4` · `Warding/Menacing`) | ≈ Crystalline Congregation Mage (`89.8` · `Menacing`) | ≈ Chlorophyte Shotbow Ranger (`84.8` · `Warding/Menacing`) | ≈ Lightslinger + Expixive Hibrit (`80.9` · `Warding`) |
| 19 | Golem | HM (Post-Plantera) | ≈ Snowman Cannon + Raven Hibrit (`90.8` · `Menacing`) | ≈ Snowman Cannon + Raven Hibrit (`89.4` · `Warding`) | ≈ Stake Launcher Ranger (`86.8` · `Warding/Menacing`) | ≈ Stake Launcher Ranger (`84.7` · `Warding/Menacing`) |
| 20 | Betsy | HM (Post-Golem (OOA T3)) | ≈ Snowman Cannon Ranger (`90.7` · `Menacing`) | ≈ Scourge of the Corruptor Melee (`90.1` · `Menacing`) | ≈ Snowman Cannon Ranger (`91.5` · `Warding`) | ≈ Scourge of the Corruptor Melee (`91.5` · `Warding`) |
| 21 | Duke Fishron | HM (Late HM) | ≈ Scourge of the Corruptor + Raven Hibrit (`90.9` · `Menacing`) | Scourge of the Corruptor + Raven Hibrit (`90.7` · `Menacing`) | ≈ Influx Waver Melee (`84.7` · `Menacing`) | ≈ Influx Waver Melee (`76.9` · `Armored`) |
| 22 | Empress of Light | HM (Late HM) | Flairon + Raven Hibrit (`91.0` · `Menacing`) | ≈ Flairon + Raven Hibrit (`90.4` · `Menacing`) | ≈ Bubble Gun Mage (`87.5` · `Armored`) | ≈ Bubble Gun Mage (`86.0` · `Armored`) |
| 23 | Lunatic Cultist | HM (Pre-Pillars) | ≈ Nightglow Mage (`94.2` · `Warding`) | ≈ Nightglow Mage (`93.3` · `Warding`) | ≈ Nightglow Mage (`89.6` · `Armored`) | ≈ Flairon Melee (`88.5` · `Warding`) |
| 24 | Moon Lord | HM (HM Final (Post-Cultist)) | ≈ Flairon Melee (`92.3` · `Warding`) | ≈ 4 Sınıf Rotasyonu (`90.4` · `Warding`) | ≈ 4 Sınıf Rotasyonu (`84.7` · `Armored`) | ≈ 4 Sınıf Rotasyonu (`80.9` · `Armored`) |
| 25 | Champion of Timber | Post-ML (Champion #1) | Zenith Melee (`94.6` · `Warding`) | Zenith Melee (`95.0` · `Menacing`) | ≈ Zenith Melee (`96.2` · `Menacing`) | ≈ Zenith Melee (`95.5` · `Lucky`) |
| 26 | Champion of Terra | Post-ML (Champion #2) | Zenith Melee (`94.3` · `Warding`) | Zenith Melee (`95.8` · `Menacing`) | Zenith Melee (`96.6` · `Armored`) | ≈ Zenith Melee (`96.1` · `Armored`) |
| 27 | Champion of Earth | Post-ML (Champion #3) | ≈ Zenith + Big Brain Buster Hibrit (`92.6` · `Menacing`) | ≈ Zenith + Big Brain Buster Hibrit (`92.8` · `Menacing`) | Terrarian Melee (`94.2` · `Menacing`) | Terrarian Melee (`93.4` · `Menacing`) |
| 28 | Champion of Nature | Post-ML (Champion #4) | ≈ Zenith + Big Brain Buster Hibrit (`92.8` · `Menacing`) | ≈ Terrarian Melee (`92.8` · `Menacing`) | Terrarian Melee (`94.4` · `Menacing`) | Terrarian Melee (`93.6` · `Menacing`) |
| 29 | Champion of Life | Post-ML (Champion #5) | Zenith + Stardust Dragon Hibrit (`93.2` · `Warding`) | ≈ Zenith + Stardust Dragon Hibrit (`94.2` · `Menacing`) | ≈ Terrarian Melee (`95.0` · `Armored`) | ≈ Terrarian Melee (`94.4` · `Armored`) |
| 30 | Champion of Death | Post-ML (Champion #6) | Zenith + Stardust Dragon Hibrit (`93.6` · `Warding`) | ≈ Zenith + Stardust Dragon Hibrit (`94.3` · `Menacing`) | ≈ Terrarian Melee (`95.1` · `Armored`) | ≈ Terrarian Melee (`94.4` · `Armored`) |
| 31 | Champion of Spirit | Post-ML (Champion #7) | Zenith + Stardust Dragon Hibrit (`93.2` · `Menacing`) | ≈ Zenith + Stardust Dragon Hibrit (`93.7` · `Menacing`) | Terrarian Melee (`94.7` · `Armored`) | Terrarian Melee (`94.0` · `Armored`) |
| 32 | Champion of Will | Post-ML (Champion #8) | Zenith + Big Brain Buster Hibrit (`93.5` · `Warding`) | ≈ Zenith + Big Brain Buster Hibrit (`94.2` · `Menacing`) | ≈ Terrarian Melee (`95.1` · `Armored`) | ≈ Terrarian Melee (`94.4` · `Armored`) |
| 33 | Eridanus, Champion of Cosmos | Post-ML (Post-ML #9) | ≈ Zenith + Big Brain Buster Hibrit (`92.0` · `Menacing`) | ≈ Terrarian Melee (`92.0` · `Menacing`) | Terrarian Melee (`93.3` · `Menacing`) | ≈ Terrarian Melee (`92.3` · `Menacing`) |
| 34 | Abominationn | Post-ML (Post-ML #10) | Terrarian Melee (`89.3` · `Menacing`) | 4 Sınıf Rotasyonu (`90.4` · `Menacing`) | ≈ 4 Sınıf Rotasyonu (`91.5` · `Armored`) | ≈ 4 Sınıf Rotasyonu (`90.2` · `Armored`) |
| 35 | Mutant | Post-ML (FINAL BOSS) | ≈ 4 Sınıf Rotasyonu (`61.6` · `Menacing`) | ≈ 4 Sınıf Rotasyonu (`87.5` · `Menacing`) | ≈ 4 Sınıf Rotasyonu (`87.7` · `Armored`) | ≈ 4 Sınıf Rotasyonu (`81.0` · `Armored`) |
<!-- /MOTOR -->

---

## 3. 35 Boss İçin Detaylı 5-Sınıf Karşılaştırması ve #1 OP Build Reçeteleri

<!-- MOTOR:details -->
### #1. Trojan Squirrel *(Pre-HM, Pre-Boss #1)*

- HP: Classic `1,850` · Expert `3,700` · Eternity `3,700` · Masochist `5,550`
- Savunma: vanilla `2` / Eternity `2` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Sandgun Ranger *(Ranged)* | `98.4` | `87.9` | `86.6` (Warding · 234 · 16 sn) | `85.7` (Warding · 278 · 20 sn) |
| 2 | Blood Rain Bow + Vampire Frog Hibrit *(Karma)* | `98.3` | `87.6` | `86.3` (Warding · 211 · 18 sn) | `85.4` (Warding · 256 · 22 sn) |
| 3 | Ruby Staff Mage *(Magic)* | `98.1` | `86.7` | `85.8` (Warding · 186 · 20 sn) | `85.0` (Warding · 220 · 25 sn) |
| 4 | Snapthorn + Vampire Frog Summoner *(Summoner)* | `98.0` | `86.4` | `85.2` (Warding · 176 · 21 sn) | `84.4` (Warding · 186 · 30 sn) |
| 5 | Starfury Melee *(Melee)* | `98.0` | `86.7` | `85.2` (Warding · 166 · 22 sn) | `84.4` (Warding · 177 · 31 sn) |

**Eternity #1: Sandgun Ranger** (Ranged) · `86.6` puan · `Warding` · ~234 DPS · ~16 sn

≈ **Yakın seçenekler:** Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Sandgun` (`Sand Blocks`) · **destek:** `Vampire Frog Staff`, `Death Bloom`
- **Zırh:** `Platinum Armor`
- **Aksesuarlar (5):** `Dunerider Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Ancient Cobalt Enchantment`, `Sandstorm in a Bottle`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-4.8` puan).
- Karma (`86.3` · kolaylık `4.5`): `Blood Rain Bow` (`Jester's Arrow`) + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Magic (`85.8` · kolaylık `4.5`): `Ruby Staff` + `Vampire Frog Staff`, `Death Bloom` · `Jungle Armor`
- Summoner (`85.2` · kolaylık `4.0`): `Snapthorn` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Melee (`85.2` · kolaylık `4.5`): `Starfury` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- **Masochist #1:** Sandgun Ranger (`85.7` · `Warding`): **`Platinum Armor`** · `Dunerider Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Ancient Cobalt Enchantment`, `Sandstorm in a Bottle`, `Tungsten Enchantment`
- **Expert #1:** Sandgun Ranger (`87.9` · `Warding`): **`Platinum Armor`** · `Dunerider Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Ancient Cobalt Enchantment`, `Sandstorm in a Bottle`
- **Classic #1:** Sandgun Ranger (`98.4` · `Warding`): **`Platinum Armor`** · `Gladiator Enchantment`, `Fledgling Wings`, `Jungle Enchantment`, `Tungsten Enchantment`, `Sandstorm in a Bottle`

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
| 1 | Sandgun Ranger *(Ranged)* | `86.3` | `85.1` | `84.6` (Warding · 192 · 14 sn) | `84.1` (Warding · 194 · 18 sn) |
| 2 | Blood Rain Bow + Vampire Frog Hibrit *(Karma)* | `86.2` | `84.7` | `84.2` (Warding · 158 · 18 sn) | `83.5` (Warding · 190 · 19 sn) |
| 3 | Ruby Staff Mage *(Magic)* | `85.6` | `83.9` | `83.8` (Warding · 133 · 21 sn) | `82.9` (Warding · 165 · 22 sn) |
| 4 | Snapthorn + Dynamite Squirrel Summoner *(Summoner)* | `85.5` | `83.8` | `83.5` (Warding · 150 · 19 sn) | `82.3` (Warding · 147 · 24 sn) |
| 5 | Starfury Melee *(Melee)* | `85.7` | `83.9` | `83.4` (Warding · 131 · 21 sn) | `81.6` (Warding · 134 · 27 sn) |

**Eternity #1: Sandgun Ranger** (Ranged) · `84.6` puan · `Warding` · ~192 DPS · ~14 sn

≈ **Yakın seçenekler:** Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `3.5/5` · uzaktan vurur · bu boss uzakta duranı zorlar, nişan ister
- **Silah:** `Sandgun` (`Sand Blocks`) · **destek:** `Vampire Frog Staff`, `Death Bloom`
- **Zırh:** `Platinum Armor`
- **Aksesuarlar (5):** `Hermes Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Ancient Cobalt Enchantment`, `Sandstorm in a Bottle`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-6.3` puan).
- Karma (`84.2` · kolaylık `3.5`): `Blood Rain Bow` (`Jester's Arrow`) + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Magic (`83.8` · kolaylık `3.5`): `Ruby Staff` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Summoner (`83.5` · kolaylık `4.0`): `Snapthorn` + `Dynamite Squirrel Staff`, `Death Bloom` · `Platinum Armor`
- Melee (`83.4` · kolaylık `3.5`): `Starfury` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- **Masochist #1:** Sandgun Ranger (`84.1` · `Warding`): **`Platinum Armor`** · `Dunerider Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Ancient Cobalt Enchantment`, `Sandstorm in a Bottle`, `Rich Mahogany Enchantment`
- **Expert #1:** Sandgun Ranger (`85.1` · `Warding`): **`Platinum Armor`** · `Dunerider Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Ancient Cobalt Enchantment`, `Sandstorm in a Bottle`
- **Classic #1:** Sandgun Ranger (`86.3` · `Warding`): **`Platinum Armor`** · `Hermes Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Ancient Cobalt Enchantment`, `Sandstorm in a Bottle`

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
| 1 | Sandgun Ranger *(Ranged)* | `98.1` | `97.6` | `83.7` (Warding · 213 · 17 sn) | `82.6` (Warding · 245 · 19 sn) |
| 2 | Blood Rain Bow + Vampire Frog Hibrit *(Karma)* | `97.9` | `97.4` | `83.3` (Warding · 179 · 20 sn) | `81.8` (Warding · 211 · 22 sn) |
| 3 | Demon Scythe Mage *(Magic)* | `97.9` | `97.4` | `83.2` (Warding · 164 · 22 sn) | `81.3` (Warding · 196 · 24 sn) |
| 4 | Snapthorn + Dynamite Squirrel Summoner *(Summoner)* | `97.6` | `97.1` | `82.7` (Warding · 138 · 26 sn) | `80.0` (Warding · 205 · 23 sn) |
| 5 | Starfury Melee *(Melee)* | `97.6` | `97.1` | `82.5` (Warding · 151 · 24 sn) | `79.1` (Warding · 183 · 25 sn) |

**Eternity #1: Sandgun Ranger** (Ranged) · `83.7` puan · `Warding` · ~213 DPS · ~17 sn

≈ **Yakın seçenekler:** Karma, Magic. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Sandgun` (`Sand Blocks`) · **destek:** `Vampire Frog Staff`, `Death Bloom`
- **Zırh:** `Platinum Armor`
- **Aksesuarlar (5):** `Hermes Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Ancient Cobalt Enchantment`, `Slimy Shield`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-5.3` puan).
- Karma (`83.3` · kolaylık `4.5`): `Blood Rain Bow` (`Jester's Arrow`) + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Magic (`83.2` · kolaylık `4.0`): `Demon Scythe` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Summoner (`82.7` · kolaylık `4.0`): `Snapthorn` + `Dynamite Squirrel Staff`, `Death Bloom` · `Platinum Armor`
- Melee (`82.5` · kolaylık `4.5`): `Starfury` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- **Masochist #1:** Sandgun Ranger (`82.6` · `Warding`): **`Platinum Armor`** · `Dunerider Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Gladiator Enchantment`, `Slimy Shield`, `Ancient Cobalt Enchantment`
- **Expert #1:** Sandgun Ranger (`97.6` · `Warding`): **`Platinum Armor`** · `Hermes Boots`, `Fledgling Wings`, `Cactus Enchantment`, `Tungsten Enchantment`, `Gladiator Enchantment`
- **Classic #1:** Sandgun Ranger (`98.1` · `Warding/Menacing`): **`Platinum Armor`** · `Gladiator Enchantment`, `Fledgling Wings`, `Jungle Enchantment`, `Tungsten Enchantment`, `Shark Tooth Necklace`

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
| 1 | Sandgun Ranger *(Ranged)* | `86.0` | `84.5` | `84.4` (Menacing · 214 · 33 sn) | `82.6` (Warding · 204 · 52 sn) |
| 2 | Demon Scythe + Vampire Frog Hibrit *(Karma)* | `85.5` | `84.0` | `83.8` (Menacing · 189 · 37 sn) | `79.9` (Warding · 192 · 55 sn) |
| 3 | Gray Zapinator Mage *(Magic)* | `85.4` | `83.9` | `83.8` (Menacing · 186 · 38 sn) | `79.7` (Warding · 190 · 55 sn) |
| 4 | Snapthorn + Dynamite Squirrel Summoner *(Summoner)* | `84.8` | `83.0` | `82.3` (Menacing · 131 · 53 sn) | `74.3` (Warding · 129 · 82 sn) |
| 5 | Starfury Melee *(Melee)* | `85.1` | `83.2` | `81.4` (Warding/Menacing · 127 · 55 sn) | `71.5` (Warding · 113 · 93 sn) |

**Eternity #1: Sandgun Ranger** (Ranged) · `84.4` puan · `Menacing` · ~214 DPS · ~33 sn

≈ **Yakın seçenekler:** Karma, Magic. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.0/5` · uzaktan vurur · bu boss uzakta duranı zorlar, nişan ister
- **Silah:** `Sandgun` (`Sand Blocks`) · **destek:** `Vampire Frog Staff`, `Death Bloom`
- **Zırh:** `Explorer Armor`
- **Aksesuarlar (5):** `Shield of Cthulhu`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Slimy Shield`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-14.9` puan).
- Karma (`83.8` · kolaylık `4.5`): `Demon Scythe` + `Vampire Frog Staff`, `Death Bloom` · `Bramblemage Armor`
- Magic (`83.8` · kolaylık `4.0`): `Gray Zapinator` + `Vampire Frog Staff`, `Death Bloom` · `Bramblemage Armor`
- Summoner (`82.3` · kolaylık `4.5`): `Snapthorn` + `Dynamite Squirrel Staff`, `Death Bloom` · `Bramblemage Armor`
- Melee (`81.4` · kolaylık `4.0`): `Starfury` + `Vampire Frog Staff`, `Death Bloom` · `Bramblemage Armor`
- **Masochist #1:** Sandgun Ranger (`82.6` · `Warding`): **`Platinum Armor`** · `Shield of Cthulhu`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Gladiator Enchantment`, `Slimy Shield`
- **Expert #1:** Sandgun Ranger (`84.5` · `Warding`): **`Platinum Armor`** · `Shield of Cthulhu`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Ancient Cobalt Enchantment`
- **Classic #1:** Sandgun Ranger (`86.0` · `Warding`): **`Platinum Armor`** · `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Ancient Cobalt Enchantment`, `Bezoar`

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
| 1 | Demon Scythe Mage *(Magic)* | `84.9` | `84.1` | `79.0` (Menacing · 217 · 70 sn) | `71.3` (Warding · 173 · 111 sn) |
| 2 | Sandgun Ranger *(Ranged)* | `84.5` | `83.2` | `76.3` (Menacing · 168 · 90 sn) | `69.8` (Warding · 160 · 120 sn) |
| 3 | Gray Zapinator + Vampire Frog Hibrit *(Karma)* | `84.1` | `82.7` | `75.2` (Warding/Menacing · 157 · 96 sn) | `66.9` (Warding · 140 · 137 sn) |
| 4 | Sisyphean Gauntlet Melee *(Melee)* | `83.1` | `78.8` | `70.6` (Warding · 110 · 137 sn) | `62.1` (Warding · 112 · 171 sn) |
| 5 | Snapthorn + Vampire Frog Summoner *(Summoner)* | `82.8` | `77.7` | `68.9` (Warding/Menacing · 86 · 177 sn) | `60.3` (Warding · 103 · 186 sn) |

**Eternity #1: Demon Scythe Mage** (Magic) · `79.0` puan · `Menacing` · ~217 DPS · ~70 sn

≈ **Yakın seçenekler:** Ranged. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.0/5` · orta menzil · biraz yaklaşman gerekir, nişan ister
- **Silah:** `Demon Scythe` · **destek:** `Vampire Frog Staff`, `Death Bloom`
- **Zırh:** `Bramblemage Armor`
- **Aksesuarlar (5):** `Shield of Cthulhu`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Slimy Shield`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-20.0` puan).
- Ranged (`76.3` · kolaylık `4.5`): `Sandgun` (`Sand Blocks`) + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Karma (`75.2` · kolaylık `4.5`): `Gray Zapinator` + `Vampire Frog Staff`, `Death Bloom` · `Bramblemage Armor`
- Melee (`70.6` · kolaylık `3.0`): `Sisyphean Gauntlet` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Summoner (`68.9` · kolaylık `4.0`): `Snapthorn` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- **Masochist #1:** Demon Scythe Mage (`71.3` · `Warding`): **`Platinum Armor`** · `Shield of Cthulhu`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Slimy Shield`, `Gladiator Enchantment`
- **Expert #1:** Demon Scythe Mage (`84.1` · `Warding`): **`Bramblemage Armor`** · `Shield of Cthulhu`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Bezoar`
- **Classic #1:** Demon Scythe Mage (`84.9` · `Warding`): **`Bramblemage Armor`** · `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Bezoar`, `Ancient Cobalt Enchantment`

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
| 1 | Demon Scythe Mage *(Magic)* | `86.5` | `86.3` | `83.6` (Menacing · 210 · 38 sn) | `80.8` (Warding · 178 · 57 sn) |
| 2 | Lightning Glaive Melee *(Melee)* | `86.6` | `85.7` | `82.9` (Warding/Menacing · 148 · 54 sn) | `75.5` (Warding · 137 · 74 sn) |
| 3 | Spirit Longbow + Vampire Frog Hibrit *(Karma)* | `86.4` | `85.8` | `82.8` (Warding/Menacing · 151 · 53 sn) | `76.2` (Warding · 142 · 71 sn) |
| 4 | Sandgun Ranger *(Ranged)* | `86.4` | `85.9` | `82.1` (Warding · 158 · 51 sn) | `78.6` (Warding · 160 · 63 sn) |
| 5 | Snapthorn + Dynamite Squirrel Summoner *(Summoner)* | `85.9` | `85.2` | `81.5` (Menacing · 144 · 55 sn) | `73.9` (Warding · 151 · 67 sn) |

**Eternity #1: Demon Scythe Mage** (Magic) · `83.6` puan · `Menacing` · ~210 DPS · ~38 sn

≈ **Yakın seçenekler:** Melee, Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.0/5` · orta menzil · biraz yaklaşman gerekir, nişan ister
- **Silah:** `Demon Scythe` · **destek:** `Vampire Frog Staff`, `Death Bloom`
- **Zırh:** `Bramblemage Armor`
- **Aksesuarlar (5):** `Shield of Cthulhu`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Slimy Shield`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-17.4` puan).
- Melee (`82.9` · kolaylık `4.0`): `Lightning Glaive` + `Vampire Frog Staff`, `Death Bloom` · `Obsidian Armor`
- Karma (`82.8` · kolaylık `4.5`): `Spirit Longbow` (`Jester's Arrow`) + `Vampire Frog Staff`, `Death Bloom` · `Obsidian Armor`
- Ranged (`82.1` · kolaylık `4.5`): `Sandgun` (`Sand Blocks`) + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Summoner (`81.5` · kolaylık `4.0`): `Snapthorn` + `Dynamite Squirrel Staff`, `Death Bloom` · `Obsidian Armor`
- **Masochist #1:** Demon Scythe Mage (`80.8` · `Warding`): **`Bramblemage Armor`** · `Shield of Cthulhu`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Slimy Shield`, `Worm Scarf`
- **Expert #1:** Demon Scythe Mage (`86.3` · `Warding`): **`Bramblemage Armor`** · `Shield of Cthulhu`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Bezoar`
- **Classic #1:** Lightning Glaive Melee (`86.6` · `Warding`): **`Obsidian Armor`** · `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Ancient Cobalt Enchantment`, `Bezoar`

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
| 1 | Star Cannon Ranger *(Ranged)* | `88.6` | `88.8` | `86.9` (Warding · 253 · 19 sn) | `87.2` (Warding · 253 · 24 sn) |
| 2 | Sandgun + Imp Hibrit *(Karma)* | `88.1` | `88.0` | `86.8` (Warding · 234 · 20 sn) | `87.1` (Warding · 234 · 26 sn) |
| 3 | Gilded Sceptre Mage *(Magic)* | `88.2` | `87.6` | `86.7` (Menacing · 143 · 33 sn) | `86.8` (Warding · 176 · 34 sn) |
| 4 | Lightning Glaive Melee *(Melee)* | `87.9` | `87.7` | `86.5` (Menacing · 201 · 24 sn) | `86.6` (Warding · 211 · 29 sn) |
| 5 | Snapthorn + Dynamite Squirrel Summoner *(Summoner)* | `87.2` | `86.8` | `85.8` (Warding · 185 · 26 sn) | `85.5` (Warding · 180 · 34 sn) |

**Eternity #1: Star Cannon Ranger** (Ranged) · `86.9` puan · `Warding` · ~253 DPS · ~19 sn

≈ **Yakın seçenekler:** Karma, Magic, Melee. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Star Cannon` (`Fallen Stars`) · **destek:** `Imp Staff`, `Death Bloom`
- **Zırh:** `Crimson Armor`
- **Aksesuarlar (5):** `Shield of Cthulhu`, `Frostspark Boots`, `Bundle of Horseshoe Balloons`, `Jungle Enchantment`, `Fossil Enchantment`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-7.9` puan).
- Karma (`86.8` · kolaylık `4.5`): `Sandgun` (`Sand Blocks`) + `Imp Staff`, `Death Bloom` · `Crimson Armor`
- Magic (`86.7` · kolaylık `5.0`): `Gilded Sceptre` + `Imp Staff`, `Death Bloom` · `Crimson Armor`
- Melee (`86.5` · kolaylık `4.0`): `Lightning Glaive` + `Imp Staff`, `Death Bloom` · `Molten Armor`
- Summoner (`85.8` · kolaylık `4.0`): `Snapthorn` + `Dynamite Squirrel Staff`, `Death Bloom` · `Obsidian Armor`
- **Masochist #1:** Star Cannon Ranger (`87.2` · `Warding`): **`Crimson Armor`** · `Shield of Cthulhu`, `Frostspark Boots`, `Bundle of Horseshoe Balloons`, `Jungle Enchantment`, `Fossil Enchantment`, `Bezoar`
- **Expert #1:** Star Cannon Ranger (`88.8` · `Warding`): **`Crimson Armor`** · `Shield of Cthulhu`, `Frostspark Boots`, `Bundle of Horseshoe Balloons`, `Jungle Enchantment`, `Fossil Enchantment`
- **Classic #1:** Star Cannon Ranger (`88.6` · `Warding`): **`Crimson Armor`** · `Frostspark Boots`, `Bundle of Horseshoe Balloons`, `Jungle Enchantment`, `Fossil Enchantment`, `Meteor Enchantment`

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
| 1 | The Bee's Knees Ranger *(Ranged)* | `91.1` | `88.6` | `88.4` (Menacing · 340 · 38 sn) | `87.0` (Armored · 291 · 57 sn) |
| 2 | Beenades + Imp Hibrit *(Karma)* | `89.6` | `86.5` | `86.9` (Menacing · 231 · 56 sn) | `83.7` (Armored · 249 · 66 sn) |
| 3 | Flamarang Melee *(Melee)* | `89.0` | `86.6` | `85.9` (Warding · 248 · 52 sn) | `83.4` (Armored · 264 · 62 sn) |
| 4 | Demon Scythe Mage *(Magic)* | `88.5` | `85.9` | `85.7` (Menacing · 234 · 55 sn) | `82.4` (Armored · 259 · 64 sn) |
| 5 | Snapthorn + Dynamite Squirrel Summoner *(Summoner)* | `87.9` | `84.3` | `83.3` (Armored · 206 · 63 sn) | `78.5` (Armored · 183 · 90 sn) |

**Eternity #1: The Bee's Knees Ranger** (Ranged) · `88.4` puan · `Menacing` · ~340 DPS · ~38 sn

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `The Bee's Knees` (`Wooden Arrows`) · **destek:** `Imp Staff`, `Hive Staff`
- **Zırh:** `Crimson Armor`
- **Aksesuarlar (5):** `The Queen's Stinger`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Fossil Enchantment`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Honeyed Goggles` (`-12.8` puan).
- Karma (`86.9` · kolaylık `4.5`): `Beenades` + `Imp Staff`, `Hive Staff` · `Crimson Armor`
- Melee (`85.9` · kolaylık `4.0`): `Flamarang` + `Imp Staff`, `Hive Staff` · `Molten Armor`
- Magic (`85.7` · kolaylık `4.0`): `Demon Scythe` + `Imp Staff`, `Hive Staff` · `Crimson Armor`
- Summoner (`83.3` · kolaylık `4.0`): `Snapthorn` + `Dynamite Squirrel Staff`, `Hive Staff` · `Obsidian Armor`
- **Masochist #1:** The Bee's Knees Ranger (`87.0` · `Armored`): **`Crimson Armor`** · `The Queen's Stinger`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Fossil Enchantment`, `Worm Scarf`
- **Expert #1:** The Bee's Knees Ranger (`88.6` · `Warding`): **`Crimson Armor`** · `Shield of Cthulhu`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Fossil Enchantment`
- **Classic #1:** The Bee's Knees Ranger (`91.1` · `Warding`): **`Crimson Armor`** · `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Jungle Enchantment`, `Fossil Enchantment`, `Meteor Enchantment`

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
| 1 | The Bee's Knees Ranger *(Ranged)* | `97.4` | `89.4` | `88.5` (Menacing · 377 · 35 sn) | `87.6` (Warding · 342 · 49 sn) |
| 2 | Book of Skulls Mage *(Magic)* | `97.1` | `88.6` | `87.7` (Menacing · 318 · 41 sn) | `86.8` (Warding · 277 · 60 sn) |
| 3 | Beenades + Dynamite Squirrel Hibrit *(Karma)* | `97.1` | `87.8` | `87.5` (Menacing · 284 · 46 sn) | `86.5` (Warding/Menacing · 269 · 62 sn) |
| 4 | Lightning Glaive Melee *(Melee)* | `97.1` | `86.9` | `86.3` (Warding/Menacing · 250 · 52 sn) | `84.4` (Warding · 270 · 62 sn) |
| 5 | Spinal Tap + Dynamite Squirrel Summoner *(Summoner)* | `96.7` | `87.0` | `86.0` (Armored · 277 · 47 sn) | `83.8` (Warding · 257 · 65 sn) |

**Eternity #1: The Bee's Knees Ranger** (Ranged) · `88.5` puan · `Menacing` · ~377 DPS · ~35 sn

≈ **Yakın seçenekler:** Magic. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `The Bee's Knees` (`Wooden Arrows`) · **destek:** `Dynamite Squirrel Staff`, `Hive Staff`
- **Zırh:** `Crimson Armor`
- **Aksesuarlar (5):** `The Queen's Stinger`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Fossil Enchantment`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-14.9` puan). Bu bossa yakınken uçan binekten düşersin, yalnız yürüyen binek işe yarar.
- Magic (`87.7` · kolaylık `5.0`): `Book of Skulls` + `Dynamite Squirrel Staff`, `Hive Staff` · `Crimson Armor`
- Karma (`87.5` · kolaylık `4.0`): `Beenades` + `Dynamite Squirrel Staff`, `Hive Staff` · `Crimson Armor`
- Melee (`86.3` · kolaylık `3.5`): `Lightning Glaive` + `Dynamite Squirrel Staff`, `Hive Staff` · `Molten Armor`
- Summoner (`86.0` · kolaylık `3.5`): `Spinal Tap` + `Dynamite Squirrel Staff`, `Hive Staff` · `Obsidian Armor`
- **Masochist #1:** The Bee's Knees Ranger (`87.6` · `Warding`): **`Crimson Armor`** · `The Queen's Stinger`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Fossil Enchantment`, `Slimy Shield`
- **Expert #1:** The Bee's Knees Ranger (`89.4` · `Warding`): **`Crimson Armor`** · `Shield of Cthulhu`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Fossil Enchantment`
- **Classic #1:** The Bee's Knees Ranger (`97.4` · `Warding`): **`Platinum Armor`** · `Stinger Necklace`, `Bundle of Horseshoe Balloons`, `Obsidian Enchantment`, `Obsidian Shield`, `Molten Enchantment`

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
| 1 | The Bee's Knees Ranger *(Ranged)* | `90.6` | `88.7` | `87.8` (Menacing · 377 · 51 sn) | `87.4` (Armored · 327 · 63 sn) |
| 2 | Book of Skulls Mage *(Magic)* | `89.9` | `87.8` | `87.0` (Menacing · 318 · 61 sn) | `85.7` (Armored · 277 · 74 sn) |
| 3 | Beenades + Dynamite Squirrel Hibrit *(Karma)* | `89.4` | `87.2` | `86.8` (Menacing · 284 · 68 sn) | `85.1` (Armored · 294 · 70 sn) |
| 4 | Flamarang Melee *(Melee)* | `88.3` | `86.5` | `85.0` (Warding · 264 · 73 sn) | `83.8` (Armored · 297 · 69 sn) |
| 5 | Spinal Tap + Dynamite Squirrel Summoner *(Summoner)* | `88.0` | `86.2` | `83.7` (Armored · 275 · 70 sn) | `81.5` (Armored · 256 · 81 sn) |

**Eternity #1: The Bee's Knees Ranger** (Ranged) · `87.8` puan · `Menacing` · ~377 DPS · ~51 sn

≈ **Yakın seçenekler:** Magic. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `The Bee's Knees` (`Wooden Arrows`) · **destek:** `Dynamite Squirrel Staff`, `Hive Staff`
- **Zırh:** `Crimson Armor`
- **Aksesuarlar (5):** `The Queen's Stinger`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Fossil Enchantment`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Honeyed Goggles` (`-13.5` puan).
- Magic (`87.0` · kolaylık `5.0`): `Book of Skulls` + `Dynamite Squirrel Staff`, `Hive Staff` · `Crimson Armor`
- Karma (`86.8` · kolaylık `4.5`): `Beenades` + `Dynamite Squirrel Staff`, `Hive Staff` · `Crimson Armor`
- Melee (`85.0` · kolaylık `4.0`): `Flamarang` + `Dynamite Squirrel Staff`, `Hive Staff` · `Molten Armor`
- Summoner (`83.7` · kolaylık `4.0`): `Spinal Tap` + `Dynamite Squirrel Staff`, `Hive Staff` · `Obsidian Armor`
- **Masochist #1:** The Bee's Knees Ranger (`87.4` · `Armored`): **`Crimson Armor`** · `The Queen's Stinger`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Fossil Enchantment`, `Crimson Enchantment`
- **Expert #1:** The Bee's Knees Ranger (`88.7` · `Warding`): **`Crimson Armor`** · `Shield of Cthulhu`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Fossil Enchantment`
- **Classic #1:** The Bee's Knees Ranger (`90.6` · `Warding`): **`Crimson Armor`** · `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Jungle Enchantment`, `Fossil Enchantment`, `Meteor Enchantment`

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
| 1 | Star Cannon + Dynamite Squirrel Hibrit *(Karma)* | `88.8` | `89.3` | `84.3` (Armored · 445 · 48 sn) | `77.6` (Armored · 492 · 50 sn) |
| 2 | The Bee's Knees Ranger *(Ranged)* | `89.1` | `89.1` | `84.3` (Armored · 373 · 57 sn) | `76.7` (Armored · 433 · 56 sn) |
| 3 | Book of Skulls Mage *(Magic)* | `88.4` | `88.4` | `82.7` (Armored · 324 · 66 sn) | `74.6` (Armored · 382 · 64 sn) |
| 4 | Night's Edge Melee *(Melee)* | `87.3` | `87.4` | `80.9` (Armored · 353 · 60 sn) | `72.2` (Armored · 353 · 69 sn) |
| 5 | Spinal Tap + Dynamite Squirrel Summoner *(Summoner)* | `87.0` | `87.0` | `79.9` (Armored · 331 · 64 sn) | `70.5` (Armored · 331 · 74 sn) |

**Eternity #1: Star Cannon + Dynamite Squirrel Hibrit** (Karma) · `84.3` puan · `Armored` · ~445 DPS · ~48 sn

≈ **Yakın seçenekler:** Ranged, Magic. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Star Cannon` (`Fallen Stars`) · **destek:** `Dynamite Squirrel Staff`, `Hive Staff`
- **Zırh:** `Crimson Armor`
- **Aksesuarlar (5):** `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Bee Enchantment`, `Biotonic`, `Jungle Enchantment`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Honeyed Goggles` (`-18.2` puan).
- Ranged (`84.3` · kolaylık `5.0`): `The Bee's Knees` (`Wooden Arrows`) + `Dynamite Squirrel Staff`, `Hive Staff` · `Crimson Armor`
- Magic (`82.7` · kolaylık `5.0`): `Book of Skulls` + `Dynamite Squirrel Staff`, `Hive Staff` · `Crimson Armor`
- Melee (`80.9` · kolaylık `4.0`): `Night's Edge` + `Dynamite Squirrel Staff`, `Hive Staff` · `Nekomi Armor`
- Summoner (`79.9` · kolaylık `4.0`): `Spinal Tap` + `Dynamite Squirrel Staff`, `Hive Staff` · `Nekomi Armor`
- **Masochist #1:** Star Cannon + Dynamite Squirrel Hibrit (`77.6` · `Armored`): **`Nekomi Armor`** · `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Bee Enchantment`, `Biotonic`, `Crimson Enchantment`, `Worm Scarf`
- **Expert #1:** Star Cannon + Dynamite Squirrel Hibrit (`89.3` · `Warding`): **`Nekomi Armor`** · `Zephyrus Boots`, `Shield of Cthulhu`, `Fossil Enchantment`, `Bee Enchantment`, `Jungle Enchantment`
- **Classic #1:** The Bee's Knees Ranger (`89.1` · `Warding`): **`Nekomi Armor`** · `Zephyrus Boots`, `Jungle Enchantment`, `Fossil Enchantment`, `Meteor Enchantment`, `Crimson Enchantment`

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
| 1 | Medusa Head Mage *(Magic)* | `88.8` | `87.4` | `90.7` (Warding · 799 · 41 sn) | `90.1` (Warding · 815 · 52 sn) |
| 2 | Cursed Flames + Pirate Hibrit *(Karma)* | `89.4` | `88.9` | `90.1` (Warding · 900 · 37 sn) | `89.5` (Warding · 915 · 46 sn) |
| 3 | Fetid Baghnakhs Melee *(Melee)* | `89.4` | `88.9` | `90.1` (Warding · 900 · 37 sn) | `89.5` (Warding · 915 · 46 sn) |
| 4 | Onyx Blaster Ranger *(Ranged)* | `89.2` | `88.8` | `89.9` (Warding · 846 · 39 sn) | `89.3` (Warding · 861 · 49 sn) |
| 5 | Cool Whip + Overgrown Key Summoner *(Summoner)* | `88.0` | `86.4` | `88.1` (Menacing · 558 · 59 sn) | `87.7` (Warding · 607 · 70 sn) |

**Eternity #1: Medusa Head Mage** (Magic) · `90.7` puan · `Warding` · ~799 DPS · ~41 sn

≈ **Yakın seçenekler:** Karma, Melee, Ranged. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · orta menzil · biraz yaklaşman gerekir
- **Silah:** `Medusa Head` · **destek:** `Pirate Staff`, `Queen Spider Staff`, `Golden Shower`
- **Zırh:** `Adamantite Armor`
- **Aksesuarlar (6):** `Frozen Wings`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Fossil Enchantment`, `Ankh Shield`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Scaly Truffle` (`-5.1` puan).
- Karma (`90.1` · kolaylık `4.0`): `Cursed Flames` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Adamantite Armor`
- Melee (`90.1` · kolaylık `3.5`): `Fetid Baghnakhs` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Adamantite Armor`
- Ranged (`89.9` · kolaylık `4.0`): `Onyx Blaster` (`Ichor Bullets`) + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Adamantite Armor`
- Summoner (`88.1` · kolaylık `4.0`): `Cool Whip` + `Overgrown Key`, `Queen Spider Staff`, `Golden Shower` · `Nekomi Armor`
- **Masochist #1:** Medusa Head Mage (`90.1` · `Warding`): **`Adamantite Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Fossil Enchantment`, `Ankh Shield`, `Star Veil`
- **Expert #1:** Cursed Flames + Pirate Hibrit (`88.9` · `Warding`): **`Adamantite Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Shield of Cthulhu`, `Fossil Enchantment`, `Ankh Shield`, `Crimson Enchantment`
- **Classic #1:** Cursed Flames + Pirate Hibrit (`89.4` · `Warding`): **`Adamantite Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Jungle Enchantment`, `Fossil Enchantment`, `Ankh Shield`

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
| 1 | Medusa Head Mage *(Magic)* | `88.9` | `83.9` | `89.1` (Menacing · 983 · 51 sn) | `86.9` (Armored · 900 · 83 sn) |
| 2 | The Bee's Knees Ranger *(Ranged)* | `89.9` | `86.6` | `89.0` (Menacing · 835 · 60 sn) | `84.6` (Armored · 743 · 101 sn) |
| 3 | Book of Skulls + Spider Hibrit *(Karma)* | `89.7` | `86.6` | `88.8` (Menacing · 839 · 60 sn) | `84.6` (Armored · 773 · 97 sn) |
| 4 | Fetid Baghnakhs Melee *(Melee)* | `89.3` | `87.8` | `88.3` (Menacing · 1090 · 46 sn) | `87.6` (Armored · 1020 · 74 sn) |
| 5 | Cool Whip + Slime Queen's Scepter Summoner *(Summoner)* | `88.0` | `85.3` | `87.1` (Armored · 784 · 64 sn) | `83.5` (Armored · 785 · 96 sn) |

**Eternity #1: Medusa Head Mage** (Magic) · `89.1` puan · `Menacing` · ~983 DPS · ~51 sn

≈ **Yakın seçenekler:** Ranged, Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.0/5` · orta menzil · biraz yaklaşman gerekir
- **Silah:** `Medusa Head` · **destek:** `Spider Staff`, `Queen Spider Staff`, `Golden Shower`
- **Zırh:** `Nekomi Armor`
- **Aksesuarlar (6):** `Gelic Wings`, `Terraspark Boots`, `Supreme Deathbringer Fairy`, `Fossil Enchantment`, `Sparkling Adoration`, `Star Veil`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Scaly Truffle` (`-7.7` puan).
- Ranged (`89.0` · kolaylık `4.0`): `The Bee's Knees` (`Wooden Arrows`) + `Spider Staff`, `Queen Spider Staff`, `Golden Shower` · `Nekomi Armor`
- Karma (`88.8` · kolaylık `4.0`): `Book of Skulls` + `Spider Staff`, `Queen Spider Staff`, `Golden Shower` · `Nekomi Armor`
- Melee (`88.3` · kolaylık `3.0`): `Fetid Baghnakhs` + `Spider Staff`, `Queen Spider Staff`, `Golden Shower` · `Nekomi Armor`
- Summoner (`87.1` · kolaylık `3.5`): `Cool Whip` + `Slime Queen's Scepter`, `Queen Spider Staff`, `Golden Shower` · `Spider Armor`
- **Masochist #1:** Fetid Baghnakhs Melee (`87.6` · `Armored`): **`Adamantite Armor`** · `Gelic Wings`, `Terraspark Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Crimson Enchantment`, `Star Veil`, `Fossil Enchantment` · **En rahat:** Medusa Head Mage
- **Expert #1:** Fetid Baghnakhs Melee (`87.8` · `Warding`): **`Adamantite Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Shield of Cthulhu`, `Fossil Enchantment`, `Crimson Enchantment`, `Ankh Shield` · **En rahat:** Book of Skulls + Spider Hibrit
- **Classic #1:** The Bee's Knees Ranger (`89.9` · `Warding`): **`Adamantite Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Crystal Assassin Enchantment`, `Fossil Enchantment`, `Ankh Shield`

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
| 1 | Naval Rustrifle Ranger *(Ranged)* | `87.3` | `81.9` | `81.4` (Menacing · 1091 · 110 sn) | `78.4` (Menacing · 1135 · 135 sn) |
| 2 | Cursed Flames Mage *(Magic)* | `85.0` | `79.2` | `79.6` (Menacing · 948 · 126 sn) | `76.8` (Menacing · 990 · 155 sn) |
| 3 | Daedalus Stormbow + Pirate Hibrit *(Karma)* | `88.2` | `85.2` | `79.6` (Menacing · 949 · 126 sn) | `76.8` (Menacing · 991 · 154 sn) |
| 4 | Fetid Baghnakhs Melee *(Melee)* | `82.7` | `77.3` | `78.7` (Menacing · 884 · 136 sn) | `76.0` (Menacing · 923 · 166 sn) |
| 5 | Cool Whip + Slime Queen's Scepter Summoner *(Summoner)* | `76.7` | `72.3` | `73.9` (Menacing · 659 · 182 sn) | `71.7` (Warding/Menacing · 630 · 243 sn) |

**Eternity #1: Naval Rustrifle Ranger** (Ranged) · `81.4` puan · `Menacing` · ~1091 DPS · ~110 sn

≈ **Yakın seçenekler:** Magic, Karma, Melee. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Naval Rustrifle` (`Ichor Bullets`) · **destek:** `Pirate Staff`, `Queen Spider Staff`, `Golden Shower`
- **Zırh:** `Adamantite Armor`
- **Aksesuarlar (6):** `Gelic Wings`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Fossil Enchantment`, `Star Veil`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Scaly Truffle` (`-10.5` puan).
- Magic (`79.6` · kolaylık `4.5`): `Cursed Flames` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Adamantite Armor`
- Karma (`79.6` · kolaylık `4.5`): `Daedalus Stormbow` (`Holy Arrows`) + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Adamantite Armor`
- Melee (`78.7` · kolaylık `3.0`): `Fetid Baghnakhs` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Adamantite Armor`
- Summoner (`73.9` · kolaylık `4.0`): `Cool Whip` + `Slime Queen's Scepter`, `Queen Spider Staff`, `Golden Shower` · `Spider Armor`
- **Masochist #1:** Naval Rustrifle Ranger (`78.4` · `Menacing`): **`Adamantite Armor`** · `Gelic Wings`, `Terraspark Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Crimson Enchantment`, `Star Veil`, `Biotonic`
- **Expert #1:** Daedalus Stormbow + Pirate Hibrit (`85.2` · `Menacing`): **`Adamantite Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Shield of Cthulhu`, `Fossil Enchantment`, `Star Veil`, `Adamantite Enchantment`
- **Classic #1:** Daedalus Stormbow + Pirate Hibrit (`88.2` · `Menacing`): **`Adamantite Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Crystal Assassin Enchantment`, `Fossil Enchantment`, `Ankh Shield`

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
| 1 | Medusa Head Mage *(Magic)* | `89.2` | `86.6` | `88.6` (Menacing · 774 · 70 sn) | `85.9` (Armored · 878 · 79 sn) |
| 2 | Naval Rustrifle + Pirate Hibrit *(Karma)* | `90.4` | `89.9` | `88.5` (Menacing · 952 · 57 sn) | `88.1` (Menacing · 1165 · 60 sn) |
| 3 | Phantom Phoenix Ranger *(Ranged)* | `90.4` | `89.9` | `88.5` (Menacing · 940 · 58 sn) | `88.0` (Menacing · 1152 · 60 sn) |
| 4 | Fetid Baghnakhs Melee *(Melee)* | `90.1` | `89.6` | `88.1` (Menacing · 1011 · 54 sn) | `86.7` (Armored · 978 · 71 sn) |
| 5 | Voltaic Chain + Pirate Summoner *(Summoner)* | `89.4` | `88.4` | `87.4` (Menacing · 807 · 68 sn) | `84.1` (Menacing · 776 · 90 sn) |

**Eternity #1: Medusa Head Mage** (Magic) · `88.6` puan · `Menacing` · ~774 DPS · ~70 sn

≈ **Yakın seçenekler:** Karma, Ranged, Melee, Summoner. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · orta menzil · biraz yaklaşman gerekir
- **Silah:** `Medusa Head` · **destek:** `Pirate Staff`, `Queen Spider Staff`, `Golden Shower`
- **Zırh:** `Hallowed Armor`
- **Aksesuarlar (6):** `Gelic Wings`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Ankh Shield`, `Fossil Enchantment`, `Star Veil`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Scaly Truffle` (`-7.8` puan).
- Karma (`88.5` · kolaylık `4.5`): `Naval Rustrifle` (`Ichor Bullets`) + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Hallowed Armor`
- Ranged (`88.5` · kolaylık `4.5`): `Phantom Phoenix` (`Holy Arrows`) + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Hallowed Armor`
- Melee (`88.1` · kolaylık `3.0`): `Fetid Baghnakhs` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Hallowed Armor`
- Summoner (`87.4` · kolaylık `4.0`): `Voltaic Chain` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Obsidian Armor`
- **Masochist #1:** Naval Rustrifle + Pirate Hibrit (`88.1` · `Menacing`): **`Hallowed Armor`** · `Gelic Wings`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Fossil Enchantment`, `Star Veil`, `Biotonic`
- **Expert #1:** Naval Rustrifle + Pirate Hibrit (`89.9` · `Warding`): **`Adamantite Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Shield of Cthulhu`, `Fossil Enchantment`, `Crimson Enchantment`, `Ankh Shield`
- **Classic #1:** Naval Rustrifle + Pirate Hibrit (`90.4` · `Warding`): **`Hallowed Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Crystal Assassin Enchantment`, `Fossil Enchantment`, `Ankh Shield`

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
| 1 | Naval Rustrifle + Pirate Hibrit *(Karma)* | `88.8` | `87.9` | `89.1` (Warding · 855 · 70 sn) | `88.2` (Menacing · 1042 · 73 sn) |
| 2 | Phantom Phoenix Ranger *(Ranged)* | `88.9` | `88.4` | `89.1` (Warding · 861 · 70 sn) | `88.4` (Menacing · 1057 · 72 sn) |
| 3 | Medusa Head Mage *(Magic)* | `86.4` | `80.8` | `88.9` (Menacing · 844 · 71 sn) | `86.2` (Menacing · 860 · 89 sn) |
| 4 | Fetid Baghnakhs Melee *(Melee)* | `88.6` | `87.4` | `88.4` (Warding/Menacing · 855 · 70 sn) | `87.0` (Menacing · 961 · 80 sn) |
| 5 | Voltaic Chain + Slime Queen's Scepter Summoner *(Summoner)* | `87.9` | `85.7` | `87.3` (Menacing · 944 · 64 sn) | `84.9` (Warding/Menacing · 900 · 85 sn) |

**Eternity #1: Naval Rustrifle + Pirate Hibrit** (Karma) · `89.1` puan · `Warding` · ~855 DPS · ~70 sn

≈ **Yakın seçenekler:** Ranged, Magic, Melee, Summoner. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Naval Rustrifle` (`Ichor Bullets`) · **destek:** `Pirate Staff`, `Queen Spider Staff`, `Golden Shower`
- **Zırh:** `Hallowed Armor`
- **Aksesuarlar (6):** `Gelic Wings`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Fossil Enchantment`, `Ankh Shield`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Scaly Truffle` (`-6.3` puan).
- Ranged (`89.1` · kolaylık `4.5`): `Phantom Phoenix` (`Holy Arrows`) + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Hallowed Armor`
- Magic (`88.9` · kolaylık `4.5`): `Medusa Head` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Hallowed Armor`
- Melee (`88.4` · kolaylık `3.0`): `Fetid Baghnakhs` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Hallowed Armor`
- Summoner (`87.3` · kolaylık `4.0`): `Voltaic Chain` + `Slime Queen's Scepter`, `Queen Spider Staff`, `Golden Shower` · `Spider Armor`
- **Masochist #1:** Phantom Phoenix Ranger (`88.4` · `Menacing`): **`Hallowed Armor`** · `Gelic Wings`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Fossil Enchantment`, `Ankh Shield`, `Star Veil`
- **Expert #1:** Phantom Phoenix Ranger (`88.4` · `Warding/Menacing`): **`Adamantite Armor`** · `Frozen Wings`, `Terraspark Boots`, `Monk Enchantment`, `Fossil Enchantment`, `Ankh Shield`, `Jungle Enchantment`
- **Classic #1:** Phantom Phoenix Ranger (`88.9` · `Warding`): **`Hallowed Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Crystal Assassin Enchantment`, `Fossil Enchantment`, `Ankh Shield`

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
| 1 | Rainbow Rod Mage *(Magic)* | `89.0` | `81.5` | `87.5` (Menacing · 1223 · 78 sn) | `82.0` (Menacing · 1367 · 105 sn) |
| 2 | Chlorophyte Shotbow Ranger *(Ranged)* | `89.0` | `83.7` | `87.3` (Menacing · 1396 · 69 sn) | `81.4` (Warding · 1165 · 124 sn) |
| 3 | Naval Rustrifle + Optic Hibrit *(Karma)* | `88.7` | `82.1` | `83.9` (Menacing · 1245 · 77 sn) | `80.4` (Menacing · 1053 · 137 sn) |
| 4 | Fetid Baghnakhs Melee *(Melee)* | `88.5` | `80.7` | `83.2` (Warding/Menacing · 879 · 109 sn) | `79.8` (Menacing · 1002 · 144 sn) |
| 5 | Voltaic Chain + Slime Queen's Scepter Summoner *(Summoner)* | `87.8` | `78.7` | `82.4` (Menacing · 1009 · 95 sn) | `75.5` (Warding · 637 · 226 sn) |

**Eternity #1: Rainbow Rod Mage** (Magic) · `87.5` puan · `Menacing` · ~1223 DPS · ~78 sn

≈ **Yakın seçenekler:** Ranged, Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `3.5/5` · uzaktan vurur · bu boss uzakta duranı zorlar, nişan ister
- **Silah:** `Rainbow Rod` · **destek:** `Optic Staff`, `Queen Spider Staff`, `Golden Shower`
- **Zırh:** `Hallowed Armor`
- **Aksesuarlar (6):** `Gelic Wings`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Star Veil`, `Fossil Enchantment`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Scaly Truffle` (`-12.0` puan).
- Ranged (`87.3` · kolaylık `3.5`): `Chlorophyte Shotbow` (`Holy Arrows`) + `Optic Staff`, `Queen Spider Staff`, `Golden Shower` · `Adamantite Armor`
- Karma (`83.9` · kolaylık `3.5`): `Naval Rustrifle` (`Ichor Bullets`) + `Optic Staff`, `Queen Spider Staff`, `Golden Shower` · `Adamantite Armor`
- Melee (`83.2` · kolaylık `3.5`): `Fetid Baghnakhs` + `Optic Staff`, `Queen Spider Staff`, `Golden Shower` · `Turtle Armor`
- Summoner (`82.4` · kolaylık `4.0`): `Voltaic Chain` + `Slime Queen's Scepter`, `Queen Spider Staff`, `Golden Shower` · `Spider Armor`
- **Masochist #1:** Rainbow Rod Mage (`82.0` · `Menacing`): **`Adamantite Armor`** · `Gelic Wings`, `Terraspark Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Crimson Enchantment`, `Biotonic`, `Star Veil`
- **Expert #1:** Chlorophyte Shotbow Ranger (`83.7` · `Menacing`): **`Adamantite Armor`** · `Butterfly Wings`, `Terraspark Boots`, `Shield of Cthulhu`, `Crimson Enchantment`, `Star Veil`, `Fossil Enchantment`
- **Classic #1:** Chlorophyte Shotbow Ranger (`89.0` · `Menacing`): **`Hallowed Armor`** · `Butterfly Wings`, `Aeolus Boots`, `Monk Enchantment`, `Fossil Enchantment`, `Ankh Shield`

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
| 1 | Chlorophyte Shotbow Ranger *(Ranged)* | `90.7` | `89.2` | `84.8` (Warding/Menacing · 1120 · 75 sn) | `80.7` (Warding · 906 · 118 sn) |
| 2 | Lightslinger + Expixive Hibrit *(Karma)* | `90.7` | `89.2` | `84.6` (Warding/Menacing · 1110 · 76 sn) | `80.9` (Warding · 913 · 117 sn) |
| 3 | Crystalline Congregation Mage *(Magic)* | `91.4` | `89.8` | `84.4` (Menacing · 1143 · 74 sn) | `80.7` (Warding · 872 · 123 sn) |
| 4 | Durendal + Expixive Summoner *(Summoner)* | `90.3` | `88.9` | `82.7` (Warding · 1080 · 78 sn) | `75.1` (Warding · 628 · 170 sn) |
| 5 | Fetid Baghnakhs Melee *(Melee)* | `90.4` | `88.9` | `82.4` (Menacing · 876 · 96 sn) | `79.9` (Warding · 854 · 125 sn) |

**Eternity #1: Chlorophyte Shotbow Ranger** (Ranged) · `84.8` puan · `Warding/Menacing` · ~1120 DPS · ~75 sn

≈ **Yakın seçenekler:** Karma, Magic, Summoner, Melee. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Chlorophyte Shotbow` (`Holy Arrows`) · **destek:** `Expixive Staff`, `Queen Spider Staff`, `Golden Shower`
- **Zırh:** `Adamantite Armor`
- **Aksesuarlar (6):** `Gelic Wings`, `Terraspark Boots`, `Supreme Deathbringer Fairy`, `Biotonic`, `Crimson Enchantment`, `Star Veil`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Scaly Truffle` (`-15.8` puan).
- Karma (`84.6` · kolaylık `4.5`): `Lightslinger` (`Ichor Bullets`) + `Expixive Staff`, `Queen Spider Staff`, `Golden Shower` · `Adamantite Armor`
- Magic (`84.4` · kolaylık `5.0`): `Crystalline Congregation` + `Expixive Staff`, `Queen Spider Staff`, `Golden Shower` · `Adamantite Armor`
- Summoner (`82.7` · kolaylık `4.0`): `Durendal` + `Expixive Staff`, `Queen Spider Staff`, `Golden Shower` · `Spider Armor`
- Melee (`82.4` · kolaylık `3.0`): `Fetid Baghnakhs` + `Expixive Staff`, `Queen Spider Staff`, `Golden Shower` · `Turtle Armor`
- **Masochist #1:** Lightslinger + Expixive Hibrit (`80.9` · `Warding`): **`Turtle Armor`** · `Butterfly Wings`, `Supreme Deathbringer Fairy`, `Pure Heart`, `Jungle Enchantment`, `Crimson Enchantment`, `Star Veil`, `Biotonic`
- **Expert #1:** Crystalline Congregation Mage (`89.8` · `Menacing`): **`Hallowed Armor`** · `Butterfly Wings`, `Aeolus Boots`, `Shield of Cthulhu`, `Ankh Shield`, `Fossil Enchantment`, `Cross Necklace`
- **Classic #1:** Crystalline Congregation Mage (`91.4` · `Warding/Menacing`): **`Hallowed Armor`** · `Butterfly Wings`, `Aeolus Boots`, `Monk Enchantment`, `Ankh Shield`, `Fossil Enchantment`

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
| 1 | Stake Launcher Ranger *(Ranged)* | `89.4` | `88.1` | `86.8` (Warding/Menacing · 2158 · 74 sn) | `84.7` (Warding/Menacing · 2597 · 79 sn) |
| 2 | Snowman Cannon + Raven Hibrit *(Karma)* | `90.8` | `89.4` | `86.2` (Warding/Menacing · 2187 · 74 sn) | `83.1` (Warding · 2043 · 100 sn) |
| 3 | Scourge of the Corruptor Melee *(Melee)* | `90.3` | `89.3` | `85.9` (Menacing · 2230 · 72 sn) | `83.0` (Warding · 2300 · 89 sn) |
| 4 | Dark Harvest + Expixive Summoner *(Summoner)* | `89.0` | `87.4` | `84.1` (Menacing · 2182 · 74 sn) | `79.4` (Warding · 1765 · 116 sn) |
| 5 | Toxic Flask Mage *(Magic)* | `88.4` | `86.3` | `82.4` (Menacing · 1822 · 88 sn) | `78.8` (Menacing · 1692 · 121 sn) |

**Eternity #1: Stake Launcher Ranger** (Ranged) · `86.8` puan · `Warding/Menacing` · ~2158 DPS · ~74 sn

≈ **Yakın seçenekler:** Karma, Melee, Summoner. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Stake Launcher` (`Stakes`) · **destek:** `Raven Staff`, `Staff of the Frost Hydra`
- **Zırh:** `Shroomite Armor`
- **Aksesuarlar (6):** `Spooky Wings`, `Supreme Deathbringer Fairy`, `Star Veil`, `Pure Heart`, `Spectre Enchantment`, `Dubious Circuitry`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Ancient Horn` (`-9.3` puan). Bu bossa yakınken uçan binekten düşersin, yalnız yürüyen binek işe yarar.
- Karma (`86.2` · kolaylık `5.0`): `Snowman Cannon` (`Rocket III`) + `Raven Staff`, `Queen Spider Staff` · `Shroomite Armor`
- Melee (`85.9` · kolaylık `5.0`): `Scourge of the Corruptor` + `Raven Staff`, `Staff of the Frost Hydra` · `Turtle Armor`
- Summoner (`84.1` · kolaylık `4.0`): `Dark Harvest` + `Expixive Staff`, `Queen Spider Staff` · `Spooky Armor`
- Magic (`82.4` · kolaylık `4.5`): `Toxic Flask` + `Raven Staff`, `Queen Spider Staff` · `Hallowed Armor`
- **Masochist #1:** Stake Launcher Ranger (`84.7` · `Warding/Menacing`): **`Shroomite Armor`** · `Spooky Wings`, `Dubious Circuitry`, `Supreme Deathbringer Fairy`, `Pure Heart`, `Sparkling Adoration`, `Crimson Enchantment`, `Star Veil`
- **Expert #1:** Snowman Cannon + Raven Hibrit (`89.4` · `Warding`): **`Shroomite Armor`** · `Spooky Wings`, `Master Ninja Gear`, `Spectre Enchantment`, `Ankh Shield`, `Jungle Enchantment`, `Crimson Enchantment`
- **Classic #1:** Snowman Cannon + Raven Hibrit (`90.8` · `Menacing`): **`Shroomite Armor`** · `Spooky Wings`, `Master Ninja Gear`, `Spectre Enchantment`, `Ankh Shield`, `Jungle Enchantment`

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
| 1 | Snowman Cannon Ranger *(Ranged)* | `90.7` | `89.9` | `91.5` (Warding · 1675 · 45 sn) | `90.8` (Warding/Menacing · 1472 · 65 sn) |
| 2 | Scourge of the Corruptor Melee *(Melee)* | `90.4` | `90.1` | `91.4` (Menacing · 1780 · 42 sn) | `91.5` (Warding · 1761 · 54 sn) |
| 3 | Influx Waver + Raven Hibrit *(Karma)* | `89.5` | `89.4` | `90.6` (Warding · 1866 · 40 sn) | `90.8` (Warding · 1930 · 50 sn) |
| 4 | Bat Scepter Mage *(Magic)* | `90.2` | `89.4` | `90.3` (Menacing · 1121 · 67 sn) | `89.5` (Warding/Menacing · 1439 · 66 sn) |
| 5 | Morning Star + Expixive Summoner *(Summoner)* | `89.3` | `88.7` | `90.1` (Warding · 2148 · 35 sn) | `89.6` (Warding · 2157 · 44 sn) |

**Eternity #1: Snowman Cannon Ranger** (Ranged) · `91.5` puan · `Warding` · ~1675 DPS · ~45 sn

≈ **Yakın seçenekler:** Melee, Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `Snowman Cannon` (`Rocket III`) · **destek:** `Raven Staff`, `Staff of the Frost Hydra`, `Golden Shower`
- **Zırh:** `Shroomite Armor`
- **Aksesuarlar (6):** `Spooky Wings`, `Pure Heart`, `Supreme Deathbringer Fairy`, `Jungle Enchantment`, `Spectre Enchantment`, `Sparkling Adoration`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Witch's Broom` (`-0.6` puan).
- Melee (`91.4` · kolaylık `5.0`): `Scourge of the Corruptor` + `Raven Staff`, `Staff of the Frost Hydra`, `Golden Shower` · `Beetle Armor`
- Karma (`90.6` · kolaylık `4.5`): `Influx Waver` + `Raven Staff`, `Queen Spider Staff`, `Golden Shower` · `Beetle Armor`
- Magic (`90.3` · kolaylık `5.0`): `Bat Scepter` + `Raven Staff`, `Queen Spider Staff`, `Golden Shower` · `Beetle Armor`
- Summoner (`90.1` · kolaylık `4.0`): `Morning Star` + `Expixive Staff`, `Queen Spider Staff`, `Golden Shower` · `Spooky Armor`
- **Masochist #1:** Scourge of the Corruptor Melee (`91.5` · `Warding`): **`Beetle Armor`** · `Spooky Wings`, `Pure Heart`, `Supreme Deathbringer Fairy`, `Jungle Enchantment`, `Spectre Enchantment`, `Lihzahrd Treasure Box`, `Sparkling Adoration`
- **Expert #1:** Scourge of the Corruptor Melee (`90.1` · `Menacing`): **`Beetle Armor`** · `Spooky Wings`, `Master Ninja Gear`, `Spectre Enchantment`, `Ankh Shield`, `Jungle Enchantment`, `Crimson Enchantment`
- **Classic #1:** Snowman Cannon Ranger (`90.7` · `Menacing`): **`Shroomite Armor`** · `Spooky Wings`, `Master Ninja Gear`, `Spectre Enchantment`, `Ankh Shield`, `Jungle Enchantment`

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
| 1 | Influx Waver Melee *(Melee)* | `89.8` | `89.7` | `84.7` (Menacing · 1876 · 76 sn) | `76.9` (Armored · 1558 · 117 sn) |
| 2 | Scourge of the Corruptor + Raven Hibrit *(Karma)* | `90.9` | `90.7` | `84.6` (Menacing · 1752 · 82 sn) | `76.1` (Armored · 1444 · 126 sn) |
| 3 | Laser Machinegun Mage *(Magic)* | `90.1` | `89.6` | `80.5` (Menacing · 1483 · 96 sn) | `71.1` (Armored · 1185 · 154 sn) |
| 4 | Morning Star + Expixive Summoner *(Summoner)* | `89.8` | `89.3` | `80.2` (Armored · 1868 · 77 sn) | `68.9` (Armored · 2220 · 82 sn) |
| 5 | Stynger Ranger *(Ranged)* | `88.7` | `88.3` | `80.0` (Armored · 1621 · 88 sn) | `68.2` (Menacing · 2316 · 79 sn) |

**Eternity #1: Influx Waver Melee** (Melee) · `84.7` puan · `Menacing` · ~1876 DPS · ~76 sn

≈ **Yakın seçenekler:** Karma, Magic. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Influx Waver` · **destek:** `Raven Staff`, `Queen Spider Staff`, `Betsy's Wrath`
- **Zırh:** `Beetle Armor`
- **Aksesuarlar (6):** `Betsy's Wings`, `Crimson Enchantment`, `Supreme Deathbringer Fairy`, `Star Veil`, `Pure Heart`, `Biotonic`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Witch's Broom` (`-2.9` puan).
- Karma (`84.6` · kolaylık `5.0`): `Scourge of the Corruptor` + `Raven Staff`, `Queen Spider Staff`, `Betsy's Wrath` · `Beetle Armor`
- Magic (`80.5` · kolaylık `4.5`): `Laser Machinegun` + `Raven Staff`, `Queen Spider Staff`, `Betsy's Wrath` · `Beetle Armor`
- Summoner (`80.2` · kolaylık `3.5`): `Morning Star` + `Expixive Staff`, `Queen Spider Staff`, `Betsy's Wrath` · `Spooky Armor`
- Ranged (`80.0` · kolaylık `4.5`): `Stynger` (`Stynger Bolts`) + `Raven Staff`, `Queen Spider Staff`, `Betsy's Wrath` · `Shroomite Armor`
- **Masochist #1:** Influx Waver Melee (`76.9` · `Armored`): **`Beetle Armor`** · `Betsy's Wings`, `Pure Heart`, `Crimson Enchantment`, `Star Veil`, `Biotonic`, `Brain of Confusion`, `Master Ninja Gear`
- **Expert #1:** Scourge of the Corruptor + Raven Hibrit (`90.7` · `Menacing`): **`Beetle Armor`** · `Betsy's Wings`, `Master Ninja Gear`, `Ankh Shield`, `Spectre Enchantment`, `Jungle Enchantment`, `Crimson Enchantment`
- **Classic #1:** Scourge of the Corruptor + Raven Hibrit (`90.9` · `Menacing`): **`Hallowed Armor`** · `Betsy's Wings`, `Master Ninja Gear`, `Ankh Shield`, `Spectre Enchantment`, `Jungle Enchantment`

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
| 1 | Bubble Gun Mage *(Magic)* | `90.1` | `89.6` | `87.5` (Armored · 1595 · 80 sn) | `86.0` (Armored · 2224 · 73 sn) |
| 2 | Tsunami Ranger *(Ranged)* | `90.1` | `89.7` | `87.2` (Warding/Menacing · 1614 · 79 sn) | `85.1` (Armored · 2029 · 80 sn) |
| 3 | Flairon + Raven Hibrit *(Karma)* | `91.0` | `90.4` | `87.1` (Warding · 1703 · 75 sn) | `83.1` (Menacing · 1651 · 98 sn) |
| 4 | Influx Waver Melee *(Melee)* | `89.6` | `89.3` | `87.1` (Warding/Menacing · 1599 · 80 sn) | `85.5` (Armored · 2058 · 79 sn) |
| 5 | Morning Star + Expixive Summoner *(Summoner)* | `89.6` | `88.9` | `85.7` (Armored · 1651 · 77 sn) | `80.4` (Armored · 1469 · 111 sn) |

**Eternity #1: Bubble Gun Mage** (Magic) · `87.5` puan · `Armored` · ~1595 DPS · ~80 sn

≈ **Yakın seçenekler:** Ranged, Karma, Melee, Summoner. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Bubble Gun` · **destek:** `Raven Staff`, `Staff of the Frost Hydra`, `Betsy's Wrath`
- **Zırh:** `Beetle Armor`
- **Aksesuarlar (6):** `Fishron Wings`, `Pure Heart`, `Supreme Deathbringer Fairy`, `Star Veil`, `Mutant Antibodies`, `Spectre Enchantment`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Shrimpy Truffle` (`-0.2` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Ranged (`87.2` · kolaylık `4.5`): `Tsunami` (`Holy Arrows`) + `Raven Staff`, `Staff of the Frost Hydra`, `Betsy's Wrath` · `Beetle Armor`
- Karma (`87.1` · kolaylık `5.0`): `Flairon` + `Raven Staff`, `Staff of the Frost Hydra`, `Betsy's Wrath` · `Beetle Armor`
- Melee (`87.1` · kolaylık `4.5`): `Influx Waver` + `Raven Staff`, `Staff of the Frost Hydra`, `Betsy's Wrath` · `Beetle Armor`
- Summoner (`85.7` · kolaylık `4.0`): `Morning Star` + `Expixive Staff`, `Queen Spider Staff`, `Betsy's Wrath` · `Spooky Armor`
- **Masochist #1:** Bubble Gun Mage (`86.0` · `Armored`): **`Beetle Armor`** · `Gelic Wings`, `Biotonic`, `Mutant Antibodies`, `Star Veil`, `Celestial Shell`, `Spectre Enchantment`, `Sparkling Adoration` · binek `Shrimpy Truffle`
- **Expert #1:** Flairon + Raven Hibrit (`90.4` · `Menacing`): **`Beetle Armor`** · `Fishron Wings`, `Shinobi Infiltrator Enchantment`, `Jungle Enchantment`, `Spectre Enchantment`, `Crimson Enchantment`, `Ankh Shield`
- **Classic #1:** Flairon + Raven Hibrit (`91.0` · `Menacing`): **`Hallowed Armor`** · `Fishron Wings`, `Master Ninja Gear`, `Jungle Enchantment`, `Spectre Enchantment`, `Ankh Shield`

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
| 1 | Nightglow Mage *(Magic)* | `94.2` | `93.3` | `89.6` (Armored · 2384 · 47 sn) | `88.2` (Armored · 2369 · 60 sn) |
| 2 | Flairon Melee *(Melee)* | `93.4` | `92.8` | `89.1` (Warding · 1735 · 64 sn) | `88.5` (Warding · 2050 · 70 sn) |
| 3 | Snowman Cannon Ranger *(Ranged)* | `93.9` | `92.9` | `88.8` (Armored · 2162 · 52 sn) | `87.6` (Armored · 2147 · 66 sn) |
| 4 | Scourge of the Corruptor + Terraprisma Hibrit *(Karma)* | `93.3` | `92.5` | `88.7` (Menacing · 1846 · 61 sn) | `87.6` (Menacing · 1894 · 75 sn) |
| 5 | Kaleidoscope + Expixive Summoner *(Summoner)* | `92.0` | `91.2` | `88.1` (Armored · 2525 · 44 sn) | `86.7` (Armored · 2510 · 57 sn) |

**Eternity #1: Nightglow Mage** (Magic) · `89.6` puan · `Armored` · ~2384 DPS · ~47 sn

≈ **Yakın seçenekler:** Melee, Ranged, Karma, Summoner. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `Nightglow` · **destek:** `Terraprisma`, `Queen Spider Staff`, `Betsy's Wrath`
- **Zırh:** `Spooky Armor`
- **Aksesuarlar (6):** `Empress Wings`, `Pure Heart`, `Supreme Deathbringer Fairy`, `Crimson Enchantment`, `Spectre Enchantment`, `Star Veil`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Witch's Broom` (`-1.6` puan). Sütun saldırısı değerse binekten düşersin.
- Melee (`89.1` · kolaylık `5.0`): `Flairon` + `Terraprisma`, `Queen Spider Staff`, `Betsy's Wrath` · `Beetle Armor`
- Ranged (`88.8` · kolaylık `5.0`): `Snowman Cannon` (`Rocket III`) + `Terraprisma`, `Queen Spider Staff`, `Betsy's Wrath` · `Spooky Armor`
- Karma (`88.7` · kolaylık `5.0`): `Scourge of the Corruptor` + `Terraprisma`, `Queen Spider Staff`, `Betsy's Wrath` · `Beetle Armor`
- Summoner (`88.1` · kolaylık `4.0`): `Kaleidoscope` + `Expixive Staff`, `Queen Spider Staff`, `Betsy's Wrath` · `Spooky Armor`
- **Masochist #1:** Flairon Melee (`88.5` · `Warding`): **`Beetle Armor`** · `Empress Wings`, `Supreme Deathbringer Fairy`, `Pure Heart`, `Crimson Enchantment`, `Celestial Shell`, `Star Veil`, `Spectre Enchantment`
- **Expert #1:** Nightglow Mage (`93.3` · `Warding`): **`Spooky Armor`** · `Empress Wings`, `Master Ninja Gear`, `Spectre Enchantment`, `Ankh Shield`, `Jungle Enchantment`, `Cross Necklace`
- **Classic #1:** Nightglow Mage (`94.2` · `Warding`): **`Spooky Armor`** · `Empress Wings`, `Master Ninja Gear`, `Spectre Enchantment`, `Ankh Shield`, `Jungle Enchantment`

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
| 1 | 4 Sınıf Rotasyonu *(Karma)* | `91.9` | `90.4` | `84.7` (Armored · 4618 · 101 sn) | `80.9` (Armored · 5197 · 115 sn) |
| 2 | Phantasm Ranger *(Ranged)* | `91.8` | `90.1` | `83.4` (Armored · 3998 · 117 sn) | `77.2` (Armored · 4430 · 135 sn) |
| 3 | Bubble Gun Mage *(Magic)* | `91.3` | `89.6` | `82.0` (Armored · 3604 · 130 sn) | `68.7` (Menacing · 5646 · 106 sn) |
| 4 | Flairon Melee *(Melee)* | `92.3` | `90.3` | `80.6` (Armored · 3093 · 151 sn) | `67.6` (Menacing · 5796 · 103 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `91.5` | `89.9` | `73.5` (Armored · 2998 · 156 sn) | `65.1` (Armored · 4827 · 124 sn) |

**Eternity #1: 4 Sınıf Rotasyonu** (Karma) · `84.7` puan · `Armored` · ~4618 DPS · ~101 sn

≈ **Yakın seçenekler:** Ranged, Magic, Melee. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `2.5/5` · orta menzil · biraz yaklaşman gerekir, 4 silah arasında geçiş, zırhın yeteneğini yönetmen gerekir
- **En rahat:** Flairon Melee (Melee) · kolaylık `4.5/5` · `80.6` puan
- **Silah:** `Flairon` + `Phantasm` (`Holy Arrows`) + `Bubble Gun` + `Kaleidoscope` · **destek:** `Stardust Dragon Staff`, `Queen Spider Staff`, `Betsy's Wrath`
- **Zırh:** `Gaia Armor`
- **Aksesuarlar (7):** `Empress Wings`, `Pure Heart`, `Supreme Deathbringer Fairy`, `Star Veil`, `Verdant Doomsayer Mask`, `Precision Seal`, `Beetle Enchantment`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Witch's Broom` (`-0.1` puan).
- Ranged (`83.4` · kolaylık `4.0`): `Phantasm` (`Holy Arrows`) + `Stardust Dragon Staff`, `Staff of the Frost Hydra`, `Betsy's Wrath` · `Gaia Armor`
- Magic (`82.0` · kolaylık `4.0`): `Bubble Gun` + `Stardust Dragon Staff`, `Staff of the Frost Hydra`, `Betsy's Wrath` · `Gaia Armor`
- Melee (`80.6` · kolaylık `4.5`): `Flairon` + `Stardust Dragon Staff`, `Staff of the Frost Hydra`, `Betsy's Wrath` · `Gaia Armor`
- Summoner (`73.5` · kolaylık `4.0`): `Kaleidoscope` + `Stardust Dragon Staff`, `Queen Spider Staff`, `Betsy's Wrath` · `Spooky Armor`
- **Masochist #1:** 4 Sınıf Rotasyonu (`80.9` · `Armored`): **`Gaia Armor`** · `Empress Wings`, `Pure Heart`, `Celestial Shell`, `Star Veil`, `Verdant Doomsayer Mask`, `Precision Seal`, `Master Ninja Gear`, `Beetle Enchantment` · **En rahat:** Phantasm Ranger
- **Expert #1:** 4 Sınıf Rotasyonu (`90.4` · `Warding`): **`Spooky Armor`** · `Empress Wings`, `Master Ninja Gear`, `Jungle Enchantment`, `Ankh Shield`, `Spectre Enchantment`, `Cross Necklace` · **En rahat:** Flairon Melee
- **Classic #1:** Flairon Melee (`92.3` · `Warding`): **`Spooky Armor`** · `Empress Wings`, `Master Ninja Gear`, `Ankh Shield`, `Jungle Enchantment`, `Spectre Enchantment`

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
| 1 | Zenith Melee *(Melee)* | `94.6` | `95.0` | `96.2` (Menacing · 13360 · 30 sn) | `95.5` (Lucky · 15437 · 39 sn) |
| 2 | Terrarian + Stardust Dragon Hibrit *(Karma)* | `93.7` | `94.2` | `95.8` (Warding · 14395 · 28 sn) | `95.4` (Armored · 18631 · 32 sn) |
| 3 | Celebration Mk2 Ranger *(Ranged)* | `92.8` | `93.6` | `94.8` (Armored · 14930 · 27 sn) | `94.3` (Armored · 17182 · 35 sn) |
| 4 | Twilight Compendium Mage *(Magic)* | `93.4` | `93.5` | `94.8` (Armored · 10203 · 39 sn) | `94.0` (Armored · 11210 · 54 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `92.1` | `91.7` | `93.6` (Armored · 10256 · 39 sn) | `92.9` (Armored · 11537 · 52 sn) |

**Eternity #1: Zenith Melee** (Melee) · `96.2` puan · `Menacing` · ~13360 DPS · ~30 sn

≈ **Yakın seçenekler:** Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · orta menzil · biraz yaklaşman gerekir
- **Silah:** `Zenith` · **destek:** `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Solar Flare Armor`
- **Aksesuarlar (7):** `Force of Life`, `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Shrimpy Truffle` (`-0.5` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Karma (`95.8` · kolaylık `5.0`): `Terrarian` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Solar Flare Armor`
- Ranged (`94.8` · kolaylık `4.5`): `Celebration Mk2` (`Rocket III`) + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Vortex Armor`
- Magic (`94.8` · kolaylık `4.5`): `Twilight Compendium` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Armor`
- Summoner (`93.6` · kolaylık `4.0`): `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** Zenith Melee (`95.5` · `Lucky`): **`Solar Flare Armor`** · `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`, `Force of Nature`, `Force of Life`
- **Expert #1:** Zenith Melee (`95.0` · `Menacing`): **`Solar Flare Armor`** · `Force of Life`, `Master Ninja Gear`, `Colossus Soul`, `Jungle Enchantment`, `Force of Spirit`, `Force of Earth`
- **Classic #1:** Zenith Melee (`94.6` · `Warding`): **`Solar Flare Armor`** · `Force of Will`, `Ankh Shield`, `Force of Spirit`, `Force of Earth`, `Beetle Enchantment` · binek `Cosmic Car Key`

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
| 1 | Zenith Melee *(Melee)* | `94.3` | `95.8` | `96.6` (Armored · 9861 · 23 sn) | `96.1` (Armored · 12806 · 27 sn) |
| 2 | Terrarian + Big Brain Buster Hibrit *(Karma)* | `93.5` | `95.0` | `96.1` (Armored · 13329 · 17 sn) | `95.7` (Armored · 13917 · 25 sn) |
| 3 | Twilight Compendium Mage *(Magic)* | `93.0` | `94.1` | `95.4` (Armored · 9739 · 24 sn) | `94.7` (Armored · 10738 · 32 sn) |
| 4 | Celebration Mk2 Ranger *(Ranged)* | `92.5` | `93.6` | `95.0` (Armored · 9393 · 24 sn) | `94.7` (Armored · 15995 · 22 sn) |
| 5 | Destroyer Gun + Big Brain Buster Summoner *(Summoner)* | `91.7` | `92.3` | `93.8` (Armored · 5904 · 39 sn) | `93.1` (Armored · 6940 · 50 sn) |

**Eternity #1: Zenith Melee** (Melee) · `96.6` puan · `Armored` · ~9861 DPS · ~23 sn

- **Kolaylık:** `4.5/5` · orta menzil · biraz yaklaşman gerekir
- **Silah:** `Zenith` · **destek:** `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Solar Flare Armor`
- **Aksesuarlar (7):** `Force of Life`, `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Force of Nature`, `Force of Spirit`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Shrimpy Truffle` (`-0.4` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Karma (`96.1` · kolaylık `5.0`): `Terrarian` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Solar Flare Armor`
- Magic (`95.4` · kolaylık `4.5`): `Twilight Compendium` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Armor`
- Ranged (`95.0` · kolaylık `4.5`): `Celebration Mk2` (`Rocket III`) + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Beetle Armor`
- Summoner (`93.8` · kolaylık `4.0`): `Destroyer Gun` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** Zenith Melee (`96.1` · `Armored`): **`Solar Flare Armor`** · `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`, `Force of Nature`, `Force of Life`
- **Expert #1:** Zenith Melee (`95.8` · `Menacing`): **`Solar Flare Armor`** · `Force of Will`, `Beetle Enchantment`, `Colossus Soul`, `Force of Nature`, `Force of Spirit`, `Force of Earth` · binek `Witch's Broom`
- **Classic #1:** Zenith Melee (`94.3` · `Warding`): **`Solar Flare Armor`** · `Force of Will`, `Ankh Shield`, `Force of Spirit`, `Force of Earth`, `Force of Nature` · binek `Cosmic Car Key`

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
| 1 | Terrarian Melee *(Melee)* | `92.3` | `92.7` | `94.2` (Menacing · 14183 · 45 sn) | `93.4` (Menacing · 16320 · 59 sn) |
| 2 | Zenith + Big Brain Buster Hibrit *(Karma)* | `92.6` | `92.8` | `93.2` (Menacing · 8162 · 78 sn) | `92.2` (Menacing · 9606 · 100 sn) |
| 3 | Celebration Mk2 Ranger *(Ranged)* | `90.7` | `91.5` | `92.8` (Menacing · 11805 · 54 sn) | `92.0` (Menacing · 13782 · 70 sn) |
| 4 | Twilight Compendium Mage *(Magic)* | `90.7` | `91.0` | `92.5` (Menacing · 8697 · 74 sn) | `91.4` (Menacing · 9704 · 99 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `90.3` | `90.4` | `91.6` (Armored · 8445 · 76 sn) | `90.7` (Armored · 9731 · 99 sn) |

**Eternity #1: Terrarian Melee** (Melee) · `94.2` puan · `Menacing` · ~14183 DPS · ~45 sn

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `Terrarian` · **destek:** `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Solar Flare Armor`
- **Aksesuarlar (7):** `Force of Life`, `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Shrimpy Truffle` (`-0.5` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Karma (`93.2` · kolaylık `4.5`): `Zenith` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Solar Flare Armor`
- Ranged (`92.8` · kolaylık `4.5`): `Celebration Mk2` (`Rocket III`) + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Vortex Armor`
- Magic (`92.5` · kolaylık `4.5`): `Twilight Compendium` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Armor`
- Summoner (`91.6` · kolaylık `4.0`): `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** Terrarian Melee (`93.4` · `Menacing`): **`Solar Flare Armor`** · `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`, `Force of Nature`, `Force of Life`
- **Expert #1:** Zenith + Big Brain Buster Hibrit (`92.8` · `Menacing`): **`Solar Flare Armor`** · `Force of Will`, `Force of Life`, `Colossus Soul`, `Force of Nature`, `Force of Spirit`, `Force of Earth` · binek `Witch's Broom`
- **Classic #1:** Zenith + Big Brain Buster Hibrit (`92.6` · `Menacing`): **`Solar Flare Armor`** · `Force of Will`, `Ankh Shield`, `Force of Spirit`, `Force of Nature`, `Force of Earth` · binek `Cosmic Car Key`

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
| 1 | Terrarian Melee *(Melee)* | `92.5` | `92.8` | `94.4` (Menacing · 13781 · 58 sn) | `93.6` (Menacing · 15696 · 76 sn) |
| 2 | Zenith + Big Brain Buster Hibrit *(Karma)* | `92.8` | `92.8` | `93.3` (Menacing · 7917 · 101 sn) | `92.0` (Menacing · 9978 · 120 sn) |
| 3 | The Big Sting Ranger *(Ranged)* | `90.8` | `90.6` | `93.0` (Menacing · 10327 · 78 sn) | `92.2` (Menacing · 12021 · 100 sn) |
| 4 | Twilight Compendium Mage *(Magic)* | `91.1` | `90.6` | `92.7` (Menacing · 8552 · 94 sn) | `91.6` (Menacing · 9555 · 126 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `90.7` | `90.7` | `91.5` (Menacing · 8270 · 97 sn) | `90.7` (Menacing · 9704 · 124 sn) |

**Eternity #1: Terrarian Melee** (Melee) · `94.4` puan · `Menacing` · ~13781 DPS · ~58 sn

- **Kolaylık:** `4.5/5` · uzaktan vurur · bu boss uzakta duranı zorlar
- **Silah:** `Terrarian` · **destek:** `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Solar Flare Armor`
- **Aksesuarlar (7):** `Force of Life`, `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Shrimpy Truffle` (`-0.3` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Karma (`93.3` · kolaylık `4.5`): `Zenith` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Solar Flare Armor`
- Ranged (`93.0` · kolaylık `3.5`): `The Big Sting` (`Ichor Darts`) + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Armor`
- Magic (`92.7` · kolaylık `4.0`): `Twilight Compendium` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Armor`
- Summoner (`91.5` · kolaylık `4.0`): `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** Terrarian Melee (`93.6` · `Menacing`): **`Solar Flare Armor`** · `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`, `Force of Earth`, `Force of Life`
- **Expert #1:** Terrarian Melee (`92.8` · `Menacing`): **`Solar Flare Armor`** · `Force of Will`, `Force of Earth`, `Colossus Soul`, `Force of Nature`, `Force of Spirit`, `Berserker's Soul` · binek `Witch's Broom`
- **Classic #1:** Zenith + Big Brain Buster Hibrit (`92.8` · `Menacing`): **`Solar Flare Armor`** · `Force of Will`, `Ankh Shield`, `Force of Spirit`, `Force of Nature`, `Force of Earth` · binek `Cosmic Car Key`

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
| 1 | Terrarian Melee *(Melee)* | `92.6` | `93.9` | `95.0` (Armored · 13687 · 31 sn) | `94.4` (Armored · 15254 · 41 sn) |
| 2 | Zenith + Stardust Dragon Hibrit *(Karma)* | `93.2` | `94.2` | `94.7` (Armored · 7624 · 55 sn) | `93.9` (Armored · 8546 · 74 sn) |
| 3 | Nightglow Mage *(Magic)* | `92.3` | `93.2` | `94.6` (Armored · 9562 · 44 sn) | `93.6` (Armored · 9273 · 68 sn) |
| 4 | Vortex Beater Ranger *(Ranged)* | `92.0` | `93.0` | `94.1` (Armored · 9144 · 46 sn) | `93.3` (Armored · 10200 · 62 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `90.5` | `91.5` | `93.2` (Armored · 11825 · 36 sn) | `92.4` (Armored · 13101 · 48 sn) |

**Eternity #1: Terrarian Melee** (Melee) · `95.0` puan · `Armored` · ~13687 DPS · ~31 sn

≈ **Yakın seçenekler:** Karma, Magic. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `Terrarian` · **destek:** `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Solar Flare Armor`
- **Aksesuarlar (7):** `Force of Life`, `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Shrimpy Truffle` (`-0.4` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Karma (`94.7` · kolaylık `4.5`): `Zenith` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Solar Flare Armor`
- Magic (`94.6` · kolaylık `5.0`): `Nightglow` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- Ranged (`94.1` · kolaylık `5.0`): `Vortex Beater` (`Chlorophyte Bullets`) + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- Summoner (`93.2` · kolaylık `4.0`): `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** Terrarian Melee (`94.4` · `Armored`): **`Solar Flare Armor`** · `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`, `Force of Earth`, `Force of Life`
- **Expert #1:** Zenith + Stardust Dragon Hibrit (`94.2` · `Menacing`): **`Solar Flare Armor`** · `Force of Will`, `Beetle Enchantment`, `Colossus Soul`, `Force of Nature`, `Force of Spirit`, `Force of Earth` · binek `Witch's Broom`
- **Classic #1:** Zenith + Stardust Dragon Hibrit (`93.2` · `Warding`): **`Solar Flare Armor`** · `Force of Will`, `Ankh Shield`, `Force of Spirit`, `Force of Earth`, `Force of Nature` · binek `Cosmic Car Key`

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
| 1 | Terrarian Melee *(Melee)* | `92.8` | `93.8` | `95.1` (Armored · 12708 · 33 sn) | `94.4` (Armored · 14215 · 44 sn) |
| 2 | Zenith + Stardust Dragon Hibrit *(Karma)* | `93.6` | `94.3` | `94.6` (Menacing · 7834 · 54 sn) | `93.8` (Menacing · 9870 · 64 sn) |
| 3 | S.D.M.G. Ranger *(Ranged)* | `92.2` | `93.0` | `93.9` (Menacing · 9240 · 46 sn) | `93.1` (Menacing · 10457 · 60 sn) |
| 4 | Twilight Compendium Mage *(Magic)* | `91.9` | `92.5` | `93.7` (Armored · 7881 · 53 sn) | `92.8` (Armored · 8678 · 73 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `90.9` | `91.1` | `93.0` (Armored · 9652 · 44 sn) | `92.2` (Armored · 10935 · 58 sn) |

**Eternity #1: Terrarian Melee** (Melee) · `95.1` puan · `Armored` · ~12708 DPS · ~33 sn

≈ **Yakın seçenekler:** Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `Terrarian` · **destek:** `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Solar Flare Armor`
- **Aksesuarlar (7):** `Force of Life`, `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Shrimpy Truffle` (`-0.4` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Karma (`94.6` · kolaylık `4.5`): `Zenith` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Solar Flare Armor`
- Ranged (`93.9` · kolaylık `5.0`): `S.D.M.G.` (`Luminite Bullets`) + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- Magic (`93.7` · kolaylık `4.5`): `Twilight Compendium` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Armor`
- Summoner (`93.0` · kolaylık `4.0`): `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** Terrarian Melee (`94.4` · `Armored`): **`Solar Flare Armor`** · `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`, `Force of Earth`, `Force of Life`
- **Expert #1:** Zenith + Stardust Dragon Hibrit (`94.3` · `Menacing`): **`Solar Flare Armor`** · `Force of Will`, `Force of Life`, `Colossus Soul`, `Force of Nature`, `Force of Spirit`, `Force of Earth` · binek `Witch's Broom`
- **Classic #1:** Zenith + Stardust Dragon Hibrit (`93.6` · `Warding`): **`Solar Flare Armor`** · `Force of Will`, `Ankh Shield`, `Force of Spirit`, `Force of Earth`, `Force of Nature` · binek `Cosmic Car Key`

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
| 1 | Terrarian Melee *(Melee)* | `92.6` | `93.5` | `94.7` (Armored · 13217 · 45 sn) | `94.0` (Armored · 15127 · 60 sn) |
| 2 | Zenith + Stardust Dragon Hibrit *(Karma)* | `93.2` | `93.7` | `94.1` (Menacing · 8232 · 73 sn) | `93.2` (Menacing · 10299 · 87 sn) |
| 3 | Celebration Mk2 Ranger *(Ranged)* | `91.5` | `92.4` | `93.6` (Menacing · 13301 · 45 sn) | `92.8` (Armored · 13327 · 68 sn) |
| 4 | Nebula Arcanum Mage *(Magic)* | `92.1` | `92.0` | `93.6` (Menacing · 9249 · 65 sn) | `92.7` (Armored · 10434 · 86 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `90.8` | `90.8` | `92.8` (Armored · 10859 · 55 sn) | `92.1` (Armored · 12138 · 74 sn) |

**Eternity #1: Terrarian Melee** (Melee) · `94.7` puan · `Armored` · ~13217 DPS · ~45 sn

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `Terrarian` · **destek:** `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Solar Flare Armor`
- **Aksesuarlar (7):** `Force of Life`, `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Shrimpy Truffle` (`-0.4` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Karma (`94.1` · kolaylık `4.5`): `Zenith` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Solar Flare Armor`
- Ranged (`93.6` · kolaylık `4.0`): `Celebration Mk2` (`Rocket III`) + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Armor`
- Magic (`93.6` · kolaylık `5.0`): `Nebula Arcanum` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- Summoner (`92.8` · kolaylık `4.0`): `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** Terrarian Melee (`94.0` · `Armored`): **`Solar Flare Armor`** · `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`, `Force of Nature`, `Force of Life`
- **Expert #1:** Zenith + Stardust Dragon Hibrit (`93.7` · `Menacing`): **`Solar Flare Armor`** · `Force of Will`, `Force of Life`, `Colossus Soul`, `Force of Nature`, `Force of Spirit`, `Force of Earth` · binek `Witch's Broom`
- **Classic #1:** Zenith + Stardust Dragon Hibrit (`93.2` · `Menacing`): **`Solar Flare Armor`** · `Force of Will`, `Ankh Shield`, `Force of Spirit`, `Force of Earth`, `Force of Nature` · binek `Cosmic Car Key`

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
| 1 | Terrarian Melee *(Melee)* | `92.8` | `93.8` | `95.1` (Armored · 12180 · 34 sn) | `94.4` (Armored · 13640 · 46 sn) |
| 2 | Zenith + Big Brain Buster Hibrit *(Karma)* | `93.5` | `94.2` | `94.8` (Menacing · 7608 · 55 sn) | `93.9` (Menacing · 8709 · 72 sn) |
| 3 | S.D.M.G. Ranger *(Ranged)* | `92.0` | `92.7` | `93.9` (Menacing · 8353 · 50 sn) | `93.1` (Armored · 8581 · 73 sn) |
| 4 | Twilight Compendium Mage *(Magic)* | `91.9` | `92.6` | `93.9` (Armored · 7683 · 55 sn) | `92.9` (Armored · 8470 · 74 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `90.7` | `91.0` | `92.8` (Armored · 8435 · 50 sn) | `92.0` (Armored · 9721 · 65 sn) |

**Eternity #1: Terrarian Melee** (Melee) · `95.1` puan · `Armored` · ~12180 DPS · ~34 sn

≈ **Yakın seçenekler:** Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `Terrarian` · **destek:** `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Solar Flare Armor`
- **Aksesuarlar (7):** `Force of Life`, `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Shrimpy Truffle` (`-0.4` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Karma (`94.8` · kolaylık `4.5`): `Zenith` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Solar Flare Armor`
- Ranged (`93.9` · kolaylık `4.5`): `S.D.M.G.` (`Luminite Bullets`) + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Armor`
- Magic (`93.9` · kolaylık `4.5`): `Twilight Compendium` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Armor`
- Summoner (`92.8` · kolaylık `4.0`): `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** Terrarian Melee (`94.4` · `Armored`): **`Solar Flare Armor`** · `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`, `Force of Earth`, `Force of Life`
- **Expert #1:** Zenith + Big Brain Buster Hibrit (`94.2` · `Menacing`): **`Solar Flare Armor`** · `Force of Will`, `Force of Life`, `Colossus Soul`, `Force of Nature`, `Force of Spirit`, `Force of Earth` · binek `Witch's Broom`
- **Classic #1:** Zenith + Big Brain Buster Hibrit (`93.5` · `Warding`): **`Solar Flare Armor`** · `Force of Will`, `Ankh Shield`, `Force of Spirit`, `Force of Nature`, `Force of Earth` · binek `Cosmic Car Key`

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
| 1 | Terrarian Melee *(Melee)* | `91.7` | `92.0` | `93.3` (Menacing · 12812 · 78 sn) | `92.3` (Menacing · 14563 · 103 sn) |
| 2 | Celebration Mk2 Ranger *(Ranged)* | `90.2` | `90.7` | `91.9` (Menacing · 10752 · 93 sn) | `91.0` (Menacing · 12518 · 120 sn) |
| 3 | Zenith + Big Brain Buster Hibrit *(Karma)* | `92.0` | `92.0` | `91.8` (Menacing · 7983 · 125 sn) | `87.7` (Menacing · 9316 · 161 sn) |
| 4 | Twilight Compendium Mage *(Magic)* | `90.1` | `90.0` | `91.5` (Menacing · 8211 · 122 sn) | `88.0` (Menacing · 9917 · 151 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `89.8` | `89.9` | `90.8` (Armored · 8135 · 123 sn) | `87.9` (Menacing · 10348 · 145 sn) |

**Eternity #1: Terrarian Melee** (Melee) · `93.3` puan · `Menacing` · ~12812 DPS · ~78 sn

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `Terrarian` · **destek:** `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Solar Flare Armor`
- **Aksesuarlar (7):** `Force of Life`, `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Shrimpy Truffle` (`-0.4` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Ranged (`91.9` · kolaylık `4.0`): `Celebration Mk2` (`Rocket III`) + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Armor`
- Karma (`91.8` · kolaylık `4.5`): `Zenith` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- Magic (`91.5` · kolaylık `5.0`): `Twilight Compendium` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- Summoner (`90.8` · kolaylık `4.0`): `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** Terrarian Melee (`92.3` · `Menacing`): **`Solar Flare Armor`** · `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`, `Force of Earth`, `Force of Life`
- **Expert #1:** Terrarian Melee (`92.0` · `Menacing`): **`Solar Flare Armor`** · `Force of Will`, `Force of Life`, `Colossus Soul`, `Force of Nature`, `Force of Spirit`, `Force of Earth` · binek `Witch's Broom`
- **Classic #1:** Zenith + Big Brain Buster Hibrit (`92.0` · `Menacing`): **`Solar Flare Armor`** · `Force of Will`, `Ankh Shield`, `Force of Spirit`, `Force of Earth`, `Force of Nature` · binek `Cosmic Car Key`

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
| 1 | 4 Sınıf Rotasyonu *(Karma)* | `88.5` | `90.4` | `91.5` (Armored · 19275 · 114 sn) | `90.2` (Armored · 22651 · 146 sn) |
| 2 | Terrarian Melee *(Melee)* | `89.3` | `89.6` | `91.3` (Armored · 16696 · 132 sn) | `87.9` (Warding/Menacing · 19618 · 168 sn) |
| 3 | Celebration Mk2 Ranger *(Ranged)* | `87.5` | `88.9` | `90.7` (Menacing · 17024 · 129 sn) | `87.4` (Menacing · 19277 · 171 sn) |
| 4 | Twilight Compendium Mage *(Magic)* | `87.3` | `85.8` | `88.2` (Menacing · 12737 · 173 sn) | `82.8` (Armored · 13015 · 254 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `85.5` | `83.3` | `83.9` (Menacing · 9466 · 232 sn) | `79.5` (Menacing · 10234 · 322 sn) |

**Eternity #1: 4 Sınıf Rotasyonu** (Karma) · `91.5` puan · `Armored` · ~19275 DPS · ~114 sn

≈ **Yakın seçenekler:** Melee. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `2.0/5` · orta menzil · biraz yaklaşman gerekir, 4 silah arasında geçiş, zırhın yeteneğini yönetmen gerekir
- **En rahat:** Terrarian Melee (Melee) · kolaylık `4.0/5` · `91.3` puan
- **Silah:** `Terrarian` + `Celebration Mk2` (`Rocket III`) + `Twilight Compendium` + `Kaleidoscope` · **destek:** `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Eridanus Armor`
- **Aksesuarlar (7):** `Force of Life`, `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Force of Cosmos`, `Force of Earth`, `Force of Spirit`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Shrimpy Truffle` (`-0.1` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Melee (`91.3` · kolaylık `4.0`): `Terrarian` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Eridanus Armor`
- Ranged (`90.7` · kolaylık `3.5`): `Celebration Mk2` (`Rocket III`) + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Eridanus Armor`
- Magic (`88.2` · kolaylık `4.0`): `Twilight Compendium` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Eridanus Armor`
- Summoner (`83.9` · kolaylık `3.5`): `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** 4 Sınıf Rotasyonu (`90.2` · `Armored`): **`Eridanus Armor`** · `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Force of Cosmos`, `Berserker's Soul`, `Force of Spirit`, `Force of Earth`, `Force of Life` · **En rahat:** Terrarian Melee
- **Expert #1:** 4 Sınıf Rotasyonu (`90.4` · `Menacing`): **`Eridanus Armor`** · `Force of Life`, `Master Ninja Gear`, `Colossus Soul`, `Force of Earth`, `Force of Cosmos`, `Force of Spirit` · **En rahat:** Terrarian Melee
- **Classic #1:** Terrarian Melee (`89.3` · `Menacing`): **`Solar Flare Armor`** · `Force of Will`, `Force of Spirit`, `Force of Nature`, `Ankh Shield`, `Star Veil` · binek `Cosmic Car Key`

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
| 1 | 4 Sınıf Rotasyonu *(Karma)* | `61.6` | `87.5` | `87.7` (Armored · 37498 · 200 sn) | `81.0` (Armored · 38880 · 289 sn) |
| 2 | The Landslide Mage *(Magic)* | `60.2` | `85.4` | `84.8` (Menacing · 32890 · 228 sn) | `78.0` (Armored · 31499 · 357 sn) |
| 3 | Gemini Glaives Melee *(Melee)* | `56.8` | `82.4` | `81.9` (Menacing · 26544 · 282 sn) | `74.4` (Armored · 25568 · 440 sn) |
| 4 | Nuke Fishron Ranger *(Ranged)* | `55.3` | `80.7` | `79.8` (Menacing · 24136 · 311 sn) | `72.3` (Armored · 23422 · 480 sn) |
| 5 | The Destroyer Whip + Omniscience Summoner *(Summoner)* | `55.6` | `80.2` | `78.8` (Armored · 21522 · 348 sn) | `71.5` (Armored · 22737 · 495 sn) |

**Eternity #1: 4 Sınıf Rotasyonu** (Karma) · `87.7` puan · `Armored` · ~37498 DPS · ~200 sn

≈ **Yakın seçenekler:** Magic. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `2.5/5` · orta menzil · biraz yaklaşman gerekir, 4 silah arasında geçiş, zırhın yeteneğini yönetmen gerekir
- **En rahat:** The Landslide Mage (Magic) · kolaylık `3.5/5` · `84.8` puan
- **Silah:** `Gemini Glaives` + `Nuke Fishron` (`Rocket III`) + `The Landslide` + `The Destroyer Whip` · **destek:** `Omniscience Staff`, `Lunar Portal Staff`
- **Zırh:** `Eridanus Armor`
- **Aksesuarlar (7):** `Soul of Dimensions`, `Force of Life`, `Soul of the Master`, `Force of Earth`, `Force of Spirit`, `Burning Desire`, `Soul of the Universe`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Shrimpy Truffle` (`-1.0` puan). Sütun saldırısı değerse binekten düşersin. `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Magic (`84.8` · kolaylık `3.5`): `The Landslide` + `Omniscience Staff`, `Lunar Portal Staff` · `Eridanus Armor`
- Melee (`81.9` · kolaylık `3.5`): `Gemini Glaives` + `Omniscience Staff`, `Staff of the Frost Hydra` · `Eridanus Armor`
- Ranged (`79.8` · kolaylık `3.0`): `Nuke Fishron` (`Rocket III`) + `Omniscience Staff`, `Lunar Portal Staff` · `Eridanus Armor`
- Summoner (`78.8` · kolaylık `3.5`): `The Destroyer Whip` + `Omniscience Staff`, `Lunar Portal Staff` · `Styx Armor`
- **Masochist #1:** 4 Sınıf Rotasyonu (`81.0` · `Armored`): **`Eridanus Armor`** · `Soul of Dimensions`, `Force of Life`, `Soul of the Master`, `Force of Earth`, `Force of Nature`, `Force of Spirit`, `Celestial Shell`, `Soul of the Universe` · **En rahat:** The Landslide Mage
- **Expert #1:** 4 Sınıf Rotasyonu (`87.5` · `Menacing`): **`Eridanus Armor`** · `Soul of the Universe`, `Soul of Dimensions`, `Force of Life`, `Force of Earth`, `Force of Spirit`, `Force of Nature` · **En rahat:** The Landslide Mage
- **Classic #1:** 4 Sınıf Rotasyonu (`61.6` · `Menacing`): **`Eridanus Armor`** · `Soul of the Universe`, `Force of Will`, `Force of Spirit`, `Force of Earth`, `Ankh Shield` · binek `Cosmic Car Key` · **En rahat:** The Landslide Mage

**Taktik (Eternity):**

- **Yer:** gövdesine değmek hasar vermez, mermilerden kaç. 2000 piksellik halkanın dışı çok ağır can kaybettirir. [K]
- **Dikkat:** silah değiştirmek yerine hareketine bak; tek silahla oynamak burada büyük rahatlık.

**Kestikten sonra (Eternity):**

- **Al:** `Eternal Energy`. İki son tarif de 30'ar tane ister.
- **Yap:** `Soul of Eternity`: `Soul of the Universe` + `Soul of Dimensions` + `Soul of Terraria` + `Soul of the Master` + 30 `Eternal Energy`, `Crucible of the Cosmos`'ta.
- **Yap:** istersen `Styx Gazer`: 30 `Eternal Energy` + 30 `Abominable Energy` + 30 `Deviating Energy` + `Broken Hilt` + `Anabasis Cell`.
- **Sonra:** oyun bitti. Eternity'de bitirdiysen sıradaki hedef Masochist.
<!-- /MOTOR -->
