"""
Permanent consumables: use them or not. Single source for the 01 guide block and the site card.

Row: (verdict, name, scope, when, effect, advice, source)
  verdict  yes = use at once, set = use, but know its menu setting, no = do not use
  scope    E = Eternity + Masochist, X = Expert and up, H = every difficulty
Vanilla effects were read from the installed tModLoader.dll (Player.UpdatePermanentBoosters, UpdateLifeRegen,
UpdateManaRegen, RecalculateLuck, AdjTiles, NPC.AI_007_TownEntities, ItemID.Sets.ShimmerTransformToItem).
"""

from __future__ import annotations

from typing import Dict, List

import score_builds as sb
from vanilla_diff import GH, MM

VERDICTS = {"set": "Kullan, ama ayarını bil", "yes": "Hemen kullan", "no": "Kullanma"}
SCOPE = {"E": "Eternity + Masochist", "X": "Expert ve üstü", "H": "Her zorluk"}
TML = "tModLoader.dll"
DEVIANTT = 10

ROWS = [
    ("set", "Deer Sinew", "E", "Deerclops çantası",
     "Slot harcamadan dash verir. Bedeli: hasarın 0.95 katına iner, 10'dan fazla hasar yiyince 2.5 saniye `Slow` alırsın.",
     "**Bas.** Başka bir dash takılıyken ya da binekteyken hem dash'i hem cezası kapalıdır, yani zararı yoktur. "
     "Dash'siz kaldığında kazandırır: Deviantt'ta (Eternity) dash'siz build yaklaşık +{sinew} puan alır (TAHMİN). "
     "Dash aksesuarını bunun için çıkarma, o neredeyse hep daha iyi. Tek istisna Plantera: bazı build'lerde `Supreme Deathbringer Fairy` yerine hasar veya savunma eşyası takıp buna güvenmek 1-2 puan fazla verir (TAHMİN). Cezasını istemezsen toggle menüsünden kapat.",
     "Content/Items/Consumables/DeerSinew.cs"),
    ("set", "Concentrated Rainbow Matter", "E", "Rainbow Slime (%50)",
     "Canın yarının altına inince, yakında düşman varsa can iksirini kendi içer.",
     "**Bas.** İksiri kendin zamanlamak istersen toggle menüsünden kapat ya da mod ayarından %50 eşiğini düşür.",
     "Core/ModPlayers/FargoSoulsPlayer.cs"),
    ("set", "Ordinary Carrot", "E", "Frost Legion kardan adamları (%4)",
     "Sağ tıkla uzağı görmeni sağlar. Kapalı gelir.",
     "Denk gelirse bas, bunun için kasma. Kullanmak için toggle menüsünden aç.",
     "Content/Items/Consumables/OrdinaryCarrot.cs"),
    ("yes", "Mutant's Pact", "E", "Lunatic Cultist çantası",
     "+1 aksesuar slotu. İçine yalnızca Enchantment, Force veya Soul girer.",
     "Düştüğü an bas. Listedeki en büyük güç artışı budur.", "Common/EModeAccessorySlot.cs"),
    ("yes", "Demon Heart", "X", "Wall of Flesh çantası",
     "+1 aksesuar slotu.", "Düştüğü an bas.", TML),
    ("yes", "Life Crystal", "H", "Yeraltı",
     "+20 maksimum can, 400 cana kadar (15 tane).",
     "İlk 15'i hemen bas. Sonrasında 3 tane sakla, `Palladium Enchantment` ister.", TML),
    ("yes", "Life Fruit", "H", "Hardmode Jungle",
     "+5 maksimum can, 500 cana kadar (20 tane).",
     "20 tane bas, bir tane de `Aegis Fruit` için ayır.", TML),
    ("yes", "Mana Crystal", "H", "5 `Fallen Star`",
     "+20 maksimum mana, 200 manaya kadar (9 tane).", "Hepsini bas, Magic oynamasan da ucuz.", TML),
    ("yes", "Aegis Fruit", "H", "`Life Fruit`'u Shimmer'a at",
     "+4 savunma.", "Shimmer'dan çıkan dövüş eşyaları içinde ilk bunu yap.", TML),
    ("yes", "Vital Crystal", "H", "`Life Crystal`'ı Shimmer'a at",
     "Doğal can yenilenmen daha çabuk hızlanır.", "Bir fazla `Life Crystal`'ın olunca yap.", TML),
    ("yes", "Arcane Crystal", "H", "`Mana Crystal`'ı Shimmer'a at",
     "Mana daha erken ve daha hızlı dolar.", "Magic oynuyorsan yap.", TML),
    ("yes", "Galaxy Pearl", "H", "`Pink Pearl`'ü Shimmer'a at",
     "+0.03 şans.", "Etkisi küçük, inci çıkarsa bas.", TML),
    ("yes", "Rabies Vaccine", "E", "`Cave Bat` ve `Giant Bat` (%5)",
     "`Feral Bite`'a kalıcı bağışıklık.", "Düşünce bas. Bir kez kullanınca artık düşmez.", "Core/ModPlayers/UpdatesPlayer.cs"),
    ("yes", "Mutant's Discount Card", "E", "Wall of Flesh çantası",
     "`Mutant` NPC'nin fiyatları %20 düşer.", "Alışverişten önce bas.", MM),
    ("yes", "Mutant's Credit Card", "E", "Duke Fishron çantası",
     "`Mutant` NPC'nin fiyatları %30 daha düşer, öbür kartla birlikte %50.", "Alışverişten önce bas.", MM),
    ("yes", "Torch God's Favor", "H", "Yeraltında 100'den çok meşale yakınca başlayan olay",
     "Koyduğun meşale biyomun meşalesine döner, şansın düşmez.", "Bas.", TML),
    ("yes", "Ambrosia", "H", "Herhangi bir meyveyi Shimmer'a at",
     "Kazma ve blok koyma %5 hızlanır.", "Bas, bir meyveye mal olur.", TML),
    ("yes", "Gummy Worm", "H", "`Gold Worm`'u Shimmer'a at", "+3 balıkçılık gücü.", "Balık tutacaksan bas.", TML),
    ("yes", "Artisan Loaf", "H", "`Skeleton Merchant`",
     "Crafting istasyonlarına 4 blok daha uzaktan erişirsin.", "Bas.", TML),
    ("yes", "Minecart Upgrade Kit", "H", "Üç mech boss'un parçaları",
     "Vagonların hızlanır ve düşmanlara ateş eder.", "Bas.", TML),
    ("yes", "Advanced Combat Techniques", "H", "Blood Moon'da balık tut; 2. cilt için `Spell Tome`'u Shimmer'a at",
     "Her cilt köylülere +%20 hasar ve +6 savunma verir. Karaktere değil dünyaya işler.", "Bas.", TML),
    ("yes", "Peddler's Satchel", "H", "`Peddler's Hat`'i Shimmer'a at",
     "`Traveling Merchant` bir eşya fazla satar. Dünyaya işler.", "Bas.", TML),
    ("no", "Death Fruit", "H", "Mutant Mod (kaynağı DOĞRULANMADI)",
     "Maksimum canını düşürür: önce `Life Fruit`'ları, sonra `Life Crystal`'ları, sonra 20'şer can geri alır.",
     "**Basma.** Kendini zorlamak isteyenler içindir. `Life Fruit`'ların silindiyse yeniden toplaman gerekir.", MM),
    ("no", "Koha Crystal", "H", "Mutant Mod (kaynağı DOĞRULANMADI)",
     "Bastığın `Mana Crystal`'ları geri alır, maksimum manan düşer.", "**Basma.**", MM),
]


