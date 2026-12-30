# 01 — Fargo's Souls 2.0 (*Returnal*) Sistemleri, Zorluk Modları ve Mekanikler

Bu dosya, oyuna girmeden önce **Fargo's Souls 2.0 (*Returnal*)**'ın kaynak koddan ve resmi wiki'den doğrulanmış tüm kurallarını, 1.x'ten gelen büyük değişiklikleri, **4 zorluk modunun** farklarını ve OP olmanın temel mekaniklerini özetler.

---

## Vanilla'dan Farklar (Önem Sırasına Göre)

Terraria'yı biliyorsan önce burayı oku. Liste en çok can yakandan en aza doğru sıralı. 🔇 işaretlileri oynarken fark etmek zordur.

<!-- MOTOR:vanilla -->
### Önce bunları bil: dövüşü değiştirir

**1. Boss'lar baştan yazıldı** · Eternity + Masochist

- **Vanilla:** Saldırıları ezbere bilirsin.
- **Burada:** Vanilla boss'ların yeni saldırıları ve fazları var; bazılarında eski taktik seni öldürür (ör. Twins'in canı ortak).
- **Yap:** Dövüşten önce Boss Rehberi'ndeki `Taktik` kısmını oku.
- Kaynak: [VanillaEternity](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Bosses/VanillaEternity)

**2. Savunman dövüşte eriyebilir** · Eternity + Masochist

