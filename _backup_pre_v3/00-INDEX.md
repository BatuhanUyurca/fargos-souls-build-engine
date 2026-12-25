# Terraria Fargo's Souls 2.0 (*Returnal*) — Tam Sistemler & OP Meta Build Rehberi

> **Kapsam:** Saf **Fargo's Souls Mod 2.0 (*Returnal*) + Fargo's Mutant Mod** (Calamity veya başka büyük içerik modu olmadan).  
> **Oynayış Tarzı:** **Multiclass / En OP Meta** (her boss öncesi o aşamadaki en kırık sınıf, silah ve Enchantment/Soul sinerjisi).  
> **Zorluklar:** Her rehberde **Normal/Expert**, **Eternity Mode** ve **Masochist Mode** ayrı ayrı karşılaştırılmıştır.

---

## Dosya Haritası

1. **[01-Sistemler-ve-Zorluklar.md](./01-Sistemler-ve-Zorluklar.md)**
   - Fargo's Souls 2.0 (*Returnal*) ile değişen her şey (13 boss rework, debuff temizliği, Squirrel Workshop, yeni silah/zırhlar)
   - **Normal/Expert vs Eternity vs Masochist** detaylı karşılaştırma
   - Enchantment → Force → Soul → **Soul of Eternity** tam craft ağacı
   - `Wizard Enchantment` erken Force hilesi, **Graze**, **Parry**, **Soul Toggles**
   - Fargo's Mutant Mod QoL (30'lu sonsuz iksir, `Instabridge`, NPC'ler, `Squirrel` kopya dükkânı)
2. **[02-Pre-Hardmode-Buildler.md](./02-Pre-Hardmode-Buildler.md)**
   - Trojan Squirrel → King Slime → Eye of Cthulhu → Cursed Coffin → EoW/BoC → Queen Bee → Skeletron → Deerclops → **Deviantt (2.0 Rework)** → Wall of Flesh
   - Her boss öncesi en OP build, kritik Eternity drop'ları (`Deer Sinew`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`) ve 3 zorluk ayarı
3. **[03-Hardmode-Buildler.md](./03-Hardmode-Buildler.md)**
   - Queen Slime → Banished Baron → Mech Bosslar (Optimal sıra: Destroyer → Skeletron Prime → The Twins) → Lifelight → Plantera → Golem → Betsy → Duke Fishron → Empress of Light → Lunatic Cultist → Moon Lord
   - `Wizard Enchantment` + `Tin`/`Adamantite`/`Hallowed` kırık sinerjileri, `Gaia Armor` ve Moon Lord'un sınıf kilidine karşı gerçek Multiclass rotasyonu
4. **[04-Post-Moon-Lord-Buildler.md](./04-Post-Moon-Lord-Buildler.md)**
   - `Crucible of the Cosmos` açılışı → **8 Champion** (kolaydan zora ideal sıra) → **Eridanus** → **Abominationn** → **Mutant** (Eternity vs Masochist) → **Soul of Eternity**
5. **[05-Puanlama-Sistemi-ve-En-Yuksek-Puanli-Buildler.md](./05-Puanlama-Sistemi-ve-En-Yuksek-Puanli-Buildler.md)**
   - Doğrulanmış **Savunma / DR / Dodge / I-Frame / Parry / Graze / Reforge** matematiksel formülleri ve 8 eksenli 100 puanlık değerlendirme sistemi ([score_builds.py](./data/score_builds.py))
   - **35 bossun tamamı** için zayıflık/güçlülük ağırlık profilleri, 3 rakip build'in **Normal/Expert vs Eternity vs Masochist** sayısal puan karşılaştırması ve **#1 En Yüksek Puanlı OP Build** reçeteleri

---

## Başlamadan Önce Hızlı Kontrol Listesi

- **Zorluk Seçimi Önerisi:**
  - İlk kez Fargo's oynuyorsan kesinlikle **Expert Dünya + Eternity Mode** (`Mutant's Gift` ile aktif edilir) aç. Normal/Expert (Eternity kapalı) modda Eternity boss drop'ları ve `Soul of Eternity` kapalıdır.
  - **Masochist Mode** (Master Dünya + Eternity) normalde Eternity Mutant'ı yendikten sonra açılır; +1 Master aksesuar slotu verir ama hasar ve bullet-hell acımasızdır.
- **Önerilen QoL Modları (İçeriği bozmadan):** `Recipe Browser`, `Boss Checklist`, `Magic Storage`, `Fargo's Mutant Mod` (zorunlu), `Fargo's Best of Both Worlds` (isteğe bağlı, hem Corruption hem Crimson).
- **Mutant Mod Ayarı:** 30 adet aynı iksiri envanterde veya **Piggy Bank**'te tuttuğunda **sonsuz buff** verir. Her boss öncesi iksir basmakla uğraşma, 30'layıp Piggy Bank'e at!
- **Config İpucu:** Fargo's ayarlarından **Translucent Projectiles** (yarı saydam mermiler) seçeneğini aç; özellikle Hardmode sonrası bullet-hell bosslarda kendi mermilerin yüzünden boss saldırılarını kaçırmazsın.
- **Oyun İçi Rehber:** Deviantt NPC'sinden `Eternity Advisor` al; bulunduğun aşamadaki önerilen itemleri canlı gösterir.
