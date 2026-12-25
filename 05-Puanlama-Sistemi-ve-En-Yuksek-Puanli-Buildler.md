# Fargo's Souls Mod 2.0 (*Returnal*) — v6 Puanlama Sistemi ve Her Boss İçin En Yüksek Puanlı OP Build'ler

> **Kapsam:** Saf **Terraria 1.4.4+ & Fargo's Souls Mod 2.0 (*Returnal*) + Fargo's Mutant Mod** (Calamity YOK).
> **Üretim:** Tablolar [score_builds.py](./data/score_builds.py) v6 çıktısıdır (35 boss × 5 sınıf × 4 zorluk = 700 hesap) ve `python data/export_docs.py` ile yazılır.
> **Değişiklikler ve kaynaklar:** [v4-degisiklikler.md](./data/v4-degisiklikler.md)
>
> **Puan nasıl okunur:** Hasar, hız, savunma ve can oyunun ve modun kodundan gelir. Vanilla silahların çoğunda bir kullanımın **kaç kez isabet ettiği** oyunun kendi koduyla ölçüldü. Fargo silahlarının isabeti, delme/güdüm katkısı ve silah menzilinin dövüşe etkisi **TAHMİN**dir. Bir eşyanın ne kadar zor düştüğü puana girmez. Puan karşılaştırma içindir, ölçüm değildir. **`≈`** işareti, bu isabet tahmini %25 şaşsa başka bir sınıfın öne geçebileceğini söyler: o bosslarda kolaylık notu yüksek olanı seç.

---

