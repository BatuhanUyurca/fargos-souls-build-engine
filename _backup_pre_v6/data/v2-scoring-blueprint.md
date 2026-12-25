> **ESKİ:** Tarihçe için duruyor. Güncel değerler `data/score_builds.py` içinde, farklar [v4-degisiklikler.md](./v4-degisiklikler.md) dosyasında.

# Fargo's Souls 2.0 (*Returnal*) — v2 Nihai Build Puanlama Motoru Mimarisi (Blueprint)

> **Kapsam:** Terraria 1.4.4 + **Fargo's Souls Mod 2.0 (*Returnal*)** + **Fargo's Mutant Mod** (Calamity YOK).  
> **Amaç:** Mevcut doğrusal ağırlıklı toplam (v1) motorunun kör noktalarını ortadan kaldıran; **fiziksel hayatta kalma (ölümsüzlük eşiği), sert zaman/amaç kısıtları (Hard Gates), gerçekçi etkili DPS/TTK, beceri hata payı (Skill-Margin) ve otomatik Ablation/Reforge optimizasyonu** üzerine kurulu **5 Katmanlı v2 Puanlama Motoru** karar dokümanıdır.  
> **Durum:** Kullanıcı onayı için tasarım ve karar aşaması (henüz Python/web koduna uygulanmadı).

---

## 1. Mevcut v1 Sisteminin Kör Noktaları

Mevcut v1 motoru (`data/score_builds.py`), 8 ekseni (`burst`, `pierce`, `homing`, `mobility`, `def_dr`, `sustain`, `debuff`, `synergy`) `0–10` aralığında puanlayıp **doğrusal ağırlıklı ortalama** ile `0–100` toplam skor üretir. Bu yaklaşım genel sıralamada hızlı çalışsa da gerçek Terraria / Fargo's Souls 2.0 fiziğinde **6 kritik kör nokta** yaratır:

1. **1-Hasar Ölümsüzlük (Facetank) Eşiğini Görememe:**  
   Doğrusal bir toplamda `def_dr` ve `sustain` eksenleri en fazla `10/10` alır ve toplam ağırlığın yalnızca ~%18–%22'sini oluşturur. Oysa zaman sınırı ve savunma-kıran debuff'ı olmayan bir boss'ta `dmg_taken = 1` eşiğine inip gelen maksimum temas DPS'ini (`3.0 DPS` veya `Cross Necklace` ile `1.5 DPS`) pasif can yenilenmesiyle aşan bir build **matematiksel olarak ölümsüzdür (%100 kazanma olasılığı)**. v1, bu build'i düşük `burst` puanı yüzünden Cam-Top (Glass Cannon) build'in gerisinde bırakabilir.
2. **i-frame (Dokunulmazlık Süresi) ve 1-Hasar İstisnasının Eksikliği:**  
   v1 yalnızca `hits_to_die = EHP / dmg_taken` hesabını kullanır; darbe sıklığını belirleyen i-frame süresini modellemez. Oysa Terraria 1.4.4'te `dmg >= 2` vuruşları **40 tick (0.67 sn)**, `Cross Necklace` / `Star Veil` ile **80 tick (1.33 sn)** i-frame verirken (`DPS` yarıya iner); **`dmg == 1` vuruşları yalnızca 20 tick (0.33 sn)** (`Cross Necklace` ile **40 tick / 0.67 sn**) i-frame verir. Ayrıca `Defenseless` ve `Mutant Presence` bu korumayı kırar.
3. **Sert Zaman Sınırları ve Görev Kaybı Kapılarının (Hard Gates) Yokluğu:**  
   v1, düşük DPS'li bir tank build'in `Skeletron` / `Skeletron Prime` / `Empress of Light` (540 sn şafak 1-shot enrage), `Eye of Cthulhu` / `Destroyer` / `Twins` (540 sn şafak despawn), `Wall of Flesh` (harita sonu anında ölüm: ~170.5 sn Medium) veya `Betsy` (**Eternia Crystal 0 HP = anında yenilgi**) gibi savaşlarda **savaşı fiziksel olarak kaybedeceğini** algılayamaz; sadece `burst` ekseninden birkaç puan kırar.
4. **Sınıf ve Mekanik Vergilerinin (Mana Sickness, Tin Reset, Eridanus Döngüsü, Minion i-frame) Eksikliği:**  
   - **Mage (`Mana Sickness`):** Sürekli mana iksiri tüketimi ortalama **-%12.5 ile -%20** gerçek DPS kaybı yaratır; v1 bunu hesaba katmaz.
   - **`Tin Enchantment`:** Hasar alındığında kritik yükü `%5`'e sıfırlanır; v1 sabit tavan varsayımıyla aşırı ödüllendirme yapar.
   - **`Eridanus Armor`:** 10–12.5 sn'de bir 4 sınıf döngüsü tek-sınıf build'de yalnızca **%25 uptime** verirken 4-sınıf Multiclass'ta **~%100 uptime** verir.
   - **Minion i-frame Farkı:** `Local` i-frame minyonları (`Sanguine`, `Blade`, `Terraprisma`, `Stardust Cell`) slotla doğrusal ölçeklenirken `ID-Static` minyonlar (`Slime`, `Flinx`, `Imp`, `Spider`) aynı tipten kopyalandıkça ağır verim kaybı yaşar.