def sinew_gain(boss_index: int, diff_key: str) -> float:
    """Points Deer Sinew adds to the #1 build on foot once its own dash items are taken off."""
    boss = sb.BOSSES[boss_index - 1]
    build = max(sb.build_five_class_candidates(boss, diff_key), key=lambda c: float(sb.score_build(c, boss, diff_key)["score"]))  # type: ignore[arg-type]
    _, armor, accs, _ = sb.gear_options(build, boss_index, diff_key)[0]
    no_dash = [a for a in accs if not sb.ACCESSORY_DB[a].get("active_dash")]

    def best(sinew: bool) -> float:
        return max(float(sb.evaluate_v3(build, boss, diff_key, rf, equipped_accessories=no_dash, override_armor=armor, sinew=sinew)["score"])  # type: ignore[arg-type]
                   for rf in sb._reforge_pool(build, diff_key))

    return round(best(True) - best(False), 1)


def entries() -> List[Dict[str, object]]:
    gain = f"{sinew_gain(DEVIANTT, 'eternity'):.0f}"
    return [
        {"verdict": v, "name": name, "scope": SCOPE[scope], "when": when, "effect": effect, "do": do.replace("{sinew}", gain),
         "source": src, "url": GH + src if "/" in src else ""}
        for v, name, scope, when, effect, do, src in ROWS
    ]
