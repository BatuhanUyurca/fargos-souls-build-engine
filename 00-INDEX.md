# Terraria Fargo's Souls 2.0 (*Returnal*) — Tam Sistemler & OP Meta Build Rehberi

> **Kapsam:** Saf **Fargo's Souls Mod 2.0 (*Returnal*) + Fargo's Mutant Mod** (Calamity veya başka büyük içerik modu olmadan).  
> **Oynayış Tarzı:** **Multiclass / En OP Meta** (her boss öncesi o aşamadaki en kırık sınıf, silah ve Enchantment/Soul sinerjisi).  
> **Zorluklar:** Her rehberde **Classic (Normal)**, **Expert**, **Eternity Mode** ve **Masochist Mode** ayrı ayrı modellenmiştir.

---

## Dosya Haritası

1. **[01-Sistemler-ve-Zorluklar.md](./01-Sistemler-ve-Zorluklar.md)**
   - **Vanilla'dan farklar, önem sırasına göre** (Terraria'yı biliyorsan önce burayı oku)
   - Fargo's Souls 2.0 (*Returnal*) ile değişen her şey (13 boss rework, 2.0 DR azalan verim eğrisi, `Enchanted Tree`, 2.0 Reforge & Silah Nerf/Unnerf tablosu)
   - **Classic vs Expert vs Eternity vs Masochist** detaylı karşılaştırma ve kesin slot sınırları (`5/5`, `5/6`, `5/6/7`, `6/7/8` — Post-Cultist `Mutant's Pact` dahil)
   - Enchantment → Force → Soul → **Soul of Eternity** tam craft ağacı
   - `Wizard Enchantment` erken Force hilesi (2.0 gerçek `Tin`/`Adamantite`/`Hallowed` etkileri), **Graze**, **Parry**, **Soul Toggles**
   - Fargo's Mutant Mod QoL (30'lu sonsuz iksir, `Instabridge`, NPC'ler, `Squirrel` kopya dükkânı)
2. **[02-Pre-Hardmode-Buildler.md](./02-Pre-Hardmode-Buildler.md)**
   - Trojan Squirrel → King Slime → Eye of Cthulhu → Cursed Coffin → EoW/BoC → Queen Bee → Skeletron → Deerclops → **Deviantt (2.0 Rework)** → Wall of Flesh
   - Her boss öncesi v6 motorunun hesapladığı #1 OP build, kritik Eternity drop'ları (`Deer Sinew`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`) ve 4 zorluk ayarı
3. **[03-Hardmode-Buildler.md](./03-Hardmode-Buildler.md)**
   - Queen Slime → Banished Baron → Mech Bosslar (Optimal sıra: Destroyer → Skeletron Prime → The Twins) → Lifelight → Plantera → Golem → Betsy → Duke Fishron → Empress of Light → Lunatic Cultist (`Mutant's Pact`!) → Moon Lord
   - 2.0 `Wizard Enchantment` sinerjileri (`Adamantite` +%33 atış hızı, `Tin` %35 kritik tavanı, `Hallowed` +%15 heal/+150 overheal, `Spectre`), Moon Lord'un sınıf çağrısına (+%75 hasar) uyan karma rotasyon
4. **[04-Post-Moon-Lord-Buildler.md](./04-Post-Moon-Lord-Buildler.md)**
   - `Luminite Omniforge` açılışı → **8 Champion** (Pre-Abom Eternity'de `Zenith` cezalıdır, çoğunda `Terrarian` öne geçer) → **Eridanus** → **Abominationn** → **Mutant** (2.0 `Mutant Presence` & `Mutant Fang`) → **Soul of Eternity**
5. **[05-Puanlama-Sistemi-ve-En-Yuksek-Puanli-Buildler.md](./05-Puanlama-Sistemi-ve-En-Yuksek-Puanli-Buildler.md)**
   - **v6 gerçek-stat motoru** (gerçek silah/zırh/aksesuar statlarından dinamik DPS & EHP, 2.0 DR azalan verim, 5 reforge otomasyonu) ([score_builds.py](./data/score_builds.py))
   - **35 boss × 5 sınıf × 4 zorluk = 700 değerlendirme** için ağırlık profilleri, sayısal puan karşılaştırması ve **#1 En Yüksek Puanlı OP Build** reçeteleri
   - Her boss için **Kolaylık** notu, **En rahat** build, kısa taktikler ve **Kestikten sonra** yapılacaklar

---

## Başlamadan Önce Hızlı Kontrol Listesi

- **Zorluk Seçimi Önerisi:**
  - İlk kez Fargo's oynuyorsan kesinlikle **Expert Dünya + Eternity Mode** (`Mutant's Gift` ile aktif edilir) aç. Classic/Expert (Eternity kapalı) modda Eternity boss drop'ları, `Mutant's Pact` ve `Soul of Eternity` kapalıdır.
  - **Masochist Mode** (Master Dünya + Eternity) +1 Master aksesuar slotu verir (`6/7/8`), ama hasar ve bullet-hell acımasızdır.
- **Önerilen QoL Modları (İçeriği bozmadan):** `Recipe Browser`, `Boss Checklist`, `Magic Storage`, `Fargo's Mutant Mod` (zorunlu), `Fargo's Best of Both Worlds` (isteğe bağlı, hem Corruption hem Crimson).
- **Başlangıç İstasyonu:** `DevianttStarterBag` içinden çıkan **`Enchanted Tree`** tüm Pre-HM ve HM Enchantment'ların tek üretim istasyonudur.
- **Mutant Mod Ayarı:** 30 adet aynı iksiri envanterde veya **Piggy Bank**'te tuttuğunda **sonsuz buff** verir. Her boss öncesi iksir basmakla uğraşma, 30'layıp Piggy Bank'e at!
- **Config İpucu:** Fargo's ayarlarından **Translucent Projectiles** (yarı saydam mermiler) seçeneğini aç; özellikle Hardmode sonrası bullet-hell bosslarda kendi mermilerin yüzünden boss saldırılarını kaçırmazsın.
- **Oyun İçi Rehber:** Deviantt NPC'sinden `Eternity Advisor` al; bulunduğun aşamadaki önerilen itemleri canlı gösterir.
