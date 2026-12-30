# Fargo's Souls Mod 2.0 (*Returnal*) — v7 Puanlama Sistemi ve Her Boss İçin En Yüksek Puanlı OP Build'ler

> **Kapsam:** Saf **Terraria 1.4.4+ & Fargo's Souls Mod 2.0 (*Returnal*) + Fargo's Mutant Mod** (Calamity YOK).
> **Üretim:** Tablolar [score_builds.py](./data/score_builds.py) v7 çıktısıdır (35 boss × 5 sınıf × 4 zorluk = 700 hesap) ve `python data/export_docs.py` ile yazılır.
> **Değişiklikler ve kaynaklar:** [v4-degisiklikler.md](./data/v4-degisiklikler.md)
>
> **Puan nasıl okunur:** Hasar, hız, savunma ve can oyunun ve modun kodundan gelir. Vanilla silahların çoğunda bir kullanımın **kaç kez isabet ettiği** oyunun kendi koduyla ölçüldü. Fargo silahlarının isabeti, delme/güdüm katkısı ve silah menzilinin dövüşe etkisi **TAHMİN**dir. Bir eşyanın ne kadar zor düştüğü puana girmez. Puan karşılaştırma içindir, ölçüm değildir. **`≈`** işareti, bu isabet tahmini %25 şaşsa başka bir sınıfın öne geçebileceğini söyler: o bosslarda kolaylık notu yüksek olanı seç.

---

## 1. v7 Gerçek-Stat Fizik Motoru ve Metodoloji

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
- **5'li Otomatik Reforge Seçimi (`Warding`, `Armored`, `Menacing`, `Lucky`, `Violent`):** 2.0 Eternity/Masochist kurallarına göre (Pre-HM `Warding +2 Def`, HM `Warding +3 Def`, Post-ML `Warding +4 Def`, **`Armored +3% DR`**, `Violent +2%` evrensel Attack Speed, `Menacing +4% Dmg`, `Lucky +4% Crit`) her boss ve zorluk için gerçek TTK ve hayatta kalma dengesini maksimize eden reforge otomatik seçilir.
- **2.0 Endgame Presence Gerçeği:** `Abominable Presence` yalnızca lifesteal'ı kapatır; `Mutant Presence` ise **Defans/DR'yi yarıya indirmez** (dodge/lifesteal kapalı, `0.5x` graze yarıçapı, `0.8x` heal). `Mutant Fang` ise isabet başına -10 Defense, -%30 DR ve saniyede 50 can kaybı verir.
- **Silahı da motor seçer:** Her sınıf için o bosstan önce alınabilen bütün silahlar denenir, ilk dördü kendi en iyi donanımıyla yeniden yarışır. Seçim her zorluk için ayrı yapılır; Eternity'ye özel silahlar yalnız Eternity ve Masochist'te yarışır.
- **İlerleme kapısı (`ITEM_MIN_BOSS`):** Tarifi ya da düşüşü o bosstan önce mümkün olmayan hiçbir eşya önerilmez.
- **Donanım araması:** Zırh, aksesuar, binek ve reforge üç ayrı başlangıç setinden aranır, karşılaştırma yuvarlanmamış puanla yapılır. Sonuçta hiçbir tek eşya değişimi puanı artırmaz. Birlikte işe yarayan ikili değişimler de denenir, ama yalnız her slotun en iyi 5 adayı arasında.
- **Aday Sırasından Bağımsız Mutlak Puanlama:** 100 puanlık skor rakip build'lerden ve liste sırasından bağımsızdır.

**Puan formülü (v7):** `Puan = 45 × h/(h+1) + 45 × P + 10 × bağışıklık`

| Parça | Anlamı |
| :--- | :--- |
| `h` | Hedef süre / build'in öldürme süresi. Hedef sürede öldüren build 22,5 alır. Hedef süre, bossun o zorluktaki canıyla orantılı uzar. |
| `P` | Hedef süre boyunca hayatta kalma olasılığı. Dayanabileceğin hasarın alacağın hasara oranından hesaplanır. DPS'i içermez, böylece hasar iki kez sayılmaz. |
| `bağışıklık` | Bossun debuff'larına bağışıklık oranı (0-1). |