## 1. v6 Gerçek-Stat Fizik Motoru ve Metodoloji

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
- **Sınıfa göre zırh:** `Hallowed`, `Titanium` gibi setlerde build'in sınıfına uyan başlığın değerleri kullanılır. Tek sınıflı build yalnız kendi sınıfına bonus veren (ya da her sınıfa bonus veren) zırhı giyer; hangi başlık olduğu sitede yazar.
- **Sınıf buff'ları:** `Well Fed`, büyücüye `Magic Power` ve Hardmode'da `Crystal Ball`, okçuya `Archery`, yakın dövüşe Hardmode'da `Sharpening Station`, Skeletron sonrası `Bewitching Table` sayılır.
- **5'li Otomatik Reforge Seçimi (`Warding`, `Armored`, `Menacing`, `Lucky`, `Violent`):** 2.0 Eternity/Masochist kurallarına göre (Pre-HM `Warding +2 Def`, HM+ `Warding +4 Def`, **`Armored +3% DR`**, `Violent +2%` evrensel Attack Speed, `Menacing +4% Dmg`, `Lucky +4% Crit`) her boss ve zorluk için gerçek TTK ve hayatta kalma dengesini maksimize eden reforge otomatik seçilir.
- **2.0 Endgame Presence Gerçeği:** `Abominable Presence` yalnızca lifesteal'ı kapatır; `Mutant Presence` ise **Defans/DR'yi yarıya indirmez** (dodge/lifesteal kapalı, `0.5x` graze yarıçapı, `0.8x` heal). `Mutant Fang` ise isabet başına -10 Defense, -%30 DR ve saniyede 50 can kaybı verir.
- **Silahı da motor seçer:** Her sınıf için o bosstan önce alınabilen bütün silahlar denenir, ilk dördü kendi en iyi donanımıyla yeniden yarışır. Seçim Eternity'de yapılır, öbür zorluklar aynı silahı kullanır.
- **İlerleme kapısı (`ITEM_MIN_BOSS`):** Tarifi ya da düşüşü o bosstan önce mümkün olmayan hiçbir eşya önerilmez.
- **Aday Sırasından Bağımsız Mutlak Puanlama:** 7 eksenli mutlak 100 puanlık skor, rakip liste sırasından tamamen bağımsızdır (`Candidate-Order Invariant`).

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
| 1 | Trojan Squirrel | Pre-HM (Pre-Boss #1) | ≈ Sandgun Ranger (`98.3` · `Warding`) | ≈ Sandgun Ranger (`84.6` · `Warding`) | ≈ Sandgun Ranger (`83.3` · `Menacing`) | ≈ Sandgun Ranger (`80.8` · `Warding`) |
| 2 | King Slime | Pre-HM (Pre-Boss #2) | ≈ Sandgun Ranger (`85.0` · `Warding`) | ≈ Sandgun Ranger (`82.6` · `Warding`) | ≈ Sandgun Ranger (`82.1` · `Menacing`) | ≈ Sandgun Ranger (`80.3` · `Warding`) |
| 3 | Eye of Cthulhu | Pre-HM (Early Pre-HM) | ≈ Sandgun Ranger (`98.0` · `Warding/Menacing`) | ≈ Sandgun Ranger (`97.5` · `Warding`) | ≈ Sandgun Ranger (`80.5` · `Menacing`) | ≈ Sandgun Ranger (`76.4` · `Warding`) |
| 4 | Cursed Coffin | Pre-HM (Post-EoC) | ≈ Sandgun Ranger (`83.3` · `Menacing`) | ≈ Sandgun Ranger (`78.2` · `Warding/Menacing`) | ≈ Sandgun Ranger (`77.5` · `Menacing`) | ≈ Sandgun Ranger (`66.5` · `Warding`) |
| 5 | Eater of Worlds | Pre-HM (Evil Boss (Corruption)) | ≈ Demon Scythe Mage (`96.4` · `Warding`) | Demon Scythe Mage (`78.2` · `Warding`) | ≈ Demon Scythe Mage (`75.4` · `Warding`) | ≈ Demon Scythe Mage (`63.9` · `Warding`) |
| 6 | Brain of Cthulhu | Pre-HM (Evil Boss (Crimson)) | ≈ Demon Scythe Mage (`85.8` · `Warding`) | ≈ Demon Scythe Mage (`83.2` · `Warding`) | ≈ Demon Scythe Mage (`78.9` · `Warding`) | ≈ Demon Scythe Mage (`72.9` · `Warding`) |
| 7 | Queen Bee | Pre-HM (Mid Pre-HM) | Star Cannon Ranger (`87.8` · `Warding`) | Star Cannon Ranger (`86.1` · `Warding`) | ≈ Star Cannon Ranger (`83.3` · `Menacing`) | ≈ Star Cannon Ranger (`83.0` · `Menacing`) |
| 8 | Skeletron | Pre-HM (Late Pre-HM) | ≈ The Bee's Knees Ranger (`88.8` · `Warding`) | ≈ Star Cannon + Imp Hibrit (`85.0` · `Menacing`) | ≈ The Bee's Knees Ranger (`84.7` · `Menacing`) | ≈ The Bee's Knees Ranger (`82.9` · `Warding/Menacing`) |
| 9 | Deerclops | Pre-HM (Late Pre-HM) | ≈ Star Cannon + Imp Hibrit (`97.7` · `Warding`) | ≈ Star Cannon + Imp Hibrit (`86.2` · `Warding`) | ≈ The Bee's Knees Ranger (`83.8` · `Menacing`) | ≈ The Bee's Knees Ranger (`82.2` · `Menacing`) |
| 10 | Deviantt (2.0) | Pre-HM (Pre-WoF Gatekeeper) | ≈ The Bee's Knees Ranger (`88.4` · `Warding`) | ≈ Star Cannon + Imp Hibrit (`85.0` · `Menacing`) | ≈ The Bee's Knees Ranger (`81.6` · `Menacing`) | ≈ The Bee's Knees Ranger (`76.6` · `Warding`) |
| 11 | Wall of Flesh | Pre-HM (Pre-HM Final) | ≈ Star Cannon + Imp Hibrit (`86.4` · `Warding`) | ≈ Star Cannon + Imp Hibrit (`85.1` · `Warding`) | ≈ The Bee's Knees Ranger (`75.0` · `Armored`) | ≈ The Bee's Knees Ranger (`67.6` · `Armored`) |
| 12 | Queen Slime | HM (Early HM) | ≈ Daedalus Stormbow Ranger (`87.5` · `Warding`) | ≈ Daedalus Stormbow Ranger (`85.2` · `Menacing`) | ≈ Fetid Baghnakhs Melee (`85.7` · `Warding`) | ≈ Fetid Baghnakhs Melee (`84.6` · `Warding/Menacing`) |
| 13 | Banished Baron | HM (Pre-Mech) | ≈ Daedalus Stormbow Ranger (`87.4` · `Menacing`) | ≈ Daedalus Stormbow Ranger (`82.8` · `Menacing`) | ≈ Medusa Head Mage (`82.8` · `Warding/Menacing`) | ≈ Medusa Head Mage (`79.8` · `Armored`) |
| 14 | The Destroyer | HM (Mech #1) | ≈ Naval Rustrifle Ranger (`79.1` · `Menacing`) | ≈ Naval Rustrifle Ranger (`75.0` · `Menacing`) | ≈ Naval Rustrifle Ranger (`72.1` · `Menacing`) | ≈ Naval Rustrifle Ranger (`70.0` · `Warding`) |
| 15 | Skeletron Prime | HM (Mech #2) | ≈ Phantom Phoenix Ranger (`87.1` · `Menacing`) | ≈ Cursed Flames + Pirate Hibrit (`84.9` · `Menacing`) | ≈ Phantom Phoenix Ranger (`82.6` · `Menacing`) | ≈ Cursed Flames + Pirate Hibrit (`80.8` · `Warding/Menacing`) |
| 16 | The Twins | HM (Mech #3) | ≈ The Baron's Tusk Melee (`85.4` · `Menacing`) | ≈ The Baron's Tusk Melee (`83.1` · `Menacing`) | ≈ The Baron's Tusk Melee (`83.2` · `Menacing`) | ≈ The Baron's Tusk Melee (`81.9` · `Menacing`) |
| 17 | Lifelight | HM (Post-3-Mech) | ≈ Rainbow Rod Mage (`85.2` · `Menacing`) | ≈ Chlorophyte Shotbow Ranger (`79.1` · `Menacing`) | ≈ Rainbow Rod Mage (`82.3` · `Menacing`) | ≈ Rainbow Rod Mage (`78.8` · `Warding/Menacing`) |
| 18 | Plantera | HM (Mid-HM Gate) | ≈ Crystalline Congregation Mage (`89.2` · `Menacing`) | ≈ Crystalline Congregation Mage (`86.9` · `Menacing`) | ≈ Rainbow Rod + Expixive Hibrit (`82.0` · `Warding/Menacing`) | ≈ Rainbow Rod + Expixive Hibrit (`80.7` · `Warding`) |
| 19 | Golem | HM (Post-Plantera) | Scourge of the Corruptor Melee (`87.7` · `Menacing`) | ≈ Scourge of the Corruptor Melee (`85.3` · `Menacing`) | ≈ Scourge of the Corruptor Melee (`81.3` · `Menacing`) | ≈ Scourge of the Corruptor Melee (`78.7` · `Armored`) |
| 20 | Betsy | HM (Post-Golem (OOA T3)) | ≈ Scourge of the Corruptor Melee (`88.9` · `Menacing`) | ≈ Scourge of the Corruptor Melee (`87.7` · `Warding`) | ≈ Scourge of the Corruptor Melee (`89.6` · `Menacing`) | ≈ Scourge of the Corruptor Melee (`88.5` · `Menacing`) |
| 21 | Duke Fishron | HM (Late HM) | ≈ Scourge of the Corruptor Melee (`88.6` · `Menacing`) | ≈ Scourge of the Corruptor Melee (`88.2` · `Menacing`) | ≈ Scourge of the Corruptor Melee (`82.8` · `Menacing`) | ≈ Influx Waver + Deadly Sphere Hibrit (`77.7` · `Warding`) |
| 22 | Empress of Light | HM (Late HM) | ≈ Flairon Melee (`88.6` · `Menacing`) | ≈ Flairon Melee (`87.4` · `Warding/Menacing`) | ≈ Bubble Gun Mage (`84.7` · `Menacing`) | ≈ Bubble Gun Mage (`83.4` · `Menacing`) |
| 23 | Lunatic Cultist | HM (Pre-Pillars) | ≈ Flairon Melee (`90.6` · `Menacing`) | ≈ Flairon Melee (`89.0` · `Menacing`) | ≈ Bubble Gun Mage (`84.2` · `Menacing`) | ≈ Flairon Melee (`82.6` · `Menacing`) |
| 24 | Moon Lord | HM (HM Final (Post-Cultist)) | ≈ Nebula Arcanum Mage (`91.6` · `Warding`) | ≈ 4 Sınıf Rotasyonu (`89.0` · `Warding`) | ≈ 4 Sınıf Rotasyonu (`82.6` · `Armored`) | ≈ 4 Sınıf Rotasyonu (`80.2` · `Armored`) |
| 25 | Champion of Timber | Post-ML (Champion #1) | Zenith + Stardust Dragon Hibrit (`94.3` · `Warding`) | ≈ Zenith + Stardust Dragon Hibrit (`92.0` · `Menacing`) | ≈ Terrarian Melee (`92.6` · `Menacing`) | Terrarian Melee (`91.3` · `Menacing`) |
| 26 | Champion of Terra | Post-ML (Champion #2) | Zenith + Big Brain Buster Hibrit (`93.4` · `Menacing`) | ≈ Zenith + Big Brain Buster Hibrit (`93.5` · `Menacing`) | ≈ Terrarian Melee (`93.6` · `Menacing`) | ≈ Terrarian Melee (`92.3` · `Menacing`) |
| 27 | Champion of Earth | Post-ML (Champion #3) | ≈ Zenith + Big Brain Buster Hibrit (`90.2` · `Menacing`) | ≈ Terrarian Melee (`88.6` · `Menacing`) | Terrarian Melee (`90.0` · `Menacing`) | Terrarian Melee (`88.1` · `Menacing`) |
| 28 | Champion of Nature | Post-ML (Champion #4) | ≈ Zenith + Big Brain Buster Hibrit (`90.5` · `Menacing`) | ≈ Terrarian Melee (`88.6` · `Menacing`) | Terrarian Melee (`90.1` · `Menacing`) | Terrarian Melee (`88.3` · `Menacing`) |
| 29 | Champion of Life | Post-ML (Champion #5) | ≈ Zenith + Stardust Dragon Hibrit (`91.9` · `Menacing`) | ≈ Zenith + Stardust Dragon Hibrit (`91.7` · `Menacing`) | ≈ Terrarian Melee (`92.0` · `Menacing`) | Terrarian Melee (`90.5` · `Menacing`) |
| 30 | Champion of Death | Post-ML (Champion #6) | ≈ Zenith + Stardust Dragon Hibrit (`92.2` · `Menacing`) | ≈ Zenith + Stardust Dragon Hibrit (`91.3` · `Menacing`) | ≈ Terrarian Melee (`92.0` · `Menacing`) | Terrarian Melee (`90.5` · `Menacing`) |
| 31 | Champion of Spirit | Post-ML (Champion #7) | ≈ Zenith + Stardust Dragon Hibrit (`91.6` · `Menacing`) | ≈ Zenith + Stardust Dragon Hibrit (`90.3` · `Menacing`) | ≈ Terrarian Melee (`91.2` · `Menacing`) | Terrarian Melee (`89.6` · `Menacing`) |
| 32 | Champion of Will | Post-ML (Champion #8) | ≈ Zenith + Big Brain Buster Hibrit (`91.9` · `Menacing`) | ≈ Zenith + Big Brain Buster Hibrit (`91.2` · `Menacing`) | Terrarian Melee (`92.1` · `Menacing`) | Terrarian Melee (`90.6` · `Menacing`) |
| 33 | Eridanus, Champion of Cosmos | Post-ML (Post-ML #9) | ≈ Zenith + Big Brain Buster Hibrit (`89.1` · `Menacing`) | ≈ Terrarian Melee (`87.1` · `Menacing`) | ≈ Terrarian Melee (`88.1` · `Menacing`) | Terrarian Melee (`85.9` · `Menacing`) |
| 34 | Abominationn | Post-ML (Post-ML #10) | ≈ 4 Sınıf Rotasyonu (`85.5` · `Menacing`) | 4 Sınıf Rotasyonu (`85.0` · `Menacing`) | ≈ 4 Sınıf Rotasyonu (`85.2` · `Armored`) | ≈ 4 Sınıf Rotasyonu (`82.1` · `Armored`) |
| 35 | Mutant | Post-ML (FINAL BOSS) | ≈ 4 Sınıf Rotasyonu (`55.6` · `Menacing`) | ≈ 4 Sınıf Rotasyonu (`80.8` · `Menacing`) | ≈ 4 Sınıf Rotasyonu (`79.1` · `Armored`) | ≈ The Landslide Mage (`69.7` · `Armored`) |
<!-- /MOTOR -->

---

## 3. 35 Boss İçin Detaylı 5-Sınıf Karşılaştırması ve #1 OP Build Reçeteleri

<!-- MOTOR:details -->
### #1. Trojan Squirrel *(Pre-HM, Pre-Boss #1)*

- HP: Classic `1,850` · Expert `3,700` · Eternity `3,700` · Masochist `5,550`
- Savunma: vanilla `2` / Eternity `2` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Sandgun Ranger *(Ranged)* | `98.3` | `84.6` | `83.3` (Menacing · 270 · 14 sn) | `80.8` (Warding · 256 · 22 sn) |
| 2 | Blood Rain Bow + Vampire Frog Hibrit *(Karma)* | `98.2` | `84.5` | `83.2` (Menacing · 255 · 14 sn) | `80.6` (Warding · 243 · 23 sn) |
| 3 | Diamond Staff Mage *(Magic)* | `98.1` | `83.8` | `82.5` (Menacing · 229 · 16 sn) | `79.8` (Warding · 219 · 25 sn) |
| 4 | Amazon Melee *(Melee)* | `97.6` | `81.7` | `80.5` (Menacing · 160 · 23 sn) | `77.3` (Warding · 162 · 34 sn) |
| 5 | Snapthorn + Vampire Frog Summoner *(Summoner)* | `97.5` | `81.1` | `79.9` (Menacing · 147 · 25 sn) | `76.8` (Warding · 143 · 39 sn) |

**Eternity #1: Sandgun Ranger** (Ranged) · `83.3` puan · `Menacing` · ~270 DPS · ~14 sn

≈ **Yakın seçenekler:** Karma, Magic. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Sandgun` (`Sand Blocks`) · **destek:** `Vampire Frog Staff`, `Death Bloom`
- **Zırh:** `Squirreltech Armor`
- **Aksesuarlar (5):** `Dunerider Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Ancient Cobalt Enchantment`, `Sandstorm in a Bottle`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-6.0` puan).
- Karma (`83.2` · kolaylık `4.5`): `Blood Rain Bow` (`Jester's Arrow`) + `Vampire Frog Staff`, `Death Bloom` · `Squirreltech Armor`
- Magic (`82.5` · kolaylık `4.5`): `Diamond Staff` + `Vampire Frog Staff`, `Death Bloom` · `Jungle Armor`
- Melee (`80.5` · kolaylık `4.0`): `Amazon` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Summoner (`79.9` · kolaylık `4.0`): `Snapthorn` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- **Masochist #1:** Sandgun Ranger (`80.8` · `Warding`): **`Platinum Armor`** · `Dunerider Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Ancient Cobalt Enchantment`, `Sandstorm in a Bottle`, `Tin Enchantment`
- **Expert #1:** Sandgun Ranger (`84.6` · `Warding`): **`Platinum Armor`** · `Dunerider Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Ancient Cobalt Enchantment`, `Sandstorm in a Bottle`
- **Classic #1:** Sandgun Ranger (`98.3` · `Warding`): **`Platinum Armor`** · `Shark Tooth Necklace`, `Fledgling Wings`, `Tin Enchantment`, `Jungle Enchantment`, `Sandstorm in a Bottle`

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
| 1 | Sandgun Ranger *(Ranged)* | `85.0` | `82.6` | `82.1` (Menacing · 228 · 12 sn) | `80.3` (Warding · 189 · 19 sn) |
| 2 | Blood Rain Bow + Vampire Frog Hibrit *(Karma)* | `84.5` | `82.0` | `81.5` (Menacing · 195 · 14 sn) | `79.4` (Warding · 163 · 22 sn) |
| 3 | Diamond Staff Mage *(Magic)* | `83.7` | `80.9` | `80.5` (Menacing · 166 · 17 sn) | `77.6` (Warding · 136 · 26 sn) |
| 4 | Snapthorn + Vampire Frog Summoner *(Summoner)* | `81.9` | `78.7` | `78.1` (Warding/Menacing · 107 · 26 sn) | `71.1` (Warding · 104 · 34 sn) |
| 5 | Starfury Melee *(Melee)* | `82.6` | `79.4` | `78.1` (Menacing · 105 · 27 sn) | `72.7` (Warding · 92 · 39 sn) |

**Eternity #1: Sandgun Ranger** (Ranged) · `82.1` puan · `Menacing` · ~228 DPS · ~12 sn

≈ **Yakın seçenekler:** Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `3.5/5` · uzaktan vurur · bu boss uzakta duranı zorlar, nişan ister
- **Silah:** `Sandgun` (`Sand Blocks`) · **destek:** `Vampire Frog Staff`, `Death Bloom`
- **Zırh:** `Platinum Armor`
- **Aksesuarlar (5):** `Dunerider Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Ancient Cobalt Enchantment`, `Sandstorm in a Bottle`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-8.5` puan).
- Karma (`81.5` · kolaylık `3.5`): `Blood Rain Bow` (`Jester's Arrow`) + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Magic (`80.5` · kolaylık `3.5`): `Diamond Staff` + `Vampire Frog Staff`, `Death Bloom` · `Jungle Armor`
- Summoner (`78.1` · kolaylık `4.0`): `Snapthorn` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Melee (`78.1` · kolaylık `3.5`): `Starfury` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- **Masochist #1:** Sandgun Ranger (`80.3` · `Warding`): **`Platinum Armor`** · `Dunerider Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Ancient Cobalt Enchantment`, `Sandstorm in a Bottle`, `Rich Mahogany Enchantment`
- **Expert #1:** Sandgun Ranger (`82.6` · `Warding`): **`Squirreltech Armor`** · `Dunerider Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Ancient Cobalt Enchantment`, `Sandstorm in a Bottle`
- **Classic #1:** Sandgun Ranger (`85.0` · `Warding`): **`Squirreltech Armor`** · `Dunerider Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Ancient Cobalt Enchantment`, `Sandstorm in a Bottle`

**Taktik (Eternity):**

- **Yer:** yakınında kal ve az hareket et. Uzaklaştıkça daha uzun zıplar. [G]
- **Kaçış:** üç zıplamadan biri büyüktür; ritmi sayıp büyük olanı bekle. [G]

**Kestikten sonra (Eternity):**

- **Al:** `Slimy Shield`. Satma, Deviantt sonrası `Supreme Deathbringer Fairy` tarifine girer.
- **Yap:** Ninja setiyle `Ninja Enchantment` hazırla; Underworld'ün üstündeki Demon'lardan `Demon Scythe` düşür.
- **Sıradaki, Eye of Cthulhu:** gece gelir. Uzun, düz bir platform kur.

### #3. Eye of Cthulhu *(Pre-HM, Early Pre-HM)*

- HP: Classic `2,800` · Expert `3,640` · Eternity `3,640` · Masochist `4,641`
- Savunma: vanilla `5` / Eternity `12` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Sandgun Ranger *(Ranged)* | `98.0` | `97.5` | `80.5` (Menacing · 220 · 17 sn) | `76.4` (Warding · 192 · 24 sn) |
| 2 | Blood Rain Bow + Vampire Frog Hibrit *(Karma)* | `97.8` | `97.3` | `79.4` (Menacing · 186 · 20 sn) | `74.6` (Warding · 167 · 28 sn) |
| 3 | Demon Scythe Mage *(Magic)* | `97.7` | `97.2` | `79.3` (Warding · 159 · 23 sn) | `72.6` (Warding · 161 · 29 sn) |
| 4 | Snapthorn + Vampire Frog Summoner *(Summoner)* | `97.0` | `96.4` | `74.5` (Warding · 93 · 39 sn) | `64.3` (Warding · 106 · 44 sn) |
| 5 | Starfury Melee *(Melee)* | `97.1` | `96.5` | `74.4` (Warding · 90 · 40 sn) | `64.6` (Warding · 96 · 49 sn) |

**Eternity #1: Sandgun Ranger** (Ranged) · `80.5` puan · `Menacing` · ~220 DPS · ~17 sn

≈ **Yakın seçenekler:** Karma, Magic. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Sandgun` (`Sand Blocks`) · **destek:** `Vampire Frog Staff`, `Death Bloom`
- **Zırh:** `Squirreltech Armor`
- **Aksesuarlar (5):** `Dunerider Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Ancient Cobalt Enchantment`, `Slimy Shield`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-8.3` puan).
- Karma (`79.4` · kolaylık `4.5`): `Blood Rain Bow` (`Jester's Arrow`) + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Magic (`79.3` · kolaylık `4.0`): `Demon Scythe` + `Vampire Frog Staff`, `Death Bloom` · `Jungle Armor`
- Summoner (`74.5` · kolaylık `4.0`): `Snapthorn` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Melee (`74.4` · kolaylık `4.5`): `Starfury` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- **Masochist #1:** Sandgun Ranger (`76.4` · `Warding`): **`Platinum Armor`** · `Dunerider Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Ancient Cobalt Enchantment`, `Slimy Shield`, `Gladiator Enchantment`
- **Expert #1:** Sandgun Ranger (`97.5` · `Warding`): **`Platinum Armor`** · `Hermes Boots`, `Fledgling Wings`, `Shark Tooth Necklace`, `Jungle Enchantment`, `Tin Enchantment`
- **Classic #1:** Sandgun Ranger (`98.0` · `Warding/Menacing`): **`Platinum Armor`** · `Hermes Boots`, `Fledgling Wings`, `Shark Tooth Necklace`, `Tin Enchantment`, `Jungle Enchantment`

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
| 1 | Sandgun Ranger *(Ranged)* | `83.3` | `78.2` | `77.5` (Menacing · 200 · 35 sn) | `66.5` (Warding · 167 · 63 sn) |
| 2 | Gray Zapinator Mage *(Magic)* | `82.7` | `77.4` | `76.3` (Warding · 161 · 44 sn) | `63.3` (Warding · 167 · 63 sn) |
| 3 | Demon Scythe + Vampire Frog Hibrit *(Karma)* | `83.2` | `77.9` | `75.9` (Warding · 165 · 42 sn) | `62.1` (Warding · 171 · 61 sn) |
| 4 | Snapthorn + Vampire Frog Summoner *(Summoner)* | `79.4` | `72.0` | `66.7` (Warding · 77 · 91 sn) | `52.1` (Warding · 94 · 111 sn) |
| 5 | Starfury Melee *(Melee)* | `80.5` | `72.8` | `65.4` (Warding · 71 · 99 sn) | `52.4` (Menacing · 108 · 97 sn) |

**Eternity #1: Sandgun Ranger** (Ranged) · `77.5` puan · `Menacing` · ~200 DPS · ~35 sn

≈ **Yakın seçenekler:** Magic, Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.0/5` · uzaktan vurur · bu boss uzakta duranı zorlar, nişan ister
- **Silah:** `Sandgun` (`Sand Blocks`) · **destek:** `Vampire Frog Staff`, `Death Bloom`
- **Zırh:** `Platinum Armor`
- **Aksesuarlar (5):** `Tiger Climbing Gear`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Slimy Shield`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-17.4` puan).
- Magic (`76.3` · kolaylık `4.0`): `Gray Zapinator` + `Vampire Frog Staff`, `Death Bloom` · `Bramblemage Armor`
- Karma (`75.9` · kolaylık `4.5`): `Demon Scythe` + `Vampire Frog Staff`, `Death Bloom` · `Bramblemage Armor`
- Summoner (`66.7` · kolaylık `4.5`): `Snapthorn` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Melee (`65.4` · kolaylık `4.0`): `Starfury` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- **Masochist #1:** Sandgun Ranger (`66.5` · `Warding`): **`Platinum Armor`** · `Tiger Climbing Gear`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Ancient Cobalt Enchantment`, `Slimy Shield`
- **Expert #1:** Sandgun Ranger (`78.2` · `Warding/Menacing`): **`Platinum Armor`** · `Tiger Climbing Gear`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Shark Tooth Necklace`
- **Classic #1:** Sandgun Ranger (`83.3` · `Menacing`): **`Squirreltech Armor`** · `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Ancient Cobalt Enchantment`, `Bezoar`

**Taktik (Eternity):**

- **Yer:** gövdesine değmek hasar vermez, yanından geçebilirsin. Yalnızca yere çakılırken vurur. [G][K]
- **Dikkat:** çakılınca tavandan taş düşer, başının üstünü kolla. Odadan çıkarsan içeri çekilirsin. [G][K]

**Kestikten sonra (Eternity):**

- **Al:** dört silahtan biri düşer. Summoner isen `Nekhakha`, Magic isen `Gilded Sceptre` gelene kadar tekrar kesmeye değer.
- **Yap:** evil biyomunda `Shadow Orb`/`Crimson Heart` kır. Sonrasında `Goblin Army` gelebilir; yenince `Abominationn` NPC ve `Goblin Tinkerer` açılır.
- **Sıradaki, dünyanın evil bossu:** Corruption'da Eater of Worlds, Crimson'da Brain of Cthulhu.

### #5. Eater of Worlds *(Pre-HM, Evil Boss (Corruption))*

- HP: Classic `10,050` · Expert `15,120` · Eternity `15,120` · Masochist `19,224`
- Savunma: vanilla `5` / Eternity `6` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Demon Scythe Mage *(Magic)* | `96.4` | `78.2` | `75.4` (Warding · 298 · 51 sn) | `63.9` (Warding · 286 · 67 sn) |
| 2 | Gray Zapinator + Vampire Frog Hibrit *(Karma)* | `95.6` | `75.0` | `72.5` (Warding · 222 · 68 sn) | `59.9` (Warding · 229 · 84 sn) |
| 3 | Sandgun Ranger *(Ranged)* | `95.9` | `75.2` | `72.3` (Warding · 209 · 72 sn) | `61.7` (Warding · 210 · 91 sn) |
| 4 | Starfury Melee *(Melee)* | `94.8` | `70.4` | `65.6` (Warding · 107 · 141 sn) | `50.2` (Warding · 113 · 170 sn) |
| 5 | Snapthorn + Dynamite Squirrel Summoner *(Summoner)* | `94.6` | `69.4` | `62.2` (Warding · 113 · 134 sn) | `49.4` (Warding · 118 · 162 sn) |

**Eternity #1: Demon Scythe Mage** (Magic) · `75.4` puan · `Warding` · ~298 DPS · ~51 sn

≈ **Yakın seçenekler:** Karma, Ranged. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.0/5` · orta menzil · biraz yaklaşman gerekir, nişan ister
- **Silah:** `Demon Scythe` · **destek:** `Vampire Frog Staff`, `Death Bloom`
- **Zırh:** `Bramblemage Armor`
- **Aksesuarlar (5):** `Tiger Climbing Gear`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Slimy Shield`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-19.6` puan).
- Karma (`72.5` · kolaylık `4.5`): `Gray Zapinator` + `Vampire Frog Staff`, `Death Bloom` · `Bramblemage Armor`
- Ranged (`72.3` · kolaylık `4.5`): `Sandgun` (`Sand Blocks`) + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Melee (`65.6` · kolaylık `4.5`): `Starfury` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Summoner (`62.2` · kolaylık `4.0`): `Snapthorn` + `Dynamite Squirrel Staff`, `Death Bloom` · `Platinum Armor`
- **Masochist #1:** Demon Scythe Mage (`63.9` · `Warding`): **`Jungle Armor`** · `Tiger Climbing Gear`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Slimy Shield`, `Ancient Cobalt Enchantment`
- **Expert #1:** Demon Scythe Mage (`78.2` · `Warding`): **`Bramblemage Armor`** · `Tiger Climbing Gear`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Bezoar`
- **Classic #1:** Demon Scythe Mage (`96.4` · `Warding`): **`Bramblemage Armor`** · `Amphibian Boots`, `Fledgling Wings`, `Tin Enchantment`, `Jungle Enchantment`, `Shark Tooth Necklace`

**Taktik (Eternity):**

- **Yer:** dövüşü yüzeye çek, yer altında sıkışma. [G]
- **Kaçış:** saldırmadan önce dizilir; dizilişe bakıp alev ve tükürükten önce yer değiştir. [G]

**Kestikten sonra (Eternity):**

- **Al:** `Rotting Heart`, ayrıca 60 `Shadow Scale` ve 200 `Demonite Ore`. `Pure Heart` hem bunu hem Brain'in `Gutted Heart`'ını ister, sakla.
- **Yap:** `Nightmare Pickaxe` ile `Hellstone` kaz, `Molten Armor` ve `Imp Staff` yap. Düşen meteordan `Star Cannon` parçalarını topla.
- **Sıradaki, Queen Bee:** Jungle'da kovan bul, içini genişletip platform kur; `Bezoar` tak.

### #6. Brain of Cthulhu *(Pre-HM, Evil Boss (Crimson))*

- HP: Classic `3,250` · Expert `5,525` · Eternity `7,969` · Masochist `10,137`
- Savunma: vanilla `11` / Eternity `6` · DR: `0%` / `12%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Demon Scythe Mage *(Magic)* | `85.8` | `83.2` | `78.9` (Warding · 247 · 32 sn) | `72.9` (Warding · 247 · 41 sn) |
| 2 | Sandgun Ranger *(Ranged)* | `83.8` | `81.0` | `77.0` (Menacing · 240 · 33 sn) | `70.7` (Warding · 201 · 50 sn) |
| 3 | Lightning Glaive Melee *(Melee)* | `84.9` | `81.7` | `76.8` (Warding · 187 · 43 sn) | `67.8` (Warding · 187 · 54 sn) |
| 4 | Blood Rain Bow + Vampire Frog Hibrit *(Karma)* | `83.7` | `80.6` | `76.4` (Menacing · 223 · 36 sn) | `69.7` (Warding · 189 · 54 sn) |
| 5 | Snapthorn + Dynamite Squirrel Summoner *(Summoner)* | `82.6` | `78.6` | `71.8` (Warding · 156 · 51 sn) | `61.2` (Warding · 156 · 65 sn) |

**Eternity #1: Demon Scythe Mage** (Magic) · `78.9` puan · `Warding` · ~247 DPS · ~32 sn

≈ **Yakın seçenekler:** Ranged, Melee. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.0/5` · orta menzil · biraz yaklaşman gerekir, nişan ister
- **Silah:** `Demon Scythe` · **destek:** `Vampire Frog Staff`, `Death Bloom`
- **Zırh:** `Shadow Armor`
- **Aksesuarlar (5):** `Tiger Climbing Gear`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Slimy Shield`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-15.2` puan).
- Ranged (`77.0` · kolaylık `4.5`): `Sandgun` (`Sand Blocks`) + `Vampire Frog Staff`, `Death Bloom` · `Shadow Armor`
- Melee (`76.8` · kolaylık `4.0`): `Lightning Glaive` + `Vampire Frog Staff`, `Death Bloom` · `Shadow Armor`
- Karma (`76.4` · kolaylık `4.5`): `Blood Rain Bow` (`Jester's Arrow`) + `Vampire Frog Staff`, `Death Bloom` · `Shadow Armor`
- Summoner (`71.8` · kolaylık `4.0`): `Snapthorn` + `Dynamite Squirrel Staff`, `Death Bloom` · `Obsidian Armor`
- **Masochist #1:** Demon Scythe Mage (`72.9` · `Warding`): **`Shadow Armor`** · `Tiger Climbing Gear`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Slimy Shield`, `Worm Scarf`
- **Expert #1:** Demon Scythe Mage (`83.2` · `Warding`): **`Bramblemage Armor`** · `Tiger Climbing Gear`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Bezoar`
- **Classic #1:** Demon Scythe Mage (`85.8` · `Warding`): **`Shadow Armor`** · `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Bezoar`, `Ancient Cobalt Enchantment`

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
| 1 | Star Cannon Ranger *(Ranged)* | `87.8` | `86.1` | `83.3` (Menacing · 302 · 16 sn) | `83.0` (Menacing · 318 · 19 sn) |
| 2 | Sandgun + Imp Hibrit *(Karma)* | `85.5` | `83.4` | `82.5` (Menacing · 280 · 17 sn) | `82.2` (Menacing · 294 · 21 sn) |
| 3 | Flamarang Melee *(Melee)* | `85.3` | `83.1` | `82.0` (Menacing · 262 · 18 sn) | `81.0` (Warding · 232 · 26 sn) |
| 4 | Demon Scythe Mage *(Magic)* | `85.2` | `82.7` | `81.8` (Menacing · 221 · 22 sn) | `80.7` (Warding · 198 · 31 sn) |
| 5 | Snapthorn + Dynamite Squirrel Summoner *(Summoner)* | `83.3` | `80.5` | `79.6` (Armored · 166 · 29 sn) | `75.5` (Warding · 117 · 52 sn) |

**Eternity #1: Star Cannon Ranger** (Ranged) · `83.3` puan · `Menacing` · ~302 DPS · ~16 sn

≈ **Yakın seçenekler:** Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Star Cannon` (`Fallen Stars`) · **destek:** `Imp Staff`, `Death Bloom`
- **Zırh:** `Crimson Armor`
- **Aksesuarlar (5):** `Meteor Enchantment`, `Frostspark Boots`, `Bundle of Horseshoe Balloons`, `Jungle Enchantment`, `Fossil Enchantment`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-7.6` puan).
- Karma (`82.5` · kolaylık `4.5`): `Sandgun` (`Sand Blocks`) + `Imp Staff`, `Death Bloom` · `Crimson Armor`
- Melee (`82.0` · kolaylık `4.0`): `Flamarang` + `Imp Staff`, `Death Bloom` · `Molten Armor`
- Magic (`81.8` · kolaylık `4.0`): `Demon Scythe` + `Imp Staff`, `Death Bloom` · `Crimson Armor`
- Summoner (`79.6` · kolaylık `4.0`): `Snapthorn` + `Dynamite Squirrel Staff`, `Death Bloom` · `Obsidian Armor`
- **Masochist #1:** Star Cannon Ranger (`83.0` · `Menacing`): **`Crimson Armor`** · `Meteor Enchantment`, `Frostspark Boots`, `Bundle of Horseshoe Balloons`, `Jungle Enchantment`, `Fossil Enchantment`, `Slimy Shield`
- **Expert #1:** Star Cannon Ranger (`86.1` · `Warding`): **`Crimson Armor`** · `Meteor Enchantment`, `Frostspark Boots`, `Bundle of Horseshoe Balloons`, `Jungle Enchantment`, `Fossil Enchantment`
- **Classic #1:** Star Cannon Ranger (`87.8` · `Warding`): **`Crimson Armor`** · `Frostspark Boots`, `Bundle of Horseshoe Balloons`, `Jungle Enchantment`, `Fossil Enchantment`, `Meteor Enchantment`

**Taktik (Eternity):**

- **Yer:** çok kaçar. Uzaktan vuruyorsan önüne nişan al, yakın silahla yanından geçerken vur. [G]
- **Dikkat:** zehirlenirsen yakındaki bal havuzuna gir. [G]

**Kestikten sonra (Eternity):**

- **Al:** `The Queen's Stinger`. Hem dash hem zırh delme verir, hemen tak.
- **Yap:** `The Bee's Knees` ve arı seti düşene kadar tekrar kes; setle `Bee Enchantment` (uçuş) yap. `Terraspark Boots`'u bitir.
- **Sıradaki, Skeletron:** gece Dungeon kapısındaki `Old Man` ile konuş.

### #8. Skeletron *(Pre-HM, Late Pre-HM)*

- HP: Classic `5,600` · Expert `11,920` · Eternity `10,210` · Masochist `13,018`
- Savunma: vanilla `11` / Eternity `11` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | The Bee's Knees Ranger *(Ranged)* | `88.8` | `84.1` | `84.7` (Menacing · 328 · 31 sn) | `82.9` (Warding/Menacing · 352 · 37 sn) |
| 2 | Star Cannon + Imp Hibrit *(Karma)* | `88.7` | `85.0` | `82.9` (Menacing · 334 · 31 sn) | `80.8` (Armored · 288 · 45 sn) |
| 3 | Flamarang Melee *(Melee)* | `85.6` | `80.5` | `81.1` (Menacing · 259 · 40 sn) | `77.7` (Armored · 204 · 64 sn) |
| 4 | Demon Scythe Mage *(Magic)* | `85.3` | `79.9` | `80.4` (Menacing · 217 · 47 sn) | `77.7` (Armored · 194 · 67 sn) |
| 5 | Snapthorn + Dynamite Squirrel Summoner *(Summoner)* | `83.6` | `77.8` | `75.2` (Menacing · 150 · 68 sn) | `71.7` (Armored · 136 · 96 sn) |

**Eternity #1: The Bee's Knees Ranger** (Ranged) · `84.7` puan · `Menacing` · ~328 DPS · ~31 sn

≈ **Yakın seçenekler:** Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `The Bee's Knees` (`Wooden Arrows`) · **destek:** `Imp Staff`, `Hive Staff`
- **Zırh:** `Crimson Armor`
- **Aksesuarlar (5):** `Shield of Cthulhu`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Fossil Enchantment`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Honeyed Goggles` (`-8.8` puan).
- Karma (`82.9` · kolaylık `4.5`): `Star Cannon` (`Fallen Stars`) + `Imp Staff`, `Hive Staff` · `Bee Armor`
- Melee (`81.1` · kolaylık `4.0`): `Flamarang` + `Imp Staff`, `Hive Staff` · `Molten Armor`
- Magic (`80.4` · kolaylık `4.0`): `Demon Scythe` + `Imp Staff`, `Hive Staff` · `Crimson Armor`
- Summoner (`75.2` · kolaylık `4.0`): `Snapthorn` + `Dynamite Squirrel Staff`, `Hive Staff` · `Crimson Armor`
- **Masochist #1:** The Bee's Knees Ranger (`82.9` · `Warding/Menacing`): **`Crimson Armor`** · `Shield of Cthulhu`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Fossil Enchantment`, `Stinger Necklace`
- **Expert #1:** Star Cannon + Imp Hibrit (`85.0` · `Menacing`): **`Crimson Armor`** · `Shield of Cthulhu`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Fossil Enchantment`
- **Classic #1:** The Bee's Knees Ranger (`88.8` · `Warding`): **`Crimson Armor`** · `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Jungle Enchantment`, `Fossil Enchantment`, `Meteor Enchantment`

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
| 1 | The Bee's Knees Ranger *(Ranged)* | `97.4` | `85.6` | `83.8` (Menacing · 389 · 34 sn) | `82.2` (Menacing · 406 · 41 sn) |
| 2 | Book of Skulls Mage *(Magic)* | `97.1` | `84.2` | `82.4` (Menacing · 314 · 42 sn) | `80.8` (Menacing · 354 · 47 sn) |
| 3 | Star Cannon + Imp Hibrit *(Karma)* | `97.7` | `86.2` | `82.0` (Menacing · 372 · 35 sn) | `80.3` (Menacing · 371 · 45 sn) |
| 4 | Flamarang Melee *(Melee)* | `97.2` | `82.5` | `80.6` (Menacing · 299 · 44 sn) | `78.1` (Warding · 264 · 63 sn) |
| 5 | Spinal Tap + Dynamite Squirrel Summoner *(Summoner)* | `96.4` | `81.5` | `79.5` (Menacing · 271 · 48 sn) | `75.7` (Warding · 196 · 85 sn) |

**Eternity #1: The Bee's Knees Ranger** (Ranged) · `83.8` puan · `Menacing` · ~389 DPS · ~34 sn

≈ **Yakın seçenekler:** Magic, Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `The Bee's Knees` (`Wooden Arrows`) · **destek:** `Imp Staff`, `Hive Staff`
- **Zırh:** `Necro Armor`
- **Aksesuarlar (5):** `Shield of Cthulhu`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Fossil Enchantment`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-13.5` puan). Bu bossa yakınken uçan binekten düşersin, yalnız yürüyen binek işe yarar.
- Magic (`82.4` · kolaylık `5.0`): `Book of Skulls` + `Imp Staff`, `Hive Staff` · `Crimson Armor`
- Karma (`82.0` · kolaylık `4.5`): `Star Cannon` (`Fallen Stars`) + `Imp Staff`, `Hive Staff` · `Bee Armor`
- Melee (`80.6` · kolaylık `3.5`): `Flamarang` + `Imp Staff`, `Hive Staff` · `Molten Armor`
- Summoner (`79.5` · kolaylık `3.5`): `Spinal Tap` + `Dynamite Squirrel Staff`, `Hive Staff` · `Bee Armor`
- **Masochist #1:** The Bee's Knees Ranger (`82.2` · `Menacing`): **`Crimson Armor`** · `Shield of Cthulhu`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Fossil Enchantment`, `Stinger Necklace`
- **Expert #1:** Star Cannon + Imp Hibrit (`86.2` · `Warding`): **`Necro Armor`** · `Shield of Cthulhu`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Fossil Enchantment`
- **Classic #1:** Star Cannon + Imp Hibrit (`97.7` · `Warding`): **`Platinum Armor`** · `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Molten Enchantment`, `Obsidian Shield`, `Tin Enchantment`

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

- HP: Classic `6,250` · Expert `12,500` · Eternity `19,250` · Masochist `30,938`
- Savunma: vanilla `10` / Eternity `10` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | The Bee's Knees Ranger *(Ranged)* | `88.4` | `84.8` | `81.6` (Menacing · 392 · 49 sn) | `76.6` (Warding · 321 · 96 sn) |
| 2 | Book of Skulls Mage *(Magic)* | `87.5` | `83.5` | `80.1` (Menacing · 316 · 61 sn) | `75.2` (Armored · 282 · 110 sn) |
| 3 | Star Cannon + Imp Hibrit *(Karma)* | `88.0` | `85.0` | `79.4` (Menacing · 325 · 59 sn) | `74.6` (Armored · 285 · 108 sn) |
| 4 | Flamarang Melee *(Melee)* | `85.2` | `81.1` | `77.3` (Menacing · 284 · 68 sn) | `71.0` (Armored · 227 · 136 sn) |
| 5 | Spinal Tap + Dynamite Squirrel Summoner *(Summoner)* | `84.9` | `80.5` | `74.5` (Menacing · 185 · 104 sn) | `67.8` (Armored · 162 · 191 sn) |

**Eternity #1: The Bee's Knees Ranger** (Ranged) · `81.6` puan · `Menacing` · ~392 DPS · ~49 sn

≈ **Yakın seçenekler:** Magic, Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `The Bee's Knees` (`Wooden Arrows`) · **destek:** `Imp Staff`, `Houndius Shootius`
- **Zırh:** `Necro Armor`
- **Aksesuarlar (5):** `Shield of Cthulhu`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Fossil Enchantment`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Honeyed Goggles` (`-15.7` puan).
- Magic (`80.1` · kolaylık `5.0`): `Book of Skulls` + `Imp Staff`, `Houndius Shootius` · `Crimson Armor`
- Karma (`79.4` · kolaylık `4.5`): `Star Cannon` (`Fallen Stars`) + `Imp Staff`, `Houndius Shootius` · `Crimson Armor`
- Melee (`77.3` · kolaylık `4.0`): `Flamarang` + `Imp Staff`, `Houndius Shootius` · `Molten Armor`
- Summoner (`74.5` · kolaylık `4.0`): `Spinal Tap` + `Dynamite Squirrel Staff`, `Houndius Shootius` · `Crimson Armor`
- **Masochist #1:** The Bee's Knees Ranger (`76.6` · `Warding`): **`Crimson Armor`** · `Shield of Cthulhu`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Fossil Enchantment`, `Brain of Confusion`
- **Expert #1:** Star Cannon + Imp Hibrit (`85.0` · `Menacing`): **`Crimson Armor`** · `Shield of Cthulhu`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Fossil Enchantment`
- **Classic #1:** The Bee's Knees Ranger (`88.4` · `Warding`): **`Necro Armor`** · `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Jungle Enchantment`, `Fossil Enchantment`, `Meteor Enchantment`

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
- Savunma: vanilla `6` / Eternity `6` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | The Bee's Knees Ranger *(Ranged)* | `86.3` | `84.8` | `75.0` (Armored · 497 · 43 sn) | `67.6` (Armored · 510 · 48 sn) |
| 2 | Book of Skulls Mage *(Magic)* | `85.5` | `83.9` | `72.6` (Armored · 444 · 48 sn) | `65.5` (Armored · 454 · 54 sn) |
| 3 | Star Cannon + Imp Hibrit *(Karma)* | `86.4` | `85.1` | `72.6` (Armored · 455 · 47 sn) | `65.5` (Armored · 466 · 52 sn) |
| 4 | Flamarang Melee *(Melee)* | `83.4` | `81.6` | `66.4` (Armored · 386 · 55 sn) | `60.9` (Armored · 394 · 62 sn) |
| 5 | Spinal Tap + Dynamite Squirrel Summoner *(Summoner)* | `82.9` | `80.9` | `64.5` (Armored · 344 · 62 sn) | `59.4` (Armored · 344 · 71 sn) |

**Eternity #1: The Bee's Knees Ranger** (Ranged) · `75.0` puan · `Armored` · ~497 DPS · ~43 sn

≈ **Yakın seçenekler:** Magic, Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `The Bee's Knees` (`Wooden Arrows`) · **destek:** `Imp Staff`, `Houndius Shootius`
- **Zırh:** `Nekomi Armor`
- **Aksesuarlar (5):** `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Bee Enchantment`, `Jungle Enchantment`, `Biotonic`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Honeyed Goggles` (`-12.9` puan).
- Magic (`72.6` · kolaylık `5.0`): `Book of Skulls` + `Imp Staff`, `Houndius Shootius` · `Nekomi Armor`
- Karma (`72.6` · kolaylık `4.5`): `Star Cannon` (`Fallen Stars`) + `Imp Staff`, `Houndius Shootius` · `Nekomi Armor`
- Melee (`66.4` · kolaylık `4.0`): `Flamarang` + `Imp Staff`, `Houndius Shootius` · `Nekomi Armor`
- Summoner (`64.5` · kolaylık `4.0`): `Spinal Tap` + `Dynamite Squirrel Staff`, `Houndius Shootius` · `Nekomi Armor`
- **Masochist #1:** The Bee's Knees Ranger (`67.6` · `Armored`): **`Nekomi Armor`** · `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Bee Enchantment`, `Jungle Enchantment`, `Biotonic`, `Brain of Confusion`
- **Expert #1:** Star Cannon + Imp Hibrit (`85.1` · `Warding`): **`Nekomi Armor`** · `Zephyrus Boots`, `Bee Enchantment`, `Jungle Enchantment`, `Fossil Enchantment`, `Meteor Enchantment`
- **Classic #1:** Star Cannon + Imp Hibrit (`86.4` · `Warding`): **`Nekomi Armor`** · `Zephyrus Boots`, `Jungle Enchantment`, `Fossil Enchantment`, `Meteor Enchantment`, `Bezoar`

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
| 1 | Fetid Baghnakhs Melee *(Melee)* | `87.2` | `84.8` | `85.7` (Warding · 1024 · 32 sn) | `84.6` (Warding/Menacing · 1158 · 36 sn) |
| 2 | Cursed Flames Mage *(Magic)* | `86.8` | `84.4` | `85.4` (Warding · 978 · 34 sn) | `84.0` (Warding · 998 · 42 sn) |
| 3 | Vineslinger + Pirate Hibrit *(Karma)* | `87.0` | `84.3` | `85.2` (Warding/Menacing · 857 · 39 sn) | `83.8` (Warding/Menacing · 899 · 47 sn) |
| 4 | Daedalus Stormbow Ranger *(Ranged)* | `87.5` | `85.2` | `84.5` (Warding/Menacing · 802 · 41 sn) | `83.1` (Warding · 811 · 52 sn) |
| 5 | Firecracker + Overgrown Key Summoner *(Summoner)* | `85.3` | `82.4` | `82.5` (Menacing · 890 · 37 sn) | `81.2` (Warding · 769 · 55 sn) |

**Eternity #1: Fetid Baghnakhs Melee** (Melee) · `85.7` puan · `Warding` · ~1024 DPS · ~32 sn

≈ **Yakın seçenekler:** Magic, Karma, Ranged. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `3.5/5` · yakından vurur · bossun dibinde durman gerekir, nişan ister
- **Silah:** `Fetid Baghnakhs` · **destek:** `Pirate Staff`, `Queen Spider Staff`, `Golden Shower`
- **Zırh:** `Adamantite Armor`
- **Aksesuarlar (6):** `Frozen Wings`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Jungle Enchantment`, `Fossil Enchantment`, `Ankh Shield`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Scaly Truffle` (`-5.3` puan).
- Magic (`85.4` · kolaylık `4.0`): `Cursed Flames` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Adamantite Armor`
- Karma (`85.2` · kolaylık `4.0`): `Vineslinger` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Adamantite Armor`
- Ranged (`84.5` · kolaylık `4.0`): `Daedalus Stormbow` (`Holy Arrows`) + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Frost Armor`
- Summoner (`82.5` · kolaylık `4.0`): `Firecracker` + `Overgrown Key`, `Queen Spider Staff`, `Golden Shower` · `Spider Armor`
- **Masochist #1:** Fetid Baghnakhs Melee (`84.6` · `Warding/Menacing`): **`Adamantite Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Jungle Enchantment`, `Fossil Enchantment`, `Ankh Shield`, `Star Veil`
- **Expert #1:** Daedalus Stormbow Ranger (`85.2` · `Menacing`): **`Adamantite Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Shield of Cthulhu`, `Fossil Enchantment`, `Ankh Shield`, `Star Veil`
- **Classic #1:** Daedalus Stormbow Ranger (`87.5` · `Warding`): **`Adamantite Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Jungle Enchantment`, `Ankh Shield`, `Fossil Enchantment`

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
| 1 | Medusa Head Mage *(Magic)* | `84.9` | `79.0` | `82.8` (Warding/Menacing · 959 · 52 sn) | `79.8` (Armored · 950 · 79 sn) |
| 2 | Cursed Flames + Pirate Hibrit *(Karma)* | `86.9` | `82.3` | `82.6` (Warding · 1009 · 50 sn) | `79.4` (Armored · 1008 · 74 sn) |
| 3 | Fetid Baghnakhs Melee *(Melee)* | `86.8` | `82.2` | `82.6` (Menacing · 1250 · 40 sn) | `79.3` (Armored · 1084 · 69 sn) |
| 4 | Daedalus Stormbow Ranger *(Ranged)* | `87.4` | `82.8` | `81.6` (Warding/Menacing · 892 · 56 sn) | `78.0` (Armored · 826 · 91 sn) |
| 5 | Firecracker + Overgrown Key Summoner *(Summoner)* | `85.1` | `80.2` | `80.5` (Armored · 850 · 59 sn) | `77.1` (Armored · 844 · 89 sn) |

**Eternity #1: Medusa Head Mage** (Magic) · `82.8` puan · `Warding/Menacing` · ~959 DPS · ~52 sn

≈ **Yakın seçenekler:** Karma, Melee, Ranged. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.0/5` · orta menzil · biraz yaklaşman gerekir
- **Silah:** `Medusa Head` · **destek:** `Pirate Staff`, `Queen Spider Staff`, `Golden Shower`
- **Zırh:** `Crystal Assassin Armor`
- **Aksesuarlar (6):** `Gelic Wings`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Ankh Shield`, `Fossil Enchantment`, `Star Veil`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Scaly Truffle` (`-8.1` puan).
- Karma (`82.6` · kolaylık `3.5`): `Cursed Flames` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Crystal Assassin Armor`
- Melee (`82.6` · kolaylık `3.0`): `Fetid Baghnakhs` + `Spider Staff`, `Queen Spider Staff`, `Golden Shower` · `Adamantite Armor`
- Ranged (`81.6` · kolaylık `3.5`): `Daedalus Stormbow` (`Holy Arrows`) + `Spider Staff`, `Queen Spider Staff`, `Golden Shower` · `Crystal Assassin Armor`
- Summoner (`80.5` · kolaylık `3.5`): `Firecracker` + `Overgrown Key`, `Queen Spider Staff`, `Golden Shower` · `Spider Armor`
- **Masochist #1:** Medusa Head Mage (`79.8` · `Armored`): **`Adamantite Armor`** · `Gelic Wings`, `Terraspark Boots`, `Crystal Assassin Enchantment`, `Biotonic`, `Supreme Deathbringer Fairy`, `Star Veil`, `Fossil Enchantment`
- **Expert #1:** Daedalus Stormbow Ranger (`82.8` · `Menacing`): **`Crystal Assassin Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Shield of Cthulhu`, `Fossil Enchantment`, `Star Veil`, `Ankh Shield`
- **Classic #1:** Daedalus Stormbow Ranger (`87.4` · `Menacing`): **`Crystal Assassin Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Crystal Assassin Enchantment`, `Fossil Enchantment`, `Ankh Shield`

**Taktik (Eternity):**

- **Yer:** orta mesafede kal. Uzaktayken lazer ve şok dalgası, dibindeyken dash yersin. [G]
- **Dikkat:** her isabet savunmanı siler, art arda vurulma. [K]

**Kestikten sonra (Eternity):**

- **Al:** dört silahtan biri düşer. Ranged isen `Naval Rustrifle` gelene kadar tekrar kesmeye değer.
- **Al:** `Rusted Oxygen Tank`. Takma, envanterde dururken çalışır.
- **Sıradaki, The Destroyer:** `Daedalus Stormbow` ve bol `Holy Arrow` hazırla. Uzun ve yüksek bir platform kur, gece çağır.

### #14. The Destroyer *(HM, Mech #1)*

- HP: Classic `80,000` · Expert `120,000` · Eternity `120,000` · Masochist `153,000`
- Savunma: vanilla `28` / Eternity `28` · DR: `0%` / `27%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Naval Rustrifle Ranger *(Ranged)* | `79.1` | `75.0` | `72.1` (Menacing · 795 · 151 sn) | `70.0` (Warding · 684 · 224 sn) |
| 2 | Vineslinger Melee *(Melee)* | `79.0` | `74.7` | `71.2` (Menacing · 692 · 173 sn) | `69.0` (Warding · 588 · 260 sn) |
| 3 | Cursed Flames Mage *(Magic)* | `78.3` | `74.1` | `71.1` (Menacing · 723 · 166 sn) | `69.1` (Warding · 665 · 230 sn) |
| 4 | Drippler Crippler + Pirate Hibrit *(Karma)* | `78.5` | `74.2` | `70.8` (Menacing · 672 · 179 sn) | `68.6` (Warding · 572 · 268 sn) |
| 5 | Firecracker + Overgrown Key Summoner *(Summoner)* | `73.4` | `69.4` | `63.4` (Warding · 414 · 290 sn) | `60.4` (Warding · 354 · 433 sn) |

**Eternity #1: Naval Rustrifle Ranger** (Ranged) · `72.1` puan · `Menacing` · ~795 DPS · ~151 sn

≈ **Yakın seçenekler:** Melee, Magic, Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Naval Rustrifle` (`Ichor Bullets`) · **destek:** `Pirate Staff`, `Queen Spider Staff`
- **Zırh:** `Frost Armor`
- **Aksesuarlar (6):** `Gelic Wings`, `Terraspark Boots`, `Supreme Deathbringer Fairy`, `Fossil Enchantment`, `Crystal Assassin Enchantment`, `Star Veil`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Scaly Truffle` (`-6.5` puan).
- Melee (`71.2` · kolaylık `4.0`): `Vineslinger` + `Pirate Staff`, `Queen Spider Staff` · `Adamantite Armor`
- Magic (`71.1` · kolaylık `4.5`): `Cursed Flames` + `Pirate Staff`, `Queen Spider Staff` · `Crystal Assassin Armor`
- Karma (`70.8` · kolaylık `4.0`): `Drippler Crippler` + `Pirate Staff`, `Queen Spider Staff` · `Adamantite Armor`
- Summoner (`63.4` · kolaylık `4.0`): `Firecracker` + `Overgrown Key`, `Queen Spider Staff` · `Spider Armor`
- **Masochist #1:** Naval Rustrifle Ranger (`70.0` · `Warding`): **`Frost Armor`** · `Gelic Wings`, `Zephyrus Boots`, `Jungle Enchantment`, `Supreme Deathbringer Fairy`, `Fossil Enchantment`, `Star Veil`, `Ankh Shield`
- **Expert #1:** Naval Rustrifle Ranger (`75.0` · `Menacing`): **`Crystal Assassin Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Shield of Cthulhu`, `Fossil Enchantment`, `Star Veil`, `Ankh Shield`
- **Classic #1:** Naval Rustrifle Ranger (`79.1` · `Menacing`): **`Crystal Assassin Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Crystal Assassin Enchantment`, `Fossil Enchantment`, `Ankh Shield`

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
- Savunma: vanilla `33` / Eternity `33` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Phantom Phoenix Ranger *(Ranged)* | `87.1` | `84.9` | `82.6` (Menacing · 1105 · 49 sn) | `80.7` (Armored · 999 · 70 sn) |
| 2 | Light Discs Melee *(Melee)* | `86.8` | `84.8` | `82.4` (Menacing · 1158 · 47 sn) | `80.6` (Warding/Menacing · 996 · 70 sn) |
| 3 | Tome of Infinite Wisdom Mage *(Magic)* | `86.7` | `84.5` | `82.4` (Menacing · 1094 · 50 sn) | `80.8` (Armored · 1096 · 64 sn) |
| 4 | Cursed Flames + Pirate Hibrit *(Karma)* | `86.9` | `84.9` | `82.3` (Menacing · 1092 · 50 sn) | `80.8` (Warding/Menacing · 1033 · 67 sn) |
| 5 | Voltaic Chain + Overgrown Key Summoner *(Summoner)* | `86.2` | `83.7` | `80.9` (Menacing · 895 · 61 sn) | `79.3` (Armored · 879 · 79 sn) |

**Eternity #1: Phantom Phoenix Ranger** (Ranged) · `82.6` puan · `Menacing` · ~1105 DPS · ~49 sn

≈ **Yakın seçenekler:** Melee, Magic, Karma, Summoner. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Phantom Phoenix` (`Holy Arrows`) · **destek:** `Pirate Staff`, `Queen Spider Staff`, `Golden Shower`
- **Zırh:** `Hallowed Armor`
- **Aksesuarlar (6):** `Gelic Wings`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Ankh Shield`, `Hallowed Enchantment`, `Star Veil`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Scaly Truffle` (`-6.3` puan).
- Melee (`82.4` · kolaylık `4.5`): `Light Discs` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Monk Armor`
- Magic (`82.4` · kolaylık `4.5`): `Tome of Infinite Wisdom` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Hallowed Armor`
- Karma (`82.3` · kolaylık `4.5`): `Cursed Flames` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Hallowed Armor`
- Summoner (`80.9` · kolaylık `4.0`): `Voltaic Chain` + `Overgrown Key`, `Queen Spider Staff`, `Golden Shower` · `Hallowed Armor`
- **Masochist #1:** Cursed Flames + Pirate Hibrit (`80.8` · `Warding/Menacing`): **`Squire Armor`** · `Gelic Wings`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Monk Enchantment`, `Hallowed Enchantment`, `Star Veil`, `Ankh Shield`
- **Expert #1:** Cursed Flames + Pirate Hibrit (`84.9` · `Menacing`): **`Apprentice Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Shield of Cthulhu`, `Fossil Enchantment`, `Cobalt Enchantment`, `Ankh Shield`
- **Classic #1:** Phantom Phoenix Ranger (`87.1` · `Menacing`): **`Hallowed Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Crystal Assassin Enchantment`, `Fossil Enchantment`, `Ankh Shield`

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
| 1 | The Baron's Tusk Melee *(Melee)* | `85.4` | `83.1` | `83.2` (Menacing · 1170 · 51 sn) | `81.9` (Menacing · 1215 · 63 sn) |
| 2 | Naval Rustrifle + Pirate Hibrit *(Karma)* | `84.6` | `82.1` | `82.8` (Menacing · 1041 · 58 sn) | `81.3` (Menacing · 1085 · 70 sn) |
| 3 | Tome of Infinite Wisdom Mage *(Magic)* | `84.4` | `82.0` | `82.4` (Warding · 1050 · 57 sn) | `81.2` (Menacing · 1252 · 61 sn) |
| 4 | Phantom Phoenix Ranger *(Ranged)* | `84.8` | `82.2` | `82.1` (Warding/Menacing · 1023 · 59 sn) | `81.2` (Menacing · 1208 · 63 sn) |
| 5 | Voltaic Chain + Overgrown Key Summoner *(Summoner)* | `83.6` | `80.8` | `80.3` (Menacing · 854 · 70 sn) | `78.5` (Warding · 778 · 98 sn) |

**Eternity #1: The Baron's Tusk Melee** (Melee) · `83.2` puan · `Menacing` · ~1170 DPS · ~51 sn

≈ **Yakın seçenekler:** Karma, Magic, Ranged. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `3.0/5` · yakından vurur · bossun dibinde durman gerekir, nişan ister
- **En rahat:** Naval Rustrifle + Pirate Hibrit (Karma) · kolaylık `4.5/5` · `82.8` puan
- **Silah:** `The Baron's Tusk` · **destek:** `Pirate Staff`, `Queen Spider Staff`, `Golden Shower`
- **Zırh:** `Squire Armor`
- **Aksesuarlar (6):** `Gelic Wings`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Monk Enchantment`, `Fossil Enchantment`, `Ankh Shield`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Scaly Truffle` (`-5.9` puan).
- Karma (`82.8` · kolaylık `4.5`): `Naval Rustrifle` (`Ichor Bullets`) + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Squire Armor`
- Magic (`82.4` · kolaylık `4.5`): `Tome of Infinite Wisdom` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Apprentice Armor`
- Ranged (`82.1` · kolaylık `4.5`): `Phantom Phoenix` (`Holy Arrows`) + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Hallowed Armor`
- Summoner (`80.3` · kolaylık `4.0`): `Voltaic Chain` + `Overgrown Key`, `Queen Spider Staff`, `Golden Shower` · `Hallowed Armor`
- **Masochist #1:** The Baron's Tusk Melee (`81.9` · `Menacing`): **`Squire Armor`** · `Gelic Wings`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Monk Enchantment`, `Hallowed Enchantment`, `Ankh Shield`, `Star Veil` · **En rahat:** Naval Rustrifle + Pirate Hibrit
- **Expert #1:** The Baron's Tusk Melee (`83.1` · `Menacing`): **`Monk Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Shield of Cthulhu`, `Fossil Enchantment`, `Ankh Shield`, `Cobalt Enchantment` · **En rahat:** Phantom Phoenix Ranger
- **Classic #1:** The Baron's Tusk Melee (`85.4` · `Menacing`): **`Monk Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Crystal Assassin Enchantment`, `Ankh Shield`, `Fossil Enchantment` · **En rahat:** Phantom Phoenix Ranger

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
| 1 | Rainbow Rod Mage *(Magic)* | `85.2` | `79.1` | `82.3` (Menacing · 1591 · 60 sn) | `78.8` (Warding/Menacing · 1452 · 99 sn) |
| 2 | Chlorophyte Shotbow Ranger *(Ranged)* | `84.9` | `79.1` | `81.3` (Menacing · 1510 · 64 sn) | `78.5` (Warding/Menacing · 1453 · 99 sn) |
| 3 | Venom Staff + Pirate Hibrit *(Karma)* | `84.7` | `78.7` | `80.6` (Warding · 1251 · 77 sn) | `78.2` (Menacing · 1489 · 97 sn) |
| 4 | Twinrangs Melee *(Melee)* | `85.1` | `78.7` | `80.4` (Warding · 1123 · 86 sn) | `77.8` (Menacing · 1345 · 107 sn) |
| 5 | Voltaic Chain + Overgrown Key Summoner *(Summoner)* | `83.0` | `75.3` | `78.2` (Warding/Menacing · 1026 · 94 sn) | `74.9` (Warding · 918 · 157 sn) |

**Eternity #1: Rainbow Rod Mage** (Magic) · `82.3` puan · `Menacing` · ~1591 DPS · ~60 sn

≈ **Yakın seçenekler:** Ranged, Karma, Melee. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `3.5/5` · uzaktan vurur · bu boss uzakta duranı zorlar, nişan ister
- **Silah:** `Rainbow Rod` · **destek:** `Pirate Staff`, `Queen Spider Staff`, `Golden Shower`
- **Zırh:** `Apprentice Armor`
- **Aksesuarlar (6):** `Butterfly Wings`, `Aeolus Boots`, `Supreme Deathbringer Fairy`, `Fossil Enchantment`, `Star Veil`, `Pure Heart`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Scaly Truffle` (`-10.2` puan).
- Ranged (`81.3` · kolaylık `3.5`): `Chlorophyte Shotbow` (`Holy Arrows`) + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Chlorophyte Armor`
- Karma (`80.6` · kolaylık `3.5`): `Venom Staff` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Squire Armor`
- Melee (`80.4` · kolaylık `4.0`): `Twinrangs` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Squire Armor`
- Summoner (`78.2` · kolaylık `4.0`): `Voltaic Chain` + `Overgrown Key`, `Queen Spider Staff`, `Golden Shower` · `Spider Armor`
- **Masochist #1:** Rainbow Rod Mage (`78.8` · `Warding/Menacing`): **`Chlorophyte Armor`** · `Butterfly Wings`, `Aeolus Boots`, `Supreme Deathbringer Fairy`, `Pure Heart`, `Fossil Enchantment`, `Biotonic`, `Star Veil`
- **Expert #1:** Chlorophyte Shotbow Ranger (`79.1` · `Menacing`): **`Chlorophyte Armor`** · `Butterfly Wings`, `Aeolus Boots`, `Shield of Cthulhu`, `Hallowed Enchantment`, `Star Veil`, `Ankh Shield`
- **Classic #1:** Rainbow Rod Mage (`85.2` · `Menacing`): **`Apprentice Armor`** · `Butterfly Wings`, `Aeolus Boots`, `Monk Enchantment`, `Fossil Enchantment`, `Ankh Shield`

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
| 1 | Rainbow Rod + Expixive Hibrit *(Karma)* | `88.8` | `86.4` | `82.0` (Warding/Menacing · 1308 · 64 sn) | `80.7` (Warding · 1219 · 88 sn) |
| 2 | Twinrangs Melee *(Melee)* | `88.7` | `86.1` | `80.5` (Warding · 1028 · 82 sn) | `79.2` (Warding · 1033 · 104 sn) |
| 3 | Crystalline Congregation Mage *(Magic)* | `89.2` | `86.9` | `79.9` (Warding · 1436 · 58 sn) | `74.8` (Warding · 1366 · 78 sn) |
| 4 | Chlorophyte Shotbow Ranger *(Ranged)* | `88.1` | `85.7` | `79.4` (Warding · 1345 · 62 sn) | `74.9` (Warding · 1345 · 80 sn) |
| 5 | Voltaic Chain + Expixive Summoner *(Summoner)* | `87.8` | `85.3` | `79.1` (Warding · 940 · 89 sn) | `76.7` (Warding · 940 · 114 sn) |

**Eternity #1: Rainbow Rod + Expixive Hibrit** (Karma) · `82.0` puan · `Warding/Menacing` · ~1308 DPS · ~64 sn

≈ **Yakın seçenekler:** Melee, Magic. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Rainbow Rod` · **destek:** `Expixive Staff`, `Queen Spider Staff`, `Golden Shower`
- **Zırh:** `Squire Armor`
- **Aksesuarlar (6):** `Butterfly Wings`, `Aeolus Boots`, `Supreme Deathbringer Fairy`, `Pure Heart`, `Fossil Enchantment`, `Star Veil`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Scaly Truffle` (`-9.0` puan).
- Melee (`80.5` · kolaylık `5.0`): `Twinrangs` + `Expixive Staff`, `Queen Spider Staff`, `Golden Shower` · `Squire Armor`
- Magic (`79.9` · kolaylık `5.0`): `Crystalline Congregation` + `Expixive Staff`, `Queen Spider Staff`, `Golden Shower` · `Apprentice Armor`
- Ranged (`79.4` · kolaylık `4.5`): `Chlorophyte Shotbow` (`Holy Arrows`) + `Expixive Staff`, `Queen Spider Staff`, `Golden Shower` · `Chlorophyte Armor`
- Summoner (`79.1` · kolaylık `4.0`): `Voltaic Chain` + `Expixive Staff`, `Queen Spider Staff`, `Golden Shower` · `Squire Armor`
- **Masochist #1:** Rainbow Rod + Expixive Hibrit (`80.7` · `Warding`): **`Squire Armor`** · `Butterfly Wings`, `Aeolus Boots`, `Supreme Deathbringer Fairy`, `Biotonic`, `Pure Heart`, `Star Veil`, `Fossil Enchantment`
- **Expert #1:** Crystalline Congregation Mage (`86.9` · `Menacing`): **`Forbidden Armor`** · `Butterfly Wings`, `Aeolus Boots`, `Shield of Cthulhu`, `Ankh Shield`, `Fossil Enchantment`, `Star Veil`
- **Classic #1:** Crystalline Congregation Mage (`89.2` · `Menacing`): **`Apprentice Armor`** · `Butterfly Wings`, `Aeolus Boots`, `Monk Enchantment`, `Ankh Shield`, `Fossil Enchantment`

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
- Savunma: vanilla `24` / Eternity `24` · DR: `0%` / `7%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Scourge of the Corruptor Melee *(Melee)* | `87.7` | `85.3` | `81.3` (Menacing · 2539 · 63 sn) | `78.7` (Armored · 2198 · 93 sn) |
| 2 | The Eye of Cthulhu + Deadly Sphere Hibrit *(Karma)* | `86.1` | `83.4` | `80.0` (Menacing · 2409 · 67 sn) | `77.6` (Armored · 2043 · 100 sn) |
| 3 | Stake Launcher Ranger *(Ranged)* | `85.2` | `82.2` | `78.6` (Menacing · 1911 · 84 sn) | `76.1` (Armored · 1643 · 125 sn) |
| 4 | Razorpine Mage *(Magic)* | `85.5` | `82.8` | `78.4` (Menacing · 1979 · 81 sn) | `76.0` (Armored · 1776 · 115 sn) |
| 5 | Morning Star + Deadly Sphere Summoner *(Summoner)* | `84.6` | `81.7` | `77.8` (Armored · 1811 · 89 sn) | `74.8` (Armored · 1885 · 109 sn) |

**Eternity #1: Scourge of the Corruptor Melee** (Melee) · `81.3` puan · `Menacing` · ~2539 DPS · ~63 sn

≈ **Yakın seçenekler:** Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `Scourge of the Corruptor` · **destek:** `Deadly Sphere Staff`, `Staff of the Frost Hydra`
- **Zırh:** `Monk Armor`
- **Aksesuarlar (6):** `Spooky Wings`, `Master Ninja Gear`, `Cross Necklace`, `Supreme Deathbringer Fairy`, `Pure Heart`, `Spectre Enchantment`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Ancient Horn` (`-11.9` puan). Bu bossa yakınken uçan binekten düşersin, yalnız yürüyen binek işe yarar.
- Karma (`80.0` · kolaylık `4.5`): `The Eye of Cthulhu` + `Deadly Sphere Staff`, `Queen Spider Staff` · `Spooky Armor`
- Ranged (`78.6` · kolaylık `4.5`): `Stake Launcher` (`Stakes`) + `Deadly Sphere Staff`, `Staff of the Frost Hydra` · `Hallowed Armor`
- Magic (`78.4` · kolaylık `4.5`): `Razorpine` + `Deadly Sphere Staff`, `Queen Spider Staff` · `Hallowed Armor`
- Summoner (`77.8` · kolaylık `4.0`): `Morning Star` + `Deadly Sphere Staff`, `Queen Spider Staff` · `Spooky Armor`
- **Masochist #1:** Scourge of the Corruptor Melee (`78.7` · `Armored`): **`Monk Armor`** · `Spooky Wings`, `Master Ninja Gear`, `Supreme Deathbringer Fairy`, `Pure Heart`, `Spectre Enchantment`, `Biotonic`, `Star Veil`
- **Expert #1:** Scourge of the Corruptor Melee (`85.3` · `Menacing`): **`Hallowed Armor`** · `Spooky Wings`, `Master Ninja Gear`, `Spectre Enchantment`, `Ankh Shield`, `Meteor Enchantment`, `Turtle Enchantment`
- **Classic #1:** Scourge of the Corruptor Melee (`87.7` · `Menacing`): **`Hallowed Armor`** · `Spooky Wings`, `Master Ninja Gear`, `Spectre Enchantment`, `Ankh Shield`, `Meteor Enchantment`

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
| 1 | Scourge of the Corruptor Melee *(Melee)* | `88.9` | `87.7` | `89.6` (Menacing · 3090 · 24 sn) | `88.5` (Menacing · 3548 · 27 sn) |
| 2 | Influx Waver + Deadly Sphere Hibrit *(Karma)* | `87.9` | `86.8` | `88.8` (Menacing · 3380 · 22 sn) | `87.8` (Menacing · 3888 · 25 sn) |
| 3 | Snowman Cannon Ranger *(Ranged)* | `88.1` | `86.4` | `88.4` (Menacing · 2203 · 34 sn) | `86.8` (Menacing · 2684 · 36 sn) |
| 4 | Bat Scepter Mage *(Magic)* | `87.9` | `86.3` | `87.8` (Menacing · 2169 · 35 sn) | `86.2` (Menacing · 2639 · 36 sn) |
| 5 | Voltaic Chain + Deadly Sphere Summoner *(Summoner)* | `85.3` | `83.7` | `85.7` (Menacing · 1948 · 38 sn) | `84.3` (Menacing · 2007 · 48 sn) |

**Eternity #1: Scourge of the Corruptor Melee** (Melee) · `89.6` puan · `Menacing` · ~3090 DPS · ~24 sn

≈ **Yakın seçenekler:** Karma, Ranged. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `Scourge of the Corruptor` · **destek:** `Deadly Sphere Staff`, `Staff of the Frost Hydra`, `Golden Shower`
- **Zırh:** `Shinobi Infiltrator Armor`
- **Aksesuarlar (6):** `Spooky Wings`, `Master Ninja Gear`, `Supreme Deathbringer Fairy`, `Pure Heart`, `Spectre Enchantment`, `Biotonic`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Witch's Broom` (`-1.1` puan).
- Karma (`88.8` · kolaylık `4.5`): `Influx Waver` + `Deadly Sphere Staff`, `Queen Spider Staff`, `Golden Shower` · `Shinobi Infiltrator Armor`
- Ranged (`88.4` · kolaylık `5.0`): `Snowman Cannon` (`Rocket III`) + `Deadly Sphere Staff`, `Staff of the Frost Hydra`, `Golden Shower` · `Red Riding Armor`
- Magic (`87.8` · kolaylık `5.0`): `Bat Scepter` + `Deadly Sphere Staff`, `Queen Spider Staff`, `Golden Shower` · `Dark Artist Armor`
- Summoner (`85.7` · kolaylık `4.0`): `Voltaic Chain` + `Deadly Sphere Staff`, `Queen Spider Staff`, `Golden Shower` · `Spooky Armor`
- **Masochist #1:** Scourge of the Corruptor Melee (`88.5` · `Menacing`): **`Shinobi Infiltrator Armor`** · `Spooky Wings`, `Master Ninja Gear`, `Supreme Deathbringer Fairy`, `Pure Heart`, `Spectre Enchantment`, `Biotonic`, `Celestial Shell`
- **Expert #1:** Scourge of the Corruptor Melee (`87.7` · `Warding`): **`Shinobi Infiltrator Armor`** · `Spooky Wings`, `Valhalla Knight Enchantment`, `Spectre Enchantment`, `Ankh Shield`, `Celestial Shell`, `Fire Gauntlet` · binek `Witch's Broom`
- **Classic #1:** Scourge of the Corruptor Melee (`88.9` · `Menacing`): **`Shinobi Infiltrator Armor`** · `Spooky Wings`, `Valhalla Knight Enchantment`, `Spectre Enchantment`, `Ankh Shield`, `Celestial Shell` · binek `Cosmic Car Key`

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
- Savunma: vanilla `42` / Eternity `50` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Scourge of the Corruptor Melee *(Melee)* | `88.6` | `88.2` | `82.8` (Menacing · 3066 · 47 sn) | `77.7` (Warding · 1805 · 101 sn) |
| 2 | Influx Waver + Deadly Sphere Hibrit *(Karma)* | `87.4` | `87.0` | `82.1` (Menacing · 3261 · 44 sn) | `77.7` (Warding · 1924 · 95 sn) |
| 3 | Laser Machinegun Mage *(Magic)* | `87.5` | `87.0` | `80.0` (Armored · 2464 · 58 sn) | `72.6` (Armored · 2533 · 72 sn) |
| 4 | Snowman Cannon Ranger *(Ranged)* | `87.4` | `87.1` | `78.7` (Armored · 1883 · 76 sn) | `69.8` (Armored · 1930 · 94 sn) |
| 5 | Morning Star + Deadly Sphere Summoner *(Summoner)* | `85.5` | `84.6` | `73.4` (Armored · 1976 · 72 sn) | `64.4` (Armored · 2011 · 91 sn) |

**Eternity #1: Scourge of the Corruptor Melee** (Melee) · `82.8` puan · `Menacing` · ~3066 DPS · ~47 sn

≈ **Yakın seçenekler:** Karma, Magic. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `Scourge of the Corruptor` · **destek:** `Deadly Sphere Staff`, `Staff of the Frost Hydra`, `Betsy's Wrath`
- **Zırh:** `Shinobi Infiltrator Armor`
- **Aksesuarlar (6):** `Betsy's Wings`, `Master Ninja Gear`, `Supreme Deathbringer Fairy`, `Star Veil`, `Pure Heart`, `Biotonic`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Witch's Broom` (`-3.3` puan).
- Karma (`82.1` · kolaylık `4.5`): `Influx Waver` + `Deadly Sphere Staff`, `Staff of the Frost Hydra`, `Betsy's Wrath` · `Shinobi Infiltrator Armor`
- Magic (`80.0` · kolaylık `4.5`): `Laser Machinegun` + `Deadly Sphere Staff`, `Staff of the Frost Hydra`, `Betsy's Wrath` · `Dark Artist Armor`
- Ranged (`78.7` · kolaylık `5.0`): `Snowman Cannon` (`Rocket III`) + `Deadly Sphere Staff`, `Staff of the Frost Hydra`, `Betsy's Wrath` · `Red Riding Armor`
- Summoner (`73.4` · kolaylık `3.5`): `Morning Star` + `Deadly Sphere Staff`, `Queen Spider Staff`, `Betsy's Wrath` · `Spooky Armor`
- **Masochist #1:** Influx Waver + Deadly Sphere Hibrit (`77.7` · `Warding`): **`Beetle Armor`** · `Betsy's Wings`, `Biotonic`, `Supreme Deathbringer Fairy`, `Star Veil`, `Pure Heart`, `Spectre Enchantment`, `Master Ninja Gear`
- **Expert #1:** Scourge of the Corruptor Melee (`88.2` · `Menacing`): **`Shinobi Infiltrator Armor`** · `Betsy's Wings`, `Valhalla Knight Enchantment`, `Celestial Shell`, `Spectre Enchantment`, `Star Veil`, `Ankh Shield` · binek `Witch's Broom`
- **Classic #1:** Scourge of the Corruptor Melee (`88.6` · `Menacing`): **`Shinobi Infiltrator Armor`** · `Betsy's Wings`, `Master Ninja Gear`, `Ankh Shield`, `Spectre Enchantment`, `Meteor Enchantment`

**Taktik (Eternity):**

- **Yer:** okyanusta çok büyük bir daire çiz; uzakta durmanın cezası yok. [G]
- **Kaçış:** can azalınca sıra hep aynı: bir dash, iki dash, üç hızlı dash. [G]

**Kestikten sonra (Eternity):**

- **Al:** `Mutant Antibodies`. Elindeki silahın sınıfına +%25 hasar verir, hemen tak. `Mutant's Credit Card`'ı da kullan, `Mutant` %30 daha ucuz satar.
- **Al:** Magic isen `Razorblade Typhoon`, Ranged isen `Tsunami` gelene kadar tekrar kes.
- **Sıradaki, Empress of Light:** gece Hallow'da `Prismatic Lacewing` yakala ve öldür. Gündüze sarkarsa çok daha sert vurur.

### #22. Empress of Light *(HM, Late HM)*

- HP: Classic `70,000` · Expert `98,000` · Eternity `127,400` · Masochist `162,435`
- Savunma: vanilla `55` / Eternity `55` · DR: `0%` / `20%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Bubble Gun Mage *(Magic)* | `87.3` | `86.6` | `84.7` (Menacing · 3162 · 40 sn) | `83.4` (Menacing · 3148 · 52 sn) |
| 2 | Flairon Melee *(Melee)* | `88.6` | `87.4` | `84.3` (Menacing · 2239 · 57 sn) | `82.5` (Menacing · 2297 · 71 sn) |
| 3 | Influx Waver + Tempest Hibrit *(Karma)* | `86.9` | `86.1` | `84.1` (Menacing · 2562 · 50 sn) | `82.5` (Warding/Menacing · 2788 · 58 sn) |
| 4 | Tsunami Ranger *(Ranged)* | `87.1` | `85.9` | `83.9` (Menacing · 2599 · 49 sn) | `82.1` (Warding · 2661 · 61 sn) |
| 5 | Morning Star + Deadly Sphere Summoner *(Summoner)* | `84.5` | `83.4` | `80.0` (Warding/Menacing · 1635 · 78 sn) | `77.6` (Warding/Menacing · 1527 · 106 sn) |

**Eternity #1: Bubble Gun Mage** (Magic) · `84.7` puan · `Menacing` · ~3162 DPS · ~40 sn

≈ **Yakın seçenekler:** Melee, Karma, Ranged. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Bubble Gun` · **destek:** `Tempest Staff`, `Staff of the Frost Hydra`, `Betsy's Wrath`
- **Zırh:** `Dark Artist Armor`
- **Aksesuarlar (6):** `Fishron Wings`, `Shinobi Infiltrator Enchantment`, `Star Veil`, `Supreme Deathbringer Fairy`, `Pure Heart`, `Spectre Enchantment`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Witch's Broom` (`-1.3` puan).
- Melee (`84.3` · kolaylık `5.0`): `Flairon` + `Tempest Staff`, `Staff of the Frost Hydra`, `Betsy's Wrath` · `Valhalla Knight Armor`
- Karma (`84.1` · kolaylık `4.5`): `Influx Waver` + `Tempest Staff`, `Staff of the Frost Hydra`, `Betsy's Wrath` · `Valhalla Knight Armor`
- Ranged (`83.9` · kolaylık `4.5`): `Tsunami` (`Holy Arrows`) + `Tempest Staff`, `Staff of the Frost Hydra`, `Betsy's Wrath` · `Red Riding Armor`
- Summoner (`80.0` · kolaylık `4.0`): `Morning Star` + `Deadly Sphere Staff`, `Queen Spider Staff`, `Betsy's Wrath` · `Spooky Armor`
- **Masochist #1:** Bubble Gun Mage (`83.4` · `Menacing`): **`Dark Artist Armor`** · `Betsy's Wings`, `Pure Heart`, `Supreme Deathbringer Fairy`, `Star Veil`, `Spectre Enchantment`, `Biotonic`, `Master Ninja Gear`
- **Expert #1:** Flairon Melee (`87.4` · `Warding/Menacing`): **`Shinobi Infiltrator Armor`** · `Fishron Wings`, `Master Ninja Gear`, `Meteor Enchantment`, `Spectre Enchantment`, `Turtle Enchantment`, `Ankh Shield`
- **Classic #1:** Flairon Melee (`88.6` · `Menacing`): **`Shinobi Infiltrator Armor`** · `Fishron Wings`, `Master Ninja Gear`, `Ankh Shield`, `Spectre Enchantment`, `Meteor Enchantment`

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
- Savunma: vanilla `35` / Eternity `42` · DR: `0%` / `7%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Bubble Gun Mage *(Magic)* | `89.4` | `88.0` | `84.2` (Menacing · 3617 · 31 sn) | `82.0` (Armored · 3130 · 46 sn) |
| 2 | Flairon Melee *(Melee)* | `90.6` | `89.0` | `84.0` (Menacing · 2385 · 47 sn) | `82.6` (Menacing · 2413 · 59 sn) |
| 3 | Stellar Tune + Terraprisma Hibrit *(Karma)* | `90.4` | `88.8` | `83.8` (Menacing · 2523 · 44 sn) | `82.0` (Warding · 2543 · 56 sn) |
| 4 | Tsunami Ranger *(Ranged)* | `89.6` | `88.2` | `83.3` (Menacing · 3165 · 35 sn) | `80.8` (Warding · 3010 · 47 sn) |
| 5 | Kaleidoscope + Terraprisma Summoner *(Summoner)* | `89.0` | `87.2` | `81.2` (Menacing · 2007 · 56 sn) | `79.4` (Warding · 1806 · 79 sn) |

**Eternity #1: Bubble Gun Mage** (Magic) · `84.2` puan · `Menacing` · ~3617 DPS · ~31 sn

≈ **Yakın seçenekler:** Melee, Karma, Ranged. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Bubble Gun` · **destek:** `Terraprisma`, `Staff of the Frost Hydra`
- **Zırh:** `Dark Artist Armor`
- **Aksesuarlar (6):** `Empress Wings`, `Master Ninja Gear`, `Supreme Deathbringer Fairy`, `Pure Heart`, `Fossil Enchantment`, `Star Veil`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Witch's Broom` (`-2.0` puan). Sütun saldırısı değerse binekten düşersin.
- Melee (`84.0` · kolaylık `5.0`): `Flairon` + `Terraprisma`, `Staff of the Frost Hydra` · `Valhalla Knight Armor`
- Karma (`83.8` · kolaylık `4.5`): `Stellar Tune` + `Terraprisma`, `Staff of the Frost Hydra` · `Valhalla Knight Armor`
- Ranged (`83.3` · kolaylık `4.5`): `Tsunami` (`Holy Arrows`) + `Terraprisma`, `Staff of the Frost Hydra` · `Red Riding Armor`
- Summoner (`81.2` · kolaylık `4.0`): `Kaleidoscope` + `Terraprisma`, `Queen Spider Staff` · `Valhalla Knight Armor`
- **Masochist #1:** Flairon Melee (`82.6` · `Menacing`): **`Valhalla Knight Armor`** · `Empress Wings`, `Biotonic`, `Supreme Deathbringer Fairy`, `Pure Heart`, `Fossil Enchantment`, `Star Veil`, `Shinobi Infiltrator Enchantment`
- **Expert #1:** Flairon Melee (`89.0` · `Menacing`): **`Valhalla Knight Armor`** · `Empress Wings`, `Master Ninja Gear`, `Spectre Enchantment`, `Ankh Shield`, `Meteor Enchantment`, `Cobalt Enchantment`
- **Classic #1:** Flairon Melee (`90.6` · `Menacing`): **`Valhalla Knight Armor`** · `Empress Wings`, `Master Ninja Gear`, `Spectre Enchantment`, `Ankh Shield`, `Meteor Enchantment`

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
| 1 | 4 Sınıf Rotasyonu *(Karma)* | `91.4` | `89.0` | `82.6` (Armored · 6148 · 76 sn) | `80.2` (Armored · 5469 · 109 sn) |
| 2 | Phantasm Ranger *(Ranged)* | `90.0` | `87.2` | `80.7` (Armored · 8164 · 57 sn) | `72.1` (Armored · 6134 · 97 sn) |
| 3 | Flairon Melee *(Melee)* | `90.2` | `86.8` | `80.6` (Armored · 4255 · 110 sn) | `78.2` (Armored · 4145 · 144 sn) |
| 4 | Nebula Arcanum Mage *(Magic)* | `91.6` | `88.6` | `80.1` (Armored · 4840 · 97 sn) | `69.9` (Armored · 7490 · 80 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `89.3` | `86.6` | `74.5` (Armored · 2336 · 200 sn) | `70.2` (Armored · 2066 · 289 sn) |

**Eternity #1: 4 Sınıf Rotasyonu** (Karma) · `82.6` puan · `Armored` · ~6148 DPS · ~76 sn

≈ **Yakın seçenekler:** Ranged, Melee. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `3.0/5` · orta menzil · biraz yaklaşman gerekir, 4 silah arasında geçiş
- **En rahat:** Flairon Melee (Melee) · kolaylık `5.0/5` · `80.6` puan
- **Silah:** `Flairon` + `Phantasm` (`Holy Arrows`) + `Nebula Arcanum` + `Kaleidoscope` · **destek:** `Stardust Dragon Staff`, `Queen Spider Staff`, `Betsy's Wrath`
- **Zırh:** `Valhalla Knight Armor`
- **Aksesuarlar (7):** `Empress Wings`, `Master Ninja Gear`, `Pure Heart`, `Star Veil`, `Mutant Antibodies`, `Celestial Shell`, `Fossil Enchantment`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Shrimpy Truffle` (`-0.1` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Ranged (`80.7` · kolaylık `4.0`): `Phantasm` (`Holy Arrows`) + `Stardust Dragon Staff`, `Staff of the Frost Hydra`, `Betsy's Wrath` · `Gaia Offense Armor`
- Melee (`80.6` · kolaylık `5.0`): `Flairon` + `Stardust Dragon Staff`, `Staff of the Frost Hydra`, `Betsy's Wrath` · `Valhalla Knight Armor`
- Magic (`80.1` · kolaylık `4.5`): `Nebula Arcanum` + `Stardust Dragon Staff`, `Staff of the Frost Hydra`, `Betsy's Wrath` · `Gaia Armor`
- Summoner (`74.5` · kolaylık `4.0`): `Kaleidoscope` + `Stardust Dragon Staff`, `Queen Spider Staff`, `Betsy's Wrath` · `Valhalla Knight Armor`
- **Masochist #1:** 4 Sınıf Rotasyonu (`80.2` · `Armored`): **`Valhalla Knight Armor`** · `Empress Wings`, `Pure Heart`, `Supreme Deathbringer Fairy`, `Star Veil`, `Celestial Shell`, `Precision Seal`, `Master Ninja Gear`, `Hallowed Enchantment` · **En rahat:** Flairon Melee
- **Expert #1:** 4 Sınıf Rotasyonu (`89.0` · `Warding`): **`Spooky Armor`** · `Empress Wings`, `Master Ninja Gear`, `Meteor Enchantment`, `Ankh Shield`, `Spectre Enchantment`, `Cross Necklace` · **En rahat:** Nebula Arcanum Mage
- **Classic #1:** Nebula Arcanum Mage (`91.6` · `Warding`): **`Gaia Offense Armor`** · `Empress Wings`, `Master Ninja Gear`, `Ankh Shield`, `Meteor Enchantment`, `Spectre Enchantment`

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
| 1 | Terrarian Melee *(Melee)* | `93.5` | `91.7` | `92.6` (Menacing · 17794 · 22 sn) | `91.3` (Menacing · 20033 · 30 sn) |
| 2 | Zenith + Stardust Dragon Hibrit *(Karma)* | `94.3` | `92.0` | `91.9` (Menacing · 12568 · 32 sn) | `89.7` (Menacing · 13474 · 44 sn) |
| 3 | Celebration Mk2 Ranger *(Ranged)* | `92.1` | `90.1` | `91.3` (Menacing · 15810 · 25 sn) | `89.1` (Menacing · 15792 · 38 sn) |
| 4 | Twilight Compendium Mage *(Magic)* | `92.7` | `90.4` | `91.3` (Menacing · 14078 · 28 sn) | `88.8` (Menacing · 13140 · 46 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `91.4` | `89.4` | `89.6` (Armored · 12269 · 33 sn) | `87.8` (Armored · 13629 · 44 sn) |

**Eternity #1: Terrarian Melee** (Melee) · `92.6` puan · `Menacing` · ~17794 DPS · ~22 sn

≈ **Yakın seçenekler:** Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `Terrarian` · **destek:** `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Solar Flare Armor`
- **Aksesuarlar (7):** `Force of Life`, `Fused Lens`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Shrimpy Truffle` (`-0.3` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Karma (`91.9` · kolaylık `4.5`): `Zenith` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Offense Armor`
- Ranged (`91.3` · kolaylık `4.5`): `Celebration Mk2` (`Rocket III`) + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Offense Armor`
- Magic (`91.3` · kolaylık `5.0`): `Twilight Compendium` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Offense Armor`
- Summoner (`89.6` · kolaylık `4.0`): `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** Terrarian Melee (`91.3` · `Menacing`): **`Solar Flare Armor`** · `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`, `Fused Lens`, `Force of Life`
- **Expert #1:** Zenith + Stardust Dragon Hibrit (`92.0` · `Menacing`): **`Shinobi Infiltrator Armor`** · `Force of Life`, `Force of Earth`, `Colossus Soul`, `Conjurist's Soul`, `Force of Spirit`, `Force of Will` · binek `Witch's Broom`
- **Classic #1:** Zenith + Stardust Dragon Hibrit (`94.3` · `Warding`): **`Solar Flare Armor`** · `Force of Will`, `Ankh Shield`, `Force of Spirit`, `Force of Nature`, `Force of Earth` · binek `Cosmic Car Key`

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
| 1 | Terrarian Melee *(Melee)* | `92.6` | `92.9` | `93.6` (Menacing · 15527 · 15 sn) | `92.3` (Menacing · 16654 · 21 sn) |
| 2 | Zenith + Big Brain Buster Hibrit *(Karma)* | `93.4` | `93.5` | `92.9` (Menacing · 10198 · 23 sn) | `91.2` (Menacing · 10515 · 33 sn) |
| 3 | Twilight Compendium Mage *(Magic)* | `91.6` | `91.3` | `92.2` (Armored · 10831 · 21 sn) | `90.1` (Armored · 10747 · 32 sn) |
| 4 | Celebration Mk2 Ranger *(Ranged)* | `91.1` | `90.9` | `91.7` (Menacing · 11701 · 20 sn) | `90.1` (Armored · 12031 · 29 sn) |
| 5 | Destroyer Gun + Big Brain Buster Summoner *(Summoner)* | `90.6` | `89.5` | `89.9` (Armored · 6849 · 34 sn) | `88.1` (Armored · 7799 · 44 sn) |

**Eternity #1: Terrarian Melee** (Melee) · `93.6` puan · `Menacing` · ~15527 DPS · ~15 sn

≈ **Yakın seçenekler:** Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `Terrarian` · **destek:** `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Solar Flare Armor`
- **Aksesuarlar (7):** `Force of Life`, `Mark of the Master`, `Colossus Soul`, `Fused Lens`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Shrimpy Truffle` (`-0.3` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Karma (`92.9` · kolaylık `4.5`): `Zenith` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Shinobi Infiltrator Armor`
- Magic (`92.2` · kolaylık `5.0`): `Twilight Compendium` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Offense Armor`
- Ranged (`91.7` · kolaylık `4.5`): `Celebration Mk2` (`Rocket III`) + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Red Riding Armor`
- Summoner (`89.9` · kolaylık `4.0`): `Destroyer Gun` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** Terrarian Melee (`92.3` · `Menacing`): **`Solar Flare Armor`** · `Force of Life`, `Colossus Soul`, `Mark of the Master`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`, `Fused Lens`, `Force of Earth`
- **Expert #1:** Zenith + Big Brain Buster Hibrit (`93.5` · `Menacing`): **`Solar Flare Armor`** · `Force of Life`, `Force of Earth`, `Colossus Soul`, `Force of Will`, `Force of Spirit`, `Solar Enchantment` · binek `Witch's Broom`
- **Classic #1:** Zenith + Big Brain Buster Hibrit (`93.4` · `Menacing`): **`Solar Flare Armor`** · `Force of Earth`, `Ankh Shield`, `Force of Spirit`, `Solar Enchantment`, `Force of Will` · binek `Cosmic Car Key`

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
| 1 | Terrarian Melee *(Melee)* | `89.9` | `88.6` | `90.0` (Menacing · 16816 · 38 sn) | `88.1` (Menacing · 18989 · 51 sn) |
| 2 | Celebration Mk2 Ranger *(Ranged)* | `88.2` | `86.6` | `87.9` (Armored · 12424 · 52 sn) | `85.3` (Armored · 13335 · 72 sn) |
| 3 | Zenith + Big Brain Buster Hibrit *(Karma)* | `90.2` | `88.3` | `87.8` (Menacing · 10609 · 60 sn) | `85.0` (Menacing · 10780 · 89 sn) |
| 4 | Twilight Compendium Mage *(Magic)* | `88.4` | `86.6` | `87.1` (Menacing · 10976 · 58 sn) | `84.3` (Armored · 10899 · 88 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `87.9` | `85.3` | `85.9` (Menacing · 11418 · 56 sn) | `83.1` (Armored · 10998 · 87 sn) |

**Eternity #1: Terrarian Melee** (Melee) · `90.0` puan · `Menacing` · ~16816 DPS · ~38 sn

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `Terrarian` · **destek:** `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Solar Flare Armor`
- **Aksesuarlar (7):** `Force of Life`, `Fused Lens`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Shrimpy Truffle` (`-0.3` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Ranged (`87.9` · kolaylık `4.5`): `Celebration Mk2` (`Rocket III`) + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Offense Armor`
- Karma (`87.8` · kolaylık `4.5`): `Zenith` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Shinobi Infiltrator Armor`
- Magic (`87.1` · kolaylık `5.0`): `Twilight Compendium` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Dark Artist Armor`
- Summoner (`85.9` · kolaylık `4.0`): `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** Terrarian Melee (`88.1` · `Menacing`): **`Solar Flare Armor`** · `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`, `Fused Lens`, `Force of Life`
- **Expert #1:** Terrarian Melee (`88.6` · `Menacing`): **`Solar Flare Armor`** · `Force of Will`, `Berserker's Soul`, `Colossus Soul`, `Force of Life`, `Force of Spirit`, `Force of Earth` · binek `Witch's Broom`
- **Classic #1:** Zenith + Big Brain Buster Hibrit (`90.2` · `Menacing`): **`Shinobi Infiltrator Armor`** · `Force of Will`, `Force of Nature`, `Force of Spirit`, `Force of Earth`, `Ankh Shield` · binek `Cosmic Car Key`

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
| 1 | Terrarian Melee *(Melee)* | `90.2` | `88.6` | `90.1` (Menacing · 17763 · 45 sn) | `88.3` (Menacing · 18497 · 65 sn) |
| 2 | Celebration Mk2 Ranger *(Ranged)* | `88.5` | `86.7` | `88.3` (Menacing · 13570 · 59 sn) | `85.8` (Menacing · 14714 · 82 sn) |
| 3 | Zenith + Big Brain Buster Hibrit *(Karma)* | `90.5` | `88.0` | `88.1` (Menacing · 10744 · 74 sn) | `85.4` (Menacing · 11897 · 101 sn) |
| 4 | Twilight Compendium Mage *(Magic)* | `88.8` | `86.7` | `87.9` (Menacing · 11771 · 68 sn) | `84.9` (Menacing · 12040 · 100 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `88.0` | `86.4` | `85.5` (Menacing · 10868 · 74 sn) | `82.9` (Menacing · 11004 · 109 sn) |

**Eternity #1: Terrarian Melee** (Melee) · `90.1` puan · `Menacing` · ~17763 DPS · ~45 sn

- **Kolaylık:** `4.5/5` · uzaktan vurur · bu boss uzakta duranı zorlar
- **Silah:** `Terrarian` · **destek:** `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Gaia Offense Armor`
- **Aksesuarlar (7):** `Force of Life`, `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Shrimpy Truffle` (`-0.3` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Ranged (`88.3` · kolaylık `4.0`): `Celebration Mk2` (`Rocket III`) + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Offense Armor`
- Karma (`88.1` · kolaylık `4.5`): `Zenith` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Offense Armor`
- Magic (`87.9` · kolaylık `4.5`): `Twilight Compendium` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Offense Armor`
- Summoner (`85.5` · kolaylık `4.0`): `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** Terrarian Melee (`88.3` · `Menacing`): **`Solar Flare Armor`** · `Fused Lens`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`, `Mark of the Master`, `Force of Life`
- **Expert #1:** Terrarian Melee (`88.6` · `Menacing`): **`Solar Flare Armor`** · `Force of Earth`, `Force of Life`, `Colossus Soul`, `Berserker's Soul`, `Force of Spirit`, `Force of Will` · binek `Witch's Broom`
- **Classic #1:** Zenith + Big Brain Buster Hibrit (`90.5` · `Menacing`): **`Shinobi Infiltrator Armor`** · `Force of Will`, `Ankh Shield`, `Force of Spirit`, `Berserker's Soul`, `Force of Nature` · binek `Cosmic Car Key`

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
| 1 | Terrarian Melee *(Melee)* | `91.4` | `91.4` | `92.0` (Menacing · 17050 · 25 sn) | `90.5` (Menacing · 18251 · 34 sn) |
| 2 | Zenith + Stardust Dragon Hibrit *(Karma)* | `91.9` | `91.7` | `91.4` (Armored · 12218 · 34 sn) | `88.7` (Menacing · 12090 · 52 sn) |
| 3 | Twilight Compendium Mage *(Magic)* | `90.3` | `89.5` | `90.4` (Armored · 11211 · 38 sn) | `88.2` (Armored · 12395 · 51 sn) |
| 4 | Celebration Mk2 Ranger *(Ranged)* | `89.8` | `89.4` | `90.2` (Menacing · 13986 · 30 sn) | `88.4` (Armored · 14025 · 45 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `89.2` | `88.7` | `89.5` (Armored · 13911 · 30 sn) | `87.6` (Armored · 14072 · 45 sn) |

**Eternity #1: Terrarian Melee** (Melee) · `92.0` puan · `Menacing` · ~17050 DPS · ~25 sn

≈ **Yakın seçenekler:** Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `Terrarian` · **destek:** `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Solar Flare Armor`
- **Aksesuarlar (7):** `Force of Life`, `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Shrimpy Truffle` (`-0.3` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Karma (`91.4` · kolaylık `4.5`): `Zenith` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- Magic (`90.4` · kolaylık `5.0`): `Twilight Compendium` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Offense Armor`
- Ranged (`90.2` · kolaylık `4.5`): `Celebration Mk2` (`Rocket III`) + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Red Riding Armor`
- Summoner (`89.5` · kolaylık `4.0`): `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** Terrarian Melee (`90.5` · `Menacing`): **`Solar Flare Armor`** · `Mark of the Master`, `Colossus Soul`, `Force of Earth`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`, `Sparkling Adoration`, `Force of Life`
- **Expert #1:** Zenith + Stardust Dragon Hibrit (`91.7` · `Menacing`): **`Solar Flare Armor`** · `Force of Life`, `Force of Earth`, `Colossus Soul`, `Solar Enchantment`, `Force of Spirit`, `Force of Will` · binek `Witch's Broom`
- **Classic #1:** Zenith + Stardust Dragon Hibrit (`91.9` · `Menacing`): **`Valhalla Knight Armor`** · `Force of Will`, `Ankh Shield`, `Force of Spirit`, `Conjurist's Soul`, `Star Veil` · binek `Cosmic Car Key`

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
| 1 | Terrarian Melee *(Melee)* | `91.4` | `91.0` | `92.0` (Menacing · 17286 · 24 sn) | `90.5` (Menacing · 19480 · 32 sn) |
| 2 | Zenith + Stardust Dragon Hibrit *(Karma)* | `92.2` | `91.3` | `90.9` (Menacing · 11205 · 38 sn) | `88.6` (Menacing · 11282 · 56 sn) |
| 3 | Celebration Mk2 Ranger *(Ranged)* | `90.0` | `89.4` | `90.5` (Armored · 13518 · 31 sn) | `88.4` (Armored · 13874 · 45 sn) |
| 4 | Twilight Compendium Mage *(Magic)* | `90.2` | `89.2` | `89.8` (Menacing · 11250 · 37 sn) | `87.5` (Armored · 11669 · 54 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `89.3` | `88.6` | `88.7` (Armored · 11585 · 36 sn) | `86.8` (Armored · 12381 · 51 sn) |

**Eternity #1: Terrarian Melee** (Melee) · `92.0` puan · `Menacing` · ~17286 DPS · ~24 sn

≈ **Yakın seçenekler:** Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `Terrarian` · **destek:** `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Solar Flare Armor`
- **Aksesuarlar (7):** `Force of Life`, `Fused Lens`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Witch's Broom` (`-1.3` puan).
- Karma (`90.9` · kolaylık `4.5`): `Zenith` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Shinobi Infiltrator Armor`
- Ranged (`90.5` · kolaylık `4.5`): `Celebration Mk2` (`Rocket III`) + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Offense Armor`
- Magic (`89.8` · kolaylık `5.0`): `Twilight Compendium` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Dark Artist Armor`
- Summoner (`88.7` · kolaylık `4.0`): `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** Terrarian Melee (`90.5` · `Menacing`): **`Solar Flare Armor`** · `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`, `Fused Lens`, `Force of Life`
- **Expert #1:** Zenith + Stardust Dragon Hibrit (`91.3` · `Menacing`): **`Valhalla Knight Armor`** · `Force of Will`, `Conjurist's Soul`, `Colossus Soul`, `Force of Life`, `Force of Spirit`, `Force of Earth` · binek `Witch's Broom`
- **Classic #1:** Zenith + Stardust Dragon Hibrit (`92.2` · `Menacing`): **`Valhalla Knight Armor`** · `Force of Will`, `Ankh Shield`, `Force of Spirit`, `Force of Nature`, `Star Veil` · binek `Cosmic Car Key`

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
| 1 | Terrarian Melee *(Melee)* | `90.9` | `90.2` | `91.2` (Menacing · 17977 · 33 sn) | `89.6` (Menacing · 20218 · 44 sn) |
| 2 | Zenith + Stardust Dragon Hibrit *(Karma)* | `91.6` | `90.3` | `90.1` (Menacing · 12550 · 48 sn) | `87.1` (Menacing · 12796 · 70 sn) |
| 3 | Celebration Mk2 Ranger *(Ranged)* | `89.5` | `88.6` | `89.7` (Armored · 14306 · 42 sn) | `87.5` (Armored · 16116 · 56 sn) |
| 4 | Last Prism Mage *(Magic)* | `89.6` | `88.8` | `89.4` (Armored · 14233 · 42 sn) | `86.8` (Armored · 14597 · 62 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `88.9` | `87.9` | `88.2` (Armored · 12953 · 46 sn) | `86.1` (Armored · 13763 · 65 sn) |

**Eternity #1: Terrarian Melee** (Melee) · `91.2` puan · `Menacing` · ~17977 DPS · ~33 sn

≈ **Yakın seçenekler:** Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `Terrarian` · **destek:** `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Solar Flare Armor`
- **Aksesuarlar (7):** `Force of Life`, `Fused Lens`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Shrimpy Truffle` (`-0.3` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Karma (`90.1` · kolaylık `4.5`): `Zenith` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- Ranged (`89.7` · kolaylık `4.5`): `Celebration Mk2` (`Rocket III`) + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Offense Armor`
- Magic (`89.4` · kolaylık `4.5`): `Last Prism` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Offense Armor`
- Summoner (`88.2` · kolaylık `4.0`): `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** Terrarian Melee (`89.6` · `Menacing`): **`Solar Flare Armor`** · `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`, `Fused Lens`, `Force of Life`
- **Expert #1:** Zenith + Stardust Dragon Hibrit (`90.3` · `Menacing`): **`Valhalla Knight Armor`** · `Force of Will`, `Conjurist's Soul`, `Colossus Soul`, `Force of Life`, `Force of Spirit`, `Force of Earth` · binek `Witch's Broom`
- **Classic #1:** Zenith + Stardust Dragon Hibrit (`91.6` · `Menacing`): **`Valhalla Knight Armor`** · `Force of Will`, `Ankh Shield`, `Force of Spirit`, `Conjurist's Soul`, `Cross Necklace` · binek `Cosmic Car Key`

**Taktik (Eternity):**

- **Yer:** elleri seni yakalar, kısa mesafede durma. [K]
- **Sıra:** gövdeye vur, eller yarım hasar alır. [K]

**Kestikten sonra (Eternity):**

- **Al:** `Hallowed Enchantment`, `Forbidden Enchantment`, `Spectre Enchantment` gibi parçalar.
- **Yap:** `Force of Spirit`. Ölünce 200 canla diriltir; zor bosslarda çıkarma.
- **Sıradaki:** okyanusta Champion of Will, sekizin en zoru.

### #32. Champion of Will *(Post-ML, Champion #8)*

- HP: Classic `210,000` · Expert `420,000` · Eternity `420,000` · Masochist `630,000`
- Savunma: vanilla `80` / Eternity `80` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Terrarian Melee *(Melee)* | `91.4` | `91.1` | `92.1` (Menacing · 16637 · 25 sn) | `90.6` (Menacing · 18790 · 34 sn) |
| 2 | Zenith + Big Brain Buster Hibrit *(Karma)* | `91.9` | `91.2` | `90.9` (Menacing · 10198 · 41 sn) | `88.7` (Menacing · 10515 · 60 sn) |
| 3 | Celebration Mk2 Ranger *(Ranged)* | `89.7` | `89.0` | `90.5` (Menacing · 13957 · 30 sn) | `88.5` (Armored · 14018 · 45 sn) |
| 4 | Twilight Compendium Mage *(Magic)* | `90.2` | `89.4` | `90.3` (Menacing · 11037 · 38 sn) | `87.9` (Armored · 11254 · 56 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `89.2` | `88.4` | `88.6` (Menacing · 11407 · 37 sn) | `86.5` (Armored · 11577 · 54 sn) |

**Eternity #1: Terrarian Melee** (Melee) · `92.1` puan · `Menacing` · ~16637 DPS · ~25 sn

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `Terrarian` · **destek:** `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Solar Flare Armor`
- **Aksesuarlar (7):** `Force of Life`, `Fused Lens`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Witch's Broom` (`-1.3` puan).
- Karma (`90.9` · kolaylık `4.5`): `Zenith` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Shinobi Infiltrator Armor`
- Ranged (`90.5` · kolaylık `4.5`): `Celebration Mk2` (`Rocket III`) + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Offense Armor`
- Magic (`90.3` · kolaylık `5.0`): `Twilight Compendium` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Offense Armor`
- Summoner (`88.6` · kolaylık `4.0`): `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** Terrarian Melee (`90.6` · `Menacing`): **`Solar Flare Armor`** · `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`, `Fused Lens`, `Force of Life`
- **Expert #1:** Zenith + Big Brain Buster Hibrit (`91.2` · `Menacing`): **`Solar Flare Armor`** · `Force of Will`, `Force of Life`, `Colossus Soul`, `Berserker's Soul`, `Force of Spirit`, `Force of Earth` · binek `Witch's Broom`
- **Classic #1:** Zenith + Big Brain Buster Hibrit (`91.9` · `Menacing`): **`Valhalla Knight Armor`** · `Force of Will`, `Ankh Shield`, `Force of Spirit`, `Force of Nature`, `Cross Necklace` · binek `Cosmic Car Key`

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
| 1 | Terrarian Melee *(Melee)* | `88.6` | `87.1` | `88.1` (Menacing · 15183 · 66 sn) | `85.9` (Menacing · 17130 · 88 sn) |
| 2 | Celebration Mk2 Ranger *(Ranged)* | `87.1` | `85.1` | `86.2` (Menacing · 12795 · 78 sn) | `82.5` (Menacing · 13006 · 115 sn) |
| 3 | Zenith + Big Brain Buster Hibrit *(Karma)* | `89.1` | `86.6` | `85.4` (Menacing · 9849 · 102 sn) | `82.4` (Menacing · 11245 · 133 sn) |
| 4 | Twilight Compendium Mage *(Magic)* | `87.3` | `85.0` | `85.2` (Menacing · 10365 · 96 sn) | `81.7` (Menacing · 10907 · 138 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `87.2` | `84.3` | `84.1` (Menacing · 10882 · 92 sn) | `81.1` (Armored · 11032 · 136 sn) |

**Eternity #1: Terrarian Melee** (Melee) · `88.1` puan · `Menacing` · ~15183 DPS · ~66 sn

≈ **Yakın seçenekler:** Ranged. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `Terrarian` · **destek:** `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Solar Flare Armor`
- **Aksesuarlar (7):** `Force of Life`, `Fused Lens`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Shrimpy Truffle` (`-0.1` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Ranged (`86.2` · kolaylık `4.5`): `Celebration Mk2` (`Rocket III`) + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Offense Armor`
- Karma (`85.4` · kolaylık `4.5`): `Zenith` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Shinobi Infiltrator Armor`
- Magic (`85.2` · kolaylık `5.0`): `Twilight Compendium` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Offense Armor`
- Summoner (`84.1` · kolaylık `4.0`): `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** Terrarian Melee (`85.9` · `Menacing`): **`Solar Flare Armor`** · `Fused Lens`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Berserker's Soul`, `Force of Spirit`, `Mark of the Master`, `Force of Life`
- **Expert #1:** Terrarian Melee (`87.1` · `Menacing`): **`Solar Flare Armor`** · `Force of Will`, `Berserker's Soul`, `Colossus Soul`, `Force of Life`, `Force of Spirit`, `Force of Earth` · binek `Witch's Broom`
- **Classic #1:** Zenith + Big Brain Buster Hibrit (`89.1` · `Menacing`): **`Shinobi Infiltrator Armor`** · `Force of Will`, `Force of Nature`, `Force of Spirit`, `Force of Earth`, `Ankh Shield` · binek `Cosmic Car Key`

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
| 1 | 4 Sınıf Rotasyonu *(Karma)* | `85.5` | `85.0` | `85.2` (Armored · 21749 · 101 sn) | `82.1` (Armored · 23004 · 144 sn) |
| 2 | Terrarian Melee *(Melee)* | `84.9` | `82.3` | `83.3` (Armored · 17659 · 125 sn) | `80.1` (Menacing · 17530 · 188 sn) |
| 3 | Celebration Mk2 Ranger *(Ranged)* | `82.2` | `81.3` | `82.6` (Menacing · 16682 · 132 sn) | `78.5` (Menacing · 16609 · 199 sn) |
| 4 | Twilight Compendium Mage *(Magic)* | `81.1` | `80.3` | `81.1` (Armored · 12628 · 174 sn) | `77.3` (Armored · 13058 · 253 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `79.0` | `79.0` | `79.3` (Menacing · 11407 · 193 sn) | `75.3` (Armored · 10988 · 300 sn) |

**Eternity #1: 4 Sınıf Rotasyonu** (Karma) · `85.2` puan · `Armored` · ~21749 DPS · ~101 sn

≈ **Yakın seçenekler:** Melee. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `2.0/5` · orta menzil · biraz yaklaşman gerekir, 4 silah arasında geçiş, zırhın yeteneğini yönetmen gerekir
- **En rahat:** Terrarian Melee (Melee) · kolaylık `4.0/5` · `83.3` puan
- **Silah:** `Terrarian` + `Celebration Mk2` (`Rocket III`) + `Twilight Compendium` + `Kaleidoscope` · **destek:** `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Eridanus Armor`
- **Aksesuarlar (7):** `Force of Will`, `Mark of the Master`, `Colossus Soul`, `Berserker's Soul`, `Pure Heart`, `Sparkling Adoration`, `Force of Spirit`
- **Binek:** bin, yayadan iyi: `Shrimpy Truffle` (`+0.5` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Melee (`83.3` · kolaylık `4.0`): `Terrarian` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Eridanus Armor`
- Ranged (`82.6` · kolaylık `3.5`): `Celebration Mk2` (`Rocket III`) + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Eridanus Armor`
- Magic (`81.1` · kolaylık `4.0`): `Twilight Compendium` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Eridanus Armor`
- Summoner (`79.3` · kolaylık `3.5`): `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** 4 Sınıf Rotasyonu (`82.1` · `Armored`): **`Eridanus Armor`** · `Mark of the Master`, `Cross Necklace`, `Colossus Soul`, `Berserker's Soul`, `Force of Will`, `Force of Spirit`, `Sparkling Adoration`, `Force of Life` · binek `Shrimpy Truffle` · **En rahat:** Terrarian Melee
- **Expert #1:** 4 Sınıf Rotasyonu (`85.0` · `Menacing`): **`Eridanus Armor`** · `Force of Life`, `Master Ninja Gear`, `Colossus Soul`, `Force of Earth`, `Force of Spirit`, `Force of Cosmos` · **En rahat:** Terrarian Melee
- **Classic #1:** 4 Sınıf Rotasyonu (`85.5` · `Menacing`): **`Eridanus Armor`** · `Force of Will`, `Devilshield`, `Force of Earth`, `Force of Spirit`, `Star Veil` · binek `Cosmic Car Key` · **En rahat:** Terrarian Melee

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

- HP: Classic `5,000,000` · Expert `7,500,000` · Eternity `10,000,000` · Masochist `15,000,000`
- Savunma: vanilla `200` / Eternity `200` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | 4 Sınıf Rotasyonu *(Karma)* | `55.6` | `80.8` | `79.1` (Armored · 43996 · 227 sn) | `66.4` (Armored · 31219 · 480 sn) |
| 2 | The Landslide Mage *(Magic)* | `53.7` | `79.3` | `77.5` (Armored · 36985 · 270 sn) | `69.7` (Armored · 35190 · 426 sn) |
| 3 | Gemini Glaives Melee *(Melee)* | `51.3` | `75.0` | `74.5` (Armored · 28770 · 348 sn) | `63.8` (Armored · 24007 · 625 sn) |
| 4 | Nuke Fishron Ranger *(Ranged)* | `49.8` | `74.7` | `72.2` (Armored · 25157 · 398 sn) | `61.9` (Armored · 23466 · 639 sn) |
| 5 | The Destroyer Whip + Omniscience Summoner *(Summoner)* | `50.4` | `75.9` | `71.4` (Armored · 24262 · 412 sn) | `61.4` (Armored · 22527 · 666 sn) |

**Eternity #1: 4 Sınıf Rotasyonu** (Karma) · `79.1` puan · `Armored` · ~43996 DPS · ~227 sn

≈ **Yakın seçenekler:** Magic. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `2.5/5` · orta menzil · biraz yaklaşman gerekir, 4 silah arasında geçiş, zırhın yeteneğini yönetmen gerekir
- **En rahat:** The Landslide Mage (Magic) · kolaylık `4.0/5` · `77.5` puan
- **Silah:** `Gemini Glaives` + `Nuke Fishron` (`Rocket III`) + `The Landslide` + `The Destroyer Whip` · **destek:** `Omniscience Staff`, `Lunar Portal Staff`
- **Zırh:** `Eridanus Armor`
- **Aksesuarlar (7):** `Soul of Dimensions`, `Force of Life`, `Soul of the Master`, `Force of Earth`, `Force of Spirit`, `Burning Desire`, `Soul of the Universe`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Shrimpy Truffle` (`-8.7` puan). Sütun saldırısı değerse binekten düşersin. `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Magic (`77.5` · kolaylık `4.0`): `The Landslide` + `Omniscience Staff`, `Lunar Portal Staff` · `Eridanus Armor`
- Melee (`74.5` · kolaylık `4.0`): `Gemini Glaives` + `Omniscience Staff`, `Lunar Portal Staff` · `Eridanus Armor`
- Ranged (`72.2` · kolaylık `3.5`): `Nuke Fishron` (`Rocket III`) + `Omniscience Staff`, `Lunar Portal Staff` · `Eridanus Armor`
- Summoner (`71.4` · kolaylık `3.5`): `The Destroyer Whip` + `Omniscience Staff`, `Lunar Portal Staff` · `Styx Armor`
- **Masochist #1:** The Landslide Mage (`69.7` · `Armored`): **`Styx Armor`** · `Soul of Dimensions`, `Force of Life`, `Soul of the Master`, `Force of Earth`, `Anabasis Cell`, `Nebula Enchantment`, `Celestial Shell`, `Soul of the Universe`
- **Expert #1:** 4 Sınıf Rotasyonu (`80.8` · `Menacing`): **`Eridanus Armor`** · `Soul of the Universe`, `Soul of Dimensions`, `Soul of Terraria`, `Apprentice's Scarf`, `Celestial Shell`, `Cosmic Core` · binek `Witch's Broom` · **En rahat:** The Landslide Mage
- **Classic #1:** 4 Sınıf Rotasyonu (`55.6` · `Menacing`): **`Eridanus Armor`** · `Soul of the Universe`, `Force of Will`, `Force of Spirit`, `Cross Necklace`, `Ankh Shield` · binek `Cosmic Car Key` · **En rahat:** The Landslide Mage

**Taktik (Eternity):**

- **Yer:** gövdesine değmek hasar vermez, mermilerden kaç. 2000 piksellik halkanın dışı çok ağır can kaybettirir. [K]
- **Dikkat:** silah değiştirmek yerine hareketine bak; tek silahla oynamak burada büyük rahatlık.

**Kestikten sonra (Eternity):**

- **Al:** `Eternal Energy`. İki son tarif de 30'ar tane ister.
- **Yap:** `Soul of Eternity`: `Soul of the Universe` + `Soul of Dimensions` + `Soul of Terraria` + `Soul of the Master` + 30 `Eternal Energy`, `Crucible of the Cosmos`'ta.
- **Yap:** istersen `Styx Gazer`: 30 `Eternal Energy` + 30 `Abominable Energy` + 30 `Deviating Energy` + `Broken Hilt` + `Anabasis Cell`.
- **Sonra:** oyun bitti. Eternity'de bitirdiysen sıradaki hedef Masochist.
<!-- /MOTOR -->
