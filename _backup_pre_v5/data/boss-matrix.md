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
| **`Defense/DR`** | Zırh, Hasar Azaltma (DR) ve EHP değeri | Çarpışma/temas hasarı yüksek ve zırh kırmayan dövüşler (`King Slime`, `Plantera`, `Golem`). *Not: `Mutant Fang` (Mutant), `Oceanic Maul` (Duke Fishron) ve `Defenseless` (Baron, Prime, Golem) savunmayı düşürür.* |
| **`Sustain/Revive`** | Can yenileme, lifesteal, cheat-death / revive mekanikleri | Uzun yıpratma savaşları, yoğun çip hasarı (`Moon Lord`, `Abominationn`, `Mutant`). *Not: `Mutant Presence` lifesteal'i kapatır; Mutant'ta Revive (`Anabasis Cell` vb.) öne çıkar.* |
| **`Debuff Immunity`** | Kritik debuff bağışıklığı/temizleme (`Ivy Venom`, `Curse of the Moon`, `Defenseless`, `Infested`, `Oceanic Maul` vb.) | Ölümcül veya hareket/sınıf kilitleyen debuff uygulayan bosslar (`Plantera`, `Moon Lord`, `Banished Baron`, `Queen Bee`) |

> **Zorluk Çarpanı Notu (`Normal/Expert` vs `Eternity` vs `Masochist`):**
> - **Fargo's 2.0 (*Returnal*) Felsefesi:** Pasif/on-hit debuff yağmuru azaltılmış, mekanik okunabilirlik ve desen bazlı bullet-hell öne çıkarılmıştır (13 boss komple rework aldı).
> - **Defans Ölçeklemesi:** Vanilla/Terraria 1.4.4 kuralları gereği her 1 Defense, Normal'de **0.5**, Expert/Eternity'de **0.75**, Master/Masochist'te **1.0** düz hasar azaltır.
> - **Masochist Farkı:** Tüm boss saldırıları hızlanır, ek faz/mermi desenleri açılır, arena sınırları daralır ve hata payı minimuma iner (`Mobility/Dash`, `Homing/Uptime`, `Sustain/Revive` ağırlıkları +1–2 artar; `Mutant` savaşında `Mutant Presence` baştan aktiftir).

---

## 2. Hızlı Referans: 35 Boss Ağırlık Tablosu (`@scorer` İçin)

