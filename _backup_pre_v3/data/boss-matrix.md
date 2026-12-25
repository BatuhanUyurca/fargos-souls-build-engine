# Fargo's Souls Mod 2.0 (*Returnal*) — Tam Boss Zayıflık, Güçlülük ve Ağırlık Matrisi (35 Boss)

> **Kapsam:** Saf **Terraria 1.4.4+ / Fargo's Souls Mod 2.0 (*Returnal*)** (Calamity veya başka içerik modu YOK).  
> **Kaynak:** `fargosmods.wiki.gg` (2.0 *Returnal* Eternity & Masochist Mode mekanikleri ve boss drop doğrulaması).  
> **Amaç:** `@scorer` için her boss öncesi build puanlama motorunda (`score_builds.py`) kullanılacak doğrulanmış 0–10 ağırlık profilleri ve taktiksel karşılaştırma verisi.

---

## 1. Puanlama Eksenleri (0–10 Ağırlık Tanımları)

| Eksen | Açıklama | Ne Zaman Yüksek (8–10)? |
| :--- | :--- | :--- |
| **`Burst DPS`** | Tek hedef patlama hasarı ve hızlı faz geçişi | DPS yarışı, enrage/zamanlayıcı, kısa hasar penceresi (`Wall of Flesh`, `Champion of Life`, `Mutant`) |
| **`Piercing/AoE`** | Çoklu hitbox, segment, el/kol, minion/orb temizliği | Solucan bosslar (`EoW`, `Destroyer`), çoklu parça (`Trojan Squirrel`, `Skeletron Prime`, `Champion of Nature`, `Champion of Shadow`) |
| **`Homing/Uptime`** | Hızlı/kaçan bosslarda nişan almadan kesintisiz hasar | Yüksek hareketli bullet-hell bosslar (`Deviantt`, `The Twins`, `Duke Fishron`, `Empress of Light`, `Abominationn`, `Mutant`) |
| **`Mobility/Dash`** | Yatay/dikey hız, uçuş, fast-fall, dash i-frame, mikro-dodge | Agresif dash zincirleri, dar arena veya yoğun mermi desenleri (`Eye of Cthulhu`, `Duke Fishron`, `Betsy`, `Empress of Light`, `Mutant`) |
| **`Defense/DR`** | Zırh, Hasar Azaltma (DR) ve EHP değeri | Çarpışma/temas hasarı yüksek ve zırh kırmayan dövüşler (`King Slime`, `Plantera`, `Golem`). *Not: `Mutant Presence` (Mutant P2 / Masochist) ve `Oceanic Maul` (`Banished Baron`) zırh/DR verimini sert düşürür!* |
| **`Sustain/Revive`** | Can yenileme, lifesteal, cheat-death / revive mekanikleri | Uzun yıpratma savaşları, yoğun çip hasarı (`Moon Lord`, `Abominationn`, `Mutant`). *Not: `Mutant Presence` lifesteal'i kapatır; Mutant'ta Revive (`Abominable Wand` vb.) öne çıkar.* |
| **`Debuff Immunity`** | Kritik debuff bağışıklığı/temizleme (`Neurotoxin`, `Nullification Curse`, `Slimed`, `Infested`, `Oceanic Maul` vb.) | Ölümcül veya hareket/sınıf kilitleyen debuff uygulayan bosslar (`Plantera`, `Moon Lord`, `Banished Baron`, `Queen Bee`) |

> **Zorluk Çarpanı Notu (`Normal/Expert` vs `Eternity` vs `Masochist`):**
> - **Fargo's 2.0 (*Returnal*) Felsefesi:** Pasif/on-hit debuff yağmuru azaltılmış, mekanik okunabilirlik ve desen bazlı bullet-hell öne çıkarılmıştır (13 boss komple rework aldı).
> - **Defans Ölçeklemesi:** Vanilla/Terraria 1.4.4 kuralları gereği her 1 Defense, Normal'de **0.5**, Expert/Eternity'de **0.75**, Master/Masochist'te **1.0** düz hasar azaltır.
> - **Masochist Farkı:** Tüm boss saldırıları hızlanır, ek faz/mermi desenleri açılır, arena sınırları daralır ve hata payı minimuma iner (`Mobility/Dash`, `Homing/Uptime`, `Sustain/Revive` ağırlıkları +1–2 artar; `Mutant` savaşında `Mutant Presence` baştan aktiftir).

---

## 2. Hızlı Referans: 35 Boss Ağırlık Tablosu (`@scorer` İçin)

| # | Boss | Aşama | Burst | Pierce/AoE | Homing | Mobility | Def/DR | Sustain | Debuff |
| :-: | :--- | :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| 1 | `Trojan Squirrel` | Pre-HM 1 | 5 | **9** | 4 | 5 | 6 | 4 | 2 |
| 2 | `King Slime` | Pre-HM 2 | 5 | 6 | 5 | **8** | 6 | 5 | 6 |
| 3 | `Eye of Cthulhu` | Pre-HM 3 | 6 | 5 | 7 | **9** | 5 | 5 | 5 |
| 4 | `Cursed Coffin` | Pre-HM 4 | 6 | 5 | 7 | **8** | 6 | 6 | 6 |
| 5 | `Eater of Worlds` | Pre-HM 5a | 5 | **10** | 5 | 6 | 7 | 6 | 7 |
| 6 | `Brain of Cthulhu` | Pre-HM 5b | 6 | **9** | 7 | 7 | 6 | 5 | **8** |
| 7 | `Queen Bee` | Pre-HM 6 | 7 | 5 | 7 | **8** | 6 | 6 | **8** |
| 8 | `Skeletron` | Pre-HM 7 | 6 | 7 | 7 | **8** | 6 | 6 | 6 |
| 9 | `Deerclops` | Pre-HM 8 | 7 | 4 | 6 | **8** | 6 | 5 | 6 |
| 10 | `Deviantt` (2.0) | Pre-HM 9 | 7 | 4 | **9** | **10** | 5 | 7 | 7 |
| 11 | `Wall of Flesh` | Pre-HM 10 | **9** | **8** | 6 | **8** | 5 | 6 | 6 |
| 12 | `Queen Slime` | HM 1 | 6 | 7 | 7 | **8** | 6 | 6 | 6 |
| 13 | `Banished Baron` | HM 2 | 7 | 5 | **8** | **9** | 4 | 6 | **8** |
| 14 | `The Destroyer` | HM 3a | 6 | **10** | 5 | 7 | 7 | 6 | 7 |
| 15 | `Skeletron Prime` | HM 3b | 7 | **8** | 7 | **8** | 6 | 6 | 7 |
| 16 | `The Twins` | HM 3c | **8** | 5 | **9** | **9** | 6 | 7 | **8** |
| 17 | `Lifelight` | HM 4 | 7 | 5 | **9** | **9** | 6 | 7 | 7 |
| 18 | `Plantera` | HM 5 | 7 | 7 | **8** | **8** | 7 | 7 | **9** |
| 19 | `Golem` | HM 6 | 7 | **8** | 6 | 7 | 7 | 6 | 6 |
| 20 | `Betsy` | HM 7 | **8** | 5 | **8** | **9** | 6 | 6 | 7 |
| 21 | `Duke Fishron` | HM 8 | **8** | 4 | **9** | **10** | 6 | 7 | **8** |
| 22 | `Empress of Light` | HM 9 | **8** | 3 | **9** | **10** | 5 | 7 | 6 |
| 23 | `Lunatic Cultist` | HM 10 | **8** | 5 | **9** | **8** | 6 | 6 | 7 |
| 24 | `Moon Lord` | HM 11 | **8** | 5 | **9** | **9** | 7 | **8** | **10** |
| 25 | `Champion of Timber` | Post-ML 1 | 7 | 6 | **8** | 7 | 6 | 7 | 5 |
| 26 | `Champion of Terra` | Post-ML 2 | **8** | 4 | **9** | **8** | 6 | 7 | 6 |
| 27 | `Champion of Earth` | Post-ML 3 | 7 | **8** | **8** | **8** | 7 | 7 | 6 |
| 28 | `Champion of Nature` | Post-ML 4 | 7 | **9** | 7 | **8** | 6 | 7 | 7 |
| 29 | `Champion of Life` | Post-ML 5 | **10** | 5 | **8** | **9** | 6 | 7 | 6 |
| 30 | `Champion of Shadow` (`Death`) | Post-ML 6 | 7 | **9** | 7 | **9** | 6 | 7 | 7 |
| 31 | `Champion of Spirit` | Post-ML 7 | 7 | **8** | 5 | **8** | 6 | 7 | 6 |
| 32 | `Champion of Will` | Post-ML 8 | **8** | 4 | **9** | **10** | 6 | 7 | 6 |
| 33 | `Eridanus, Champion of Cosmos` | Post-ML 9 | **9** | 4 | **9** | **10** | 6 | **8** | 7 |
| 34 | `Abominationn` | Post-ML 10 | **9** | 4 | **9** | **10** | 6 | **9** | **8** |
| 35 | `Mutant` | Post-ML 11 | **10** | 3 | **10** | **10** | 3 | **9** | **9** |

---

## 3. Pre-Hardmode Bossları (11 Boss)