Süre sınırı olan bosslarda sınıra yaklaşmak bütün puanı düşürür, sınırı aşan build en fazla 35 alır. 45/45/10 dağılımı ve oyuncular arası beceri farkı (`SKILL_SPREAD = 0.7`) **TAHMİN**dir. [boss-matrix.md](./data/boss-matrix.md) içindeki 0-10 boss profili artık puan ağırlığı değildir.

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
| 1 | Trojan Squirrel | Pre-HM (Pre-Boss #1) | ≈ Sandgun Ranger (`84.1` · `Warding/Menacing`) | ≈ Sandgun Ranger (`82.3` · `Warding`) | ≈ Sandgun Ranger (`75.1` · `Warding`) | ≈ Sandgun Ranger (`69.9` · `Warding`) |
| 2 | King Slime | Pre-HM (Pre-Boss #2) | ≈ Sandgun Ranger (`81.0` · `Warding`) | ≈ Sandgun Ranger (`72.9` · `Warding`) | ≈ Sandgun Ranger (`66.6` · `Warding`) | ≈ Sandgun Ranger (`57.7` · `Warding`) |
| 3 | Eye of Cthulhu | Pre-HM (Early Pre-HM) | ≈ Sandgun Ranger (`85.3` · `Menacing`) | ≈ Sandgun Ranger (`84.9` · `Warding/Menacing`) | ≈ Sandgun Ranger (`68.1` · `Warding`) | ≈ Sandgun Ranger (`57.2` · `Warding`) |
| 4 | Cursed Coffin | Pre-HM (Post-EoC) | ≈ Sandgun Ranger (`77.2` · `Warding`) | ≈ Sandgun Ranger (`64.4` · `Warding`) | ≈ Sandgun Ranger (`60.4` · `Warding`) | ≈ Sandgun Ranger (`48.9` · `Warding`) |
| 5 | Eater of Worlds | Pre-HM (Evil Boss (Corruption)) | ≈ Demon Scythe Mage (`75.2` · `Warding/Menacing`) | ≈ Demon Scythe Mage (`72.3` · `Warding`) | ≈ Demon Scythe Mage (`53.8` · `Warding`) | ≈ Demon Scythe Mage (`43.5` · `Warding`) |
| 6 | Brain of Cthulhu | Pre-HM (Evil Boss (Crimson)) | ≈ Demon Scythe Mage (`80.0` · `Warding`) | ≈ Demon Scythe Mage (`77.1` · `Warding`) | ≈ Demon Scythe Mage (`58.7` · `Warding`) | ≈ Demon Scythe Mage (`51.3` · `Warding`) |
| 7 | Queen Bee | Pre-HM (Mid Pre-HM) | Star Cannon Ranger (`87.7` · `Warding`) | Star Cannon Ranger (`85.3` · `Warding`) | ≈ Star Cannon Ranger (`70.7` · `Warding`) | ≈ Star Cannon Ranger (`66.9` · `Warding`) |
| 8 | Skeletron | Pre-HM (Late Pre-HM) | ≈ Star Cannon Ranger (`83.7` · `Warding/Menacing`) | Star Cannon Ranger (`78.4` · `Warding`) | ≈ The Bee's Knees Ranger (`69.8` · `Armored`) | ≈ The Bee's Knees Ranger (`63.8` · `Armored`) |
| 9 | Deerclops | Pre-HM (Late Pre-HM) | Star Cannon Ranger (`84.7` · `Warding/Menacing`) | Star Cannon Ranger (`82.6` · `Warding`) | ≈ The Bee's Knees Ranger (`70.3` · `Warding`) | ≈ The Bee's Knees Ranger (`65.2` · `Warding`) |
| 10 | Deviantt (2.0) | Pre-HM (Pre-WoF Gatekeeper) | ≈ Star Cannon Ranger (`80.0` · `Warding`) | Star Cannon Ranger (`72.7` · `Warding`) | ≈ The Bee's Knees Ranger (`64.1` · `Armored`) | ≈ The Bee's Knees Ranger (`56.6` · `Armored`) |
| 11 | Wall of Flesh | Pre-HM (Pre-HM Final) | ≈ Star Cannon Ranger (`78.3` · `Warding`) | ≈ Star Cannon Ranger (`72.8` · `Warding`) | ≈ The Bee's Knees Ranger (`57.6` · `Armored`) | ≈ The Bee's Knees Ranger (`52.5` · `Armored`) |
| 12 | Queen Slime | HM (Early HM) | ≈ Fetid Baghnakhs Melee (`82.9` · `Menacing`) | ≈ Daedalus Stormbow Ranger (`78.7` · `Warding`) | ≈ Cursed Flames Mage (`80.7` · `Warding`) | ≈ Cursed Flames Mage (`77.8` · `Warding`) |
| 13 | Banished Baron | HM (Pre-Mech) | ≈ Daedalus Stormbow Ranger (`80.2` · `Menacing`) | ≈ Daedalus Stormbow Ranger (`76.5` · `Warding`) | ≈ Cursed Flames Mage (`74.5` · `Armored`) | ≈ Cursed Flames Mage (`69.6` · `Armored`) |
| 14 | The Destroyer | HM (Mech #1) | ≈ Daedalus Stormbow Ranger (`71.9` · `Menacing`) | ≈ Daedalus Stormbow Ranger (`68.5` · `Warding`) | ≈ Naval Rustrifle Ranger (`62.8` · `Armored`) | ≈ Naval Rustrifle Ranger (`60.3` · `Warding`) |
| 15 | Skeletron Prime | HM (Mech #2) | ≈ Naval Rustrifle Ranger (`80.2` · `Menacing`) | ≈ Naval Rustrifle Ranger (`80.2` · `Menacing`) | ≈ Naval Rustrifle Ranger (`77.3` · `Armored`) | ≈ Naval Rustrifle Ranger (`73.0` · `Armored`) |
| 16 | The Twins | HM (Mech #3) | ≈ The Baron's Tusk Melee (`81.2` · `Menacing`) | ≈ The Baron's Tusk Melee (`80.8` · `Warding`) | ≈ The Baron's Tusk Melee (`78.7` · `Warding`) | ≈ The Baron's Tusk Melee (`77.7` · `Warding`) |
| 17 | Lifelight | HM (Post-3-Mech) | ≈ The Baron's Tusk Melee (`75.1` · `Menacing`) | ≈ Chlorophyte Shotbow Ranger (`70.0` · `Warding/Menacing`) | ≈ Rainbow Rod Mage (`74.9` · `Armored`) | ≈ Rainbow Rod Mage (`71.1` · `Armored`) |
| 18 | Plantera | HM (Mid-HM Gate) | ≈ Crystalline Congregation Mage (`79.5` · `Menacing`) | ≈ Crystalline Congregation Mage (`78.2` · `Menacing`) | ≈ Crystalline Congregation Mage (`65.4` · `Warding`) | ≈ Crystalline Congregation Mage (`61.1` · `Warding`) |
| 19 | Golem | HM (Post-Plantera) | ≈ Terra Blade Melee (`78.4` · `Menacing`) | ≈ Terra Blade Melee (`76.5` · `Warding`) | ≈ Scourge of the Corruptor Melee (`73.0` · `Warding`) | ≈ Scourge of the Corruptor Melee (`73.6` · `Warding`) |
| 20 | Betsy | HM (Post-Golem (OOA T3)) | ≈ Laser Machinegun Mage (`83.5` · `Menacing`) | ≈ Laser Machinegun Mage (`83.4` · `Warding`) | ≈ Influx Waver Melee (`85.8` · `Menacing`) | ≈ Influx Waver Melee (`85.4` · `Warding`) |
| 21 | Duke Fishron | HM (Late HM) | ≈ Laser Machinegun Mage (`78.0` · `Menacing`) | ≈ Laser Machinegun Mage (`77.8` · `Menacing`) | ≈ Influx Waver Melee (`74.4` · `Armored`) | ≈ Influx Waver Melee (`70.8` · `Armored`) |
| 22 | Empress of Light | HM (Late HM) | ≈ Bubble Gun Mage (`79.9` · `Menacing`) | ≈ Bubble Gun Mage (`79.5` · `Warding/Menacing`) | ≈ Bubble Gun Mage (`81.9` · `Armored`) | ≈ Bubble Gun Mage (`79.2` · `Armored`) |
| 23 | Lunatic Cultist | HM (Pre-Pillars) | ≈ Bubble Gun Mage (`83.1` · `Menacing`) | ≈ Bubble Gun Mage (`81.7` · `Menacing`) | ≈ Bubble Gun Mage (`75.5` · `Armored`) | ≈ Bubble Gun Mage (`70.7` · `Armored`) |
| 24 | Moon Lord | HM (HM Final (Post-Cultist)) | ≈ Phantasm Ranger (`79.8` · `Menacing`) | ≈ Phantasm Ranger (`74.5` · `Menacing`) | ≈ 4 Sınıf Rotasyonu (`62.6` · `Armored`) | ≈ 4 Sınıf Rotasyonu (`57.4` · `Armored`) |
| 25 | Champion of Timber | Post-ML (Champion #1) | ≈ Last Prism Mage (`86.3` · `Menacing`) | ≈ Miss Drakovi's Fishing Pole Ranger (`89.6` · `Menacing`) | ≈ Miss Drakovi's Fishing Pole Ranger (`90.4` · `Armored`) | ≈ Terrarian Melee (`89.4` · `Lucky/Menacing`) |
| 26 | Champion of Terra | Post-ML (Champion #2) | ≈ Terrarian Melee (`85.9` · `Menacing`) | ≈ Miss Drakovi's Fishing Pole Ranger (`91.6` · `Menacing`) | ≈ Terrarian Melee (`91.9` · `Lucky/Menacing`) | ≈ Terrarian Melee (`91.1` · `Armored`) |
| 27 | Champion of Earth | Post-ML (Champion #3) | ≈ Miss Drakovi's Fishing Pole Ranger (`78.1` · `Menacing`) | ≈ Miss Drakovi's Fishing Pole Ranger (`84.6` · `Menacing`) | ≈ Miss Drakovi's Fishing Pole Ranger (`85.2` · `Armored`) | ≈ Terrarian Melee (`83.9` · `Armored`) |
| 28 | Champion of Nature | Post-ML (Champion #4) | ≈ Terrarian Melee (`78.8` · `Menacing`) | ≈ Miss Drakovi's Fishing Pole Ranger (`84.0` · `Menacing`) | ≈ Miss Drakovi's Fishing Pole Ranger (`85.6` · `Lucky`) | ≈ Terrarian Melee (`84.7` · `Lucky/Menacing`) |
| 29 | Champion of Life | Post-ML (Champion #5) | ≈ Terrarian Melee (`82.3` · `Menacing`) | ≈ Last Prism Mage (`89.3` · `Menacing`) | ≈ Miss Drakovi's Fishing Pole Ranger (`89.4` · `Armored`) | ≈ Terrarian Melee (`88.3` · `Armored`) |
| 30 | Champion of Death | Post-ML (Champion #6) | ≈ Miss Drakovi's Fishing Pole Ranger (`82.5` · `Warding/Menacing`) | ≈ Miss Drakovi's Fishing Pole Ranger (`88.7` · `Menacing`) | ≈ Miss Drakovi's Fishing Pole Ranger (`89.0` · `Armored`) | ≈ Terrarian Melee (`87.9` · `Armored`) |
| 31 | Champion of Spirit | Post-ML (Champion #7) | ≈ Last Prism Mage (`80.8` · `Warding`) | ≈ Last Prism Mage (`87.1` · `Menacing`) | ≈ Miss Drakovi's Fishing Pole Ranger (`87.4` · `Armored`) | ≈ Terrarian Melee (`86.2` · `Lucky/Menacing`) |
| 32 | Champion of Will | Post-ML (Champion #8) | ≈ Miss Drakovi's Fishing Pole Ranger (`83.0` · `Menacing`) | ≈ Miss Drakovi's Fishing Pole Ranger (`88.7` · `Menacing`) | ≈ Miss Drakovi's Fishing Pole Ranger (`89.4` · `Armored`) | ≈ Terrarian Melee (`88.4` · `Armored`) |
| 33 | Eridanus, Champion of Cosmos | Post-ML (Post-ML #9) | ≈ Miss Drakovi's Fishing Pole Ranger (`76.4` · `Menacing`) | ≈ Miss Drakovi's Fishing Pole Ranger (`82.4` · `Menacing`) | ≈ Miss Drakovi's Fishing Pole Ranger (`82.3` · `Armored`) | ≈ Terrarian Melee (`81.0` · `Lucky/Menacing`) |
| 34 | Abominationn | Post-ML (Post-ML #10) | ≈ 4 Sınıf Rotasyonu (`62.4` · `Warding`) | ≈ 4 Sınıf Rotasyonu (`79.1` · `Menacing`) | ≈ 4 Sınıf Rotasyonu (`78.2` · `Armored`) | ≈ 4 Sınıf Rotasyonu (`78.0` · `Armored`) |
| 35 | Mutant | Post-ML (FINAL BOSS) | ≈ 4 Sınıf Rotasyonu (`30.3` · `Menacing`) | ≈ 4 Sınıf Rotasyonu (`70.8` · `Menacing`) | ≈ 4 Sınıf Rotasyonu (`68.8` · `Armored`) | ≈ 4 Sınıf Rotasyonu (`64.0` · `Armored`) |
<!-- /MOTOR -->

---

## 3. 35 Boss İçin Detaylı 5-Sınıf Karşılaştırması ve #1 OP Build Reçeteleri

<!-- MOTOR:details -->
### #1. Trojan Squirrel *(Pre-HM, Pre-Boss #1)*

- HP: Classic `1,850` · Expert `3,700` · Eternity `3,700` · Masochist `5,550`
- Savunma: vanilla `2` / Eternity `2` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Sandgun Ranger *(Ranged)* | `84.1` | `82.3` | `75.1` (Warding · 221 · 17 sn) | `69.9` (Warding · 221 · 25 sn) |
| 2 | Blood Rain Bow + Vampire Frog Hibrit *(Karma)* | `83.6` | `81.8` | `74.6` (Warding · 210 · 18 sn) | `69.4` (Warding · 210 · 26 sn) |
| 3 | Diamond Staff Mage *(Magic)* | `82.5` | `80.4` | `73.1` (Warding · 179 · 21 sn) | `67.9` (Warding · 179 · 31 sn) |
| 4 | Amazon Melee *(Melee)* | `80.3` | `77.3` | `68.7` (Warding · 131 · 28 sn) | `63.2` Starfury Melee (Warding · 114 · 49 sn) |
| 5 | Snapthorn + Vampire Frog Summoner *(Summoner)* | `79.5` | `76.5` | `68.2` (Warding · 124 · 30 sn) | `62.2` (Warding · 124 · 45 sn) |

**Eternity #1: Sandgun Ranger** (Ranged) · `75.1` puan · `Warding` · ~221 DPS · ~17 sn

≈ **Yakın seçenekler:** Karma, Magic. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Sandgun` (`Sand Blocks`) · **destek:** `Vampire Frog Staff`, `Death Bloom`
- **Zırh:** `Platinum Armor`
- **Aksesuarlar (5):** `Dunerider Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Bezoar`, `Sandstorm in a Bottle`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-9.4` puan).
- Karma (`74.6` · kolaylık `4.5`): `Blood Rain Bow` (`Jester's Arrow`) + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Magic (`73.1` · kolaylık `4.5`): `Diamond Staff` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Melee (`68.7` · kolaylık `4.0`): `Amazon` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Summoner (`68.2` · kolaylık `4.0`): `Snapthorn` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- **Masochist #1:** Sandgun Ranger (`69.9` · `Warding`): `Sandgun` (`Sand Blocks`) + `Vampire Frog Staff`, `Death Bloom` · **`Platinum Armor`** · `Dunerider Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Nymph's Perfume`, `Sandstorm in a Bottle`, `Bezoar`
- **Expert #1:** Sandgun Ranger (`82.3` · `Warding`): `Sandgun` (`Sand Blocks`) + `Vampire Frog Staff`, `Death Bloom` · **`Platinum Armor`** · `Jungle Enchantment`, `Fledgling Wings`, `Bezoar`, `Lead Enchantment`, `Sandstorm in a Bottle`
- **Classic #1:** Sandgun Ranger (`84.1` · `Warding/Menacing`): `Sandgun` (`Sand Blocks`) + `Vampire Frog Staff`, `Death Bloom` · **`Platinum Armor`** · `Tin Enchantment`, `Fledgling Wings`, `Bezoar`, `Lead Enchantment`, `Sandstorm in a Bottle`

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
| 1 | Sandgun Ranger *(Ranged)* | `81.0` | `72.9` | `66.6` (Warding · 182 · 15 sn) | `57.7` (Warding · 182 · 20 sn) |
| 2 | Blood Rain Bow + Vampire Frog Hibrit *(Karma)* | `79.8` | `71.6` | `65.3` (Warding · 156 · 18 sn) | `56.3` (Warding · 156 · 23 sn) |
| 3 | Diamond Staff Mage *(Magic)* | `77.8` | `69.4` | `63.1` (Warding · 124 · 22 sn) | `54.1` (Warding · 124 · 29 sn) |
| 4 | Ice Boomerang Melee *(Melee)* | `74.9` Starfury Melee | `66.3` Starfury Melee | `58.4` (Warding · 80 · 35 sn) | `49.4` (Warding · 80 · 45 sn) |
| 5 | Snapthorn + Vampire Frog Summoner *(Summoner)* | `74.1` | `64.3` | `57.8` (Warding · 92 · 30 sn) | `48.9` (Warding · 92 · 39 sn) |

**Eternity #1: Sandgun Ranger** (Ranged) · `66.6` puan · `Warding` · ~182 DPS · ~15 sn

≈ **Yakın seçenekler:** Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `3.5/5` · uzaktan vurur · bu boss uzakta duranı zorlar, nişan ister
- **Silah:** `Sandgun` (`Sand Blocks`) · **destek:** `Vampire Frog Staff`, `Death Bloom`
- **Zırh:** `Platinum Armor`
- **Aksesuarlar (5):** `Dunerider Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Bezoar`, `Sandstorm in a Bottle`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-12.6` puan).
- Karma (`65.3` · kolaylık `3.5`): `Blood Rain Bow` (`Jester's Arrow`) + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Magic (`63.1` · kolaylık `3.5`): `Diamond Staff` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Melee (`58.4` · kolaylık `3.5`): `Ice Boomerang` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Summoner (`57.8` · kolaylık `4.0`): `Snapthorn` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- **Masochist #1:** Sandgun Ranger (`57.7` · `Warding`): `Sandgun` (`Sand Blocks`) + `Vampire Frog Staff`, `Death Bloom` · **`Platinum Armor`** · `Dunerider Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Nymph's Perfume`, `Sandstorm in a Bottle`, `Bezoar`
- **Expert #1:** Sandgun Ranger (`72.9` · `Warding`): `Sandgun` (`Sand Blocks`) + `Vampire Frog Staff`, `Death Bloom` · **`Platinum Armor`** · `Dunerider Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Bezoar`, `Sandstorm in a Bottle`
- **Classic #1:** Sandgun Ranger (`81.0` · `Warding`): `Sandgun` (`Sand Blocks`) + `Vampire Frog Staff`, `Death Bloom` · **`Platinum Armor`** · `Jungle Enchantment`, `Fledgling Wings`, `Bezoar`, `Lead Enchantment`, `Sandstorm in a Bottle`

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
| 1 | Sandgun Ranger *(Ranged)* | `85.3` | `84.9` | `68.1` (Warding · 172 · 21 sn) | `57.2` (Warding · 172 · 27 sn) |
| 2 | Blood Rain Bow + Vampire Frog Hibrit *(Karma)* | `84.3` | `83.8` | `66.6` (Warding · 148 · 25 sn) | `55.7` (Warding · 148 · 31 sn) |
| 3 | Diamond Staff Mage *(Magic)* | `83.8` Demon Scythe Mage | `83.3` Demon Scythe Mage | `64.3` (Warding · 118 · 31 sn) | `53.5` (Warding · 118 · 39 sn) |
| 4 | Ice Boomerang Melee *(Melee)* | `81.2` Starfury Melee | `79.6` Starfury Melee | `59.5` (Warding · 76 · 48 sn) | `49.1` (Warding · 89 · 52 sn) |
| 5 | Snapthorn + Vampire Frog Summoner *(Summoner)* | `81.8` Snapthorn + Dynamite Squirrel Summoner | `81.2` Snapthorn + Dynamite Squirrel Summoner | `58.9` (Warding · 87 · 42 sn) | `48.1` (Warding · 100 · 46 sn) |

**Eternity #1: Sandgun Ranger** (Ranged) · `68.1` puan · `Warding` · ~172 DPS · ~21 sn

≈ **Yakın seçenekler:** Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Sandgun` (`Sand Blocks`) · **destek:** `Vampire Frog Staff`, `Death Bloom`
- **Zırh:** `Platinum Armor`
- **Aksesuarlar (5):** `Dunerider Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Bezoar`, `Slimy Shield`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-10.7` puan).
- Karma (`66.6` · kolaylık `4.5`): `Blood Rain Bow` (`Jester's Arrow`) + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Magic (`64.3` · kolaylık `4.5`): `Diamond Staff` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Melee (`59.5` · kolaylık `4.5`): `Ice Boomerang` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Summoner (`58.9` · kolaylık `4.0`): `Snapthorn` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- **Masochist #1:** Sandgun Ranger (`57.2` · `Warding`): `Sandgun` (`Sand Blocks`) + `Vampire Frog Staff`, `Death Bloom` · **`Platinum Armor`** · `Dunerider Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Nymph's Perfume`, `Slimy Shield`, `Bezoar`
- **Expert #1:** Sandgun Ranger (`84.9` · `Warding/Menacing`): `Sandgun` (`Sand Blocks`) + `Vampire Frog Staff`, `Death Bloom` · **`Platinum Armor`** · `Ash Wood Enchantment`, `Fledgling Wings`, `Lead Enchantment`, `Shark Tooth Necklace`, `Bezoar`
- **Classic #1:** Sandgun Ranger (`85.3` · `Menacing`): `Sandgun` (`Sand Blocks`) + `Vampire Frog Staff`, `Death Bloom` · **`Platinum Armor`** · `Ash Wood Enchantment`, `Fledgling Wings`, `Lead Enchantment`, `Shark Tooth Necklace`, `Bezoar`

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
| 1 | Sandgun Ranger *(Ranged)* | `77.2` | `64.4` | `60.4` (Warding · 148 · 47 sn) | `48.9` (Warding · 152 · 69 sn) |
| 2 | Gray Zapinator Mage *(Magic)* | `75.4` Demon Scythe Mage | `63.5` | `58.4` (Armored · 149 · 47 sn) | `46.5` (Warding · 149 · 70 sn) |
| 3 | Blood Rain Bow + Organ Pile Hibrit *(Karma)* | `75.4` Blood Rain Bow + Vampire Frog Hibrit | `64.2` Blood Rain Bow + Vampire Frog Hibrit | `58.3` (Warding · 123 · 57 sn) | `46.9` (Warding · 127 · 82 sn) |
| 4 | Ice Boomerang Melee *(Melee)* | `69.4` Starfury Melee | `56.8` Starfury Melee | `49.7` (Warding · 54 · 129 sn) | `38.8` (Warding · 67 · 156 sn) |
| 5 | Snapthorn + Vampire Frog Summoner *(Summoner)* | `69.0` | `54.7` | `49.4` (Warding · 66 · 107 sn) | `38.2` (Warding · 79 · 134 sn) |

**Eternity #1: Sandgun Ranger** (Ranged) · `60.4` puan · `Warding` · ~148 DPS · ~47 sn

≈ **Yakın seçenekler:** Magic, Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.0/5` · uzaktan vurur · bu boss uzakta duranı zorlar, nişan ister
- **Silah:** `Sandgun` (`Sand Blocks`) · **destek:** `Organ Pile`, `Death Bloom`
- **Zırh:** `Platinum Armor`
- **Aksesuarlar (5):** `Shield of Cthulhu`, `Amphibian Boots`, `Fledgling Wings`, `Bezoar`, `Slimy Shield`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-15.6` puan).
- Magic (`58.4` · kolaylık `4.0`): `Gray Zapinator` + `Organ Pile`, `Death Bloom` · `Bramblemage Armor`
- Karma (`58.3` · kolaylık `4.0`): `Blood Rain Bow` (`Jester's Arrow`) + `Organ Pile`, `Death Bloom` · `Platinum Armor`
- Melee (`49.7` · kolaylık `4.0`): `Ice Boomerang` + `Organ Pile`, `Death Bloom` · `Platinum Armor`
- Summoner (`49.4` · kolaylık `4.5`): `Snapthorn` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- **Masochist #1:** Sandgun Ranger (`48.9` · `Warding`): `Sandgun` (`Sand Blocks`) + `Organ Pile`, `Death Bloom` · **`Platinum Armor`** · `Shield of Cthulhu`, `Amphibian Boots`, `Fledgling Wings`, `Freezing Lungs`, `Bezoar`, `Slimy Shield`
- **Expert #1:** Sandgun Ranger (`64.4` · `Warding`): `Sandgun` (`Sand Blocks`) + `Vampire Frog Staff`, `Death Bloom` · **`Platinum Armor`** · `Bezoar`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Gladiator Enchantment`
- **Classic #1:** Sandgun Ranger (`77.2` · `Warding`): `Sandgun` (`Sand Blocks`) + `Vampire Frog Staff`, `Death Bloom` · **`Explorer Hat` + `Gi` + `Jungle Pants`** · `Lead Enchantment`, `Fledgling Wings`, `Jungle Enchantment`, `Shark Tooth Necklace`, `Bezoar`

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
| 1 | Demon Scythe Mage *(Magic)* | `75.2` | `72.3` | `53.8` (Warding · 244 · 62 sn) | `43.5` (Warding · 248 · 78 sn) |
| 2 | Sandgun Ranger *(Ranged)* | `72.6` | `70.1` | `53.6` (Warding · 197 · 77 sn) | `43.4` (Warding · 201 · 96 sn) |
| 3 | Ommatophore Staff + Vampire Frog Hibrit *(Karma)* | `72.1` Blood Rain Bow + Vampire Frog Hibrit | `69.6` Blood Rain Bow + Vampire Frog Hibrit | `53.4` (Warding · 193 · 78 sn) | `43.2` (Warding · 197 · 97 sn) |
| 4 | Starfury Melee *(Melee)* | `67.2` Splintering Chainsaw Melee | `64.6` | `46.3` (Warding · 93 · 162 sn) | `36.2` (Warding · 97 · 198 sn) |
| 5 | Snapthorn + Dynamite Squirrel Summoner *(Summoner)* | `68.0` | `63.9` | `44.8` (Warding · 102 · 148 sn) | `34.6` (Warding · 106 · 182 sn) |

**Eternity #1: Demon Scythe Mage** (Magic) · `53.8` puan · `Warding` · ~244 DPS · ~62 sn

≈ **Yakın seçenekler:** Ranged, Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.0/5` · orta menzil · biraz yaklaşman gerekir, nişan ister
- **Silah:** `Demon Scythe` · **destek:** `Vampire Frog Staff`, `Death Bloom`
- **Zırh:** `Platinum Armor`
- **Aksesuarlar (5):** `Shield of Cthulhu`, `Amphibian Boots`, `Fledgling Wings`, `Bezoar`, `Slimy Shield`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-15.8` puan).
- Ranged (`53.6` · kolaylık `4.5`): `Sandgun` (`Sand Blocks`) + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Karma (`53.4` · kolaylık `4.5`): `Ommatophore Staff` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Melee (`46.3` · kolaylık `4.5`): `Starfury` + `Vampire Frog Staff`, `Death Bloom` · `Platinum Armor`
- Summoner (`44.8` · kolaylık `4.0`): `Snapthorn` + `Dynamite Squirrel Staff`, `Death Bloom` · `Platinum Armor`
- **Masochist #1:** Demon Scythe Mage (`43.5` · `Warding`): `Demon Scythe` + `Vampire Frog Staff`, `Death Bloom` · **`Platinum Armor`** · `Shield of Cthulhu`, `Amphibian Boots`, `Fledgling Wings`, `Freezing Lungs`, `Slimy Shield`, `Bezoar`
- **Expert #1:** Demon Scythe Mage (`72.3` · `Warding`): `Demon Scythe` + `Vampire Frog Staff`, `Death Bloom` · **`Bramblemage Armor`** · `Shield of Cthulhu`, `Amphibian Boots`, `Fledgling Wings`, `Bezoar`, `Tin Enchantment`
- **Classic #1:** Demon Scythe Mage (`75.2` · `Warding/Menacing`): `Demon Scythe` + `Vampire Frog Staff`, `Death Bloom` · **`Bramblemage Armor`** · `Shark Tooth Necklace`, `Fledgling Wings`, `Lead Enchantment`, `Bezoar`, `Tin Enchantment`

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
| 1 | Demon Scythe Mage *(Magic)* | `80.0` | `77.1` | `58.7` (Warding · 243 · 33 sn) | `51.3` (Warding · 236 · 43 sn) |
| 2 | Sandgun Ranger *(Ranged)* | `78.0` | `75.0` | `58.6` (Warding · 198 · 40 sn) | `51.3` (Warding · 190 · 53 sn) |
| 3 | Ommatophore Staff + Vampire Frog Hibrit *(Karma)* | `77.6` Blood Rain Bow + Dynamite Squirrel Hibrit | `74.3` Blood Rain Bow + Vampire Frog Hibrit | `58.4` (Warding · 194 · 41 sn) | `51.1` (Warding · 186 · 54 sn) |
| 4 | Lightning Glaive Melee *(Melee)* | `78.3` | `74.0` | `55.7` (Warding · 184 · 43 sn) | `48.1` (Warding · 176 · 58 sn) |
| 5 | Snapthorn + Dynamite Squirrel Summoner *(Summoner)* | `75.0` | `69.9` | `51.5` (Armored · 147 · 54 sn) | `43.8` (Warding · 141 · 72 sn) |

**Eternity #1: Demon Scythe Mage** (Magic) · `58.7` puan · `Warding` · ~243 DPS · ~33 sn

≈ **Yakın seçenekler:** Ranged, Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.0/5` · orta menzil · biraz yaklaşman gerekir, nişan ister
- **Silah:** `Demon Scythe` · **destek:** `Vampire Frog Staff`, `Death Bloom`
- **Zırh:** `Shadow Armor`
- **Aksesuarlar (5):** `Worm Scarf`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Slimy Shield`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-12.5` puan).
- Ranged (`58.6` · kolaylık `4.5`): `Sandgun` (`Sand Blocks`) + `Vampire Frog Staff`, `Death Bloom` · `Shadow Armor`
- Karma (`58.4` · kolaylık `4.5`): `Ommatophore Staff` + `Vampire Frog Staff`, `Death Bloom` · `Shadow Armor`
- Melee (`55.7` · kolaylık `4.0`): `Lightning Glaive` + `Vampire Frog Staff`, `Death Bloom` · `Shadow Armor`
- Summoner (`51.5` · kolaylık `4.0`): `Snapthorn` + `Dynamite Squirrel Staff`, `Death Bloom` · `Obsidian Armor`
- **Masochist #1:** Demon Scythe Mage (`51.3` · `Warding`): `Demon Scythe` + `Vampire Frog Staff`, `Death Bloom` · **`Shadow Armor`** · `Shield of Cthulhu`, `Amphibian Boots`, `Fledgling Wings`, `Bezoar`, `Slimy Shield`, `Worm Scarf`
- **Expert #1:** Demon Scythe Mage (`77.1` · `Warding`): `Demon Scythe` + `Vampire Frog Staff`, `Death Bloom` · **`Shadow Armor`** · `Bezoar`, `Amphibian Boots`, `Fledgling Wings`, `Jungle Enchantment`, `Lead Enchantment`
- **Classic #1:** Demon Scythe Mage (`80.0` · `Warding`): `Demon Scythe` + `Vampire Frog Staff`, `Death Bloom` · **`Bramblemage Armor`** · `Shadow Enchantment`, `Fledgling Wings`, `Lead Enchantment`, `Bezoar`, `Shark Tooth Necklace`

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
| 1 | Star Cannon Ranger *(Ranged)* | `87.7` | `85.3` | `70.7` (Warding · 269 · 18 sn) | `66.9` (Warding · 259 · 23 sn) |
| 2 | Sandgun + Imp Hibrit *(Karma)* | `84.8` Molten Fury + Imp Hibrit | `82.5` Molten Fury + Imp Hibrit | `70.0` (Warding · 249 · 19 sn) | `66.2` (Warding · 239 · 25 sn) |
| 3 | Gray Zapinator Mage *(Magic)* | `82.7` Demon Scythe Mage | `79.2` | `67.8` (Warding · 195 · 24 sn) | `63.8` (Warding · 185 · 33 sn) |
| 4 | Flamarang Melee *(Melee)* | `82.9` | `81.1` | `66.6` (Warding · 204 · 23 sn) | `62.2` (Warding · 194 · 31 sn) |
| 5 | Snapthorn + Vampire Frog Summoner *(Summoner)* | `80.5` Snapthorn + Imp Summoner | `75.8` Snapthorn + Imp Summoner | `61.1` (Warding · 120 · 40 sn) | `54.3` (Armored · 120 · 51 sn) |

**Eternity #1: Star Cannon Ranger** (Ranged) · `70.7` puan · `Warding` · ~269 DPS · ~18 sn

≈ **Yakın seçenekler:** Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Star Cannon` (`Fallen Stars`) · **destek:** `Imp Staff`, `Ballista Rod`
- **Zırh:** `Crimson Armor`
- **Aksesuarlar (5):** `Meteor Enchantment`, `Frostspark Boots`, `Bundle of Horseshoe Balloons`, `Jungle Enchantment`, `Slimy Shield`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-12.2` puan).
- Karma (`70.0` · kolaylık `4.5`): `Sandgun` (`Sand Blocks`) + `Imp Staff`, `Ballista Rod` · `Crimson Armor`
- Magic (`67.8` · kolaylık `4.5`): `Gray Zapinator` + `Imp Staff`, `Ballista Rod` · `Crimson Armor`
- Melee (`66.6` · kolaylık `4.0`): `Flamarang` + `Imp Staff`, `Ballista Rod` · `Crimson Armor`
- Summoner (`61.1` · kolaylık `4.0`): `Snapthorn` + `Vampire Frog Staff`, `Ballista Rod` · `Crimson Armor`
- **Masochist #1:** Star Cannon Ranger (`66.9` · `Warding`): `Star Cannon` (`Fallen Stars`) + `Imp Staff`, `Ballista Rod` · **`Crimson Armor`** · `Shield of Cthulhu`, `Frostspark Boots`, `Bundle of Horseshoe Balloons`, `Slimy Shield`, `Meteor Enchantment`, `Worm Scarf`
- **Expert #1:** Star Cannon Ranger (`85.3` · `Warding`): `Star Cannon` (`Fallen Stars`) + `Imp Staff`, `Ballista Rod` · **`Crimson Armor`** · `Bezoar`, `Frostspark Boots`, `Bundle of Horseshoe Balloons`, `Obsidian Enchantment`, `Jungle Enchantment`
- **Classic #1:** Star Cannon Ranger (`87.7` · `Warding`): `Star Cannon` (`Fallen Stars`) + `Imp Staff`, `Ballista Rod` · **`Shadow Armor`** · `Molten Enchantment`, `Bundle of Horseshoe Balloons`, `Obsidian Enchantment`, `Lead Enchantment`, `Bezoar`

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
| 1 | The Bee's Knees Ranger *(Ranged)* | `83.7` Star Cannon Ranger | `78.4` Star Cannon Ranger | `69.8` (Armored · 280 · 36 sn) | `63.8` (Armored · 291 · 45 sn) |
| 2 | Star Cannon + Imp Hibrit *(Karma)* | `81.4` The Bee's Knees + Imp Hibrit | `74.9` The Bee's Knees + Imp Hibrit | `68.6` (Armored · 250 · 41 sn) | `62.5` (Armored · 260 · 50 sn) |
| 3 | Gray Zapinator Mage *(Magic)* | `77.8` Demon Scythe Mage | `70.2` | `65.1` (Armored · 182 · 56 sn) | `59.0` (Armored · 188 · 69 sn) |
| 4 | Flamarang Melee *(Melee)* | `77.3` | `71.1` | `64.0` (Armored · 191 · 54 sn) | `57.7` (Armored · 197 · 66 sn) |
| 5 | Snapthorn + Dynamite Squirrel Summoner *(Summoner)* | `75.8` | `65.1` Snapthorn + Imp Summoner | `57.8` (Armored · 166 · 62 sn) | `50.8` (Armored · 136 · 96 sn) |

**Eternity #1: The Bee's Knees Ranger** (Ranged) · `69.8` puan · `Armored` · ~280 DPS · ~36 sn

≈ **Yakın seçenekler:** Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `The Bee's Knees` (`Wooden Arrows`) · **destek:** `Imp Staff`, `Hive Staff`
- **Zırh:** `Crimson Armor`
- **Aksesuarlar (5):** `Shield of Cthulhu`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Bezoar`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Honeyed Goggles` (`-12.6` puan).
- Karma (`68.6` · kolaylık `4.5`): `Star Cannon` (`Fallen Stars`) + `Imp Staff`, `Hive Staff` · `Crimson Armor`
- Magic (`65.1` · kolaylık `4.5`): `Gray Zapinator` + `Imp Staff`, `Hive Staff` · `Crimson Armor`
- Melee (`64.0` · kolaylık `4.0`): `Flamarang` + `Imp Staff`, `Hive Staff` · `Crimson Armor`
- Summoner (`57.8` · kolaylık `4.0`): `Snapthorn` + `Dynamite Squirrel Staff`, `Hive Staff` · `Bee Armor`
- **Masochist #1:** The Bee's Knees Ranger (`63.8` · `Armored`): `The Bee's Knees` (`Wooden Arrows`) + `Imp Staff`, `Hive Staff` · **`Crimson Armor`** · `Shield of Cthulhu`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Brain of Confusion`, `Worm Scarf`
- **Expert #1:** Star Cannon Ranger (`78.4` · `Warding`): `Star Cannon` (`Fallen Stars`) + `Imp Staff`, `Hive Staff` · **`Crimson Armor`** · `Shield of Cthulhu`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bezoar`, `Bee Enchantment`
- **Classic #1:** Star Cannon Ranger (`83.7` · `Warding/Menacing`): `Star Cannon` (`Fallen Stars`) + `Imp Staff`, `Hive Staff` · **`Crimson Armor`** · `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Obsidian Enchantment`, `Bezoar`, `Lead Enchantment`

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
| 1 | The Bee's Knees Ranger *(Ranged)* | `84.7` Star Cannon Ranger | `82.6` Star Cannon Ranger | `70.3` (Warding · 308 · 42 sn) | `65.2` (Warding · 308 · 54 sn) |
| 2 | Quad-Barrel Shotgun + Imp Hibrit *(Karma)* | `81.9` The Bee's Knees + Imp Hibrit | `79.1` The Bee's Knees + Imp Hibrit | `69.3` (Warding · 280 · 47 sn) | `64.2` (Warding · 280 · 60 sn) |
| 3 | Book of Skulls Mage *(Magic)* | `80.2` | `77.4` | `68.9` (Warding · 270 · 48 sn) | `63.8` (Warding · 270 · 62 sn) |
| 4 | Flamarang Melee *(Melee)* | `78.2` | `76.5` | `65.5` (Warding · 224 · 59 sn) | `59.8` (Warding · 224 · 75 sn) |
| 5 | Spinal Tap + Dynamite Squirrel Summoner *(Summoner)* | `77.6` | `74.1` | `62.0` (Armored · 241 · 54 sn) | `56.2` (Warding · 163 · 102 sn) |

**Eternity #1: The Bee's Knees Ranger** (Ranged) · `70.3` puan · `Warding` · ~308 DPS · ~42 sn

≈ **Yakın seçenekler:** Karma, Magic. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `The Bee's Knees` (`Wooden Arrows`) · **destek:** `Imp Staff`, `Hive Staff`
- **Zırh:** `Crimson Armor`
- **Aksesuarlar (5):** `Shield of Cthulhu`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Bezoar`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Fuzzy Carrot` (`-16.2` puan). Bu bossa yakınken uçan binekten düşersin, yalnız yürüyen binek işe yarar.
- Karma (`69.3` · kolaylık `4.5`): `Quad-Barrel Shotgun` (`Meteor Shot`) + `Imp Staff`, `Hive Staff` · `Crimson Armor`
- Magic (`68.9` · kolaylık `5.0`): `Book of Skulls` + `Imp Staff`, `Hive Staff` · `Crimson Armor`
- Melee (`65.5` · kolaylık `3.5`): `Flamarang` + `Imp Staff`, `Hive Staff` · `Crimson Armor`
- Summoner (`62.0` · kolaylık `3.5`): `Spinal Tap` + `Dynamite Squirrel Staff`, `Hive Staff` · `Bee Armor`
- **Masochist #1:** The Bee's Knees Ranger (`65.2` · `Warding`): `The Bee's Knees` (`Wooden Arrows`) + `Imp Staff`, `Hive Staff` · **`Crimson Armor`** · `Shield of Cthulhu`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Bezoar`, `Worm Scarf`
- **Expert #1:** Star Cannon Ranger (`82.6` · `Warding`): `Star Cannon` (`Fallen Stars`) + `Imp Staff`, `Hive Staff` · **`Necro Armor`** · `Shield of Cthulhu`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bezoar`, `Obsidian Shield`
- **Classic #1:** Star Cannon Ranger (`84.7` · `Warding/Menacing`): `Star Cannon` (`Fallen Stars`) + `Imp Staff`, `Hive Staff` · **`Necro Armor`** · `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Obsidian Enchantment`, `Obsidian Shield`, `Bezoar`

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
| 1 | The Bee's Knees Ranger *(Ranged)* | `80.0` Star Cannon Ranger | `72.7` Star Cannon Ranger | `64.1` (Armored · 310 · 62 sn) | `56.6` (Armored · 321 · 96 sn) |
| 2 | Pew-matic Horn + Imp Hibrit *(Karma)* | `77.1` The Bee's Knees + Imp Hibrit | `69.3` The Bee's Knees + Imp Hibrit | `63.1` (Armored · 282 · 68 sn) | `55.5` (Armored · 292 · 106 sn) |
| 3 | Book of Skulls Mage *(Magic)* | `75.3` | `67.9` | `62.7` (Armored · 272 · 71 sn) | `55.1` (Armored · 282 · 110 sn) |
| 4 | Flamarang Melee *(Melee)* | `72.4` | `65.0` | `58.3` (Armored · 214 · 90 sn) | `50.3` (Armored · 221 · 140 sn) |
| 5 | Spinal Tap + Dynamite Squirrel Summoner *(Summoner)* | `72.6` | `62.5` | `55.3` (Armored · 162 · 119 sn) | `46.9` (Armored · 162 · 191 sn) |

**Eternity #1: The Bee's Knees Ranger** (Ranged) · `64.1` puan · `Armored` · ~310 DPS · ~62 sn

≈ **Yakın seçenekler:** Karma, Magic. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `The Bee's Knees` (`Wooden Arrows`) · **destek:** `Imp Staff`, `Houndius Shootius`
- **Zırh:** `Crimson Armor`
- **Aksesuarlar (5):** `Shield of Cthulhu`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Bezoar`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Honeyed Goggles` (`-13.3` puan).
- Karma (`63.1` · kolaylık `4.5`): `Pew-matic Horn` (`Meteor Shot`) + `Imp Staff`, `Houndius Shootius` · `Crimson Armor`
- Magic (`62.7` · kolaylık `5.0`): `Book of Skulls` + `Imp Staff`, `Houndius Shootius` · `Crimson Armor`
- Melee (`58.3` · kolaylık `4.0`): `Flamarang` + `Imp Staff`, `Houndius Shootius` · `Crimson Armor`
- Summoner (`55.3` · kolaylık `4.0`): `Spinal Tap` + `Dynamite Squirrel Staff`, `Houndius Shootius` · `Crimson Armor`
- **Masochist #1:** The Bee's Knees Ranger (`56.6` · `Armored`): `The Bee's Knees` (`Wooden Arrows`) + `Imp Staff`, `Houndius Shootius` · **`Crimson Armor`** · `Shield of Cthulhu`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Brain of Confusion`, `Worm Scarf`
- **Expert #1:** Star Cannon Ranger (`72.7` · `Warding`): `Star Cannon` (`Fallen Stars`) + `Imp Staff`, `Houndius Shootius` · **`Crimson Armor`** · `Shield of Cthulhu`, `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Bee Enchantment`, `Bezoar`
- **Classic #1:** Star Cannon Ranger (`80.0` · `Warding`): `Star Cannon` (`Fallen Stars`) + `Imp Staff`, `Houndius Shootius` · **`Necro Armor`** · `Terraspark Boots`, `Bundle of Horseshoe Balloons`, `Obsidian Enchantment`, `Obsidian Shield`, `Bezoar`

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

- HP: Classic `8,000` · Expert `11,200` · Eternity `22,400` · Masochist `25,704`
- Savunma: vanilla `6` / Eternity `6` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | The Bee's Knees Ranger *(Ranged)* | `78.3` Star Cannon Ranger | `72.8` Star Cannon Ranger | `57.6` (Armored · 504 · 44 sn) | `52.5` (Armored · 438 · 59 sn) |
| 2 | Quad-Barrel Shotgun + Imp Hibrit *(Karma)* | `76.1` The Bee's Knees + Imp Hibrit | `70.3` The Bee's Knees + Imp Hibrit | `56.9` (Armored · 471 · 48 sn) | `51.7` (Armored · 410 · 63 sn) |
| 3 | Book of Skulls Mage *(Magic)* | `74.9` | `69.1` | `56.4` (Armored · 451 · 50 sn) | `51.1` (Armored · 387 · 66 sn) |
| 4 | Flamarang Melee *(Melee)* | `72.1` | `65.8` | `52.4` (Armored · 386 · 58 sn) | `46.9` (Armored · 327 · 78 sn) |
| 5 | Spinal Tap + Dynamite Squirrel Summoner *(Summoner)* | `71.3` | `64.9` | `51.2` (Armored · 351 · 64 sn) | `45.7` (Armored · 351 · 73 sn) |

**Eternity #1: The Bee's Knees Ranger** (Ranged) · `57.6` puan · `Armored` · ~504 DPS · ~44 sn

≈ **Yakın seçenekler:** Karma, Magic. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `The Bee's Knees` (`Wooden Arrows`) · **destek:** `Imp Staff`, `Houndius Shootius`
- **Zırh:** `Nekomi Armor`
- **Aksesuarlar (5):** `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Biotonic`, `Bee Enchantment`, `Jungle Enchantment`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Honeyed Goggles` (`-7.5` puan).
- Karma (`56.9` · kolaylık `4.5`): `Quad-Barrel Shotgun` (`Meteor Shot`) + `Imp Staff`, `Houndius Shootius` · `Nekomi Armor`
- Magic (`56.4` · kolaylık `5.0`): `Book of Skulls` + `Imp Staff`, `Houndius Shootius` · `Nekomi Armor`
- Melee (`52.4` · kolaylık `4.0`): `Flamarang` + `Imp Staff`, `Houndius Shootius` · `Nekomi Armor`
- Summoner (`51.2` · kolaylık `4.0`): `Spinal Tap` + `Dynamite Squirrel Staff`, `Houndius Shootius` · `Nekomi Armor`
- **Masochist #1:** The Bee's Knees Ranger (`52.5` · `Armored`): `The Bee's Knees` (`Wooden Arrows`) + `Imp Staff`, `Houndius Shootius` · **`Crimson Armor`** · `Zephyrus Boots`, `Bee Enchantment`, `Supreme Deathbringer Fairy`, `Jungle Enchantment`, `Biotonic`, `Meteor Enchantment`
- **Expert #1:** Star Cannon Ranger (`72.8` · `Warding`): `Star Cannon` (`Fallen Stars`) + `Imp Staff`, `Houndius Shootius` · **`Nekomi Armor`** · `Zephyrus Boots`, `Bezoar`, `Jungle Enchantment`, `Bee Enchantment`, `Worm Scarf`
- **Classic #1:** Star Cannon Ranger (`78.3` · `Warding`): `Star Cannon` (`Fallen Stars`) + `Imp Staff`, `Houndius Shootius` · **`Nekomi Armor`** · `Zephyrus Boots`, `Jungle Enchantment`, `Obsidian Enchantment`, `Obsidian Shield`, `Bezoar`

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
| 1 | Cursed Flames Mage *(Magic)* | `82.0` | `78.4` | `80.7` (Warding · 870 · 38 sn) | `77.8` (Warding · 875 · 48 sn) |
| 2 | Fetid Baghnakhs Melee *(Melee)* | `82.9` | `78.7` | `80.3` (Warding · 1018 · 33 sn) | `76.8` Chain Guillotines Melee (Warding · 721 · 59 sn) |
| 3 | Chain Guillotines + Pirate Hibrit *(Karma)* | `81.0` Obsidian Swordfish + Pirate Hibrit | `76.8` Vineslinger + Pirate Hibrit | `78.9` (Warding · 734 · 45 sn) | `76.7` Bananarang + Pirate Hibrit (Warding · 717 · 59 sn) |
| 4 | Titanium Repeater Ranger *(Ranged)* | `82.3` Daedalus Stormbow Ranger | `78.7` Daedalus Stormbow Ranger | `78.6` (Warding · 712 · 46 sn) | `76.6` (Warding · 708 · 60 sn) |
| 5 | Firecracker + Overgrown Key Summoner *(Summoner)* | `78.7` | `73.5` | `75.6` (Warding · 603 · 55 sn) | `72.4` (Warding · 608 · 70 sn) |

**Eternity #1: Cursed Flames Mage** (Magic) · `80.7` puan · `Warding` · ~870 DPS · ~38 sn

≈ **Yakın seçenekler:** Melee, Karma, Ranged. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.0/5` · uzaktan vurur · bu boss uzakta duranı zorlar, nişan ister
- **Silah:** `Cursed Flames` · **destek:** `Pirate Staff`, `Queen Spider Staff`, `Golden Shower`
- **Zırh:** `Adamantite Helmet` + `Adamantite Breastplate` + `Adamantite Leggings`
- **Aksesuarlar (6):** `Bundle of Horseshoe Balloons`, `Zephyrus Boots`, `Star Veil`, `Supreme Deathbringer Fairy`, `Bee Enchantment`, `Ankh Shield`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Scaly Truffle` (`-4.9` puan).
- Melee (`80.3` · kolaylık `3.5`): `Fetid Baghnakhs` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Adamantite Armor`
- Karma (`78.9` · kolaylık `4.0`): `Chain Guillotines` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Adamantite Armor`
- Ranged (`78.6` · kolaylık `4.0`): `Titanium Repeater` (`Holy Arrows`) + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Adamantite Helmet` + `Adamantite Breastplate` + `Adamantite Leggings`
- Summoner (`75.6` · kolaylık `4.0`): `Firecracker` + `Overgrown Key`, `Queen Spider Staff`, `Golden Shower` · `Titanium Mask` + `Forbidden Robes` + `Frost Leggings`
- **Masochist #1:** Cursed Flames Mage (`77.8` · `Warding`): `Cursed Flames` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · **`Adamantite Helmet` + `Adamantite Breastplate` + `Adamantite Leggings`** · `Bundle of Horseshoe Balloons`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Bee Enchantment`, `Biotonic`, `Ankh Shield`, `Star Veil`
- **Expert #1:** Daedalus Stormbow Ranger (`78.7` · `Warding`): `Daedalus Stormbow` (`Holy Arrows`) + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · **`Frost Armor`** · `Bundle of Horseshoe Balloons`, `Zephyrus Boots`, `Shield of Cthulhu`, `Bee Enchantment`, `Ankh Shield`, `Star Veil`
- **Classic #1:** Fetid Baghnakhs Melee (`82.9` · `Menacing`): `Fetid Baghnakhs` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · **`Adamantite Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Berserker's Glove`, `Ankh Shield`, `Star Veil`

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
| 1 | Cursed Flames Mage *(Magic)* | `79.8` | `76.1` | `74.5` (Armored · 996 · 50 sn) | `69.6` (Armored · 996 · 75 sn) |
| 2 | Fetid Baghnakhs Melee *(Melee)* | `80.2` | `76.2` | `72.9` (Armored · 1056 · 47 sn) | `66.4` Chain Guillotines Melee (Armored · 740 · 101 sn) |
| 3 | Meteor Staff + Spider Hibrit *(Karma)* | `78.4` Obsidian Swordfish + Spider Hibrit | `74.4` | `72.9` (Armored · 861 · 58 sn) | `68.0` (Armored · 861 · 87 sn) |
| 4 | Titanium Repeater Ranger *(Ranged)* | `80.2` Daedalus Stormbow Ranger | `76.5` Daedalus Stormbow Ranger | `72.4` (Armored · 819 · 61 sn) | `67.4` (Armored · 819 · 92 sn) |
| 5 | Firecracker + Overgrown Key Summoner *(Summoner)* | `77.0` | `71.8` | `70.1` (Armored · 855 · 58 sn) | `63.2` (Armored · 849 · 88 sn) |

**Eternity #1: Cursed Flames Mage** (Magic) · `74.5` puan · `Armored` · ~996 DPS · ~50 sn

≈ **Yakın seçenekler:** Melee, Karma, Ranged. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `3.5/5` · uzaktan vurur · bu boss uzakta duranı zorlar, nişan ister
- **Silah:** `Cursed Flames` · **destek:** `Spider Staff`, `Queen Spider Staff`, `Golden Shower`
- **Zırh:** `Palladium Armor`
- **Aksesuarlar (6):** `Gelic Wings`, `Zephyrus Boots`, `Star Veil`, `Supreme Deathbringer Fairy`, `Biotonic`, `Jungle Enchantment`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Scaly Truffle` (`-7.7` puan).
- Melee (`72.9` · kolaylık `3.0`): `Fetid Baghnakhs` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Adamantite Armor`
- Karma (`72.9` · kolaylık `3.5`): `Meteor Staff` + `Spider Staff`, `Queen Spider Staff`, `Golden Shower` · `Palladium Armor`
- Ranged (`72.4` · kolaylık `3.5`): `Titanium Repeater` (`Holy Arrows`) + `Spider Staff`, `Queen Spider Staff`, `Golden Shower` · `Palladium Armor`
- Summoner (`70.1` · kolaylık `3.5`): `Firecracker` + `Overgrown Key`, `Queen Spider Staff`, `Golden Shower` · `Spider Armor`
- **Masochist #1:** Cursed Flames Mage (`69.6` · `Armored`): `Cursed Flames` + `Spider Staff`, `Queen Spider Staff`, `Golden Shower` · **`Palladium Armor`** · `Gelic Wings`, `Zephyrus Boots`, `Jungle Enchantment`, `Biotonic`, `Supreme Deathbringer Fairy`, `Star Veil`, `Worm Scarf`
- **Expert #1:** Daedalus Stormbow Ranger (`76.5` · `Warding`): `Daedalus Stormbow` (`Holy Arrows`) + `Spider Staff`, `Queen Spider Staff`, `Golden Shower` · **`Frost Armor`** · `Bundle of Horseshoe Balloons`, `Zephyrus Boots`, `Shield of Cthulhu`, `Bee Enchantment`, `Star Veil`, `Ankh Shield`
- **Classic #1:** Daedalus Stormbow Ranger (`80.2` · `Menacing`): `Daedalus Stormbow` (`Holy Arrows`) + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · **`Frost Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Ankh Shield`, `Star Veil`, `Adamantite Enchantment`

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
| 1 | Naval Rustrifle Ranger *(Ranged)* | `71.9` Daedalus Stormbow Ranger | `68.5` Daedalus Stormbow Ranger | `62.8` (Armored · 678 · 177 sn) | `60.3` (Warding · 691 · 221 sn) |
| 2 | Cursed Flames Mage *(Magic)* | `68.5` | `65.1` | `61.9` (Warding · 566 · 212 sn) | `58.7` (Warding · 635 · 241 sn) |
| 3 | Daedalus Stormbow + Pirate Hibrit *(Karma)* | `69.5` Naval Rustrifle + Pirate Hibrit | `66.4` Naval Rustrifle + Pirate Hibrit | `61.1` (Armored · 568 · 211 sn) | `58.5` (Warding · 586 · 261 sn) |
| 4 | Vineslinger Melee *(Melee)* | `70.4` The Baron's Tusk Melee | `67.0` The Baron's Tusk Melee | `61.0` (Warding · 569 · 211 sn) | `58.0` (Warding · 602 · 254 sn) |
| 5 | Firecracker + Overgrown Key Summoner *(Summoner)* | `63.5` | `59.7` | `51.8` (Armored · 354 · 339 sn) | `43.8` (Armored · 400 · 382 sn) |

**Eternity #1: Naval Rustrifle Ranger** (Ranged) · `62.8` puan · `Armored` · ~678 DPS · ~177 sn

≈ **Yakın seçenekler:** Magic, Karma, Melee. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Naval Rustrifle` (`Ichor Bullets`) · **destek:** `Pirate Staff`, `Queen Spider Staff`
- **Zırh:** `Frost Armor`
- **Aksesuarlar (6):** `Bundle of Horseshoe Balloons`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Ankh Shield`, `Bee Enchantment`, `Star Veil`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Scaly Truffle` (`-5.2` puan).
- Magic (`61.9` · kolaylık `4.5`): `Cursed Flames` + `Pirate Staff`, `Queen Spider Staff` · `Adamantite Helmet` + `Adamantite Breastplate` + `Adamantite Leggings`
- Karma (`61.1` · kolaylık `4.5`): `Daedalus Stormbow` (`Holy Arrows`) + `Pirate Staff`, `Queen Spider Staff` · `Frost Armor`
- Melee (`61.0` · kolaylık `4.0`): `Vineslinger` + `Pirate Staff`, `Queen Spider Staff` · `Adamantite Armor`
- Summoner (`51.8` · kolaylık `4.0`): `Firecracker` + `Overgrown Key`, `Queen Spider Staff` · `Spider Armor`
- **Masochist #1:** Naval Rustrifle Ranger (`60.3` · `Warding`): `Naval Rustrifle` (`Ichor Bullets`) + `Pirate Staff`, `Queen Spider Staff` · **`Titanium Mask` + `Frost Breastplate` + `Orichalcum Leggings`** · `Gelic Wings`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Biotonic`, `Jungle Enchantment`, `Star Veil`, `Dread Shell`
- **Expert #1:** Daedalus Stormbow Ranger (`68.5` · `Warding`): `Daedalus Stormbow` (`Holy Arrows`) + `Pirate Staff`, `Queen Spider Staff` · **`Frost Armor`** · `Bundle of Horseshoe Balloons`, `Zephyrus Boots`, `Shield of Cthulhu`, `Bee Enchantment`, `Star Veil`, `Ankh Shield`
- **Classic #1:** Daedalus Stormbow Ranger (`71.9` · `Menacing`): `Daedalus Stormbow` (`Holy Arrows`) + `Pirate Staff`, `Queen Spider Staff` · **`Frost Armor`** · `Frozen Wings`, `Zephyrus Boots`, `Crystal Assassin Enchantment`, `Star Veil`, `Ankh Shield`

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
| 1 | Naval Rustrifle Ranger *(Ranged)* | `80.2` | `80.2` | `77.3` (Armored · 1066 · 51 sn) | `73.0` (Armored · 1071 · 65 sn) |
| 2 | Cursed Flames Mage *(Magic)* | `79.8` | `79.4` | `76.9` (Armored · 996 · 55 sn) | `72.6` (Armored · 1085 · 64 sn) |
| 3 | Phantom Phoenix + Pirate Hibrit *(Karma)* | `79.6` Daedalus Stormbow + Pirate Hibrit | `79.8` Daedalus Stormbow + Pirate Hibrit | `76.6` (Menacing · 1085 · 50 sn) | `72.7` (Armored · 1050 · 66 sn) |
| 4 | Light Discs Melee *(Melee)* | `79.1` The Baron's Tusk Melee | `79.6` The Baron's Tusk Melee | `76.0` (Menacing · 1022 · 53 sn) | `71.6` (Armored · 965 · 72 sn) |
| 5 | Voltaic Chain + Pirate Summoner *(Summoner)* | `77.8` Voltaic Chain + Overgrown Key Summoner | `77.1` Voltaic Chain + Overgrown Key Summoner | `74.0` (Armored · 780 · 70 sn) | `68.6` Voltaic Chain + Overgrown Key Summoner (Armored · 820 · 85 sn) |

**Eternity #1: Naval Rustrifle Ranger** (Ranged) · `77.3` puan · `Armored` · ~1066 DPS · ~51 sn

≈ **Yakın seçenekler:** Magic, Karma, Melee. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Naval Rustrifle` (`Ichor Bullets`) · **destek:** `Pirate Staff`, `Queen Spider Staff`, `Golden Shower`
- **Zırh:** `Squire's Great Helm` + `Huntress's Jerkin` + `Squire's Greaves`
- **Aksesuarlar (6):** `Gelic Wings`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Ankh Shield`, `Monk Enchantment`, `Star Veil`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Scaly Truffle` (`-6.5` puan).
- Magic (`76.9` · kolaylık `4.5`): `Cursed Flames` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Squire's Great Helm` + `Squire's Plating` + `Apprentice's Trousers`
- Karma (`76.6` · kolaylık `4.5`): `Phantom Phoenix` (`Holy Arrows`) + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Squire Armor`
- Melee (`76.0` · kolaylık `4.5`): `Light Discs` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Squire Armor`
- Summoner (`74.0` · kolaylık `4.0`): `Voltaic Chain` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Squire Armor`
- **Masochist #1:** Naval Rustrifle Ranger (`73.0` · `Armored`): `Naval Rustrifle` (`Ichor Bullets`) + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · **`Squire's Great Helm` + `Huntress's Jerkin` + `Squire's Greaves`** · `Gelic Wings`, `Zephyrus Boots`, `Monk Enchantment`, `Supreme Deathbringer Fairy`, `Biotonic`, `Star Veil`, `Worm Scarf`
- **Expert #1:** Naval Rustrifle Ranger (`80.2` · `Menacing`): `Naval Rustrifle` (`Ichor Bullets`) + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · **`Squire's Great Helm` + `Huntress's Jerkin` + `Squire's Greaves`** · `Frozen Wings`, `Zephyrus Boots`, `Adamantite Enchantment`, `Monk Enchantment`, `Star Veil`, `Ankh Shield`
- **Classic #1:** Naval Rustrifle Ranger (`80.2` · `Menacing`): `Naval Rustrifle` (`Ichor Bullets`) + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · **`Squire's Great Helm` + `Huntress's Jerkin` + `Squire's Greaves`** · `Frozen Wings`, `Zephyrus Boots`, `Adamantite Enchantment`, `Obsidian Enchantment`, `Ankh Shield`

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
| 1 | The Baron's Tusk Melee *(Melee)* | `81.2` | `80.8` | `78.7` (Warding · 1104 · 54 sn) | `77.7` (Warding · 1108 · 69 sn) |
| 2 | Naval Rustrifle Ranger *(Ranged)* | `79.0` Phantom Phoenix Ranger | `78.9` Phantom Phoenix Ranger | `77.7` (Menacing · 1152 · 52 sn) | `76.1` (Warding · 1002 · 76 sn) |
| 3 | Tome of Infinite Wisdom Mage *(Magic)* | `79.2` Cursed Flames Mage | `78.7` Cursed Flames Mage | `77.6` (Menacing · 1131 · 53 sn) | `76.1` (Warding · 978 · 78 sn) |
| 4 | Phantom Phoenix + Pirate Hibrit *(Karma)* | `80.2` Fetid Baghnakhs + Pirate Hibrit | `80.0` Fetid Baghnakhs + Pirate Hibrit | `77.4` (Menacing · 1050 · 57 sn) | `75.9` (Warding · 904 · 85 sn) |
| 5 | Voltaic Chain + Pirate Summoner *(Summoner)* | `77.1` Voltaic Chain + Overgrown Key Summoner | `75.9` Voltaic Chain + Overgrown Key Summoner | `74.7` (Warding/Menacing · 807 · 74 sn) | `73.5` (Warding · 756 · 101 sn) |

**Eternity #1: The Baron's Tusk Melee** (Melee) · `78.7` puan · `Warding` · ~1104 DPS · ~54 sn

≈ **Yakın seçenekler:** Ranged, Magic, Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `3.0/5` · yakından vurur · bossun dibinde durman gerekir, nişan ister
- **En rahat:** Naval Rustrifle Ranger (Ranged) · kolaylık `4.5/5` · `77.7` puan
- **Silah:** `The Baron's Tusk` · **destek:** `Pirate Staff`, `Queen Spider Staff`, `Golden Shower`
- **Zırh:** `Hallowed Mask` + `Squire's Plating` + `Squire's Greaves`
- **Aksesuarlar (6):** `Gelic Wings`, `Zephyrus Boots`, `Star Veil`, `Supreme Deathbringer Fairy`, `Monk Enchantment`, `Ankh Shield`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Scaly Truffle` (`-3.0` puan).
- Ranged (`77.7` · kolaylık `4.5`): `Naval Rustrifle` (`Ichor Bullets`) + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Squire's Great Helm` + `Huntress's Jerkin` + `Squire's Greaves`
- Magic (`77.6` · kolaylık `4.5`): `Tome of Infinite Wisdom` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Squire's Great Helm` + `Squire's Plating` + `Apprentice's Trousers`
- Karma (`77.4` · kolaylık `4.5`): `Phantom Phoenix` (`Holy Arrows`) + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Squire Armor`
- Summoner (`74.7` · kolaylık `4.0`): `Voltaic Chain` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · `Squire Armor`
- **Masochist #1:** The Baron's Tusk Melee (`77.7` · `Warding`): `The Baron's Tusk` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · **`Hallowed Mask` + `Squire's Plating` + `Squire's Greaves`** · `Gelic Wings`, `Zephyrus Boots`, `Supreme Deathbringer Fairy`, `Biotonic`, `Monk Enchantment`, `Reinforced Plating`, `Star Veil` · **En rahat:** Naval Rustrifle Ranger
- **Expert #1:** The Baron's Tusk Melee (`80.8` · `Warding`): `The Baron's Tusk` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · **`Hallowed Mask` + `Squire's Plating` + `Squire's Greaves`** · `Frozen Wings`, `Zephyrus Boots`, `Apprentice's Scarf`, `Lead Enchantment`, `Ankh Shield`, `Obsidian Enchantment` · **En rahat:** Phantom Phoenix Ranger
- **Classic #1:** The Baron's Tusk Melee (`81.2` · `Menacing`): `The Baron's Tusk` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · **`Hallowed Mask` + `Monk's Shirt` + `Squire's Greaves`** · `Frozen Wings`, `Zephyrus Boots`, `Ankh Shield`, `Berserker's Glove`, `Obsidian Enchantment` · **En rahat:** Cursed Flames Mage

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
| 1 | Rainbow Rod Mage *(Magic)* | `74.1` Venom Staff Mage | `69.0` Venom Staff Mage | `74.9` (Armored · 1276 · 75 sn) | `71.1` (Armored · 1309 · 110 sn) |
| 2 | Chlorophyte Shotbow Ranger *(Ranged)* | `74.8` | `70.0` | `74.8` (Armored · 1277 · 75 sn) | `71.0` (Armored · 1315 · 110 sn) |
| 3 | Venom Staff + Spider Hibrit *(Karma)* | `74.2` Fetid Baghnakhs + Pirate Hibrit | `68.9` Naval Rustrifle + Pirate Hibrit | `73.6` (Menacing · 1240 · 77 sn) | `70.3` (Armored · 1108 · 130 sn) |
| 4 | The Baron's Tusk Melee *(Melee)* | `75.1` | `70.0` | `73.5` (Warding · 1235 · 78 sn) | `69.0` Twinrangs Melee (Armored · 995 · 145 sn) |
| 5 | Voltaic Chain + Spider Summoner *(Summoner)* | `71.2` Voltaic Chain + Overgrown Key Summoner | `66.1` Voltaic Chain + Pirate Summoner | `70.5` (Armored · 868 · 111 sn) | `66.5` (Armored · 868 · 166 sn) |

**Eternity #1: Rainbow Rod Mage** (Magic) · `74.9` puan · `Armored` · ~1276 DPS · ~75 sn

≈ **Yakın seçenekler:** Ranged, Karma, Melee. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `3.5/5` · uzaktan vurur · bu boss uzakta duranı zorlar, nişan ister
- **Silah:** `Rainbow Rod` · **destek:** `Spider Staff`, `Queen Spider Staff`, `Golden Shower`
- **Zırh:** `Squire's Great Helm` + `Squire's Plating` + `Apprentice's Trousers`
- **Aksesuarlar (6):** `Butterfly Wings`, `Aeolus Boots`, `Supreme Deathbringer Fairy`, `Star Veil`, `Pure Heart`, `Biotonic`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Scaly Truffle` (`-8.3` puan).
- Ranged (`74.8` · kolaylık `3.5`): `Chlorophyte Shotbow` (`Holy Arrows`) + `Spider Staff`, `Queen Spider Staff`, `Golden Shower` · `Squire's Great Helm` + `Huntress's Jerkin` + `Squire's Greaves`
- Karma (`73.6` · kolaylık `3.5`): `Venom Staff` + `Spider Staff`, `Queen Spider Staff`, `Golden Shower` · `Squire Armor`
- Melee (`73.5` · kolaylık `3.5`): `The Baron's Tusk` + `Spider Staff`, `Queen Spider Staff`, `Golden Shower` · `Hallowed Mask` + `Squire's Plating` + `Squire's Greaves`
- Summoner (`70.5` · kolaylık `4.0`): `Voltaic Chain` + `Spider Staff`, `Queen Spider Staff`, `Golden Shower` · `Squire Armor`
- **Masochist #1:** Rainbow Rod Mage (`71.1` · `Armored`): `Rainbow Rod` + `Spider Staff`, `Queen Spider Staff`, `Golden Shower` · **`Squire's Great Helm` + `Squire's Plating` + `Apprentice's Trousers`** · `Butterfly Wings`, `Aeolus Boots`, `Supreme Deathbringer Fairy`, `Pure Heart`, `Brain of Confusion`, `Biotonic`, `Star Veil`
- **Expert #1:** Chlorophyte Shotbow Ranger (`70.0` · `Warding/Menacing`): `Chlorophyte Shotbow` (`Holy Arrows`) + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · **`Squire's Great Helm` + `Huntress's Jerkin` + `Squire's Greaves`** · `Butterfly Wings`, `Aeolus Boots`, `Shield of Cthulhu`, `Ankh Shield`, `Star Veil`, `Worm Scarf`
- **Classic #1:** The Baron's Tusk Melee (`75.1` · `Menacing`): `The Baron's Tusk` + `Pirate Staff`, `Queen Spider Staff`, `Golden Shower` · **`Monk Armor`** · `Butterfly Wings`, `Aeolus Boots`, `Ankh Shield`, `Monk Enchantment`, `Star Veil`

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
| 1 | Crystalline Congregation Mage *(Magic)* | `79.5` | `78.2` | `65.4` (Warding · 1151 · 73 sn) | `61.1` (Warding · 1151 · 93 sn) |
| 2 | Chlorophyte Shotbow Ranger *(Ranged)* | `79.3` | `78.1` | `65.1` (Warding · 1124 · 75 sn) | `60.9` (Warding · 1124 · 95 sn) |
| 3 | Rainbow Rod + Expixive Hibrit *(Karma)* | `78.9` Lightslinger + Expixive Hibrit | `77.6` Lightslinger + Expixive Hibrit | `64.9` (Warding · 1050 · 80 sn) | `60.8` (Warding · 1236 · 87 sn) |
| 4 | Twinrangs Melee *(Melee)* | `77.6` The Baron's Tusk Melee | `76.1` The Baron's Tusk Melee | `64.4` (Warding · 1059 · 79 sn) | `60.3` (Warding · 1110 · 96 sn) |
| 5 | Voltaic Chain + Expixive Summoner *(Summoner)* | `76.9` Durendal + Expixive Summoner | `74.5` Durendal + Expixive Summoner | `61.9` (Warding · 888 · 95 sn) | `57.4` (Warding · 888 · 121 sn) |

**Eternity #1: Crystalline Congregation Mage** (Magic) · `65.4` puan · `Warding` · ~1151 DPS · ~73 sn

≈ **Yakın seçenekler:** Ranged, Karma, Melee. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `Crystalline Congregation` · **destek:** `Expixive Staff`, `Queen Spider Staff`, `Golden Shower`
- **Zırh:** `Hallowed Mask` + `Squire's Plating` + `Squire's Greaves`
- **Aksesuarlar (6):** `Flame Wings`, `Aeolus Boots`, `Supreme Deathbringer Fairy`, `Pure Heart`, `Biotonic`, `Star Veil`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Scaly Truffle` (`-5.4` puan).
- Ranged (`65.1` · kolaylık `4.5`): `Chlorophyte Shotbow` (`Holy Arrows`) + `Expixive Staff`, `Queen Spider Staff`, `Golden Shower` · `Hallowed Mask` + `Squire's Plating` + `Squire's Greaves`
- Karma (`64.9` · kolaylık `4.5`): `Rainbow Rod` + `Expixive Staff`, `Queen Spider Staff`, `Golden Shower` · `Turtle Armor`
- Melee (`64.4` · kolaylık `5.0`): `Twinrangs` + `Expixive Staff`, `Queen Spider Staff`, `Golden Shower` · `Hallowed Mask` + `Squire's Plating` + `Squire's Greaves`
- Summoner (`61.9` · kolaylık `4.0`): `Voltaic Chain` + `Expixive Staff`, `Queen Spider Staff`, `Golden Shower` · `Hallowed Mask` + `Squire's Plating` + `Squire's Greaves`
- **Masochist #1:** Crystalline Congregation Mage (`61.1` · `Warding`): `Crystalline Congregation` + `Expixive Staff`, `Queen Spider Staff`, `Golden Shower` · **`Hallowed Mask` + `Squire's Plating` + `Squire's Greaves`** · `Flame Wings`, `Aeolus Boots`, `Supreme Deathbringer Fairy`, `Biotonic`, `Pure Heart`, `Star Veil`, `Reinforced Plating`
- **Expert #1:** Crystalline Congregation Mage (`78.2` · `Menacing`): `Crystalline Congregation` + `Expixive Staff`, `Queen Spider Staff`, `Golden Shower` · **`Hallowed Hood` + `Hallowed Plate Mail` + `Hallowed Greaves`** · `Butterfly Wings`, `Aeolus Boots`, `Monk Enchantment`, `Ankh Shield`, `Star Veil`, `Brain of Confusion`
- **Classic #1:** Crystalline Congregation Mage (`79.5` · `Menacing`): `Crystalline Congregation` + `Expixive Staff`, `Queen Spider Staff`, `Golden Shower` · **`Hallowed Hood` + `Hallowed Plate Mail` + `Hallowed Greaves`** · `Butterfly Wings`, `Aeolus Boots`, `Ankh Shield`, `Star Veil`, `Obsidian Enchantment`

**Taktik (Eternity):**

- **Yer:** etrafında daire çiz. Dikenli sarmaşık çıkınca açılıp uzaktan kıvrıl. [G]
- **Dikkat:** yaprak halkası mermini tutar; delici ya da güdümlü silah işini kolaylaştırır. Eternity'de yaprağın taban canı 1150, savunması 30; Masochist'te kesmeye çalışma (9999 can ve savunma). [G][K]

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
| 1 | Scourge of the Corruptor Melee *(Melee)* | `78.4` Terra Blade Melee | `76.5` Terra Blade Melee | `73.0` (Warding · 1967 · 82 sn) | `73.6` (Warding · 1971 · 104 sn) |
| 2 | Terra Blade + Deadly Sphere Hibrit *(Karma)* | `77.3` Scourge of the Corruptor + Deadly Sphere Hibrit | `75.1` Scourge of the Corruptor + Deadly Sphere Hibrit | `70.7` (Warding · 1601 · 100 sn) | `71.7` (Warding · 1656 · 124 sn) |
| 3 | Razorpine Mage *(Magic)* | `76.7` | `73.9` | `70.6` (Armored · 1800 · 89 sn) | `70.4` (Warding · 1570 · 131 sn) |
| 4 | Stake Launcher Ranger *(Ranged)* | `74.7` Snowman Cannon Ranger | `72.3` Snowman Cannon Ranger | `69.5` (Warding/Menacing · 1741 · 92 sn) | `70.4` (Warding · 1574 · 130 sn) |
| 5 | Morning Star + Deadly Sphere Summoner *(Summoner)* | `74.1` | `70.2` | `67.1` (Armored · 1823 · 88 sn) | `66.2` (Armored · 1783 · 115 sn) |

**Eternity #1: Scourge of the Corruptor Melee** (Melee) · `73.0` puan · `Warding` · ~1967 DPS · ~82 sn

≈ **Yakın seçenekler:** Karma, Magic. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `5.0/5` · uzaktan vurur
- **Silah:** `Scourge of the Corruptor` · **destek:** `Deadly Sphere Staff`, `Queen Spider Staff`
- **Zırh:** `Hallowed Mask` + `Squire's Plating` + `Squire's Greaves`
- **Aksesuarlar (6):** `Spooky Wings`, `Star Veil`, `Reinforced Plating`, `Supreme Deathbringer Fairy`, `Pure Heart`, `Biotonic`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Ancient Horn` (`-4.3` puan). Bu bossa yakınken uçan binekten düşersin, yalnız yürüyen binek işe yarar.
- Karma (`70.7` · kolaylık `4.5`): `Terra Blade` + `Deadly Sphere Staff`, `Queen Spider Staff` · `Hallowed Mask` + `Squire's Plating` + `Squire's Greaves`
- Magic (`70.6` · kolaylık `4.5`): `Razorpine` + `Deadly Sphere Staff`, `Queen Spider Staff` · `Hallowed Hood` + `Hallowed Plate Mail` + `Hallowed Greaves`
- Ranged (`69.5` · kolaylık `4.5`): `Stake Launcher` (`Stakes`) + `Deadly Sphere Staff`, `Queen Spider Staff` · `Squire's Great Helm` + `Shroomite Breastplate` + `Squire's Greaves`
- Summoner (`67.1` · kolaylık `4.0`): `Morning Star` + `Deadly Sphere Staff`, `Queen Spider Staff` · `Spooky Armor`
- **Masochist #1:** Scourge of the Corruptor Melee (`73.6` · `Warding`): `Scourge of the Corruptor` + `Deadly Sphere Staff`, `Queen Spider Staff` · **`Hallowed Mask` + `Squire's Plating` + `Squire's Greaves`** · `Spooky Wings`, `Master Ninja Gear`, `Supreme Deathbringer Fairy`, `Reinforced Plating`, `Pure Heart`, `Biotonic`, `Star Veil`
- **Expert #1:** Terra Blade Melee (`76.5` · `Warding`): `Terra Blade` + `Deadly Sphere Staff`, `Queen Spider Staff`, `Golden Shower` · **`Hallowed Mask` + `Monk's Shirt` + `Squire's Greaves`** · `Spooky Wings`, `Master Ninja Gear`, `Fire Gauntlet`, `Ankh Shield`, `Star Veil`, `Berserker's Glove`
- **Classic #1:** Terra Blade Melee (`78.4` · `Menacing`): `Terra Blade` + `Deadly Sphere Staff`, `Queen Spider Staff`, `Golden Shower` · **`Hallowed Mask` + `Monk's Shirt` + `Squire's Greaves`** · `Spooky Wings`, `Master Ninja Gear`, `Fire Gauntlet`, `Ankh Shield`, `Star Veil`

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
| 1 | Influx Waver Melee *(Melee)* | `82.3` | `82.4` | `85.8` (Menacing · 2828 · 26 sn) | `85.4` (Warding · 2788 · 34 sn) |
| 2 | Laser Machinegun Mage *(Magic)* | `83.5` | `83.4` | `85.4` (Menacing · 2863 · 26 sn) | `84.4` (Warding · 2734 · 35 sn) |
| 3 | Scourge of the Corruptor + Deadly Sphere Hibrit *(Karma)* | `81.9` Razorpine + Deadly Sphere Hibrit | `81.7` | `85.3` (Menacing · 2682 · 28 sn) | `84.8` (Warding · 2620 · 36 sn) |
| 4 | Stynger Ranger *(Ranged)* | `79.8` Electrosphere Launcher Ranger | `79.9` Electrosphere Launcher Ranger | `83.5` (Menacing · 2305 · 32 sn) | `82.6` (Warding · 2233 · 43 sn) |
| 5 | Morning Star + Deadly Sphere Summoner *(Summoner)* | `78.6` | `79.2` | `80.3` (Armored · 2002 · 38 sn) | `79.7` (Warding · 1746 · 55 sn) |

**Eternity #1: Influx Waver Melee** (Melee) · `85.8` puan · `Menacing` · ~2828 DPS · ~26 sn

≈ **Yakın seçenekler:** Magic, Karma, Ranged. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Influx Waver` · **destek:** `Deadly Sphere Staff`, `Queen Spider Staff`, `Golden Shower`
- **Zırh:** `Valhalla Knight Armor`
- **Aksesuarlar (6):** `Spooky Wings`, `Star Veil`, `Biotonic`, `Supreme Deathbringer Fairy`, `Shinobi Infiltrator Enchantment`, `Pure Heart`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Witch's Broom` (`-0.4` puan).
- Magic (`85.4` · kolaylık `4.5`): `Laser Machinegun` + `Deadly Sphere Staff`, `Queen Spider Staff`, `Golden Shower` · `Dark Artist's Hat` + `Valhalla Knight's Breastplate` + `Dark Artist's Leggings`
- Karma (`85.3` · kolaylık `5.0`): `Scourge of the Corruptor` + `Deadly Sphere Staff`, `Queen Spider Staff`, `Golden Shower` · `Valhalla Knight Armor`
- Ranged (`83.5` · kolaylık `4.5`): `Stynger` (`Stynger Bolts`) + `Deadly Sphere Staff`, `Queen Spider Staff`, `Golden Shower` · `Valhalla Knight's Helm` + `Valhalla Knight's Breastplate` + `Red Riding Leggings`
- Summoner (`80.3` · kolaylık `4.0`): `Morning Star` + `Deadly Sphere Staff`, `Queen Spider Staff`, `Golden Shower` · `Spooky Armor`
- **Masochist #1:** Influx Waver Melee (`85.4` · `Warding`): `Influx Waver` + `Deadly Sphere Staff`, `Queen Spider Staff`, `Golden Shower` · **`Valhalla Knight Armor`** · `Spooky Wings`, `Master Ninja Gear`, `Supreme Deathbringer Fairy`, `Pure Heart`, `Sparkling Adoration`, `Biotonic`, `Star Veil`
- **Expert #1:** Laser Machinegun Mage (`83.4` · `Warding`): `Laser Machinegun` + `Deadly Sphere Staff`, `Flameburst Staff`, `Golden Shower` · **`Spectre Mask` + `Valhalla Knight's Breastplate` + `Dark Artist's Leggings`** · `Spooky Wings`, `Valhalla Knight Enchantment`, `Ankh Shield`, `Celestial Shell`, `Star Veil`, `Adamantite Enchantment` · binek `Witch's Broom`
- **Classic #1:** Laser Machinegun Mage (`83.5` · `Menacing`): `Laser Machinegun` + `Deadly Sphere Staff`, `Flameburst Staff`, `Golden Shower` · **`Spectre Mask` + `Valhalla Knight's Breastplate` + `Dark Artist's Leggings`** · `Spooky Wings`, `Valhalla Knight Enchantment`, `Ankh Shield`, `Adamantite Enchantment`, `Star Veil` · binek `Cosmic Car Key`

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
| 1 | Influx Waver Melee *(Melee)* | `76.5` | `75.8` | `74.4` (Armored · 2413 · 59 sn) | `70.8` (Armored · 1874 · 97 sn) |
| 2 | Scourge of the Corruptor + Deadly Sphere Hibrit *(Karma)* | `76.9` Razorpine + Deadly Sphere Hibrit | `76.7` Razorpine + Deadly Sphere Hibrit | `73.7` (Armored · 2278 · 63 sn) | `70.1` (Armored · 1767 · 103 sn) |
| 3 | Laser Machinegun Mage *(Magic)* | `78.0` | `77.8` | `72.0` (Armored · 2514 · 57 sn) | `67.4` (Armored · 1972 · 92 sn) |
| 4 | Xenopopper Ranger *(Ranged)* | `75.7` Aerial Bane Ranger | `74.6` Aerial Bane Ranger | `71.7` (Armored · 1952 · 73 sn) | `66.4` (Armored · 2062 · 88 sn) |
| 5 | Morning Star + Deadly Sphere Summoner *(Summoner)* | `73.0` Morning Star + Expixive Summoner | `71.8` Morning Star + Expixive Summoner | `66.5` (Armored · 1369 · 104 sn) | `60.8` (Armored · 1479 · 123 sn) |

**Eternity #1: Influx Waver Melee** (Melee) · `74.4` puan · `Armored` · ~2413 DPS · ~59 sn

≈ **Yakın seçenekler:** Karma, Magic, Ranged. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Influx Waver` · **destek:** `Deadly Sphere Staff`, `Queen Spider Staff`, `Betsy's Wrath`
- **Zırh:** `Valhalla Knight's Helm` + `Squire's Plating` + `Valhalla Knight's Greaves`
- **Aksesuarlar (6):** `Betsy's Wings`, `Master Ninja Gear`, `Supreme Deathbringer Fairy`, `Star Veil`, `Pure Heart`, `Biotonic`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Witch's Broom` (`-3.5` puan).
- Karma (`73.7` · kolaylık `5.0`): `Scourge of the Corruptor` + `Deadly Sphere Staff`, `Queen Spider Staff`, `Betsy's Wrath` · `Valhalla Knight's Helm` + `Squire's Plating` + `Valhalla Knight's Greaves`
- Magic (`72.0` · kolaylık `4.5`): `Laser Machinegun` + `Deadly Sphere Staff`, `Queen Spider Staff`, `Betsy's Wrath` · `Dark Artist Armor`
- Ranged (`71.7` · kolaylık `4.5`): `Xenopopper` (`Ichor Bullets`) + `Deadly Sphere Staff`, `Queen Spider Staff`, `Betsy's Wrath` · `Valhalla Knight's Helm` + `Red Riding Dress` + `Valhalla Knight's Greaves`
- Summoner (`66.5` · kolaylık `3.5`): `Morning Star` + `Deadly Sphere Staff`, `Queen Spider Staff`, `Betsy's Wrath` · `Valhalla Knight Armor`
- **Masochist #1:** Influx Waver Melee (`70.8` · `Armored`): `Influx Waver` + `Deadly Sphere Staff`, `Queen Spider Staff`, `Betsy's Wrath` · **`Beetle Armor`** · `Betsy's Wings`, `Pure Heart`, `Supreme Deathbringer Fairy`, `Star Veil`, `Biotonic`, `Devilshield`, `Shinobi Infiltrator Enchantment`
- **Expert #1:** Laser Machinegun Mage (`77.8` · `Menacing`): `Laser Machinegun` + `Deadly Sphere Staff`, `Queen Spider Staff`, `Betsy's Wrath` · **`Dark Artist's Hat` + `Valhalla Knight's Breastplate` + `Dark Artist's Leggings`** · `Betsy's Wings`, `Valhalla Knight Enchantment`, `Star Veil`, `Ankh Shield`, `Devilshield`, `Worm Scarf` · binek `Witch's Broom`
- **Classic #1:** Laser Machinegun Mage (`78.0` · `Menacing`): `Laser Machinegun` + `Deadly Sphere Staff`, `Queen Spider Staff`, `Betsy's Wrath` · **`Dark Artist Armor`** · `Betsy's Wings`, `Master Ninja Gear`, `Ankh Shield`, `Star Veil`, `Devilshield`

**Taktik (Eternity):**

- **Yer:** okyanusta çok büyük bir daire çiz; uzakta durmanın cezası yok. [G]
- **Kaçış:** can azalınca sıra hep aynı: bir dash, iki dash, üç hızlı dash. [G]

**Kestikten sonra (Eternity):**

- **Al:** `Mutant Antibodies`. Elindeki silahın sınıfına +%25 hasar verir, hemen tak. `Shrimpy Truffle`'a binersen onu hep tam hızda tutar ve +%15 hasar daha gelir; kanat, bot ve normal dash slotlarını o zaman başka eşyaya ayır (`Supreme Deathbringer Fairy` kalsın, onun dash'i binekte de çalışır). `Mutant's Credit Card`'ı da kullan, `Mutant` %30 daha ucuz satar.
- **Al:** Magic isen `Razorblade Typhoon`, Ranged isen `Tsunami` gelene kadar tekrar kes.
- **Sıradaki, Empress of Light:** gece Hallow'da `Prismatic Lacewing` yakala ve öldür. Gündüze sarkarsa çok daha sert vurur.

### #22. Empress of Light *(HM, Late HM)*

- HP: Classic `70,000` · Expert `98,000` · Eternity `127,400` · Masochist `162,435`
- Savunma: vanilla `55` / Eternity `55` · DR: `0%` / `20%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Bubble Gun Mage *(Magic)* | `79.9` | `79.5` | `81.9` (Armored · 3201 · 40 sn) | `79.2` (Armored · 3002 · 54 sn) |
| 2 | Influx Waver Melee *(Melee)* | `77.9` Flairon Melee | `77.8` Flairon Melee | `79.7` (Armored · 2725 · 47 sn) | `77.2` (Armored · 2474 · 66 sn) |
| 3 | Tsunami Ranger *(Ranged)* | `77.6` | `76.9` | `79.7` (Armored · 2892 · 44 sn) | `77.0` (Armored · 2540 · 64 sn) |
| 4 | Flairon + Tempest Hibrit *(Karma)* | `78.7` Laser Machinegun + Deadly Sphere Hibrit | `78.4` Laser Machinegun + Deadly Sphere Hibrit | `77.9` (Armored · 2285 · 56 sn) | `75.1` (Armored · 2046 · 79 sn) |
| 5 | Morning Star + Deadly Sphere Summoner *(Summoner)* | `72.8` | `72.9` | `72.9` (Armored · 1568 · 81 sn) | `69.6` (Armored · 1369 · 119 sn) |

**Eternity #1: Bubble Gun Mage** (Magic) · `81.9` puan · `Armored` · ~3201 DPS · ~40 sn

≈ **Yakın seçenekler:** Melee, Ranged. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Bubble Gun` · **destek:** `Tempest Staff`, `Flameburst Staff`, `Betsy's Wrath`
- **Zırh:** `Spectre Mask` + `Valhalla Knight's Breastplate` + `Dark Artist's Leggings`
- **Aksesuarlar (6):** `Mutant Antibodies`, `Brain of Confusion`, `Supreme Deathbringer Fairy`, `Star Veil`, `Biotonic`, `Pure Heart`
- **Binek:** bin, yayadan iyi: `Shrimpy Truffle` (`+2.4` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Melee (`79.7` · kolaylık `4.5`): `Influx Waver` + `Tempest Staff`, `Flameburst Staff`, `Betsy's Wrath` · `Valhalla Knight Armor`
- Ranged (`79.7` · kolaylık `4.5`): `Tsunami` (`Holy Arrows`) + `Tempest Staff`, `Flameburst Staff`, `Betsy's Wrath` · `Valhalla Knight's Helm` + `Valhalla Knight's Breastplate` + `Red Riding Leggings`
- Karma (`77.9` · kolaylık `5.0`): `Flairon` + `Tempest Staff`, `Flameburst Staff`, `Betsy's Wrath` · `Valhalla Knight Armor`
- Summoner (`72.9` · kolaylık `4.0`): `Morning Star` + `Deadly Sphere Staff`, `Queen Spider Staff`, `Betsy's Wrath` · `Valhalla Knight Armor`
- **Masochist #1:** Bubble Gun Mage (`79.2` · `Armored`): `Bubble Gun` + `Deadly Sphere Staff`, `Queen Spider Staff`, `Betsy's Wrath` · **`Squire's Great Helm` + `Valhalla Knight's Breastplate` + `Dark Artist's Leggings`** · `Mutant Antibodies`, `Pure Heart`, `Supreme Deathbringer Fairy`, `Star Veil`, `Biotonic`, `Brain of Confusion`, `Devilshield` · binek `Shrimpy Truffle`
- **Expert #1:** Bubble Gun Mage (`79.5` · `Warding/Menacing`): `Bubble Gun` + `Deadly Sphere Staff`, `Queen Spider Staff`, `Betsy's Wrath` · **`Spectre Mask` + `Valhalla Knight's Breastplate` + `Dark Artist's Leggings`** · `Fishron Wings`, `Valhalla Knight Enchantment`, `Star Veil`, `Ankh Shield`, `Devilshield`, `Celestial Shell` · binek `Witch's Broom`
- **Classic #1:** Bubble Gun Mage (`79.9` · `Menacing`): `Bubble Gun` + `Deadly Sphere Staff`, `Queen Spider Staff`, `Betsy's Wrath` · **`Spectre Mask` + `Valhalla Knight's Breastplate` + `Dark Artist's Leggings`** · `Fishron Wings`, `Master Ninja Gear`, `Ankh Shield`, `Star Veil`, `Adamantite Enchantment`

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
| 1 | Bubble Gun Mage *(Magic)* | `83.1` | `81.7` | `75.5` (Armored · 3564 · 31 sn) | `70.7` (Armored · 3330 · 43 sn) |
| 2 | Influx Waver Melee *(Melee)* | `81.5` | `80.1` | `74.0` (Armored · 2700 · 42 sn) | `69.6` (Armored · 2271 · 63 sn) |
| 3 | Tsunami Ranger *(Ranged)* | `81.6` | `80.4` | `73.9` (Armored · 3377 · 33 sn) | `69.6` (Armored · 3018 · 47 sn) |
| 4 | Stellar Tune + Terraprisma Hibrit *(Karma)* | `82.1` Laser Machinegun + Terraprisma Hibrit | `80.6` Laser Machinegun + Terraprisma Hibrit | `73.4` (Armored · 2212 · 51 sn) | `69.7` (Armored · 2212 · 65 sn) |
| 5 | Kaleidoscope + Terraprisma Summoner *(Summoner)* | `80.9` | `79.1` | `69.6` (Armored · 2825 · 40 sn) | `64.1` (Armored · 1773 · 80 sn) |

**Eternity #1: Bubble Gun Mage** (Magic) · `75.5` puan · `Armored` · ~3564 DPS · ~31 sn

≈ **Yakın seçenekler:** Melee, Ranged, Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Bubble Gun` · **destek:** `Terraprisma`, `Flameburst Staff`
- **Zırh:** `Spectre Mask` + `Beetle Shell` + `Dark Artist's Leggings`
- **Aksesuarlar (6):** `Mutant Antibodies`, `Biotonic`, `Supreme Deathbringer Fairy`, `Pure Heart`, `Precision Seal`, `Star Veil`
- **Binek:** bin, yayadan iyi: `Shrimpy Truffle` (`+4.0` puan). Sütun saldırısı değerse binekten düşersin. `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Melee (`74.0` · kolaylık `4.5`): `Influx Waver` + `Terraprisma`, `Flameburst Staff` · `Hallowed Mask` + `Beetle Shell` + `Valhalla Knight's Greaves`
- Ranged (`73.9` · kolaylık `4.5`): `Tsunami` (`Holy Arrows`) + `Terraprisma`, `Flameburst Staff` · `Red Riding Armor`
- Karma (`73.4` · kolaylık `4.5`): `Stellar Tune` + `Terraprisma`, `Flameburst Staff` · `Beetle Armor`
- Summoner (`69.6` · kolaylık `4.0`): `Kaleidoscope` + `Terraprisma`, `Queen Spider Staff` · `Spooky Armor`
- **Masochist #1:** Bubble Gun Mage (`70.7` · `Armored`): `Bubble Gun` + `Terraprisma`, `Flameburst Staff` · **`Spectre Mask` + `Beetle Shell` + `Dark Artist's Leggings`** · `Mutant Antibodies`, `Star Veil`, `Reinforced Plating`, `Precision Seal`, `Biotonic`, `Supreme Deathbringer Fairy`, `Devilshield` · binek `Shrimpy Truffle`
- **Expert #1:** Bubble Gun Mage (`81.7` · `Menacing`): `Bubble Gun` + `Terraprisma`, `Flameburst Staff` · **`Dark Artist Armor`** · `Empress Wings`, `Master Ninja Gear`, `Ankh Shield`, `Star Veil`, `Devilshield`, `Adamantite Enchantment`
- **Classic #1:** Bubble Gun Mage (`83.1` · `Menacing`): `Bubble Gun` + `Terraprisma`, `Flameburst Staff` · **`Dark Artist Armor`** · `Empress Wings`, `Shinobi Infiltrator Enchantment`, `Ankh Shield`, `Adamantite Enchantment`, `Star Veil`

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
| 1 | 4 Sınıf Rotasyonu *(Karma)* | `79.0` | `73.6` | `62.6` (Armored · 8588 · 54 sn) | `57.4` (Armored · 8588 · 70 sn) |
| 2 | Phantasm Ranger *(Ranged)* | `79.8` | `74.5` | `62.5` (Armored · 8165 · 57 sn) | `56.5` (Armored · 8135 · 73 sn) |
| 3 | Bubble Gun Mage *(Magic)* | `78.6` Nebula Arcanum Mage | `73.3` Nebula Arcanum Mage | `62.4` (Armored · 5392 · 87 sn) | `56.5` (Armored · 5359 · 111 sn) |
| 4 | Influx Waver Melee *(Melee)* | `76.4` Flairon Melee | `72.1` Flairon Melee | `60.7` (Armored · 4622 · 101 sn) | `54.8` (Armored · 4592 · 130 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `78.4` | `72.2` | `55.1` (Armored · 3742 · 125 sn) | `49.1` (Armored · 3612 · 165 sn) |

**Eternity #1: 4 Sınıf Rotasyonu** (Karma) · `62.6` puan · `Armored` · ~8588 DPS · ~54 sn

≈ **Yakın seçenekler:** Ranged, Magic, Melee. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `2.0/5` · orta menzil · biraz yaklaşman gerekir, 4 silah arasında geçiş, nişan ister, ~5 vuruşta ölürsün
- **En rahat:** Bubble Gun Mage (Magic) · kolaylık `4.5/5` · `62.4` puan
- **Silah:** `Influx Waver` + `Phantasm` (`Holy Arrows`) + `Bubble Gun` + `Kaleidoscope` · **destek:** `Stardust Dragon Staff`, `Queen Spider Staff`, `Betsy's Wrath`
- **Zırh:** `Gaia Offense Armor`
- **Aksesuarlar (7):** `Empress Wings`, `Pure Heart`, `Star Veil`, `Precision Seal`, `Biotonic`, `Supreme Deathbringer Fairy`, `Shinobi Infiltrator Enchantment`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Shrimpy Truffle` (`+0.4` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Ranged (`62.5` · kolaylık `4.0`): `Phantasm` (`Holy Arrows`) + `Stardust Dragon Staff`, `Queen Spider Staff`, `Betsy's Wrath` · `Gaia Offense Armor`
- Magic (`62.4` · kolaylık `4.5`): `Bubble Gun` + `Stardust Dragon Staff`, `Flameburst Staff`, `Betsy's Wrath` · `Spectre Mask` + `Gaia Plate` + `Dark Artist's Leggings`
- Melee (`60.7` · kolaylık `4.5`): `Influx Waver` + `Stardust Dragon Staff`, `Queen Spider Staff`, `Betsy's Wrath` · `Shinobi Infiltrator's Helmet` + `Gaia Plate` + `Valhalla Knight's Greaves`
- Summoner (`55.1` · kolaylık `4.0`): `Kaleidoscope` + `Stardust Dragon Staff`, `Queen Spider Staff`, `Betsy's Wrath` · `Spooky Armor`
- **Masochist #1:** 4 Sınıf Rotasyonu (`57.4` · `Armored`): `Influx Waver` + `Phantasm` (`Holy Arrows`) + `Bubble Gun` + `Kaleidoscope` + `Stardust Dragon Staff`, `Queen Spider Staff`, `Betsy's Wrath` · **`Gaia Offense Armor`** · `Spooky Wings`, `Pure Heart`, `Star Veil`, `Precision Seal`, `Biotonic`, `Supreme Deathbringer Fairy`, `Worm Scarf`, `Shinobi Infiltrator Enchantment` · **En rahat:** Bubble Gun Mage
- **Expert #1:** Phantasm Ranger (`74.5` · `Menacing`): `Phantasm` (`Holy Arrows`) + `Stardust Dragon Staff`, `Queen Spider Staff`, `Betsy's Wrath` · **`Gaia Armor`** · `Empress Wings`, `Master Ninja Gear`, `Ankh Shield`, `Devilshield`, `Worm Scarf`, `Star Veil` · **En rahat:** Flairon Melee
- **Classic #1:** Phantasm Ranger (`79.8` · `Menacing`): `Phantasm` (`Holy Arrows`) + `Stardust Dragon Staff`, `Queen Spider Staff`, `Betsy's Wrath` · **`Gaia Offense Armor`** · `Empress Wings`, `Master Ninja Gear`, `Ankh Shield`, `Star Veil`, `Adamantite Enchantment`

**Taktik (Eternity):**

- **Sıra:** çağırdığı sınıfın silahı +%75 vurur, ama tek silahla da kesilir. [K]
- **Kaçış:** gözlerin bakışı hangi saldırının geleceğini belli eder; ışından önce oraya bak. [G]

**Kestikten sonra (Eternity):**

- **Al:** `Chalice of the Moon` (envanterde de çalışır) ve 150 `Luminite`.
- **İlk iş:** 25 `Luminite Bar` ile `Luminite Omniforge`. Force'lar ve sınıf Soul'ları burada yapılır.
- **Yap:** kendi sınıfının Soul'u ve `Colossus Soul`; sütun zırhını da burada tamamla.
- **Yap:** `Miss Drakovi's Fishing Pole` (Champion'ların çoğunda Ranger'ın en iyi silahı): `Golden Fishing Rod` + `Obsidian Swordfish` + `Toxikarp` + `Crystal Serpent` + `Zephyr Fish` + 200 `Bone` + 30 `Soul of Night` + 5 `Luminite Bar`, `Luminite Omniforge`'da. Malzemesi bol balık tutma ister; `Zephyr Fish` çıkmazsa `Celebration Mk2` yakın sonuç verir.
- **Yap:** `Mark of the Master`. `Chalice of the Moon` tarifte harcanır ama etkisi kalır.
- **Sıradaki, 8 Champion:** `Ancient Manipulator`'da `Sigil of Champions` yap. Hangi biyomda kullanırsan oranın Champion'ı gelir.

### #25. Champion of Timber *(Post-ML, Champion #1)*

- HP: Classic `100,000` · Expert `400,000` · Eternity `400,000` · Masochist `600,000`
- Savunma: vanilla `50` / Eternity `50` · DR: `0%` / `0%`

| Sıra | Build | Classic | Expert | Eternity (reforge · DPS · süre) | Masochist (reforge · DPS · süre) |
| :-: | :--- | :-: | :-: | :--- | :--- |
| 1 | Miss Drakovi's Fishing Pole Ranger *(Ranged)* | `86.2` | `89.6` | `90.4` (Armored · 17177 · 23 sn) | `89.0` (Armored · 17129 · 35 sn) |
| 2 | Terrarian Melee *(Melee)* | `86.0` | `88.4` | `90.1` (Lucky/Menacing · 14909 · 27 sn) | `89.4` (Lucky/Menacing · 15276 · 39 sn) |
| 3 | Miss Drakovi's Fishing Pole + Stardust Dragon Hibrit *(Karma)* | `85.8` | `88.0` | `89.4` (Menacing · 14804 · 27 sn) | `88.4` (Lucky/Menacing · 13399 · 45 sn) |
| 4 | Last Prism Mage *(Magic)* | `86.3` | `89.5` | `88.6` (Armored · 13389 · 30 sn) | `87.9` (Armored · 13157 · 46 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `85.5` | `88.0` | `88.0` (Armored · 13216 · 30 sn) | `86.5` (Armored · 12227 · 49 sn) |

**Eternity #1: Miss Drakovi's Fishing Pole Ranger** (Ranged) · `90.4` puan · `Armored` · ~17177 DPS · ~23 sn

≈ **Yakın seçenekler:** Melee, Karma, Magic. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) · **destek:** `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Gaia Offense Armor`
- **Aksesuarlar (7):** `Force of Life`, `Mark of the Master`, `Colossus Soul`, `Force of Earth`, `Supersonic Soul`, `Sparkling Adoration`, `Force of Nature`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Shrimpy Truffle` (`-0.4` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Melee (`90.1` · kolaylık `4.5`): `Terrarian` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Solar Flare Armor`
- Karma (`89.4` · kolaylık `4.5`): `Miss Drakovi's Fishing Pole - Melee` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Valhalla Knight Armor`
- Magic (`88.6` · kolaylık `4.5`): `Last Prism` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Offense Armor`
- Summoner (`88.0` · kolaylık `4.0`): `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** Terrarian Melee (`89.4` · `Lucky/Menacing`): `Terrarian` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Solar Flare Armor`** · `Mark of the Master`, `Colossus Soul`, `Force of Nature`, `Supersonic Soul`, `Berserker's Soul`, `Sparkling Adoration`, `Force of Earth`, `Force of Life`
- **Expert #1:** Miss Drakovi's Fishing Pole Ranger (`89.6` · `Menacing`): `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Red Riding Hood` + `Gaia Plate` + `Stardust Leggings`** · `Force of Will`, `Force of Life`, `Colossus Soul`, `Force of Earth`, `Worm Scarf`, `Solar Enchantment` · binek `Witch's Broom`
- **Classic #1:** Last Prism Mage (`86.3` · `Menacing`): `Last Prism` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Dark Artist's Hat` + `Gaia Plate` + `Stardust Leggings`** · `Force of Will`, `Ankh Shield`, `Force of Spirit`, `Star Veil`, `Conjurist's Soul` · binek `Cosmic Car Key`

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
| 1 | Terrarian Melee *(Melee)* | `85.9` | `91.1` | `91.9` (Lucky/Menacing · 14212 · 16 sn) | `91.1` (Armored · 12630 · 27 sn) |
| 2 | Miss Drakovi's Fishing Pole Ranger *(Ranged)* | `85.6` | `91.6` | `91.6` (Armored · 15968 · 14 sn) | `90.1` (Armored · 11919 · 29 sn) |
| 3 | Miss Drakovi's Fishing Pole + Big Brain Buster Hibrit *(Karma)* | `85.5` Miss Drakovi's Fishing Pole + Stardust Dragon Hibrit | `90.7` Miss Drakovi's Fishing Pole + Stardust Dragon Hibrit | `91.2` (Lucky/Menacing · 11880 · 19 sn) | `90.4` (Armored · 11264 · 31 sn) |
| 4 | Last Prism Mage *(Magic)* | `85.4` | `91.5` | `89.8` (Armored · 10746 · 21 sn) | `89.2` Twilight Compendium Mage (Armored · 10000 · 34 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `83.7` | `90.4` | `88.9` (Armored · 9566 · 24 sn) | `88.0` (Armored · 9484 · 36 sn) |

**Eternity #1: Terrarian Melee** (Melee) · `91.9` puan · `Lucky/Menacing` · ~14212 DPS · ~16 sn

≈ **Yakın seçenekler:** Ranged, Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Terrarian` · **destek:** `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Solar Flare Armor`
- **Aksesuarlar (7):** `Force of Life`, `Mark of the Master`, `Colossus Soul`, `Sparkling Adoration`, `Supersonic Soul`, `Force of Nature`, `Berserker's Soul`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Shrimpy Truffle` (`-0.2` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Ranged (`91.6` · kolaylık `4.5`): `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Offense Armor`
- Karma (`91.2` · kolaylık `4.5`): `Miss Drakovi's Fishing Pole - Melee` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Solar Flare Armor`
- Magic (`89.8` · kolaylık `4.5`): `Last Prism` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Offense Armor`
- Summoner (`88.9` · kolaylık `4.0`): `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** Terrarian Melee (`91.1` · `Armored`): `Terrarian` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Solar Flare Armor`** · `Mark of the Master`, `Colossus Soul`, `Force of Nature`, `Supersonic Soul`, `Berserker's Soul`, `Sparkling Adoration`, `Force of Earth`, `Force of Life`
- **Expert #1:** Miss Drakovi's Fishing Pole Ranger (`91.6` · `Menacing`): `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Red Riding Hood` + `Gaia Plate` + `Stardust Leggings`** · `Force of Will`, `Force of Life`, `Colossus Soul`, `Force of Earth`, `Worm Scarf`, `Devilshield` · binek `Witch's Broom`
- **Classic #1:** Terrarian Melee (`85.9` · `Menacing`): `Terrarian` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Solar Flare Armor`** · `Force of Nature`, `Ankh Shield`, `Force of Will`, `Star Veil`, `Solar Enchantment` · binek `Cosmic Car Key`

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
| 1 | Miss Drakovi's Fishing Pole Ranger *(Ranged)* | `78.1` | `84.6` | `85.2` (Armored · 15968 · 40 sn) | `83.0` (Armored · 15723 · 61 sn) |
| 2 | Terrarian Melee *(Melee)* | `77.7` | `83.4` | `85.1` (Lucky/Menacing · 14212 · 45 sn) | `83.9` (Armored · 13430 · 72 sn) |
| 3 | Miss Drakovi's Fishing Pole + Big Brain Buster Hibrit *(Karma)* | `77.4` Miss Drakovi's Fishing Pole + Stardust Dragon Hibrit | `82.7` Miss Drakovi's Fishing Pole + Stardust Dragon Hibrit | `83.8` (Lucky · 12455 · 51 sn) | `82.8` (Lucky/Menacing · 12208 · 79 sn) |
| 4 | Last Prism Mage *(Magic)* | `77.8` | `84.4` | `82.2` (Armored · 11646 · 55 sn) | `81.2` Twilight Compendium Mage (Armored · 10678 · 90 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `76.5` | `82.4` | `80.7` (Armored · 10316 · 62 sn) | `79.8` (Armored · 9800 · 98 sn) |

**Eternity #1: Miss Drakovi's Fishing Pole Ranger** (Ranged) · `85.2` puan · `Armored` · ~15968 DPS · ~40 sn

≈ **Yakın seçenekler:** Melee, Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) · **destek:** `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Gaia Offense Armor`
- **Aksesuarlar (7):** `Mark of the Master`, `Force of Life`, `Colossus Soul`, `Force of Earth`, `Supersonic Soul`, `Sparkling Adoration`, `Force of Nature`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Shrimpy Truffle` (`-0.7` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Melee (`85.1` · kolaylık `4.5`): `Terrarian` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Solar Flare Armor`
- Karma (`83.8` · kolaylık `4.5`): `Miss Drakovi's Fishing Pole - Melee` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Solar Flare Armor`
- Magic (`82.2` · kolaylık `4.5`): `Last Prism` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Offense Armor`
- Summoner (`80.7` · kolaylık `4.0`): `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** Terrarian Melee (`83.9` · `Armored`): `Terrarian` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Solar Flare Armor`** · `Mark of the Master`, `Colossus Soul`, `Force of Nature`, `Supersonic Soul`, `Berserker's Soul`, `Sparkling Adoration`, `Solar Enchantment`, `Force of Life`
- **Expert #1:** Miss Drakovi's Fishing Pole Ranger (`84.6` · `Menacing`): `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Red Riding Hood` + `Gaia Plate` + `Stardust Leggings`** · `Force of Will`, `Force of Life`, `Colossus Soul`, `Force of Earth`, `Worm Scarf`, `Solar Enchantment` · binek `Witch's Broom`
- **Classic #1:** Miss Drakovi's Fishing Pole Ranger (`78.1` · `Menacing`): `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Valhalla Knight's Helm` + `Valhalla Knight's Breastplate` + `Stardust Leggings`** · `Force of Will`, `Ankh Shield`, `Force of Earth`, `Star Veil`, `Force of Nature` · binek `Cosmic Car Key`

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
| 1 | Miss Drakovi's Fishing Pole Ranger *(Ranged)* | `78.6` | `84.0` | `85.6` (Lucky · 17541 · 46 sn) | `84.2` (Armored · 16326 · 74 sn) |
| 2 | Terrarian Melee *(Melee)* | `78.8` | `82.6` | `85.1` (Lucky/Menacing · 13839 · 58 sn) | `84.7` (Lucky/Menacing · 14994 · 80 sn) |
| 3 | Miss Drakovi's Fishing Pole + Big Brain Buster Hibrit *(Karma)* | `78.5` Miss Drakovi's Fishing Pole + Stardust Dragon Hibrit | `81.8` Miss Drakovi's Fishing Pole + Stardust Dragon Hibrit | `83.9` (Menacing · 12988 · 62 sn) | `83.5` (Lucky/Menacing · 13300 · 90 sn) |
| 4 | Twilight Compendium Mage *(Magic)* | `78.4` Last Prism Mage | `83.7` Last Prism Mage | `82.7` (Menacing · 11663 · 69 sn) | `81.8` (Armored · 11259 · 107 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `77.5` | `81.8` | `80.1` (Menacing · 10178 · 79 sn) | `79.7` (Armored · 9472 · 127 sn) |

**Eternity #1: Miss Drakovi's Fishing Pole Ranger** (Ranged) · `85.6` puan · `Lucky` · ~17541 DPS · ~46 sn

≈ **Yakın seçenekler:** Melee, Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.0/5` · uzaktan vurur · bu boss uzakta duranı zorlar, nişan ister
- **Silah:** `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) · **destek:** `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Gaia Offense Armor`
- **Aksesuarlar (7):** `Colossus Soul`, `Force of Life`, `Mark of the Master`, `Force of Earth`, `Supersonic Soul`, `Sparkling Adoration`, `Force of Nature`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Shrimpy Truffle` (`-0.4` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Melee (`85.1` · kolaylık `4.0`): `Terrarian` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Solar Flare Armor`
- Karma (`83.9` · kolaylık `4.0`): `Miss Drakovi's Fishing Pole - Melee` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Valhalla Knight Armor`
- Magic (`82.7` · kolaylık `4.5`): `Twilight Compendium` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Dark Artist's Hat` + `Gaia Plate` + `Dark Artist's Leggings`
- Summoner (`80.1` · kolaylık `4.0`): `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** Terrarian Melee (`84.7` · `Lucky/Menacing`): `Terrarian` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Solar Flare Armor`** · `Mark of the Master`, `Colossus Soul`, `Force of Nature`, `Supersonic Soul`, `Berserker's Soul`, `Sparkling Adoration`, `Solar Enchantment`, `Force of Life`
- **Expert #1:** Miss Drakovi's Fishing Pole Ranger (`84.0` · `Menacing`): `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Red Riding Hood` + `Gaia Plate` + `Stardust Leggings`** · `Force of Will`, `Force of Life`, `Colossus Soul`, `Force of Earth`, `Worm Scarf`, `Solar Enchantment` · binek `Witch's Broom`
- **Classic #1:** Terrarian Melee (`78.8` · `Menacing`): `Terrarian` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Valhalla Knight Armor`** · `Conjurist's Soul`, `Ankh Shield`, `Force of Nature`, `Star Veil`, `Force of Will` · binek `Cosmic Car Key`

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
| 1 | Miss Drakovi's Fishing Pole Ranger *(Ranged)* | `82.2` | `89.3` | `89.4` (Armored · 15831 · 26 sn) | `87.9` (Armored · 14315 · 44 sn) |
| 2 | Terrarian Melee *(Melee)* | `82.3` | `88.4` | `89.1` (Lucky/Menacing · 15587 · 27 sn) | `88.3` (Armored · 13916 · 45 sn) |
| 3 | Celebration Mk2 + Stardust Dragon Hibrit *(Karma)* | `81.8` Miss Drakovi's Fishing Pole + Stardust Dragon Hibrit | `88.0` Miss Drakovi's Fishing Pole + Stardust Dragon Hibrit | `88.9` (Armored · 14766 · 28 sn) | `87.4` Miss Drakovi's Fishing Pole + Stardust Dragon Hibrit (Armored · 12478 · 50 sn) |
| 4 | Last Prism Mage *(Magic)* | `82.2` | `89.3` | `88.3` (Armored · 14645 · 29 sn) | `86.8` (Armored · 13011 · 48 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `80.7` | `88.0` | `87.1` (Armored · 12759 · 33 sn) | `85.6` (Armored · 12398 · 51 sn) |

**Eternity #1: Miss Drakovi's Fishing Pole Ranger** (Ranged) · `89.4` puan · `Armored` · ~15831 DPS · ~26 sn

≈ **Yakın seçenekler:** Melee, Karma, Magic. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) · **destek:** `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Red Riding Hood` + `Gaia Plate` + `Stardust Leggings`
- **Aksesuarlar (7):** `Colossus Soul`, `Force of Life`, `Mark of the Master`, `Force of Earth`, `Supersonic Soul`, `Sparkling Adoration`, `Force of Nature`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Shrimpy Truffle` (`-0.5` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Melee (`89.1` · kolaylık `4.5`): `Terrarian` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Solar Flare Armor`
- Karma (`88.9` · kolaylık `4.5`): `Celebration Mk2` (`Rocket III`) + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Red Riding Hood` + `Gaia Plate` + `Stardust Leggings`
- Magic (`88.3` · kolaylık `4.5`): `Last Prism` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Dark Artist's Hat` + `Valhalla Knight's Breastplate` + `Stardust Leggings`
- Summoner (`87.1` · kolaylık `4.0`): `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** Terrarian Melee (`88.3` · `Armored`): `Terrarian` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Solar Flare Armor`** · `Mark of the Master`, `Colossus Soul`, `Force of Nature`, `Supersonic Soul`, `Berserker's Soul`, `Sparkling Adoration`, `Force of Earth`, `Force of Life`
- **Expert #1:** Last Prism Mage (`89.3` · `Menacing`): `Last Prism` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Dark Artist's Hat` + `Gaia Plate` + `Stardust Leggings`** · `Force of Will`, `Solar Enchantment`, `Colossus Soul`, `Force of Earth`, `Worm Scarf`, `Frozen Shield` · binek `Witch's Broom`
- **Classic #1:** Terrarian Melee (`82.3` · `Menacing`): `Terrarian` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Solar Flare Armor`** · `Force of Nature`, `Ankh Shield`, `Solar Enchantment`, `Star Veil`, `Force of Will` · binek `Cosmic Car Key`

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
| 1 | Miss Drakovi's Fishing Pole Ranger *(Ranged)* | `82.5` | `88.7` | `89.0` (Armored · 16774 · 25 sn) | `87.0` (Armored · 13995 · 45 sn) |
| 2 | Terrarian Melee *(Melee)* | `82.2` | `87.7` | `88.9` (Lucky/Menacing · 14585 · 29 sn) | `87.9` (Armored · 12983 · 48 sn) |
| 3 | Miss Drakovi's Fishing Pole + Big Brain Buster Hibrit *(Karma)* | `81.8` Miss Drakovi's Fishing Pole + Stardust Dragon Hibrit | `87.3` Miss Drakovi's Fishing Pole + Stardust Dragon Hibrit | `87.8` (Lucky · 12748 · 33 sn) | `86.9` (Lucky/Menacing · 12477 · 50 sn) |
| 4 | Last Prism Mage *(Magic)* | `82.4` | `88.6` | `87.0` (Armored · 12876 · 33 sn) | `85.9` (Armored · 11453 · 55 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `81.2` | `87.1` | `85.9` (Armored · 10706 · 39 sn) | `84.9` (Armored · 10728 · 59 sn) |

**Eternity #1: Miss Drakovi's Fishing Pole Ranger** (Ranged) · `89.0` puan · `Armored` · ~16774 DPS · ~25 sn

≈ **Yakın seçenekler:** Melee, Karma, Magic. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) · **destek:** `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Gaia Offense Armor`
- **Aksesuarlar (7):** `Colossus Soul`, `Force of Life`, `Mark of the Master`, `Force of Earth`, `Supersonic Soul`, `Sparkling Adoration`, `Force of Nature`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Shrimpy Truffle` (`-0.8` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Melee (`88.9` · kolaylık `4.5`): `Terrarian` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Solar Flare Armor`
- Karma (`87.8` · kolaylık `4.5`): `Miss Drakovi's Fishing Pole - Melee` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Solar Flare Armor`
- Magic (`87.0` · kolaylık `4.5`): `Last Prism` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Offense Armor`
- Summoner (`85.9` · kolaylık `4.0`): `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** Terrarian Melee (`87.9` · `Armored`): `Terrarian` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Solar Flare Armor`** · `Mark of the Master`, `Colossus Soul`, `Force of Nature`, `Supersonic Soul`, `Berserker's Soul`, `Sparkling Adoration`, `Force of Earth`, `Force of Life`
- **Expert #1:** Miss Drakovi's Fishing Pole Ranger (`88.7` · `Menacing`): `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Red Riding Hood` + `Gaia Plate` + `Stardust Leggings`** · `Force of Will`, `Force of Life`, `Colossus Soul`, `Force of Earth`, `Worm Scarf`, `Frozen Shield` · binek `Witch's Broom`
- **Classic #1:** Miss Drakovi's Fishing Pole Ranger (`82.5` · `Warding/Menacing`): `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Valhalla Knight's Helm` + `Valhalla Knight's Breastplate` + `Stardust Leggings`** · `Force of Will`, `Ankh Shield`, `Force of Earth`, `Star Veil`, `Force of Nature` · binek `Cosmic Car Key`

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
| 1 | Miss Drakovi's Fishing Pole Ranger *(Ranged)* | `80.8` | `87.1` | `87.4` (Armored · 17418 · 34 sn) | `86.0` (Armored · 15874 · 57 sn) |
| 2 | Terrarian Melee *(Melee)* | `80.6` | `85.9` | `87.2` (Lucky/Menacing · 15234 · 39 sn) | `86.2` (Lucky/Menacing · 15603 · 58 sn) |
| 3 | Miss Drakovi's Fishing Pole + Stardust Dragon Hibrit *(Karma)* | `80.3` | `85.4` | `86.3` (Menacing · 15285 · 39 sn) | `85.4` Celebration Mk2 + Stardust Dragon Hibrit (Armored · 14806 · 61 sn) |
| 4 | Last Prism Mage *(Magic)* | `80.8` | `87.1` | `85.4` (Armored · 13697 · 44 sn) | `84.8` (Armored · 13840 · 65 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `79.7` | `85.4` | `84.7` (Armored · 13911 · 43 sn) | `83.5` (Armored · 12307 · 73 sn) |

**Eternity #1: Miss Drakovi's Fishing Pole Ranger** (Ranged) · `87.4` puan · `Armored` · ~17418 DPS · ~34 sn

≈ **Yakın seçenekler:** Melee, Karma, Magic. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) · **destek:** `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Gaia Offense Armor`
- **Aksesuarlar (7):** `Force of Life`, `Mark of the Master`, `Colossus Soul`, `Force of Earth`, `Supersonic Soul`, `Sparkling Adoration`, `Force of Nature`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Shrimpy Truffle` (`-0.7` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Melee (`87.2` · kolaylık `4.5`): `Terrarian` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Solar Flare Armor`
- Karma (`86.3` · kolaylık `4.5`): `Miss Drakovi's Fishing Pole - Melee` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Valhalla Knight Armor`
- Magic (`85.4` · kolaylık `4.5`): `Last Prism` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Offense Armor`
- Summoner (`84.7` · kolaylık `4.0`): `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** Terrarian Melee (`86.2` · `Lucky/Menacing`): `Terrarian` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Solar Flare Armor`** · `Mark of the Master`, `Colossus Soul`, `Force of Nature`, `Supersonic Soul`, `Berserker's Soul`, `Sparkling Adoration`, `Force of Earth`, `Force of Life`
- **Expert #1:** Last Prism Mage (`87.1` · `Menacing`): `Last Prism` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Dark Artist's Hat` + `Gaia Plate` + `Stardust Leggings`** · `Force of Will`, `Force of Life`, `Colossus Soul`, `Force of Earth`, `Worm Scarf`, `Devilshield` · binek `Witch's Broom`
- **Classic #1:** Last Prism Mage (`80.8` · `Warding`): `Last Prism` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Valhalla Knight's Helm` + `Gaia Plate` + `Stardust Leggings`** · `Force of Will`, `Ankh Shield`, `Force of Earth`, `Star Veil`, `Force of Nature` · binek `Cosmic Car Key`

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
| 1 | Miss Drakovi's Fishing Pole Ranger *(Ranged)* | `83.0` | `88.7` | `89.4` (Armored · 15807 · 27 sn) | `87.6` (Armored · 13866 · 45 sn) |
| 2 | Terrarian Melee *(Melee)* | `82.9` | `87.7` | `89.3` (Lucky/Menacing · 14072 · 30 sn) | `88.4` (Armored · 13309 · 47 sn) |
| 3 | Miss Drakovi's Fishing Pole + Big Brain Buster Hibrit *(Karma)* | `82.6` Miss Drakovi's Fishing Pole + Stardust Dragon Hibrit | `87.2` Miss Drakovi's Fishing Pole + Stardust Dragon Hibrit | `88.3` (Lucky · 12318 · 34 sn) | `87.5` (Lucky/Menacing · 12092 · 52 sn) |
| 4 | Last Prism Mage *(Magic)* | `82.8` | `88.5` | `86.9` (Armored · 11542 · 36 sn) | `86.2` Twilight Compendium Mage (Armored · 10614 · 59 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `81.1` | `87.0` | `85.7` (Armored · 10307 · 41 sn) | `85.0` (Armored · 9790 · 64 sn) |

**Eternity #1: Miss Drakovi's Fishing Pole Ranger** (Ranged) · `89.4` puan · `Armored` · ~15807 DPS · ~27 sn

≈ **Yakın seçenekler:** Melee, Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) · **destek:** `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Gaia Offense Armor`
- **Aksesuarlar (7):** `Colossus Soul`, `Force of Life`, `Mark of the Master`, `Force of Earth`, `Supersonic Soul`, `Sparkling Adoration`, `Force of Nature`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Shrimpy Truffle` (`-0.6` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Melee (`89.3` · kolaylık `4.5`): `Terrarian` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Solar Flare Armor`
- Karma (`88.3` · kolaylık `4.5`): `Miss Drakovi's Fishing Pole - Melee` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Solar Flare Armor`
- Magic (`86.9` · kolaylık `4.5`): `Last Prism` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Offense Armor`
- Summoner (`85.7` · kolaylık `4.0`): `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** Terrarian Melee (`88.4` · `Armored`): `Terrarian` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Solar Flare Armor`** · `Mark of the Master`, `Colossus Soul`, `Force of Nature`, `Supersonic Soul`, `Berserker's Soul`, `Sparkling Adoration`, `Solar Enchantment`, `Force of Life`
- **Expert #1:** Miss Drakovi's Fishing Pole Ranger (`88.7` · `Menacing`): `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Red Riding Hood` + `Gaia Plate` + `Stardust Leggings`** · `Force of Will`, `Force of Life`, `Colossus Soul`, `Force of Earth`, `Worm Scarf`, `Devilshield` · binek `Witch's Broom`
- **Classic #1:** Miss Drakovi's Fishing Pole Ranger (`83.0` · `Menacing`): `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Valhalla Knight's Helm` + `Valhalla Knight's Breastplate` + `Stardust Leggings`** · `Force of Will`, `Ankh Shield`, `Force of Earth`, `Star Veil`, `Force of Nature` · binek `Cosmic Car Key`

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
| 1 | Miss Drakovi's Fishing Pole Ranger *(Ranged)* | `76.4` | `82.4` | `82.3` (Armored · 14588 · 69 sn) | `80.6` (Armored · 14548 · 103 sn) |
| 2 | Terrarian Melee *(Melee)* | `76.3` | `80.8` | `81.7` (Lucky/Menacing · 12831 · 78 sn) | `81.0` (Lucky/Menacing · 13156 · 114 sn) |
| 3 | Miss Drakovi's Fishing Pole + Big Brain Buster Hibrit *(Karma)* | `76.0` Miss Drakovi's Fishing Pole + Stardust Dragon Hibrit | `80.2` Miss Drakovi's Fishing Pole + Stardust Dragon Hibrit | `80.3` (Lucky · 11217 · 89 sn) | `79.6` (Lucky · 12233 · 123 sn) |
| 4 | Last Prism Mage *(Magic)* | `76.2` | `82.2` | `79.3` (Armored · 11029 · 91 sn) | `78.2` (Armored · 10656 · 141 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `75.1` | `80.2` | `78.2` (Armored · 10634 · 94 sn) | `77.1` (Armored · 9889 · 152 sn) |

**Eternity #1: Miss Drakovi's Fishing Pole Ranger** (Ranged) · `82.3` puan · `Armored` · ~14588 DPS · ~69 sn

≈ **Yakın seçenekler:** Melee, Karma. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `4.5/5` · uzaktan vurur · nişan ister
- **Silah:** `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) · **destek:** `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Gaia Offense Armor`
- **Aksesuarlar (7):** `Force of Life`, `Mark of the Master`, `Colossus Soul`, `Force of Earth`, `Supersonic Soul`, `Sparkling Adoration`, `Force of Nature`
- **Binek:** fark hata payı içinde, hangisi rahatsa. En iyi binek: `Shrimpy Truffle` (`-0.4` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Melee (`81.7` · kolaylık `4.5`): `Terrarian` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Solar Flare Armor`
- Karma (`80.3` · kolaylık `4.5`): `Miss Drakovi's Fishing Pole - Melee` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Solar Flare Armor`
- Magic (`79.3` · kolaylık `4.5`): `Last Prism` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Gaia Offense Armor`
- Summoner (`78.2` · kolaylık `4.0`): `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** Terrarian Melee (`81.0` · `Lucky/Menacing`): `Terrarian` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Solar Flare Armor`** · `Mark of the Master`, `Colossus Soul`, `Force of Nature`, `Supersonic Soul`, `Berserker's Soul`, `Sparkling Adoration`, `Force of Earth`, `Force of Life`
- **Expert #1:** Miss Drakovi's Fishing Pole Ranger (`82.4` · `Menacing`): `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Red Riding Hood` + `Gaia Plate` + `Stardust Leggings`** · `Force of Will`, `Force of Life`, `Colossus Soul`, `Force of Earth`, `Worm Scarf`, `Solar Enchantment` · binek `Witch's Broom`
- **Classic #1:** Miss Drakovi's Fishing Pole Ranger (`76.4` · `Menacing`): `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Valhalla Knight's Helm` + `Gaia Plate` + `Stardust Leggings`** · `Force of Will`, `Ankh Shield`, `Force of Earth`, `Star Veil`, `Force of Nature` · binek `Cosmic Car Key`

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
| 1 | 4 Sınıf Rotasyonu *(Karma)* | `62.4` | `79.1` | `78.2` (Armored · 20823 · 106 sn) | `78.0` (Armored · 20906 · 158 sn) |
| 2 | Miss Drakovi's Fishing Pole Ranger *(Ranged)* | `59.7` | `76.2` | `75.9` (Armored · 17773 · 124 sn) | `75.7` (Armored · 17629 · 187 sn) |
| 3 | Terrarian Melee *(Melee)* | `61.3` | `73.3` | `73.8` (Armored · 13982 · 157 sn) | `74.2` (Armored · 15510 · 213 sn) |
| 4 | Last Prism Mage *(Magic)* | `58.8` | `75.4` | `71.9` (Armored · 11203 · 196 sn) | `72.3` (Armored · 12184 · 271 sn) |
| 5 | Kaleidoscope + Stardust Dragon Summoner *(Summoner)* | `54.0` | `72.3` | `70.1` (Armored · 9880 · 223 sn) | `69.2` (Armored · 9383 · 352 sn) |

**Eternity #1: 4 Sınıf Rotasyonu** (Karma) · `78.2` puan · `Armored` · ~20823 DPS · ~106 sn

≈ **Yakın seçenekler:** Ranged. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `1.5/5` · orta menzil · biraz yaklaşman gerekir, 4 silah arasında geçiş, nişan ister, zırhın yeteneğini yönetmen gerekir
- **En rahat:** Miss Drakovi's Fishing Pole Ranger (Ranged) · kolaylık `3.5/5` · `75.9` puan
- **Silah:** `Terrarian` + `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) + `Last Prism` + `Kaleidoscope` · **destek:** `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath`
- **Zırh:** `Eridanus Armor`
- **Aksesuarlar (7):** `Force of Life`, `Mark of the Master`, `Star Veil`, `Colossus Soul`, `Sparkling Adoration`, `Force of Earth`, `Solar Enchantment`
- **Binek:** bin, yayadan iyi: `Shrimpy Truffle` (`+0.6` puan). `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Ranged (`75.9` · kolaylık `3.5`): `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Eridanus Armor`
- Melee (`73.8` · kolaylık `3.5`): `Terrarian` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Eridanus Armor`
- Magic (`71.9` · kolaylık `3.5`): `Last Prism` + `Big Brain Buster`, `Lunar Portal Staff`, `Betsy's Wrath` · `Eridanus Armor`
- Summoner (`70.1` · kolaylık `3.5`): `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · `Stardust Armor`
- **Masochist #1:** 4 Sınıf Rotasyonu (`78.0` · `Armored`): `Terrarian` + `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) + `Last Prism` + `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Eridanus Armor`** · `Supersonic Soul`, `Colossus Soul`, `Mark of the Master`, `Sparkling Adoration`, `Force of Earth`, `Worm Scarf`, `Sniper's Soul`, `Force of Life` · **En rahat:** Miss Drakovi's Fishing Pole Ranger
- **Expert #1:** 4 Sınıf Rotasyonu (`79.1` · `Menacing`): `Terrarian` + `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) + `Last Prism` + `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Eridanus Armor`** · `Force of Will`, `Force of Life`, `Colossus Soul`, `Devilshield`, `Worm Scarf`, `Force of Earth` · binek `Witch's Broom` · **En rahat:** Miss Drakovi's Fishing Pole Ranger
- **Classic #1:** 4 Sınıf Rotasyonu (`62.4` · `Warding`): `Terrarian` + `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) + `Last Prism` + `Kaleidoscope` + `Stardust Dragon Staff`, `Lunar Portal Staff`, `Betsy's Wrath` · **`Eridanus Armor`** · `Force of Will`, `Ankh Shield`, `Force of Earth`, `Force of Spirit`, `Star Veil` · binek `Cosmic Car Key` · **En rahat:** Terrarian Melee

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
| 1 | 4 Sınıf Rotasyonu *(Karma)* | `30.3` | `70.8` | `68.8` (Armored · 45206 · 221 sn) | `64.0` (Armored · 41869 · 358 sn) |
| 2 | The Landslide Mage *(Magic)* | `28.3` | `68.6` | `67.7` (Armored · 38390 · 260 sn) | `63.4` (Armored · 33229 · 451 sn) |
| 3 | Miss Drakovi's Fishing Pole Ranger *(Ranged)* | `26.1` | `66.7` | `65.7` (Armored · 30061 · 333 sn) | `61.4` (Armored · 27369 · 548 sn) |
| 4 | Gemini Glaives Melee *(Melee)* | `25.3` | `66.8` | `64.6` (Armored · 26943 · 371 sn) | `60.7` (Armored · 26943 · 557 sn) |
| 5 | The Destroyer Whip + Omniscience Summoner *(Summoner)* | `25.4` | `66.7` | `64.3` (Armored · 26486 · 378 sn) | `59.9` (Armored · 26486 · 566 sn) |

**Eternity #1: 4 Sınıf Rotasyonu** (Karma) · `68.8` puan · `Armored` · ~45206 DPS · ~221 sn

≈ **Yakın seçenekler:** Magic. Puan farkı tahminlerin hata payı içinde; aşağıdaki kolaylık notu yüksek olanı seç.

- **Kolaylık:** `2.5/5` · orta menzil · biraz yaklaşman gerekir, 4 silah arasında geçiş, zırhın yeteneğini yönetmen gerekir
- **En rahat:** Gemini Glaives Melee (Melee) · kolaylık `4.5/5` · `64.6` puan
- **Silah:** `Gemini Glaives` + `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) + `The Landslide` + `The Destroyer Whip` · **destek:** `Omniscience Staff`, `Lunar Portal Staff`
- **Zırh:** `Eridanus Armor`
- **Aksesuarlar (7):** `Soul of Dimensions`, `Soul of Terraria`, `Soul of the Master`, `Colossus Soul`, `Worm Scarf`, `Burning Desire`, `Soul of the Universe`
- **Binek:** yaya kal, kanat ve dash daha iyi. Binmek istersen en iyisi: `Shrimpy Truffle` (`-3.3` puan). Sütun saldırısı değerse binekten düşersin. `Mutant Antibodies` (veya onu içeren `Mark of the Master` / `Soul of the Master`) takılıyken hep tam hızdadır (~79 mph) ve +%15 hasar verir.
- Magic (`67.7` · kolaylık `4.0`): `The Landslide` + `Omniscience Staff`, `Lunar Portal Staff` · `Eridanus Armor`
- Ranged (`65.7` · kolaylık `3.5`): `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) + `Omniscience Staff`, `Lunar Portal Staff` · `Eridanus Armor`
- Melee (`64.6` · kolaylık `4.5`): `Gemini Glaives` + `Omniscience Staff`, `Ballista Staff` · `Solar Flare Armor`
- Summoner (`64.3` · kolaylık `4.0`): `The Destroyer Whip` + `Omniscience Staff`, `Lunar Portal Staff` · `Styx Crown` + `Valhalla Knight's Breastplate` + `Stardust Leggings`
- **Masochist #1:** 4 Sınıf Rotasyonu (`64.0` · `Armored`): `Gemini Glaives` + `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) + `The Landslide` + `The Destroyer Whip` + `Omniscience Staff`, `Lunar Portal Staff` · **`Eridanus Armor`** · `Soul of the Universe`, `Soul of Dimensions`, `Soul of Terraria`, `Soul of the Master`, `Worm Scarf`, `Devilshield`, `Celestial Shell`, `Colossus Soul` · **En rahat:** Gemini Glaives Melee
- **Expert #1:** 4 Sınıf Rotasyonu (`70.8` · `Menacing`): `Gemini Glaives` + `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) + `The Landslide` + `The Destroyer Whip` + `Omniscience Staff`, `Lunar Portal Staff` · **`Eridanus Armor`** · `Soul of the Universe`, `Soul of Dimensions`, `Soul of Terraria`, `Frozen Shield`, `Cosmic Core`, `Colossus Soul` · **En rahat:** The Landslide Mage
- **Classic #1:** 4 Sınıf Rotasyonu (`30.3` · `Menacing`): `Gemini Glaives` + `Miss Drakovi's Fishing Pole - Ranged` (`Crystal Bullets`) + `The Landslide` + `The Destroyer Whip` + `Omniscience Staff`, `Lunar Portal Staff` · **`Eridanus Armor`** · `Ankh Shield`, `Soul of the Universe`, `Force of Will`, `Force of Nature`, `Star Veil` · binek `Cosmic Car Key` · **En rahat:** The Landslide Mage

**Taktik (Eternity):**

- **Yer:** gövdesine değmek hasar vermez, mermilerden kaç. 2000 piksellik halkanın dışı çok ağır can kaybettirir. [K]
- **Dikkat:** silah değiştirmek yerine hareketine bak; tek silahla oynamak burada büyük rahatlık.

**Kestikten sonra (Eternity):**

- **Al:** `Eternal Energy`. `Soul of Eternity` 30, `Eternal Armor` 36, son silahlar 15 ya da 30 tane ister.
- **Yap:** `Soul of Eternity`: `Soul of the Universe` + `Soul of Dimensions` + `Soul of Terraria` + `Soul of the Master` + 30 `Eternal Energy`, `Crucible of the Cosmos`'ta.
- **Yap:** `Eternal Armor`: `Nekomi`, `Gaia` ve `Styx` zırhlarının karşılık gelen parçaları + 36 `Eternal Energy`. Ölünce 2 dakikada bir tam canla diriltir.
- **Yap:** istersen `Styx Gazer`: 30 `Eternal Energy` + 30 `Abominable Energy` + 30 `Deviating Energy` + `Broken Hilt` + `Anabasis Cell`.
- **Sonra:** oyun bitti. Eternity'de bitirdiysen sıradaki hedef Masochist.
<!-- /MOTOR -->