<!-- MOTOR:weights -->
| # | Boss | Aşama | Burst | Pierce/AoE | Homing | Mobility | Def/DR | Sustain | Debuff |
| :-: | :--- | :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| 1 | Trojan Squirrel | Pre-HM | 6 | 9 | 4 | 6 | 6 | 5 | 2 |
| 2 | King Slime | Pre-HM | 6 | 5 | 5 | 7 | 6 | 5 | 3 |
| 3 | Eye of Cthulhu | Pre-HM | 7 | 5 | 6 | 8 | 6 | 6 | 4 |
| 4 | Cursed Coffin | Pre-HM | 7 | 5 | 7 | 7 | 7 | 7 | 4 |
| 5 | Eater of Worlds | Pre-HM | 5 | 10 | 4 | 6 | 7 | 7 | 6 |
| 6 | Brain of Cthulhu | Pre-HM | 6 | 8 | 7 | 7 | 6 | 6 | 6 |
| 7 | Queen Bee | Pre-HM | 7 | 4 | 7 | 8 | 6 | 7 | 8 |
| 8 | Skeletron | Pre-HM | 7 | 6 | 8 | 8 | 7 | 7 | 5 |
| 9 | Deerclops | Pre-HM | 8 | 4 | 7 | 7 | 7 | 7 | 6 |
| 10 | Deviantt (2.0) | Pre-HM | 7 | 5 | 8 | 9 | 7 | 8 | 6 |
| 11 | Wall of Flesh | Pre-HM | 8 | 8 | 6 | 8 | 7 | 7 | 6 |
| 12 | Queen Slime | HM | 7 | 6 | 7 | 8 | 7 | 7 | 6 |
| 13 | Banished Baron | HM | 7 | 4 | 8 | 9 | 5 | 7 | 7 |
| 14 | The Destroyer | HM | 6 | 10 | 5 | 7 | 8 | 7 | 6 |
| 15 | Skeletron Prime | HM | 8 | 6 | 7 | 8 | 8 | 7 | 7 |
| 16 | The Twins | HM | 8 | 5 | 8 | 9 | 7 | 7 | 7 |
| 17 | Lifelight | HM | 7 | 5 | 8 | 9 | 7 | 8 | 6 |
| 18 | Plantera | HM | 7 | 6 | 7 | 8 | 7 | 8 | 9 |
| 19 | Golem | HM | 8 | 8 | 6 | 7 | 8 | 8 | 7 |
| 20 | Betsy | HM | 8 | 6 | 8 | 9 | 7 | 7 | 7 |
| 21 | Duke Fishron | HM | 8 | 4 | 9 | 10 | 6 | 7 | 8 |
| 22 | Empress of Light | HM | 8 | 4 | 9 | 10 | 6 | 7 | 6 |
| 23 | Lunatic Cultist | HM | 8 | 5 | 9 | 9 | 7 | 7 | 6 |
| 24 | Moon Lord | HM | 9 | 6 | 8 | 9 | 8 | 8 | 7 |
| 25 | Champion of Timber | Post-ML | 8 | 7 | 8 | 9 | 8 | 8 | 7 |
| 26 | Champion of Terra | Post-ML | 8 | 9 | 8 | 9 | 8 | 8 | 7 |
| 27 | Champion of Earth | Post-ML | 8 | 8 | 8 | 9 | 8 | 8 | 7 |
| 28 | Champion of Nature | Post-ML | 8 | 9 | 8 | 9 | 8 | 8 | 8 |
| 29 | Champion of Life | Post-ML | 9 | 5 | 8 | 9 | 8 | 9 | 7 |
| 30 | Champion of Death | Post-ML | 8 | 8 | 9 | 9 | 8 | 8 | 8 |
| 31 | Champion of Spirit | Post-ML | 8 | 7 | 8 | 9 | 8 | 8 | 8 |
| 32 | Champion of Will | Post-ML | 8 | 6 | 9 | 10 | 8 | 9 | 7 |
| 33 | Eridanus, Champion of Cosmos | Post-ML | 9 | 6 | 9 | 10 | 8 | 9 | 8 |
| 34 | Abominationn | Post-ML | 9 | 6 | 9 | 10 | 8 | 9 | 9 |
| 35 | Mutant | Post-ML | 10 | 6 | 10 | 10 | 7 | 9 | 10 |
<!-- /MOTOR -->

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
  - **Eternity Drop:** `Box of Gizmos`: Envanterde çalışan pasif eşyalardan 12 tanesini tek slotta saklar.

### 2. `King Slime`
- **Aşama / Çağrı / Biyom:** Pre-HM 2 | `Slime Crown` | Yüzey (herhangi bir biyom).
- **Güçlülükler / Tehditler:**
  - Yere her indiğinde gökten slime mermileri yağdırır; %50 HP altında dikenli slime (spike) halkaları saçar.
  - Oyuncu tam üstünde süzülürse çok daha yüksek zıplar ve agresif ışınlanma (teleport) yapar.
  - `Slimed` debuff'ı hareketi yavaşlatır ve yanma hasarını artırır.
- **Zayıflıklar / Karşı Oyun:**
  - Yakınında kalıp az hareket etmek zıplamalarını kısa tutar; uzağa kaçmak onu daha uzun zıplatır (mod içi ipucu).
  - AoE ile ekstra slime'ları temizlemek çok etkilidir.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Zıplama sonrası mermi yağmuru, %50 altı spike dalgaları ve ekstra slime çağrısı. Masochist: Daha kısa teleport bekleme süresi ve daha yoğun spike halkaları.
  - **Eternity Drop:** `Slimy Shield`: +2 Defense, `Slimed` bağışıklığı, artırılmış düşüş hızı (fast-fall) ve inişte slime topları (`Supreme Deathbringer Fairy` bileşeni).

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
  - **Eternity Drop:** `Agitating Lens`: `Berserked` bağışıklığı. Aktif: 5 sn +%35 saldırı hızı ve +%20 hareket, karşılığında -20 Def ve -%20 DR (`Supreme Deathbringer Fairy` bileşeni).

### 4. `Cursed Coffin`
- **Aşama / Çağrı / Biyom:** Pre-HM 4 (EoC sonrası / Evil Boss öncesi) | `Cursed Urn` | `Pyramid` içi (`Underground Desert` / Piramit odası).
- **Güçlülükler / Tehditler:**
  - **Kapalı Arena & Kaçış Engeli:** Piramit odasından çıkarsan kum duvarı örer veya ışınlanmaya çalışırsan seni zorla odaya geri çeker.
  - Dar alanda düzensiz hareket, kum büyüsü mermileri; gövdesi yalnızca yere çakılırken hasar verir.