### 1. `Trojan Squirrel`
- **Aşama / Çağrı / Biyom:** Pre-HM 1 (İlk boss / King Slime öncesi) | `Squirrel Coat of Arms` (Odun + Sincap) | Yüzey `Forest` (herhangi bir saat). Yenilince `Deviantt` NPC'si doğar.
- **Güçlülükler / Tehditler:**
  - Çok parçalı mekanik gövde (baş + yan kollar/kanatlar); makinalı tüfek gibi sincap ve palamut salvosu atar.
  - Zıplama + temas hasarı erken oyunda düşük zırhla tehlikelidir.
- **Zayıflıklar / Karşı Oyun:**
  - **Çoklu hitbox / delici (Piercing) zafiyeti:** Kafa ve yan parçalar aynı anda hasar alır; delici yay/mızrak/büyü (`Jester's Arrow`, `Vilethorn`, ciritler) boss'u saniyeler içinde eritir.
  - **Yön kilidi:** Saldırı animasyonu sırasında yön değiştiremez; arkasına geçmek bedava hasar penceresi açar.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Saldırıların belirgin wind-up'ı vardır; faz geçişinde daha yoğun palamut/sincap dalgaları atar. Masochist: Daha hızlı zıplama ve daha sık salvo.
  - **Eternity Drop:** `Box of Gizmos` — Envanterde dururken pasif çalışır; sabit durulduğunda zayıf `Spelunker` (maden/sandık) ve `Hunter` (düşman) görüşü + erken oyun QoL (2.0 öncesi non-weapon autofire) sağlar.
- **Ağırlık Profili:** Burst `5` | Pierce/AoE `9` | Homing `4` | Mobility `5` | Def/DR `6` | Sustain `4` | Debuff `2`

### 2. `King Slime`
- **Aşama / Çağrı / Biyom:** Pre-HM 2 | `Slime Crown` | Yüzey (herhangi bir biyom).
- **Güçlülükler / Tehditler:**
  - Yere her indiğinde gökten slime mermileri yağdırır; %50 HP altında dikenli slime (spike) halkaları saçar.
  - Oyuncu tam üstünde süzülürse çok daha yüksek zıplar ve agresif ışınlanma (teleport) yapar.
  - `Slimed` debuff'ı hareketi yavaşlatır ve yanma hasarını artırır.
- **Zayıflıklar / Karşı Oyun:**
  - Uzun ve düz bir platform arenasında tek yöne kite yapmak zıplama + slime yağmurunu boşa çıkarır.
  - `Hermes Boots` + kanca (hook) ile sürekli yatay mesafe korumak ve AoE ile ekstra slime'ları temizlemek çok etkilidir.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Zıplama sonrası mermi yağmuru, %50 altı spike dalgaları ve ekstra slime çağrısı. Masochist: Daha kısa teleport bekleme süresi ve daha yoğun spike halkaları.
  - **Eternity Drop:** `Slimy Shield` — `+2 Defense`, `Slimed` bağışıklığı, artırılmış düşüş hızı (fast-fall); yere inişte imlece doğru `Slimed` ve `Oiled` uygulayan slime topları yağdırır (`Supreme Deathbringer Fairy` bileşeni).
- **Ağırlık Profili:** Burst `5` | Pierce/AoE `6` | Homing `5` | Mobility `8` | Def/DR `6` | Sustain `5` | Debuff `6`

### 3. `Eye of Cthulhu`
- **Aşama / Çağrı / Biyom:** Pre-HM 3 | `Suspicious Looking Eye` | Yüzey, Gece.
- **Güçlülükler / Tehditler:**
  - Dash sırasında arkasında debuff veren `Demon Sight` (tırpan/iz) bırakır.
  - Faz 2'de hızlı M-şekilli dash zincirleri, ani ışınlanmalar ve yoğun `Servant of Cthulhu` dalgaları.
  - `Berserked` debuff riski.
- **Zayıflıklar / Karşı Oyun:**
  - Dikey kaçış (`Cloud/Bundle of Balloons`, `Fledgling Wings` veya çift katlı uzun platform) ve dash yönünü telegraph çizgilerine göre dik kesmek.
  - `Cactus Enchantment` veya delici silahlar `Servant of Cthulhu` sürüsünü anında siler.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: `Demon Sight` izleri, M-pattern hızlı dash'ler ve sıkı kapanan faz 2 rotasyonu. Masochist: Daha az telegraph süresi, daha uzun dash zincirleri.
  - **Eternity Drop:** `Agitating Lens` — `Berserked` bağışıklığı; hızlı hareket ederken hareket yönüne takipçi tırpanlar atar; aktif tuşla 7.5 saniyelik `Berserk` (yüksek hasar, kritik, saldırı hızı; ciddi defans düşüşü) açar (`Supreme Deathbringer Fairy` bileşeni).
- **Ağırlık Profili:** Burst `6` | Pierce/AoE `5` | Homing `7` | Mobility `9` | Def/DR `5` | Sustain `5` | Debuff `5`

### 4. `Cursed Coffin`
- **Aşama / Çağrı / Biyom:** Pre-HM 4 (EoC sonrası / Evil Boss öncesi) | `Urn of Souls` | `Pyramid` içi (`Underground Desert` / Piramit odası).
- **Güçlülükler / Tehditler:**
  - **Kapalı Arena & Kaçış Engeli:** Piramit odasından çıkarsan kum duvarı örer veya ışınlanmaya çalışırsan seni zorla odaya geri çeker.
  - Dar alanda düzensiz hareket, kum büyüsü mermileri ve temas hasarı.
- **Zayıflıklar / Karşı Oyun:**
  - Piramit içini önceden platformlarla düzenlemek ve dikey/yatay kısa dash (`Shield of Cthulhu`) kullanmak.
  - Dar odada duvarlardan seken veya homing silahlar yüksek uptime sağlar.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Anti-escape kum duvarı + çekme mekaniği, yoğunlaşmış çöl/ruh mermi dalgaları. Masochist: Daha sık faz geçişi ve dar kaçış pencereleri.
  - **Eternity Drop:** `Accursed Ankh` — Envanterde/hotbar'da tutulurken can yenilemeyi artırır ve debuff sürelerini kısaltır, ancak `-10 Defense` bedeli vardır (yüksek risk/ödül sustain aracı).
- **Ağırlık Profili:** Burst `6` | Pierce/AoE `5` | Homing `7` | Mobility `8` | Def/DR `6` | Sustain `6` | Debuff `6`

### 5. `Eater of Worlds`
- **Aşama / Çağrı / Biyom:** Pre-HM 5a (Evil Boss — Corruption) | `Worm Food` / 3 `Shadow Orb` | `Corruption`.
- **Güçlülükler / Tehditler:**
  - Segmentler koordineli mermi (`Vile Spit` / `Cursed Flame`) atar ve oyuncuyu çember içine almaya çalışır.
  - Bölündüğünde ekran hızla çoklu solucanla dolar; `Rotting` debuff'ı uygular.
- **Zayıflıklar / Karşı Oyun:**
  - **Ekstrem Piercing/AoE zafiyeti:** Çoklu segment yapısı nedeniyle delici silahlar (`Jester's Arrow`, `Vilethorn`, `Ball O' Hurt`, `Spiky Ball`, `Demon Scythe`) hasarı katlar.
  - Yüksek platformlar altından dönen segmentlerin üzerinden atlamak için idealdir.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Koordineli segment atışları, agresif bölünme ve çevreleme yapay zekâsı. Masochist: Daha yüksek mermi yoğunluğu ve hızlı solucan hareketi.
  - **Eternity Drop:** `Darkened Heart` — `Rotting` bağışıklığı, `%10` hareket hızı ve daha keskin dönüş/ivme; saldırırken düşmanları kovalayan ve `Cursed Inferno` uygulayan `Mini Eater` çıkarır (`Pure Heart` bileşeni).
- **Ağırlık Profili:** Burst `5` | Pierce/AoE `10` | Homing `5` | Mobility `6` | Def/DR `7` | Sustain `6` | Debuff `7`

### 6. `Brain of Cthulhu`
- **Aşama / Çağrı / Biyom:** Pre-HM 5b (Evil Boss — Crimson) | `Bloody Spine` / 3 `Crimson Heart` | `Crimson`.
- **Güçlülükler / Tehditler:**
  - Faz 1'de `Creeper` sürüsü kavisli/hızlanan `Ichor` ve `Confused` mermileri atar.
  - Faz 2'de illüzyonlar oluşturur, ekranı karıştıran görsel desenler ve lazer yaylımları kullanır; `Bloodthirsty` ve `Confused` debuff tehdidi yüksektir.
- **Zayıflıklar / Karşı Oyun:**
  - Faz 1'de geniş AoE/piercing ile `Creeper` sürüsünü hızla temizlemek şarttır.
  - Faz 2'de ışık halkası telegraph'larını takip ederek `Confused` zamanlamasını okumak ve homing/minion veya yüksek knockback silahla gerçek beyni vurmak.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Kavisli `Ichor` akışları, Faz 2 illüzyon + lazer yaylımları ve debuff döngüsü. Masochist: Daha kısa telegraph, daha agresif illüzyon baskısı.
  - **Eternity Drop:** `Gutted Heart` — `Bloodthirsty` bağışıklığı, `%10` maksimum can artışı; etrafında dönen ve gelen mermileri aktif olarak engelleyen, temasta `Ichor` uygulayan 5 adede kadar `Creeper` üretir (`Pure Heart` bileşeni).