- **Vanilla:** Savunma sabittir.
- **Burada:** `Defenseless` varken her isabet, hasarın üçte biri kadar savunma siler (en çok 2/3'ü). Başta Banished Baron, Skeletron Prime, Golem ve bazı Champion'larda var.
- **Yap:** Bu boss'larda savunmaya değil kaçmaya, DR'ye ve cana güven.
- Kaynak: [HitEffectsPlayer.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/ModPlayers/HitEffectsPlayer.cs)

**3. Platform ve kanca bazı boss'larda çalışmaz** · Eternity + Masochist

- **Vanilla:** Platform arenası her yerde işe yarar.
- **Burada:** `Low Ground` varken platformda ve sıvı üstünde duramazsın, kanca ve uçan binek kullanamazsın. Deerclops, Golem ve Tyrantlion'da var.
- **Yap:** Bu üçü için düz, dolu bloktan zemin hazırla.
- Kaynak: [Deerclops.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Bosses/VanillaEternity/Deerclops.cs)

**4. Nurse boss başına bir kez iyileştirir** · Eternity + Masochist

- **Vanilla:** Parası olan dövüşte istediği kadar iyileşir.
- **Burada:** Boss yaşarken ilk iyileştirmeden sonra `Rush Job` gelir, boss ölene kadar bir daha iyileştirmez.
- **Yap:** Tek hakkını son faza sakla.
- Kaynak: [EModePlayer.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/ModPlayers/EModePlayer.cs)

**5. Rod of Discord ağır ceza verir** · Eternity + Masochist

- **Vanilla:** `Chaos State`'te tekrar ışınlanırsan can kaybedersin.
- **Burada:** `Chaos State` sürdüğü sürece hasarın ve savunman 0.6 katına iner, DR'n 40 puan düşer. `Rod of Harmony` Mutant ölmeden yapılamaz.
- **Yap:** Yalnızca kurtulmak için kullan, hasar turunda kullanma.
- Kaynak: [EModePlayer.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/ModPlayers/EModePlayer.cs)

**6. Hasar alınca can yenilenmesi sıfırdan başlar** · Eternity + Masochist · 🔇 kolay kaçar

- **Vanilla:** Eşya ve iksirden gelen yenilenme darbeden etkilenmez.
- **Burada:** Her darbede pozitif can yenilenmesi sıfırlanır ve 5 saniyede tam güce çıkar.
- **Yap:** Sık vuran boss'ta yenilenme eşyası yerine savunma, DR veya can tak.
- Kaynak: [EModePlayer.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/ModPlayers/EModePlayer.cs)

**7. Debuff'tan kurtulmak senin elinde** · Eternity + Masochist · 🔇 kolay kaçar

- **Vanilla:** Debuff süresi sabittir, zehir ve ateş öldürebilir.
- **Burada:** 1 saniye saldırmaz ve darbe almazsan çoğu debuff iki kat hızlı geçer. Zamanla can götüren debuff'lar 10 canın altında öldürmez.
- **Yap:** Ağır debuff yediğinde kısa süre ateşi kes ve yalnızca kaç.
- Kaynak: [FargoGlobalBuff.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Buffs/FargoGlobalBuff.cs)

**8. Masochist'te takım arkadaşı dönmez** · Masochist

- **Vanilla:** Boss sürerken istediğin kadar doğarsın.
- **Burada:** Çok oyunculuda her oyuncu boss başına yalnızca bir kez yeniden doğar.
- **Yap:** İlk ölümden sonra güvenli oyna.
- Kaynak: kurulu Souls 2.0.0.17

### Build'ini değiştirir

**9. DR toplanmaz, azalan verimle sayılır** · Eternity + Masochist · 🔇 kolay kaçar

- **Vanilla:** DR kaynakları düz toplanır.
- **Burada:** %15 üstü azalan verime girer: %30 → %27.8, %60 → %47.8, %75 → %55.6.
- **Yap:** Zaten çok DR'n varsa kalan slotu can, savunma veya hasara ver.
- Kaynak: [HitEffectsPlayer.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/ModPlayers/HitEffectsPlayer.cs)

**10. Eski zırhını satma** · Her zorluk

- **Vanilla:** Yeni zırh gelince eskisi çöptür.
- **Burada:** Zırh setleri `Enchanted Tree`'de `Enchantment`'a, onlar da ileride `Force` ve `Soul`'a dönüşür.
- **Yap:** Her setten birini sakla. Ağaç `Deviantt`'ın başlangıç çantasından çıkar.
- Kaynak: [DevianttStarterBag.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/Misc/DevianttStarterBag.cs)

**11. Beceri tuşlarını kendin atamalısın** · Her zorluk · 🔇 kolay kaçar

- **Vanilla:** Aksesuar takınca çalışır.
- **Burada:** Bazı eşyalar aktif beceri verir (`Betsy's Heart` dash'i gibi) ve tuş atamadan hiçbir şey yapmaz. Etkiler menüden tek tek kapatılabilir.
- **Yap:** Ayarlar → Kontroller'de `Active Skill 1/2/3` ve `Active Skill Menu` tuşlarını ata.
- Kaynak: kurulu Souls 2.0.0.17

**12. Warding erken oyunda zayıf** · Eternity + Masochist

- **Vanilla:** `Warding` +4, `Armored` +3, `Hard` +1 savunma verir. `Violent` yalnızca melee hızıdır.
- **Burada:** `Warding` Hardmode öncesi +2, Hardmode'da Moon Lord ölene kadar +3, sonra +4. `Armored` +%3, `Hard` +%1.5 DR verir. `Violent` her sınıfa +%2 saldırı hızı verir.
- **Yap:** Reforge'u alışkanlıkla değil, build kartındaki öneriye göre seç.
- Kaynak: [EModeGlobalItem.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/EModeGlobalItem.cs)

**13. Bildiğin en iyi silah nerf yemiş olabilir** · Eternity + Masochist

- **Vanilla:** `Zenith`, `Daedalus Stormbow`, `Stardust Dragon` kendi döneminin kralıdır.
- **Burada:** Örnek hasar çarpanları: `Star Cannon` 0.6, `Stardust Dragon` 0.67, `Razorpine` 0.7, `Last Prism` 0.75. `Daedalus Stormbow` 0.7 hızla atar, `Zenith` daha seyrek vurur. Buff alanlar da var: `Stynger` 1.5, `Paladin's Hammer` 1.3.
- **Yap:** Eşyanın açıklamasına bak: yeşil satır buff, kırmızı satır nerf.
- Kaynak: [EModeItemBalance.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/EModeItemBalance.cs)

**14. Dodge'lar daha seyrek** · Eternity + Masochist

- **Vanilla:** `Hallowed Armor` 30 saniyede bir darbeyi siler.
- **Burada:** Bekleme 45 saniye. `Cross Necklace`'ın uzun dokunulmazlığı da art arda gelen darbelerde çalışmaz.
- **Yap:** Dodge'u plan değil sigorta say.
- Kaynak: kurulu Souls 2.0.0.17

**15. Kırbaç değiştirmek daha az kazandırır** · Eternity + Masochist

- **Vanilla:** Her kırbacın etiket hasarı tam eklenir.
- **Burada:** Düşmanda 2 etiket varsa her biri 0.75, 3 etiket varsa 0.67 güçle çalışır.
- **Yap:** Tek iyi kırbaca odaklan, ikinciyi yalnızca özel etkisi için kullan.
- Kaynak: kurulu Souls 2.0.0.17

**16. Erken iksirler kısıldı** · Eternity + Masochist

- **Vanilla:** `Ironskin` +8 savunma, `Rage` ve `Wrath` %10, `Warmth` %30 verir.
- **Burada:** `Ironskin` Hardmode'a kadar +4. `Rage` ve `Wrath`, Eater of Worlds veya Brain of Cthulhu ölene kadar %5. `Warmth` %15.
- **Yap:** Yine iç, ama hesabını eski değerlere göre yapma.
- Kaynak: [EModeItemBalance.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/EModeItemBalance.cs)

### Dünyada seni öldürür

**17. Fırtınada şimşek seni hedef alır** · Eternity + Masochist · 🔇 kolay kaçar

- **Vanilla:** Fırtına yalnızca görüntüdür.
- **Burada:** Yüzeyde, arkanda duvar yokken en az 17 saniyede bir düşebilir (taban 60, Hardmode'da 120 hasar). Boss varken düşmez; Masochist'te 10 saniyede bir ve boss'ta da düşer.
- **Yap:** Fırtınada boss çağırma. Elinde `Umbrella` ya da başında `Umbrella Hat` tut veya duvarlı yere gir.
- Kaynak: [EnvironmentalEffects.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/ModPlayers/EnvironmentalEffects.cs)

**18. Zindana erken girme** · Eternity + Masochist · 🔇 kolay kaçar

- **Vanilla:** Skeletron'dan önce girişte gezebilirsin, `Dungeon Guardian` derinde gelir.
- **Burada:** Skeletron ölmeden zindan biyomuna girdiğin an `Dungeon Guardian` gelir.
- **Yap:** Skeletron'u kesmeden yaklaşma.
- Kaynak: [EnvironmentalEffects.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/ModPlayers/EnvironmentalEffects.cs)

**19. Uzayda nefesin biter** · Eternity + Masochist

- **Vanilla:** Uzayda yalnızca yerçekimi düşüktür.
- **Burada:** Nefesin yaklaşık 70 saniyede biter, sonra boğulursun.
- **Yap:** `Fish Bowl`, dalış başlığı veya tam `Meteor Armor` giy.
- Kaynak: [EnvironmentalEffects.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/ModPlayers/EnvironmentalEffects.cs)

**20. Küre kırınca Goblin Army anında gelebilir** · Eternity + Masochist · 🔇 kolay kaçar

- **Vanilla:** Küre ordu ihtimalini açar, ordu sonra gelir.
- **Burada:** Goblin'ler yenilmemişse ve canın 200+ ise `Shadow Orb` veya `Crimson Heart` kırınca ordu hemen başlar.
- **Yap:** Kırmadan önce evini ve iksirini hazırla.
- Kaynak: kurulu Souls 2.0.0.17

**21. Kötü havada miniboss gelir** · Eternity + Masochist

- **Vanilla:** Hardmode öncesi yüzey kum fırtınası ve kar yağışında güvenlidir.
- **Burada:** Hardmode öncesi 300+ canla: çöl fırtınasında 40 saniye sonra `Tyrantlion`, kar yağışında `Escarghost`. 400+ canla uzayın kenarlarında 200 saniye sonra `Wyvern`. İlk ikisi yenilince durur.
- **Yap:** "A mighty foe is approaching" yazısı 10 saniye önce çıkar: savaşmayacaksan biyomdan ayrıl.
- Kaynak: kurulu Souls 2.0.0.17

**22. Hardmode düşmanları erken çıkar** · Eternity + Masochist · 🔇 kolay kaçar

- **Vanilla:** `Mimic`, `Wyvern` ve benzerleri Hardmode'da gelir.
- **Burada:** Hardmode öncesi de çıkabilirler. Hardmode ganimetleri kilitlidir, yerine başka eşya düşürürler.
- **Yap:** Güçsüzsen kaç. Erken Hardmode silahı umma.
- Kaynak: [EModeNPCLoot.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/Globals/EModeNPCLoot.cs)

**23. Tapınak tuzağı sunaksız sökülmez** · Eternity + Masochist

- **Vanilla:** Jungle Temple tuzaklarını kazmayla sökersin.
- **Burada:** Tuzak ve basınç plakaları `Lihzahrd Blessing` olmadan kırılmaz. Buff'ı sunağı görecek kadar yaklaşınca alırsın, 10 dakika sürer ve düşman doğmasını da azaltır.
- **Yap:** Önce sunağa git, buff varken tuzakları sök, sonra Golem'i çağır.
- Kaynak: kurulu Souls 2.0.0.17

**24. Bazı biyomlar pasif olarak yıpratır** · Eternity + Masochist · 🔇 kolay kaçar

- **Vanilla:** Biyom tek başına zarar vermez.
- **Burada:** Yeraltı karında buz sarkıtları düşer. Yeraltı Hallow'da ışık arttıkça DR'n 25 puana kadar düşer. Kötü biyomun suyu ara ara `Ichor` veya `Cursed Inferno` verir.
- **Yap:** `Pure Heart` çoğunu kapatır. Hallow'da arkana kendi duvarını koymak yeter.
- Kaynak: [EnvironmentalEffects.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/ModPlayers/EnvironmentalEffects.cs)

### Kolaylıklar: bilmezsen boşa uğraşırsın

**25. 30 iksir = sonsuz iksir** · Her zorluk · 🔇 kolay kaçar

- **Vanilla:** Her boss'tan önce iksir içersin.
- **Burada:** Süresi en az 2 dakika olan iksirden 30 tane üstünde, `Piggy Bank`'te, `Safe`'te ya da `Potion Cooler`'da durursa etkisi bitmez, iksir harcanmaz.
- **Yap:** Her iksirden 30'a tamamla ve `Piggy Bank`'e at.
- Kaynak: kurulu Mutant Mod 3.4.0.7

**26. Çağırma eşyası kaybedince gitmez** · Eternity + Masochist

- **Vanilla:** Her denemede yeni çağırma eşyası gerekir.
- **Burada:** O boss'u ilk kez yenene kadar çağırma eşyası harcanmaz.
- **Yap:** Bir tane yap ve istediğin kadar dene.
- Kaynak: [EModeGlobalItem.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/EModeGlobalItem.cs)

**27. Boss'u istediğin zaman çağır** · Her zorluk · 🔇 kolay kaçar

- **Vanilla:** Geceyi, biyomu veya etkinliği beklersin.
- **Burada:** `Mutant`, `Deviantt` ve `Abominationn`'ın sattığı çağırıcılar koşul aramaz, saati de ayarlar. Boss yaşarken başka düşman doğmaz.
- **Yap:** Bir boss kesince gelen `Mutant`'tan satın al.
- Kaynak: kurulu Mutant Mod 3.4.0.7

**28. Bedava temel güç** · Eternity + Masochist · 🔇 kolay kaçar

- **Vanilla:** Expert'te yemek yemezsen can yenilenmen yarıya iner.
- **Burada:** Hep +%25 hareket hızı, +%25 blok koyma hızı, +50 mana, daha hızlı mana yenilenmesi var, aç kalma cezası yok. Tam canla doğarsın, düşmanlar %30 fazla para düşürür.
- **Yap:** Yemek hâlâ stat verir ama zorunlu değil; büyü silahlarını erkenden dene.
- Kaynak: [EModePlayer.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/ModPlayers/EModePlayer.cs)

**29. Mermi bitmez** · Her zorluk · 🔇 kolay kaçar

- **Vanilla:** Mermi harcanır.
- **Burada:** Hardmode'da 3996 ve üstü mermi ya da atılan silah harcanmaz.
- **Yap:** Kullandığın mermiden dört yığın yap, bir daha uğraşma.
- Kaynak: kurulu Mutant Mod 3.4.0.7

**30. Kasmayı kısaltan küçük kurallar** · Her zorluk · 🔇 kolay kaçar

- **Vanilla:** Biyom kurar, NPC taşır, balık görevi için gün beklersin.
- **Burada:** Çeşme yanındaki alanı kendi biyomu sayar. Böcek ağı köylü NPC'yi yakalar. Angler görevi anında yenilenir. Bilgi eşyaları `Piggy Bank`'te de çalışır. Banner'dan nadir eşya üretilir.
- **Yap:** Kasmaya başlamadan Mutant Mod ayarlarına bir kez göz at.
- Kaynak: kurulu Mutant Mod 3.4.0.7
<!-- /MOTOR -->

---

## 1. Fargo's Souls 2.0 (*Returnal*) ile Ne Değişti?

2.0 güncellemesi, Fargo's Souls'un baştan sona modernize edilmiş halidir ([Wiki: 2.0 (Souls)](https://fargosmods.wiki.gg/wiki/2.0_(Souls))):

- **Pasif Debuff Spam'ine Son:** Eski 1.x sürümlerindeki "dokundun mu 5 tane sinir bozucu debuff ye" anlayışı kaldırıldı. Yerine okunabilir, telgraflı (telegraphed) bullet-hell desenleri, aktif düşman davranışları ve dinamik biyom mekanikleri geldi.
- **13 Tam Boss Rework'ü:** Başta **Deviantt**, **Mutant**, **Abominationn**, **Trojan Squirrel**, **Cursed Coffin**, **Mech Bosslar**, **Lifelight** ve **Betsy** olmak üzere toplam 13 Eternity boss'u baştan aşağı yenilendi.
- **Event Rework'leri:** **Goblin Army**, **Old One's Army**, **Pirate Invasion** ve **Lunar Events** baştan kurgulandı.
- **Yeni İçerik:** **The Squirrel Workshop** mini-zindanı, 25 yeni silah, 4 yeni zırh seti, 4 yeni miniboss, 11 yeni düşman ve **Soul of Eternity UI**.
- **2.0 DR Azalan Verim Eğrisi (%75 Sert Tavan Kaldırıldı!):** Eternity ve Masochist modlarda artık `%75` sert DR tavanı yoktur; `%15` DR üzerinde yumuşak azalan verim uygulanır ([HitEffectsPlayer.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/ModPlayers/HitEffectsPlayer.cs#L239-L252)):
  - $\text{DR}_{\text{raw}} \le 0.15 \implies \text{DR}_{\text{eff}} = \text{DR}_{\text{raw}}$
  - $\text{DR}_{\text{raw}} > 0.15 \implies \text{DR}_{\text{eff}} = 1 - 0.85^{(\text{DR}_{\text{raw}} / 0.15)}$
  - *Referans Değerler:* `%15 → %15.0` · `%25 → %23.7` · `%30 → %27.8` · `%45 → %38.6` · `%60 → %47.8` · `%75 → %55.6` · `%100 → %66.2`.
  - Classic ve Expert (Eternity kapalı) modlarda vanilla toplamsal DR geçerlidir.
- **`Enchanted Tree` Üretim İstasyonu:** Tüm Pre-Hardmode ve Hardmode **Enchantment**'lar (eskiden Demon/Crimson Altar veya Crystal Ball'da yapılanlar dahil) artık **`Enchanted Tree`** istasyonunda üretilir. `Enchanted Tree`, oyunun en başında `DevianttStarterBag` içinden doğrudan verilir ([DevianttStarterBag.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/Misc/DevianttStarterBag.cs#L36)).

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

> **`Mutant's Pact` Kuralı (Çok Önemli!):** `Mutant's Pact`, **Lunatic Cultist** Eternity düşüşüdür ([Wiki: Mutant's Pact](https://fargosmods.wiki.gg/wiki/Mutant%27s_Pact), [EModeNPCLoot.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/Globals/EModeNPCLoot.cs#L219-L224)). Kullanıldığında Eternity/Masochist modda **+1 ekstra aksesuar slotu** açar, ancak bu slot **yalnızca Fargo Enchantment, Force veya Soul** kabul eder ([EModeAccessorySlot.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Common/EModeAccessorySlot.cs#L20-L38)). Pre-Cultist Hardmode'da (Queen Slime'dan Empress of Light'a kadar) Eternity'de **en fazla 6**, Masochist'te **en fazla 7** aksesuar takılabilir!

---

## 3. 2.0 Reforge Rework'ü ve Endgame Presence Debuff'ları

### 3.1. Aksesuar Reforge Değerleri (Eternity / Masochist 2.0)
Kaynak: [EModeGlobalItem.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/EModeGlobalItem.cs#L89-L114)

| Reforge | Classic / Expert (Vanilla) | Eternity / Masochist (2.0) | Ne Zaman En İyidir? |
| :--- | :--- | :--- | :--- |
| **`Warding`** | `+4 Defense` | **Pre-HM: `+2 Def`** · **HM: `+3 Def`** · **Post-ML: `+4 Def`** | Pre-HM ve Erken/Orta HM'de vuruş başına sabit hasarı kırmak için (özellikle Masochist `1.00x`). |
| **`Armored`** | `+3 Defense` | **`+3% DR`** *(Defense vermez!)* | Yüksek ham hasarlı bosslarda (Wall of Flesh, Duke Fishron, EoL, Moon Lord, Champions, Mutant) **en güçlü tank reforge'u!** |
| **`Hard`** | `+1 Defense` | **`+1.5% DR`** | `Armored` bütçe alternatifi. |
| **`Violent`** | `+4% Melee Speed` | **`+2%` Evrensel Attack Speed** *(tüm sınıflar)* | Hızdan orantılı beslenen silahlar / hibritler. |
| **`Menacing`** | `+4% Damage` | **`+4% Damage`** *(değişmedi)* | Summoner (kritik atamayan minyonlar), DPS yarışları ve `%100` crit üstü. |
| **`Lucky`** | `+4% Crit` | **`+4% Crit`** *(değişmedi)* | Kritik atabilen sınıflarda yüksek hasar bonusu (`d > c`) varken. |

### 3.2. Endgame Presence Debuff'ları (2.0 Gerçeği)
Eski 1.x rehberlerindeki *"Abominable/Mutant Presence defansı ve DR'yi keser"* bilgisi **2.0'da YANLIŞTIR**:
- **`Abominable Presence`** ([AbomPresenceBuff.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Buffs/Boss/AbomPresenceBuff.cs#L22-L27)): Yalnızca **Lifesteal'ı kapatır** (`moonLeech = true`). Defense veya DR düşürmez, Dodge'u kapatmaz.
- **`Mutant Presence`** ([MutantPresenceBuff.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Buffs/Boss/MutantPresenceBuff.cs#L21-L27)): **Defense ve DR yarıya İNMEZ!** Kesin etkileri: Dodge kapalı (`noDodge`), Lifesteal kapalı (`moonLeech`), Graze yarıçapı **`×0.5`**, iyileştirme **`×0.8` (-%20 heal)** ve ilgili Soul toggle'ları kapalı. Bu yüzden Mutant'ta **`Armored` (+3% DR)** reforge'u hâlâ devasa EHP kazandırır!
- **`Mutant Fang` (Vuruş Debuff'ı)** ([UpdatesPlayer.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/ModPlayers/UpdatesPlayer.cs#L828-L834)): Mutant'tan darbe yediğinde geçici olarak **`-10 Defense`**, **`-30% DR`**, `-10% Attack Speed` ve hareket hızı `×0.9` uygular.

---

## 4. Çekirdek Crafting Ağacı (`Soul of Eternity`'ye Giden 4 Yol)

Fargo's Souls'ta güçlenme, 4 ayrı aksesuar ağacının birleşmesiyle olur:

### Yol 1: `Enchantments` → `Forces` → `Soul of Terraria`
- **Pre-Hardmode & Hardmode:** Tüm bireysel Enchantment'lar **`Enchanted Tree`** istasyonunda üretilir.
> **İstasyon notu:** Kodda Force'lar ve sınıf Soul'ları `Luminite Omniforge`, Mega Soul'lar (`Universe`, `Dimensions`) `Crucible of the Cosmos` ister. Crucible, Omniforge'un yerine de geçer; tersi geçerli değildir (Mutant Mod 3.4.0.3, [CrucibleCosmos.cs](https://github.com/Fargo-Team/FargosMutantMod/blob/master/Content/Items/Tiles/CrucibleCosmos.cs)).

- **Post-Moon Lord (`Luminite Omniforge`):** Enchantment'lar **9 Force** altında birleşir: `Timber`, `Terra`, `Earth`, `Nature`, `Life`, `Spirit`, `Death` *(eski Shadow)*, `Will` ve `Cosmos` *(Post-Eridanus — `Starstep Crystal` ister)*.
- **Post-Abominationn:** 9 Force + `Abominable Energy` = **`Soul of Terraria`**.

### Yol 2: Sınıf Soul'ları → `Soul of the Universe`
- **Essence'lar 2.0'da kaldırıldı** (`Barbarian's`, `Sharpshooter's`, `Apprentice's`, `Occultist's`). Eski rehberlerde görürsen aramayın.
- **Post-Moon Lord (`Luminite Omniforge`):** `Berserker's Soul`, `Sniper's Soul`, `Arch Wizard's Soul`, `Conjurist's Soul`. Her biri kendi sınıfına +%22 hasar verir.
- **Post-Abominationn:** 4 Sınıf Soul'u + `Abominable Energy` = **`Soul of the Universe`** (elindeki sınıfa +%50 hasar, +%25 kritik).

### Yol 3: Utility Souls → `Soul of Dimensions`
- **Post-Moon Lord (`Luminite Omniforge`):** `Colossus Soul` + `Supersonic Soul` + `Flight Mastery Soul` + `Trawler Soul` + `World Shaper Soul`.
- **Post-Abominationn:** 5 Utility Soul + `Abominable Energy` = **`Soul of Dimensions`**.

### Yol 4: Eternity Boss Drop'ları → `Soul of the Master`
- Yalnız **Eternity/Masochist**'te düşen aksesuarlar birleşir: `Supreme Deathbringer Fairy` ve `Biotonic` (Deviantt sonrası, WoF öncesi), `Pure Heart` ve `Dubious Circuitry` (3 Mech sonrası), `Lithospheric Lantern` (Plantera sonrası), `Verdant Doomsayer Mask` (Cultist sonrası), `Mark of the Master` (Moon Lord sonrası; `Chalice of the Moon` ister).
- **Post-Abominationn:** bu yedi parça + 15 `Deviating Energy` + 15 `Abominable Energy` = **`Soul of the Master`**. `Anabasis Cell` tarifte yoktur.

### Nihai Eşya: `Soul of Eternity` (Post-Mutant)
`Soul of Terraria` + `Soul of the Universe` + `Soul of Dimensions` + `Soul of the Master` + 30 `Eternal Energy` (Mutant'tan düşer) = **`Soul of Eternity`**.

---

## 5. Doğrulanmış 2.0 Enchantment Etkileri ve `Wizard Enchantment` Hilesi

**`Wizard Enchantment`** artık `Enchanted Tree`'de üretilir ama **`Crystal Ball` tarif malzemesi** olduğundan hâlâ **Hardmode (Pre-Mech)** kapılıdır (tarif: `Wizard Hat` + üç kademeden birer mücevher cübbesi + `Magic Robe` + `Crystal Ball`; [WizardEnchant.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/Accessories/Enchantments/WizardEnchant.cs#L163-L185)). Hemen altındaki tekil Enchantment'ı **Force seviyesine** çıkarır.

2.0 (*Returnal*) ile kritik Enchantment'ların gerçek etkileri (eski 1.x mitlerinden arındırılmış):

| Enchantment | 2.0 Temel Etkisi | 2.0 `Wizard` / Force Etkisi |
| :--- | :--- | :--- |
| **`Tin`** | Taban crit'i kilitlemez; **`+%5` crit** ile başlar, her 2 sn crit vurunca `+5%` artar (**max `+%25`**). `≥5` hasar alınca `+%5`'e sıfırlanır. | CD 0.5 sn'ye düşer, max bonus **`+%35` crit**. |
| **`Adamantite`** | **Mermi bölme YOK!** Doğrudan mermi atan silahlara **`+%20` atış hızı** (+`14°` saçılma). **Homing silahlarda yarılanır (`+%10`).** | **`+%33` atış hızı** (homing silahlarda **`+%16.5`**). |
| **`Hallowed`** | **Dodge ve 10 sn HoT YOK!** Tüm iyileştirme **`+%10`** (`1.1x`); iksir içmek 1 sn mermi iten şok dalgası + **`+100 HP` overheal** verir. | İyileştirme **`+%15`** (`1.15x`), **`+150 HP` overheal**, 2 sn şok dalgası. |
| **`Fossil`** | Hasar alınca `10 HP` iyileştiren kemikler; 0 HP'de **`40 HP`** ile dirilme. | **`200 HP`** dirilme + 2x kemik. |
| **`Crimson`** | `Potion Sickness` yokken saldırılar **lifesteal** yapar + **`+%25` hareket hızı**. | Lifesteal ve hız artar. |
| **`Molten`** | Yakındaki düşmanları yakar; bu ateşle yanan düşman varken **`+%15` hasar**. | Halka büyür, **`+%25` hasar**. |
| **`Tungsten`** | Melee boyutu **`+%50`**, whip menzili **`+%25`**, diğer silahlar 2.5 sn CD ile `%75` şok dalgası. | Melee `+%70`, whip `+%33`, şok dalgası üç kat sık. |
| **`Silver`** | Mükemmel parry kısa süreliğine **`+%100` (2x) hasar** + kısa kalkan CD. | Parry Boost süresi 3x, daha kısa CD. |
| **`Bee`** | **Uçuş (kanat)** + yavaş düşüş + uçarken arı sürüsü çıkaran çiçekler + `Hive Pack` etkisi. | Kanat gücü ve arı sürüsü hasarı artar. |
| **`Spectre`** | Hasar alınca `10 HP` ruhlar; 0 HP'de **`100 HP`** + 5 sn dokunulmaz hayalet dirilme. | **`200 HP`** dirilme, 2x ruh sayısı & hasarı. |
| **`Beetle`** | Uçuş bonusu yok; vurarak **6 böceğe kadar** biriktirir (her biri **`+%2.5` DR**, max **`%15` DR**). | Tavan **9 böcek** (max **`%22.5` DR**). |
| **`Valhalla Knight`** | `+15 Def`/`+%15` heal kaldırıldı; binek hız/ivme/zıplama **`1.5x`**, dash, çift zıplama. | Binek ivmelenme **`2x`**. |

*(Diğer temel mekanikler: **Graze** — `Sparkling Adoration` 1.25x, `Burning Desire` 1.30x; `Styx Armor` ise graze ile değil **vurarak** şarj olur; **Parry** — `Silver Enchantment`; **Soul Toggles** — envanter altındaki anahtar ikonundan gereksiz görsel efektleri ve ışınlanmaları kapat!)*

---

## Kalıcı Güçlendirmeler: Basmalı mı?

Bir kez kullanılır ve kalıcıdır. `Deer Sinew`, `Concentrated Rainbow Matter` ve `Ordinary Carrot`'ın etkisini toggle menüsünden açıp kapatabilirsin, o yüzden basmak seni bağlamaz.

<!-- MOTOR:permanent -->
### Kullan, ama ayarını bil

| Eşya | Zorluk | Nereden | Ne yapar | Karar |
| :--- | :--- | :--- | :--- | :--- |
| `Deer Sinew` | Eternity + Masochist | Deerclops çantası | Slot harcamadan dash verir. Bedeli: hasarın 0.95 katına iner, 10'dan fazla hasar yiyince 2.5 saniye `Slow` alırsın. | **Bas.** Başka bir dash takılıyken ya da binekteyken hem dash'i hem cezası kapalıdır, yani zararı yoktur. Dash'siz kaldığında kazandırır: Deviantt'ta (Eternity) dash'siz build yaklaşık +6 puan alır (TAHMİN). Dash aksesuarını bunun için çıkarma, o neredeyse hep daha iyi. Tek istisna Plantera: bazı build'lerde `Supreme Deathbringer Fairy` yerine hasar veya savunma eşyası takıp buna güvenmek 1-2 puan fazla verir (TAHMİN). Cezasını istemezsen toggle menüsünden kapat. Kaynak: [DeerSinew.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/Consumables/DeerSinew.cs) |
| `Concentrated Rainbow Matter` | Eternity + Masochist | Rainbow Slime (%50) | Canın yarının altına inince, yakında düşman varsa can iksirini kendi içer. | **Bas.** İksiri kendin zamanlamak istersen toggle menüsünden kapat ya da mod ayarından %50 eşiğini düşür. Kaynak: [FargoSoulsPlayer.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/ModPlayers/FargoSoulsPlayer.cs) |
| `Ordinary Carrot` | Eternity + Masochist | Frost Legion kardan adamları (%4) | Sağ tıkla uzağı görmeni sağlar. Kapalı gelir. | Denk gelirse bas, bunun için kasma. Kullanmak için toggle menüsünden aç. Kaynak: [OrdinaryCarrot.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/Consumables/OrdinaryCarrot.cs) |

### Hemen kullan

| Eşya | Zorluk | Nereden | Ne yapar | Karar |
| :--- | :--- | :--- | :--- | :--- |
| `Mutant's Pact` | Eternity + Masochist | Lunatic Cultist çantası | +1 aksesuar slotu. İçine yalnızca Enchantment, Force veya Soul girer. | Düştüğü an bas. Listedeki en büyük güç artışı budur. Kaynak: [EModeAccessorySlot.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Common/EModeAccessorySlot.cs) |
| `Demon Heart` | Expert ve üstü | Wall of Flesh çantası | +1 aksesuar slotu. | Düştüğü an bas. Kaynak: tModLoader.dll |
| `Life Crystal` | Her zorluk | Yeraltı | +20 maksimum can, 400 cana kadar (15 tane). | İlk 15'i hemen bas. Sonrasında 3 tane sakla, `Palladium Enchantment` ister. Kaynak: tModLoader.dll |
| `Life Fruit` | Her zorluk | Hardmode Jungle | +5 maksimum can, 500 cana kadar (20 tane). | 20 tane bas, bir tane de `Aegis Fruit` için ayır. Kaynak: tModLoader.dll |
| `Mana Crystal` | Her zorluk | 5 `Fallen Star` | +20 maksimum mana, 200 manaya kadar (9 tane). | Hepsini bas, Magic oynamasan da ucuz. Kaynak: tModLoader.dll |
| `Aegis Fruit` | Her zorluk | `Life Fruit`'u Shimmer'a at | +4 savunma. | Shimmer'dan çıkan dövüş eşyaları içinde ilk bunu yap. Kaynak: tModLoader.dll |
| `Vital Crystal` | Her zorluk | `Life Crystal`'ı Shimmer'a at | Doğal can yenilenmen daha çabuk hızlanır. | Bir fazla `Life Crystal`'ın olunca yap. Kaynak: tModLoader.dll |
| `Arcane Crystal` | Her zorluk | `Mana Crystal`'ı Shimmer'a at | Mana daha erken ve daha hızlı dolar. | Magic oynuyorsan yap. Kaynak: tModLoader.dll |
| `Galaxy Pearl` | Her zorluk | `Pink Pearl`'ü Shimmer'a at | +0.03 şans. | Etkisi küçük, inci çıkarsa bas. Kaynak: tModLoader.dll |
| `Rabies Vaccine` | Eternity + Masochist | `Cave Bat` ve `Giant Bat` (%5) | `Feral Bite`'a kalıcı bağışıklık. | Düşünce bas. Bir kez kullanınca artık düşmez. Kaynak: [UpdatesPlayer.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/ModPlayers/UpdatesPlayer.cs) |
| `Mutant's Discount Card` | Eternity + Masochist | Wall of Flesh çantası | `Mutant` NPC'nin fiyatları %20 düşer. | Alışverişten önce bas. Kaynak: kurulu Mutant Mod 3.4.0.7 |
| `Mutant's Credit Card` | Eternity + Masochist | Duke Fishron çantası | `Mutant` NPC'nin fiyatları %30 daha düşer, öbür kartla birlikte %50. | Alışverişten önce bas. Kaynak: kurulu Mutant Mod 3.4.0.7 |
| `Torch God's Favor` | Her zorluk | Yeraltında 100'den çok meşale yakınca başlayan olay | Koyduğun meşale biyomun meşalesine döner, şansın düşmez. | Bas. Kaynak: tModLoader.dll |
| `Ambrosia` | Her zorluk | Herhangi bir meyveyi Shimmer'a at | Kazma ve blok koyma %5 hızlanır. | Bas, bir meyveye mal olur. Kaynak: tModLoader.dll |
| `Gummy Worm` | Her zorluk | `Gold Worm`'u Shimmer'a at | +3 balıkçılık gücü. | Balık tutacaksan bas. Kaynak: tModLoader.dll |
| `Artisan Loaf` | Her zorluk | `Skeleton Merchant` | Crafting istasyonlarına 4 blok daha uzaktan erişirsin. | Bas. Kaynak: tModLoader.dll |
| `Minecart Upgrade Kit` | Her zorluk | Üç mech boss'un parçaları | Vagonların hızlanır ve düşmanlara ateş eder. | Bas. Kaynak: tModLoader.dll |
| `Advanced Combat Techniques` | Her zorluk | Blood Moon'da balık tut; 2. cilt için `Spell Tome`'u Shimmer'a at | Her cilt köylülere +%20 hasar ve +6 savunma verir. Karaktere değil dünyaya işler. | Bas. Kaynak: tModLoader.dll |
| `Peddler's Satchel` | Her zorluk | `Peddler's Hat`'i Shimmer'a at | `Traveling Merchant` bir eşya fazla satar. Dünyaya işler. | Bas. Kaynak: tModLoader.dll |

### Kullanma

| Eşya | Zorluk | Nereden | Ne yapar | Karar |
| :--- | :--- | :--- | :--- | :--- |
| `Death Fruit` | Her zorluk | Mutant Mod (kaynağı DOĞRULANMADI) | Maksimum canını düşürür: önce `Life Fruit`'ları, sonra `Life Crystal`'ları, sonra 20'şer can geri alır. | **Basma.** Kendini zorlamak isteyenler içindir. `Life Fruit`'ların silindiyse yeniden toplaman gerekir. Kaynak: kurulu Mutant Mod 3.4.0.7 |
| `Koha Crystal` | Her zorluk | Mutant Mod (kaynağı DOĞRULANMADI) | Bastığın `Mana Crystal`'ları geri alır, maksimum manan düşer. | **Basma.** Kaynak: kurulu Mutant Mod 3.4.0.7 |
<!-- /MOTOR -->

---

## Binekler: Ne Zaman Binmeli?

Binek aksesuar slotu harcamaz, ama bindiğin anda ekipmanının hareket kısmı kapanır. Kaynak: `tModLoader.dll` (`Player.Update`, `Mount.Initialize`) ve Fargo 2.0 kaynak kodu.

- **Kanat, bot ve normal dash çalışmaz.** Hızın bineğin hızı olur. Bu yüzden bot ve dash slotuna hasar ya da savunma eşyası koyabilirsin. Yetenek tuşuyla yapılan dash binekte de çalışır: `The Queen's Stinger`, `Supreme Deathbringer Fairy`, `Betsy's Heart`, `Mark of the Master`, `Soul of the Master` ([kod](https://github.com/Fargo-Team/FargosSoulsMod/blob/dev/Core/ModPlayers/AccessoryEffectsPlayer.cs#L120)). Kanadı çıkarma, binekten düşersen gerekir.
- **Hitbox'ın büyür.** Çoğu binek seni 8-34 piksel uzatır, yani daha kolay vurulursun. `Witch's Broom` hiç büyütmez.
- **`Valhalla Knight Enchantment`, `Force of Will` veya `Soul of Terraria`** binekte dash verir ve `dashSpeed` değerini 1.5 katına çıkarır.
- **`Shrimpy Truffle`** normalde yalnız suda, yağmurda veya canın yarının altındayken tam hızlıdır ve +%15 hasar verir. `Mutant Antibodies`, `Mark of the Master` veya `Soul of the Master` takarsan bu hep açık kalır.
- **Binilmeyecek yerler (Eternity/Masochist):** Deerclops ve Golem yakınında uçan binekten düşersin. Lunatic Cultist ve Mutant'ın sütun saldırısı da seni binekten atar.

Her boss için en iyi binek ve binmenin puana etkisi build'in **Binek** satırında yazar. Hız ve kaynaklar: [item-catalog.md](data/item-catalog.md).

---

## 6. Doğrulanmış 2.0 Eternity Silah Nerf'leri & Nerf Kaldırmaları

Kaynak: [Wiki: Weapons](https://fargosmods.wiki.gg/wiki/Eternity_Mode/General_Changes/Weapons) · [EModeItemBalance.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/EModeItemBalance.cs)

- **Ağır Nerfliler (Eternity/Masochist):**
  - **`Zenith`:** Pre-Abominationn **`-%70` vuruş hızı** (hit CD `15 → 50`), Post-Abominationn **`-%50`** (CD `30`), Post-Mutant nerf kalkar (CD `15`). Ölçümde gerçek kayıp daha küçük çıktı: sonraki kılıçlar yine vurduğu için DPS Abominationn'dan önce ~%30, sonra ~%23 düşer. Champion'ların çoğunda `Terrarian` öne geçer.
  - **`Star Cannon`:** Hasar **`-%40`** (`0.6x`).
  - **`Daedalus Stormbow`:** Hız **`-%30`** (`0.7x`).
  - **`Betsy's Wrath` (`Betsy's Curse`):** Savunma kırma **`-40 → -25 Defense`** ve süresi kısaltıldı.
  - **`Phantasm` / `Nebula Arcanum` & `Blaze`:** Hasar **`-%20`** (`0.8x`).
  - **`Stardust Dragon Staff`:** Hasar **`-%33`** (`0.67x`) · **`Last Prism`:** Hasar **`-%25`** (`0.75x`).
  - **`Razorpine`:** Hasar **`-%30`** (`0.7x`) · **`Morning Star` / `Spectre Staff` / `Xeno Staff`:** Hasar **`-%30`** (`0.7x`).
  - **`Starfury` / `Phoenix Blaster`:** Hasar **`-%20`** · **`Molten Fury`:** Hasar **`-%15`** · **`Boomstick`:** Hız **`-%20`** (ikisi de 2.0.0.17) · **`Vampire Knives`:** Lifesteal `1/2`–`1/3`.
- **2.0'da NERFİ KALDIRILAN / BUFF'LANANLAR:**
  - **`Demon Scythe`:** Eski Evil Boss öncesi -%40 nerfi **KALDIRILDI!** Pre-HM'de tam güçte S-Tier!
  - **`Snowman Cannon`:** Eski -%30 hız nerfi **KALDIRILDI!**
  - **`Super Star Shooter`:** Eski 7 pierce tavanı **KALDIRILDI!**
  - **`Solar Eruption`:** **`+%25` hasar buff'ı** (`1.25x`) + Melee bug fix!
  - **`Avenger Emblem`:** `+12% → +15%` hasar.
- **2.0'da Nerfsiz Meta Silahlar:** `Night's Edge`, `True Night's Edge`, `Terra Blade`, `Blade Staff`, `Sanguine Staff`, `Terraprisma`, `Stardust Cell Staff`, `Vortex Beater`, `Megashark`, `Tsunami`, `Bee's Knees`, `Beenades`, `Hellwing Bow`, `Razorblade Typhoon`, `Golden Shower`.

---

## 7. Fargo's Mutant Mod QoL İpuçları (Grind'ı Sıfırla)

- **30'lu Sonsuz İksir:** Herhangi bir buff iksirinden **30 adet** toplayıp üstünde, `Piggy Bank`'te, `Safe`'te veya `Potion Cooler`'da tutarsan tükenmeden sonsuz aktif buff verir (süresi en az 2 dakika olan iksirler).
- **Anında Arena Araçları:** `Instabridge`, `Double Obsidian Instabridge` (WoF), `Mini Instabridge`.
- **Omnistation:** Tüm vanilla buff istasyonlarını tek blokta birleştirir.
- **Kritik NPC'ler:** **Mutant** (boss çağırıcıları), **Deviantt** (miniboss çağırıcıları, `Eternity Advisor`), **Abominationn** (event kontrolü), **LumberJack** (tüm odunlar), **Squirrel** (craftladığın Enchantment/Force/Soul kopyalarını parayla satar).