- **Zayıflıklar / Karşı Oyun:**
  - Piramit içini önceden platformlarla düzenlemek ve dikey/yatay kısa dash (`Shield of Cthulhu`) kullanmak.
  - Dar odada duvarlardan seken veya homing silahlar yüksek uptime sağlar.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Anti-escape kum duvarı + çekme mekaniği, yoğunlaşmış çöl/ruh mermi dalgaları. Masochist: Daha sık faz geçişi ve dar kaçış pencereleri.
  - **Eternity Drop:** `Accursed Ankh`: Elde tutulurken can yenilemeyi artırır, debuff sürelerini kısaltır; -10 Defense.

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
  - **Eternity Drop:** `Rotting Heart`: `Rotting` bağışıklığı, daha hızlı hareket ve dönüş, saldırırken `Rotting` uygulayan küçük eater'lar (`Pure Heart` bileşeni).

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
  - **Eternity Drop:** `Gutted Heart`: `Bloodthirsty` bağışıklığı, +%10 maks. can, 60 sn'de bir mermiyi yutan creeper kalkanı (`Pure Heart` bileşeni).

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
  - **Eternity Drop:** `The Queen's Stinger`: `Infested` bağışıklığı, `Honey` altındayken +7 zırh delme, 6 sn bekleme süreli özel dash (`Supreme Deathbringer Fairy` bileşeni).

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
  - **Eternity Drop:** `Necromantic Brew`: `Bone Fracture` bağışıklığı, +3 Defense, Skeletron kolu minyonları. 2.0'da dash VERMEZ (`Supreme Deathbringer Fairy` bileşeni).

### 9. `Deerclops`
- **Aşama / Çağrı / Biyom:** Pre-HM 8 | `Deer Thing` / Kar Fırtınası Gece | `Snow` biyomu.
- **Güçlülükler / Tehditler:**
  - **`Low Ground`:** Eternity'de Deerclops'un 1000 piksel yakınında platformda duramazsın, kanca ve uçan binek çalışmaz; **katı zemin (solid ground)** üzerinde dövüşmek gerekir.
  - Karanlıkta ortaya çıkan `Shadow Hand` mekaniği (meşale/ışık kaynağı yoksa saldırır); buz dalgaları ve dondurucu alan kontrolü.
- **Zayıflıklar / Karşı Oyun:**
  - Düz, iyi aydınlatılmış katı kar/toprak zemin + `Shield of Cthulhu` / hızlı yatay koşu ile buz dalgalarının üzerinden atlama.
  - Uzaktan vurmak: buz dikenleri ve gölge eller gövdesinin önünden çıkar, melee üst üste darbe yer.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Katı zemin zorunluluğu, ışık gerektiren karanlık el mekaniği ve gelişmiş buz dalgası desenleri. Masochist: Daha hızlı saldırı temposu ve daha dar kaçış aralıkları.
  - **Eternity Drop:** `Deer Sinew`: **Kalıcı tüketilir:** dash aksesuarı olmadan dash. Bedeli var: hasarın 0.95 katına iner, hasar alınca yavaşlarsın. Başka dash takınca hepsi kapanır.

### 10. `Deviantt` (2.0 *Returnal* Rework)
- **Aşama / Çağrı / Biyom:** Pre-HM 9 (Skeletron/Deerclops sonrası, WoF öncesi) | `Devious Aestheticus` / `Deviantt` NPC'ye meydan okuma | Herhangi bir biyom (açık yüzey arenası önerilir).
- **Güçlülükler / Tehditler:**
  - **Touhou-tarzı Bullet-Hell:** Yoğun mermi duvarları, takipçi kalpler, geniş süpüren dash'ler, devasa mermi halkaları ve **sahte can kalpleri** (alırsan hasar verir!).
  - Rastgeleleşen hızlı saldırı dizileri ve `Lovestruck` debuff'ı; 2.0 *Returnal* ile komple yenilenmiş, okunabilir ama son derece hızlı desenler.
