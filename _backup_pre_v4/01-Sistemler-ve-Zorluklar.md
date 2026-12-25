# 01 — Fargo's Souls 2.0 (*Returnal*) Sistemleri, Zorluk Modları ve Mekanikler

Bu dosya, oyuna girmeden önce **Fargo's Souls 2.0 (*Returnal*)**'ın kaynak koddan ve resmi wiki'den doğrulanmış tüm kurallarını, 1.x'ten gelen büyük değişiklikleri, **4 zorluk modunun** farklarını ve OP olmanın temel mekaniklerini özetler.

---

## 1. Fargo's Souls 2.0 (*Returnal*) ile Ne Değişti?

2.0 güncellemesi, Fargo's Souls'un baştan sona modernize edilmiş halidir ([Wiki: 2.0 (Souls)](https://fargosmods.wiki.gg/wiki/2.0_(Souls))):

- **Pasif Debuff Spam'ine Son:** Eski 1.x sürümlerindeki "dokundun mu 5 tane sinir bozucu debuff ye" anlayışı kaldırıldı. Yerine okunabilir, telgraflı (telegraphed) bullet-hell desenleri, aktif düşman davranışları ve dinamik biyom mekanikleri geldi.
- **13 Tam Boss Rework'ü:** Başta **Deviantt**, **Mutant**, **Abominationn**, **Trojan Squirrel**, **Cursed Coffin**, **Mech Bosslar**, **Lifelight** ve **Betsy** olmak üzere toplam 13 Eternity boss'u baştan aşağı yenilendi.
- **Event Rework'leri:** **Goblin Army**, **Old One's Army**, **Pirate Invasion** ve **Lunar Events** baştan kurgulandı.
- **Yeni İçerik:** **The Squirrel Workshop** mini-zindanı, 25 yeni silah, 4 yeni zırh seti, 4 yeni miniboss, 11 yeni düşman ve **Soul of Eternity UI**.
- **2.0 DR Azalan Verim Eğrisi (%75 Sert Tavan Kaldırıldı!):** Eternity ve Masochist modlarda artık `%75` sert DR tavanı yoktur; `%15` DR üzerinde yumuşak azalan verim uygulanır ([HitEffectsPlayer.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Core/ModPlayers/HitEffectsPlayer.cs#L239-L252)):
  - $\text{DR}_{\text{raw}} \le 0.15 \implies \text{DR}_{\text{eff}} = \text{DR}_{\text{raw}}$
  - $\text{DR}_{\text{raw}} > 0.15 \implies \text{DR}_{\text{eff}} = 1 - 0.85^{(\text{DR}_{\text{raw}} / 0.15)}$
  - *Referans Değerler:* `%15 → %15.0` · `%25 → %23.7` · `%30 → %27.8` · `%45 → %38.6` · `%60 → %47.8` · `%75 → %55.6` · `%100 → %66.2`.
  - Classic ve Expert (Eternity kapalı) modlarda vanilla toplamsal DR geçerlidir.
- **`Enchanted Tree` Üretim İstasyonu:** Tüm Pre-Hardmode ve Hardmode **Enchantment**'lar (eskiden Demon/Crimson Altar veya Crystal Ball'da yapılanlar dahil) artık **`Enchanted Tree`** istasyonunda üretilir. `Enchanted Tree`, oyunun en başında `DevianttStarterBag` içinden doğrudan verilir ([DevianttStarterBag.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/Misc/DevianttStarterBag.cs#L36)).

---

## 2. Dört Zorluk Modu ve Kesin Aksesuar Slot Sınırları

Fargo's Souls 2.0'da 4 zorluk modu birbirinden kesin kurallarla ayrılır:

| Özellik | Classic (Normal) | Expert *(Eternity KAPALI)* | Eternity Mode *(Expert + `Mutant's Gift`)* | Masochist Mode *(Master + `Mutant's Gift`)* |
| :--- | :--- | :--- | :--- | :--- |
| **Savunma Çarpanı ($k_{\text{diff}}$)** | **0.50x** | **0.75x** | **0.75x** | **1.00x** |
| **Pre-HM Aksesuar Slotu** | **5** | **5** | **5** | **6** *(Master +1)* |
| **Pre-Cultist HM Slotu** | **5** | **6** *(`Demon Heart`)* | **6** *(`Demon Heart`)* | **7** *(Master + `Demon Heart`)* |
| **Post-Cultist / Post-ML Slotu** | **5** | **6** | **6 + 1 Fargo-only = 7** *(`Mutant's Pact`)* | **7 + 1 Fargo-only = 8** *(`Mutant's Pact`)* |
| **Eternity Drop'ları & `Soul of Eternity`** | **KAPALI** | **KAPALI** | **AÇIK** | **AÇIK** |
| **2.0 DR Eğrisi & Reforge Rework** | Vanilla | Vanilla | **Aktif** | **Aktif** |
| **Boss AI & Ölçekleme** | Vanilla AI | Vanilla Expert AI | **Tam 2.0 Eternity AI** | **Masochist AI:** Master HP + `0.9x` düşman hasar ölçeği *(küresel +%10 düşman DR **YOKTUR**!)* |

> **`Mutant's Pact` Kuralı (Çok Önemli!):** `Mutant's Pact`, **Lunatic Cultist** Eternity düşüşüdür ([Wiki: Mutant's Pact](https://fargosmods.wiki.gg/wiki/Mutant%27s_Pact), [EModeNPCLoot.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Core/Globals/EModeNPCLoot.cs#L219-L224)). Kullanıldığında Eternity/Masochist modda **+1 ekstra aksesuar slotu** açar, ancak bu slot **yalnızca Fargo Enchantment, Force veya Soul** kabul eder ([EModeAccessorySlot.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Common/EModeAccessorySlot.cs#L20-L38)). Pre-Cultist Hardmode'da (Queen Slime'dan Empress of Light'a kadar) Eternity'de **en fazla 6**, Masochist'te **en fazla 7** aksesuar takılabilir!

---

## 3. 2.0 Reforge Rework'ü ve Endgame Presence Debuff'ları

### 3.1. Aksesuar Reforge Değerleri (Eternity / Masochist 2.0)
Kaynak: [EModeGlobalItem.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeGlobalItem.cs#L89-L114)

| Reforge | Classic / Expert (Vanilla) | Eternity / Masochist (2.0) | Ne Zaman En İyidir? |
| :--- | :--- | :--- | :--- |
| **`Warding`** | `+4 Defense` | **Pre-HM: `+2 Def`** · **HM+: `+4 Def`** | Pre-HM ve Erken/Orta HM'de vuruş başına sabit hasarı kırmak için (özellikle Masochist `1.00x`). |
| **`Armored`** | `+3 Defense` | **`+3% DR`** *(Defense vermez!)* | Yüksek ham hasarlı bosslarda (Wall of Flesh, Duke Fishron, EoL, Moon Lord, Champions, Mutant) **en güçlü tank reforge'u!** |
| **`Hard`** | `+1 Defense` | **`+1.5% DR`** | `Armored` bütçe alternatifi. |
| **`Violent`** | `+4% Melee Speed` | **`+2%` Evrensel Attack Speed** *(tüm sınıflar)* | Hızdan orantılı beslenen silahlar / hibritler. |
| **`Menacing`** | `+4% Damage` | **`+4% Damage`** *(değişmedi)* | Summoner (kritik atamayan minyonlar), DPS yarışları ve `%100` crit üstü. |
| **`Lucky`** | `+4% Crit` | **`+4% Crit`** *(değişmedi)* | Kritik atabilen sınıflarda yüksek hasar bonusu (`d > c`) varken. |

### 3.2. Endgame Presence Debuff'ları (2.0 Gerçeği)
Eski 1.x rehberlerindeki *"Abominable/Mutant Presence defansı ve DR'yi keser"* bilgisi **2.0'da YANLIŞTIR**:
- **`Abominable Presence`** ([AbomPresenceBuff.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Buffs/Boss/AbomPresenceBuff.cs#L22-L27)): Yalnızca **Lifesteal'ı kapatır** (`moonLeech = true`). Defense veya DR düşürmez, Dodge'u kapatmaz.
- **`Mutant Presence`** ([MutantPresenceBuff.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Buffs/Boss/MutantPresenceBuff.cs#L21-L27)): **Defense ve DR yarıya İNMEZ!** Kesin etkileri: Dodge kapalı (`noDodge`), Lifesteal kapalı (`moonLeech`), Graze yarıçapı **`×0.5`**, iyileştirme **`×0.8` (-%20 heal)** ve ilgili Soul toggle'ları kapalı. Bu yüzden Mutant'ta **`Armored` (+3% DR)** reforge'u hâlâ devasa EHP kazandırır!
- **`Mutant Fang` (Vuruş Debuff'ı)** ([UpdatesPlayer.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Core/ModPlayers/UpdatesPlayer.cs#L828-L834)): Mutant'tan darbe yediğinde geçici olarak **`-10 Defense`**, **`-30% DR`**, `-10% Attack Speed` ve hareket hızı `×0.9` uygular.

---

## 4. Çekirdek Crafting Ağacı (`Soul of Eternity`'ye Giden 4 Yol)

Fargo's Souls'ta güçlenme, 4 ayrı aksesuar ağacının birleşmesiyle olur:

### Yol 1: `Enchantments` → `Forces` → `Soul of Terraria`
- **Pre-Hardmode & Hardmode:** Tüm bireysel Enchantment'lar **`Enchanted Tree`** istasyonunda üretilir.
- **Post-Moon Lord (`Crucible of the Cosmos`):** Enchantment'lar **9 Force** altında birleşir: `Timber`, `Terra`, `Earth`, `Nature`, `Life`, `Spirit`, `Death` *(eski Shadow)*, `Will` ve `Cosmos` *(Post-Eridanus — `Eridanium` ister)*.
- **Post-Abominationn:** 9 Force + `Abominable Energy` = **`Soul of Terraria`**.

### Yol 2: `Class Essences` → `Class Souls` → `Soul of the Universe`
- **Post-1 Mech Boss (`Tinkerer's Workshop`):** `Barbarian's Essence` (Melee), `Sharpshooter's Essence` (Ranged), `Apprentice's Essence` (Magic), `Occultist's Essence` (Summoner).
- **Post-Moon Lord (`Crucible of the Cosmos`):** `Berserker's Soul`, `Sniper's Soul`, `Arch Wizard's Soul`, `Conjurist's Soul`.
- **Post-Abominationn:** 4 Class Soul + `Abominable Energy` = **`Soul of the Universe`**.

### Yol 3: Utility Souls → `Soul of Dimensions`
- **Post-Moon Lord (`Crucible of the Cosmos`):** `Colossus Soul` + `Supersonic Soul` + `Flight Mastery Soul` + `Trawler Soul` + `World Shaper Soul`.
- **Post-Abominationn:** 5 Utility Soul + `Abominable Energy` = **`Soul of Dimensions`**.

### Yol 4: Eternity Boss Drop'ları → `Soul of the Masochist`
- Sadece **Eternity** ve **Masochist** modda düşen boss aksesuarları aşama aşama birleşir: `Supreme Deathbringer Fairy`, `Bionomic Cluster`, `Dubious Circuitry`, `Pure Heart`, `Lump of Flesh`, `Chalice of the Moon` / `Galactic Globe`, `Heart of the Masochist`.
- **Post-Abominationn:** Tüm kümeler + `Abominable Wand` + `Abominable Energy` = **`Soul of the Masochist`**.

### Nihai Eşya: `Soul of Eternity` (Post-Mutant)
`Soul of Terraria` + `Soul of the Universe` + `Soul of Dimensions` + `Soul of the Masochist` + `Eternal Energy` (Mutant drop'u) = **`Soul of Eternity`**.

---

## 5. Doğrulanmış 2.0 Enchantment Etkileri ve `Wizard Enchantment` Hilesi

**`Wizard Enchantment`** artık `Enchanted Tree`'de üretilir ama **`Crystal Ball` tarif malzemesi** olduğundan hâlâ **Hardmode (Pre-Mech)** kapılıdır ([WizardEnchant.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/Accessories/Enchantments/WizardEnchant.cs#L163-L185)). Hemen altındaki tekil Enchantment'ı **Force seviyesine** çıkarır.

2.0 (*Returnal*) ile kritik Enchantment'ların gerçek etkileri (eski 1.x mitlerinden arındırılmış):

| Enchantment | 2.0 Temel Etkisi | 2.0 `Wizard` / Force Etkisi |
| :--- | :--- | :--- |
| **`Tin`** | Taban crit'i kilitlemez; **`+%5` crit** ile başlar, her 2 sn crit vurunca `+5%` artar (**max `+%25`**). `≥5` hasar alınca `+%5`'e sıfırlanır. | CD 0.5 sn'ye düşer, max bonus **`+%35` crit**. |
| **`Adamantite`** | **Mermi bölme YOK!** Doğrudan mermi atan silahlara **`+%20` atış hızı** (+`14°` saçılma). **Homing silahlarda yarılanır (`+%10`).** | **`+%33` atış hızı** (homing silahlarda **`+%16.5`**). |
| **`Hallowed`** | **Dodge ve 10 sn HoT YOK!** Tüm iyileştirme **`+%10`** (`1.1x`); iksir içmek 1 sn mermi iten şok dalgası + **`+100 HP` overheal** verir. | İyileştirme **`+%15`** (`1.15x`), **`+150 HP` overheal**, 2 sn şok dalgası. |
| **`Fossil`** | Hasar alınca `10 HP` iyileştiren kemikler; 0 HP'de **`40 HP`** ile dirilme. | **`200 HP`** dirilme + 2x kemik. |
| **`Crimson`** | `Potion Sickness` yokken saldırılar **lifesteal** yapar + **`+%25` hareket hızı**. | Lifesteal ve hız artar. |
| **`Molten`** | Yakındaki düşmanları yakar; bu ateşle yanan düşman varken **`+%15` hasar**. | Halka büyür, **`+%25` hasar**. |
| **`Tungsten`** | Melee boyutu **`+%50`**, whip menzili **`+%25`**, diğer silahlar 2.5 sn CD ile `%75` şok dalgası. | Melee `+%70`, whip `+%33`, 3x şok dalgası. |
| **`Silver`** | Mükemmel parry kısa süreliğine **`+%100` (2x) hasar** + kısa kalkan CD. | Parry Boost süresi 3x, daha kısa CD. |
| **`Bee`** | **Uçuş (kanat)** + yavaş düşüş + uçarken arı sürüsü çıkaran çiçekler + `Hive Pack` etkisi. | Kanat gücü ve arı sürüsü hasarı artar. |
| **`Spectre`** | Hasar alınca `10 HP` ruhlar; 0 HP'de **`100 HP`** + 5 sn dokunulmaz hayalet dirilme. | **`200 HP`** dirilme, 2x ruh sayısı & hasarı. |
| **`Beetle`** | Uçuş bonusu yok; vurarak **6 böceğe kadar** biriktirir (her biri **`+%2.5` DR**, max **`%15` DR**). | Tavan **9 böcek** (max **`%22.5` DR**). |
| **`Valhalla Knight`** | `+15 Def`/`+%15` heal kaldırıldı; binek hız/ivme/zıplama **`1.5x`**, dash, çift zıplama. | Binek ivmelenme **`2x`**. |

*(Diğer temel mekanikler: **Graze** — `Sparkling Adoration` 1.25x, `Abominable Wand` 1.30x, `Styx Armor` tırpan şarjı; **Parry** — `Silver Enchantment`; **Soul Toggles** — envanter altındaki anahtar ikonundan gereksiz görsel efektleri ve ışınlanmaları kapat!)*

---

## 6. Doğrulanmış 2.0 Eternity Silah Nerf'leri & Nerf Kaldırmaları

Kaynak: [Wiki: Weapons](https://fargosmods.wiki.gg/wiki/Eternity_Mode/General_Changes/Weapons) · [EModeItemBalance.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeItemBalance.cs)

- **Ağır Nerfliler (Eternity/Masochist):**
  - **`Zenith`:** Pre-Abominationn **`-%70` vuruş hızı** (hit CD `15 → 50`), Post-Abominationn **`-%50`** (CD `30`), Post-Mutant nerf kalkar (CD `15`). Bu yüzden Champions & Eridanus'ta Eternity/Masochist'te saf `Zenith` yerine `Terraprisma` / `Star Wrath` / `Solar Eruption` öne çıkar!
  - **`Star Cannon`:** Hasar **`-%40`** (`0.6x`).
  - **`Daedalus Stormbow`:** Hız **`-%30`** (`0.7x`).
  - **`Betsy's Wrath` (`Betsy's Curse`):** Savunma kırma **`-40 → -25 Defense`** ve süresi kısaltıldı.
  - **`Phantasm` / `Nebula Arcanum` & `Blaze`:** Hasar **`-%20`** (`0.8x`).
  - **`Stardust Dragon Staff`:** Hasar **`-%33`** (`0.67x`) · **`Last Prism`:** Hasar **`-%25`** (`0.75x`).
  - **`Razorpine`:** Hasar **`-%30`** (`0.7x`) · **`Morning Star` / `Spectre Staff` / `Xeno Staff`:** Hasar **`-%30`** (`0.7x`).
  - **`Starfury` / `Phoenix Blaster`:** Hasar **`-%20`** · **`Molten Fury`:** Hasar **`-%25`** · **`Vampire Knives`:** Lifesteal `1/2`–`1/3`.
- **2.0'da NERFİ KALDIRILAN / BUFF'LANANLAR:**
  - **`Demon Scythe`:** Eski Evil Boss öncesi -%40 nerfi **KALDIRILDI!** Pre-HM'de tam güçte S-Tier!
  - **`Snowman Cannon`:** Eski -%30 hız nerfi **KALDIRILDI!**
  - **`Super Star Shooter`:** Eski 7 pierce tavanı **KALDIRILDI!**
  - **`Solar Eruption`:** **`+%25` hasar buff'ı** (`1.25x`) + Melee bug fix!
  - **`Avenger Emblem`:** `+12% → +15%` hasar.
- **2.0'da Nerfsiz Meta Silahlar:** `Night's Edge`, `True Night's Edge`, `Terra Blade`, `Blade Staff`, `Sanguine Staff`, `Terraprisma`, `Stardust Cell Staff`, `Vortex Beater`, `Megashark`, `Tsunami`, `Bee's Knees`, `Beenades`, `Hellwing Bow`, `Razorblade Typhoon`, `Golden Shower`.

---

## 7. Fargo's Mutant Mod QoL İpuçları (Grind'ı Sıfırla)

- **30'lu Sonsuz İksir:** Herhangi bir buff iksirinden **30 adet** toplayıp envanterinde veya **Piggy Bank**'inde tutarsan tükenmeden sonsuz aktif buff verir (2.0'da `Potion Cooler` da mevcut).
- **Anında Arena Araçları:** `Instabridge`, `Double Obsidian Instabridge` (WoF), `Mini Instabridge`.
- **Omnistation:** Tüm vanilla buff istasyonlarını tek blokta birleştirir.
- **Kritik NPC'ler:** **Mutant** (boss çağırıcıları), **Deviantt** (miniboss çağırıcıları, `Eternity Advisor`), **Abominationn** (event kontrolü), **LumberJack** (tüm odunlar), **Squirrel** (craftladığın Enchantment/Force/Soul kopyalarını parayla satar).