- **Ağırlık Profili:** Burst `6` | Pierce/AoE `9` | Homing `7` | Mobility `7` | Def/DR `6` | Sustain `5` | Debuff `8`

### 7. `Queen Bee`
- **Aşama / Çağrı / Biyom:** Pre-HM 6 | `Abeemination` / `Larva` | `Underground Jungle` (yüzeyde enrage olur).
- **Güçlülükler / Tehditler:**
  - Çok hızlı yatay dash zincirleri, `Infested` + `Poisoned` debuff'ları, geliştirilmiş arı/jelatin minyonları ve yoğun iğne yağmuru.
  - Kapalı `Underground Jungle` arenasında hareket alanı kısıtlıdır.
- **Zayıflıklar / Karşı Oyun:**
  - Geniş dikey boşluklu 3-4 katlı platform arenası + `Slimy Shield` fast-fall ile yatay dash'lerin altından/üstünden temiz kaçış.
  - `Bezoar` (zehir bağışıklığı) ve homing/hızlı silahlar yüksek uptime sağlar.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Yenilenmiş agresif dash'ler, özel arı çağrıları ve yüksek mermi baskısı. Masochist: Daha hızlı dash geçişleri ve daha yoğun iğne yaylımları.
  - **Eternity Drop:** `The Queen's Stinger` — `Infested` bağışıklığı, `+10 Armor Penetration`, zayıf arı/eşekarısı dost olur, saldırılar `Poisoned` uygular, hasar alınca `Honey` buff verir; aktif tuşla imlece doğru her yöne (i-frame'siz ama düşmana hasar debuff'ı veren) dash sağlar (`Supreme Deathbringer Fairy` bileşeni).
- **Ağırlık Profili:** Burst `7` | Pierce/AoE `5` | Homing `7` | Mobility `8` | Def/DR `6` | Sustain `6` | Debuff `8`

### 8. `Skeletron`
- **Aşama / Çağrı / Biyom:** Pre-HM 7 | `Old Man` (Gece) / `Clothier Voodoo Doll` | `Dungeon` girişi, Gece (gündüz tek atar).
- **Güçlülükler / Tehditler:**
  - Kompleks dönen kafa saldırıları, yoğun kemik desenleri, bağımsız el saldırıları ve `Lethargic` debuff'ı.
  - Eller kırılmadan kafanın defansı yüksektir.
- **Zayıflıklar / Karşı Oyun:**
  - Önce iki eli piercing/homing ile hızlıca indirmek; ardından kafanın etrafında geniş daireler çizerek kemik yaylımlarını atlatmak.
  - `Graze` pratiği ve `Shield of Cthulhu` dash i-frame'leri kafa dönüşünde hayat kurtarır.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Geliştirilmiş el koordinasyonu, kemik dalgaları ve dönüş mekanikleri. Masochist: Daha sık el saldırıları ve daha yoğun kafatası/kemik mermileri.
  - **Eternity Drop:** `Necromantic Brew` — `Lethargic` bağışıklığı; bloklardan geçip düşmanlara vuran iki `Skeletron Hand` minyonu çağırır; standart dash'leri "roll dash"e çevirerek `%30` dash hızı, dash sırasında `%15 DR` ve temas hasarı yansıtma kazandırır (`Supreme Deathbringer Fairy` bileşeni).
- **Ağırlık Profili:** Burst `6` | Pierce/AoE `7` | Homing `7` | Mobility `8` | Def/DR `6` | Sustain `6` | Debuff `6`

### 9. `Deerclops`
- **Aşama / Çağrı / Biyom:** Pre-HM 8 | `Deer Thing` / Kar Fırtınası Gece | `Snow` biyomu.
- **Güçlülükler / Tehditler:**
  - **Platform Cezası:** Eternity Mode'da platform kullanmak belirli saldırıları tetikleyip oyuncuyu ağır cezalandırır; **katı zemin (solid ground)** üzerinde dövüşmek gerekir.
  - Karanlıkta ortaya çıkan `Shadow Hand` mekaniği (meşale/ışık kaynağı yoksa saldırır); buz dalgaları ve dondurucu alan kontrolü.
- **Zayıflıklar / Karşı Oyun:**
  - Düz, iyi aydınlatılmış katı kar/toprak zemin + `Shield of Cthulhu` / hızlı yatay koşu ile buz dalgalarının üzerinden atlama.
  - Tek hedef yüksek DPS ve orta menzilli silahlarla gölge ellerinden kaçınarak sürekli baskı kurmak.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Katı zemin zorunluluğu, ışık gerektiren karanlık el mekaniği ve gelişmiş buz dalgası desenleri. Masochist: Daha hızlı saldırı temposu ve daha dar kaçış aralıkları.
  - **Eternity Drop:** `Deer Sinew` — **Kalıcı Tüketilebilir (Consumable)**; kullanıldığında karaktere `Shield of Cthulhu` benzeri yerleşik temel dash kazandırır ve aksesuar slotunu kalıcı olarak boşaltır!
- **Ağırlık Profili:** Burst `7` | Pierce/AoE `4` | Homing `6` | Mobility `8` | Def/DR `6` | Sustain `5` | Debuff `6`

### 10. `Deviantt` (2.0 *Returnal* Rework)
- **Aşama / Çağrı / Biyom:** Pre-HM 9 (Skeletron/Deerclops sonrası, WoF öncesi) | `Devious Aestheticus` / `Deviantt` NPC'ye meydan okuma | Herhangi bir biyom (açık yüzey arenası önerilir).
- **Güçlülükler / Tehditler:**
  - **Touhou-tarzı Bullet-Hell:** Yoğun mermi duvarları, takipçi kalpler, geniş süpüren dash'ler, devasa mermi halkaları ve **sahte can kalpleri** (alırsan hasar verir!).
  - Rastgeleleşen hızlı saldırı dizileri ve `Lovestruck` debuff'ı; 2.0 *Returnal* ile komple yenilenmiş, okunabilir ama son derece hızlı desenler.
