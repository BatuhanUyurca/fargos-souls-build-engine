> **ESKİ:** Tarihçe için duruyor. Güncel değerler `data/score_builds.py` içinde, farklar [v4-degisiklikler.md](./v4-degisiklikler.md) dosyasında.

# Fargo's Souls 2.0 (*Returnal*) & Eternity Mode — Doğrulanmış Mekanik, Enchantment ve Silah Denetim Raporu (`v3-audit-items-rules.md`)

> **Doğrulama Yöntemi ve Kaynak Politikası:**
> `fargosmods.wiki.gg` doğrudan otomasyon isteklerinde anti-bot doğrulaması (wiki.gg challenge) uyguladığı için, tüm sayısal değerler ve mekanik formüller doğrudan **Fargo's Souls Mod resmi açık kaynak deposunun (`Fargo-Team/FargosSoulsMod`) `2.0` (*Returnal*, `version = 2.0`) dalındaki C# kaynak kodları ve `en-US` lokalizasyon dosyalarından** (`1.7.3.7` `master` dalıyla karşılaştırmalı olarak) birebir doğrulanmıştır. Her satırda ilgili resmi wiki sayfası (`https://fargosmods.wiki.gg/...`) ve kesin kaynak kodu bağlantısı (`https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/...`) birlikte verilmiştir. Doğrudan kaynakta bulunmayan hiçbir sayı tahmin edilmemiştir.

---

## 1. Damage Reduction (DR) Mekaniği — 2.0 (*Returnal*) Değişikliği