- **Zayıflıklar / Karşı Oyun:**
  - **Homing / Otonom DPS + Maksimum Mobilite:** Nişan almaya odaklanmak yerine gözü karakterde tutup mikro-dodge yapmak şarttır (`Bee`/`Hellwing`/`Star Cannon`/minion hibritleri).
  - Desen ezberi + `Deer Sinew` ile mermi boşluklarından süzülme.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Çok fazlı bullet-hell rotasyonu, sahte kalpler ve yoğun kalp/lazer desenleri. Masochist: Çok daha yüksek mermi hızı ve yoğunluğu, sıfır hata toleransı.
  - **Eternity Drop:** `Sparkling Adoration`: Sahte kalpleri engeller ve **Graze** açar: mermi sıyırdıkça hasar artar (en çok `1.25x`), vurulunca sıfırlanır. `Deviating Energy` de düşer.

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
  - **Eternity Drop:** `Pungent Eyeball`: `Blackout`/`Obstructed` bağışıklığı, daha çok nadir düşman ve imleç altındaki düşmanın savunmasını yarıya kadar indiren aura (`Pure Heart` bileşeni).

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
  - **Eternity Drop:** `Gelic Wings`: Erken HM kanat + çift zıplama; uçarken kristal diken bırakır (`Pure Heart` bileşeni).