- **Zayıflıklar / Karşı Oyun:**
  - **Homing / Otonom DPS + Maksimum Mobilite:** Nişan almaya odaklanmak yerine gözü karakterde tutup mikro-dodge yapmak şarttır (`Bee`/`Hellwing`/`Star Cannon`/minion hibritleri).
  - Desen ezberi + `Deer Sinew` / `Necromantic Brew` roll dash ile mermi boşluklarından süzülme.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Çok fazlı bullet-hell rotasyonu, sahte kalpler ve yoğun kalp/lazer desenleri. Masochist: Çok daha yüksek mermi hızı ve yoğunluğu, sıfır hata toleransı.
  - **Eternity Drop:** `Sparkling Adoration` — `Lovestruck` bağışıklığı, sahte kalplerin hasarını engelleme, kritiklerde can çalan/homing kalpler çıkarma ve **Graze mekaniği** (mermilere çok yakın geçerek `1.25x`'e kadar biriken hasar/kritik çarpanı; hasar alınca sıfırlanır) + `Deviating Energy` (craft malzemesi, `Supreme Deathbringer Fairy` kilidini açar!).
- **Ağırlık Profili:** Burst `7` | Pierce/AoE `4` | Homing `9` | Mobility `10` | Def/DR `5` | Sustain `7` | Debuff `7`

### 11. `Wall of Flesh`
- **Aşama / Çağrı / Biyom:** Pre-HM 10 (Pre-HM Final) | `Guide Voodoo Doll` (lava at) | `Underworld`.
- **Güçlülükler / Tehditler:**
  - **Mesafe Kısıtlaması (Tongue):** Çok uzaklaşırsan diliyle seni geri çeker; yavaş köprü koşusunu affetmez.
  - **Değişen Göz Zayıflığı & Deathray:** Gözler dönüşümlü olarak hasar alır ve değişirken ölüm ışını (`Deathray`) ateşler.
  - Faz geçişlerinde `Cursed Flames` ve `Ichor` yaylımları + yenilenen `The Hungry` ordusu.
- **Zayıflıklar / Karşı Oyun:**
  - Uzun ve pürüzsüz `Instabridge` + yüksek koşu hızı (`Terraspark`/`Lightning Boots`) + delici/yüksek burst silahlar (`Star Cannon`, `Hellwing Bow`, `Night's Edge`, `Beenades`).
  - `The Hungry`'yi delip doğrudan aktif göze/ağıza yüksek burst vurmak savaşı enrage hızına ulaşmadan bitirir.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Dönüşümlü göz hasarı + deathray, hızlanan eşikler, `Cursed Flames`/`Ichor` fazları. Masochist: Daha hızlı köprü baskısı ve yoğun lazer çapraz ateşi.
  - **Eternity Drop:** `Pungent Eyeball` — `Blackout` ve `Obstructed` bağışıklığı, Lifeform Analyzer nadir düşman spawn oranını 5x artırır; imleç düşmanın üzerinde kaldıkça düşmanın aldığı hasarı artıran aura uygular (`Lump of Flesh` bileşeni).
- **Ağırlık Profili:** Burst `9` | Pierce/AoE `8` | Homing `6` | Mobility `8` | Def/DR `5` | Sustain `6` | Debuff `6`

---

## 4. Hardmode Bossları (13 Boss)

### 12. `Queen Slime`
- **Aşama / Çağrı / Biyom:** HM 1 (İlk HM boss) | `Gelatin Crystal` | `Hallow`.
- **Güçlülükler / Tehditler:**
  - Faz 1 zıplama şok dalgaları ve yoğun slime minyonları; Faz 2 uçuş fazında ekrana yayılan kristal/slime mermileri ve `Sparkle Slimed` / `Illuminated` debuff baskısı.
- **Zayıflıklar / Karşı Oyun:**
  - Erken Hardmode kanatları + `Slimy Shield` fast-fall ile dikey kaçış; AoE/delici silahlar minyonları ve boss'u birlikte temizler.
  - Uzun çok katlı Hallow arenası mermi yoğunluğunu dağıtır.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Geliştirilmiş Faz 2 mermi desenleri, agresif slime çağrıları ve `Illuminated` etkileşimleri. Masochist: Daha sık saldırı döngüsü ve yoğun kristal yağmuru.
  - **Eternity Drop:** `Gelic Wings` — Erken HM uçuş + yerleşik çift zıplama; yere inişte sağa ve sola kristal dikenleri fırlatır; `Illuminated` bağışıklığı (`Pure Heart` bileşeni). *(Ayrıca `Crystal Assassin Armor` parçaları `Crystal Assassin Enchantment` açar.)*
- **Ağırlık Profili:** Burst `6` | Pierce/AoE `7` | Homing `7` | Mobility `8` | Def/DR `6` | Sustain `6` | Debuff `6`

### 13. `Banished Baron`
- **Aşama / Çağrı / Biyom:** HM 2 (Mech Bosslar öncesi) | `Mech Lure` (Okyanus suyuna at) | `Ocean`.
- **Güçlülükler / Tehditler:**
  - **Faz 1 (`Baron's Burden`):** Yüzeyde hareketi kısıtlar ama su altında hareketlilik + sonsuz nefes verir.
  - **Zırh & Can Kırma (`Oceanic Maul`):** Temas ve patlayıcı saldırılar defansı ve maksimum canı ciddi oranda düşürür!
  - **Nükleer Torpido & Mayınlar:** Giderek hızlanan bipli takipçi torpido (patlama yarıçapı göstergeli), şarapnel saçan mayınlar, lazer süpürmeleri ve öngörülü dash'ler.
  - **Faz 2:** Oyuncuyu sudan dışarı fırlatır ve **girdap (whirlpool) duvarlarıyla** arenayı daraltır.
- **Zayıflıklar / Karşı Oyun:**
  - Defans kırıldığı için `Defense/DR` yığmak yerine **yüksek mobilite + homing/yüksek uptime** silahlar çok daha etkilidir.
  - Torpidoların patlama göstergesini kenara çekip patlatmak, Faz 2'de girdap duvarlarına çarpmadan dairesel uçmak.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: `Baron's Burden` su altı fazı → Faz 2 girdap arenası + torpido/lazer kombinasyonları. Masochist: Daha hızlı torpido takibi, daha dar girdap duvarı ve acımasız `Oceanic Maul` cezası.
  - **Eternity Drop:** `Rusted Oxygen Tank` — Havada yüzüyormuş gibi akıcı hareket imkânı ve sıvı içinde yüksek hareket hızı + özel denizaltı/balıkçılık temalı ekipmanlar.
- **Ağırlık Profili:** Burst `7` | Pierce/AoE `5` | Homing `8` | Mobility `9` | Def/DR `4` | Sustain `6` | Debuff `8`

### 14. `The Destroyer`
- **Aşama / Çağrı / Biyom:** HM 3a (Optimal 1. Mech Boss) | `Mechanical Worm` | Gece.
- **Güçlülükler / Tehditler:**
  - Sabit/kamp arenalarını cezalandıran bölgesel lazer yaylımları, koordineli `Probe` sürüsü ve `Lightning Rod` (elektrik/şok) debuff'ı.
  - Çoklu lazer ızgaraları ve yüksek temas hasarı (özellikle kafa).
- **Zayıflıklar / Karşı Oyun:**
  - **Maksimum Piercing/AoE zafiyeti:** `Daedalus Stormbow` + `Holy Arrow` (veya `Jester's Arrow`), `Dart Rifle/Pistol` (`Crystal/Cursed Dart`), `Nimbus Rod`, `Tome of Infinite Wisdom` gibi delici/alan silahları segmentleri saniyeler içinde eritir.
  - Sürekli yatay/dikey uçuş + kancayla pozisyon değiştirerek sabit kalmamak.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Yenilenmiş segment mekanikleri, koordineli `Probe` + lazer ızgaraları ve elektrik/şok saldırıları. Masochist: Daha sıkı mermi ızgaraları ve agresif `Probe` baskısı.
  - **Eternity Drop:** `Ground Stick` (`Remote Control`) — `Lightning Rod` bağışıklığı; destek `Probe` minyonları çağırır; elektrik/ışın saldırısı yendiğinde hasarı yarıya indiren ve hareket/saldırı hızı veren "Supercharge" tetikler (`Dubious Circuitry` bileşeni).
- **Ağırlık Profili:** Burst `6` | Pierce/AoE `10` | Homing `5` | Mobility `7` | Def/DR `7` | Sustain `6` | Debuff `7`

### 15. `Skeletron Prime`
- **Aşama / Çağrı / Biyom:** HM 3b (Optimal 2. Mech Boss) | `Mechanical Skull` | Gece.
- **Güçlülükler / Tehditler:**
  - 4 mekanik kolun eşzamanlı saldırıları (`Prime Saw`/`Vice` hücumları, lazer, bomba) ve yoğun kafatası mermi halkaları.
  - Kollar kırıldığında dinamik davranış değişimi ve agresif alan tehlikeleri; `Defenseless` ve `Nano Injection` debuff'ları.
- **Zayıflıklar / Karşı Oyun:**
  - Piercing veya geniş alan silahlarıyla birden fazla kolu + kafayı aynı anda yıpratmak.
  - `Ichor` (Golden Shower / Ichor Flask) ile zırh kırmak ve dönüş saldırılarında dairesel kiting yapmak.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Eşzamanlı kol sinerjisi, kafatası halkaları ve kol sonrası faz değişimi. Masochist: Çok daha yüksek kafatası spam'ı ve tehlike yoğunluğu.
  - **Eternity Drop:** `Reinforced Plating` — `+15 Defense`, `%5 DR`, `Defenseless` ve `Nano Injection` bağışıklığı (`Dubious Circuitry` bileşeni; erken/orta HM'nin en güçlü defansif aksesuarlarından).
- **Ağırlık Profili:** Burst `7` | Pierce/AoE `8` | Homing `7` | Mobility `8` | Def/DR `6` | Sustain `6` | Debuff `7`

### 16. `The Twins`
- **Aşama / Çağrı / Biyom:** HM 3c (Optimal 3. Mech Boss — En zor Mech!) | `Mechanical Eye` | Gece.
- **Güçlülükler / Tehditler:**
  - `Retinazer` ve `Spazmatism` yatay ve dikey kaçış yollarını kapatacak şekilde **senkronize saldırılar** yapar.
  - Faz 2'de üst üste binen dash rutinleri, gelişmiş `Cursed Flame` dalgaları ve yoğun lazer çapraz ateşi; `Cursed Inferno` ve `Ichor` debuff baskısı.
- **Zayıflıklar / Karşı Oyun:**
  - **Tek hedefe odaklan (Focus Fire):** İkisini aynı anda Faz 2'ye sokmaktan kaçın; önce `Spazmatism`'i (veya tercih edilen tek gözü) hızla erit.
  - `Homing` silahlar (`Chlorophyte` öncesi `Onyx Blaster`/`Megashark` + `Crystal Bullet`, `Spirit Flame`, `Sky Fracture`, `Sanguine Staff`) + yüksek dikey uçuş/dash.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Senkronize kaçış kapatma, yoğun Faz 2 bullet-hell çapraz ateşi. Masochist: Neredeyse kesintisiz dash + lazer örtüşmesi.
  - **Eternity Drop:** `Fused Lens` — `Cursed Inferno` ve `Ichor` bağışıklığı; aktif tuşla bu debuff'ları kendine açabilirsin (`Cursed Inferno` aktifken `%15` saldırı hızı, `Ichor` aktifken `%15` kritik şansı!) (`Dubious Circuitry` bileşeni).
- **Ağırlık Profili:** Burst `8` | Pierce/AoE `5` | Homing `9` | Mobility `9` | Def/DR `6` | Sustain `7` | Debuff `8`

### 17. `Lifelight`
- **Aşama / Çağrı / Biyom:** HM 4 (Post-Mechs / Pre-Plantera) | `Fragile Pixie Lamp` | `Hallow` (Gündüz).
- **Güçlülükler / Tehditler:**
  - Yoğun ışık rünleri, bullet-hell mermi desenleri ve hasar halkaları halinde patlayan takipçi yaşam bombaları.
  - Çeşitli debuff baskısı ve keskin faz geçişleri.
- **Zayıflıklar / Karşı Oyun:**
  - `Hallowed Armor` / `Hallowed Enchantment` + `Dubious Circuitry` / `Pure Heart` ile yüksek hayatta kalma ve mikro-dodge.
  - `Chlorophyte Bullet` / homing silahlar + geniş açık Hallow arenasında rün boşluklarından süzülme.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Rün ızgaraları, takipçi patlayan bombalar ve yoğun bullet-hell. Masochist: Daha hızlı rün tetiklenmesi ve dar güvenli bölgeler.
  - **Eternity Drop:** `Life Energizer` (ev gerektirmeden her yerde spawn noktası belirleyen mobilya/QoL) + güçlü Hallow temalı silahlar/materyaller.
- **Ağırlık Profili:** Burst `7` | Pierce/AoE `5` | Homing `9` | Mobility `9` | Def/DR `6` | Sustain `7` | Debuff `7`

### 18. `Plantera`
- **Aşama / Çağrı / Biyom:** HM 5 | `Plantera's Bulb` | `Underground Jungle` (yüzeyde enrage).
- **Güçlülükler / Tehditler:**
  - **Zehir → `Neurotoxin` Progresyonu:** Zehirlenme birikerek ölümcül `Neurotoxin` debuff'ına dönüşür; debuff temizliği/bağışıklığı kritiktir!
  - Yenilenmiş dokunaç/kanca hareketi, zıplayan diken topları (`Thorn Ball`), yoğun tohum dalgaları ve dar `Underground Jungle` alan kontrolü.
- **Zayıflıklar / Karşı Oyun:**
  - Dev, temizlenmiş kare arena (`City Buster` / dinamit) + alt katta diken toplarının düşeceği derin çukur.
  - Boss etrafında büyük daireler (OSOGOF / dairesel kiting) + `Chlorophyte Shotbow` / `Megashark` (`Chlorophyte Bullet`) / `True Night's Edge` / `Ichor` defans kırma.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: `Neurotoxin` mekaniği, yenilenmiş dokunaç ve yoğun tohum/diken dalgaları. Masochist: Çok daha hızlı kanca takibi ve ekranı dolduran diken/tohum yağmuru.
  - **Eternity Drop:** `Magical Bulb` — Venom/Swarming debuff bağışıklığı, ortam ışığına göre artan can yenileme, mini-Plantera minyonu ve aktif **`Magical Cleanse`** (hotkey ile debuff'ları temizler ve geçici olarak DoT hasarını 2x yapar).
- **Ağırlık Profili:** Burst `7` | Pierce/AoE `7` | Homing `8` | Mobility `8` | Def/DR `7` | Sustain `7` | Debuff `9`

### 19. `Golem`
- **Aşama / Çağrı / Biyom:** HM 6 | `Lihzahrd Power Cell` | `Jungle Temple` (tapınak dışında enrage).
- **Güçlülükler / Tehditler:**
  - Dar tapınak odasında senkronize gövde + yumruk saldırıları, hızlı göz lazerleri, zıplama şok dalgaları ve zemini/tavanı tehlikeye atan tuzak/mermi dalgaları.
  - Yanma tabanlı debuff baskısı.
- **Zayıflıklar / Karşı Oyun:**
  - Tapınak odasındaki tüm tuzakları önceden sök ve üst kısma kesintisiz platform çek.
  - **Piercing/AoE:** İki yumruk + kafa + gövde üst üste vurulabilir (`Terra Blade`, `Scourge of the Corruptor`, `Vampire Knives`, `Piranha Gun`, `Razorpine`).
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Senkronize yumruk-lazer-zıplama örüntüleri ve oda içi bullet-hell dalgaları. Masochist: Daha hızlı lazer taraması ve yüksek temas/zıplama baskısı.
  - **Eternity Drop:** `Lihzahrd Treasure Box` — Yanma debuff'larına bağışıklık + çift aşağı basma (**fast-fall**) ile yere çarpınca geniş alana kaya ve ateş gayzeri patlatma.
- **Ağırlık Profili:** Burst `7` | Pierce/AoE `8` | Homing `6` | Mobility `7` | Def/DR `7` | Sustain `6` | Debuff `6`

### 20. `Betsy`
- **Aşama / Çağrı / Biyom:** HM 7 (Post-Golem) | `Old One's Army` Tier 3 (Wave 7) | Yüzey (düz OOA arenası).
- **Güçlülükler / Tehditler:**
  - Çok hızlı uçuş ve dash saldırıları, süpüren alev duvarları, havadan mermi yağmuru ve zemini sarsan şok dalgaları; `Betsy's Curse` (defans kırıcı) tehdidi.
  - Aynı anda `Eternia Crystal`'ı korumak gerekir.
- **Zayıflıklar / Karşı Oyun:**
  - Yüksek dikey uçuş + dash (`Master Ninja Gear` / `Shield`) ile alev duvarlarının üstünden/altından geçmek.
  - `Homing` ve yüksek tek hedef burst (`Terra Blade`, `Snowman Cannon`, `Razorblade Typhoon`, `Xeno Staff`) ile Betsy'yi kristalden uzak tutup hızla indirmek. *(Not: Betsy'nin silahı `Betsy's Wrath` sonraki bosslarda `-40 Defense` kırmak için oyunun en iyi yardımcı silahıdır!)*
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Hızlandırılmış alev duvarları, hava mermileri ve şok dalgaları (2.0'da OOA komple elden geçirildi). Masochist: Çok daha agresif dash sıklığı ve yoğun ateş yaylımları.
  - **Eternity Drop:** `Betsy's Heart` — **Invulnerable (i-frame'li) ateş topu saçan dash** yeteneği kazandırır; geç Hardmode ve Post-ML kaçış metasının temel taşıdır!
- **Ağırlık Profili:** Burst `8` | Pierce/AoE `5` | Homing `8` | Mobility `9` | Def/DR `6` | Sustain `6` | Debuff `7`

### 21. `Duke Fishron`
- **Aşama / Çağrı / Biyom:** HM 8 (Post-Plantera/Golem; opsiyonel erken de kesilebilir ama Eternity'de Post-Golem önerilir) | `Truffle Worm` (olta) | `Ocean` (okyanus dışında enrage).
- **Güçlülükler / Tehditler:**
  - Aşırı hızlı çok aşamalı dash zincirleri, takip eden/alan kapatan `Sharknado`/`Cthulhunado` ve geliştirilmiş `Sharkron` dalgaları.
  - `Wet`, `Feral Bite` ve Masochist'te **maksimum can düşüren** ağır debuff'lar.
  - Faz 3 görünmezlik + öngörülü teleport dash'leri.
- **Zayıflıklar / Karşı Oyun:**
  - **Dikey ritmik kaçış + Dash i-frame (`Betsy's Heart` / `Master Ninja Gear`):** Dash'leri dik açıyla kesmek ve kasırgaları arenanın kenarına bırakmak.
  - `Homing` silahlar (`Chlorophyte Bullet`, `Possessed Hatchet`, `Razorblade Typhoon`, `Terraprisma`/`Xeno Staff`) görünmezlik fazında bile kesintisiz hasar verir.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Hızlandırılmış dash zincirleri, gelişmiş kasırga/sharkron desenleri ve ek mermi dalgaları. Masochist: Maksimum can düşüren debuff baskısı ve acımasız Faz 3 temposu.
  - **Eternity Drop:** `Mutant Antibodies` — `Wet` ve `Feral Bite` dâhil çeşitli bağışıklıklar, **tüm hasara +%20 artış**, `Fishron Mount`'u kalıcı olarak güçlendirir (hafif can yenileme bedeliyle).
- **Ağırlık Profili:** Burst `8` | Pierce/AoE `4` | Homing `9` | Mobility `10` | Def/DR `6` | Sustain `7` | Debuff `8`

### 22. `Empress of Light`
- **Aşama / Çağrı / Biyom:** HM 9 (Post-Plantera/Golem) | `Prismatic Lacewing` | `Hallow` (Gece normal; Gündüz tek atar ama `Terraprisma` verir).
- **Güçlülükler / Tehditler:**
  - Üst üste binen `Everlasting Rainbow`, öngörülemez takipçi `Prismatic Bolt` yaylımları, yoğun `Sun Dance` lazer süpürmeleri ve sıkıştırılmış saldırı aralıkları.
  - Saf ritmik bullet-hell ve `Smite` debuff'ı.
- **Zayıflıklar / Karşı Oyun:**
  - **Maksimum Mobilite + Hassas Mikro-Dodge + Homing:** `Soaring Insignia` (veya `Betsy's Heart` + üst düzey kanatlar) ile geniş dikey/yatay kaçış; `Homing` silahlar sayesinde sadece mermilere odaklanma.
  - **Graze Cenneti:** Yoğun ve okunabilir mermi desenleri `Sparkling Adoration` graze çarpanını neredeyse sürekli `1.25x`'te tutmaya izin verir!
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Sıkıştırılmış saldırı sıklığı ve örtüşen bullet-hell ızgaraları. Masochist: Daha hızlı lazer taramaları ve yoğun mermi katmanları.
  - **Eternity Drop:** `Precision Seal` — Oyuncu hitbox'ını küçültür, `Smite` bağışıklığı verir ve bullet-hell desenlerinde ince kontrol için dash/çift zıplamayı devre dışı bırakan **"Precision Mode"** açar.
- **Ağırlık Profili:** Burst `8` | Pierce/AoE `3` | Homing `9` | Mobility `10` | Def/DR `5` | Sustain `7` | Debuff `6`

### 23. `Lunatic Cultist`
- **Aşama / Çağrı / Biyom:** HM 10 (Post-Golem) | `Dungeon` girişindeki 4 kültisti öldür | `Dungeon` girişi.
- **Güçlülükler / Tehditler:**
  - Geniş elemental büyü repertuvarı (takipçi buz/ateş, yıldırım küreleri, `Ancient Doom`), gölge klonlar ve ritüel çemberleri.
  - Işınlanma sonrası arenada kalan tehlike alanları, `Phantasm Dragon`, `Phantasmal Deathray` ve `Marked for Death` debuff'ı.
- **Zayıflıklar / Karşı Oyun:**
  - Küçük hitbox'a karşı `Homing` silahlar (ritüel sırasında **homing'in sahte klona gitmemesine** dikkat edip gerçek kültisti gözle seçmek gerekir!).
  - `Betsy's Wrath` (-40 Def) + yüksek tek hedef burst ile ritüel sayısını minimumda tutmak.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Daha sıkı mermi takibi, ışınlanma tehlike alanları ve yoğun ritüel/ölüm ışını kombinasyonları. Masochist: Çok daha kısa ritüel süresi ve agresif büyü örtüşmesi.
  - **Eternity Drop:** `Celestial Rune` — `Marked for Death` bağışıklığı; saldırılarda ekstra sınıf bazlı mermiler atar ve hasar alındığında `Ancient Vision` tetikler (`Chalice of the Moon` / geç oyun bileşeni).
- **Ağırlık Profili:** Burst `8` | Pierce/AoE `5` | Homing `9` | Mobility `8` | Def/DR `6` | Sustain `6` | Debuff `7`

### 24. `Moon Lord`
- **Aşama / Çağrı / Biyom:** HM 11 (Hardmode Final) | 4 `Celestial Pillar` / `Celestial Sigil` | Herhangi bir biyom (uzun gökyüzü arenası).
- **Güçlülükler / Tehditler:**
  - **`Nullification Curse` (Sınıf Kilidi!):** Eternity Mode'un en belirleyici mekaniği — Moon Lord aynı anda **yalnızca tek bir hasar sınıfından** (Melee, Ranged, Magic veya Summoner) tam hasar alır ve aktif zayıflık sınıfı döngüsel olarak değişir (saldırı desenleri de buna göre değişir).
  - `Curse of the Moon` debuff'ı, `Phantasmal Deathray`, 3 `True Eye of Cthulhu` çapraz ateşi ve uzun yıpratma savaşı.
- **Zayıflıklar / Karşı Oyun:**
  - **Gerçek Multiclass Rotasyonu:** Hotbar'da 4 sınıfın da (veya en az 3 sınıfın: örn. `Daybreak`/`Solar Eruption` + `Vortex Beater` + `Nebula Blaze` + `Stardust Dragon`/`Terraprisma`) Pillar silahlarını taşımak zorunludur; mono-class çok yavaş kalır.
  - `Betsy's Heart` dash'i + sonsuz uçuş (`Soaring Insignia` / `Fishron Mount` yağmurda) ile `Phantasmal Deathray` etrafında dönmek; `Betsy's Wrath` ile defans kırmak.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: `Nullification Curse` dinamik sınıf kilidi, değişen saldırı fazları ve yoğunlaşmış `True Eye` mermileri. Masochist: Daha hızlı sınıf değişimi, daha sık deathray ve ağır hasar ölçeklemesi.
  - **Eternity Drop:** `Chalice of the Moon` *(v1.7+ isim değişimi sonrası; eski adı `Galactic Globe`)* — `Nullification Curse` ve `Curse of the Moon` bağışıklığı, envanterden çoğu vanilla iksir/istasyon buff'ını sağlama, koruyucu `True Eye of Cthulhu` çağrısı, yerçekimi kontrolü ve yüksek kanat uçuş süresi artışı. *(Not: `Galactic Globe` artık kombine/ek aksesuar görevindedir.)*
- **Ağırlık Profili:** Burst `8` | Pierce/AoE `5` | Homing `9` | Mobility `9` | Def/DR `7` | Sustain `8` | Debuff `10`

---

## 5. Post-Moon Lord Bossları (11 Boss: 8 Champion + Eridanus + Abominationn + Mutant)

> **Not:** 8 Champion ve Eridanus'un tamamı `Crucible of the Cosmos` istasyonunda üretilen tek, sınırsız kullanımlı **`Sigil of Champions`** ile ilgili biyom ve saatte çağrılır (sağ tık ipucu metni verir). Her Champion kendi **Force** craft'ının kilidini açar.

### 25. `Champion of Timber`
- **Aşama / Çağrı / Biyom:** Post-ML 1 (Önerilen 1. Champion) | `Sigil of Champions` | Yüzey `Forest` (Saf Purity), **Gündüz**.
- **Güçlülükler / Tehditler:**
  - Faz 1: Dev sincap mekası; hızlı palamutlar, kartopu yaylımları, homing yıldızlara patlayan `Top Hat Squirrel`'lar ve kanca çekişi.
  - **Faz 2 (Eternity Özel — Hareket Cezası!):** `Death from Above` ekran boyu lazer yağmuru ile başlar; **panik ve aşırı hızlı hareketi cezalandırır** (saldırı hızı/yoğunluğu oyuncunun hareket hızına göre ölçeklenir!).
- **Zayıflıklar / Karşı Oyun:**
  - **Sakin Yürüyüş:** Faz 2'de koşturmak yerine düz çizgide **yavaş yürümek** kartoplarını etkisizleştirir.
  - Lazer yağmurunda katı blokların altına veya doğrudan boss hitbox'ının altına saklan; ağaç palamutları için zemine yakın kal.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Faz 2 `Death from Above` ve hareket hızına duyarlı ölçekleme. Masochist: Çok daha agresif hız cezası ve sık lazer yağmuru.
  - **Drop / Ödül:** `Force of Timber` progresyon kilidi + Post-ML materyalleri.
- **Ağırlık Profili:** Burst `7` | Pierce/AoE `6` | Homing `8` | Mobility `7` | Def/DR `6` | Sustain `7` | Debuff `5`

### 26. `Champion of Terra`
- **Aşama / Çağrı / Biyom:** Post-ML 2 | `Sigil of Champions` | `Underground` / `Cavern` katmanı.
- **Güçlülükler / Tehditler:**
  - Dev metal/taş solucan; **yalnızca KAFASI (Head) tam hasar alır**, gövde segmentleri aşırı yüksek defansa sahiptir (neredeyse çizik hasarı alır).
  - Büyük saldırılardan önce sıkıca kıvrılır; öngörülü mızrak atışları (patlayan küre bırakır), lazer süpürmeleri ve kıvrılıp hapsetme.
- **Zayıflıklar / Karşı Oyun:**
  - `City Buster` ile yer altında geniş ve temiz arena açmak şarttır.
  - Harita katmanı (map overlay) ile kafayı takip edip **tek hedef homing / yüksek burst** (`Zenith`, `Last Prism`, `Phantasm` + `Chlorophyte` / `Luminite`, `Stardust Dragon`) ile sadece kafaya odaklan; kıvrılma kapanından `Betsy's Heart` dash'iyle çık.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Gövde hasar direnci, kıvrılma + patlayan küre + lazer kombinasyonları. Masochist: Daha hızlı kıvrılma ve dar kapanma yarıçapı.
  - **Drop / Ödül:** `Force of Terra` progresyon kilidi.
- **Ağırlık Profili:** Burst `8` | Pierce/AoE `4` | Homing `9` | Mobility `8` | Def/DR `6` | Sustain `7` | Debuff `6`

### 27. `Champion of Earth`
- **Aşama / Çağrı / Biyom:** Post-ML 3 | `Sigil of Champions` | `Underworld` (Cehennem).
- **Güçlülükler / Tehditler:**
  - Alevli kafatası + **hasar almayan iki dev yumruk**, bu yumruklar **minyon olmayan oyuncu mermilerini fiziksel olarak bloklar!**
  - Hızlanan `Orichalcum` yaprakları, yumruk hücumları; Faz 2'de zemine vuruşla takip eden ateş/palladium gayzerleri ve bölünen yaprak dalgaları.
- **Zayıflıklar / Karşı Oyun:**
  - **Blok/Kalkan Aşan Silahlar:** Yumruk kalkanını aşmak için **piercing silahlar, duvar/engel delen saldırılar (`Zenith`, `Solar Eruption`, `Lunar Flare`) veya minyonlar** kullan.
  - Düz çizgide koşma (takip eden saldırılar yakalar); yumruk yere vurduğunda gayzer yüksekliğinin üstüne dikey süzül.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Hasar almayan mermi-bloklayan yumruklar, Faz 2 gayzer ve bölünen yapraklar. Masochist: Daha sık yumruk hücumları ve yoğun gayzer patlamaları.
  - **Drop / Ödül:** `Force of Earth` progresyon kilidi.
- **Ağırlık Profili:** Burst `7` | Pierce/AoE `8` | Homing `8` | Mobility `8` | Def/DR `7` | Sustain `7` | Debuff `6`

### 28. `Champion of Nature`
- **Aşama / Çağrı / Biyom:** Post-ML 4 | `Sigil of Champions` | `Underground Snow` (Yeraltı Kar).
- **Güçlülükler / Tehditler:**
  - 6 başlı elemental hidra (Chlorophyte, Frost, Shroomite, Crimson/Ichor vb.).
  - **Eternity İkili Saldırı:** Normal'de başlar tek tek saldırırken Eternity'de **çiftler halinde (eşzamanlı 2 baş)** saldırır + dönen deathray'ler atar.
  - **Arena Sınırı (Enrage):** Belirlenen aura/arena dışına çıkarsan berserk/enrage olur.
- **Zayıflıklar / Karşı Oyun:**
  - **Ekstrem Piercing/AoE zafiyeti:** 6 başın tamamı bağımsız hasar alabildiği için delici ve geniş alan silahları (`Zenith`, `Last Prism`, `Luminite Arrow` + `Phantasm`) boss'u çok hızlı eritir.
  - `City Buster` ile yeraltı buz arenası temizle, aura sınırının içinde kal.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Çift başlı eşzamanlı saldırı, dönen deathray, aura sınırı. Masochist: Daha hızlı baş geçişleri ve yoğun buz/ichor/yaprak örtüşmesi.
  - **Drop / Ödül:** `Force of Nature` progresyon kilidi.
- **Ağırlık Profili:** Burst `7` | Pierce/AoE `9` | Homing `7` | Mobility `8` | Def/DR `6` | Sustain `7` | Debuff `7`

### 29. `Champion of Life`
- **Aşama / Çağrı / Biyom:** Post-ML 5 | `Sigil of Champions` | `Hallow`, **Gündüz**.
- **Güçlülükler / Tehditler:**
  - **Kalıcı Ateş Çemberi Arenası (Eternity):** Kaçış alanını daraltan kalıcı ateş halkası.
  - **DoT Direnci:** Canı görece düşüktür ama **Damage-over-Time (DoT) etkilerinden ağır biçimde azaltılmış hasar alır** (`Celled`, `Daybroken` vb. bağışık).
  - Arı/böcek sürüleri, iğne fırtınasına patlayan kaktüs küreleri ve dönen/süpüren deathray'ler.
- **Zayıflıklar / Karşı Oyun:**
  - **Saf Doğrudan Burst DPS:** DoT yerine anlık yüksek vuruşlu silahlar (`Zenith`, `Phantasm`, `Last Prism`) boss'un düşük HP havuzunu hızla bitirir.
  - Ateş çemberinin sınırına yakın kontrollü uçuş + deathray telegraph'larına göre dash saklamak.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Kalıcı ateş çemberi, DoT direnci, yoğun arı/böcek + deathray kombinasyonları. Masochist: Daha dar güvenli alan ve hızlı lazer dönüşü.
  - **Drop / Ödül:** `Force of Life` progresyon kilidi.
- **Ağırlık Profili:** Burst `10` | Pierce/AoE `5` | Homing `8` | Mobility `9` | Def/DR `6` | Sustain `7` | Debuff `6`

### 30. `Champion of Shadow` (Güncel/2.0 Adı: `Champion of Death`)
- **Aşama / Çağrı / Biyom:** Post-ML 6 | `Sigil of Champions` | `Corruption` veya `Crimson`, **Gece**.
- **Güçlülükler / Tehditler:**
  - **Kalkan Küreleri (Shielding Orbs):** Etrafındaki tüm gölge küreleri vurulup temizlenene kadar **boss hasar almaz!**
  - Hasar almayan gölge klonları sırayla ekran boyu yüksek hızlı dash yapar; ekranı dolduran tırpan ve karanlık büyü desenleri.
- **Zayıflıklar / Karşı Oyun:**
  - **Geniş AoE / Piercing Zorunluluğu:** Yavaş tek hedef silahlar ve saf minyonlar küreleri temizlemekte zorlanır; geniş taramalı/piercing silahlar (`Zenith`, `Lunar Flare`, `Razorblade Typhoon`, `Nebula Arcanum`) küreleri anında siler.
  - Klon dash sırasını izleyip sürekli geniş kavisli/dairesel hareket etmek.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Küre kalkanı fazları, klon dash zincirleri ve yoğun tırpan bullet-hell. Masochist: Daha hızlı klon dash'leri ve küre yenilenmesi.
  - **Drop / Ödül:** `Force of Shadow` (`Force of Death`) progresyon kilidi.
- **Ağırlık Profili:** Burst `7` | Pierce/AoE `9` | Homing `7` | Mobility `9` | Def/DR `6` | Sustain `7` | Debuff `7`

### 31. `Champion of Spirit`
- **Aşama / Çağrı / Biyom:** Post-ML 7 | `Sigil of Champions` | `Underground Desert` (**doğal arka plan duvarı önünde** olmalı, yoksa despawn/bug riski).
- **Güçlülükler / Tehditler:**
  - **Hallowed Kalkan Yansıtması (Projectile Reflection!):** Kutsal kalkan aurası açtığında **çoğu oyuncu mermisini sana geri yansıtır!** Kontrolsüz yüksek hızlı homing mermiler seni kendi hasarınla öldürebilir.
  - **Yakalama & İyileşme (Grab):** Oyuncuyu yakalayıp kendini iyileştirir (hareket tuşlarını hızlıca basarak kurtulunur).
  - Yeraltı çölünde ruh alevleri ve çoklu el saldırıları.
- **Zayıflıklar / Karşı Oyun:**
  - **Minyonlar ve Kontrollü Piercing:** Elleri de hasar aldığı için piercing çok etkilidir; yansıtma fazında ateşi kes veya **yansımayan minyonlara (`Stardust Dragon`, `Terraprisma`) / melee temaslarına** güven!
  - `City Buster` ile duvarı koruyarak (sadece blokları kırarak) geniş arena aç.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Hallowed yansıtma kalkanı, can çalan grab ve yoğun ruh alevleri. Masochist: Daha sık yansıtma pencereleri ve agresif grab takibi.
  - **Drop / Ödül:** `Force of Spirit` progresyon kilidi.
- **Ağırlık Profili:** Burst `7` | Pierce/AoE `8` | Homing `5` *(yansıtma riski nedeniyle düşük!)* | Mobility `8` | Def/DR `6` | Sustain `7` | Debuff `6`

### 32. `Champion of Will`
- **Aşama / Çağrı / Biyom:** Post-ML 8 (En agresif temel Champion'lardan) | `Sigil of Champions` | `Ocean`.
- **Güçlülükler / Tehditler:**
  - Çapraz yukarıdan aralıksız ve son derece agresif çarpma/ram hücumları (`Duke Fishron` benzeri baskı).
  - Yoğun mermi ızgaraları (grid), şok dalgaları ve panik uçuşunu cezalandıran takipçi saldırılar.
- **Zayıflıklar / Karşı Oyun:**
  - **Sıkı Dairesel Döngü + Dash i-frame:** Duke Fishron'daki gibi sürekli sıkı döngüler ve `Betsy's Heart` dash'i ile ram saldırılarını boşa çıkarmak.
  - Soul Toggles'tan **Minimal Effects Preset** açarak görsel karmaşayı azaltıp mermi ızgarasında temiz koridor seçmek.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Aralıksız çapraz ram + grid bullet-hell. Masochist: Çok yüksek ram hızı ve dar ızgara koridorları.
  - **Drop / Ödül:** `Force of Will` progresyon kilidi.
- **Ağırlık Profili:** Burst `8` | Pierce/AoE `4` | Homing `9` | Mobility `10` | Def/DR `6` | Sustain `7` | Debuff `6`

### 33. `Eridanus, Champion of Cosmos`
- **Aşama / Çağrı / Biyom:** Post-ML 9 (8 Champion sonrası) | `Sigil of Champions` | `Space` (Uzay katmanı).
- **Güçlülükler / Tehditler:**
  - **4 Celestial Pillar Fazı:**
    - **Solar:** Yüksek hızlı dash ve çarpma hücumları.
    - **Vortex:** Hareket bozulması / yerçekimi ve konum sapması.
    - **Nebula:** Konum kısıtlaması ve takipçi enerji küreleri.
    - **Stardust:** **Zaman durdurma (time-stop)** mekanikleri ve yoğun yıldız/mermi dizilimleri!
  - Uzay katmanında düşük yerçekimi kontrolü ve çok yüksek hasar.
- **Zayıflıklar / Karşı Oyun:**
  - `Chalice of the Moon` / `Soaring Insignia` + üst düzey kanatlar (`Celestial Starboard`) ile uzay yerçekimini tamamen kontrol altına almak.
  - Faz değişimlerini ezberleyip `Stardust` zaman durdurma öncesi güvenli koridora geçmek; tekil **Force**'lar + sınıf **Essence**'ları + `Zenith`/`Last Prism`/`Phantasm` ile maksimum burst + homing DPS uygulamak *(Not: `Soul of Terraria` ve Class/Utility Soul'lar `Abominable Energy` gerektirdiği için henüz kapalıdır!)*.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: 4 Pillar tam faz döngüsü, zaman durdurma ve yüksek hız. Masochist: Sıkıştırılmış fazlar, daha ölümcül zaman durdurma desenleri.
  - **Drop / Ödül:** `Eridanium` — **`Eridanus Armor`** (her 10 saniyede bir farklı sınıfı güçlendiren nihai Multiclass zırhı) ve **`Force of Cosmos`** craft malzemesi!
- **Ağırlık Profili:** Burst `9` | Pierce/AoE `4` | Homing `9` | Mobility `10` | Def/DR `6` | Sustain `8` | Debuff `7`

### 34. `Abominationn`
- **Aşama / Çağrı / Biyom:** Post-ML 10 (Eridanus sonrası, Mutant öncesi zorunlu geçit) | `Abominationn`'s Curse (`Abom`'a meydan okuma) | Yüzey (geniş açık alan).
- **Güçlülükler / Tehditler:**
  - **Anti-Escape Kısıtlı Arena:** Savaş başladığında kaçılamayan dar bir arena çemberi kurar.
  - Ekran boyu tırpanlar (`Scythe`), tırpan duvarları, aşırı yoğun bullet-hell dalgaları ve `Abominable Fang` debuff'ı.
  - Yüksek can havuzu ve acımasız faz geçişleri.
- **Zayıflıklar / Karşı Oyun:**
  - `Eridanus Armor` (10 sn sınıf rotasyonu) + tekil **Force**'lar (`Force of Cosmos` dâhil) + sınıf **Essence**'ları + `Chalice of the Moon` / `Soaring Insignia` ile hem yüksek DPS hem tam uçuş kontrolü *(Not: `Soul of the Universe`, `Soul of Dimensions`, `Soul of Terraria` ve Class/Utility Soul'lar `Abominable Energy` gerektirdiği için **Post-Abominationn** kapılıdır!)*.
  - **`Precision Seal`** (küçük hitbox) + **`Graze`** (`Sparkling Adoration` 1.25x çarpan) + tırpan duvarlarında ritmik mikro-dodge.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Daraltılmış arena, yoğun tırpan duvarları ve çok fazlı bullet-hell. Masochist: Çok daha hızlı saldırı sıralaması, daha dar arena sınırı ve ek ölümcül desenler.
  - **Eternity Drop:** `Abominable Wand` + `Abominable Energy` — `Abominable Fang` bağışıklığı, `Sparkling Adoration` graze tavanını artırır ve kalp bekleme süresini yarılar, kritiklere destek veren spektral Abominationn çağırır ve **Cheat-Death (ölümcül darbede 1 HP'de hayatta kalma; tam cana ulaşınca yenilenir)** kazandırır! *(Mutant öncesi ZORUNLU meta aksesuar!)*
- **Ağırlık Profili:** Burst `9` | Pierce/AoE `4` | Homing `9` | Mobility `10` | Def/DR `6` | Sustain `9` | Debuff `8`

### 35. `Mutant`
- **Aşama / Çağrı / Biyom:** Post-ML 11 (**Fargo's Souls Mod Final Boss**) | `Abominationn's Curse` (Mutant'a fırlat) / `Mutant` NPC'ye meydan okuma | Yüzey (temiz, engelsiz dev arena).
- **Güçlülükler / Tehditler:**
  - **`Mutant Presence` (Faz 2'de; Masochist'te SAVAŞIN BAŞINDAN İTİBAREN!):**
    - Oyuncunun **Defense, DR ve Life Regen** değerlerini sert biçimde düşürür.
    - **Lifesteal'i tamamen engeller.**
    - **Dodge şansını (`Black Belt`, `Brain of Confusion`, `Hallowed` dodge vb.) tamamen kapatır!**
    - **Neredeyse tüm Soul ve Enchantment toggle efektlerini devre dışı bırakır!** (Saf temel statlar, silah DPS'i, kanat/dash ve `Abominable Wand` gibi çekirdek mekanikler kalır!)
  - Oyundaki hemen her büyük boss'un saldırılarının süper-hızlı kombinasyonları, `Phantasmal Deathray` dizileri, `Eternal Energy` ölümcül saldırıları, daraltılmış arena ve `Mutant Fang` debuff'ı.
- **Zayıflıklar / Karşı Oyun:**
  - **Defans/Dodge Tuzağından Kaçın:** `Mutant Presence` zırhı, DR'yi, dodge'ı ve lifesteal'i kestiği için **saf `Burst DPS` + `Homing/Uptime` + `Mobility/Dash` + `Revive` (`Abominable Wand`) + `Graze` (`Sparkling Adoration` + `Styx Armor`)** tek geçerli meta yoldur!
  - `Precision Seal` ile küçültülmüş hitbox + `Betsy's Heart` / `Soul of Dimensions` üst düzey hareket kontrolü + `Styx Armor` (veya `Eridanus Armor` tam rotasyon) ile maksimum hasar çıkışı.
  - Desen ezberi: Her saldırı sabit ve deterministik bir sırayla gelir; `Graze` ile hasar çarpanını tepeye taşıyıp fazları hızla geçmek en güvenli yoldur.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Faz 1'de Soul/Enchantment efektleri çalışır, Faz 2'de `Mutant Presence` devreye girer; deterministik ama çok hızlı boss-rush bullet-hell.
  - **Masochist:** `Mutant Presence` **en baştan aktiftir**, saldırı sıralaması çok daha hızlıdır, arena sınırı daha dardır ve ek ölümcül faz/desenler eklenir!
  - **Eternity Drop:** `Mutant Eye` + `Eternal Energy` — `Mutant Fang` bağışıklığı, `Sparkling Love` ve `Abominable Wand`'ı büyük ölçüde güçlendirir, ekrandaki mermileri silen aktif **Smart Bomb** yeteneği verir; `Soul of Eternity` ve `The Penetrator` / `Sparkling Love` gibi nihai silahların kilidini açar!
- **Ağırlık Profili:** Burst `10` | Pierce/AoE `3` | Homing `10` | Mobility `10` | Def/DR `3` *(Mutant Presence nedeniyle!)* | Sustain `9` *(Revive/Cheat-Death ağırlıklı, Lifesteal değil!)* | Debuff `9`

---

## 6. `@scorer` İçin Kritik Matematiksel Notlar

1. **Zırh/DR vs `Mutant Presence` & `Oceanic Maul`:**
   - Normal/Expert/Eternity/Masochist genel formüllerinde `Defense/DR` ağırlığı yukarıdaki tablodan alınmalıdır.
   - Ancak `Mutant` (Eternity P2 ve Masochist tamamı) için `Mutant Presence` **dodge = 0, lifesteal = 0, soul/enchantment pasifleri = kapalı, defense/DR ciddi kesintili** olarak modellenmelidir; bu yüzden `Defense/DR = 3` ve `Sustain/Revive` puanı yalnızca **cheat-death/revive (`Abominable Wand`)** üzerinden gelmelidir.
2. **Sınıf Kilidi (`Moon Lord`) ve Yansıtma (`Champion of Spirit`):**
   - `Moon Lord` için tek sınıflı build'lere ağır ceza uygulanmalı; 3–4 sınıflı Multiclass rotasyonuna bonus verilmelidir.
   - `Champion of Spirit` için kontrolsüz homing mermilere yansıtma riski uygulanmalı; minyon/piercing hibritleri ödüllendirilmelidir.
3. **Progression Gate Kuralları (Asla İhlal Edilmeyecek):**
   - `Deer Sinew` sadece **Deerclops sonrası** (Deviantt, WoF ve sonrası) kullanılabilir.
   - `Supreme Deathbringer Fairy` ve `Sparkling Adoration` sadece **Deviantt sonrası** (WoF ve sonrası) kullanılabilir.
   - `Pure Heart` **Early HM (Queen Slime + Evil Bosslar sonrası)** kullanılabilir.
   - `Dubious Circuitry` sadece **3 Mech Boss'un tamamı sonrası** (Lifelight/Plantera ve sonrası) kullanılabilir.
   - `Betsy's Heart` sadece **Betsy sonrası** (Duke Fishron, EoL, Cultist, Moon Lord ve Post-ML) kullanılabilir.
   - `Chalice of the Moon` ve 8 temel **Force** (`Crucible of the Cosmos`) sadece **Post-Moon Lord** aşamasında kullanılabilir.
   - `Eridanus Armor` ve `Force of Cosmos` sadece **Eridanus sonrası** (Abominationn ve Mutant) kullanılabilir.
   - `Abominable Wand`, `Soul of Terraria`, `Soul of the Universe`, `Soul of Dimensions`, `Soul of the Master` ve tüm Class/Utility Soul'lar (`Abominable Energy` kapısı) **yalnızca Post-Abominationn (Pre-Mutant)** aşamasında kullanılabilir!
