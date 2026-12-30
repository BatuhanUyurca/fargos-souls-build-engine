# v4–v6 Değişiklikleri

> v4 öncesi durum `_backup_pre_v4/` klasöründedir. Bu dosyadaki tablolar eski ve yeni motorun karşılaştırılmasıyla üretildi.

## 1. Kaynaklar

- **KOD:** [FargosSoulsMod `2.0` dalı](https://github.com/Fargo-Team/FargosSoulsMod/tree/7d8653d009d03c83a36133ddb79130ef495935e7). Fargo eşyaları ve bossları, Eternity boss çarpanları, debuff'lar, tarifler.
- **OYUN:** Bu bilgisayardaki `tModLoader.dll` (1.4.4.9). Vanilla silah hasarı/hızı/kritiği, zırh savunması ve boss canı `SetDefaults` ile okundu.
- **TAHMİN:** Atış başına isabet, delme/güdüm katkısı, minyon ve elde tutulan silahların vuruş aralığı, `effect_dps`, temsili boss darbesi.

## 2. Yanlış çıkan ve düzelen kurallar

| Eski | 2.0'da doğrusu |
| :--- | :--- |
| Moon Lord yanlış sınıfa bağışık (`Nullification Curse`) | Çağrılan sınıf 1.75x, diğerleri 1x (`MoonLord.cs`) |
| Plantera `Neurotoxin` ile 100 DPS verir | `Neurotoxin` yok; `Ivy Venom` saniyede 8 can |
| Banished Baron `Oceanic Maul` verir | `Defenseless` verir; `Oceanic Maul` Duke Fishron'da |
| Skeletron Prime dodge'u kapatır | Kapatmaz; Empress yalnız gündüz kapatır |
| `Abominable Presence` / `Mutant Presence` Defense ve DR'yi keser | Kesmez; `Mutant Fang` keser |
| `Curse of the Moon` -10 Defense, Eye of Cthulhu verir | -20 Defense; Cultist, Moon Lord ve Mutant verir |
| Oyuncu DR'sinde %75 tavan, Masochist'te +%10 düşman DR'si | İkisi de yok; %15 üstünde azalan verim var |
| Erken bosslara sonradan açılan eşyalar öneriliyordu | `ITEM_MIN_BOSS` her eşyayı tarifine göre kilitler |

## 3. Boss değerleri (Eternity)

| # | Boss | Can eski → yeni | Defense | DR |
| :-: | :--- | :--- | :--- | :--- |
| 4 | Cursed Coffin | 6000 → **7000** | 10 → **15** | 0.0 |
| 6 | Brain of Cthulhu | 7755 → **7969** | 14 | 0.25 |
| 7 | Queen Bee | 6666 → **4760** | 16 → **8** | 0.0 |
| 8 | Skeletron | 11408 → **12940** | 18 | 0.0 |
| 9 | Deerclops | 14875 → **13090** | 10 | 0.0 |
| 10 | Deviantt (2.0) | 25200 → **19250** | 10 | 0.0 |
| 11 | Wall of Flesh | 22400 → **21280** | 12 → **0** | 0.22 |
| 12 | Queen Slime | 38880 → **33120** | 26 | 0.0 |
| 13 | Banished Baron | 64000 → **50000** | 26 → **15** | 0.0 |
| 14 | The Destroyer | 120000 | 28 | 0.0 → **0.2** |
| 15 | Skeletron Prime | 58800 → **54600** | 28 | 0.0 |
| 16 | The Twins | 70500 → **60000** | 22 | 0.1 |
| 17 | Lifelight | 110000 → **96000** | 28 | 0.22 → **0.0** |
| 18 | Plantera | 71400 → **84000** | 24 | 0.25 → **0.11** |
| 20 | Betsy | 100000 → **75000** | 38 | 0.0 |
| 21 | Duke Fishron | 135000 → **143000** | 45 | 0.0 |
| 22 | Empress of Light | 147000 → **127400** | 50 | 0.0 → **0.2** |
| 23 | Lunatic Cultist | 79999 → **112000** | 42 | 0.0 |
| 24 | Moon Lord | 367500 → **468000** | 50 → **58** | 0.0 |
| 25 | Champion of Timber | 800000 → **400000** | 50 | 0.0 |
| 26 | Champion of Terra | 340000 → **230000** | 80 | 0.0 |
| 27 | Champion of Earth | 760000 → **640000** | 80 | 0.0 |
| 28 | Champion of Nature | 1800000 → **800000** | 70 → **100** | 0.35 → **0.0** |
| 29 | Champion of Life | 110000 → **420000** | 0 | 0.9 → **0.0** |
| 30 | Champion of Death | 660000 → **420000** | 60 | 0.0 |
| 31 | Champion of Spirit | 1260000 → **600000** | 60 → **40** | 0.2 → **0.0** |
| 32 | Champion of Will | 840000 → **420000** | 80 | 0.0 |
| 33 | Eridanus, Champion of Cosmos | 1200000 → **1000000** | 70 | 0.1 |
| 34 | Abominationn | 3000000 → **2200000** | 80 | 0.0 |
| 35 | Mutant | 9700000 → **7500000** | 255 → **200** | 0.0 |

Golem'in canı gövde + kafadır. Skeletron ve Brain of Cthulhu'da eller ve creeper'lar dahildir. The Destroyer'ın 0.20 DR'si, kıvrılma ve son %10 cezalarının ortalaması olarak TAHMİN'dir.

## 4. Silah değerleri

| Silah | Hasar | Vuruş aralığı (tick) | Kritik |
| :--- | :--- | :--- | :--- |
| `Platinum Broadsword` | 16 | 19 → **17** | 4 |
| `Mace` | 18 | 36 → **45** | 4 |
| `Ice Boomerang` | 21 | 16 → **20** | 4 → **6** |
| `Enchanted Sword` | 23 | 21 → **20** | 4 |
| `Leash of Cthulhu` | 34 → **250** | 26 → **16** | 4 |
| `The Rotted Fork` | 17 | 25 → **31** | 4 |
| `Volcano` | 40 | 34 → **40** | 4 |
| `Sunfury` | 64 | 42 → **45** | 4 → **11** |
| `Night's Edge` | 40 | 21 → **25** | 4 |
| `Demon/Tendon Bow` | 19 | 25 → **30** | 4 |
| `Boomstick` | 14 | 42 → **40** | 4 |
| `Musket` | 31 | 36 → **32** | 4 → **11** |
| `Phoenix Blaster` | 33 → **30** | 14 | 4 |
| `Snapthorn` | 18 | 24 → **30** | 4 |
| `Spinal Tap` | 27 | 28 → **30** | 4 |
| `Shadowflame Knife` | 38 | 11 → **12** | 4 → **7** |
| `The Dicer` | 76 → **60** | 22 → **25** | 4 |
| `Daybreak` | 150 | 15 → **16** | 4 |
| `Dart Rifle` | 52 | 24 → **38** | 4 |
| `Dart Rifle/Pistol` | 52 | 24 → **38** | 4 |
| `Snowman Cannon` | 67 | 19 → **15** | 4 |
| `Eventide` | 50 | 22 → **30** | 4 |
| `Sky Fracture` | 38 | 20 → **30** | 24 |
| `Refractor Blaster` | 44 → **30** | 12 → **4** | 4 |
| `Razorpine` | 48 | 9 → **8** | 4 |
| `Blizzard Staff` | 58 | 7 → **5** | 4 |
| `Razorblade Typhoon` | 85 | 30 → **40** | 4 |
| `Morning Star` | 165 | 35 | 4 → **14** |
| `Kaleidoscope` | 180 | 28 → **30** | 10 → **4** |
| `Zenith` | 190 | 30 | 4 → **14** |
| `S.D.M.G.` | 85 | 5 | 4 → **14** |
| `Dragon's Breath` | 115 → **55** | 9 → **45** | 4 |
| `Lunar Flare` | 100 | 20 → **10** | 4 |
| `The Blender` | 215 → **198** | 18 → **25** | 4 |
| `Gemini Glaives` | 190 → **300** | 14 → **60** | 4 |
| `Styx Gazer` | 265 → **1700** | 18 → **22** | 4 |
| `Staff of Unleashed Ocean` | 165 → **240** | 14 → **36** | 4 |
| `Abigail's Flower` | 10 → **6** | 36 | 4 |
| `Flinx Staff` | 10 → **8** | 30 | 4 |
| `Vampire Frog Staff` | 14 → **11** | 30 | 4 |
| `Hornet Staff` | 14 → **12** | 34 | 4 |
| `Blade Staff` | 10 → **6** | 15 | 4 |
| `Nimbus Rod` | 36 → **30** | 20 → **22** | 4 |
| `Betsy's Wrath` | 65 → **100** | 20 → **30** | 4 |

## 5. Eternity #1 değişimi

Eski ve yeni puan aynı ölçekte değildir, yalnız kazananı karşılaştırın. **≈**: isabet tahmini %25 şaşarsa başka sınıf öne geçebilir.

| # | Boss | Eski #1 | Yeni #1 |
| :-: | :--- | :--- | :--- |
| 1 | Trojan Squirrel | Boomstick + Snapthorn Hibrit | ≈ Boomstick + Platinum Ranger (`85.3`) |
| 2 | King Slime | Boomstick + Snapthorn Hibrit | ≈ Boomstick + Platinum Ranger (`83.5`) |
| 3 | Eye of Cthulhu | Demon Scythe / Diamond Staff Mage | Demon Scythe + Jungle Mage (`83.2`) |
| 4 | Cursed Coffin | Demon Scythe + Snapthorn Hibrit | ≈ Demon Scythe + Jungle Mage (`84.6`) |
| 5 | Eater of Worlds | Demon Scythe + Snapthorn Hibrit | ≈ Demon Scythe + Jungle Mage (`83.0`) |
| 6 | Brain of Cthulhu | Demon Scythe + Snapthorn Hibrit | ≈ Demon Scythe + Jungle Mage (`84.4`) |
| 7 | Queen Bee | Snapthorn + Imp/Hornet Summoner | ≈ Snapthorn + Imp Summoner (`87.3`) |
| 8 | Skeletron | The Bee's Knees + Hive Pack Ranger | The Bee's Knees + Crimson Ranger (`88.3`) |
| 9 | Deerclops | Night's Edge + Spinal Tap Hibrit | ≈ The Bee's Knees + Necro Ranger (`88.2`) |
| 10 | Deviantt (2.0) | Night's Edge + Spinal Tap Hibrit | ≈ Night's Edge + Molten Melee (`86.7`) |
| 11 | Wall of Flesh | Night's Edge + Molten Melee | Night's Edge + Crimson Melee (`84.2`) |
| 12 | Queen Slime | Wizard+Adamantite Dart + Sanguine Hibrit | ≈ Meteor Staff + Adamantite + Sanguine Hibrit (`89.6`) |
| 13 | Banished Baron | Wizard+Adamantite Dart + Sanguine Hibrit | Cool Whip + Sanguine Summoner (`88.3`) |
| 14 | The Destroyer | Wizard+Adamantite Dart + Sanguine Hibrit | ≈ Daedalus Stormbow + Adamantite Ranger (`79.1`) |
| 15 | Skeletron Prime | Durendal + Sanguine Summoner | ≈ Durendal + Sanguine Summoner (`88.1`) |
| 16 | The Twins | Durendal + Sanguine Summoner | ≈ Refractor Blaster + Hallowed + Sanguine Hibrit (`89.6`) |
| 17 | Lifelight | True Night's Edge + Hallowed Melee | ≈ Durendal + Spider + Sanguine Summoner (`85.0`) |
| 18 | Plantera | Durendal + Sanguine Summoner | ≈ Refractor Blaster + Hallowed Mage (`76.8`) |
| 19 | Golem | Terra Blade + Wizard+Spectre Melee | ≈ Snowman Cannon + Hallowed + Raven Hibrit (`88.0`) |
| 20 | Betsy | Dark Harvest + Raven/Xeno Summoner | ≈ Dark Harvest + Raven Summoner (`92.7`) |
| 21 | Duke Fishron | Gaia Typhoon / Snowman Graze Hibrit | ≈ Snowman Cannon + Beetle + Raven Hibrit (`82.7`) |
| 22 | Empress of Light | Gaia Typhoon / Snowman Graze Hibrit | Dark Harvest + Raven Summoner (`88.7`) |
| 23 | Lunatic Cultist | Gaia Terraprisma + Tsunami Multiclass | Kaleidoscope + Terraprisma Summoner (`91.5`) |
| 24 | Moon Lord | Gaia 4-Class Pillar Rotation (Nullification-Proof) | ≈ Gaia 4 Sınıf Rotasyonu (`82.4`) |
| 25 | Champion of Timber | Solar Zenith + Terraprisma Multiclass | ≈ Zenith + Solar + Terraprisma Hibrit (`95.8`) |
| 26 | Champion of Terra | Solar Zenith + Terraprisma Multiclass | Zenith + Solar + Terraprisma Hibrit (`96.4`) |
| 27 | Champion of Earth | Solar + Star Wrath (2.0 Meta) Melee | ≈ Kaleidoscope + Terraprisma Summoner (`93.8`) |
| 28 | Champion of Nature | Stardust + Kaleidoscope + Terraprisma Summoner | ≈ Kaleidoscope + Terraprisma Summoner (`94.0`) |
| 29 | Champion of Life | Solar Zenith + Terraprisma Multiclass | ≈ Kaleidoscope + Terraprisma Summoner (`94.8`) |
| 30 | Champion of Death | Stardust + Kaleidoscope + Terraprisma Summoner | ≈ Kaleidoscope + Terraprisma Summoner (`95.1`) |
| 31 | Champion of Spirit | Stardust + Kaleidoscope + Terraprisma Summoner | ≈ Kaleidoscope + Terraprisma Summoner (`94.6`) |
| 32 | Champion of Will | Stardust + Kaleidoscope + Terraprisma Summoner | ≈ Kaleidoscope + Terraprisma Summoner (`95.1`) |
| 33 | Eridanus, Champion of Cosmos | Stardust + Kaleidoscope + Terraprisma Summoner | ≈ Kaleidoscope + Terraprisma Summoner (`92.9`) |
| 34 | Abominationn | Stardust + Kaleidoscope + Terraprisma Summoner | ≈ Eridanus 4 Sınıf Rotasyonu (`90.2`) |
| 35 | Mutant | Styx Graze + Abominable Wand + Mega Souls | ≈ Eridanus 4 Sınıf Rotasyonu (Diffractor / Demise / Zenith) (`83.7`) |

## 6. Souls 2.0.0.8 ve Mutant Mod 3.4.0.3 güncellemesi

Kaynak: kurulu `.tmod` dosyaları ve Steam yama notları ([Souls](https://steamcommunity.com/sharedfiles/filedetails/changelog/2815540735), [Mutant](https://steamcommunity.com/sharedfiles/filedetails/changelog/2570931073)).

- Deviantt taban hasarı 40 → **38** (2.0.0.6). Eternity #1 Melee'den Ranged'a geçti; yukarıdaki tablo v4.1 anını gösterir.
- `Battle Cry` 10x → **3x** (etkinlikte 2x), `War Horn` **5x** (etkinlikte 3x) (3.4.0.3).
- Force, sınıf Soul'ları ve yardımcı Soul'lar `Luminite Omniforge` ister; `Crucible of the Cosmos` onun yerine de geçer. `Sigil of Champions` `Ancient Manipulator`'da yapılır.

## 7. Kolaylık notu ve taktikler

Kaynak: modun `AdvisorEntries` geliştirici ipuçları (2.0.0.8) ve boss kodu.

- Her build'e boss bazında `Kolaylık` (1-5), her bossa taktik ve gerekiyorsa `En rahat` build eklendi (`data/ease.py`).
- Her bossa `Kestikten sonra` adımları eklendi (`BOSS_AFTER`); sayılar `EModeNPCLoot.cs`, boss çantaları ve tariflerden.
- Düzeltilen yanlış tavsiyeler: Deerclops ve Golem'e platform (`LowGroundBuff` platformda durdurmaz), King Slime'dan uzağa kaçmak, Twins'te önce tek gözü öldürmek (canları ortak), Prime'da kolları kesmek, Queen Slime'da hep uçmak, Cursed Coffin'in temas hasarı.
- Sitede boss DR'si 100 kat fazla görünüyordu, düzeltildi.

## 8. v4.2: summoner cezası kaldırıldı, vanilla farkları eklendi

Kaynak: kurulu Souls 2.0.0.8 DLL'i ve `2.0` dalı.

- Motor Eternity'de 3 üstü minyona %22, başka sınıfla kullanılan minyona ek kesinti uyguluyordu. `MinionStack` ve `SummonMulticlass` yalnızca kullanılmayan çeviri metinleri; kodda ceza yok. İkisi de kaldırıldı.
- Gerçek olan tek summon cezası `WhipStack`: düşmanda n kırbaç etiketi varsa her biri `(0.5 + 0.5n) / n` güçle çalışır.
- `Hallowed Armor` dodge beklemesi Eternity/Masochist'te 45 saniye (30 değil).
- `Vanilla'dan Farklar` listesi eklendi (`data/vanilla_diff.py`). Sırası yorumdur.
- Pumpkin/Frost Moon ganimet kuralı metinde geçiyor ama kodda kullanımı bulunamadı, listeye alınmadı.

## 9. v4.3: tutarlılık düzeltmeleri

- Sonsuz iksir üstünden, `Piggy Bank`'ten, `Safe`'ten ve `Potion Cooler`'dan çalışır (kurulu Mutant Mod 3.4.0.3, `FargoPlayer.PostUpdateBuffs`: `bank` ve `bank2` taranır). v4.2'deki "`Piggy Bank`'ten çalışmaz" notu yanlıştı.
- `Lifeforce Potion` Hardmode'dan itibaren hesaba katılıyor: taban canın +%20'si. Pre-Hardmode'da `Prismite` olmadığı için yok.
- 12-16. bosslarda ve Plantera'da Karma build, Magic build'in kopyasıydı; artık farklı silah ya da zırh kullanıyor.
- Sitede ham hasar seçili zorluğa göre gösteriliyor; önceden hep Eternity değeriydi.
- Sitedeki kıyaslama paneli motorun formülünü kullanıyor (`data/test_site.py` denetler).
- 5. bölümdeki #1 tablosu v4.1 anını gösterir; güncel liste [05](../05-Puanlama-Sistemi-ve-En-Yuksek-Puanli-Buildler.md) dosyasındadır.

## 10. v4.4: zırh ve aksesuarı motor seçiyor

- Eski sürümde ekipman elle, Eternity'ye göre seçiliyordu; site bazen önerilenden yüksek puanlı alternatif gösteriyordu (örnek: Masochist Deviantt'ta `Molten Armor` yerine `Crimson Armor`).
- `best_gear()` artık her boss, sınıf ve zorluk için aynı roldeki zırh ve aksesuarları tek tek dener. Listelenen hiçbir zırh veya aksesuar önerileni geçemez (test 11).
- Zırh zorluğa göre değişebildiği için build adlarında zırh yazmaz.
- Bir birleşik eşya ile malzemesi birlikte önerilmez (`Ankh Shield` + `Bezoar`, `Star Veil` + `Cross Necklace` gibi).
- Silahlar hâlâ elle seçilir ve dört zorlukta aynıdır; silah alternatiflerinde küçük artılar görülebilir.
- Sınır: motor eşyaları birer birer değiştirir. Yalnız birlikte işe yarayan iki değişikliği kaçırabilir.

## 11. v4.5: binekler

- 15 binek eklendi (`MOUNT_DB`). Hız, hitbox ve düşme oranı yerel `tModLoader.dll`'den okundu (`Mount.Initialize`, `Mount.RunSpeed`, `ItemDropDatabase`).
- Binekteyken oyun kanadı ve roket botu kapatır, koşu hızını bineğinkiyle değiştirir, normal dash'i engeller (`Player.Update`, `Player.DashMovement`, Fargo `DashManager.cs`; yetenek tuşuyla yapılan dash için bölüm 27). Motor bu yüzden ekipman mobilitesini saymaz, bot ve dash slotlarını başka eşyaya açar. Kanat yedek olarak kalır.
- `Valhalla Knight Enchantment` ve `Force of Will` bineğin `dashSpeed` değerini 1.5 katına çıkarır ve binekte dash verir. `Mutant Antibodies`, `Mark of the Master` ve `Soul of the Master` `Shrimpy Truffle`'ı hep tam hızda tutar (+%15 hasar).
- Eternity/Masochist'te Deerclops ve Golem yakınında uçan binek kullanılamaz. Lunatic Cultist ve Mutant'ın sütunları binekten düşürür (puana etkisi yok, not olarak yazılır).
- Binek ancak yayadan en az 0.5 puan iyiyse önerilir. Daha küçük fark "hata payı içinde" diye yazılır.
- **TAHMİN:** hız ve uçuşun mobilite puanına çevrimi, büyüyen hitbox'ın isabet oranına etkisi. Binekteki ekstra zıplamalar sayılmaz.
- At eyerleri, golf arabası, `Hardy Saddle`, `Drill Containment Unit` gibi dövüşte öne çıkmayan binekler listede yok.

## 12. v4.6: kalıcı güçlendirmeler

- `data/permanent.py`: kalıcı eşyalar ve kararları. Fargo etkileri mod kaynak kodundan, vanilla etkileri yerel `tModLoader.dll`'den okundu.
- `Deer Sinew`: başka dash takılıyken ya da binekteyken dash'i de cezası da çalışmaz (`DeerSinewEffect.AddDash`). Önerilen setlerin hepsinde dash olduğu için puanları değiştirmez.
- Dash'siz sette Deviantt'tan Mutant'a her boss'ta artı verir (test 13). **TAHMİN:** dash'inin 1.0 mobilite sayılması. Mobilite katkısı 0 sayılsa bile sonuç artı kalıyor. `Slow` cezası puana katılmadı.
- Diğer kalıcı eşyalar (ör. `Aegis Fruit` +4 savunma) her build'e aynı şekilde eklenir, bu yüzden puana katılmadı.
- `Death Fruit` ve `Koha Crystal`'ın nereden geldiği bulunamadı.

## 13. v4.7: fazla dash

- Aynı anda tek dash çalışır. Sette başka dash varsa motor artık dash slotuna başka rolden eşya da dener (`swap_options`). 128 build yükseldi, en çok Masochist Moon Lord'da (+4.0'a kadar).
- 2 build düştü (Masochist Abominationn rotasyon -0.4, Mutant melee -0.1): motor eşyaları birer birer değiştirdiği için eski, biraz daha iyi seti kaçırıyor.
- `Deer Sinew`'a güvenip dash aksesuarını çıkarmak 260 build'in 6'sında en az 0.5 puan daha iyi, hepsi Plantera'da. Motor bu setleri önermez, kalıcı eşyalar listesinde not olarak yazar.

## 14. v4.8: `Biotonic` kapısı

- `Biotonic` 3 Mech sonrası (#17) sayılıyordu, yanlıştı. Tarifi `Anvil`'de yapılır; malzemelerin hepsi Hardmode öncesi düşer, tek kapı Deviantt'ın `Deviating Energy`'sidir (KOD: [BionomicCluster.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/Accessories/Eternity/BionomicCluster.cs), `EModeNPCLoot.cs`, `WorldUpdatingSystem.cs`). Yeni kapı: #11 Wall of Flesh.
- 18 build yükseldi, en çok Wall of Flesh'te (+3.7'ye kadar). Düşen yok, #1'ler aynı.
- Öteki birleşik Eternity aksesuarlarının tarifleri de okundu, kapıları doğru.

## 15. v5: bütün veriler ve motor denetlendi

**Neden:** Önerilen buildler inandırıcı değildi. En büyük nedenler: silahlar elle seçiliyordu, listede silahların çoğu yoktu, minyonlar ve kırbaçlar kritik vuruyor sayılıyordu.

**Motor hataları**

- Temel %4 kritik iki kez sayılıyordu.
- Kırbaç ve minyonlar kritik vurmaz. Tek hedefe delme çarpanı uygulanmaz.
- Minyon hasarı artık slot, nöbetçi slotu, kırbaç tag'i ve sürü tavanıyla hesaplanır (`army_dps`).
- Sabit %10 büyü kesintisi yerine her silahın manası hesaplanır (`mana_uptime`).
- Yakın menzilli silah dövüşün tamamında vuramaz (`REACH_UPTIME`, **TAHMİN**: 0.65 / 0.85 / 1.0).
- İki dash'in mobilitesi toplanmaz.
- `Zenith` çarpanı ölçüldü: 0.70 (Abominationn'dan önce) ve 0.77 (Mutant). Eski değerler vuruş bekleme süresinin oranıydı.
- Force ve Soul'ların içindeki Enchantment aynı sette ikinci kez takılmaz, bu kontrol tarif zincirinin tamamına bakar.

**Veri**

- 272 silah (111 vanilla ve 58 kadar Fargo silahı yeni), 48 yeni aksesuar, 4 yeni zırh. Kaynak: yerel `tModLoader.dll` ve [FargosSoulsMod `2.0`](https://github.com/Fargo-Team/FargosSoulsMod/tree/7d8653d009d03c83a36133ddb79130ef495935e7).
- Vanilla silahların isabeti oyun kodu ekransız çalıştırılarak ölçüldü: sabit ve hareketli hedef, 60/200/400 piksel, her ölçüm ayrı süreçte.
- Düzeltilen aksesuarlar: `Lithospheric Lantern`, `Force of Terra`, `Soul of Terraria`, `Force of Earth`, `Pure Heart`, `Mythril Enchantment`, `Orichalcum Enchantment`.
- Yalnız Eternity'de düşen eşyalar ve bunlardan yapılanlar Classic/Expert'ten çıkarıldı. `Accursed Ankh` ve `Box of Gizmos` Eternity'ye özel değilmiş.

**Sonuç:** 35 bossun 29'unda Eternity #1 silahı değişti. Summoner artık her aşamada birinci değil.

## 16. v6: veriler ve motor yeniden denetlendi

**Neden:** Önerilen buildler hâlâ yanlıştı. En görünür belirti: büyücüye, okçuya ve yakın dövüşe aynı zırh çıkıyordu. Öncesi `_backup_pre_v6/` klasöründedir.

**Motor hataları**

- Başlığı sınıfa göre değişen setler tek satırdı. Artık her sınıfın kendi başlığı var (`by_cls`) ve tek sınıflı build başka sınıfın zırhını giymez.
- `Ichor` mermisi ile `Golden Shower` iki kez sayılıyordu. `Ichor` ve `Betsy's Curse` bağışık bosslarda da işliyordu: The Destroyer, Lunatic Cultist ve Mutant ikisine de bağışık; Eternity'de Brain of Cthulhu ve Golem `Ichor`'a bağışık.
- Sınıf buff'ları (`Magic Power`, `Archery`, `Sharpening Station` ve benzerleri) eksikti.
- Aynı katkıyı iki kez sayan `Synergy` ekseni ve hızlı kesilen bosslarda bütün hasarları eşitleyen tavan kaldırıldı.
- Yarı menzildeki silahın cezası bossa göre girilir (`reach_uptime`, **TAHMİN**).

**Boss verisi (kaynak: 2.0 kodu)**

- Can: Skeletron, Deviantt (Masochist) ve Mutant (10M / 15M; ilk fazdan sonra canı tam dolar).
- Savunma ve DR: Eye of Cthulhu, Eater of Worlds, Brain of Cthulhu, Wall of Flesh, The Destroyer, Skeletron Prime, Golem, Duke Fishron, Empress of Light, Lunatic Cultist.
- Kaynakta bulunmayan mekanikler silindi: Champion of Spirit'in mermi yansıtması, Champion of Shadow'un hasar engelleyen küreleri, Betsy'nin 140 sn sınırı.
- Moon Lord'un beş sırası var; beşincisinde bütün sınıflar güçlü vurur.

**Eşya verisi**

- 20'ye yakın vanilla zırh, 12 aksesuar ve 18 vanilla silah eklendi. Vanilla zırh ve aksesuarlar oyunun kendi `Player` kodundan okundu.
- 57 Fargo aksesuarı düzeltildi. En büyük farklar: `Force of Terra` içinde `Tin Enchantment` kritiği artmaz, `Force of Earth` hızı saldırdıkça azalır, `Fused Lens` +%15 kritik ve hız verir ama savunma ve can götürür, `The Queen's Stinger` zırh delmesi yalnız `Honey` altındadır, `Force of Nature` DR vermez.
- Yetenek tuşuyla yapılan dash (`The Queen's Stinger`, `Supreme Deathbringer Fairy`, `Mark of the Master`) normal dash ile birlikte çalışır.
- 14 Fargo silahı düzeltildi: döngü başına mana (`Rose Tinted Visor`, `The Rockslide`, `Flesh Hand`, `Dark Tome`, `Refractor Blaster`), `Ruby Staff` nerfi ve isabet tahminleri.
- `Gaia Offense Armor`: `Gaia Armor`'un set tuşuyla açılan saldırı modu.

## 17. Doğrulanmayanlar

- `Desert Tiger Staff` ve OOA `Lightning Aura` ekransız ölçümde hiç vurmadı; değerleri **DOĞRULANMADI**. Öbür OOA nöbetçileri eklenmedi.
- Fargo aksesuarlarının `effect_dps` ve ortalama süre değerleri TAHMİN'dir. Dash bilgisi `active_dash: 0.9` ile işaretlenir.
- Modellenmeyenler: Queen Slime'ın hizmetkâr fazı, Betsy'nin 50 ordu öldürme fazı, Lifelight ve The Twins DR süresi, `Decrepit Airstrike Remote`'un kendi minyonlarını öldürmesi.
- Eklenmeyen Fargo silahları: `Scientific Railgun`, `Vortex Magnet Ritual`, `Devious Aestheticus`. İsabetleri koddan çıkarılamadı.

- Kolaylık notundaki tehlike dereceleri, silah menzil sınıfları ve kesintiler TAHMİN'dir.

- Eater of Worlds ve Brain of Cthulhu buildleri iki kötülüğün eşyalarına da erişildiğini varsayar.
- Fargo silahlarının kullanım başına isabeti TAHMİN'dir. Mutant'taki dört silahın dördü de böyledir.
- Yerde yürüyen minyonların sürü vuruş hızı ve topuzların isabeti TAHMİN'dir.
- Vanilla silahların ilerleme kapıları genel 1.4.4 bilgisinden gelir, koddan okunmadı.
- Hangi eşyaların Expert'te Mutant Mod dükkânından alınabildiği DOĞRULANMADI.
- Silah Eternity'ye göre seçilir. Öbür zorluklarda başka bir silah daha iyi olabilir.
- Modellenmeyenler: `Cross Necklace` nerfi, `Vampire Knives` can çalması, `Nebula` ve `Vortex` güçlendirme süreleri, eşyanın düşme zahmeti.

## 18. v7: motor hataları

Her düzeltmenin `test_score_builds.py` içinde kendi testi var (15-27).

| Hata | Yeni davranış | Kaynak |
| :--- | :--- | :--- |
| `Ivy Venom` can yenilemeyi durdurmuyordu | Bağışıklık yoksa pozitif can yenileme durur. `Curse of the Moon` ve `Mutant Fang` aynı kodu kullandığı için onlar da | KOD: [UpdatesPlayer.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/ModPlayers/UpdatesPlayer.cs) `DamageOverTime` |
| Rotasyonda minyon ordusu iki kez sayılıyordu | Ordu, elde tutulan her silahın yanında tam bir kez sayılır | - |
| Başlığın sınıf bonusu bütün sınıflara işliyordu | `all_cls` (gövde ve bacak) herkese, kalanı yalnız başlığın sınıfına | OYUN: 8 set başlıksız ve her başlıkla ölçüldü |
| `Celestial Shell` hızı Ranged ve Magic'e işliyordu | Yalnız yakın dövüş ve kırbaç. Bütün yakın dövüş hızı kırbaçlara da işler | OYUN: `Player.UpdateEquips`, `SummonMeleeSpeedDamageClass` |
| Negatif DR sıfırlanıyordu | Olduğu gibi işler, sitede de | KOD: [HitEffectsPlayer.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/ModPlayers/HitEffectsPlayer.cs) `ApplyDR` |
| `Reinforced Plating` `Defenseless`'i engellemiyordu | Engeller | KOD: [ReinforcedPlating.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/Accessories/Eternity/ReinforcedPlating.cs) |
| Golem'de Classic/Expert buildleri `Golden Shower` almıyordu | Alır; bağışık olduğu Eternity/Masochist'te taşınmaz | KOD: `Golem.cs` |
| İki 0.9'luk dash 1.8 sayılıyor, `Wizard` + `Crystal Assassin` bonusu siliniyordu | En iyi dash sayılır, bonus kalır. İsabet çarpanı 1.0'da 0.90'dan 1.4'te 0.82'ye doğrusal iner (**TAHMİN**) | KOD: [CrystalAssassinEnchant.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/Accessories/Enchantments/CrystalAssassinEnchant.cs) |
| Mutant `Curse of the Moon` vermiyordu | Bütün zorluklarda verir, kodda Eternity koşulu yok | KOD: [MutantBoss.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Bosses/MutantBoss/MutantBoss.cs) `OnHitPlayer` |
| En büyük darbe 2, normal darbe 1 iken kısa i-frame kullanılıyordu | Her darbe kendi i-frame süresini kullanır | - |
| Can yenilemeyi durduran debuff'lar, eşyanın can götürme cezasını da siliyordu | Yalnız pozitif yenileme durur | - |
| Champion of Life `dot_resist` bayrağı boştaydı | `Hive Staff`'ın debuff hasarı yarılanır. `Daybreak` ve `Stardust Cell Staff` işaretleri kalktı: ölçülen değerlerinde DoT yok | KOD: [LifeChampion.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Bosses/Champions/Life/LifeChampion.cs) `UpdateLifeRegen` |

Moon Lord'un beşinci turu koddakiyle zaten aynıydı ([MoonLord.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Bosses/VanillaEternity/MoonLord.cs) satır 103-107): elde summon silahı varken summon hasarı bu turda da yarılanır.

**Kalanlar**

- `Chalice of the Moon` ve `Oceanic Maul` eksikleri 20. bölümde kapandı.
- Champion of Life'ın `effect_dps` içindeki DoT'ları yarılanıp yarılanmadığı **DOĞRULANMADI**.

## 19. v7: puan formülü, donanım araması, zorluğa göre silah

**Puan:** `45 × h/(h+1) + 45 × P + 10 × bağışıklık`

- `h` = hedef süre / öldürme süresi. Hedef süre `target_ttk × (zorluğun HP'si / Eternity HP'si)`.
- `P` = hedef süre boyunca hayatta kalma olasılığı: `logistic(1.7 × ln(dayanılan hasar / gelen hasar) / √(0.7² + 1/ölene kadar vuruş))`. DPS'i içermez.
- Süre sınırı varsa toplam `logistic(1.7 × ln(sınır / öldürme süresi) / 0.25)` ile çarpılır. Sınırı aşan build en fazla 35 alır.
- **TAHMİN:** 45/45/10 dağılımı, `SKILL_SPREAD = 0.7` ve `target_ttk` değerleri.

| Eski sorun | Yeni durum |
| :--- | :--- |
| Kazanma olasılığı 700 build'in 601'inde 0.97 üstüydü | 148 build; ortanca 0.93 |
| En büyük darbe 2'ye inince puan 90'a atlıyordu | Atlama yok. "Ölümsüz" yalnız bir etiket |
| Hasar birkaç eksende tekrar sayılıyordu | Yalnız `h` içinde |
| 1 can geri veren etki dirilme sayılıyordu | Verdiği can kadar sayılır |
| Hedef süre bütün zorluklarda aynıydı | Boss canıyla orantılı |

7 eksen ve boss profili bilgi olarak kaldı. Profildeki `Mobility`, isabet süresi tahmininde hâlâ kullanılıyor. Sitede eşya puanları artık yalnız eşya çıkarılınca kaybedilen puana göre dağıtılıyor.

**Donanım araması:** Üç başlangıç (hazır set, yalnız hız araması, yalnız dayanma araması), yuvarlanmamış puan, her değişimde bütün reforge'lar. 14 örneğin 4'ünde tek başlangıçtan iyi sonuç verdi (en çok +0.9). Örnek başına 4 rastgele başlangıç hiçbirinde daha iyisini bulmadı. 700 build'in araması 11 süreçle 62 saniyeden 224 saniyeye çıktı; bu süreye zorluk başına silah seçimi dahil.

**Silah:** Her zorluk kendi silahını, minyonunu ve nöbetçisini seçer; 24 bossta en az bir sınıf zorluğa göre değişir. Eternity'ye özel silahlar yalnız Eternity/Masochist'te yarışır.

**Kalanlar**

- Yalnız birlikte işe yarayan iki eşya değişikliği kaçabilir (22. bölümde büyük ölçüde kapandı).
- Kendine özgü donanım isteyen bir silah, başlangıç donanımında ilk dörde giremezse kaçabilir. Sitedeki alternatiflerde seçilenden iyi 2 eşya kaldı, fark en çok 0.3 puan.
- 140 tablonun 131'inde birincilik, isabet tahmininin ±%25 hata payı içinde (`≈`).
- `Deer Sinew` testi Mutant'ı kapsamaz: orada dash iki Soul'dan gelir, onlar çıkınca build zaten yaşamaz.

## 20. v7: debuff altında can yenileme ve `Chalice of the Moon`

Oyun can yenilemeyi şu sırayla hesaplar: eşya ve iksir, sonra debuff'lar, en son kamp ateşi, kalp feneri ve bal (OYUN: `Player.UpdateLifeRegen`). Debuff yalnız kendinden önce eklenenleri siler.

| Durum | Kamp ateşi + fener + bal | Balın debuff telafisi | `Regeneration Potion` ve eşya |
| :--- | :-: | :-: | :-: |
| Debuff yok | 2.5 HP/s | - | 2 HP/s + eşya |
| `Oceanic Maul` kanaması | 2.5 HP/s | - | durur |
| `Ivy Venom`, `Curse of the Moon` | 2.5 HP/s | +2 HP/s | durur |
| `Mutant Fang` | 2.5 HP/s | debuff süresi kadar | debuff süresi kadar durur |

- Kanama: [OceanicMaulBuff.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Buffs/Eternity/OceanicMaulBuff.cs) `bleed` verir, `bleed` `lifeRegenTime`'ı 0'da tutar. Eternity'de eşya ve iksir yenilemesi `lifeRegenTime / 5 sn` ile çarpılır (KOD: `EModePlayer.cs`, `UpdateBadLifeRegen`), yani 0 olur.
- Öbürleri: [UpdatesPlayer.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/ModPlayers/UpdatesPlayer.cs) `DamageOverTime`.

**`Chalice of the Moon` Moon Lord'da:** **Takılıyken** (envanterde değil) her sınıf her turda 1.75x vurur; `Mark of the Master` ve `Soul of the Master` da sayılır. Elde summon silahı varken summon hasarının yarılanması sürer. KOD: [MoonLord.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Bosses/VanillaEternity/MoonLord.cs) `IsProjectileValid`, [ChaliceofTheMoon.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/Accessories/Eternity/ChaliceofTheMoon.cs) `UpdateAccessory`. Eşya Moon Lord'dan düştüğü için ilk kesişin önerilerine girmez.

**Kalanlar**

- `Chalice of the Moon` çarpanı `effect_dps`'e uygulanmıyor: içindeki mermi ve debuff payı ayrı bilinmiyor.
- Eternity/Masochist'te `lifeRegenTime` her sıfırlandığında eşya yenilemesi 5 saniyeye kadar kısılır. Motor bunu yalnız kanamada sayıyor; isabet sonrası etkisi hesaplanmıyor.
- `Palladium` yenilemesi (`lifeRegenCount`) ve doğrudan iyileştiren Enchantment'lar debuff'tan etkilenmez; motor hepsini "eşya yenilemesi" sayıp durduruyor.

## 21. v7: `Terraspark Boots` zinciri

`Terraspark Boots`'un lav ve ateş koruması motorda +0.15 bağışıklık sayılıyordu, ondan yapılan eşyalarda ise yazılmamıştı. Yükseltilmiş bot bu yüzden 1.5 puan geride başlıyordu. Üçüne de aynı değer eklendi:

- `Zephyrus Boots`: KOD [ZephyrBoots.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/Accessories/Eternity/ZephyrBoots.cs) `UpdateAccessory`
- `Aeolus Boots`: KOD [AeolusBoots.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/Accessories/Eternity/AeolusBoots.cs) `UpdateAccessory`
- `Supersonic Soul`: KOD [SupersonicSoul.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Items/Accessories/Souls/SupersonicSoul.cs)

`Zephyrus Boots`'un malzemesi `Deviating Energy`, Deviantt'tan her zorlukta düşer ([DeviBoss.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Content/Bosses/DeviBoss/DeviBoss.cs) `ModifyNPCLoot`).

**Kalanlar:** +0.15'in kendisi `TAHMİN`. Bağışıklık puanı bossun gerçekten verdiği debuff'lara bakmaz; örneğin Banished Baron ateş debuff'ı vermez.

## 22. v7: aramada ikili değişim

Bot düzeltmesinden sonra Plantera'nın 10 build'i 0.8-1.8 puan düştü: arama `Gelic Wings`'te takılıyordu. `Pure Heart`, `Gelic Wings`'ten yapıldığı için ikisi birlikte takılamaz; kanat değişmeden `Pure Heart` aday bile sayılmıyordu.

Arama artık tek değişim bulamayınca iki eşyayı birlikte dener (`_climb`, `swap_pair`):

- takılı bir eşyanın engellediği eşya + o eşyanın yerine en iyi 5 adaydan biri
- iki slotun en iyi 5'er adayı (`PAIR_WIDTH = 5`)

14 örnekte 6 build 1.3-2.4 puan kazandı; bütün adayları deneyen sürüm hiçbirinde daha iyisini bulmadı. Bu örneklerde arama 1.9 kat uzadı.

**Kalanlar:** Üç eşyanın birlikte değişmesini isteyen ya da ilk 5'e giremeyen bir çift hâlâ kaçabilir. İkili değişimde zırh ve binek denenmez.

## 23. Souls 2.0.0.15 değerleri

Kaynak: [FargosSoulsMod `dev`](https://github.com/Fargo-Team/FargosSoulsMod/tree/dev), 2.0.0.15. Modun `2.0` dalı kaldırıldığı için eski linkler değerlerin okunduğu 2.0.0.8 commit'ine sabitlendi.

- **`Warding`** Eternity ve Masochist'te Hardmode öncesi +2, Hardmode'da Moon Lord ölene kadar **+3** (eskiden +4), sonra +4 (KOD [EModeGlobalItem.cs#L98-L108](https://github.com/Fargo-Team/FargosSoulsMod/blob/dev/Content/Items/EModeGlobalItem.cs#L98-L108), [9720cebe](https://github.com/Fargo-Team/FargosSoulsMod/commit/9720cebe)). Motor, sitedeki hesaplayıcı ve 01 güncellendi.
- **Boss taban hasarı:** King Slime 35 → **37**, Cursed Coffin 33 → **35** (bütün zorluklar), Eater of Worlds 29 → **33**, Brain of Cthulhu 37 → **40**, Queen Bee 40 → **42**. Wall of Flesh HP çarpanı 1.9 → **2** (KOD `Content/Bosses/VanillaEternity/**`, `Content/Bosses/CursedCoffin/CursedCoffin.cs`).
- **Mızraklar** (`Chlorophyte Partisan`, `North Pole`, `The Rotted Fork`, `Obsidian Swordfish`): Eternity'de savuruş başına tek vuruş, ama 1.5x hasar (KOD [SpearRework.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/dev/Core/Reworks/SpearRework.cs)). Çarpan, vanilla ölçümünden tek mızrak vuruşu ayrılarak hesaplandı (`TAHMİN`).
- **`Nekomi Armor`** graze başına 60 → 90 şarj: `effect_dps` 15 → 22 (`TAHMİN`).
- **`War Horn`** (Mutant Mod 3.4.0.6): 5x → 6x, etkinlikte 3x → 3.25x.
- **Plantera** kristal yaprakları: taban can 800 → **1150**, savunma 20 → **30** (KOD [CrystalLeaf.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/dev/Content/Bosses/VanillaEternity/Plantera/CrystalLeaf.cs)). `Hungry` taban hasarı 30 → 60.

Değişti ama motor değerini etkilemedi:

- `Silver Enchantment`: blok penceresi 16 → 12 kare; 2x hasarı veren kusursuz parry penceresi 9 karede kaldı.
- `Crimson Enchantment`: can çalma bedeli 6.5 → 8 (Wizard ile 5.5 → 6.5). Yeni tavan saniyede ~3.75 can (Wizard ile ~4.6); motorun tahmini zaten altında (0.8 ve 2.4).
- `Necromantic Brew`: aynı düşmana vuruş aralığı 10 → 50 kare; kolların kendi yumruk döngüsü zaten ~50 kare.

## 24. Eşya değiştirme paneli ve Old One's Army nöbetçileri

- Sitedeki "Eşya Değiştir" paneli motoru tarayıcıda çalıştırır (`swap_panel`, `site/data/engine.js`).
- `Ballista`, `Flameburst` ve `Explosive Trap` nöbetçilerinin Rod, Cane ve Staff kademeleri eklendi. Hasar oyun dosyasından; vuruş aralığı **ÖLÇÜM** (Ballista 0.32, Flameburst 0.53-0.63, Explosive Trap 0.68 vuruş/sn). Explosive Trap'in bossa değme süresi (%35) `TAHMİN`.
- Kapılar: Rod, Eater of Worlds / Brain of Cthulhu sonrası; Cane, ilk mekanik boss sonrası; Staff, Golem sonrası ([Tavernkeep](https://terraria.wiki.gg/wiki/Tavernkeep)).

- Panelde zırh Başlık / Gövde / Bacak diye ayrı seçilir (`ARMOR_PIECES`, `ARMOR_SETS`). Üç parça bir seti tamamlarsa setin kendi satırı, tamamlamazsa parçaların toplamı kullanılır. Vanilla parçalar OYUN, Fargo parçaları KOD (`Content/Items/Armor/**`).
- Panelde her aksesuarın reforge'u ayrı seçilir (`Warding`, `Armored`, `Menacing`, `Lucky`, `Violent`). "Otomatik" kalan slotlara motor en iyisini koyar.
- Panelde bir şey değiştirince motor sıradaki en iyi 4 değişikliği önerir (`swap_advice`): silah, destek, zırh, aksesuar, binek ve reforge. Kilitli (🔒) slotlara dokunmaz, 0.2 puandan küçük kazancı göstermez. Yasaklanan (🚫) eşyayı önermez; takılıysa puan düşse de önce onu değiştirir. Çok nadir düşen silahları önermez.
- Önerilen build araması karışık zırhı da dener (`armor_mixes`, `MIX_MARGIN` 0.5) ve bütün bosslarda bu yöntem kullanılır.

**Kalanlar:** Karışık zırhta yürüme hızı sayılmaz; `Spectre Hood` ve motorda olmayan setlerin parçaları listede yok. `Lightning Aura` ekransız ölçümde vurmuyor, eklenmedi (**DOĞRULANMADI**). Old One's Army zırhlarının nöbetçilere verdiği özel güçler (örneğin Squire ile Ballista) hesaba katılmaz.

## 25. Uçuş süresi ve bot araması (yalnız Masochist, Golem ve sonrası)

Kapsam: boss 19-35, yalnız Masochist (`counts_flight`). Diğer build'ler eski hesapta.

- `Pure Heart` (+%30) ve `Chalice of the Moon` (+%100) yalnız **kanat** süresini uzatır; kanatsızken bu etkileri sayılmaz (KOD [PureHeart.cs#L59](https://github.com/Fargo-Team/FargosSoulsMod/blob/dev/Content/Items/Accessories/Eternity/PureHeart.cs#L59), [ChaliceofTheMoon.cs#L65](https://github.com/Fargo-Team/FargosSoulsMod/blob/dev/Content/Items/Accessories/Eternity/ChaliceofTheMoon.cs#L65)).
- Roketli botlar tek başına 70 kare iter; kanatla birlikte kanat süresine 42 kare ekler (OYUN `Player.Update`). `Flight Mastery Soul` ve `Soaring Insignia` uçuşu sınırsız yaptığı için süre bonusları onlarla sayılmaz.
- Önerilen build araması kanat ve tek dash dışındaki her slota bot koymayı da dener. Kanat slotunda kanat kalır.
- Sürenin hareket puanına oranı **TAHMİN**: kanadın kendi puanı süresiyle orantılı büyür. Hareket 10'da kesilir ve geç build'lerin çoğu bu sınıra dayanır.

## 26. `Shrimpy Truffle` + `Mutant Antibodies` ikilisi

- `Mutant Antibodies` binekteyken "ıslak" sayar, böylece `Shrimpy Truffle` hep tam hızda uçar ve +%15 hasar verir (KOD [MutantAntibodies.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/dev/Content/Items/Accessories/Eternity/MutantAntibodies.cs)). İkisi ancak birlikte kazandığı için tek tek deneyen arama bunu kaçırıyordu; `_with_mount` artık kanat yerine bu ikiliyle de başlar.
- Yeniden hesaplanan: Empress of Light, Lunatic Cultist ve Moon Lord (Eternity, Masochist). Sonraki bosslarda build'ler `Mark of the Master` veya `Soul of the Master` taşıdığı için sonuç değişmez.
- Kazanan yerler: Empress Eternity (bütün sınıflar, +1.1 ile +2.6), Empress Masochist (Summoner dışında, +0.6 ile +1.9), Cultist Eternity (bütün sınıflar, +1.7 ile +3.2), Cultist Masochist (yalnız Karma, +0.6). Moon Lord için bölüm 27'ye bak.
- Bineğin hareket puanı **TAHMİN**; Cultist'in sütun saldırısının binekten düşürmesi puana girmez, uyarı olarak yazılır.

## 27. Yetenek tuşuyla yapılan dash binekte de çalışır

- `The Queen's Stinger`, `Supreme Deathbringer Fairy`, `Betsy's Heart`, `Mark of the Master` ve `Soul of the Master`'ın dash'i yetenek tuşuyla yapılır ve kodda binek kontrolü yoktur (KOD [AccessoryEffectsPlayer.cs#L120](https://github.com/Fargo-Team/FargosSoulsMod/blob/dev/Core/ModPlayers/AccessoryEffectsPlayer.cs#L120)). Motor binekteyken bunu sıfırlıyordu; artık yayadaki gibi sayar (`ABILITY_DASHES`).
- Moon Lord Eternity ve Masochist yeniden hesaplandı. `Shrimpy Truffle`: Melee (iki zorluk) ve Karma (Eternity) öne geçti, Summoner'da kanat önde, kalanlarda fark 0.5'ten küçük.

Bütün bosslar bölüm 35'teki tam aramayla yeniden hesaplandı.

## 28. Melee saldırı hızı ve yoyolar

Motor saldırı hızı bonusunu bütün melee silahlara tam uyguluyordu. Vanilla silahlar oyun kodu çalıştırılarak 1x ve 1.5x hızda ölçüldü (**ÖLÇÜM**), üç grup çıktı:

- `NO_SPEED`: yoyolar, zincirli toplar, `Flairon`, `Solar Eruption`, `Golem Fist`, `Terragrim`, `Starlight`, `Sky Dragon's Fury`. Silah dışarıda kalır ve kendi aralığıyla vurur; hiçbir hız bonusu işlemez.
- `NO_MELEE_SPEED`: fırlatılanlar ve mermi atan kılıçlar (`Zenith`, `Meowmere`, `Star Wrath`, `Influx Waver`, `Daybreak`…). Melee hızı yalnız savuruşu hızlandırır, mermiyi hızlandırmaz. Modun kendi hızı (`AttackSpeed`, Eternity'de `Violent` dahil) kullanım süresini kısalttığı için işler (KOD [FargoSoulsPlayer.cs `UseSpeedMultiplier`](https://github.com/Fargo-Team/FargosSoulsMod/blob/dev/Core/ModPlayers/FargoSoulsPlayer.cs)).
- Kalanlar iki hızdan da yararlanır.

Yoyolar:

- `Yoyo Glove` ve `Yoyo Bag` eklendi (OYUN: Skeleton Merchant, Hardmode). `Berserker's Soul` ve `Soul of the Universe` de ikinci yoyoyu verir (KOD [BerserkerSoul.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/dev/Content/Items/Accessories/Souls/BerserkerSoul.cs)). Kazanç `YOYO_GAIN`'de (**ÖLÇÜM**, beş durumun ortalaması): `Terrarian` 1.10, `Kraken` 1.10, `Amarok` 1.76. İki yoyo aynı vuruş bekleme süresini paylaştığı için yakında kazanç çok azdır.
- `The Blender` artık uzak menzilli sayılır: ipi 750 piksel (KOD `BlenderYoyoProj.cs`).
- `The Dicer` ve `The Blender`'ın hız ve ikinci yoyo değerleri **TAHMİN**: `Terrarian` ile aynı sayıldı.

Boss 25-29 Masochist Melee yeniden arandı: silah değişmedi (`Terrarian`), puanlar 1.3-2.2 düştü.

Bütün build'ler bölüm 35'teki tam aramayla yeniden hesaplandı.

**Yapılacaklar:**

- [ ] Fargo melee silahları ile Ranged, Magic ve Summoner silahlarının saldırı hızına tepkisi ölçülmedi

## 29. `Miss Drakovi's Fishing Pole`

Tek eşya, sağ tıkla değişen dört mod; motorda her mod ayrı satır (`… - Melee / Ranged / Magic / Minion`). Moon Lord'dan sonra yapılır (`Luminite Bar`). KOD [MissDrakovisFishingPole.cs](https://github.com/Fargowilta/FargowiltasSouls/blob/dev/Content/Patreon/Sasha/MissDrakovisFishingPole.cs), [Wiki](https://fargosmods.wiki.gg/wiki/Miss_Drakovi%27s_Fishing_Pole).

- İsabetler **ÖLÇÜM**: mermi kodları ekransız ölçüm programına aktarıldı; duran ve hareketli hedef, beş durumun ortalaması. İmleç hep bossun üstünde varsayıldı.
- Melee ve Magic isabetleri 7 tick'lik ortak bekleme paylaşır; 1.5x hız yalnız 1.1x isabet verdiği için `NO_SPEED`.
- Reforge alamaz. Motor hiçbir silahın kendi reforge'unu saymadığından, oltanın hasarı 1.15'e bölünür ve kritiği %5 düşer (`NO_PREFIX`).
- Bölüm 35'ten beri Moon Lord sonrası bütün bosslarda (25-35) önerilir. Tarif, modun `PatreonFishingRod` ayarı açıkken vardır (varsayılan: açık).

## 30. `Force of Life` ve `Soul of Dimensions` birlikte takılmaz

İkisi de kanat sayılır ve oyun iki kanadı reddeder (KOD [LifeForce.cs `CanAccessoryBeEquippedWith`](https://github.com/Fargo-Team/FargosSoulsMod/blob/dev/Content/Items/Accessories/Forces/LifeForce.cs), [DimensionSoul.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/dev/Content/Items/Accessories/Souls/DimensionSoul.cs)). `WINGS_SET`'te `Soul of Dimensions` eksikti; Expert, Eternity ve Masochist'teki 15 Mutant build'i bu ikiliyi öneriyordu.

- `Soul of Dimensions` artık `WINGS_SET`'te.
- Düz botlar (`Hermes Boots`, `Frostspark Boots`…) `Supersonic Soul` ve onu içeren `Soul of Dimensions` ile birlikte önerilmez: Soul koşu hızını kendi belirler, hızlar toplanmaz (KOD [SupersonicSoul.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/dev/Content/Items/Accessories/Souls/SupersonicSoul.cs)).
- `MUTANT_STARTS`: iki kanat seçeneği arasında tek tek eşya değiştirerek geçilemediği için arama Mutant'ta ikisinden de başlar.
- Yalnız Mutant dört zorlukta yeniden arandı. Olta da açık (bölüm 29).
- Kaçmakta zorlananlar için beş sınıfın `Solar Flare Armor`'lu hâli Masochist sayfasında (`ease.py` `TANK_GEAR`). Zırh ve aksesuarlar elle yazıldı, silahlar sınıfın build'inden gelir, puanı motor hesaplar.
- Mutant'ın kolaylık notunda yoyolar "nişan ister" sayılır: yoyo imleci izler, bossu kendisi bulmaz. Puanlar değişmedi.

### Büyük Soul'ların eksik değerleri

Motor üç Soul'u parçalarından zayıf sayıyordu. Üçü de yalnız Mutant'ta açık, o yüzden yalnız Mutant değişti.

| Soul | Düzeltme | Kaynak |
|---|---|---|
| `Soul of Terraria` | DR 0.18 → 0.30, regen 2 → 2.5, lifesteal 2.5, hareket 4.7 ve atılma eklendi. `effect_dps` 2000 kaldı (TAHMİN) | KOD [TerrariaSoul.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/dev/Content/Items/Accessories/Souls/TerrariaSoul.cs) dokuz Force'u da çalıştırır; AmbrosiaBuff 0.08, GladiatorSpiritBuff 0.10 DR. Force saldırılarının bir kısmını kapatıp yerine Terra Bolt atar |
| `Soul of the Master` | DR 0.07 → 0.12, savunma 7, zırh delme 14, kaçınma 0.1, lifesteal 1 | KOD [MasochistSoul.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/dev/Content/Items/Accessories/Souls/MasochistSoul.cs), ReinforcedPlating.cs, Deerclawps.cs; ortalamalar TAHMİN |
| `Soul of Dimensions` | hareket 5.8 → 7.7 | KOD [DimensionSoul.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/dev/Content/Items/Accessories/Souls/DimensionSoul.cs) `Flight Mastery Soul`'un etkisini de çalıştırır (5.2) + atılma payı 2.5 (TAHMİN) |

- `Soul of Terraria` kanat değildir; `Force of Life`'ın yerine geçince kanadı `Soul of Dimensions` ya da `Flight Mastery Soul` verir.
- Şişe ve balonlar (`Cloud in a Bottle`…) `Supersonic Soul` ve `Soul of Dimensions` ile birlikte önerilmez, aynı zıplamalar içlerinde var.

Yoyo kuralı bölüm 35'ten beri bütün bosslarda geçerli.

## 31. Souls 2.0.0.16 ve eksik eşyalar

Kurulu mod dosyası (29 Aralık 2026) 2.0.0.16. Eşya listesi 2.0.0.15 ile aynı: yeni eşya yok. Eşya, buff ve set bonusu açıklamaları karşılaştırıldı; motoru etkileyebilecek tek fark parry tutarken savunmanın +20 yerine +10 olması. Açıklamada yazmayan kod farkları bakılmadı: DOĞRULANMADI (GitHub hâlâ 2.0.0.15).

Modda olup motorda olmayanlardan eklenenler (isabet sayıları TAHMİN, kaynak [FargosSoulsMod `dev`](https://github.com/Fargo-Team/FargosSoulsMod/tree/dev/Content)):

| Eşya | Nereden | Kaynak |
|---|---|---|
| `Acorn Hammer`, `Sparkthrower` | Squirrel Workshop sandığı | `SquirrelWorkshop/SquirrelWorkshopGenSystem.cs` |
| `Soulpiercer`, `Ghastlight`, `Vagrant Curse` | Underground Desert'teki Cursed Urn | `Bosses/CursedCoffin/SummoningMethod/CursedUrn.cs` |

- Hiçbiri önerilen build'i geçmedi (en iyi build'lerde silah tek tek değiştirilerek denendi, tam arama yapılmadı). `Ghastlight` bazı alternatif listelerine girdi.
- `Crescent Moon`, `Top Hat Squirrel` ve `Cracked Baseball Bat` da eklenmişti; modda kapalı oldukları için çıkarıldı (bölüm 35).
- Eklenmeyenler: `Terrorclaw` ve `Eater of Worlds Staff` (düşüşü yok), `Prime Staff` (Patreon ayarına bağlı), Mutant'tan sonra yapılan silahlar, `Wendidog Skull` (düşman sayısını ikiye katlar), balıkçılık ve madencilik eşyaları.
- Panel `Styx Armor` + `Anabasis Cell` bonusunu parça adlarıyla da tanıyor.

## 32. Büyük Soul'un parçası yanında ne zaman takılır

Motor, bir Soul'un tarifindeki eşyayı o Soul ile birlikte hiç önermiyordu. Etkiler (`AddEffect` ve bayraklar) tekrar etmez, ama düz can, hasar, kritik ve hasar azaltma oyunda toplanır ve mod bu çiftleri reddetmez.

- `STACKING_STATS`: hangi eşyanın hangi değerinin toplandığı. Yalnız bu değerler sayılır; örneğin `Soul of Dimensions` yanındaki `Colossus Soul` +10 savunma, +50 can, +0.20 DR ve can yenileme verir, iksir ve bağışıklık etkisi sayılmaz (KOD [ColossusSoul.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/dev/Content/Items/Accessories/Souls/ColossusSoul.cs), [Devilshield.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/dev/Content/Items/Accessories/Devilshield.cs)).
- Kural bölüm 35'ten beri küçük Soul'larda ve öbür birleşik eşyalarda da geçerli.
- `Devilshield` ve `Frozen Shield`'ın DR'si can yarının altındayken gelir (`Devilshield` tam canda da); motordaki 0.12 ortalaması TAHMİN.
- Force ve Enchantment'lar `Soul of Terraria` yanında hâlâ önerilmez. Tek istisna `Spider Enchantment`'ın düz +%8 kritiği.

## 33. `Styx Armor`'un can yenilemesi

Motor yalnız dolu barın büyük saldırısını (~800 DPS) sayıyordu. Oyunda set tuşu, bar dolmadan basılınca biriken her jeton için 12 can verir; bar dolunca aynı tuş can yerine büyük saldırıyı yapar, ikisi birden olmaz (KOD [StyxCrown.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/dev/Content/Items/Armor/Styx/StyxCrown.cs)).

- Bir jeton 125 bin hasarda dolar; DPS 37500'ün altındaysa bar ek olarak yavaşça dolar. 24-34 bin DPS'te bütün jetonlar ~3.0-3.4 can/sn eder.
- Yediğin her vuruş en çok 4 jeton yakar. Bu yüzden yarısı sayıldı: 1.6 can/sn, TAHMİN.
- Mutant Masochist'te Magic ve Ranged `Eridanus Armor`'dan `Styx Armor`'a geçti; fark 0.1-0.3 puan, yani ikisi pratikte eşit.

## 34. Mutant sonrası build'ler

`ease.END_GEAR` ve `ease.END_WEAPONS`: Mutant kesildikten sonra açılan eşyalarla Mutant'ı tekrar kesmek. Mutant sayfasında ve 04'te gösterilir; 35 bossun kendi build'lerine girmez (`ITEM_MIN_BOSS` 36).

- `Soul of Eternity` (KOD [EternitySoul.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/dev/Content/Items/Accessories/Souls/EternitySoul.cs)): 100 savunma, +%250 hasar, +%100 kritik ve hız, 20 minyon, 10 nöbetçi, maks. can x5 (motorda `hp_mult`). Bileşenlerin ortalamaları TAHMİN.
- `Eternal Armor` (KOD [EternalFlame.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/dev/Content/Items/Armor/Eternal/EternalFlame.cs)): ölünce 120 saniyede bir tam canla diriltir. İki minyonunun DPS'i TAHMİN.
- `Phantasmal Leash of Cthulhu` çevirirken x50 vurur (KOD `PhantasmalFlail.cs`). Bütün son silahların isabet sayısı TAHMİN, ölçülmedi.

## 35. Souls 2.0.0.17 ve bütün bosslarda tam arama

Kurulu mod dosyasının kodu (30 Aralık 2026: Souls 2.0.0.17, Mutant Mod 3.4.0.7) 2.0.0.16 ile metot metot karşılaştırıldı. GitHub hâlâ 2.0.0.15, bu yüzden değerler DLL'den okundu.

- **`Molten Fury`** Eternity'de -%25 → **-%15** hasar, **`Boomstick`** Eternity'de **-%20** hız (OYUN `EmodeItemBalance.EmodeBalancePerID`). Tablodaki öbür çarpanlar motorla aynı.
- Motoru etkilemeyenler: Moon Lord mermi görseli, `Jungle` / `Chlorophyte Enchantment` ot toplaması artık envanterde de çalışır.
- **Oyunda olmayan üç silah çıkarıldı:** `Crescent Moon`, `Top Hat Squirrel`, `Cracked Baseball Bat`. Kodları duruyor ama `IsLoadingEnabled` `false` (KOD [MoonBow.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/dev/Content/Items/Weapons/BossDrops/MoonBow.cs), DLL'de de aynı). Yeni Fargo eşyası eklerken önce buna bak.
- `STACKING_STATS` artık her birleşik eşyada geçerli (`Colossus Soul` + `Worm Scarf` gibi); `Devilshield` DR'yi buff ile değil doğrudan verdiği için `Frozen Shield` ile toplanır (KOD [Devilshield.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/dev/Content/Items/Accessories/Devilshield.cs)).
- Olta (bölüm 29) bütün Moon Lord sonrası bosslarda, "yoyo nişan ister" kuralı bütün bosslarda açıldı.

**Sonuç:** 700 build'in hepsi yeniden arandı. Eski öneriler yeni motorla puanlandığında 166'sı iyileşti (en çok 3.7 puan), 524'ü aynı kaldı, 26 boss/zorlukta birinci değişti. Champion'larda (25-32) Expert ve Eternity birincisi çoğunlukla olta oldu, Betsy'de `Influx Waver` öne geçti.

**Kalanlar:** 5 build eski önerisinden 0.1-0.7 puan geride (en çok Cursed Coffin Classic Melee): arama en çok iki eşyayı birlikte değiştirdiği için takılıyor. 5 Karma build'i de 0.4-1.4 puan düştü, çünkü en iyi silahını artık başka bir sınıf kullanıyor.