### 13. `Banished Baron`
- **Aşama / Çağrı / Biyom:** HM 2 (Mech Bosslar öncesi) | `Mechanical Lure` (Okyanus suyuna at) | `Ocean`.
- **Güçlülükler / Tehditler:**
  - **Faz 1 (`Baron's Burden`):** Yüzeyde hareketi kısıtlar ama su altında hareketlilik + sonsuz nefes verir.
  - **Savunma silme (`Defenseless`):** her isabet, hasarın üçte biri kadar savunma siler (en çok 2/3'ü). `Dubious Circuitry` bağışıklık verir, ama o Mech sonrasıdır.
  - **Nükleer Torpido & Mayınlar:** Giderek hızlanan bipli takipçi torpido (patlama yarıçapı göstergeli), şarapnel saçan mayınlar, lazer süpürmeleri ve öngörülü dash'ler.
  - **Faz 2:** Oyuncuyu sudan dışarı fırlatır ve **girdap (whirlpool) duvarlarıyla** arenayı daraltır.
- **Zayıflıklar / Karşı Oyun:**
  - Defans kırıldığı için `Defense/DR` yığmak yerine **yüksek mobilite + homing/yüksek uptime** silahlar çok daha etkilidir.
  - Torpidoların patlama göstergesini kenara çekip patlatmak, Faz 2'de girdap duvarlarına çarpmadan dairesel uçmak.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: `Baron's Burden` su altı fazı → Faz 2 girdap arenası + torpido/lazer kombinasyonları. Masochist: Daha hızlı torpido takibi, daha dar girdap duvarı ve daha ağır isabet cezası.
  - **Eternity Drop:** `Rusted Oxygen Tank`: **Aksesuar değil:** envanterde dururken çalışır, slot harcamaz. Sıvı dışında yüzer gibi hareket, sıvı içinde yüksek hız.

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
  - **Eternity Drop:** `Remote Control`: `Electrified`/`Lightning Rod` bağışıklığı. Aktif: 12 sn'de bir yıldırım; kendine çarparsa 20 sn `Supercharged` (`Dubious Circuitry` bileşeni).

### 15. `Skeletron Prime`
- **Aşama / Çağrı / Biyom:** HM 3b (Optimal 2. Mech Boss) | `Mechanical Skull` | Gece.
- **Güçlülükler / Tehditler:**
  - 4 mekanik kolun eşzamanlı saldırıları (`Prime Saw`/`Vice` hücumları, lazer, bomba) ve yoğun kafatası mermi halkaları.
  - Kollar kırıldığında dinamik davranış değişimi ve agresif alan tehlikeleri; `Defenseless` ve `Nano Injection` debuff'ları.
- **Zayıflıklar / Karşı Oyun:**
  - Kolları boş verip kafaya vurmak (mod içi ipucu).
  - `Ichor` (Golden Shower / Ichor Flask) ile zırh kırmak ve dönüş saldırılarında dairesel kiting yapmak.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Eşzamanlı kol sinerjisi, kafatası halkaları ve kol sonrası faz değişimi. Masochist: Çok daha yüksek kafatası spam'ı ve tehlike yoğunluğu.
  - **Eternity Drop:** `Reinforced Plating`: +4 Defense, %4 DR (savunma düşüren debuff altında 12 Def / %8), knockback ve `Defenseless` bağışıklığı (`Dubious Circuitry` bileşeni).

### 16. `The Twins`
- **Aşama / Çağrı / Biyom:** HM 3c (Optimal 3. Mech Boss — En zor Mech!) | `Mechanical Eye` | Gece.
- **Güçlülükler / Tehditler:**
  - `Retinazer` ve `Spazmatism` yatay ve dikey kaçış yollarını kapatacak şekilde **senkronize saldırılar** yapar.
  - Faz 2'de üst üste binen dash rutinleri, gelişmiş `Cursed Flame` dalgaları ve yoğun lazer çapraz ateşi; `Cursed Inferno` ve `Ichor` debuff baskısı.
- **Zayıflıklar / Karşı Oyun:**
  - **Canları ortaktır** (`Twins.cs`, `realLife`): birini önce öldürmeye çalışma, o an hangisine rahat vuruyorsan ona vur.
  - `Homing` silahlar (`Chlorophyte` öncesi `Onyx Blaster`/`Megashark` + `Crystal Bullet`, `Spirit Flame`, `Sky Fracture`, `Sanguine Staff`) + yüksek dikey uçuş/dash.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Senkronize kaçış kapatma, yoğun Faz 2 bullet-hell çapraz ateşi. Masochist: Neredeyse kesintisiz dash + lazer örtüşmesi.
  - **Eternity Drop:** `Fused Lens`: `Cursed Inferno`/`Ichor` bağışıklığı; bu tür debuff altındayken +%15 kritik ya da +%15 saldırı hızı (`Dubious Circuitry` bileşeni).

### 17. `Lifelight`
- **Aşama / Çağrı / Biyom:** HM 4 (Post-Mechs / Pre-Plantera) | `Crystalline Effigy` | `Hallow` (Gündüz).
- **Güçlülükler / Tehditler:**
  - Yoğun ışık rünleri, bullet-hell mermi desenleri ve hasar halkaları halinde patlayan takipçi yaşam bombaları.
  - Çeşitli debuff baskısı ve keskin faz geçişleri.
- **Zayıflıklar / Karşı Oyun:**
  - `Hallowed Armor` / `Hallowed Enchantment` + `Dubious Circuitry` / `Pure Heart` ile yüksek hayatta kalma ve mikro-dodge.
  - `Chlorophyte Bullet` / homing silahlar + geniş açık Hallow arenasında rün boşluklarından süzülme.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Rün ızgaraları, takipçi patlayan bombalar ve yoğun bullet-hell. Masochist: Daha hızlı rün tetiklenmesi ve dar güvenli bölgeler.
  - **Eternity Drop:** `Life Revitalizer`: Ev gerektirmeden her yerde spawn noktası belirleyen QoL mobilya + güçlü Hallow temalı silahlar/materyaller.

### 18. `Plantera`
- **Aşama / Çağrı / Biyom:** HM 5 | `Plantera's Bulb` | `Underground Jungle` (yüzeyde enrage).
- **Güçlülükler / Tehditler:**
  - **`Ivy Venom`:** saniyede 8 can götürür, can yenilemeyi keser ve isabetlerle uzar.
  - Yenilenmiş dokunaç/kanca hareketi, zıplayan diken topları (`Thorn Ball`), yoğun tohum dalgaları ve dar `Underground Jungle` alan kontrolü.
- **Zayıflıklar / Karşı Oyun:**
  - Dev, temizlenmiş kare arena (`City Buster` / dinamit) + alt katta diken toplarının düşeceği derin çukur.
  - Boss etrafında büyük daireler (OSOGOF / dairesel kiting) + `Chlorophyte Shotbow` / `Megashark` (`Chlorophyte Bullet`) / `True Night's Edge` / `Ichor` defans kırma.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: `Ivy Venom`, can yarının altındayken %20 DR, yenilenmiş dokunaç ve yoğun tohum/diken dalgaları. Masochist: Çok daha hızlı kanca takibi ve ekranı dolduran diken/tohum yağmuru.
  - **Eternity Drop:** `Magical Bulb`: `Acid Venom`/`Ivy Venom` bağışıklığı, ışığa göre can yenileme, saldırılar `Ivy Venom` uygular (`Verdant Doomsayer Mask` bileşeni).

### 19. `Golem`
- **Aşama / Çağrı / Biyom:** HM 6 | `Lihzahrd Power Cell` | `Jungle Temple` (tapınak dışında enrage).
- **Güçlülükler / Tehditler:**
  - Dar tapınak odasında senkronize gövde + yumruk saldırıları, hızlı göz lazerleri, zıplama şok dalgaları ve zemini/tavanı tehlikeye atan tuzak/mermi dalgaları.
  - Yanma tabanlı debuff baskısı.
- **Zayıflıklar / Karşı Oyun:**
  - Tapınak odasındaki tüm tuzakları önceden sök (Eternity'de önce sunağa yaklaşıp `Lihzahrd Blessing` al). Eternity'de Golem'in yakınında platformda duramazsın.
  - **Piercing/AoE:** İki yumruk + kafa + gövde üst üste vurulabilir (`Terra Blade`, `Scourge of the Corruptor`, `Vampire Knives`, `Piranha Gun`, `Razorpine`).
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Senkronize yumruk-lazer-zıplama örüntüleri ve oda içi bullet-hell dalgaları. Masochist: Daha hızlı lazer taraması ve yüksek temas/zıplama baskısı.
  - **Eternity Drop:** `Lihzahrd Treasure Box`: +8 Defense, knockback/`Daybroken`/`Fused` bağışıklığı; hızlı iniş yere çarpınca kaya ve ateş çıkarır (`Verdant Doomsayer Mask` bileşeni).

### 20. `Betsy`
- **Aşama / Çağrı / Biyom:** HM 7 (Post-Golem) | `Old One's Army` Tier 3 (Wave 7) | Yüzey (düz OOA arenası).
- **Güçlülükler / Tehditler:**
  - Çok hızlı uçuş ve dash saldırıları, süpüren alev duvarları, havadan mermi yağmuru ve zemini sarsan şok dalgaları; `Betsy's Curse` (defans kırıcı) tehdidi.
  - Aynı anda `Eternia Crystal`'ı korumak gerekir.
- **Zayıflıklar / Karşı Oyun:**
  - Yüksek dikey uçuş + dash (`Master Ninja Gear` / `Shield`) ile alev duvarlarının üstünden/altından geçmek.
  - `Homing` ve yüksek tek hedef burst (`Terra Blade`, `Snowman Cannon`, `Razorblade Typhoon`, `Xeno Staff`) ile Betsy'yi kristalden uzak tutup hızla indirmek. *(Not: Betsy'nin silahı `Betsy's Wrath` sonraki bosslarda savunma kırmak (Classic/Expert -40, Eternity -25) için oyunun en iyi yardımcı silahıdır!)*
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Hızlandırılmış alev duvarları, hava mermileri ve şok dalgaları (2.0'da OOA komple elden geçirildi). Masochist: Çok daha agresif dash sıklığı ve yoğun ateş yaylımları.
  - **Eternity Drop:** `Betsy's Heart`: 5 sn bekleme süreli ateşli dash (250 taban hasar); `Withered Weapon`/`Withered Armor` bağışıklığı (`Mark of the Master` bileşeni).

### 21. `Duke Fishron`
- **Aşama / Çağrı / Biyom:** HM 8 (Post-Plantera/Golem; opsiyonel erken de kesilebilir ama Eternity'de Post-Golem önerilir) | `Truffle Worm` (olta) | `Ocean` (okyanus dışında enrage).
- **Güçlülükler / Tehditler:**
  - Aşırı hızlı çok aşamalı dash zincirleri, takip eden/alan kapatan `Sharknado`/`Cthulhunado` ve geliştirilmiş `Sharkron` dalgaları.
  - `Wet`, `Feral Bite` ve `Oceanic Maul` (-10 Defense, -%10 DR, kanama).
  - Faz 3 görünmezlik + öngörülü teleport dash'leri.
- **Zayıflıklar / Karşı Oyun:**
  - **Dikey ritmik kaçış + Dash i-frame (`Betsy's Heart` / `Master Ninja Gear`):** Dash'leri dik açıyla kesmek ve kasırgaları arenanın kenarına bırakmak.
  - `Homing` silahlar (`Chlorophyte Bullet`, `Possessed Hatchet`, `Razorblade Typhoon`, `Terraprisma`/`Xeno Staff`) görünmezlik fazında bile kesintisiz hasar verir.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Hızlandırılmış dash zincirleri, gelişmiş kasırga/sharkron desenleri ve ek mermi dalgaları. Masochist: Maksimum can düşüren debuff baskısı ve acımasız Faz 3 temposu.
  - **Eternity Drop:** `Mutant Antibodies`: `Oceanic Maul` bağışıklığı, **elindeki silahın sınıfına +%25 hasar**; can yenilemeyi düşürür (`Mark of the Master` bileşeni).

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
  - **Eternity Drop:** `Precision Seal`: `Smite` bağışıklığı ve mermilere karşı daha küçük hitbox (`Mark of the Master` bileşeni).

### 23. `Lunatic Cultist`
- **Aşama / Çağrı / Biyom:** HM 10 (Post-Golem) | `Dungeon` girişindeki 4 kültisti öldür | `Dungeon` girişi.
- **Güçlülükler / Tehditler:**
  - Geniş elemental büyü repertuvarı (takipçi buz/ateş, yıldırım küreleri, `Ancient Doom`), gölge klonlar ve ritüel çemberleri.
  - Işınlanma sonrası arenada kalan tehlike alanları, `Phantasm Dragon`, `Phantasmal Deathray` ve `Marked for Death` debuff'ı.
- **Zayıflıklar / Karşı Oyun:**
  - Küçük hitbox'a karşı `Homing` silahlar (ritüel sırasında **homing'in sahte klona gitmemesine** dikkat edip gerçek kültisti gözle seçmek gerekir!).
  - `Betsy's Wrath` (Eternity'de -25 Def) + yüksek tek hedef burst ile ritüel sayısını minimumda tutmak.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Daha sıkı mermi takibi, ışınlanma tehlike alanları ve yoğun ritüel/ölüm ışını kombinasyonları. Masochist: Çok daha kısa ritüel süresi ve agresif büyü örtüşmesi.
  - **Eternity Drop:** `Celestial Rune`: `Marked for Death` bağışıklığı, sınıfa göre ek mermi (`Verdant Doomsayer Mask` bileşeni). Yanında **`Mutant's Pact`** da düşer: kalıcı +1 slot, yalnızca Enchantment/Force/Soul.

### 24. `Moon Lord`
- **Aşama / Çağrı / Biyom:** HM 11 (Hardmode Final) | 4 `Celestial Pillar` / `Celestial Sigil` | Herhangi bir biyom (uzun gökyüzü arenası).
- **Güçlülükler / Tehditler:**
  - **Sınıf çağrısı:** Moon Lord sırayla bir sınıf çağırır (Melee → Ranged → Magic → Summon, her tur en çok 30 sn). Çağrılan sınıf **1.75x** hasar verir, diğerleri 1x; bağışıklık yalnız `For the Worthy` dünyasında var. Elinde summon silahı varken Summon turu dışında minyon hasarı yarıya iner. ([MoonLord.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/2.0/Content/Bosses/VanillaEternity/MoonLord.cs))
  - `Curse of the Moon` debuff'ı, `Phantasmal Deathray`, 3 `True Eye of Cthulhu` çapraz ateşi ve uzun yıpratma savaşı.
- **Zayıflıklar / Karşı Oyun:**
  - **Sınıf rotasyonu:** dört sınıftan birer silah taşı ve çağrılana geç. Tek sınıf da bitirir, ama daha yavaş.
  - `Betsy's Heart` dash'i + sonsuz uçuş (`Soaring Insignia` / `Fishron Mount` yağmurda) ile `Phantasmal Deathray` etrafında dönmek; `Betsy's Wrath` ile defans kırmak.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: sınıf çağrısı (+%75 hasar), değişen saldırı fazları ve yoğunlaşmış `True Eye` mermileri. Masochist: Daha hızlı sınıf değişimi, daha sık deathray ve ağır hasar ölçeklemesi.
  - **Eternity Drop:** `Chalice of the Moon`: `Curse of the Moon` bağışıklığı, 2 kat uçuş süresi, True Eye minyonu. İksir/istasyon buff'ları **envanterdeyken de** çalışır; slot harcama.

---

## 5. Post-Moon Lord Bossları (11 Boss: 8 Champion + Eridanus + Abominationn + Mutant)

> **Not:** 8 Champion ve Eridanus'un tamamı `Ancient Manipulator` istasyonunda üretilen tek, sınırsız kullanımlı **`Sigil of Champions`** ile ilgili biyom ve saatte çağrılır (sağ tık ipucu metni verir). Her Champion kendi **Force** craft'ının kilidini açar.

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
  - Faz değişimlerini ezberleyip `Stardust` zaman durdurma öncesi güvenli koridora geçmek; tekil **Force**'lar + `Terraprisma`/`Star Wrath`/`Last Prism` ile hasar vermek (`Zenith` burada %70 yavaş) *(Not: `Soul of Terraria` ve Mega Soul'lar `Abominable Energy` ister; sınıf Soul'ları malzeme tarifiyle Abominationn'dan önce de yapılır.)*.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: 4 Pillar tam faz döngüsü, zaman durdurma ve yüksek hız. Masochist: Sıkıştırılmış fazlar, daha ölümcül zaman durdurma desenleri.
  - **Drop / Ödül:** `Starstep Crystal` — **`Eridanus Armor`** (her 12.5 saniyede bir farklı sınıfı güçlendiren nihai Multiclass zırhı) ve **`Force of Cosmos`** craft malzemesi!

### 34. `Abominationn`
- **Aşama / Çağrı / Biyom:** Post-ML 10 (Eridanus sonrası, Mutant öncesi zorunlu geçit) | `Abominationn`'s Curse (`Abom`'a meydan okuma) | Yüzey (geniş açık alan).
- **Güçlülükler / Tehditler:**
  - **Anti-Escape Kısıtlı Arena:** Savaş başladığında kaçılamayan dar bir arena çemberi kurar.
  - Ekran boyu tırpanlar (`Scythe`), tırpan duvarları, aşırı yoğun bullet-hell dalgaları ve `Abominable Fang` debuff'ı.
  - Yüksek can havuzu ve acımasız faz geçişleri.
- **Zayıflıklar / Karşı Oyun:**
  - `Eridanus Armor` (10 sn sınıf rotasyonu) + tekil **Force**'lar (`Force of Cosmos` dâhil) + sınıf Soul'u + `Chalice of the Moon` / `Soaring Insignia` ile hem yüksek DPS hem tam uçuş kontrolü *(Not: `Soul of the Universe`, `Soul of Dimensions`, `Soul of Terraria` ve `Soul of the Master` **Abominationn sonrasıdır**.)*.
  - **`Precision Seal`** (küçük hitbox) + **`Graze`** (`Sparkling Adoration` 1.25x çarpan) + tırpan duvarlarında ritmik mikro-dodge.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: Daraltılmış arena, yoğun tırpan duvarları ve çok fazlı bullet-hell. Masochist: Çok daha hızlı saldırı sıralaması, daha dar arena sınırı ve ek ölümcül desenler.
  - **Eternity Drop:** `Anabasis Cell`: `Abominable Fang`/`Abominable Presence` bağışıklığı; ölümcül vuruşta **1 canla hayatta kalma** (can dolunca yenilenir). `Styx Armor` ile %20'ye kadar DR. Graze VERMEZ: 1.30x için `Burning Desire`.

### 35. `Mutant`
- **Aşama / Çağrı / Biyom:** Post-ML 11 (**Fargo's Souls Mod Final Boss**) | `Abominationn's Curse` (Mutant'a fırlat) / `Mutant` NPC'ye meydan okuma | Yüzey (temiz, engelsiz dev arena).
- **Güçlülükler / Tehditler:**
  - **`Mutant Presence` (Faz 2'de; Masochist'te SAVAŞIN BAŞINDAN İTİBAREN!):**
    - **Defense ve DR'ye dokunmaz.** Graze yarıçapı yarıya, iyileştirme 0.8x'e iner.
    - **Lifesteal'i tamamen engeller.**
    - **Dodge şansını (`Black Belt`, `Brain of Confusion`, `Hallowed` dodge vb.) tamamen kapatır!**
    - `Mutant Fang` (isabet başına): -10 Defense, -%30 DR, saniyede 50 can kaybı.
  - Oyundaki hemen her büyük boss'un saldırılarının süper-hızlı kombinasyonları, `Phantasmal Deathray` dizileri, `Eternal Energy` ölümcül saldırıları, daraltılmış arena ve `Mutant Fang` debuff'ı.
- **Zayıflıklar / Karşı Oyun:**
  - Dodge ve can çalmaya güvenme. İş görenler: hareketlilik, isabet almamak, `Anabasis Cell` (1 canla hayatta kalma) ve `Burning Desire` graze'i (1.30x).
  - `Precision Seal` ile küçültülmüş hitbox + `Soul of the Master` / `Soul of Dimensions` üst düzey hareket kontrolü + `Styx Armor` (veya `Eridanus Armor` tam rotasyon) ile maksimum hasar çıkışı.
  - Desen ezberi: Her saldırı sabit ve deterministik bir sırayla gelir; `Graze` ile hasar çarpanını tepeye taşıyıp fazları hızla geçmek en güvenli yoldur.
- **Eternity / Masochist Farkları & Eternity Drop:**
  - Eternity: `Mutant Presence` Faz 2'de devreye girer; deterministik ama çok hızlı boss-rush bullet-hell.
  - **Masochist:** `Mutant Presence` **en baştan aktiftir**, saldırı sıralaması çok daha hızlıdır, arena sınırı daha dardır ve ek ölümcül faz/desenler eklenir!
  - **Eternity Drop:** `Mutant Eye`: `Mutant Fang` bağışıklığı, Graze tavanı +%25, 60 sn'de bir ekrandaki mermileri silen Graze Bomb. `Eternal Energy` ile **`Soul of Eternity`**, `Styx Gazer` ve `The Penetrator` yapılır.