5. **Keyfi / Orantılı Eşya Puan Dağılımı:**  
   v1'de toplam puan eşyalara sabit ağırlık şablonlarıyla bölünür. Bu yüzden bir boss'ta ölümsüzlüğü tek başına sağlayan `Cross Necklace`'ın veya `Mutant` savaşında 1-HP kurtarma + `1.30x` Graze veren `Abominable Wand`'ın gerçek marjinal katkısı (`ΔSkor`) görünmez.
6. **Wiki Doğrulama Düzeltmesi (`Champion of Life`):**  
   v1'deki `boss-matrix.md` notunun aksine, `Champion of Life` düşük ham HP (~55k/110k/165k) + **~%90 taban DR** taşır; `Daybroken` ve `Celled`'e bağışık olsa da genel DoT'lar (`Orichalcum`, `Force of Earth`) %90 DR'yi deldiği için düşük HP havuzuna karşı **cezalandırılmak yerine ödüllendirilmelidir**.

---

## 2. v2 Nihai Puanlama Mimarisi — Neler MUTLAKA Eklenmeli? (Kesin Kararlar & Formüller)

v2 puanlama motoru tek bir doğrusal toplam yerine **5 katmanlı fiziksel-stratejik boru hattı** olarak çalışır:

```
[Katman 1: Hard Gates] ──(FAIL → Tavan/Ceza)──┐
         │ (PASS)                             ▼
[Katman 2: Hayatta Kalma & Facetank] ──► [Birleşik Kazanma Olasılığı & 0-100 Skor]
[Katman 3: Etkili DPS & TTK]         ──►        │
[Katman 4: Uptime, Mobilite & Margin]──►        ▼
                                         [Katman 5: Oto-Reforge + Ablation Eşya Puanı]
```

### Katman 1 — Sert Kısıt Kapıları (Hard Gates / Fail Checks)

Bir build ne kadar yüksek kağıt üstü statlara sahip olursa olsun, aşağıdaki fiziksel kapılardan birini geçemezse **Geçersiz (`INVALID`)** veya **Sert Tavan (`CAP <= 35.0`, kazanma olasılığı `P_win -> 0`)** olarak işaretlenir:

| Kapı (Gate) | Kesin Kural / Eşik | İhlal Sonucu |
| :--- | :--- | :--- |
| **1. İlerleme Kapısı (Progression Gate)** | Tüm silah, zırh, cephane ve aksesuarlar ilgili boss **öncesinde** elde edilebilir olmalı; `Normal/Expert`'te Eternity-only drop sayısı `= 0`. | `INVALID` (Build diskalifiye) |
| **2. Kesin Slot Kapısı** | Normal: `5/5`, Eternity: `5/6`, Masochist: `6/7`; `isRotationBuild=false` ise tam `1` ana silah; `Wizard Enchantment` sadece Hardmode + altında geçerli standart Enchantment varsa aktif. | `INVALID` (Build diskalifiye) |
| **3. Zaman Sınırı Kapısı (`TTK < T_limit`)** | `TTK = Boss_EHP / Effective_DPS` değeri boss'un sert süre sınırını aşamaz: <br>• **Gece Bossları (`540 sn`):** `EoC`, `Destroyer`, `Twins` (despawn); `Skeletron`, `Skeletron Prime`, `EoL` (şafak 1-shot). <br>• **Wall of Flesh:** Harita uzunluğu sınırı (`~112 sn` Small / **`~170.5 sn` Medium** / `~224 sn` Large). | `TTK >= T_limit` → `HARD FAIL` (Skor tavanı `<= 35.0`). <br>`TTK > 0.85 * T_limit` → Keskin risk cezası. |
| **4. Amaç / Kristal Kapısı (`Betsy`)** | `Betsy` (OOA T3 Wave 7) savaşında **Eternia Crystal HP** (`3,000` Classic / `6,000` Expert / `9,000` Master) `0`'a inerse oyuncu ölmeden savaş biter. | Düşük DPS / Cleave (`TTK > T_crystal_safe`) → `HARD FAIL` (Facetank anında elenir). |
| **5. Anti-Cheese & Hayatta Kalma Kapıları** | • **`Mutant` Desperation Fazı:** Boss `1 HP`'de ölümsüz kilitlenir; DPS ne kadar yüksek olursa olsun saf hayatta kalma/mikro-dodge eşiği (`Survival_Margin >= min_desp`) zorunludur.<br>• **Biyom/Arena Kilitleri:** `Plantera` (UG Jungle), `Queen Bee` (UG Jungle), `Duke Fishron` / `Banished Baron` (Ocean), `Golem` (Temple), `Cursed Coffin` (Piramit odası), `Abominationn` (daralan sınır), `Deerclops` (düz zemin + ışık). | Desperation hayatta kalma eşiği sağlanmazsa `P_win` sert düşer (Cam-Top ceza alır). |

