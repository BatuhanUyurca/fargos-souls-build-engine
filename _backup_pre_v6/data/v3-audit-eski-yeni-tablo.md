> **ESKİ:** Tarihçe için duruyor. Güncel değerler `data/score_builds.py` içinde, farklar [v4-degisiklikler.md](./v4-degisiklikler.md) dosyasında.

# v3 Aşama 1 Denetim Raporu — Eski / Yeni Karşılaştırma Tablosu ve Aşama 2 Planı

> **Durum:** **AŞAMA 1 TAMAMLANDI — KULLANICI ONAYI İÇİN DURDURULDU.**
> Bu aşamada `score_builds.py`, `export_site_data.py`, Türkçe `.md` rehberleri ve `site/` dosyalarına **hiçbir değişiklik yapılmamıştır**.
>
> **Ön Hazırlık Doğrulaması:**
> - `_backup_pre_v3/` tam yedeği doğrulandı (**19/19 dosya** eksiksiz).
> - `AGENTS.md` doğrulandı (`10,019` bayt; ancak §4.3'te `Mutant's Pact` kapısı konusunda kaynak kodla çelişki tespit edildi — Bölüm 1'de işaretlenmiştir).
>
> **Doğrulama Politikası (Sıfır Tahmin):**
> - **35 Boss verisi:** `https://fargosmods.wiki.gg` ve `https://terraria.wiki.gg` MediaWiki API'lerinden canlı doğrulandı ([v3-audit-bosses.md](file:///c:/Users/uyurc/OneDrive/Desktop/ter/data/v3-audit-bosses.md)).
> - **2.0 (*Returnal*) mekanikleri, Enchantment'lar ve silah nerf'leri:** Resmi açık kaynak `Fargo-Team/FargosSoulsMod` `2.0` dalı (vs. `1.7.3.7` `master` dalı) C# kaynak kodu ve `en-US` lokalizasyon dosyalarından birebir doğrulandı + ilgili wiki URL'leri eklendi ([v3-audit-items-rules.md](file:///c:/Users/uyurc/OneDrive/Desktop/ter/data/v3-audit-items-rules.md)).
> - Doğrudan doğrulanamayan, wiki'de `??`/`???` olan veya infobox'ta yer almayan **hiçbir sayı tahmin edilmedi**; tamamı açıkça **`DOĞRULANMADI`** olarak işaretlendi.

---

## Bölüm 1: Sistem & Formül Eski / Yeni Tablosu

### 1.1. Damage Reduction (DR) Formülü — 2.0 (*Returnal*) Değişikliği

| Özellik | Eski Sistem / `score_builds.py` İddiası | Doğrulanmış 2.0 (*Returnal*) Gerçeği | Kaynak URL |
| :--- | :--- | :--- | :--- |
| **%75 Sert DR Tavanı (`DR_CAP = 0.75`)** | Oyuncu DR'si `%75` seviyesinde sert kesilir (hard cap). | **KALDIRILDI.** `%15` DR üstünde yumuşak azalan verim (diminishing returns) uygulanır. | [Wiki: 2.0 (Souls)](https://fargosmods.wiki.gg/wiki/2.0_(Souls)) · [HitEffectsPlayer.cs#L239-L252](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Core/ModPlayers/HitEffectsPlayer.cs#L239-L252) |
| **Geçerlilik Koşulu** | Tüm zorluklarda aynı cap uygulanıyordu. | Yalnızca **Eternity / Masochist Mode** aktifken (`ModeHandler.EternityMode`) ve Calamity yokken çalışır. **Classic / Expert** (Eternity kapalı) modlarda vanilla toplamsal DR geçerlidir. | [HitEffectsPlayer.cs#L242](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Core/ModPlayers/HitEffectsPlayer.cs#L242) |
| **Kesin DR Formülü** | `min(dr_raw, 0.75)` | `dr_raw < 0.15` ise `dr_eff = dr_raw`; `dr_raw >= 0.15` ise **`dr_eff = 1 - 0.85 ** (dr_raw / 0.15)`** | [HitEffectsPlayer.cs#L248-L250](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Core/ModPlayers/HitEffectsPlayer.cs#L248-L250) |

**2.0 Efektif DR Referans Değerleri:** `15% → 15.00%` · `25% → 23.73%` · `30% → 27.75%` · `45% → 38.59%` · `60% → 47.80%` · `75% → 55.63%` *(eski modele göre -19.37 puan!)* · `100% → 66.15%`.

---

### 1.2. Dört Zorluk Modu, Savunma Çarpanları ve Kesin Aksesuar Slot Sınırları

> **KRİTİK ÇELİŞKİ (`AGENTS.md` §4.3 vs. 2.0 Kaynak Kodu):**
> `AGENTS.md` §4.3'te `Mutant's Pact` için *"Mutant yenildikten sonra"* yazmaktadır. Oysa **Fargo's Souls 2.0 kaynak kodu (`EModeNPCLoot.cs#L219-L224`)** `Mutant's Pact`'ın **Lunatic Cultist (`NPCID.CultistBoss`)** Eternity düşüşü olduğunu kesin olarak kanıtlamaktadır (`data/item-catalog.md` §0.6 ile uyumludur). Bu slot (`EModeAccessorySlot.cs#L20-L38`) **yalnızca `BaseEnchant`, `BaseForce`, `BaseSoul`** (ve `AllowedSoulItemExceptions`) kabul eder ve yalnızca Eternity/Masochist'te aktiftir. Aşama 2'de `AGENTS.md` §4.3 bu gerçeğe göre güncellenmelidir.

| Zorluk Modu | Dünya + Mod | Savunma Çarpanı ($k_{\text{diff}}$) | Pre-HM Slot | Post-WoF (`Demon Heart`) | Post-Cultist (`Mutant's Pact`) | Eternity Drop / Soul | Kaynak URL |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Classic (Normal)** | Classic (Eternity KAPALI) | **0.50x** | **5** | **5** | **5** *(Pact yok/kapalı)* | KAPALI | [Terraria Wiki: Defense](https://terraria.wiki.gg/wiki/Defense) · [EModeAccessorySlot.cs#L35-L38](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Common/EModeAccessorySlot.cs#L35-L38) |
| **Expert** | Expert (Eternity KAPALI) | **0.75x** | **5** | **6** *(+1 `Demon Heart`)* | **6** *(Pact yok/kapalı)* | KAPALI | [Terraria Wiki: Demon Heart](https://terraria.wiki.gg/wiki/Demon_Heart) · [EModeAccessorySlot.cs#L35-L38](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Common/EModeAccessorySlot.cs#L35-L38) |
| **Eternity** | Expert + `Mutant's Gift` | **0.75x** | **5** | **6** *(+1 `Demon Heart`)* | **6 + 1 Fargo-only = 7** *(Post-Cultist)* | AÇIK | [Wiki: Mutant's Pact](https://fargosmods.wiki.gg/wiki/Mutant%27s_Pact) · [EModeNPCLoot.cs#L219-L224](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Core/Globals/EModeNPCLoot.cs#L219-L224) · [MutantsPact.cs#L43-L52](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/Consumables/MutantsPact.cs#L43-L52) |
| **Masochist** | Master + `Mutant's Gift` | **1.00x** | **6** *(Master +1)* | **7** *(Master +1, `Demon Heart` +1)* | **7 + 1 Fargo-only = 8** *(Post-Cultist)* | AÇIK | [Terraria Wiki: Master Mode](https://terraria.wiki.gg/wiki/Master_Mode) · [EModeAccessorySlot.cs#L20-L38](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Common/EModeAccessorySlot.cs#L20-L38) |

| Masochist Kuralı | Eski Rehber İddiası | Doğrulanmış 2.0 (*Returnal*) Gerçeği | Kaynak URL |
| :--- | :--- | :--- | :--- |
| **Küresel +%10 Düşman DR** | Tüm düşmanlara `+%10` küresel DR verir. | **KALDIRILDI / YOKTUR.** `EModeGlobalNPC.cs` içinde Masochist küresel düşman DR çarpanı yoktur. | [EModeGlobalNPC.cs#L104-L113](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Core/Globals/EModeGlobalNPC.cs#L104-L113) |
| **Masochist Düşman Hasarı** | Saf Master hasar ölçeği. | Master tabanı üzerinden **`npc.damage = (int)(npc.damage * 0.9f)`** (-%10 hasar "un-stat-bloat-ening"); Master HP korunur. | [EModeGlobalNPC.cs#L108-L112](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Core/Globals/EModeGlobalNPC.cs#L108-L112) |

---

### 1.3. `Enchanted Tree` ve `Wizard Enchantment` İstasyon / İlerleme Kuralı

| Özellik | Eski Rehber İddiası | Doğrulanmış 2.0 (*Returnal*) Gerçeği | Kaynak URL |
| :--- | :--- | :--- | :--- |
| **Enchantment Üretim İstasyonu** | Pre-HM: Demon/Crimson Altar · HM (`Wizard` dahil): `Crystal Ball`. | **TÜM Enchantment'lar** (Pre-HM ve HM, `Wizard` dahil) **`Enchanted Tree`** istasyonunda üretilir. | [Wiki: 2.0 (Souls)](https://fargosmods.wiki.gg/wiki/2.0_(Souls)) · [WizardEnchant.cs#L183](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/Accessories/Enchantments/WizardEnchant.cs#L183) |
| **`Enchanted Tree` Erişimi** | Belirsiz / geç erişim sanılıyordu. | **Pre-Boss (oyunun en başı):** `DevianttStarterBag` açıldığında doğrudan verilir. | [DevianttStarterBag.cs#L36](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/Misc/DevianttStarterBag.cs#L36) |
| **`Wizard Enchantment` Kapısı** | `Crystal Ball` istasyonu yüzünden HM. | İstasyon `Enchanted Tree` olsa da **`Crystal Ball` doğrudan tarif malzemesidir** → hâlâ **kesinlikle Hardmode (Pre-Mech)** kapılıdır. | [WizardEnchant.cs#L163-L185](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/Accessories/Enchantments/WizardEnchant.cs#L163-L185) |

---

### 1.4. Aksesuar Reforge Rework'ü ve Endgame Presence Debuff'ları

| Kural / Debuff | Eski Rehber / 1.x İddiası | Doğrulanmış 2.0 (*Returnal*) Gerçeği | Kaynak URL |
| :--- | :--- | :--- | :--- |
| **`Warding`** | Her zaman `+4 Defense`. | Classic/Expert: `+4 Def` · **Eternity/Masochist Pre-HM: `+2 Defense`**, **HM+: `+4 Defense`**. | [EModeGlobalItem.cs#L96-L97](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeGlobalItem.cs#L96-L97) |
| **`Guarding`** | Her zaman `+2 Defense`. | **Eternity/Masochist Pre-HM: `+1 Defense`**, **HM+: `+2 Defense`**. | [EModeGlobalItem.cs#L94-L95](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeGlobalItem.cs#L94-L95) |
| **`Hard` / `Armored`** | `+1` / `+3 Defense`. | **Eternity/Masochist:** `Hard` → **`+1.5% DR`**, **`Armored` → `+3% DR`** (Defense vermez; en güçlü DR reforge'u!). | [EModeGlobalItem.cs#L98-L107](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeGlobalItem.cs#L98-L107) |
| **`Wild` / `Rash` / `Intrepid` / `Violent`** | `+1%` / `+2%` / `+3%` / `+4%` Melee Speed. | **Eternity/Masochist:** **`+0.5%` / `+1.0%` / `+1.5%` / `+2.0%` Evrensel Attack Speed** (tüm sınıflar). | [EModeGlobalItem.cs#L36](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeGlobalItem.cs#L36) · [EModeGlobalItem.cs#L108-L113](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeGlobalItem.cs#L108-L113) |
| **`Menacing` / `Lucky`** | `+4% Hasar` / `+4% Crit`. | **Değişmedi** (`+4% Hasar` / `+4% Crit`). | [EModeGlobalItem.cs#L89-L114](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeGlobalItem.cs#L89-L114) |
| **`Abominable Presence`** | `-15 Def`, `-15% DR`, Dodge & Lifesteal kapalı, Chaos State. | **SADECE `moonLeech = true` (Lifesteal kapalı).** **Defense/DR düşürmez, Dodge kapatmaz.** | [AbomPresenceBuff.cs#L22-L27](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Buffs/Boss/AbomPresenceBuff.cs#L22-L27) |
| **`Mutant Presence`** | **Defense `×0.5`, DR `×0.5`**, Dodge & Lifesteal kapalı, Soul toggle kapalı. | **DEFENSE VE DR YARIYA İNMEZ!** Kesin etki: Dodge kapalı (`noDodge`), Lifesteal kapalı (`moonLeech`), Graze yarıçapı `×0.5`, **iyileştirme `×0.8` (-%20 heal)**, ilgili Soul toggle'ları kapalı. | [MutantPresenceBuff.cs#L21-L27](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Buffs/Boss/MutantPresenceBuff.cs#L21-L27) · [FargoSoulsPlayer.cs#L1428-L1429](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Core/ModPlayers/FargoSoulsPlayer.cs#L1428-L1429) |
| **`Mutant Fang` (Vuruş Debuff'ı)** | Max HP erimesi + Def/DR düşüşü. | `moveSpeed ×0.9`, **`-10 Defense`**, **`-30% DR`** (`endurance -= 0.3f`), **`-10% AttackSpeed`** + DoT/iyileşme kısıtları. | [UpdatesPlayer.cs#L828-L834](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Core/ModPlayers/UpdatesPlayer.cs#L828-L834) |

---

## Bölüm 2: Enchantment & Silah Nerf'leri Eski / Yeni Tablosu

### 2.1. Enchantment Eski / Yeni Tablosu (17 Enchantment)

| Enchantment | Eski Rehber İddiası | Doğrulanmış 2.0 (*Returnal*) Temel Etkisi | Doğrulanmış 2.0 `Wizard` / Force Etkisi | Kaynak URL |
| :--- | :--- | :--- | :--- | :--- |
| **`Tin`** | Taban crit'i `%5`'e kilitler; her crit `+%5` (1 sn CD), tavan 2x (Wizard `%100`). | Taban crit'i **kilitlemez**: **`+%5` crit** ile başlar; her **2 sn** (`120` tick) crit vurunca `+%5` artar, **max `+%25`**. `≥ 5` hasar almak (parry hariç) `+%5`'e sıfırlar. | CD **0.5 sn** (`30` tick), max bonus **`+%35` crit**. | [Wiki](https://fargosmods.wiki.gg/wiki/Tin_Enchantment) · [TinEnchant.cs#L55-L121](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/Accessories/Enchantments/TinEnchant.cs#L55-L121) |
| **`Adamantite`** | Mermileri 3'e böler / `+%30` dinamik rampa. | **Mermi bölme YOK.** Doğrudan mermi atan silahlara **`+%20` atış hızı** + `14°`'ye kadar saçılma. **Homing silahlarda yarılanır (`+%10`).** *(1.4.4 kılıçlar/mızraklar/held-proj hariç.)* | **`+%33` atış hızı** (homing silahlarda **`+%16.5`**). | [Wiki](https://fargosmods.wiki.gg/wiki/Adamantite_Enchantment) · [AdamantiteEnchant.cs#L61-L136](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/Accessories/Enchantments/AdamantiteEnchant.cs#L61-L136) |
| **`Hallowed`** | Bedava dodge / iksirler `+%40` 10 sn HoT. | **Dodge ve 10 sn HoT YOK.** Tüm iyileştirme **`+%10`** (`1.1x`). İksir içmek 1 sn düşman mermilerini iten şok dalgası yaratır + **`+100 HP` overheal** (zamanla azalır). | İyileştirme **`+%15`** (`1.15x`), **`+150 HP` overheal**, **2 sn** şok dalgası. | [Wiki](https://fargosmods.wiki.gg/wiki/Hallowed_Enchantment) · [HallowEnchant.cs#L64-L118](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/Accessories/Enchantments/HallowEnchant.cs#L64-L118) |
| **`Wizard`** | `Crystal Ball`'da üretilir. | **`Enchanted Tree`**'de üretilir (`Crystal Ball` malzeme → **HM kapılı**). Altındaki tekil Enchantment'ı Force/Wizard seviyesine çıkarır. | Yükselticinin kendisidir. | [Wiki](https://fargosmods.wiki.gg/wiki/Wizard_Enchantment) · [WizardEnchant.cs#L150-L185](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/Accessories/Enchantments/WizardEnchant.cs#L150-L185) |
| **`Fossil`** | Kemikler `20 HP`; `50 HP` dirilme. | Hasar alınca **`10 HP`** iyileştiren kemikler düşer; 0 HP'de **`40 HP`** ile dirilirsin. | **`200 HP`** dirilme + **2x** kemik sayısı. | [Wiki](https://fargosmods.wiki.gg/wiki/Fossil_Enchantment) · [Items.hjson](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Localization/en-US/Mods.FargowiltasSouls.Items.hjson) |
| **`Crimson`** | 7 sn hasar almazsan yarı heal + `%10` HP + Creeper. | **YENİLENDİ:** `Potion Sickness` yokken saldırılar **lifesteal** yapar + **`+%25` hareket hızı**. | Hareket hızı ve lifesteal artar. | [Wiki](https://fargosmods.wiki.gg/wiki/Crimson_Enchantment) · [Items.hjson](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Localization/en-US/Mods.FargowiltasSouls.Items.hjson) |
| **`Molten`** | Inferno aurasında `1.2x` (`+%20`) hasar. | Yakındaki düşmanları yakar; bu ateşle yanan düşman varken **`+%15` hasar**. | Halka büyür, **`+%25` hasar**. | [Wiki](https://fargosmods.wiki.gg/wiki/Molten_Enchantment) · [Items.hjson](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Localization/en-US/Mods.FargowiltasSouls.Items.hjson) |
| **`Obsidian`** | Lav bağışıklığı, 10 sn patlama, debuff ateş mermisi. | Lav & ateş debuff bağışıklığı, lavda normal yüzme (`Lava Wet`). Debuff veya `Lava Wet` varken saldırılar **ateş patlaması** üretir. | Patlamalar **her zaman** aktif; debuff/`Lava Wet` altında daha güçlü. | [Wiki](https://fargosmods.wiki.gg/wiki/Obsidian_Enchantment) · [Items.hjson](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Localization/en-US/Mods.FargowiltasSouls.Items.hjson) |
| **`Tungsten`** | Melee boyut `+%50+`, whip menzil `+%20`. | Melee boyut **`+%50`**, whip menzili **`+%25`**. Diğer silahlar **2.5 sn CD** ile `%75` hasarlı şok dalgası üretir. | Melee **`+%70`**, whip **`+%33`**, şok dalgaları **3x** büyük/sık. | [Wiki](https://fargosmods.wiki.gg/wiki/Tungsten_Enchantment) · [Items.hjson](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Localization/en-US/Mods.FargowiltasSouls.Items.hjson) |
| **`Silver`** | Başarılı parry **4x (`Striking Moment`)** hasar. | **YENİLENDİ:** Mükemmel parry kısa süreliğine **`+%100` (2x) hasar** verir + kalkan koruma CD'si azalır. | CD daha da düşer, Parry Boost süresi **3x**. | [Wiki](https://fargosmods.wiki.gg/wiki/Silver_Enchantment) · [Items.hjson](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Localization/en-US/Mods.FargowiltasSouls.Items.hjson) |
| **`Bee`** | `%50` şansla Mega Bee. | **YENİLENDİ:** **Uçuş (kanat)** + yavaş düşüş; uçarken çiçek eker, olgun çiçekler bal + arı sürüsü tetikler + `Hive Pack` etkisi. | Kanat gücü ve arı sürüsü hasarı artar. | [Wiki](https://fargosmods.wiki.gg/wiki/Bee_Enchantment) · [Items.hjson](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Localization/en-US/Mods.FargowiltasSouls.Items.hjson) |
| **`Necro`** | Boss `%10` HP'de kemik yığını / mini-guardian. | Ölen düşmanlar kemik yığını düşürür (max HP `%25`, tavan `10,000` hasarlı Guardian). Bosslar her **`%10` HP kaybında** max HP'lerinin **`%2.5`** hasarlı yığın düşürür. | Mezarlar büyür, havada süzülür ve hafif homing yapar. | [Wiki](https://fargosmods.wiki.gg/wiki/Necro_Enchantment) · [Items.hjson](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Localization/en-US/Mods.FargowiltasSouls.Items.hjson) |
| **`Spectre`** | Ruhlar `20 HP`; `100 HP` dirilme. | Hasar alınca **`10 HP`** iyileştiren ve saldıran ruhlar düşer. 0 HP'de **`100 HP`** + 5 sn dokunulmaz/sonsuz uçuş hayalet dirilme (saldıramaz). | **`200 HP`** dirilme, **2x** ruh sayısı & **2x** ruh hasarı. | [Wiki](https://fargosmods.wiki.gg/wiki/Spectre_Enchantment) · [Items.hjson](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Localization/en-US/Mods.FargowiltasSouls.Items.hjson) |
| **`Titanium`** | 20 shard → `%10–%30` DR + debuff direnci (15 sn CD). | **Aynı:** 20 shard birikince debuff direnci + mesafeye göre **`%10–%30` DR** (15 sn CD). | Süre uzar, **max DR `+%10` artar (`%40`'a kadar)**. | [Wiki](https://fargosmods.wiki.gg/wiki/Titanium_Enchantment) · [Items.hjson](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Localization/en-US/Mods.FargowiltasSouls.Items.hjson) |
| **`Beetle`** | Saldırı/savunma böcekleri + `+%50` kanat uçuşu. | **YENİLENDİ:** Uçuş bonusu **YOK**. Vurarak **6 böceğe kadar** biriktirir; her böcek **`+%2.5` DR** (max **`%15` DR**) + saldırı. Hasar alınca 3 böcek ölür. | Tavan **9 böcek** (max **`%22.5` DR**) + hızlı birikim. | [Wiki](https://fargosmods.wiki.gg/wiki/Beetle_Enchantment) · [Items.hjson](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Localization/en-US/Mods.FargowiltasSouls.Items.hjson) |
| **`Valhalla Knight`** | Binekte `+15 Def`, `+%15` heal, dash/çift zıplama. | **YENİLENDİ:** `+15 Def` ve `+%15` heal **KALDIRILDI**. Binek ivme/hız/zıplama **`1.5x`**, yatay/dikey dash, çift zıplama, düşme hasarı bağışıklığı, inmeden kanca. | Binek ivmelenme **`2x`**. | [Wiki](https://fargosmods.wiki.gg/wiki/Valhalla_Knight_Enchantment) · [Items.hjson](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Localization/en-US/Mods.FargowiltasSouls.Items.hjson) |
| **`Shadow`** | Hız/çeviklik, `Rotting` bağışıklığı, Mini Eater. | **YENİLENDİ:** Etrafında **2 Shadow Orb** döner; orb'a saldırmak güdümlü gölge patlaması salar. | Shadow Orb sayısı artar. | [Wiki](https://fargosmods.wiki.gg/wiki/Shadow_Enchantment) · [Items.hjson](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Localization/en-US/Mods.FargowiltasSouls.Items.hjson) |

---

### 2.2. Kritik 1.7.3.7 → 2.0 Silah Nerf'leri (Eski / Yeni)

> **Not:** Vanilla silahların taban hasar / `useTime` değerleri Terraria kaynak kodundadır (Fargo deposunda tanımlı değildir); bu nedenle ham vanilla taban statları bu aşamada **`DOĞRULANMADI`** bırakılmıştır ve Aşama 2'de `https://terraria.wiki.gg/wiki/Weapons` üzerinden çekilecektir. Aşağıdaki tüm **Eternity çarpanları ve nerf kaldırmaları** 2.0 kaynak kodundan kesin olarak doğrulanmıştır.

| Silah | Eski (1.7.3.7) Eternity Etkisi | Doğrulanmış 2.0 (*Returnal*) Eternity Etkisi | Kaynak URL |
| :--- | :--- | :--- | :--- |
| **`Zenith`** | `localNPCHitCooldown`: 15 → **50** (Pre-Abom) / **30** (Post-Abom) / **15** (Post-Mutant). | **AYNEN DEVAM:** **-%70 vuruş hızı** (Pre-Abom, CD 50), **-%50 vuruş hızı** (Post-Abom, CD 30), **nerf kalkar** (Post-Mutant, CD 15). | [Wiki](https://fargosmods.wiki.gg/wiki/Eternity_Mode/General_Changes/Weapons) · [EModeItemBalance.cs#L425-L443](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeItemBalance.cs#L425-L443) · [EModeGlobalProjectile.cs#L444-L452](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Projectiles/EModeGlobalProjectile.cs#L444-L452) |
| **`Star Cannon`** | Hasar **-%40** (`0.6x`). | **AYNEN DEVAM:** Hasar **-%40** (`0.6x`). | [EModeItemBalance.cs#L99-L102](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeItemBalance.cs#L99-L102) |
| **`Super Star Shooter`** | Maksimum delme (pierce) **7** ile sınırlı. | **NERF KALDIRILDI!** Vanilla delme geri geldi. | [1.7.3.7#L129-L132](https://github.com/Fargo-Team/FargosSoulsMod/blob/master/Content/Items/EModeItemBalance.cs#L129-L132) vs. [2.0 EModeItemBalance.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeItemBalance.cs) |
| **`Daedalus Stormbow`** | Hız **-%30** (`0.7x`). | **AYNEN DEVAM:** Hız **-%30** (`0.7x`). | [EModeItemBalance.cs#L161-L164](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeItemBalance.cs#L161-L164) |
| **`Snowman Cannon`** | Hız **-%30** (`0.7x`). | **NERF KALDIRILDI!** 2.0 `EModeItemBalance.cs` içinde yok. | [1.7.3.7#L450-L453](https://github.com/Fargo-Team/FargosSoulsMod/blob/master/Content/Items/EModeItemBalance.cs#L450-L453) vs. [2.0 EModeItemBalance.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeItemBalance.cs) |
| **`Demon Scythe`** | Evil Boss öncesi hasar & hız **-%40** (`0.6x`). | **NERF KALDIRILDI!** Evil Boss öncesi tam güçte! | [1.7.3.7#L185-L194](https://github.com/Fargo-Team/FargosSoulsMod/blob/master/Content/Items/EModeItemBalance.cs#L185-L194) vs. [2.0 EModeItemBalance.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeItemBalance.cs) |
| **`Betsy's Wrath`** | Vanilla `-40 Defense` (`Betsy's Curse`). | **NERFLİ:** `Betsy's Curse` **`-40 → -25 Defense`** (`Defense.Flat += 15`) ve süresi kısaltıldı. | [EModeItemBalance.cs#L384-L386](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeItemBalance.cs#L384-L386) · [FargoSoulsGlobalNPC.cs#L1404-L1407](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Core/Globals/FargoSoulsGlobalNPC.cs#L1404-L1407) |
| **`Vampire Knives`** | Lifesteal nerfi. | **NERFLİ:** HP `>33.3%` iken `1/2`, HP `>66.7%` iken **`1/3` lifesteal hızı**. | [EModeItemBalance.cs#L291-L293](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeItemBalance.cs#L291-L293) · [EModeGlobalProjectile.cs#L459-L469](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Projectiles/EModeGlobalProjectile.cs#L459-L469) |

### 2.3. Tespit Edilen Diğer Tüm 2.0 Eternity Silah, Ekipman ve İksir Değişiklikleri

| Eşya / Sistem | 2.0 Eternity Değişikliği | Çarpan / Detay | Kaynak URL |
| :--- | :--- | :--- | :--- |
| **`Starfury`** | Nerf | Hasar **-%20** (`0.8x`) | [EModeItemBalance.cs#L71-L74](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeItemBalance.cs#L71-L74) |
| **`Musket` / `The Undertaker`** | Nerf | Hız **-%25** (`0.75x`) | [EModeItemBalance.cs#L84-L92](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeItemBalance.cs#L84-L92) |
| **`Molten Fury`** | Nerf | Hasar **-%25** (`0.75x`) | [EModeItemBalance.cs#L104-L107](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeItemBalance.cs#L104-L107) |
| **`Handgun` / `Phoenix Blaster`** | Nerf | Hasar **-%15** (`0.85x`) / **-%20** (`0.8x`) | [EModeItemBalance.cs#L135-L147](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeItemBalance.cs#L135-L147) |
| **`Morning Star` / `Spectre Staff` / `Xeno Staff`** | Nerf | Hasar **-%30** (`0.7x`) | [L254-L257](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeItemBalance.cs#L254-L257) · [L275-L278](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeItemBalance.cs#L275-L278) · [L326-L329](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeItemBalance.cs#L326-L329) |
| **`Laser Machinegun` / `Charged Blaster Cannon` / `Bat Scepter`** | Nerf | Hasar **-%25** (`0.75x`) / **-%20** (`0.8x`) / **-%20** (`0.8x`) | [L331-L339](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeItemBalance.cs#L331-L339) · [L357-L360](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeItemBalance.cs#L357-L360) |
| **`Razorpine`** | Daha Sert Nerf | Hasar **-%30** (`0.7x`) *(1.7.3.7'de -%20 idi)* | [EModeItemBalance.cs#L364-L367](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeItemBalance.cs#L364-L367) |
| **`Blizzard Staff`** | Nerf | Hasar **-%30** & Hız **-%30** (`0.7x`) | [EModeItemBalance.cs#L369-L372](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeItemBalance.cs#L369-L372) |
| **`Aerial Bane`** | Nerf | Havadaki düşman bonusu **1.15x**'e düşürüldü | [EModeItemBalance.cs#L380-L382](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeItemBalance.cs#L380-L382) |
| **`Solar Eruption` / `Daybreak`** | Buff / Fix | `Solar Eruption` **+%25 hasar** (`1.25x`) + Melee bug fix; `Daybreak` Melee bug fix | [EModeItemBalance.cs#L389-L396](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeItemBalance.cs#L389-L396) |
| **`Phantasm` / `Nebula Arcanum` & `Blaze`** | Nerf | Hasar **-%20** (`0.8x`) | [EModeItemBalance.cs#L398-L403](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeItemBalance.cs#L398-L403) |
| **`Stardust Dragon Staff` / `Last Prism`** | Nerf | Hasar **-%33** (`0.67x`) / **-%25** (`0.75x`) | [EModeItemBalance.cs#L405-L413](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeItemBalance.cs#L405-L413) |
| **`Lunar Portal Staff` / `Rainbow Crystal Staff`** | Nerf | Hasar **-%50** (`0.5x`) / **-%60** (`0.4x`, *1.7.3.7'de -%40 idi*) | [EModeItemBalance.cs#L415-L423](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeItemBalance.cs#L415-L423) |
| **Whip Stacking & Minyonlar** | Sistemik Nerf | Çoklu kamçı tag birikmesi azaltılır (`Firecracker` hariç); 3+ aynı minyon azalan verim (12 tavan); başka sınıf silahıyla vururken minyon hasarı düşer. | [EModeItemBalance.cs#L802-L809](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeItemBalance.cs#L802-L809) · [EModeBalance.hjson#L31-L32](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Localization/en-US/Mods.FargowiltasSouls.EModeBalance.hjson#L31-L32) |
| **`Chlorophyte Bullet` / `Hallowed Armor` / `Cross Necklace`** | Nerf | `Chlorophyte` homing **0.5x**; `Holy Protection` CD **30 sn → 45 sn**; `Cross Necklace` ardışık vuruşta uzun i-frame vermez. | [EModeBalance.hjson#L14-L57](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Localization/en-US/Mods.FargowiltasSouls.EModeBalance.hjson#L14-L57) |
| **`Ironskin` / `Wrath` & `Rage` / `Rod of Discord` / `Avenger Emblem`** | Nerf / Buff | Pre-HM `Ironskin` `+8 → +4 Def`; Pre-Evil `Wrath`/`Rage` `+10% → +5%`; `Chaos State` **-40% Hasar/Def/DR**; `Avenger Emblem` **`+12% → +15%`**. | [EModePlayer.cs#L148-L168](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Core/ModPlayers/EModePlayer.cs#L148-L168) · [EModeGlobalItem.cs#L192-L199](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeGlobalItem.cs#L192-L199) |

**2.0 Eternity'de Hasar/Hız Nerfi OLMAYAN Doğrulanmış Meta Silahlar:** `Night's Edge`, `True Night's Edge`, `Terra Blade`, `Blade Staff`, `Sanguine Staff`, `Terraprisma`, `Stardust Cell Staff`, `Vortex Beater`, `Megashark`, `Tsunami`, `Beenades`, `Bee's Knees`, `Hellwing Bow`, `S.D.M.G.`, `Razorblade Typhoon`, `Golden Shower`, `Fetid Baghnakhs` ([2.0 EModeItemBalance.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Items/EModeItemBalance.cs)).

---

## Bölüm 3: 35 Boss HP / Defans / Hasar Eski / Yeni Tablosu

> **Kısaltmalar:** `Cl` = Classic · `Ex` = Expert · `Ma` = Master · `Et` = Eternity Mode · `Maso` = Masochist Mode.  
> **Eski** değerler `data/score_builds.py` içindeki mevcut `BOSS_PHYSICS` / `BOSSES` tanımlarıdır.

### 3.1. Pre-Hardmode (11 Boss)

| # | Boss | Eski (`score_builds.py`) HP / Def / RawDmg / DR | Doğrulanmış HP (Cl / Ex / Ma / Et / Maso) | Doğrulanmış Defense | Doğrulanmış Damage (Raw) | Doğrulanmış DR & Özel Not | Wiki Kaynağı |
|---:|---|---|---|---|---|---|---|
| 1 | **Trojan Squirrel** | `1,400` / `6` / `34` / `0%` | Cl `1,850` · Ex/Et **`3,700`** · Ma/Maso **`5,550`** *(toplam parça)* | **`2`** | Cl `24` · Ex/Et **`48`** · Ma/Maso **`72`** | `0%` DR | [fargosmods](https://fargosmods.wiki.gg/wiki/Trojan_Squirrel) |
| 2 | **King Slime** | `2,800` / `10` / `42` / `0%` | Cl `2,000` · Ex/Et **`2,800`** · Ma/Maso **`3,570`** | **`10`** | Cl `40` · Ex/Et **`64`** (`40` top) · Ma/Maso **`96`** (`60` top, `96` diken) | `0%` DR | [terraria](https://terraria.wiki.gg/wiki/King_Slime) · [fargosmods](https://fargosmods.wiki.gg/wiki/King_Slime_%28Eternity_Mode%29) |
| 3 | **Eye of Cthulhu** | `3,640` / `12` / `48` / `0%` | Cl `2,800` · Ex/Et **`3,640`** · Ma/Maso **`4,641`** | P1 **`12`**, P2 **`0`** *(Et P4 `-15`)* | Cl `15`/`23` · Ex/Et **`30`**/`36` (`28` Sickle) · Ma/Maso **`45`**/`54` (`42` Sickle) | `0%` DR | [terraria](https://terraria.wiki.gg/wiki/Eye_of_Cthulhu) · [fargosmods](https://fargosmods.wiki.gg/wiki/Eye_of_Cthulhu_%28Eternity_Mode%29) |
| 4 | **Cursed Coffin** | `4,200` / `14` / `54` / `0%` | Cl `3,000` · Ex/Et **`6,000`** · Ma/Maso **`9,000`** *(+ Spirit `3k/6k/9k`)* | **`10`** *(Spirit: `DOĞRULANMADI`)* | Cl `35` · Ex/Et **`70`** · Ma/Maso **`105`** *(Spirit: `DOĞRULANMADI`)* | `0%` DR | [fargosmods](https://fargosmods.wiki.gg/wiki/Cursed_Coffin) |
| 5 | **Eater of Worlds** | `10,500` / `8` / `56` / `0%` | Cl `10,050` · Ex/Et **`15,120`** · Ma `19,296` · Maso **`19,224`** | Et Baş+Boyun **`+30`** *(Vanilla taban: `DOĞRULANMADI`)* | Et Spit **`64`**, Flame **`48`** · Maso **`96`/`72`** *(Vanilla temas: `DOĞRULANMADI`)* | Et Baş+Boyun **`50%` DR** + %50'ye kadar regen | [terraria](https://terraria.wiki.gg/wiki/Eater_of_Worlds) · [fargosmods](https://fargosmods.wiki.gg/wiki/Eater_of_Worlds_%28Eternity_Mode%29) |
| 6 | **Brain of Cthulhu** | `4,800` / `14` / `58` / `0%` | Van: `1,250`/`2,125`/`2,709` · **Et `2,655` (`7,755` w/C)** · **Maso `3,385` (`9,885` w/C)** | Van **`14`** · Et Creeper **`10`** *(Et Brain: `DOĞRULANMADI`)* | Cl `30` · Ex/Et **`54`** (`72` Lazer/Klon) · Ma/Maso **`81`** (`108` Lazer) | Et **`0–82%` DR** | [terraria](https://terraria.wiki.gg/wiki/Brain_of_Cthulhu) · [fargosmods](https://fargosmods.wiki.gg/wiki/Brain_of_Cthulhu_%28Eternity_Mode%29) |
| 7 | **Queen Bee** | `4,760` / `16` / `62` / `0%` | Van: `3,400`/`4,760`/`6,069` · **Et `6,666`** · **Maso `8,499`** | Cl `8` · Ex/Et/Ma/Maso **`8–28`** | Van `30`/`54`/`81` · Et/Maso: **`DOĞRULANMADI`** *(wiki `??`)* | `0%` DR | [terraria](https://terraria.wiki.gg/wiki/Queen_Bee) · [fargosmods](https://fargosmods.wiki.gg/wiki/Queen_Bee_%28Eternity_Mode%29) |
| 8 | **Skeletron** | `8,800` / `18` / `68` / `0%` | Van Baş: `4.4k`/`8.8k`/`11.22k` · **Et Baş `7,040`** (`11,408` top.) · **Maso `8,976`** (`14,544` top.) | Baş **`10 + 25/el`** (dönüş `0+25/el`) · Eller **`14`** | Cl `32` · Ex `70` · Et **`70`** (`62` kemik, `56` Guardian, `44` el) · Ma `106` | `0%` DR | [terraria](https://terraria.wiki.gg/wiki/Skeletron) · [fargosmods](https://fargosmods.wiki.gg/wiki/Skeletron_%28Eternity_Mode%29) |
| 9 | **Deerclops** | `11,900` / `18` / `72` / `0%` | Van: `7,000`/`11,900`/`15,172` · **Et `14,875`** · **Maso `18,965`** | **`10`** *(tüm modlar)* | Van `20`/`40`/`60` · Et **`54`/`72`/`60`** · Maso **`78`/`108`/`90`/`120`** | `0%` DR | [terraria](https://terraria.wiki.gg/wiki/Deerclops) · [fargosmods](https://fargosmods.wiki.gg/wiki/Deerclops_%28Eternity_Mode%29) |
| 10 | **Deviantt (2.0)** | `10,000` / `16` / `78` / `0%` | Cl `6,000` · Ex `12,000` · Ma `18,000` · **Et `25,200`** · **Maso `27,000` (`40,500` w/P2 heal)** | **`10`** | Cl/Ex/Et **`64`** · Ma/Maso **`96`** *(kalpler `20`/`30` true dmg)* | `0%` DR | [fargosmods](https://fargosmods.wiki.gg/wiki/Deviantt_%28boss%29) |
| 11 | **Wall of Flesh** | `11,200` / `18` / `85` / `0%` | Van: `8,000`/`11,200`/`14,280` · **Et `22,400`** · **Maso `31,416`** | Et/Maso: Göz **`6`**, Ağız **`18`** *(Van: `DOĞRULANMADI`)* | Van Lazer `22-30`/`44-60`/`66-90` · Et **`150`** (`112` G.Shower) *(Maso: `DOĞRULANMADI`)* | Göz `0%` · **Ağız `66.66%` DR** | [terraria](https://terraria.wiki.gg/wiki/Wall_of_Flesh) · [fargosmods](https://fargosmods.wiki.gg/wiki/Wall_of_Flesh_%28Eternity_Mode%29) |

### 3.2. Hardmode (13 Boss)

| # | Boss | Eski (`score_builds.py`) HP / Def / RawDmg / DR | Doğrulanmış HP (Cl / Ex / Ma / Et / Maso) | Doğrulanmış Defense | Doğrulanmış Damage (Raw) | Doğrulanmış DR & Özel Not | Wiki Kaynağı |
|---:|---|---|---|---|---|---|---|
| 12 | **Queen Slime** | `28,800` / `26` / `105` / `0%` | Van: `18k`/`28.8k`/`36.72k` · **Et `38,880`** · **Maso `49,572`** | Van **`26`** · Et/Maso: **`DOĞRULANMADI`** *(wiki `??`)* | Van `60`/`120`/`180` · Et/Maso: **`DOĞRULANMADI`** *(wiki `??`)* | `0%` DR | [terraria](https://terraria.wiki.gg/wiki/Queen_Slime) · [fargosmods](https://fargosmods.wiki.gg/wiki/Queen_Slime_%28Eternity_Mode%29) |
| 13 | **Banished Baron** | `34,000` / `28` / `118` / `0%` | Cl `32,000` · Ex/Et **`64,000`** · Ma/Maso **`96,000`** *(Maso %15'te %50'ye heal)* | **`DOĞRULANMADI`** *(wiki stub)* | Cl `70` · Ex/Et **`140`** · Ma/Maso **`200`** | `0%` DR | [fargosmods](https://fargosmods.wiki.gg/wiki/Banished_Baron) |
| 14 | **The Destroyer** | `120,000` / `30` / `125` / `0%` | Cl `80,000` · Ex/Et **`120,000`** · Ma/Maso **`153,000`** | **`DOĞRULANMADI`** *(Et Probe `10`)* | **`DOĞRULANMADI`** | `0%` DR | [terraria](https://terraria.wiki.gg/wiki/The_Destroyer) · [fargosmods](https://fargosmods.wiki.gg/wiki/The_Destroyer_%28Eternity_Mode%29) |
| 15 | **Skeletron Prime** | `54,000` / `32` / `132` / `0%` | Van Baş: `28k`/`42k`/`53.55k` · **Et `58,800`** · **Maso `74,970`** | Van Baş **`24`** (`48` spin) · Et/Maso: **`DOĞRULANMADI`** | Van `47`/`80`/`120` · Et/Maso: **`DOĞRULANMADI`** | `0%` DR *(Et'te kollar sakatlanır)* | [terraria](https://terraria.wiki.gg/wiki/Skeletron_Prime) · [fargosmods](https://fargosmods.wiki.gg/wiki/Skeletron_Prime_%28Eternity_Mode%29) |
| 16 | **The Twins** | `64,500` / `30` / `136` / `0%` | Van Top: `43k`/`64.5k`/`82.24k` · **Et `70,500`** · **Maso `89,887`** | Van P1 **`10`** (P2 `20`/`28`) · Et/Maso: **`DOĞRULANMADI`** | Van Lazer `40`/`76`/`114`, Alev `50`/`88`/`132` · Et/Maso: **`DOĞRULANMADI`** | `0%` taban · **`50%` DR** (faz geçişi & Deathray) | [terraria](https://terraria.wiki.gg/wiki/The_Twins) · [fargosmods](https://fargosmods.wiki.gg/wiki/The_Twins_%28Eternity_Mode%29) |
| 17 | **Lifelight** | `48,000` / `34` / `142` / `0%` | Cl `55,000` · Ex/Et **`110,000`** · Ma/Maso **`165,000`** | **`28`** (`128` faz geçişi) | Cl `70` · Ex/Et **`140`** · Ma/Maso **`210`** | **`60%` Shelled** · **`75%` faz geçişi** | [fargosmods](https://fargosmods.wiki.gg/wiki/Lifelight) |
| 18 | **Plantera** | `42,000` / `36` / `150` / `0%` | Van: `30k`/`42k`/`53.55k` · **Et `71,400`** · **Maso `91,035`** | Van `36`/`10` · Et/Maso: **P1 `36`, P2–3 `14`** | Cl `50`/`70` · Ex/Et **`100`/`140`** · Ma/Maso **`150`/`210`** | Et/Maso: **P1 `-10%` · P2 `30%` · P3 `55%` DR** | [terraria](https://terraria.wiki.gg/wiki/Plantera) · [fargosmods](https://fargosmods.wiki.gg/wiki/Plantera_%28Eternity_Mode%29) |
| 19 | **Golem** | `62,000` / `40` / `158` / `10%` | Van: `60k`/`90k`/`114.75k` · **Et `160,788`** · **Maso `204,993`** | Et/Maso: Baş **`20`**, Gövde **`26`** *(Van: `DOĞRULANMADI`)* | **`DOĞRULANMADI`** *(wiki `???`)* | **`10%` DR** + `180`/`240` HP/sn regen | [terraria](https://terraria.wiki.gg/wiki/Golem) · [fargosmods](https://fargosmods.wiki.gg/wiki/Golem_%28Eternity_Mode%29) |
| 20 | **Betsy** | `75,000` / `38` / `168` / `0%` | Van: `50k`/`75k`/`95.6k` · **Et `100,000`** · **Maso `127,500`** | **`38`** | Cl `80` · Ex/Et **`104`** melee (`140` ateş) · Ma/Maso **`156`** (`210` ateş) | `0%` DR | [terraria](https://terraria.wiki.gg/wiki/Betsy) · [fargosmods](https://fargosmods.wiki.gg/wiki/Betsy_%28Eternity_Mode%29) |
| 21 | **Duke Fishron** | `66,000` / `50` / `180` / `0%` | Cl `60,000` · Ex/Et **`78,000`** · Ma/Maso **`99,450`** *(Et/Maso P2'de **%100 HP heal**!)* | **`50`** *(Van P2 `40`, P3 `0`)* | Cl `100`/`120` · Ex/Et **`140`/`201`/`184`** · Ma/Maso **`210`/`302`/`277`** | `0%` DR *(Oceanic Maul: -25/-50 max HP)* | [terraria](https://terraria.wiki.gg/wiki/Duke_Fishron) · [fargosmods](https://fargosmods.wiki.gg/wiki/Duke_Fishron_%28Eternity_Mode%29) |
| 22 | **Empress of Light** | `98,000` / `50` / `185` / `0%` | Van: `70k`/`98k`/`124.95k` · **Et `147,000`** · **Maso `187,425`** | Van `50`/`60` · Et **`50`** | Van `80`/`110`/`248` · Et **`184`** *(Maso: `DOĞRULANMADI`)* | `0%` DR | [terraria](https://terraria.wiki.gg/wiki/Empress_of_Light) · [fargosmods](https://fargosmods.wiki.gg/wiki/Empress_of_Light_%28Eternity_Mode%29) |
| 23 | **Lunatic Cultist** | `48,000` / `42` / `178` / `0%` | Van: `32k`/`48k`/`61.2k` · **Et `79,999`** · **Maso `101,999`** | **`42`** *(Van ≤%50 HP `27`)* | **`DOĞRULANMADI`** *(wiki `???`; Et'te 0 temas)* | `0%` DR | [terraria](https://terraria.wiki.gg/wiki/Lunatic_Cultist) · [fargosmods](https://fargosmods.wiki.gg/wiki/Lunatic_Cultist_%28Eternity_Mode%29) |
| 24 | **Moon Lord** | `217,500` / `50` / `210` / `0%` | Van: `145k`/`217.5k`/`277.3k` · **Et `367,500`** · **Maso `468,558`** | **`DOĞRULANMADI`** *(parçaya göre değişir)* | Van `80`/`160`/`240` · Et/Maso: **`DOĞRULANMADI`** | `0%` DR | [terraria](https://terraria.wiki.gg/wiki/Moon_Lord) · [fargosmods](https://fargosmods.wiki.gg/wiki/Moon_Lord_%28Eternity_Mode%29) |

### 3.3. Post-Moon Lord (11 Boss — Fargo's Souls Mod)

| # | Boss | Eski (`score_builds.py`) HP / Def / RawDmg / DR | Doğrulanmış HP (Cl / Ex / Ma / Et / Maso) | Doğrulanmış Defense | Doğrulanmış Damage (Raw) | Doğrulanmış DR & Özel Not | Wiki Kaynağı |
|---:|---|---|---|---|---|---|---|
| 25 | **Champion of Timber** | `180,000` / `55` / `230` / `0%` | Cl `240,000` · Ex/Et **`480,000`** *(+ Baş **`320,000`**)* · Ma/Maso **`720,000`** *(+ Baş **`480,000`**)* | **`50`** | Cl `110` (`140`) · Ex/Et **`220`** (`280`) · Ma/Maso **`330`** (`420`) | `0%` DR | [fargosmods](https://fargosmods.wiki.gg/wiki/Champion_of_Timber) |
| 26 | **Champion of Terra** | `210,000` / `60` / `240` / `0%` | Cl `170,000` · Ex/Et **`340,000`** · Ma/Maso **`510,000`** | **`80`** | Cl `140` · Ex/Et **`280`** · Ma/Maso **`420`** | `0%` DR | [fargosmods](https://fargosmods.wiki.gg/wiki/Champion_of_Terra) |
| 27 | **Champion of Earth** | `220,000` / `65` / `245` / `0%` | Cl `380,000` · Ex/Et **`760,000`** · Ma/Maso **`1,140,000`** | **`80`** | Cl `130` · Ex/Et **`260`** · Ma/Maso **`390`** | `0%` DR | [fargosmods](https://fargosmods.wiki.gg/wiki/Champion_of_Earth) |
| 28 | **Champion of Nature** | `240,000` / `60` / `250` / `0%` | Cl `900,000` · Ex/Et **`1,800,000`** · Ma/Maso **`2,700,000`** | **`70`** | Cl `110` · Ex/Et **`220`** · Ma/Maso **`330`** *(başlar)* | **`67%` DR (başlar)** | [fargosmods](https://fargosmods.wiki.gg/wiki/Champion_of_Nature) |
| 29 | **Champion of Life** | `110,000` / `55` / `260` / `90%` | Cl `55,000` · Ex/Et **`110,000`** · Ma/Maso **`165,000`** *(Maso %66'da **%100 heal**!)* | **`0`** *(eski: `55`)* | Cl `160` · Ex/Et **`320`** · Ma/Maso **`480`** | **`90%` DR** | [fargosmods](https://fargosmods.wiki.gg/wiki/Champion_of_Life) |
| 30 | **Champion of Death** *(eski: Shadow)* | `230,000` / `60` / `265` / `0%` | Cl `330,000` · Ex/Et **`660,000`** · Ma/Maso **`990,000`** | **`60`** | Cl `130` · Ex/Et **`260`** · Ma/Maso **`390`** | `0%` DR | [fargosmods](https://fargosmods.wiki.gg/wiki/Champion_of_Death) |
| 31 | **Champion of Spirit** | `235,000` / `60` / `270` / `0%` | Cl `630,000` · Ex/Et **`1,260,000`** · Ma/Maso **`1,890,000`** | **`40`** *(Eller **`140`**)* | Cl `125` · Ex/Et **`250`** · Ma/Maso **`375`** | Gövde `0%` · **Eller `50%` DR** | [fargosmods](https://fargosmods.wiki.gg/wiki/Champion_of_Spirit) |
| 32 | **Champion of Will** | `260,000` / `65` / `285` / `0%` | Cl `420,000` · Ex/Et **`840,000`** · Ma/Maso **`1,260,000`** | **`80`** | Cl `120` · Ex/Et **`240`** · Ma/Maso **`360`** | `0%` DR | [fargosmods](https://fargosmods.wiki.gg/wiki/Champion_of_Will) |
| 33 | **Eridanus, Champion of Cosmos** | `380,000` / `70` / `310` / `0%` | Cl `600,000` · Ex/Et **`1,200,000`** · Ma/Maso **`1,800,000`** | **`70`** | Cl `150` · Ex/Et **`300`** · Ma/Maso **`450`** | **`10%` DR** | [fargosmods](https://fargosmods.wiki.gg/wiki/Eridanus%2C_Champion_of_Cosmos) |
| 34 | **Abominationn** | `650,000` / `75` / `340` / `0%` | Cl `750,000` · Ex/Et **`3,000,000`** · Ma `4,500,000` · **Maso `4,050,000`** *(+ P2 **%100 heal**)* | **`80`** | Cl/Ex/Et **`260`** · Ma/Maso **`390`** | `0%` DR *(Abom. Presence & Fang)* | [fargosmods](https://fargosmods.wiki.gg/wiki/Abominationn_%28boss%29) |
| 35 | **Mutant** | `1,200,000` / `80` / `390` / `0%` | Cl **`5,100,000`** · Ex/Et **`9,700,000`** · Ma/Maso **`14,550,000`** *(8.08× HP!)* | **`255`** *(3.19× Def!)* | Cl/Ex/Et **`488`** · Ma/Maso **`732`** | `0%` DR *(P2 Mutant Presence, P3 1 HP desperation)* | [fargosmods](https://fargosmods.wiki.gg/wiki/Mutant_%28boss%29) |

### 3.4. `DOĞRULANMADI` Alanları Toplu Denetim Listesi

1. **Vanilla silah taban statları (base damage / `useTime` / crit):** Fargo deposunda yer almadığı için bu aşamada tahmin edilmedi; Aşama 2'de `terraria.wiki.gg` üzerinden çekilecek.
2. **14 Boss alt-alanı (wiki'de `??`/`???` veya stub/eksik infobox):**
   - `Cursed Coffin` (#4): Cursed Spirit Def & Dmg.
   - `Eater of Worlds` (#5): Vanilla parça taban Def & temas Dmg.
   - `Brain of Cthulhu` (#6): Eternity Brain Def override.
   - `Queen Bee` (#7): Eternity/Masochist Dmg override (`??`).
   - `Wall of Flesh` (#11): Vanilla Göz/Ağız Def ve Masochist Dmg override.
   - `Queen Slime` (#12): Eternity/Masochist Def & Dmg override (`??`).
   - `Banished Baron` (#13): Defense (stub sayfa).
   - `The Destroyer` (#14): Baş/Gövde/Kuyruk Def & Dmg.
   - `Skeletron Prime` (#15): Eternity/Masochist Def & Dmg override.
   - `The Twins` (#16): Temas Dmg ve Eternity/Masochist Def & Dmg override.
   - `Golem` (#19): Damage (`???`).
   - `Empress of Light` (#22): Masochist Dmg override.
   - `Lunatic Cultist` (#23): Damage (`???`; Et'te 0 temas).
   - `Moon Lord` (#24): Parça bazlı Def ve Eternity/Masochist Dmg override.

---

## Bölüm 4: Aşama 2 Motor Düzeltme Planı (Özet)

Kullanıcı onayı alındıktan sonra `data/score_builds.py`, `data/export_site_data.py`, `site/app.js`, `AGENTS.md` ve Türkçe rehberler aşağıdaki **7 motor maddesi** doğrultusunda güncellenecektir:

1. **Gerçek Silah Statlarından Dinamik DPS Hesabı (`calc_dps_multiplier` / `evaluate_v2`):**
   - Sabit/elle girilen sahte DPS değerleri kaldırılacak; her silah için `terraria.wiki.gg` / `fargosmods.wiki.gg` kaynaklı gerçek `base_damage`, `useTime`, `crit`, `projectiles_per_shot`, `pierce`/`uptime` ve Bölüm 2'deki **2.0 Eternity silah çarpanları** (örn. `Zenith` Pre-Abom `0.30x`, `Star Cannon` `0.60x`, `Daedalus` `0.70x`; `Demon Scythe`/`Snowman Cannon`/`Super Star Shooter` nerfleri kaldırılmış) üzerinden boss defansı ve boss DR'sine karşı dinamik DPS hesaplanacak.
2. **Kuşanılan Ekipmandan Gerçek Stat Toplama (`CandidateBuild` & `calc_ehp_score`):**
   - Zırh, aksesuar, Enchantment, Force, Soul ve reforge statları kuşanılan parçalardan dinamik toplanacak; herhangi bir silah/zırh/aksesuar çıkarıldığında veya değiştirildiğinde DPS, EHP ve nihai puan deterministik olarak değişecek.
   - 2.0 **DR azalan verim formülü** (`1 - 0.85 ** (dr / 0.15)`), 2.0 **reforge rework'ü** (Pre-HM `Warding +2`, `Armored +3% DR`, `Violent +2%` evrensel attack speed) ve 2.0 **Enchantment statları** (`Tin`, `Adamantite`, `Hallowed`, `Beetle`, `Valhalla`, `Crimson` vb.) motora işlenecek.
3. **4 Zorluk Modunun Tamamen Ayrı Modellenmesi (`Classic`, `Expert`, `Eternity`, `Masochist`):**
   - Her zorluk için ayrı boss HP/Def/Hasar/DR profili, ayrı savunma çarpanı (`0.50x` / `0.75x` / `0.75x` / `1.00x`), Classic & Expert'te Eternity-only drop/Soul/Enchantment yasağı, Eternity & Masochist'te 2.0 DR/reforge/silah kuralları uygulanacak. Masochist'teki hayali `+%10` küresel düşman DR kaldırılacak.
4. **Kesin Aksesuar Slot Sınırları ve `Mutant's Pact` Kapısı:**
   - Pre-HM: Classic/Expert/Eternity `5`, Masochist `6` · Post-WoF (`Demon Heart`): Classic `5`, Expert/Eternity `6`, Masochist `7` · Post-Cultist (`Mutant's Pact`): Eternity `6 + 1 Fargo-only = 7`, Masochist `7 + 1 Fargo-only = 8`.
   - `AGENTS.md` §4.3'teki *"Post-Mutant"* ifadesi doğrulanmış **Post-Lunatic Cultist** olarak düzeltilecek.
5. **Aday Sırasından Bağımsız (Candidate-Order Invariant) Mutlak Puanlama:**
   - `evaluate_all()` ve `score_build()` içindeki liste sırasına veya rakip kümesine duyarlı bağıl normalizasyonlar kaldırılıp boss fiziğine dayalı mutlak TTK (Time-To-Kill) ve EHP/Hits-to-Die formüllerine bağlanacak; aday sırası karıştırılsa bile puanlar ve #1 kazanan birebir aynı kalacak.
6. **35 Boss Fizik Verisi, Presence Debuff'ları ve Site/Rehber Senkronizasyonu:**
   - Bölüm 3'teki 35 bossun doğrulanmış HP/Def/Hasar/DR verileri ile `Abominable Presence` / `Mutant Presence` / `Mutant Fang` 2.0 kuralları `score_builds.py` içine işlenecek (`DOĞRULANMADI` alanlar için şeffaf vanilla taban fallback'i ve açık işaretleme kullanılacak). `python data/export_site_data.py` ile `site/data/guide-data.js` & `site/data/sprites.js` yeniden üretilecek ve Türkçe `.md` rehberleri güncellenecek.
7. **Yayın Öncesi 5 Zorunlu Otomatik Test (`AGENTS.md` §4.4):**
   - (1) Silah Değişim Hassasiyeti Testi, (2) Ekipman Çıkarma Hassasiyeti Testi, (3) Aday Sıra Değişmezliği Testi, (4) Kesin Slot Sınırı + `Mutant's Pact` Testi, (5) `file:///` Playwright kontrolü (sıfır `console.error` / `pageerror` / CORS hatası) eksiksiz çalıştırılıp geçirilecek.
