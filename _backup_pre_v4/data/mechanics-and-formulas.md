# Fargo's Souls Mod 2.0 (*Returnal*) — Savaş, Savunma ve İlerleme Mekanikleri & Formülleri

Bu doküman, **saf Fargo's Souls Mod 2.0 (*Returnal*) + Fargo's Mutant Mod** (Calamity YOK) için doğrulanmış matematiksel formülleri, savunma/DR/dodge/i-frame kurallarını, debuff mekaniklerini ve zorluk modu farklarını içerir. Doğrudan `fargosmods.wiki.gg` ve Terraria 1.4.4 çekirdek formüllerine dayanır; 2.0 yamasıyla kesin sayısal değeri oyun içi araç ipucundan (tooltip) teyit edilmesi gereken noktalar açıkça `[Doğrulama Notu]` ile işaretlenmiştir.

---

## 1. Savunma (Defense), Zırh Delme (Armor Penetration) ve Reforge Matematiği

### 1.1. Oyuncunun Aldığı Hasar Formülü (Terraria 1.4.4 / Fargo's Souls)
Bir düşman oyuncuya vurduğunda alınan net hasar şu sırayla hesaplanır (önce **Defense** düşülür, ardından **Damage Reduction (DR)** yüzdesi uygulanır):

$$\text{DamageTaken} = \max\!\left(1,\; \left\lfloor \left(\text{RawDamage} - \lceil \text{Defense}_{\text{eff}} \times k_{\text{diff}} \rceil \right) \times (1 - \text{DR}_{\text{eff}}) \right\rfloor \right)$$

| Zorluk Modu | Dünya Tipi | Savunma Çarpanı ($k_{\text{diff}}$) | 100 Defense'in Engellediği Hasar |
| :--- | :--- | :---: | :---: |
| **Normal (Classic)** | Classic | **0.50x** | 50 düz hasar |
| **Expert / Eternity Mode** | Expert (+ `Mutant's Gift`) | **0.75x** | 75 düz hasar |
| **Master / Masochist Mode** | Master (+ `Mutant's Gift`) | **1.00x** | 100 düz hasar |

* **Minimum Hasar Kuralı:** Savunma ve DR ne kadar yüksek olursa olsun her darbe en az **1 hasar** verir.
* **Defense Damage (Savunma Hasarı) Var mı?** **HAYIR.** "Defense Damage" (darbe yedikçe savunmanın kırmızıya dönüp geçici olarak erimesi) **Calamity Mod**'a özgü bir mekaniktir; saf Fargo's Souls Mod'da bulunmaz. Fargo's Souls bunun yerine facetank'i yüksek boss hasarı ve savunma/DR kıran debuff'larla (`Broken Armor`, `Curse of the Moon`, `Defenseless`, `Abominable Presence`, `Mutant Presence`) engeller.

### 1.2. Düşman Savunması ve Zırh Delme (Armor Penetration)
Oyuncunun düşmana verdiği hasarda düşman savunması **tüm zorluklarda her zaman 0.50x** çarpanıyla çalışır:

$$\text{EnemyDef}_{\text{eff}} = \max(0,\; \text{EnemyDef} - \text{ArmorPenetration} - \text{DefShredDebuffs})$$

$$\text{DamageDealt} = \max\!\left(1,\; \text{RawDamage} - \lceil \text{EnemyDef}_{\text{eff}} \times 0.5 \rceil \right)$$