---

### Katman 2 — Fiziksel Hayatta Kalma & Ölümsüzlük (Facetank) Modeli

#### 2.1. Kesin Hasar ve i-frame Formülleri
Terraria 1.4.4 / Fargo's Souls 2.0'da önce **Defense**, sonra **DR** uygulanır (`k_diff`: Classic `0.50`, Expert/Eternity `0.75`, Master/Masochist `1.00`):

$$\text{dmg\_taken}_{\text{avg}} = \max\!\left(1,\; \left\lfloor \left(\text{raw\_hit} - \lceil \text{Defense}_{\text{eff}} \times k_{\text{diff}} \rceil \right) \times (1 - \text{DR}_{\text{eff}}) \right\rfloor \right)$$

$$\text{dmg\_taken}_{\text{max}} = \max\!\left(1,\; \left\lfloor \left(1.15 \times \text{raw\_hit} - \lceil \text{Defense}_{\text{eff}} \times k_{\text{diff}} \rceil \right) \times (1 - \text{DR}_{\text{eff}}) \right\rfloor \right)$$

*(Not: `1.15x` tavan zar yalnızca **1-shot riski** ve **kesin 1-hasar ölümsüzlük eşiği** kontrolünde kullanılır; ortalama DPS hesabında `1.00x` beklenen değer kullanılır.)*

**i-frame Süresi (`iframe_sec` — 1.4.4 1-Hasar İstisnası Dahil):**
```python
if boss_has("defenseless") or boss_has("mutant_presence"):
    has_cross = False  # Defenseless & Mutant Presence i-frame uzatıcıları iptal eder

if dmg_taken == 1:
    iframe_sec = 0.67 if has_cross else 0.33   # 40 tick vs 20 tick! (1.5 vs 3.0 max DPS)
else:
    iframe_sec = 1.33 if has_cross else 0.67   # 80 tick vs 40 tick!
```

#### 2.2. Etkili Gelen DPS ve Net Sustain (HPS)
$$\text{max\_contact\_dps} = \frac{\text{dmg\_taken}_{\text{avg}}}{\text{iframe\_sec}} + \text{bypass\_dot\_dps}$$

$$\text{effective\_incoming\_dps} = \left(\frac{\text{dmg\_taken}_{\text{avg}}}{\text{iframe\_sec}}\right) \times \text{realistic\_hit\_rate} \times (1 - \text{eff\_dodge}) + \text{bypass\_dot\_dps}$$

$$\text{net\_sustain\_hps} = \left(\text{flat\_regen\_hps} \times m_{\text{regen}}\right) + \left(\text{potion\_hps} \times m_{\text{potion}}\right) + \left(\text{lifesteal\_hps} \times m_{\text{lifesteal}}\right)$$

