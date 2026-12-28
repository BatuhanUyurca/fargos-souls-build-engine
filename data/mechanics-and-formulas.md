# Fargo's Souls Mod 2.0 (*Returnal*): Savaş Mekanikleri ve Formüller

> Kaynaklar: **KOD** = [FargosSoulsMod `2.0` dalı](https://github.com/Fargo-Team/FargosSoulsMod/tree/7d8653d009d03c83a36133ddb79130ef495935e7), **OYUN** = kurulu tModLoader 1.4.4.9 dosyasından okunan değer. Koddan okunamayan her şey **TAHMİN** ya da **DOĞRULANMADI** diye yazılır. Enchantment tablosu [01](../01-Sistemler-ve-Zorluklar.md) dosyasındadır.

## 1. Alınan hasar

Önce savunma düşülür, sonra DR uygulanır; en az 1 hasar alınır:

`alınan = max(1, floor((ham − ceil(Defense × k)) × (1 − DR)))`

| Zorluk | k | Aksesuar slotu (Pre-HM / HM / Cultist sonrası) |
| :--- | :-: | :-: |
| Classic | 0.50 | 5 / 5 / 5 |
| Expert | 0.75 | 5 / 6 / 6 |
| Eternity | 0.75 | 5 / 6 / 7 |
| Masochist | 1.00 | 6 / 7 / 8 |

Son slot `Mutant's Pact` slotudur ve yalnız Enchantment/Force/Soul alır.

**DR azalan verimi (yalnız Eternity/Masochist, KOD: [HitEffectsPlayer.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/ModPlayers/HitEffectsPlayer.cs)):** %15'e kadar DR aynen işler. Üstünde `1 − 0.85^(DR / 0.15)`. Örnek: %30 yazan DR gerçekte %27.8, %60 yazan %47.8'dir. %75'lik sert tavan **yoktur**. Toplam DR eksiye düşerse sıfırlanmaz, daha çok hasar alırsın.

## 2. Verilen hasar

`isabet = max(1, ham − ceil((bossDefense − zırh delme) × 0.5))`; kritik bunun 2 katıdır.

- `Ichor`: -15 Defense. Golem Eternity'de bağışıktır.
- `Betsy's Curse`: Classic/Expert'te -40, Eternity/Masochist'te **-25** Defense.
- Eternity silah cezaları motorda `et_dmg` ve `et_spd` alanlarındadır. `Zenith`'in vuruş bekleme süresi 15'ten 50'ye, Abominationn'dan sonra 30'a çıkar; ölçülen DPS çarpanı 0.70 ve 0.77.
- Mana: harcama iksirle karşılanır, `Mana Sickness` kalan her saniye için %5 büyü hasarı götürür (en çok %50, `Player.manaSickTime`). Oyuncu ya hep iksir içer ya da ara verir, iyi olanı sayılır. Ara verince dolan 60 mana/sn **TAHMİN**'dir.
- Yakın dövüş hızı kırbaçlara da tam işler, Ranged ve Magic'e işlemez (OYUN: `SummonMeleeSpeedDamageClass`).
- Kırbaç ve minyonlar kritik vurmaz. Minyon slotlarını en iyi minyon, nöbetçi slotunu en iyi nöbetçi doldurur; kırbacın tag hasarı her minyon vuruşuna eklenir.
- Masochist'te küresel +%10 düşman DR'si **yoktur**. Master hasarı 0.9x'e çekilir (KOD: [EModeGlobalNPC.cs](https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/Core/Globals/EModeGlobalNPC.cs)).

## 3. Bossa özel kurallar (Eternity/Masochist, KOD)

| Boss | Kural |
| :--- | :--- |
| The Destroyer | Bir merminin her sonraki isabeti 1/1.75'e düşer. Kıvrılırken 0.6x; can %10'un altındayken kıvrılmadığı anlarda 0.1x hasar alır. |
| Plantera | Can yarının altındayken %20 DR. |
| Golem | Gövde %10 DR. |
| Empress of Light | Summon dışı güdümlü mermiler 0.75x. Can yarının altındayken 2/3 hasar alır. Dodge yalnız **gündüz** kapanır. |
| Moon Lord | Sırayla bir sınıf çağırır; o sınıf **1.75x** vurur, diğerleri 1x; beşinci turda (`All`) hepsi 1.75x. Elde summon silahı varken Summon turu dışında (beşincide de) summon hasarı 0.5x. Bağışıklık yalnız `For the Worthy` dünyasında. |
| Mutant | Eternity'de Faz 2'de, Masochist'te baştan `Mutant Presence`. |

## 4. Oyuncuya gelen debuff'lar (KOD)

| Debuff | Kim verir | Etki | Bağışıklık |
| :--- | :--- | :--- | :--- |
| `Defenseless` | Banished Baron, Skeletron Prime, Golem | Her isabet hasarın 1/3'ü kadar savunma siler, en çok 2/3'ünü; zamanla geri gelir | `Reinforced Plating`, `Dubious Circuitry` |
| `Ivy Venom` | Plantera | Saniyede 8 can, eşya ve iksir yenilemesi durur, süre isabetle uzar | `Magical Bulb` |
| `Oceanic Maul` | Duke Fishron | -10 Defense, -%10 DR, kanama (eşya ve iksir yenilemesi durur) | `Mutant Antibodies` |
| `Curse of the Moon` | Lunatic Cultist, Moon Lord, Mutant | -20 Defense, saniyede 5 can, eşya ve iksir yenilemesi durur. Mutant'ta Classic/Expert'te de vardır | `Chalice of the Moon` |
| `Abominable Presence` | Abominationn | Can çalma kapalı; Defense/DR/dodge'a dokunmaz | `Anabasis Cell` |
| `Mutant Presence` | Mutant | Dodge ve can çalma kapalı, graze yarıçapı 0.5x, iyileştirme 0.8x; Defense/DR'yi **yarılamaz** | yok |
| `Mutant Fang` | Mutant isabetleri | -10 Defense, -%30 DR, -%10 hız, saniyede 50 can, eşya ve iksir yenilemesi durur | `Mutant Eye` |

Eski rehberlerdeki `Neurotoxin` ve `Nullification Curse` 2.0 kodunda **yoktur**.

## 5. Dodge, parry, graze

- **`Hallowed Armor`** dodge verir (30 sn bekleme, Eternity/Masochist'te 45 sn). **`Hallowed Enchantment`** vermez.
- **`Betsy's Heart`**: 5 sn bekleme süreli ateşli dash, 250 taban hasar. Zırh delmez.
- **Parry** (`Silver Enchantment`): kusursuz parry kısa süre 2x hasar verir.
- **Graze**: `Sparkling Adoration` 1.25x'e, `Burning Desire` 1.30x'e kadar hasar çarpanı; isabet alınca sıfırlanır. `Nekomi Armor` graze ile, **`Styx Armor` verdiğin hasarla** dolar.
- **`Anabasis Cell`**: ölümcül isabette 1 canla hayatta kalma; can dolunca yenilenir. `Styx Armor` ile %20'ye kadar DR.

## 6. Motorun TAHMİN'leri

Silahın atış başına isabet sayısı (`proj`), delme ve güdüm katkısı, minyon vuruş aralığı, eşyaların pasif hasarı (`effect_dps`), bossun temsili darbe hasarı ve isabet alma sıklığı. Ayrıntı: [v4-degisiklikler.md](./v4-degisiklikler.md).