* **`Shark Tooth Necklace` / `Stinger Necklace`:** +5 Armor Penetration (+2.5 düz hasar/vuruş).
* **`Sharpening Station` (Melee):** +12 Armor Penetration (+6 düz hasar/vuruş).
* **`Ichor` Debuff'ı:** Düşman savunmasını **-15** azaltır (+7.5 düz hasar/vuruş).
* **`Betsy's Curse` (`Betsy's Wrath` veya `Betsy's Heart` dash'i):** Düşman savunmasını **-40** azaltır (+20 düz hasar/vuruş).
* **Birikme (Stacking):** `Ichor` + `Betsy's Curse` birlikte çalışır ve toplam **-55 Defense** (+27.5 düz hasar/vuruş) kırar. Düşman savunması `0`'ın altına inemez.
* **Stratejik Etki:** Yüksek atış hızına sahip veya çoklu mermi/çoklu vuruş yapan silahlar (ör. `Megashark`, `Razorpine`, hızlı summon/minigun'lar) savunma kırmadan çok daha büyük yüzdesel DPS artışı kazanır; ayrıca kritik vuruşlar savunma düşüldükten sonra **2x** çarptığı için savunma kırma kritik hasarı da 2 kat büyütür.

### 1.3. Reforge Ölçeklenmesi: `Warding` vs `Menacing` vs `Lucky`
Her aksesuar için temel değerler: **`Warding`** (+4 Defense), **`Menacing`** (+4% toplamsal hasar), **`Lucky`** (+4% kritik vuruş şansı).

#### Aksesuar Slotu Bazında Toplam Kazanç
| Aşama / Zorluk | Slot Sayısı | Tam `Warding` (Düz Hasar Azaltma) | Tam `Menacing` | Tam `Lucky` |
| :--- | :---: | :---: | :---: | :---: |
| **Pre-HM (Normal)** | 5 | +20 Def → **-10 hasar/vuruş** | +%20 Hasar | +%20 Crit |
| **Pre-HM (Expert/Eternity)** | 5 | +20 Def → **-15 hasar/vuruş** | +%20 Hasar | +%20 Crit |
| **Pre-HM (Master/Masochist)** | 6 | +24 Def → **-24 hasar/vuruş** | +%24 Hasar | +%24 Crit |
| **HM / Post-ML (Expert/Eternity)** | 6 | +24 Def → **-18 hasar/vuruş** | +%24 Hasar | +%24 Crit |
| **HM / Post-ML (Master/Masochist)** | 7 | +28 Def → **-28 hasar/vuruş** | +%28 Hasar | +%28 Crit |

#### `Menacing` vs `Lucky` Matematiksel Kırılma Kuralı
Toplam toplamsal hasar bonusuna $d$, toplam kritik şansına $c$ ($c \le 1.0$) dersek beklenen hasar çarpanı:

$$\text{DPS}_{\text{mult}} \propto (1 + d) \times (1 + c)$$

* **Genel Kural:** $d$ ve $c$'den **hangisi daha küçükse** ona +4% eklemek daha fazla gerçek DPS verir:
  * **Pre-Hardmode:** $d \approx 0.00 - 0.25$ ve $c \approx 0.04 - 0.15$ aralığında olduğundan `Menacing` ve `Lucky` birbirine çok yakındır; ancak boss vuruşları 40–100 ham hasar bandında olduğu için **Eternity (-15/vuruş) ve özellikle Masochist (-24/vuruş)** modlarında **`Warding` %20–%40 arası devasa EHP kazancı** sağlar ve en güçlü erken oyun reforge'udur.
  * **Hardmode:** Zırhlar, Emblem'ler ve Essence'lar ile $d$ hızla **+%50–%100** bandına çıkar. Bu noktada $d > c$ olduğu için **`Lucky`**, kritik atabilen sınıflarda `Menacing`'i geride bırakır (üstelik kritik, düşman savunması düşüldükten sonra 2x çarptığı için zırhlı bosslara karşı ek avantaj sağlar). Masochist modda (1.0x savunma çarpanı, 7 slot = -28 hasar/vuruş) `Warding` hâlâ çok güçlü bir hayatta kalma seçeneğidir.
  * **Post-Moon Lord (Champions, Eridanus, Abominationn, Mutant):** Ham boss hasarları 250–500+ bandına çıkar; ayrıca `Abominable Presence` (-15 Def) ve **`Mutant Presence` (Defense'i %50 yarıya indirir)** devreye girer. Bu nedenle `Warding`'in göreli EHP değeri sert düşer; meta **`Lucky`** (kritik %100'e ulaşana kadar) + **`Menacing`** (kritik %100'ü aştığında veya Summoner build'lerinde) kombinasyonuna döner.
* **İstisnalar:**
  1. **Summoner (Minion'lar):** Vanilla minion'lar kritik vuramaz (sadece `Kaleidoscope` +%10, `Morning Star` +%5 gibi özel whip tag'leri hariç). Bu yüzden saf Summoner build'lerinde `Lucky` yerine **`Menacing`** seçilir.
  2. **`Tin Enchantment` / `Force of Terra`:** Kritik şansını zaten %100'e taşıyabildiği için fazladan `Lucky` boşa gider; **`Menacing`** tercih edilir.

---

## 2. Damage Reduction (DR) Birikmesi, Sınırlar ve Boss DR Mekanikleri

### 2.1. Oyuncu DR Birikmesi ve Sınırları
* **Toplamsal Birikme (Additive Stacking):** Standart Terraria motorunda `player.endurance` kaynakları toplamsal birikir:
  $$\text{DR}_{\text{total}} = \sum_i \text{DR}_i$$
  *(Örnek: `Worm Scarf` %17 + `Endurance Potion` %10 = %27 DR).*
* **Koşullu / Özel DR Kaynakları:** `Beetle Shell` katmanları veya `Turtle Enchantment`'ın hareketsiz kabuk durumu (hareket etmezken %90'a kadar DR) gibi özel mekanikler belirli koşul/kısıtlamalarla çalışır.
* **DR Tavanı (Cap):** Vanilla Terraria'da küresel bir oyuncu DR tavanı yoktur; ancak Fargo's Souls Eternity/Masochist dengeleme dokümanları ve topluluk kaynakları standart oyuncu DR'si için **%75 etkili tavan** bildirmektedir.
  * `[Doğrulama Notu]`: Fargo's Souls 2.0 (*Returnal*) ile stat ölçeklemesi vanilla'ya yaklaştırılmıştır; `FargoSoulsPlayer` içindeki kesin DR clamp/soft-cap değerinin (ör. %75 hard cap vs. yumuşak azalan verim) oyun içi stat ekranından teyit edilmesi önerilir.
* **Defense vs DR Öncelik Sırası:** Savunma, DR'den **önce** düşülür. Bu nedenle:
  * Küçük ve orta vuruşlarda (40–120 ham hasar) **Defense** çok etkilidir.
  * Büyük tekil vuruşlarda (250–500+ ham hasar) ve savunma kıran debuff'lar altında **yüzdesel DR** hayati önem taşır.

### 2.2. Boss DR ve Dinamik DR
* **Dinamik Anti-Burst DR Var mı?** Saf Fargo's Souls Mod'da Calamity'deki gibi tüm bosslara uygulanan küresel bir "dinamik DPS/zaman bazlı anti-butcher DR" formülü **yoktur**.
* **Boss'a Özgü DR & Kalkan Fazları:** Bunun yerine Eternity/Masochist boss'ları belirli faz geçişlerinde, minyon/kalkan aşamalarında veya doğal stat olarak sabit DR taşır (ör. Eternity/Masochist **Golem**'in doğal **%10 DR**'ye sahip olması gibi).
* **Masochist Mod +10% Küresel Düşman DR Notu:** `[Doğrulama Notu]` Eski rehberlerde ve mod notlarında Masochist Mod'un tüm düşmanlara küresel **+%10 DR** verdiği sıkça aktarılır; ancak 2.0 (*Returnal*) stat sadeleştirmesinde bu değerin tüm düşmanlarda mı yoksa belirli bosslarda mı sabit kaldığı oyun içi/kaynak kodundan teyit edilmelidir (puanlama motorunda Masochist için temkinli bir `+10%` efektif boss dayanıklılığı / EHP katsayısı olarak modellenebilir).

---

## 3. Dodge, I-Frame, Parry ve Graze Mekanikleri

### 3.1. Standart Dodge & I-Frame Aksesuarları
| Eşya / Set | Mekanik & Kesin Değerler | Eternity / Masochist Kısıtlamaları ve Notlar |
| :--- | :--- | :--- |
| **`Hallowed Armor` (`Holy Protection`)** | Düşmana vurduktan sonra bir sonraki darbeyi tamamen yok sayan kalkan; **30 saniye** bekleme süresi (cooldown). | **Önemli Ayrım:** `Hallowed Enchantment` bu efekti **VERMEZ** (Enchantment, iksirleri zamanla iyileştirmeye çevirir ve mermi iten şok dalgası yaratır). Eternity'de hızlı çoklu-vuruşlar dodge sonrası oyuncuyu hemen yakalayabilir; ayrıca dodge-yasaklı bosslarda çalışmaz. |
| **`Master Ninja Gear` / `Black Belt`** | Gelen saldırıyı tamamen savuşturmak için **%10** şans + yatay dash (`Tabi`) + duvara tutunma. | RNG bazlıdır; `Nullification Curse`, `Abominable Presence`, `Mutant Presence` ve Skeletron Prime (Eternity) gibi savaşlarda dodge kısmı devre dışı kalır. Dash fonksiyonu ise mobilite açısından kritik kalır. |
| **`Brain of Confusion`** | Saldırıyı savuşturmak için **%16.67 (1/6)** şans. Tetiklendiğinde 4 saniyelik `Cerebral Mindtrick` (+%10 crit, +%10 summon hasarı) verir ve bu **4 saniye** boyunca tekrar dodge atılamaz. | `[Doğrulama Notu]`: Fargo's Souls Eternity denge yamaları tarihsel olarak Brain of Confusion'ın buff/dodge oranlarını ayarlayabilmektedir; 2.0'da da dodge-yasaklı bosslarda pasiftir. |
| **`Betsy's Heart`** *(Eternity Betsy Drop)* | `Oozed`, `Withered Armor`, `Withered Weapon` bağışıklığı + kısayol tuşuyla **her yöne i-frame dash**. Dash ile vurulan düşmanlara 20 sn **`Betsy's Curse`** (-40 Def) uygular ve **düşmana vurdukça dash cooldown'ını azaltır**. | Aktif beceri (i-frame dash) olduğu için pasif RNG dodge'lardan ayrılır; geç Hardmode ve Post-ML bullet-hell desenlerinde üst düzey hayatta kalma aracıdır. |
| **`Cross Necklace` / `Star Veil`** | Hasar sonrası dokunulmazlık süresini (i-frame) **2 katına** çıkarır (vanilla: 40 tick / 0.67 sn → **80 tick / 1.33 sn**). | `Defenseless` debuff'ı `Cross Necklace` etkisini tamamen iptal eder. Ayrıca Eternity'de birçok boss saldırısı çoklu hitbox veya i-frame delen desenler içerir; yine de kombo-kilitlenmeyi önlemede değerlidir. |

### 3.2. Parry Mekaniği (`Silver Enchantment`)
* **Aktivasyon:** Sağ tık / özel koruma tuşu ile kalkan kaldırılır (+20 Defense, hareket hızı yavaşlar). Silah kullanım animasyonu (use-time) sırasında tetiklenemez.
* **Parry Penceresi:** Kalkanı kaldırdıktan sonraki ilk **0.33 saniye** (20 tick).
* **Başarılı Parry Ödülü:**
  * Gelen saldırıdan **100 düz hasarı** doğrudan engeller ve patlama/şok dalgası tetikler.
  * **`Striking Moment`** buff'ını kazandırır (bir sonraki saldırının hasarını devasa ölçekte — ör. melee'de **4x** — artırır).
  * `Force of Terra` ile birlikte kullanıldığında başarılı parry, **`Tin Enchantment` kritik yükünü anında maksimuma çıkarır**.
* **Bekleme Süresi (Cooldown):** Yaklaşık **1.67 saniye** (~100 tick).

### 3.3. Graze Mekaniği (`Sparkling Adoration`, `Nekomi Armor`, `Styx Armor`)
* **Temel Prensip:** Düşman mermilerini yemeden hemen yanından sıyırıp geçmek (Touhou tarzı **Graze**) hasar çarpanı veya zırh enerjisi doldurur.
* **`Sparkling Adoration` (Eternity Deviantt Drop):**
  * `Lovestruck` bağışıklığı, sahte kalpleri engelleme ve periyodik can çalan kalp üretimi sağlar.
  * Graze biriktirerek final hasar çarpanını **1.25x**'e kadar çıkarır. Çarpan zamanla azalır ve **hasar alındığında anında 1.0x'e sıfırlanır**.
* **`Nekomi Armor` (Pre-HM All-Class):**
  * `Sparkling Adoration`'ın pembe Graze yarıçapını genişletir.
  * Graze ile dolan enerji, set bonusu tuşuyla harcanarak hızlı iyileşme, can çalan güdümlü kalpler veya yüksek patlama hasarlı saldırılar (`Demon Axe of Love and Justice` / tam şarjda `Sparkling Love`) tetikler.
* **`Styx Armor` (Post-ML All-Class):**
  * Hasar vererek ve Graze yaparak güç barı doldurur; bu yük hasar azaltma (DR) veya ekranı temizleyen devasa **`Styx Gazer`** saldırıları için harcanır.
* **Endgame Graze Yükseltmeleri:**
  * **`Abominable Wand` (Abominationn Drop):** `Sparkling Adoration` graze hasar tavanını **1.30x**'e çıkarır, dolum hızını **2 katına** çıkarır, kalp üretme bekleme süresini **yarıya** indirir ve tam graze şarjındayken fazladan graze'i doğrudan **`Styx Armor` şarjına** aktarır.
  * **`Mutant Eye` (Mutant Drop):** Graze hasar tavanını ek **+%25** artırır, graze başına kritik hasarı güçlendirir ve kalpleri güçlü kalp ışınlarına (heart rays) dönüştürür.

### 3.4. Eternity / Masochist Mod Dodge Kısıtlamaları Özeti
Aşağıdaki boss/debuff durumlarında pasif dodge mekanikleri (`Holy Protection`, `Master Ninja Gear`, `Brain of Confusion`) **devre dışı kalır veya ağır kısıtlanır**:
1. **Skeletron Prime (Eternity/Masochist):** Savaş boyunca standart dodge mekanikleri devre dışıdır.
2. **Moon Lord (`Nullification Curse`):** Belirli savunma/dodge aksesuarlarını (`Black Belt` vb.) etkisizleştirir.
3. **Abominationn (`Abominable Presence`):** Tüm dodge ve lifesteal mekaniklerini tamamen kapatır.
4. **Mutant (`Mutant Presence`):** Eternity'de **Faz 2** boyunca, Masochist'te ise **tüm savaş boyunca** tüm dodge, lifesteal ve çoğu Soul toggle efektini kapatır.
5. **`Rod of Discord` / `Chaos State`:** Arena-kilitli Eternity/Masochist boss savaşlarında ışınlanma spam'i ağır cezalandırılır veya Chaos kısıtlamalarıyla engellenir.

---

## 4. Kritik Vuruş Ölçeklenmesi, Debuff'lar ve `Wizard Enchantment` Kuralı

### 4.1. Kritik Vuruş (Critical Strike) ve `Tin Enchantment`
* **Temel Formül:** Terraria'da kritik vuruş, düşman savunması düşüldükten sonraki hasarı **2.0x** ile çarpar.
* **`Tin Enchantment` (Temel — Pre-HM):**
  * Başlangıç kritik şansını sabit **%5** yapar.
  * Her kritik vuruşta (**1 saniye** cooldown ile) kritik şansını **+%5** artırır.
  * Tavan: Orijinal kritik şansının **2 katı** veya en az **%15** (hangisi yüksekse).
  * **Ceza:** Hasar almak biriken kritik şansını düşürür/sıfırlar.
* **`Tin Enchantment` Force Seviyesi (`Force of Terra` veya `Wizard Enchantment` altında):**
  * Başlangıç kritik şansı **%10**'a çıkar.
  * Cooldown yarıya iner: **0.5 saniye**.
  * Minimum tavan **%50**'ye çıkar (yüksek baz crit ile hızla **%100**'e ulaşır).

### 4.2. Kritik Debuff'lar Tablosu
| Debuff | Kaynak | Kesin Etkiler |
| :--- | :--- | :--- |
| **`Ichor`** | `Golden Shower`, Ichor mermi/ok/flask | Düşman savunması **-15** (+7.5 düz hasar/vuruş). |
| **`Betsy's Curse`** | `Betsy's Wrath`, `Betsy's Heart` dash | Düşman savunması **-40** (+20 düz hasar/vuruş). `Ichor` ile birikerek **-55 Def** kırar. |
| **`Curse of the Moon`** | EoC (Eternity) vb. | Oyuncuya **-10 Defense**, **-10% DR**, **12 DPS**. |
| **`Defenseless`** | Çeşitli Eternity boss/düşman saldırıları | Oyuncuya **-30 Defense**, tüm **DR'yi sıfırlar**, `Cobalt Shield`, `Cross Necklace`, `Beetle Shell` etkilerini iptal eder. |
| **`Neurotoxin`** | Plantera (Eternity/Masochist) | Biriken `Ivy Venom` süresi **≥ 20 saniye** olduğunda tetiklenir; **100 DPS** (saniyede 100 hasar) verir ve ağır hareket/hayatta kalma baskısı kurar. |
| **`Nullification Curse`** | Moon Lord (Eternity/Masochist) | **0 DPS**. Boss'a yalnızca o anki döngüdeki tek bir hasar sınıfının (Melee / Ranged / Magic / Summoner) vurabilmesini zorunlu kılar + belirli dodge/kalkan aksesuarlarını iptal eder. (`Chalice of the Moon` ile sonradan bağışıklık kazanılır). |
| **`Abominable Presence`** | Abominationn (tüm savaş) | **-15 Defense**, **-15% DR**, **Dodge KAPALI**, **Lifesteal KAPALI**, can yenilenmesi (life regen) düşer, Chaos/Moon Bite benzeri kısıtlamalar uygulanır. |
| **`Mutant Presence`** | Mutant (Eternity: Faz 2 · Masochist: Tüm savaş) | **Defense %50 azalır (×0.5)**, **DR %50 azalır (×0.5)**, **Dodge KAPALI**, **Lifesteal KAPALI**, can yenilenmesi ağır düşer, çoğu **Soul toggle'ı kapatılır**, Chaos etkisi uygulanır. |
| **`Mutant Fang`** | Mutant saldırıları | Çok yüksek DoT + **Maksimum HP'yi sürekli eritir** (standart drain'in 2 katı hızla tikler), Defense / DR / Saldırı Gücünü düşürür, iksir cooldown'ını uzatır, yenilenme/dodge/lifesteal'i kapatır. (Bağışıklık sadece Mutant yenildikten sonra `Mutant Eye` ile kazanılır). |

### 4.3. `Wizard Enchantment` Force-Seviyesi Yükseltme Kuralları
* **İlerleme Kilidi (Progression Gate):** **Hardmode** — Craft için **`Crystal Ball`** gerekir (Wall of Flesh sonrası Wizard NPC'den alınır).
* **Kesin Tarif (`Crystal Ball`):** `Wizard Hat` + `Sapphire Robe` + `Emerald Robe` + `Ruby Robe` + `Diamond Robe` + `Rare Enchantment`.
* **Slot Yerleşim Kuralı:** `Wizard Enchantment`, aksesuar sütununda **hemen altındaki slotta** bulunan tek bir standart Enchantment'ı **Post-Moon Lord Force seviyesine** yükseltir.
  * Yanlış slota konursa (veya altında standart bir Enchantment yoksa) tooltip **"Inactive"** uyarısı verir.
  * Yalnızca bireysel Enchantment'ları yükseltir; Force veya Soul'ları yükseltmez.
  * Hardmode boyunca Post-ML Force gücüne erken erişim sağladığı için (ör. `Adamantite`, `Tin`, `Spectre`, `Frost`, `Silver` Enchantment ile) Fargo's Souls'un en yüksek çarpanlı slot sinerjisidir.

---

## 5. Zorluk Modları Farkları: Normal/Expert vs Eternity vs Masochist

| Parametre | Normal / Expert (Eternity KAPALI) | Eternity Mode (Expert + `Mutant's Gift`) | Masochist Mode (Master + `Mutant's Gift`) |
| :--- | :--- | :--- | :--- |
| **Açılış Koşulu** | Standart Classic/Expert dünya | Expert dünyada `Mutant's Gift` aktif | Master dünyada `Mutant's Gift` aktif *(geleneksel olarak Eternity Mutant sonrası açılır)* |
| **Aksesuar Slotu** | Normal: **5** · Expert: **5 → 6** (`Demon Heart`) | **5** (Pre-HM) → **6** (Post-WoF) | **6** (Pre-HM) → **7** (Post-WoF, Master +1 slot) |
| **Savunma Çarpanı ($k_{\text{diff}}$)** | Normal: **0.50x** · Expert: **0.75x** | **0.75x** | **1.00x** |
| **Boss AI & Saldırılar** | Vanilla AI *(Fargo bossları hariç)* | Tam **2.0 Eternity AI** (telgraflı bullet-hell, yeni fazlar, biyom mekanikleri) | **Ekstrem AI:** Hızlandırılmış fazlar, dar mermi aralıkları, ekstra desenler/desperation fazları, ağır cezalar |
| **Düşman Dayanıklılığı** | Vanilla Classic/Expert HP | Expert/Eternity HP ölçeklemesi | Master HP/Hasar ölçeklemesi + yüksek boss dayanıklılığı *(eski notlarda +10% küresel düşman DR; 2.0 için bkz. §2.2)* |
| **Özel Debuff Farkı** | Standart | `Mutant Presence` sadece **Faz 2**'de başlar | `Mutant Presence` **savaşın en başından (Faz 1)** itibaren aktiftir; debuff ve vuruş cezaları daha ağırdır |
| **Eternity Boss Drop'ları & `Soul of Eternity`** | **KAPALI** | **AÇIK** | **AÇIK** *(Masochist'e özel zorunlu ilerleme eşyası yoktur)* |

---

## 6. Puanlama Motoru (`@scorer`) İçin Özet Sabitler ve Model Parametreleri

`data/score_builds.py` içinde doğrudan kullanılabilecek doğrulanmış parametreler:

```python
DIFFICULTY_PARAMS = {
    "normal": {
        "def_mult": 0.50,
        "slots_prehm": 5,
        "slots_hm": 5,
        "eternity_drops": False,
        "enemy_dr_bonus": 0.00,
    },
    "expert": {
        "def_mult": 0.75,
        "slots_prehm": 5,
        "slots_hm": 6,
        "eternity_drops": False,
        "enemy_dr_bonus": 0.00,
    },
    "eternity": {
        "def_mult": 0.75,
        "slots_prehm": 5,
        "slots_hm": 6,
        "eternity_drops": True,
        "enemy_dr_bonus": 0.00,
    },
    "masochist": {
        "def_mult": 1.00,
        "slots_prehm": 6,
        "slots_hm": 7,
        "eternity_drops": True,
        "enemy_dr_bonus": 0.10,  # [Doğrulama Notu] 2.0'da boss/düşman bazlı teyit edilmeli
    },
}

# Kritik Boss Debuff Çarpanları (Oyuncu EHP hesabında)
DEBUFF_MODIFIERS = {
    "abominable_presence": {"def_flat": -15, "dr_flat": -0.15, "disable_dodge": True, "disable_lifesteal": True},
    "mutant_presence":     {"def_mult": 0.50, "dr_mult": 0.50, "disable_dodge": True, "disable_lifesteal": True},
    "nullification_curse": {"class_lock": True, "disable_dodge": True},
    "skeletron_prime_et":  {"disable_dodge": True},
}
```