* **Doğrulanmış Sustain Değerleri (Savaş İçi Hareketli):**
  * **Standart Arena Paketi:** `Campfire` (+0.5) + `Heart Lantern` (+1.0) + `Honey` (+1.0) + `Regen Potion` (+2.0) = **`+4.5 HP/s`**.
  * **Ekipman Regen:** `Band of Regen` / `Charm of Myths` (+1.0 HP/s, birikmez), `Palladium` (+2.0 HP/s darbe üstü), `Valhalla Knight's Breastplate` (+4.0 HP/s).
  * **İksir HPS:** `Greater Healing` (150 HP → `2.50 HP/s`, `Charm of Myths` 45 sn CD ile `3.33 HP/s`), `Super Healing` (200 HP → `3.33 HP/s`, `45 sn` ile `4.44 HP/s`). `Hallowed Enchantment` bunu `1.40x–1.70x` (10 sn HoT + mermi itme) ile çarpar.
  * **Canlandırma (`Revive_EHP`):** `Fossil` (+50 HP, 5 dk CD), `Spectre` (+100 HP + 5 sn dokunulmaz hayalet), `Abominable Wand` (ölümcül darbede **1 HP hayatta kalma** + 5 sn DoT bağışıklığı + %100 HP'de sıfırlanma).
* **Boss Debuff Maskeleri (`m_regen`, `m_potion`, `m_lifesteal`, `eff_def`, `eff_dr`, `eff_dodge`):**
  * `Moon Bite`: `m_lifesteal = 0` (regen ve iksir etkilenmez).
  * `Mutant Nibble` (`Betsy` / Eternity): `m_regen = 0`, `m_potion = 0`, `m_lifesteal = 0` (**%100 iyileşme karartması**).
  * `Abominable Presence` & `Abominable Fang`: `-20 Def` (`Abom Wand` bağışık değilse), `-15% DR`, `eff_dodge = 0`, `m_lifesteal = 0`, `m_regen = 0`, `bypass_dot_dps = 20 HP/s` (hareketli).
  * `Mutant Presence` (Eternity P2 `%60` / Masochist `%100`) & `Mutant Fang`: `eff_def *= 0.50`, `eff_dr *= 0.50`, `eff_dodge = 0`, `m_lifesteal = 0`, `m_regen <= 0.15`, Soul toggle'ları kapalı, Max HP erimesi (`-20%+`) ve ağır `bypass_dot_dps`.
  * `Neurotoxin` (Eternity Plantera): `bypass_dot_dps = 80–100 HP/s` (anında facetank kırıcı).
  * `Oceanic Maul` (Duke Fishron / Banished Baron): `-30 Def`, `-30% DR`, biriken Max HP erimesi.
  * `Defenseless`: `-30 Def`, `DR = 0`, `Cross Necklace` / `Beetle Shell` / `Cobalt Shield` iptal.
  * `Curse of the Moon`: `-10 Def`, `-10% DR`, `bypass_dot_dps = 12 HP/s`.

#### 2.3. Ölümsüzlük / Facetank Rejimi (Immortality Regime Override)
Bir build şu **4 koşulun tamamını** sağladığında **Ölümsüzlük Rejimi** tetiklenir:
1. `dmg_taken_max <= 2` *(tavan vuruşta bile en fazla 1–2 hasar)*,
2. `net_sustain_hps >= max_contact_dps` *(hiç kaçmadan sürekli temas hasarı + DoT yenilense bile net HP akışı pozitif)*,
3. Boss'ta **Facetank Kırıcı Debuff YOK** (`Defenseless`, `Oceanic Maul`, `Neurotoxin`, `Mutant Nibble`, `Abominable Fang/Presence`, `Mutant Presence/Fang` yok),
4. **Katman 1 Hard Gate GEÇİLDİ** (Zaman sınırı yok veya `TTK <= 0.70 * T_limit`; `Betsy` kristal kaybı yok; Desperation 1-HP fazı yok).

**Etki:** Bu rejimde `Win_Probability ≈ 0.995` (~%100) olarak sabitlenir. `Survival_Score = 100` olur ve v1'deki gibi düşük `Burst` puanı yüzünden Cam-Top'a yenilmesi engellenir. İki ölümsüz build karşılaştırılırsa yalnızca o zaman daha hızlı `TTK` (daha yüksek DPS) kazananı belirler!

---

### Katman 3 — Gerçekçi Etkili DPS & TTK (Time-To-Kill) Modeli

Her build'in gerçek savaş DPS'i tek bir formülde hesaplanır:

$$\text{Effective\_DPS} = \text{Base\_Weapon\_DPS} \times M_{\text{add}} \times M_{\text{crit}} \times M_{\text{pen}} \times M_{\text{mult}} \times M_{\text{class}} \times M_{\text{boss}} \times U_{\text{uptime}} + \text{Free\_Minion\_DPS} + \text{DoT\_DPS}$$

* **Toplamsal Hasar (`M_add`):** `1 + sum(damage_bonuses + reforge_menacing)`.
* **Gerçekçi Kritik Çarpanı (`M_crit`):** `1 + min(1.0, E[crit_chance])` *(Summoner'da yalnızca Whip-Tag crit: `Morning Star +5%`, `Kaleidoscope +10%` stacklenir)*.
  * **`Tin Enchantment` Reset-on-Hit Beklentisi:** Hasar alındığında `%5`'e sıfırlandığı için tavan yerine `realistic_hit_rate`'e bağlı beklenen değer `E[crit_tin]` kullanılır (yüksek dodge/düşük hit-rate build'de değerli, sık darbe yiyen tankta zayıf).
* **Zırh Delme / Savunma Kırma (`M_pen`):** Düşman savunması her zorlukta **`0.50x`**:
  $$\text{DmgDealt} = \max\!\left(1,\; \text{RawHit} - \lceil \max(0,\; \text{BossDef} - \text{ArmorPen} - \text{DefShred}) \times 0.50 \rceil \right)$$
  *(Kaynaklar: `Shark Tooth/Stinger` +5, `Queen's Stinger` +10, `Sharpening Station` +12, `Ichor` -15, `Betsy's Curse` -40 [Ichor ile **-55 Def** = +27.5 düz hasar/vuruş], `Gaia Attack Mode` +20 Armor Pen / +30% dmg / +15% crit.)*
* **Çarpımsal Güçlendiriciler (`M_mult`):**
  * **`Graze`:** `Sparkling Adoration` (tavan `1.25x`), `Abominable Wand` (`1.30x`, 2x dolum), `Mutant Eye` (+%25 tavan) — **hasar alınca sıfırlandığı** için `1 + (cap - 1) * graze_uptime(hit_rate)` olarak modellenir.
  * **`Silver Enchantment` Parry (`Striking Moment`):** Yalnızca yavaş yüksek tekil vuruşlu silahlarda anlamlı beceri-tavanlı bonus (`4x–5x` sonraki vuruş); hızlı mermi spam silahlarında ihmal edilir.
  * **`Eridanus Armor` Döngüsü:** 10–12.5 sn'de 4 sınıf (+70% dmg, +30% crit, +30% hız) → 4-sınıf Multiclass `~1.00` uptime, tek sınıf **`0.25`** uptime!
* **Sınıf Vergisi (`M_class`):**
  * **Mage `Mana Sickness`:** Sürekli mana iksiri kullanan Magic build'lerde `M_class = 0.82 – 0.875` (ortalama **-%12.5 ile -%18** DPS vergisi; `Mana Flower` + yüksek mana tüketimli silahlarda zorunlu).
  * **Summoner `Whip-Tag` & Minion i-frame:** Çoklu benzersiz kırbaç tag'leri toplamsal düz hasar ekler (`Firecracker` yüksek tekil vuruşlu minyonlarda patlama çarpanı verir). `Local` i-frame minyonları (`Sanguine`, `Blade`, `Terraprisma`, `Stardust Cell`) slotla `1.0x` doğrusal ölçeklenirken aynı tipte `ID-Static` minyonlar azalan verim (`~0.65x`) alır. Diğer sınıfların ücretsiz `1–2` minion + `1` sentry katkısı `Free_Minion_DPS` olarak eklenir.
* **Boss Saldırı Kapıları (`M_boss`):**
  * `Moon Lord` (`Nullification Curse`): 1 sınıf → `0.25x` (faz 2'de daha sert), 2 sınıf → `0.50x`, 3 sınıf → `0.75x`, 4 sınıf → `1.00x`; ayrıca düşük Burst build'lere `Moon Leech Clot` (+1,000 HP iyileşme) cezası.
  * `Queen Slime` (**%75 DR** minyonlar yaşarken) & `Champion of Shadow` (**%100 bağışıklık** küreler yaşarken): AoE/Pierce eksikse ağır `M_boss` cezası.
  * `Champion of Life` (**~%90 taban DR**, düşük HP): Doğrudan silah hasarı `0.10x` ile çarpılırken `Daybroken`/`Celled` dışındaki genel DoT'lar (`Orichalcum`, `Force of Earth`) DR'yi delerek tam değer kazanır!
  * `Champion of Spirit` (Hallowed Yansıtma): Kontrolsüz güdümlü mermiler öz-hasar riski ve uptime kaybı alır; minyonlar ve ateş disiplini ödüllendirilir.
  * `Champion of Earth` (yumruk bloklaması → delici/minyon avantajı), `Champion of Terra` (kafa odaklı güdüm avantajı), `Golem` (Eternity `%10 DR`), `Masochist` (`0.90x` konservatif düşman DR).

---

### Katman 4 — Uptime, Mobilite & Hata Payı (Skill-Margin)

Ölümsüzlük (Facetank) rejimi mümkün olmadığında bir build'in savaşı kazanmasını belirleyen şey **Zaman-İçinde-Hayatta-Kalma Oranı (Survival Ratio)** ve **Beceri Hata Payıdır (Skill-Margin)**:

$$\text{Time\_To\_Die (TTD)} = \frac{\text{Max\_HP} + \text{Revive\_EHP}}{\max\!\left(0.1,\; \text{effective\_incoming\_dps} - \text{net\_sustain\_hps}\right)}$$

$$\text{Survival\_Margin} = \frac{\text{TTD}}{\text{TTK}}$$

* `Survival_Margin > 1.0` → Oyuncu boss'u ölmeden önce ortalama olarak kesebilir; değer `1.5–3.0+` bandına çıktıkça hata payı (ve `Win_Probability`) hızla `%95+` seviyesine oturur.
* **Mobilite, Hitbox ve Aktif Kaçış Çarpanları (`realistic_hit_rate` & `U_uptime`):**
  * **`Precision Seal` (`1×1` piksel hitbox):** Bullet-hell boss'larında (`Deviantt`, `EoL`, `Abominationn`, `Mutant`) `realistic_hit_rate`'i doğrudan **%35–%45** düşürerek devasa gerçek EHP kazandırır.
  * **`Betsy's Heart` (Aktif i-frame Dash):** Pasif RNG dodge'ların kapatıldığı (`Abominable/Mutant Presence`, `Skeletron Prime`) savaşlarda bile çalışan aktif kaçış + `-40 Def` (`Betsy's Curse`) uygular.
  * **Güdüm (`Homing`) & Menzil:** Yüksek hareketli boss'larda (`Twins`, `Duke Fishron`, `EoL`, `Mutant`) hedef kaçırmayı azaltarak `U_uptime`'ı `0.60`'tan `0.90+`'a çıkarır.
  * **Knockback Bağışıklığı (`kb_immunity`):** `Defenseless` yoksa kombo-kilitlenmeyi önler.
  * **`Champion of Timber` İstisnası:** Faz 2 saldırı hızı oyuncu hareket hızıyla ölçeklendiği için aşırı hız (`excess_speed`) ödüllendirilmez, kontrollü hız ödüllendirilir.

#### Nihai `0–100` Skor Birleşimi (Katman 1–4)
$$\text{Raw\_Score} = \begin{cases} 92.0 + 8.0 \times \text{TTK\_Efficiency} & \text{eğer Ölümsüzlük Rejimi (Katman 2.3) aktifse} \\ \min\!\left(35.0,\; \text{Base\_Score}\right) & \text{eğer Katman 1 Hard Gate = FAIL ise} \\ 100 \times \left(0.50 \cdot P_{\text{win}}(\text{Survival\_Margin}) + 0.30 \cdot S_{\text{TTK}} + 0.20 \cdot S_{\text{SkillMargin}}\right) & \text{normal savaş rejimi} \end{cases}$$

*(Burada `P_win` lojistik/sigmoid bir kazanma olasılığı eğrisidir; `Survival_Margin < 0.8` olduğunda sert düşer, `> 2.0` olduğunda doyuma ulaşır. `S_TTK` boss'un hedef öldürme süresine göre hız puanı, `S_SkillMargin` ise tek-darbe güvenliği (`hits_to_die`), revive ve kullanım kolaylığıdır.)*

---

### Katman 5 — Otomatik Reforge & Eşya Katkı (Ablation / Marginal Contribution) Hesabı

1. **Otomatik Reforge Optimizasyonu (Grid Search):**  
   v1'de reforge elle metin olarak yazılıyordu (`Warding`, `Lucky`, `Menacing`). v2, her `(build, boss, zorluk)` üçlüsü için mevcut slot sayısında (`5`, `6` veya `7`) tüm `Warding / Lucky / Menacing` dağılımlarını otomatik tarar:
   - Eğer `+20/+24/+28 Def` (`Warding`) build'i **1-Hasar Ölümsüzlük Eşiği**ne sokuyorsa motor otomatik olarak tam `Warding` seçer.
   - `Mutant Presence` (`Def ×0.5`) altında `Warding` verimsizleşiyorsa motor otomatik olarak `Lucky` (kritik `%100`'e kadar) + `Menacing` kombinasyonunu seçer.
2. **Gerçek Marjinal Eşya Katkısı (Leave-One-Out Ablation):**  
   Her eşyanın puanı artık sabit yüzdeyle bölünmez; **eşya çıkarıldığında (veya o aşamanın nötr taban eşyasıyla değiştirildiğinde) v2 skorunun ne kadar düştüğü (`ΔScore_i`)** ölçülür:
   $$\Delta_i = \max\!\left(0.5,\; \text{Score}(\text{Build}) - \text{Score}(\text{Build} \setminus \{i\})\right)$$
   $$\text{ItemPoints}_i = \text{TotalScore} \times \frac{\Delta_i}{\sum_j \Delta_j}$$
   * **Sinerji Örneği:** `Wizard Enchantment` çıkarıldığında altındaki Enchantment Force seviyesinden düşeceği için `Δ_wizard` doğrudan bu Force yükseltmesinin gerçek skor farkını yansıtır. `Cross Necklace` çıkarıldığında ölümsüzlük bozuluyorsa o eşya hak ettiği yüksek marjinal puanı alır; `Defenseless` boss'unda ise puanı dibe iner. Üstelik `sum(ItemPoints_i) === TotalScore` garantisi %100 korunur!

---

## 3. Neler EKLENMEMELİ? (Gürültü / Dışarıda Bırakılanlar)

Modeli aşırı karmaşıklaştıran ancak gerçek build kararını iyileştirmeyen (gürültü/overfitting yaratan) şu mekanikler **kesin olarak dışarıda bırakılır**:

| Dışarıda Bırakılan Mekanik | Neden Eklenmemeli? |
| :--- | :--- |
| **Vuruş Başına `±15%` Hasar Zarı & Kritik Seri Varyansı** | Uzun boss savaşında merkezî limit teoremiyle `1.00x` beklenen değere yakınsar. `1.15x` tavanı yalnızca 1-shot ve 1-hasar ölümsüzlük kapısında kullanılır. |
| **`Luck` (Şans) İstatistiği** | Hasar/kritik dağılımındaki etkisi `< %1–2` bandındadır; aksesuar/iksir kararını değiştirmez. |
| **Doğal `RT` Regen Hızlanma Eğrisi** | Her darbede `0`'a sıfırlandığı için aktif boss savaşında ve facetank'te ihmal edilebilir; yalnızca sabit savaş-içi `flat_regen` modellenir. |
| **`Shiny Stone` AFK Regen Eğrisi** | Hareket veya saldırı anında kesilir; aktif boss DPS/kaçış döngüsünde geçerli değildir. |
| **Aktif Kalkan Parry'sinin Pasif EHP Sayılması** | `Brand of the Inferno` / `Sergeant United Shield` / `Silver Enchantment` (0.33 sn pencere) tamamen oyuncu refleksine bağlıdır; pasif hayatta kalma garantisi olarak puanlanamaz. |
| **Kare-Kare (Frame-by-Frame) Graze / Mermi Geometrisi** | Simülasyon maliyeti aşırıdır; `Precision Seal` ve mobilite kademesine bağlı kalibre edilmiş `graze_uptime` katsayısı aynı karar doğruluğunu verir. |
| **Dünya Oluşumu / Hava Durumu / Gece-Gündüz RNG'si** | Oyuncu kontrolü dışındaki çevresel varyanslardır (yalnızca sert biyom/zaman kapıları Katman 1'de tutulur). |
| **Kozmetik / QoL Toggle'ları & Yamalanmış Pixel/Hoik Cheese'leri** | Gerçek savaş performansını etkilemez veya Eternity anti-cheese tarafından kapatılmıştır. |

---

## 4. 3 Somut Sayısal Örnek (v1 vs v2 Karşılaştırması)

### Örnek A: Zaman Sınırsız 40-Hasarlı Boss'ta Facetank vs Cam-Top
* **Senaryo:** Pre-HM, zaman sınırı ve facetank-kırıcı debuff'ı olmayan 40 ham hasarlı boss (örn. Expert/Eternity `King Slime` veya biyom içi `Queen Bee` erken faz, `k_diff = 0.75`, `RawHit = 40`, `MaxRoll = 46`).
* **Build 1 — `40+ Def + Arena Regen Facetank`** (`54 Def` w/ Warding → `ceil(54 × 0.75) = 41` engel; `40 - 41 → 1 dmg/vuruş`, `Cross Necklace` olmadan `iframe = 0.33 sn` → max temas intake = **`3.0 HP/s`**. Arena paketi `+4.5 HP/s` + Lesser/Healing Potion `1.67 HP/s` = **`6.17 HP/s` net sustain**; düşük DPS).
* **Build 2 — `Cam-Top (Glass Cannon)`** (`18 Def` → `40 - 14 = 26 dmg/vuruş`, `iframe = 0.67 sn`, `realistic_hit_rate = 0.30` → `11.6 HP/s` gelen DPS; `6.17 HP/s` sustain → net HP kaybı `-5.4 HP/s`, hata yaparsa ölür; çok yüksek Burst DPS).

| Metrik / Motor | Build 1: Facetank (1-Dmg Ölümsüz) | Build 2: Cam-Top (Glass Cannon) | Kazanan |
| :--- | :---: | :---: | :--- |
| **v1 Doğrusal Skor** | `def_dr: 10.0`, `sustain: 9.0`, `burst: 4.5`, `mobility: 5.5` → **74.2 / 100** | `def_dr: 5.2`, `sustain: 5.5`, `burst: 9.6`, `mobility: 8.8` → **81.5 / 100** | ❌ **Cam-Top** *(v1 ölümsüzlüğü göremez!)* |
| **v2 Fiziksel Analiz** | `dmg_taken = 1`, `sustain (6.17) > max_contact (3.0)`, Hard Gate = PASS → **Ölümsüzlük Rejimi (`P_win = %99.5`)** | `TTD = 74 sn`, `TTK = 48 sn`, `Survival_Margin = 1.54` (`P_win = %78`) | ✅ **Facetank** |
| **v2 Nihai Skor** | **95.4 / 100** *(Ölümsüzlük tabanı + TTK hızı)* | **82.1 / 100** | ✅ **Facetank (+13.3 puan farkla #1)** |

---

### Örnek B: Zaman Sınırlı Gece Boss'u (`The Twins`) / Kristal Savunmalı `Betsy`
* **Senaryo:** Hardmode Eternity **`Betsy`** (`RawHit = 168 × 1.35 ≈ 227`, **Eternia Crystal `6,000 HP`**, **`Mutant Nibble` = %100 iyileşme karartması**). *(Aynı mantık `540 sn` şafak sınırı olan `Skeletron` / `The Twins` için de geçerlidir.)*
* **Build 1 — `Saf Savunma Tank`:** Yüksek Defense/DR (`Beetle Shell` + `Warding`), düşük DPS (`Effective_DPS = 420`, `TTK = 185 sn`).
* **Build 2 — `Yüksek DPS + Betsy's Curse/Ichor + Mobilite`:** Orta Defense (`Shroomite` / `Spooky` + `Lucky/Menacing`), çok yüksek DPS (`Effective_DPS = 2,150`, `TTK = 36 sn`, yüksek cleave/kristal koruması).

| Metrik / Motor | Build 1: Saf Savunma Tank | Build 2: Yüksek DPS + Mobilite | Kazanan |
| :--- | :---: | :---: | :--- |
| **v1 Doğrusal Skor** | Yüksek `def_dr` + `sustain` ile **79.8 / 100** *(kristal kaybı ve Mutant Nibble karartması zayıf yansır)* | **86.4 / 100** *(fark yalnızca +6.6 puan, tank hâlâ "iyi" görünür)* | ⚠️ DPS (yanıltıcı küçük fark) |
| **v2 Fiziksel Analiz** | `Mutant Nibble` → `net_sustain_hps = 0` (Ölümsüzlük KAPALI) + **Katman 1 Kristal Kapısı = FAIL** (`TTK 185 sn` boyunca kristal düşer!) | **Katman 1 PASS** (`TTK = 36 sn`, kristal güvenle korunur), `Survival_Margin = 2.15` | ✅ **Yüksek DPS** |
| **v2 Nihai Skor** | **34.0 / 100 (`HARD FAIL: Kristal Kaybı`)** | **91.8 / 100** | ✅ **Yüksek DPS (+57.8 puan farkla #1)** |

---

### Örnek C: `Mutant` (Eternity Faz 2 / Masochist Tüm Savaş)
* **Senaryo:** Masochist **`Mutant`** (`k_diff = 1.00`, `Mutant Presence` savaşın **%100'ünde** aktif: `Def ×0.50`, `DR ×0.50`, `Dodge = 0`, `Lifesteal = 0`, Soul toggle'ları kapalı + `Mutant Fang` bypass-DoT & Max HP erimesi + **Desperation 1-HP hayatta kalma fazı**).
* **Build 1 — `Klasik Warding Tank / Lifesteal`** (`160 Def` + `%40 DR` + tam `Warding` `+28 Def` + lifesteal ağırlıklı): `Mutant Presence` sonrası efektif savunma `(188 × 0.5) = 94 Def`, efektif DR `%20`, lifesteal **`0`**, `Cross Necklace` iptal. Devasa `450+` ham darbelere karşı `dmg_taken ≈ 285` (2–3 vuruşta ölüm), düşük DPS yüzünden savaş uzar.
* **Build 2 — `Styx Armor + Abominable Wand + Precision Seal + Lucky/Menacing Burst`:** `Abominable Wand` (`1.30x` çarpımsal Graze + **1-HP ölüm kurtarma**), `Precision Seal` (`1×1` hitbox → `realistic_hit_rate` **%40 azalır**), `Betsy's Heart` aktif i-frame dash, `Lucky/Menacing` ile kritik `%100` ve kısa `TTK`.

| Metrik / Motor | Build 1: Klasik Warding Tank / Lifesteal | Build 2: Styx + Abom Wand + Precision Seal | Kazanan |
| :--- | :---: | :---: | :--- |
| **v1 Doğrusal Skor** | Lifesteal ve toggle cezaları sınırlı kalır → **76.5 / 100** | **93.2 / 100** | ⚠️ Styx/Graze (fark gerçekçi değil) |
| **v2 Fiziksel Analiz** | `Def/DR ×0.5`, `Lifesteal = 0`, `TTD = 28 sn`, `TTK = 145 sn` → `Survival_Margin = 0.19` (**Desperation Fazında çöküş**) | `1×1` hitbox + `1-HP Revive` + `1.30x` Graze → `TTD = 112 sn`, `TTK = 62 sn` → `Survival_Margin = 1.81` (**Desperation PASS**) | ✅ **Styx + Graze + Revive** |
| **v2 Nihai Skor** | **41.2 / 100** *(Tank/Warding çöküşü net görünür)* | **96.1 / 100** *(Oto-Reforge: `Lucky/Menacing`; Ablation'da `Abom Wand` & `Precision Seal` en yüksek Δ puanı alır)* | ✅ **Styx + Graze + Revive (+54.9 puan farkla #1)** |

---

## 5. Uygulama Onayı İçin Özet Karar Listesi

Onayınızla birlikte v2 motoruna geçerken şu 5 değişiklik uygulanacaktır:
1. **Katman 1 Hard Gates** tüm 35 boss'a (`time_limit_sec`, `crystal_hp`, `desperation_gate`, `facetank_breakers`) tanımlanacak.
2. **Katman 2 Fiziksel Hayatta Kalma + Ölümsüzlük Rejimi** (`1-dmg 20/40-tick i-frame`, `net_sustain_hps`, boss debuff maskeleri, `Revive_EHP`) uygulanacak.
3. **Katman 3 Gerçekçi DPS/TTK** (`Mana Sickness`, `Tin` reset beklentisi, `Eridanus` 4-sınıf uptime, `Local` vs `ID-Static` minion, `Champion of Life` %90 DR + DoT bypass düzeltmesi) eklenecek.
4. **Katman 4 Skill-Margin (`TTD / TTK`)** ve `Precision Seal` / `Betsy's Heart` hit-rate modeli birleştirilecek.
5. **Katman 5 Otomatik Reforge Optimizasyonu + Leave-One-Out Ablation** ile her eşyanın gerçek marjinal puanı (`sum === total`) hesaplanacak.