| Özellik | Eski Rehber / 1.x İddiası | Doğrulanmış 2.0 (*Returnal*) Gerçeği | Kaynak URL |
| :--- | :--- | :--- | :--- |
| **%75 Sert DR Tavanı (Hard Cap)** | Oyuncu DR'si %75'te sert kesilir (hard cap). | **KALDIRILDI.** Sert tavan yerine %15 DR üstünde yumuşak azalan verim (diminishing returns) uygulanır. | [Wiki: 2.0 (Souls)](https://fargosmods.wiki.gg/wiki/2.0_(Souls)) · [HitEffectsPlayer.cs#L239-L252](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/ModPlayers/HitEffectsPlayer.cs#L239-L252) |
| **Geçerlilik Koşulu** | Tüm modlar / belirsiz. | Yalnızca **Eternity / Masochist Mode** aktifken (`ModeHandler.EternityMode`) ve **Calamity Mod yüklü değilken** (`CalamityMod == null`) çalışır. Classic ve Expert (Eternity kapalı) modlarda vanilla toplamsal DR geçerlidir. | [HitEffectsPlayer.cs#L242](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/ModPlayers/HitEffectsPlayer.cs#L242) |
| **Kesin Azalan Verim Formülü ($r = 0.15$)** | Doğrulanmamış / %75 clamp. | $\text{DR}_{\text{raw}} < 0.15$ ise $\text{DR}_{\text{eff}} = \text{DR}_{\text{raw}}$.<br>$\text{DR}_{\text{raw}} \ge 0.15$ ise:<br>$$\text{DR}_{\text{eff}} = 1 - (1 - 0.15)^{\,\text{DR}_{\text{raw}} / 0.15} = 1 - 0.85^{\,\text{DR}_{\text{raw}} / 0.15}$$ | [HitEffectsPlayer.cs#L248-L250](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/ModPlayers/HitEffectsPlayer.cs#L248-L250) |

### 1.1. 2.0 DR Azalan Verim Referans Tablosu (`score_builds.py` İçin)

| Ham DR Toplamı ($\text{DR}_{\text{raw}}$) | 2.0 Efektif DR ($\text{DR}_{\text{eff}}$) | Eski %75 Cap Modeli | Fark |
| :---: | :---: | :---: | :---: |
| **10%** | **10.00%** | 10.00% | 0.00% |
| **15%** | **15.00%** | 15.00% | 0.00% |
| **25%** | **23.73%** | 25.00% | -1.27% |
| **30%** | **27.75%** | 30.00% | -2.25% |
| **45%** | **38.59%** | 45.00% | -6.41% |
| **60%** | **47.80%** | 60.00% | -12.20% |
| **75%** | **55.63%** | 75.00% | -19.37% |
| **100%** | **66.15%** | 75.00% | -8.85% |

---

## 2. Dört Zorluk Modu ve Kesin Aksesuar Slot Sınırları

> **KRİTİK ÇELİŞKİ TESPİTİ (`Mutant's Pact` Kapısı):**
> Mevcut `AGENTS.md` §4.3'te `Mutant's Pact` için *"Mutant yenildikten sonra"* ifadesi geçmektedir; ancak **Fargo's Souls 2.0 kaynak kodu (`EModeNPCLoot.cs#L219-L224`)** `Mutant's Pact`'ın **Lunatic Cultist (`NPCID.CultistBoss`)** Eternity düşüşü olduğunu kesin olarak kanıtlamaktadır (`data/item-catalog.md` §0.6 ile uyumludur). Ayrıca bu ekstra slot (`EModeAccessorySlot.cs#L20-L38`) **yalnızca `BaseEnchant`, `BaseForce`, `BaseSoul`** (ve `SoulsItemSets.AllowedSoulItemExceptions`) kabul eder ve yalnızca **Eternity/Masochist** modda aktiftir.

| Zorluk Modu | Dünya + Mod | Savunma Çarpanı ($k_{\text{diff}}$) | Pre-HM Slot | Post-WoF (`Demon Heart`) Slot | Post-Cultist (`Mutant's Pact`) Slot | Eternity Drop'ları | Kaynak URL |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Classic (Normal)** | Classic (Eternity KAPALI) | **0.50x** | **5** | **5** | **5** *(Pact düşmez/kapalı)* | KAPALI | [Terraria Wiki: Defense](https://terraria.wiki.gg/wiki/Defense) · [EModeAccessorySlot.cs#L35-L38](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Common/EModeAccessorySlot.cs#L35-L38) |
| **Expert** | Expert (Eternity KAPALI) | **0.75x** | **5** | **6** *(+1 `Demon Heart`)* | **6** *(Pact düşmez/kapalı)* | KAPALI | [Terraria Wiki: Demon Heart](https://terraria.wiki.gg/wiki/Demon_Heart) · [EModeAccessorySlot.cs#L35-L38](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Common/EModeAccessorySlot.cs#L35-L38) |
| **Eternity** | Expert + `Mutant's Gift` | **0.75x** | **5** | **6** *(+1 `Demon Heart`)* | **6 + 1 Fargo-only = 7** *(Post-Cultist `Mutant's Pact`)* | AÇIK | [Wiki: Mutant's Pact](https://fargosmods.wiki.gg/wiki/Mutant%27s_Pact) · [EModeNPCLoot.cs#L219-L224](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/Globals/EModeNPCLoot.cs#L219-L224) · [MutantsPact.cs#L43-L52](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/Consumables/MutantsPact.cs#L43-L52) |
| **Masochist** | Master + `Mutant's Gift` | **1.00x** | **6** *(Master +1)* | **7** *(Master +1, `Demon Heart` +1)* | **7 + 1 Fargo-only = 8** *(Post-Cultist `Mutant's Pact`)* | AÇIK | [Terraria Wiki: Master Mode](https://terraria.wiki.gg/wiki/Master_Mode) · [EModeAccessorySlot.cs#L20-L38](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Common/EModeAccessorySlot.cs#L20-L38) |

### 2.1. Masochist Modu Düşman DR & Hasar Ölçeklemesi (Eski vs. 2.0)

| Özellik | Eski Rehber İddiası | Doğrulanmış 2.0 (*Returnal*) Gerçeği | Kaynak URL |
| :--- | :--- | :--- | :--- |
| **Küresel +%10 Düşman DR** | Masochist tüm düşmanlara +%10 küresel DR verir. | **YOKTUR (KALDIRILDI).** `EModeGlobalNPC.cs` içinde Masochist'e özel küresel düşman DR çarpanı yoktur. | [EModeGlobalNPC.cs#L104-L113](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/Globals/EModeGlobalNPC.cs#L104-L113) |
| **Masochist Hasar Ölçeklemesi** | Saf Master hasar şişmesi. | `ApplyDifficultyAndPlayerScaling` içinde *"un-stat-bloat-ening"* amacıyla Masochist modda **`npc.damage = (int)(npc.damage * 0.9f)`** (-%10 düşman hasarı, Master tabanı üzerinden) uygulanır; `lifeMax` çarpanı yorum satırındadır (Master HP korunur). | [EModeGlobalNPC.cs#L108-L112](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/Globals/EModeGlobalNPC.cs#L108-L112) |

---

## 3. Enchantment'lar — Eski Rehber İddiası vs. Doğrulanmış 2.0 (*Returnal*)

### 3.1. Üretim İstasyonu Değişikliği: `Enchanted Tree`

| Özellik | Eski Rehber İddiası | Doğrulanmış 2.0 (*Returnal*) Gerçeği | Kaynak URL |
| :--- | :--- | :--- | :--- |
| **Tüm Enchantment İstasyonu** | Pre-HM: Demon/Crimson Altar · HM (`Wizard` dahil): `Crystal Ball`. | **TÜM Enchantment'lar** (Pre-HM ve HM, `Wizard Enchantment` dahil) **`Enchanted Tree`** (`EnchantedTreeSheet`) istasyonunda üretilir! | [Wiki: 2.0 (Souls)](https://fargosmods.wiki.gg/wiki/2.0_(Souls)) · [WizardEnchant.cs#L183](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/Accessories/Enchantments/WizardEnchant.cs#L183) |
| **`Enchanted Tree` Erişim Zamanı** | Belirtilmemiş / HM sanılıyordu. | **Pre-Hardmode (Oyunun en başı — Pre-Boss)!** `DevianttStarterBag` açıldığında doğrudan oyuncuya verilir. | [DevianttStarterBag.cs#L36](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/Misc/DevianttStarterBag.cs#L36) |
| **`Wizard Enchantment` İlerleme Kapısı** | `Crystal Ball` istasyonunda üretildiği için HM. | İstasyon `Enchanted Tree` olsa da tarifte **`Crystal Ball` doğrudan malzeme (ingredient)** olarak istenir (`WizardHat` + `AnyTier1Robe` + `AnyTier2Robe` + `AnyTier3Robe` + `GypsyRobe` + **`CrystalBall`**). Dolayısıyla `Wizard Enchantment` hâlâ **kesinlikle Hardmode (Pre-Mech)** kapılıdır! | [WizardEnchant.cs#L163-L185](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/Accessories/Enchantments/WizardEnchant.cs#L163-L185) |

### 3.2. Enchantment Old-vs-New Karşılaştırma Tablosu (17 Enchantment)

| Enchantment | Eski Rehber İddiası | Doğrulanmış 2.0 (*Returnal*) Temel Etkisi | Doğrulanmış 2.0 `Wizard` / Force Etkisi | Kaynak URL |
| :--- | :--- | :--- | :--- | :--- |
| **`Tin Enchantment`** | Taban crit'i %5'e kilitler; her crit +%5 (1 sn CD), tavan orijinal crit'in 2 katı (Wizard ile %100'e çıkar). | **Taban crit'i kilitlemez, üstüne ekler:** **+%5 crit** ile başlar. Her **2 saniyede bir** (`120` tick) kritik vuruş bonusu **+%5** artırır, **maksimum +%25**. Hasar almak (`≥ 5` hasar, parry hariç) bonusu **+%5'e sıfırlar**. | Proc CD **0.5 sn** (`30` tick) olur, maksimum crit bonusu **+%35**'e çıkar. | [Wiki: Tin Enchantment](https://fargosmods.wiki.gg/wiki/Tin_Enchantment) · [TinEnchant.cs#L55-L121](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/Accessories/Enchantments/TinEnchant.cs#L55-L121) |
| **`Adamantite Enchantment`** | `01-Sistemler`: "Mermileri üçe böler" / `item-catalog`: "+%30'a kadar dinamik rampa". | **Mermi bölme YOKTUR.** Doğrudan mermi atan silahlarda **+%20 atış hızı** (`0.2f`) verir, ancak **14°'ye kadar rastgele saçılma (spread)** ekler. **Homing (güdümlü) silah/cephaneliklerde bonus yarılanır (+%10).** (`Night's Edge`, `True Night's Edge`, `Excalibur`, `True Excalibur`, `Terra Blade`, `Horseman's Blade`, mızraklar ve held-proj hariç.) | Atış hızı bonusu **+%33** (`0.33f`) olur (homing silahlarda **+%16.5**). | [Wiki: Adamantite Enchantment](https://fargosmods.wiki.gg/wiki/Adamantite_Enchantment) · [AdamantiteEnchant.cs#L61-L136](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/Accessories/Enchantments/AdamantiteEnchant.cs#L61-L136) |
| **`Hallowed Enchantment`** | `01-Sistemler`: "Bedava dodge" / `item-catalog`: "İksirler +%40 daha fazla canı 10 sn'ye yayarak verir". | **Dodge VERMEZ; 10 sn HoT YOKTUR.** Tüm iyileştirme kaynaklarının etkinliğini **+%10** (`1.1f`) artırır. İyileştirme iksiri içmek yakındaki düşman mermilerini iten şok dalgası yaratır (1 sn / `60` tick). İyileştirme iksirleri max HP'nin **+100 üstüne kadar overheal** yapabilir (zamanla azalır). | İyileştirme bonusu **+%15** (`1.15f`), max overheal **+150 HP**, şok dalgası süresi **2 sn** (`120` tick). | [Wiki: Hallowed Enchantment](https://fargosmods.wiki.gg/wiki/Hallowed_Enchantment) · [HallowEnchant.cs#L64-L118](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/Accessories/Enchantments/HallowEnchant.cs#L64-L118) |
| **`Wizard Enchantment`** | `Crystal Ball`'da üretilir; altındaki Enchantment'ı Force seviyesine yükseltir. | **`Enchanted Tree`**'de üretilir (`Crystal Ball` malzeme olarak gerekir → **HM kapılı**). Aksesuar sütununda **hemen altındaki** tekil Enchantment'ı Force/Wizard seviyesine yükseltir. | Kendi başına yükselticidir (`WizardEffect: ""`). | [Wiki: Wizard Enchantment](https://fargosmods.wiki.gg/wiki/Wizard_Enchantment) · [WizardEnchant.cs#L150-L185](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/Accessories/Enchantments/WizardEnchant.cs#L150-L185) |
| **`Fossil Enchantment`** | Kemikler 20 HP iyileştirir; 50 HP ile dirilirsin. | Yeterli hasar alınca toplanabilir kemikler düşer (**10 HP** iyileştirir). 0 HP'de **40 HP ile dirilirsin** ve etrafa kemik saçarsın. | Dirilme canı **200 HP**'ye çıkar ve dirilme kemik sayısı **2 katına** çıkar. | [Wiki: Fossil Enchantment](https://fargosmods.wiki.gg/wiki/Fossil_Enchantment) · [Items.hjson (FossilEnchant)](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Localization/en-US/Mods.FargowiltasSouls.Items.hjson) |
| **`Crimson Enchantment`** | 7 sn hasar almazsan aldığın hasarın yarısını iyileştirir + %10 Max HP + Creeper kalkanı. | **TAMAMEN YENİLENDİ:** `Potion Sickness` yokken saldırıların **can çalar (lifesteal)** ve **+%25 hareket hızı** kazanırsın. | Hareket hızı ve lifesteal artar. | [Wiki: Crimson Enchantment](https://fargosmods.wiki.gg/wiki/Crimson_Enchantment) · [Items.hjson (CrimsonEnchant)](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Localization/en-US/Mods.FargowiltasSouls.Items.hjson) |
| **`Molten Enchantment`** | Inferno aurası içindeki düşmanlar **1.2x (+%20)** ekstra hasar alır. | Savaşta ısı yayar, yakındaki düşmanları yakar; bu ateşle yanan herhangi bir düşman varken **+%15 hasar** kazanırsın. | Inferno halkası büyür/daha çok vurur, hasar bonusu **+%25**'e çıkar. | [Wiki: Molten Enchantment](https://fargosmods.wiki.gg/wiki/Molten_Enchantment) · [Items.hjson (MoltenEnchant)](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Localization/en-US/Mods.FargowiltasSouls.Items.hjson) |
| **`Obsidian Enchantment`** | Lav bağışıklığı, lavda veya çıkınca 10 sn patlama, debuff'ta ateş mermisi, `Ash Wood` içerir. | Lav ve ateş debuff'ları hasar vermez; lavda normal yüzme (`Lava Wet` buff'ı). Üzerinde debuff veya `Lava Wet` varken saldırıların **ateş patlamaları** üretir. | Patlamalar **her zaman** aktif olur; debuff veya `Lava Wet` altında daha fazla hasar verir. | [Wiki: Obsidian Enchantment](https://fargosmods.wiki.gg/wiki/Obsidian_Enchantment) · [Items.hjson (ObsidianEnchant)](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Localization/en-US/Mods.FargowiltasSouls.Items.hjson) |
| **`Tungsten Enchantment`** | Melee boyut +%50+, whip menzil **+%20**, şok dalgası. | Melee silah boyutu **+%50**, whip menzili **+%25**. Diğer silahlar **2.5 sn CD** ile vuruş hasarının **%75'i** kadar şok dalgası üretir. | Melee boyut **+%70**, whip menzil **+%33**, şok dalgaları **3x daha büyük ve sık**. | [Wiki: Tungsten Enchantment](https://fargosmods.wiki.gg/wiki/Tungsten_Enchantment) · [Items.hjson (TungstenEnchant)](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Localization/en-US/Mods.FargowiltasSouls.Items.hjson) |
| **`Silver Enchantment`** | Parry yeteneği verir; başarılı parry **4x (`Striking Moment`)** hasar verir. | **YENİLENDİ:** Mükemmel zamanlı parry kısa süreliğine hasarını **+%100 (2x)** artırır ve kalkan koruma (shield guard) bekleme süresini azaltır. | Bekleme süresi daha da düşer, Parry Boost süresi **3 katına** çıkar. | [Wiki: Silver Enchantment](https://fargosmods.wiki.gg/wiki/Silver_Enchantment) · [Items.hjson (SilverEnchant)](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Localization/en-US/Mods.FargowiltasSouls.Items.hjson) |
| **`Bee Enchantment`** | Dost arıların %50 şansla Mega Bee çıkması. | **TAMAMEN YENİLENDİ:** **Uçuş (kanat)** ve yavaş düşüş verir; uçarken çiçek eker, olgun çiçeklere dokunmak (veya düşman değmesi) bal + arı sürüsü tetikler + `Hive Pack` etkisi (dost arı gücü). | Kanat gücü ve arı sürüsü hasarı artar. | [Wiki: Bee Enchantment](https://fargosmods.wiki.gg/wiki/Bee_Enchantment) · [Items.hjson (BeeEnchant)](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Localization/en-US/Mods.FargowiltasSouls.Items.hjson) |
| **`Necro Enchantment`** | Boss her %10 HP kaybında kemik yığını düşürür, mini-guardian çıkarır. | Ölen düşmanlar kemik yığını düşürür (dokununca max HP'nin %25'i, en fazla 10.000 hasarlı dost Dungeon Guardian). Bosslar her **%10 HP kaybında** max HP'lerinin **%2.5'i** kadar vuran kemik yığını düşürür. | Mezarlar büyür, havada süzülür ve yakındayken oyuncuya hafifçe yönelir (homing). | [Wiki: Necro Enchantment](https://fargosmods.wiki.gg/wiki/Necro_Enchantment) · [Items.hjson (NecroEnchant)](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Localization/en-US/Mods.FargowiltasSouls.Items.hjson) |
| **`Spectre Enchantment`** | Ruhlar **20 HP** iyileştirir; 100 HP ile hayalet dirilme. | Yeterli hasar alınca toplanabilir ruhlar düşer (**10 HP** iyileştirir ve en yakın düşmana saldırır). 0 HP'de **100 HP** ile 5 sn dokunulmaz/hızlı/sonsuz uçuşlu hayalet olarak dirilirsin (saldıramazsın). | Dirilme canı **200 HP**, dirilme ruh sayısı **2x**, ruh hasarı **2x**. | [Wiki: Spectre Enchantment](https://fargosmods.wiki.gg/wiki/Spectre_Enchantment) · [Items.hjson (SpectreEnchant)](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Localization/en-US/Mods.FargowiltasSouls.Items.hjson) |
| **`Titanium Enchantment`** | 20 shard → %10–%30 DR + debuff direnci, 15 sn CD. | **Büyük ölçüde aynı:** Saldırarak 20 Titanium Shard biriktirir; maksimumda debuff direnci + mesafeye göre **%10–%30 DR** (ilk vuruştan sonra birkaç sn sürer, 15 sn CD). | Titanium Shield süresi uzar ve **maksimum DR +%10 artar (→ %40'a kadar)**. | [Wiki: Titanium Enchantment](https://fargosmods.wiki.gg/wiki/Titanium_Enchantment) · [Items.hjson (TitaniumEnchant)](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Localization/en-US/Mods.FargowiltasSouls.Items.hjson) |
| **`Beetle Enchantment`** | Saldırı/savunma böcekleri (seviye 2/3) + **+%50 kanat uçuş süresi**. | **TAMAMEN YENİLENDİ:** Uçuş bonusu YOK. Düşmanlara vurarak **6 böceğe kadar** biriktirir; her böcek **+%2.5 DR** (max **%15 DR**) verir ve yakındaki düşmanlara saldırır. Hasar alınca 3 böcek ölür. | Böcek tavanı **9 böceğe** (max **%22.5 DR**) çıkar ve birikim hızlanır. | [Wiki: Beetle Enchantment](https://fargosmods.wiki.gg/wiki/Beetle_Enchantment) · [Items.hjson (BeetleEnchant)](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Localization/en-US/Mods.FargowiltasSouls.Items.hjson) |
| **`Valhalla Knight Enchantment`** | Binekte **+15 Defense**, **+%15 iyileşme**, dash, çift zıplama, Ballista güçlendirme. | **YENİLENDİ:** `+15 Defense` ve `+%15 iyileşme` **KALDIRILDI**. Binek ivme/hız/zıplama **1.5x**; binekteyken yatay & dikey dash, çift zıplama, düşme hasarı bağışıklığı ve inmeden kanca (hook) kullanımı. | Binek ivmelenme bonusu **2x**'e çıkar. | [Wiki: Valhalla Knight Enchantment](https://fargosmods.wiki.gg/wiki/Valhalla_Knight_Enchantment) · [Items.hjson (ValhallaKnightEnchant)](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Localization/en-US/Mods.FargowiltasSouls.Items.hjson) |
| **`Shadow Enchantment`** | Hareket hızı/çeviklik, `Rotting` bağışıklığı, `Cursed Inferno` atan Mini Eater. | **TAMAMEN YENİLENDİ:** Etrafında **2 Shadow Orb** döner; bir Shadow Orb'a saldırmak güdümlü gölge enerjisi patlaması salar. | Shadow Orb sayısı artar. | [Wiki: Shadow Enchantment](https://fargosmods.wiki.gg/wiki/Shadow_Enchantment) · [Items.hjson (ShadowEnchant)](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Localization/en-US/Mods.FargowiltasSouls.Items.hjson) |

---

## 4. Eternity Mode Silah, Cephane, Zırh ve Aksesuar Denge Değişiklikleri (`EModeItemBalance.cs` — 1.7.3.7 vs. 2.0)

> **Not:** Vanilla silahların taban hasar/useTime değerleri Fargo's Souls deposunda tanımlı değildir (vanilla Terraria kaynak kodundadır); bu yüzden aşağıda yalnızca Fargo's Souls 2.0 `EModeItemBalance.cs` ve `EModeGlobalProjectile.cs` içinde doğrudan doğrulanmış Eternity çarpanları/değişiklikleri verilmiştir. Vanilla taban statları için [terraria.wiki.gg](https://terraria.wiki.gg/wiki/Weapons) referans alınmalıdır (doğrudan okunmayan vanilla taban sayılar burada tahmin edilmemiştir).

### 4.1. Kritik 1.7.3.7 → 2.0 Silah Değişiklikleri (Özellikle İstenen Silahlar)

| Silah | Eski (1.7.3.7) Eternity Etkisi | Doğrulanmış 2.0 (*Returnal*) Eternity Etkisi | Kaynak URL |
| :--- | :--- | :--- | :--- |
| **`Zenith`** | `localNPCHitCooldown` 15 → **50** (Pre-Abom) / **30** (Post-Abom) / **15** (Post-Mutant). | **AYNEN DEVAM EDİYOR:** Vuruş hızı ağır nerfli (`localNPCHitCooldown`: 15 → **50** Pre-Abom = **-70% vuruş hızı**, **30** Post-Abom = **-50% vuruş hızı**, **15** Post-Mutant = **nerf kalkar**). *(Calamity varsa devre dışı.)* | [Wiki: Eternity Weapons](https://fargosmods.wiki.gg/wiki/Eternity_Mode/General_Changes/Weapons) · [EModeItemBalance.cs#L425-L443](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/EModeItemBalance.cs#L425-L443) · [EModeGlobalProjectile.cs#L444-L452](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Projectiles/EModeGlobalProjectile.cs#L444-L452) |
| **`Star Cannon`** | Hasar **-%40** (`0.6f`). | **AYNEN DEVAM EDİYOR:** Hasar **-%40** (`balanceNumber = 0.6f`). | [EModeItemBalance.cs#L99-L102](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/EModeItemBalance.cs#L99-L102) |
| **`Super Star Shooter`** (`SuperStarCannon`) | Maksimum delme (pierce) **7** ile sınırlı. | **NERF KALDIRILDI!** 2.0 `EModeItemBalance.cs` ve `EModeGlobalProjectile.cs` içinde `SuperStarCannon` yer almıyor (vanilla delme geri geldi). | [1.7.3.7 EModeItemBalance.cs#L129-L132](https://github.com/Fargo-Team/FargosSoulsMod/blob/master/Content/Items/EModeItemBalance.cs#L129-L132) vs. [2.0 EModeItemBalance.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/EModeItemBalance.cs) |
| **`Daedalus Stormbow`** | Hız **-%30** (`0.7f`). | **AYNEN DEVAM EDİYOR:** Hız **-%30** (`balanceNumber = 0.7f`). | [EModeItemBalance.cs#L161-L164](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/EModeItemBalance.cs#L161-L164) |
| **`Snowman Cannon`** | Hız **-%30** (`0.7f`). | **NERF KALDIRILDI!** 2.0 `EModeItemBalance.cs` içinde yok. | [1.7.3.7 EModeItemBalance.cs#L450-L453](https://github.com/Fargo-Team/FargosSoulsMod/blob/master/Content/Items/EModeItemBalance.cs#L450-L453) vs. [2.0 EModeItemBalance.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/EModeItemBalance.cs) |
| **`Demon Scythe`** | Evil Boss öncesi hasar & hız **-%40** (`0.6f`). | **NERF KALDIRILDI!** 2.0 `EModeItemBalance.cs` içinde yok (Evil Boss öncesi tam güçte!). | [1.7.3.7 EModeItemBalance.cs#L185-L194](https://github.com/Fargo-Team/FargosSoulsMod/blob/master/Content/Items/EModeItemBalance.cs#L185-L194) vs. [2.0 EModeItemBalance.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/EModeItemBalance.cs) |
| **`Betsy's Wrath`** (`ApprenticeStaffT3`) | Vanilla `-40` Defense (`Betsy's Curse`). | **NERFLENDİ:** Eternity Mode'da `Betsy's Curse` savunma kırma **-40 → -25 Defense** (`modifiers.Defense.Flat += 15; //25 total ap`) ve süresi kısaltıldı! | [EModeItemBalance.cs#L384-L386](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/EModeItemBalance.cs#L384-L386) · [FargoSoulsGlobalNPC.cs#L1404-L1407](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/Globals/FargoSoulsGlobalNPC.cs#L1404-L1407) |
| **`Vampire Knives`** | Can çalma nerfi. | **NERFLİ:** Can %33.3 üstündeyken lifesteal hızı yarılanır (`1/2`), %66.7 üstündeyken tekrar düşer (**`1/3` lifesteal hızı**). | [EModeItemBalance.cs#L291-L293](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/EModeItemBalance.cs#L291-L293) · [EModeGlobalProjectile.cs#L459-L469](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Projectiles/EModeGlobalProjectile.cs#L459-L469) |

### 4.2. Rehberlerde Kullanılan Diğer Tüm Ana Silahların 2.0 Eternity Durumu

#### Nerflenen / Değişen Büyük Meta Silahlar (`2.0/Content/Items/EModeItemBalance.cs`)
| Silah | 2.0 Eternity Değişikliği | Çarpan / Detay | Satır |
| :--- | :--- | :--- | :--- |
| **`Starfury`** | **Nerf** | Hasar **-%20** (`0.8f`) | `L71-74` |
| **`Musket` / `The Undertaker`** | **Nerf** | Hız **-%25** (`0.75f`) | `L84-92` |
| **`Molten Fury`** | **Nerf** | Hasar **-%25** (`0.75f`) | `L104-107` |
| **`Handgun`** | **Nerf** | Hasar **-%15** (`0.85f`) | `L135-138` |
| **`Phoenix Blaster`** | **Nerf** | Hasar **-%20** (`0.8f`) | `L144-147` |
| **`Morning Star`** (`MaceWhip`) | **Nerf** | Hasar **-%30** (`0.7f`) | `L254-257` |
| **`Spectre Staff`** | **Nerf** | Hasar **-%30** (`0.7f`) | `L275-278` |
| **`Xeno Staff`** | **Nerf** | Hasar **-%30** (`0.7f`) | `L326-329` |
| **`Laser Machinegun`** | **Nerf** | Hasar **-%25** (`0.75f`) | `L331-334` |
| **`Charged Blaster Cannon`** | **Nerf** | Hasar **-%20** (`0.8f`) | `L336-339` |
| **`Bat Scepter`** | **Nerf** | Hasar **-%20** (`0.8f`) | `L357-360` |
| **`Razorpine`** | **Nerf** | Hasar **-%30** (`0.7f`) *(1.7.3.7'de -%20 idi, 2.0'da daha sert!)* | `L364-367` |
| **`Blizzard Staff`** | **Nerf** | Hasar **-%30** & Hız **-%30** (`0.7f`) | `L369-372` |
| **`Aerial Bane`** (`DD2BetsyBow`) | **Nerf** | Havadaki düşmanlara bonus **1.15x**'e düşürüldü | `L380-382` |
| **`Solar Eruption`** | **Buff / Fix** | Hasar **+%25** (`1.25f`) + Melee damage bug fix | `L393-396` |
| **`Daybreak`** | **Fix** | Melee damage bug fix (`MeleeDamageBugFix`) | `L389-391` |
| **`Phantasm`** | **Nerf** | Hasar **-%20** (`0.8f`) | `L398-403` |
| **`Nebula Arcanum` & `Nebula Blaze`** | **Nerf** | Hasar **-%20** (`0.8f`) | `L399-403` |
| **`Stardust Dragon Staff`** | **Nerf** | Hasar **-%33** (`0.67f`) | `L405-408` |
| **`Last Prism`** | **Nerf** | Hasar **-%25** (`0.75f`) | `L410-413` |
| **`Lunar Portal Staff`** (`MoonlordTurretStaff`) | **Nerf** | Hasar **-%50** (`0.5f`) | `L415-418` |
| **`Rainbow Crystal Staff`** | **Nerf** | Hasar **-%60** (`0.4f`) *(1.7.3.7'de -%40 idi!)* | `L420-423` |
| **Tüm Kamçılar (Whip Stacking)** | **Nerf** | Çoklu kamçı tag damage birikmesi (whip stacking) azaltılmış etki verir (`Firecracker` hariç). | `L802-809` |
| **Tüm Minyonlar (`MinionStack` & `SummonMulticlass`)** | **Sistemik Nerf** | Aynı minyondan 3+ kopya çağrılınca hasar azalan verime girer (12'de tavan); başka sınıf silahıyla saldırırken minyon hasarı düşer (OOA hariç). | [EModeBalance.hjson#L31-L32](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Localization/en-US/Mods.FargowiltasSouls.EModeBalance.hjson#L31-L32) |

#### 2.0 Eternity'de Hasar/Hız Nerfi OLMAYAN Ana Meta Silahlar (Doğrulandı)
Aşağıdaki silahların 2.0 `EModeItemBalance.cs` içinde hasar veya hız nerfi **YOKTUR**:
- `Night's Edge`, `True Night's Edge`, `Terra Blade` *(1.4.4 kılıçlar; `SwordRework` hariç tutulmuştur)*
- `Blade Staff` (`Smolstar`), `Sanguine Staff`, `Terraprisma` (`EmpressBlade`), `Stardust Cell Staff` *(yalnızca genel `MinionStack`/`SummonMulticlass` kurallarına tabidir)*
- `Vortex Beater`, `Megashark`, `Tsunami`, `Beenades`, `Bee's Knees`, `Hellwing Bow`, `S.D.M.G.`
- `Razorblade Typhoon`, `Golden Shower`
- `Fetid Baghnakhs` *(1.7'de zaten yorum satırındaydı, 2.0'da tamamen yok)*

#### Diğer Kritik 2.0 Eternity Ekipman/Cephane/İksir Nerfleri (`EModeItemBalance.cs` & `EModePlayer.cs`)
| Eşya | 2.0 Eternity Etkisi | Kaynak URL |
| :--- | :--- | :--- |
| **`Chlorophyte Bullet`** | Güdümlü (homing) menzili **0.5x**'e düşürüldü. | [EModeBalance.hjson#L57](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Localization/en-US/Mods.FargowiltasSouls.EModeBalance.hjson#L57) |
| **`Hallowed Armor` (`Holy Protection`)** | Dodge bekleme süresi **30 sn → 45 sn**'ye çıkarıldı! | [EModeBalance.hjson#L14](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Localization/en-US/Mods.FargowiltasSouls.EModeBalance.hjson#L14) |
| **`Cross Necklace`** | Hızlı ardışık vuruşlarda uzun i-frame tetiklenmez (`CrossNecklaceTimer`). | [EModeBalance.hjson#L43](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Localization/en-US/Mods.FargowiltasSouls.EModeBalance.hjson#L43) |
| **`Ironskin Potion`** | Pre-Hardmode'da **+8 Def → +4 Def** (`Player.statDefense -= 4`). | [EModePlayer.cs#L165-L168](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/ModPlayers/EModePlayer.cs#L165-L168) |
| **`Wrath` & `Rage` Potions** | Evil Boss öncesi **+%10 → +%5** (`-0.05f` / `-5f`). | [EModePlayer.cs#L155-L163](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/ModPlayers/EModePlayer.cs#L155-L163) |
| **`Rod of Discord` (`Chaos State`)** | `Chaos State` aktifken **-40% Hasar, -40% Defense, -40% DR**! | [EModePlayer.cs#L148-L153](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/ModPlayers/EModePlayer.cs#L148-L153) |
| **`Avenger Emblem`** | **Buff:** Hasar bonusu +%12 → **+%15** (+%3). | [EModeGlobalItem.cs#L192-L199](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/EModeGlobalItem.cs#L192-L199) |

---

## 5. Reforge & Endgame Matematiği (`EModeGlobalItem.cs` & Presence Debuff'ları)

### 5.1. 2.0 Eternity Aksesuar Reforge Rework'ü (Stage 2 Motoru İçin KRİTİK!)

| Reforge (Prefix) | Vanilla / Classic / Expert | Doğrulanmış 2.0 Eternity / Masochist Etkisi | Kaynak URL |
| :--- | :--- | :--- | :--- |
| **`Warding`** | +4 Defense | **Pre-Hardmode: +2 Defense** (`statDefense -= 2`) · **Hardmode+: +4 Defense** | [EModeGlobalItem.cs#L96-L97](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/EModeGlobalItem.cs#L96-L97) |
| **`Guarding`** | +2 Defense | **Pre-Hardmode: +1 Defense** (`statDefense -= 1`) · **Hardmode+: +2 Defense** | [EModeGlobalItem.cs#L94-L95](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/EModeGlobalItem.cs#L94-L95) |
| **`Hard`** | +1 Defense | **+1.5% DR** (`statDefense -= 1; endurance += 0.015f`) | [EModeGlobalItem.cs#L98-L102](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/EModeGlobalItem.cs#L98-L102) |
| **`Armored`** | +3 Defense | **+3% DR** (`statDefense -= 3; endurance += 0.03f`) — *Top-tier DR reforge'u!* | [EModeGlobalItem.cs#L103-L107](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/EModeGlobalItem.cs#L103-L107) |
| **`Wild` / `Rash` / `Intrepid` / `Violent`** | +1% / +2% / +3% / +4% Melee Speed | **+0.5% / +1.0% / +1.5% / +2.0% Evrensel Attack Speed** (`newViolentBaseAttackSpeed = 0.005f`, tüm sınıflar!) | [EModeGlobalItem.cs#L36](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/EModeGlobalItem.cs#L36) · [EModeGlobalItem.cs#L108-L113](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/EModeGlobalItem.cs#L108-L113) |
| **`Menacing`** | +4% Hasar | **Değişmedi (+4% Hasar)** | [EModeGlobalItem.cs#L89-L114](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/EModeGlobalItem.cs#L89-L114) |
| **`Lucky`** | +4% Crit | **Değişmedi (+4% Crit)** | [EModeGlobalItem.cs#L89-L114](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/EModeGlobalItem.cs#L89-L114) |

### 5.2. `Abominable Presence`, `Mutant Presence` ve `Mutant Fang` — Eski vs. 2.0 Gerçeği

| Debuff | Eski Rehber / 1.x İddiası | Doğrulanmış 2.0 (*Returnal*) Gerçeği | Stage 2 Reforge Etkisi | Kaynak URL |
| :--- | :--- | :--- | :--- | :--- |
| **`Abominable Presence`** (`AbomPresenceBuff`) | -15 Defense, -15% DR, Dodge KAPALI, Lifesteal KAPALI, Chaos State. | **SADECE `player.moonLeech = true` (Can çalma kapalı)!** `noDodge` ve `bleed` yorum satırına alınmıştır; **Defense veya DR düşürmez!** | Defense & DR tam verimle çalışır; `Warding`/`Armored` hâlâ etkilidir (hasar yüksekliği nedeniyle `Menacing`/`Lucky` ile yarışır). | [AbomPresenceBuff.cs#L22-L27](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Buffs/Boss/AbomPresenceBuff.cs#L22-L27) · [Buffs.hjson](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Localization/en-US/Mods.FargowiltasSouls.Buffs.hjson) |
| **`Mutant Presence`** (`MutantPresenceBuff`) | **Defense ×0.5, DR ×0.5**, Dodge KAPALI, Lifesteal KAPALI, Soul toggle kapalı. | **DEFENSE VE DR YARIYA İNMEZ!** Kesin etkiler: `noDodge = true` (Dodge kapalı), `moonLeech = true` (Lifesteal kapalı), `GrazeRadius *= 0.5f` (Graze yarıçapı yarıya iner), **iyileştirme `×0.8` (-%20 heal)**, `MutantsPresenceAffects` Soul toggle'ları kapanır. | **Defense ve DR doğrudan yarıya düşmez!** Ancak `Mutant Fang` vuruşta `-10 Def` / `-30% DR` verdiği ve boss vuruşları çok yüksek olduğu için `Menacing`/`Lucky` (ve gerekirse `Armored` DR) öncelikli kalır. | [MutantPresenceBuff.cs#L21-L27](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Buffs/Boss/MutantPresenceBuff.cs#L21-L27) · [FargoSoulsPlayer.cs#L1428-L1429](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/ModPlayers/FargoSoulsPlayer.cs#L1428-L1429) |
| **`Mutant Fang`** (Vuruş Debuff'ı) | Max HP erimesi + Defense/DR düşüşü. | `moveSpeed *= 0.9f`, **`statDefense -= 10`**, **`endurance -= 0.3f` (-%30 DR)**, **`AttackSpeed -= 0.1f` (-%10)** + DoT/healing kısıtları. | Hasar yenirse DR sert düşer; no-hit / hızlı kill (`Menacing`/`Lucky`) kritik öneme sahiptir. | [UpdatesPlayer.cs#L828-L834](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/ModPlayers/UpdatesPlayer.cs#L828-L834) |

---

## 6. Stage 2 (`score_builds.py`) İçin Özet Eylem Listesi

1. **DR Formülünü Güncelle:** Eternity/Masochist modda `%75` clamp yerine `dr >= 0.15 ? 1 - 0.85 ** (dr / 0.15) : dr` formülünü uygula.
2. **Pre-HM `Warding` Nerfini ve `Armored` DR Reforge'unu Ekle:** Eternity/Masochist'te Pre-HM `Warding = +2 Def` (HM+ `+4 Def`), `Armored = +3% DR`, `Violent = +2% universal Attack Speed`.
3. **Slot Limitlerini & `Mutant's Pact` Kapısını Düzelt:** `Mutant's Pact` **Post-Lunatic Cultist** (Eternity/Masochist) +1 Fargo-only slotudur (`AGENTS.md`'deki "Post-Mutant" ifadesi güncellenmelidir).
4. **Presence Debuff Katsayılarını Düzelt:** `Abominable Presence` artık Defense/DR düşürmez; `Mutant Presence` artık Defense/DR'yi yarıya indirmez (`×0.8` heal + dodge/lifesteal kapalı + 0.5x graze); `Masochist` artık `+10%` küresel düşman DR vermez (`npc.damage * 0.9f`).
5. **Silah Çarpanlarını 2.0'a Güncelle:** `Zenith` (-70% Pre-Abom / -50% Post-Abom), `Star Cannon` (-40%), `Daedalus Stormbow` (-30% hız), `Betsy's Curse` (-25 Def), `Phantasm`/`Nebula Blaze` (-20%), `Stardust Dragon` (-33%), `Last Prism` (-25%), `Razorpine` (-30%), `Blizzard Staff` (-30% dmg & speed); `Demon Scythe`, `Snowman Cannon` ve `Super Star Shooter` nerflerini **kaldır**.
6. **Enchantment Statlarını 2.0'a Güncelle:** `Tin` (+5%→+25% / Wiz +35%), `Adamantite` (+20% / Wiz +33% hız, homing yarılanır), `Hallowed` (+10% / Wiz +15% heal + 100/150 overheal, dodge/HoT yok), `Molten` (+15% / Wiz +25%), `Beetle` (6→9 böcek × 2.5% DR = 15%/22.5% DR, uçuş yok), `Valhalla Knight` (Def/heal yok, 1.5x/2x binek), `Crimson` (Potion Sickness yokken lifesteal + %25 hız).
