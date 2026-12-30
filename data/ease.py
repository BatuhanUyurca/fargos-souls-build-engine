#!/usr/bin/env python3
"""
Kolaylık notu (1-5), boss taktikleri ve boss sonrası yapılacaklar. Güç puanından AYRIDIR, onu değiştirmez.

Kaynak: [G] mod içi geliştirici ipucu (Localization/en-US/...AdvisorEntries.hjson, Souls 2.0.0.8),
        [K] boss kodu (FargosSoulsMod `2.0` dalı, Content/Bosses/**).
TAHMİN: `near`/`far` tehlike dereceleri, silah menzil sınıfları ve ceza katsayıları. Oyunda ölçülmedi.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Dict, List, Optional, Sequence, Tuple

import score_builds as sb

EASE_STEP = 1.0  # not farkı bundan azsa ikinci öneri çıkmaz, tahminler o kadar ince değil
EASE_WINDOW = 5.0  # "en rahat" seçimi, birinciden en fazla bu kadar puan geride olabilir

# index: (yakın durmanın tehlikesi 0-3, uzak durmanın tehlikesi 0-2, [nerede dur, nasıl kaç, dikkat])
BOSS_PLAY: Dict[int, Tuple[int, int, List[str]]] = {
    1: (1, 0, ["**Yer:** birkaç kat platform kur; kafasının üstünden atlamak kolaylaşır. [G]",
               "**Kaçış:** zıplayıp inince yere vurur, art arda birkaç kez yapabilir. İniş noktasından çekil. [K]"]),
    2: (0, 2, ["**Yer:** yakınında kal ve az hareket et. Uzaklaştıkça daha uzun zıplar. [G]",
               "**Kaçış:** üç zıplamadan biri büyüktür; ritmi sayıp büyük olanı bekle. [G]"]),
    3: (1, 0, ["**Yer:** gittiği yöne nişan al ve önünü kes; arkasından vurmak zordur. [G]",
               "**Dikkat:** küçük gözleri bekletme, birikince baş belası olurlar. [G]"]),
    4: (0, 1, ["**Yer:** gövdesine değmek hasar vermez, yanından geçebilirsin. Yalnızca yere çakılırken vurur. [G][K]",
               "**Dikkat:** çakılınca tavandan taş düşer, başının üstünü kolla. Odadan çıkarsan içeri çekilirsin. [G][K]"]),
    5: (2, 0, ["**Yer:** dövüşü yüzeye çek, yer altında sıkışma. [G]",
               "**Kaçış:** saldırmadan önce dizilir; dizilişe bakıp alev ve tükürükten önce yer değiştir. [G]"]),
    6: (1, 0, ["**Yer:** ilk fazda delici ya da alan hasarı kullan, Creeper'lar toplu gezer. [G]",
               "**Dikkat:** mor parıltı görünce kontrollerin karışır; o an büyük hareket yapma. [G]"]),
    7: (1, 0, ["**Yer:** çok kaçar. Uzaktan vuruyorsan önüne nişan al, yakın silahla yanından geçerken vur. [G]",
               "**Dikkat:** zehirlenirsen yakındaki bal havuzuna gir. [G]"]),
    8: (2, 0, ["**Sıra:** önce iki elini kır, kafa ondan sonra düzgün hasar alır. [G][K]",
               "**Dikkat:** sonradan çıkan hayalet eller ölmez, onlara vurma. Yumrukları kemik kırar, uzak dur. [G][K]"]),
    9: (3, 0, ["**Yer:** uzaktan vur. Buz dikenleri ve gölge eller gövdesinin önünden çıkar; dibindeyken üst üste yersin. [K]",
               "**Kaçış:** ritmi bellidir: bir, iki, çakma. Kırmızı parlayınca önünden çekil, gözünden ışın atar. [G]",
               "**Dikkat:** tam tepesinde durma, eller seni dondurup aşağı çeker. 1000 piksel içinde platformda duramazsın, kanca ve uçan binek çalışmaz; düz katı zemin hazırla. [K]"]),
    10: (2, 0, ["**Kaçış:** baltayı hangi yanında tutuyorsa o yana kaçma. [G]",
                "**Dikkat:** düşen kalpler tuzaktır, toplama. Gövdesi yalnızca atılırken vurur. [G][K]"]),
    11: (2, 0, ["**Sıra:** büyük saldırı yapmıyorken ağız yarım hasar alır; o sırada açık olan göze vur. [G][K]",
                "**Kaçış:** saldırıları sabit sırayla gelir. Ichor ve lanetli alev başlamadan yürümeye başla. [G]",
                "**Dikkat:** 2000 pikselden fazla uzaklaşırsan dil seni geri çeker. [K]"]),
    12: (1, 1, ["**Yer:** ilk fazda yakında kal, az hareket et ama King Slime'dakinden biraz daha açıkta dur. [G]",
                "**Kaçış:** kanatlanınca koşmaya başla. [G]"]),
    13: (2, 2, ["**Yer:** orta mesafede kal. Uzaktayken lazer ve şok dalgası, dibindeyken dash yersin. [G]",
                "**Dikkat:** her isabet savunmanı siler, art arda vurulma. [K]"]),
    14: (2, 0, ["**Yer:** solucana karşı delici, güçlü bir silah getir. [G]",
                "**Kaçış:** etrafına sarılınca içeride daire çiz; yüzünden çıkan küreler seni izler. [G]",
                "**Dikkat:** can %10'un altına inince sarılmayı bırakmaz. [K]"]),
    15: (2, 0, ["**Sıra:** kolları boş ver, kafaya vur. [G]",
                "**Kaçış:** ikinci kol takımı çıkınca savuruşlar önceden belli olur; izleyip boşluğa geç. [G]",
                "**Dikkat:** her isabet savunmanı siler. 300 pikselden yakındayken senden uzaklaşır, yakın silah boşa sallar. [K]"]),
    16: (2, 0, ["**Yer:** mesafeni koru, dash'lere hep çapraz açıyla git. [G]",
                "**Sıra:** canları ortaktır; önce birini öldürmeye çalışma, hangisi rahatsa ona vur. [K]",
                "**Kaçış:** büyük lazerde ışının arkasında başla, daha az dönersin. [G]"]),
    17: (1, 2, ["**Yer:** uzak durma, ışınları uzaktakini cezalandırır. [G]",
                "**Kaçış:** art arda nişanlı dash'lerde Spazmatism gibi çapraz kaç; mızrak atışında güvenli boşluklar var. [G]"]),
    18: (2, 0, ["**Yer:** etrafında daire çiz. Dikenli sarmaşık çıkınca açılıp uzaktan kıvrıl. [G]",
                "**Dikkat:** yaprak halkası mermini tutar; delici ya da güdümlü silah işini kolaylaştırır. Eternity'de yaprağın taban canı 1150, savunması 30; Masochist'te kesmeye çalışma (9999 can ve savunma). [G][K]"]),
    19: (1, 0, ["**Yer:** kafa ayrılınca ona 350 pikselden yakın durursan normal atışları durur (Masochist hariç). [K]",
                "**Kaçış:** saldırılarının bir kısmı zıplayıp inişine bağlı; inişi bekle. [G]",
                "**Dikkat:** isabetleri savunmanı siler, bağışıklık veren eşya tak. Yakınında platformda duramazsın, kanca çalışmaz. [G][K]"]),
    20: (1, 0, ["**Yer:** Betsy'yi üstüne çek. Kristali hedeflerken hiç hasar almaz (son faz hariç). [K]",
                "**Dikkat:** önce nöbetçileri kur, küçük düşmanları alan hasarıyla temizle. [G]"]),
    21: (3, 0, ["**Yer:** okyanusta çok büyük bir daire çiz; uzakta durmanın cezası yok. [G]",
                "**Kaçış:** can azalınca sıra hep aynı: bir dash, iki dash, üç hızlı dash. [G]"]),
    22: (1, 0, ["**Yer:** yatay hız önemli; kanat süzülmesi ya da binek kullan. Gövdesi yalnızca dash'te vurur. [G][K]",
                "**Kaçış:** iki sıra kılıç gelince önce birinden, sonra ötekinden geç. [G]"]),
    23: (1, 0, ["**Sıra:** klonlar aynı saldırıyı yapar ama yalnızca gerçek olan hasar alır, ona vur. [G]",
                "**Dikkat:** güdümlü mermi klona kaçabilir; gerçeği gözünle izle."]),
    24: (1, 0, ["**Sıra:** çağırdığı sınıfın silahı +%75 vurur, ama tek silahla da kesilir. [K]",
                "**Kaçış:** gözlerin bakışı hangi saldırının geleceğini belli eder; ışından önce oraya bak. [G]"]),
    25: (2, 0, ["**Yer:** zıplayıp üstüne iner ve indiği yerde patlama zinciri açar; altında durma. [K]",
                "**Dikkat:** saldırı turu kancayla biter, seni kendine çeker. [K]"]),
    26: (2, 0, ["**Yer:** temas hasarı dardır: kafanın dibi ve segmentlerin tam ortası vurur. [K]",
                "**Kaçış:** hücumdan önce yaklaşık 45 tik titrer, o an yana kaç. Sonra tepeden çakma ve kıvrılma gelir. [K]"]),
    27: (1, 0, ["**Yer:** gövdesine değmek hasar vermez, tehlike ellerdedir. [K]",
                "**Kaçış:** el sırası: dash, yaprak atışı, üç çakma, kristal bomba. [K]"]),
    28: (1, 1, ["**Yer:** 1400 pikselden fazla uzaklaşma, öfkelenip üstüne zıplar. Gövdeye değmek hasar vermez. [K]",
                "**Sıra:** gövdeye vur, kafalar çok az hasar alır. [K]"]),
    29: (2, 0, ["**Yer:** halkanın içinde kal; dash için alttan ya da üstten gelir. [K]",
                "**Dikkat:** canı %33'ün altına inince geçiş bitene kadar her vuruş 1 hasar; güçlü yeteneğini o an harcama. [K]"]),
    30: (2, 0, ["**Kaçış:** gardiyan akınları yanlardan, ikinci fazda alttan ve üstten gelir. [K]",
                "**Dikkat:** tırpanlı dash dizisi patlama bırakır, geldiğin yoldan geri dönme. [K]"]),
    31: (2, 0, ["**Yer:** elleri seni yakalar, kısa mesafede durma. [K]",
                "**Sıra:** gövdeye vur, eller yarım hasar alır. [K]"]),
    32: (2, 0, ["**Kaçış:** art arda düz dash atar, sonra bomba, mızrak ya da ateş topu gelir. Dash'e dik kaç. [K]",
                "**Dikkat:** 120 pikselden yakına girersen vurur ve savunmanı siler. [K]"]),
    33: (2, 0, ["**Dikkat:** zamanı durdurur; o başlamadan önce açık alana geç. Yumruk dizileri yakındakini yakalar. [K]",
                "**Kaçış:** can azalınca saldırı sırası savaşın sonuna kadar aynı kalır. [G]"]),
    34: (2, 1, ["**Yer:** 2000 piksellik halkanın dışına çıkma; dash seni sınırdan geçirmesin. [G][K]",
                "**Kaçış:** dash'ini tuşa al ya da kapat, yanlışlıkla çıkmazsın. [G]"]),
    35: (1, 1, ["**Yer:** gövdesine değmek hasar vermez, mermilerden kaç. 2000 piksellik halkanın dışı çok ağır can kaybettirir. [K]",
                "**Dikkat:** silah değiştirmek yerine hareketine bak; tek silahla oynamak burada büyük rahatlık."]),
}

# Boss kesildikten sonra yapılacaklar. "[E]" yalnızca Eternity/Masochist, "[X]" Expert ve üstü.
# Kaynak: EModeNPCLoot.cs, boss çantaları ve tariflerdeki AddIngredient (Souls 2.0.0.8); vanilla açılmalar standart 1.4.4.
BOSS_AFTER: Dict[int, List[str]] = {
    1: ["**Al:** dört Trojan silahından biri düşer; sınıfına uygunsa hemen kullan.",
        "**Yap:** boş bir ev hazırla. İlk boss kesilince `Mutant` NPC taşınabilir ve boss çağırıcılarını satar.",
        "**Sıradaki, King Slime:** birkaç katlı platform kur ve `Hermes Boots` bul."],
    2: ["[E]**Al:** `Slimy Shield`. Satma, Deviantt sonrası `Supreme Deathbringer Fairy` tarifine girer.",
        "**Yap:** Ninja setiyle `Ninja Enchantment` hazırla; Underworld'ün üstündeki Demon'lardan `Demon Scythe` düşür.",
        "**Sıradaki, Eye of Cthulhu:** gece gelir. Uzun, düz bir platform kur."],
    3: ["[E]**Al:** `Agitating Lens`. Bunu da sakla, `Supreme Deathbringer Fairy` parçası.",
        "[X]**Tak:** `Shield of Cthulhu`. İlk dash'in bu.",
        "**Yap:** düşen evil madeniyle (Demonite veya Crimtane) sınıfına uygun yay ya da kılıcı üret.",
        "**Sıradaki, Cursed Coffin:** piramidi bul ve odasını önceden temizle."],
    4: ["**Al:** dört silahtan biri düşer. Summoner isen `Nekhakha`, Magic isen `Gilded Sceptre` gelene kadar tekrar kesmeye değer.",
        "**Yap:** evil biyomunda `Shadow Orb`/`Crimson Heart` kır. Sonrasında `Goblin Army` gelebilir; yenince `Abominationn` NPC ve `Goblin Tinkerer` açılır.",
        "**Sıradaki, dünyanın evil bossu:** Corruption'da Eater of Worlds, Crimson'da Brain of Cthulhu."],
    5: ["[E]**Al:** `Rotting Heart`, ayrıca 60 `Shadow Scale` ve 200 `Demonite Ore`. `Pure Heart` hem bunu hem Brain'in `Gutted Heart`'ını ister, sakla.",
        "**Yap:** `Nightmare Pickaxe` ile `Hellstone` kaz, `Molten Armor` ve `Imp Staff` yap. Düşen meteordan `Star Cannon` parçalarını topla.",
        "**Sıradaki, Queen Bee:** Jungle'da kovan bul, içini genişletip platform kur; `Bezoar` tak."],
    6: ["[E]**Al:** `Gutted Heart`, ayrıca 60 `Tissue Sample` ve 200 `Crimtane Ore`. `Pure Heart` hem bunu hem Eater'ın `Rotting Heart`'ını ister, sakla.",
        "**Yap:** `Deathbringer Pickaxe` ile `Hellstone` kaz, `Molten Armor` ve `Imp Staff` yap. `Crimson Enchantment` can çalma verir, uzun süre işine yarar.",
        "**Sıradaki, Queen Bee:** Jungle'da kovan bul, içini genişletip platform kur; `Bezoar` tak."],
    7: ["[E]**Al:** `The Queen's Stinger`. Hem dash hem zırh delme verir, hemen tak.",
        "**Yap:** `The Bee's Knees` ve arı seti düşene kadar tekrar kes; setle `Bee Enchantment` (uçuş) yap. `Terraspark Boots`'u bitir.",
        "**Sıradaki, Skeletron:** gece Dungeon kapısındaki `Old Man` ile konuş."],
    8: ["[E]**Al:** `Necromantic Brew`. `Supreme Deathbringer Fairy` parçası, sakla.",
        "**Yap:** Dungeon'a gir. `Muramasa` ile `Night's Edge`, kemiklerle `Necro Armor`, `Shadow Key` ile Underworld sandıklarından `Hellwing Bow`.",
        "**Sıradaki, Deerclops:** kar biyomunda uzun, katı bir zemin hazırla ve `Warmth Potion` iç."],
    9: ["[E]**Al:** `Deerclawps` (`Supreme Deathbringer Fairy`'nin son boss parçası) ve `Deer Sinew`.",
        "[E]**Karar:** `Deer Sinew`'i bas. Başka dash takılıyken kapalıdır, zararı olmaz; dash'siz kaldığında hasarının %5'ine karşılık dash verir.",
        "**Yap:** `Houndius Shootius` düştüyse sentry olarak kur, bedava hasardır.",
        "**Sıradaki, Deviantt:** açık bir arena kur, boşluklardan geçmeye çalış."],
    10: ["[E]**Al:** `Sparkling Adoration`. Mermilere sürtündükçe hasarın artar, uzun süre çıkarma.",
         "[E]**Yap:** önce `Supreme Deathbringer Fairy` (5 `Deviating Energy`). Beş parça tek slota iner.",
         "[E]**Yap:** `Biotonic` (10 `Deviating Energy`, `Anvil`). Beş parçası: `Tyrantlion`, `Escarghost`, Nymph, Tim ve kötü biyomun tavşan, balık veya penguenleri.",
         "**Yap:** `Nekomi Armor` ve `Zephyrus Boots` (10 enerji). Bir çantadan 30 enerji çıkar; sonraki tarifler de ister, birkaç kez kes.",
         "**Sıradaki, Wall of Flesh:** Underworld'e uzun bir köprü kur ve çift taraflı kaçış bırak. Kesince Hardmode başlar."],
    11: ["[X]**İlk iş:** `Demon Heart`'ı kullan, kalıcı +1 aksesuar slotu verir.",
         "[E]**Al:** `Pungent Eyeball` (`Pure Heart` parçası) ve `Mutant's Discount Card` (kullanınca `Mutant` %20 ucuz satar).",
         "**Yap:** `Pwnhammer` ile altarları kır, yeni madenlerle `Adamantite Armor` veya `Titanium Armor` yap. `Wizard` NPC'yi bulup `Wizard Enchantment`'ı tamamla.",
         "**Yap:** Hallow mimic'inden `Daedalus Stormbow`, Crimson'dan `Golden Shower` düşür.",
         "**Sıradaki, Queen Slime:** Hallow'da platformlu bir arena kur ve kanat tak."],
    12: ["[E]**Al:** `Gelic Wings`. Kanat ve çift zıplama verir; `Pure Heart` parçası.",
         "**Yap:** Crystal Assassin seti düştüyse yedek dash zırhı olarak sakla. Blood Moon'da balık tutup `Sanguine Staff` ara.",
         "**Sıradaki, Banished Baron:** okyanusta geçer. Savunmanı sildiği için hız ve kanat daha önemli."],
    13: ["**Al:** dört silahtan biri düşer. Ranged isen `Naval Rustrifle` gelene kadar tekrar kesmeye değer.",
         "[E]**Al:** `Rusted Oxygen Tank`. Takma, envanterde dururken çalışır.",
         "**Sıradaki, The Destroyer:** `Daedalus Stormbow` ve bol `Holy Arrow` hazırla. Uzun ve yüksek bir platform kur, gece çağır."],
    14: ["[E]**Al:** `Remote Control`. `Dubious Circuitry` parçası, sakla.",
         "**Yap:** `Hallowed Bar` ile `Hallowed Armor`; `Soul of Might` ile `Super Star Shooter` veya `Megashark`. `Dubious Circuitry` için 5 `Soul of Might` ayır.",
         "**Sıradaki, Skeletron Prime:** gece çağır, kolları boş verip kafaya vur."],
    15: ["**Al:** `Refractor Blaster`. Düşmezse tekrar kes, Twins ve Lifelight'ta en iyi silahlardan.",
         "[E]**Al:** `Reinforced Plating`. `Dubious Circuitry` parçası; o zamana kadar takabilirsin.",
         "**Sakla:** 5 `Soul of Fright`. Twins sonrası `Dubious Circuitry` ister.",
         "**Sıradaki, The Twins:** `Hallowed Armor` ile gir. Canları ortak, hangisi rahatsa ona vur."],
    16: ["[E]**İlk iş:** `Fused Lens` düşünce `Dubious Circuitry` yap: üç Mech parçası + 10 `Hallowed Bar` + üç ruhtan 5'er + 10 `Deviating Energy`.",
         "**Yap:** `Pickaxe Axe` ile Jungle'da `Chlorophyte` kaz. Melee isen `Turtle Armor` ve `True Excalibur`, Ranged isen `Chlorophyte Shotbow`.",
         "[E]**Yap:** `Pure Heart`: `Rotting Heart` + `Gutted Heart` + `Gelic Wings` + `Pungent Eyeball` + 12 `Chlorophyte Bar` + 50 `Green Solution` + 10 enerji.",
         "**Sıradaki, Lifelight:** Hallow'da gündüz geçer, açık bir arena kur."],
    17: ["**Al:** sınıf silahlarından biri düşer.",
         "[E]**Al:** `Life Revitalizer`. Her yerde doğma noktası ayarlar; Plantera arenasında kullan.",
         "**Sıradaki, Plantera:** Underground Jungle'da büyük bir boşluk aç, `Plantera's Bulb`'ı arenanın yanında bul."],
    18: ["[E]**Al:** `Magical Bulb` (zehir bağışıklığı, `Verdant Doomsayer Mask` parçası), ayrıca 200 `Chlorophyte Ore` ve 3 `Life Fruit`.",
         "**Yap:** Dungeon'a dön: `Ectoplasm` ile `Spectre Armor`, ayrıca `Tabi` ve `Black Belt`'ten `Master Ninja Gear`.",
         "**Yap:** Solar Eclipse'te `Terra Blade` parçasını; Pumpkin Moon'da `Spooky Armor`, `Dark Harvest`; Frost Moon'da `Snowman Cannon` ve `Razorpine` topla.",
         "[E]**Sakla:** Pumpking'den `Pumpking's Cape`, Ice Queen'den `Ice Queen's Tiara` (ikisi de %20). `Mark of the Master` ister.",
         "**Sıradaki, Golem:** Jungle Temple'a gir, sunağa yaklaş (Eternity'de `Lihzahrd Blessing` almadan tuzak sökülmez), sonra tuzakları sök. `Lihzahrd Power Cell` topla."],
    19: ["[E]**Al:** `Lihzahrd Treasure Box`. `Verdant Doomsayer Mask` parçası; o zamana kadar takabilirsin.",
         "**Yap:** `Beetle Husk` ile `Beetle Armor`. Gaia için 12 `Beetle Husk` ayır.",
         "**Yap:** Martian Madness'i bitir (`Xeno Staff`, `Influx Waver`).",
         "[E]**Sakla:** uçan dairenin düşürdüğü `Saucer Control Console` (%20), `Mark of the Master` ister.",
         "**Sıradaki, Betsy:** Old One's Army 3. seviye. Kristalin çevresini düz ve açık bırak."],
    20: ["**Al:** `Betsy's Wrath`. Hangi sınıf olursan ol yanında taşı, bossun savunmasını kırar.",
         "[E]**Al:** `Betsy's Heart`. Ateşli dash verir, hemen tak; sonra `Mark of the Master`'a girer.",
         "**Al:** `Betsy's Wings` düşene kadar tekrar kesmeye değer.",
         "**Sıradaki, Duke Fishron:** yer altı mantar biyomundan `Truffle Worm` yakala, okyanusta uzun platform kur."],
    21: ["[E]**Al:** `Mutant Antibodies`. Elindeki silahın sınıfına +%25 hasar verir, hemen tak. `Shrimpy Truffle`'a binersen onu hep tam hızda tutar ve +%15 hasar daha gelir; kanat, bot ve normal dash slotlarını o zaman başka eşyaya ayır (`Supreme Deathbringer Fairy` kalsın, onun dash'i binekte de çalışır). `Mutant's Credit Card`'ı da kullan, `Mutant` %30 daha ucuz satar.",
         "**Al:** Magic isen `Razorblade Typhoon`, Ranged isen `Tsunami` gelene kadar tekrar kes.",
         "**Sıradaki, Empress of Light:** gece Hallow'da `Prismatic Lacewing` yakala ve öldür. Gündüze sarkarsa çok daha sert vurur."],
    22: ["[E]**Al:** `Precision Seal`. Hitbox'ını küçültür; `Mark of the Master` parçası.",
         "[X]**Al:** `Soaring Insignia`. Uçuşun bitmez.",
         "**Al:** `Kaleidoscope`. Güveniyorsan bir kez de gündüz kes, `Terraprisma` düşer ve oyun sonuna kadar kullanılır.",
         "**Sıradaki, Lunatic Cultist:** Dungeon girişindeki dört tarikatçıyı öldür. Çevreyi önceden aç."],
    23: ["[E]**İlk iş:** `Mutant's Pact`'i kullan. Kalıcı +1 slot verir, içine yalnızca Enchantment, Force veya Soul girer.",
         "**Yap:** `Ancient Manipulator`'u kur ve dört sütunu kes. Her sütundan bir silah yapacak kadar parça topla.",
         "**Yap:** `Gaia Armor`: 12 `Beetle Husk`, 20 `Shroomite Bar`, 20 `Spectre Bar`, 350 `Spooky Wood`.",
         "[E]**Yap:** `Verdant Doomsayer Mask`: `Magical Bulb` + `Lihzahrd Treasure Box` + `Celestial Rune` + her sütundan 1 parça + 10 enerji.",
         "**Sıradaki, Moon Lord:** dördüncü sütundan sonra kendiliğinden gelir. Son sütunu kesmeden arenanı ve iksirlerini hazırla."],
    24: ["[E]**Al:** `Chalice of the Moon` (envanterde de çalışır) ve 150 `Luminite`.",
         "**İlk iş:** 25 `Luminite Bar` ile `Luminite Omniforge`. Force'lar ve sınıf Soul'ları burada yapılır.",
         "**Yap:** kendi sınıfının Soul'u ve `Colossus Soul`; sütun zırhını da burada tamamla.",
         "**Yap:** `Miss Drakovi's Fishing Pole` (Champion'ların çoğunda Ranger'ın en iyi silahı): `Golden Fishing Rod` + `Obsidian Swordfish` + `Toxikarp` + `Crystal Serpent` + `Zephyr Fish` + 200 `Bone` + 30 `Soul of Night` + 5 `Luminite Bar`, `Luminite Omniforge`'da. Malzemesi bol balık tutma ister; `Zephyr Fish` çıkmazsa `Celebration Mk2` yakın sonuç verir.",
         "[E]**Yap:** `Mark of the Master`. `Chalice of the Moon` tarifte harcanır ama etkisi kalır.",
         "**Sıradaki, 8 Champion:** `Ancient Manipulator`'da `Sigil of Champions` yap. Hangi biyomda kullanırsan oranın Champion'ı gelir."],
    25: ["**Al:** ağaç Enchantment'ları.", "**Yap:** eksik kalan varsa tekrar kes, sonra `Force of Timber`.",
         "**Sıradaki:** `Sigil of Champions`'ı başka bir biyomda kullan. Önce `Force of Life`, `Force of Nature` ve `Force of Spirit`'i hedefle, motorun en çok seçtikleri bunlar."],
    26: ["**Al:** maden Enchantment'ları (`Copper Enchantment`, `Tin Enchantment`, `Tungsten Enchantment` ve diğerleri).",
         "**Yap:** `Force of Terra`.", "**Sıradaki:** yer altından inmişken Underworld'de Champion of Earth'ü çağır."],
    27: ["**Al:** Hardmode maden Enchantment'ları (`Adamantite Enchantment`, `Titanium Enchantment` ve diğerleri).",
         "**Yap:** `Force of Earth`.", "**Sıradaki:** yer altı kar biyomunda Champion of Nature."],
    28: ["**Al:** `Crimson Enchantment`, `Molten Enchantment`, `Chlorophyte Enchantment` ve `Shroomite Enchantment` gibi parçalar.",
         "**Yap:** `Force of Nature`. Motorun en çok seçtiği üç Force'tan biri, hemen tak.",
         "**Sıradaki:** gündüz Hallow yüzeyinde Champion of Life."],
    29: ["**Al:** `Bee Enchantment`, `Turtle Enchantment`, `Beetle Enchantment` gibi parçalar.",
         "**Yap:** `Force of Life`. Kanat yerine geçer; takınca kanat slotunu başka eşyaya ver.",
         "**Sıradaki:** gece evil biyomunda Champion of Death."],
    30: ["**Al:** `Ninja Enchantment`, `Necro Enchantment`, `Spooky Enchantment` gibi parçalar.",
         "**Yap:** `Force of Death`.", "**Sıradaki:** yer altı çölünde Champion of Spirit."],
    31: ["**Al:** `Hallowed Enchantment`, `Forbidden Enchantment`, `Spectre Enchantment` gibi parçalar.",
         "**Yap:** `Force of Spirit`. Ölünce 200 canla diriltir; zor bosslarda çıkarma.",
         "**Sıradaki:** okyanusta Champion of Will, sekizin en zoru."],
    32: ["**Al:** `Gladiator Enchantment`, `Valhalla Knight Enchantment` gibi parçalar.",
         "**Yap:** `Force of Will`. Sekiz Force da artık tamam olmalı; hepsini sakla, `Soul of Terraria` ister.",
         "**Sıradaki, Eridanus:** `Sigil of Champions`'ı uzay katmanında kullan."],
    33: ["**Al:** bir çantadan 10 `Starstep Crystal` ve `Crucible of the Cosmos` çıkar. Crucible'ı ayrıca üretme.",
         "**Yap:** `Eridanus Armor` (parça başına 5) ve `Force of Cosmos` (5). Hepsi 20 kristal eder: **2 kez kes.**",
         "**Sıradaki, Abominationn:** çok açık bir arena ve en rahat build'inle gir; ilk hedef enerji toplamak."],
    34: ["[E]**Al:** `Anabasis Cell`. Ölümcül darbede 1 canla bırakır, Mutant için tak.",
         "[E]**Hesap:** bir çantadan 30 `Abominable Energy` çıkar. Dört Mega Soul 45, `Burning Desire` 10, `Styx Armor` 30 ister: hepsi için **3 kez kes.**",
         "[E]**Yap:** önce `Burning Desire`, sonra `Soul of the Universe` ve `Soul of the Master`.",
         "**Yap:** `Styx Armor` ve sınıfının Post-Abom silahı.",
         "[E]**Bil:** `Zenith`'in vuruş hızı cezası artık -%70 değil -%50.",
         "**Sıradaki, Mutant:** aynı arenayı kullan, önce saldırıları öğrenmek için dene."],
    35: ["**Al:** `Eternal Energy`. `Soul of Eternity` 30, `Eternal Armor` 36, son silahlar 15 ya da 30 tane ister.",
         "[E]**Yap:** `Soul of Eternity`: `Soul of the Universe` + `Soul of Dimensions` + `Soul of Terraria` + `Soul of the Master` + 30 `Eternal Energy`, `Crucible of the Cosmos`'ta.",
         "[E]**Yap:** `Eternal Armor`: `Nekomi`, `Gaia` ve `Styx` zırhlarının karşılık gelen parçaları + 36 `Eternal Energy`. Ölünce 2 dakikada bir tam canla diriltir.",
         "[E]**Yap:** istersen `Styx Gazer`: 30 `Eternal Energy` + 30 `Abominable Energy` + 30 `Deviating Energy` + `Broken Hilt` + `Anabasis Cell`.",
         "**Sonra:** oyun bitti. Eternity'de bitirdiysen sıradaki hedef Masochist."],
}
_NEEDS = {"[E]": ("eternity", "masochist"), "[X]": ("expert", "eternity", "masochist")}


def after(index: int, diff_key: str) -> List[str]:
    """Steps after killing the boss, without the ones whose item cannot drop on this difficulty."""
    return [s[3:] if s[:3] in _NEEDS else s for s in BOSS_AFTER[index] if diff_key in _NEEDS.get(s[:3], (diff_key,))]


REACH_TEXT = ("yakından vurur", "orta menzil", "uzaktan vurur")
SKILL_ARMORS = ("Gaia Armor", "Eridanus Armor", "Styx Armor")  # set bonusu dövüşte tuşla yönetilir


def rate(cand: sb.CandidateBuild, armor: str, boss: sb.BossProfile, diff_key: str, hits_to_die: float) -> Dict[str, object]:
    """Kolaylık (1-5, yarım adım) ve notu düşüren nedenler."""
    near, far, _ = BOSS_PLAY[boss.index]
    weapons, _ = sb.parse_primary_weapons(cand.weapons)
    reaches = [sb.WEAPON_REACH[w] for w in weapons]
    # a yoyo follows the cursor, so it needs aim
    homing = max(0.0 if w in sb.YOYO_GAIN else float(sb.WEAPON_DB[w].get("homing", 0.0)) for w in weapons)  # type: ignore[arg-type]
    mode = 1.0 if diff_key in ("eternity", "masochist") else 0.6  # taktikler Eternity davranışına dayanır
    reach = min(reaches)
    score, why = 5.0, []

    # En ağır kalem: bu bossa karşı doğru mesafede misin?
    spot = near * {0: 0.8, 1: 0.35, 2: 0.0}[reach] + far * {0: 0.0, 1: 0.15, 2: 0.4}[reach]
    if spot * mode >= 0.3:
        score -= spot * mode
        why.append("bossun dibinde durman gerekir" if reach == 0 and near else
                   ("bu boss uzakta duranı zorlar" if far and reach == 2 else "biraz yaklaşman gerekir"))
    if len(weapons) > 1:
        score -= 0.5 * (len(weapons) - 1)
        why.append(f"{len(weapons)} silah arasında geçiş")
    if homing < 0.45:
        score -= 0.5
        why.append("nişan ister")
    if armor in SKILL_ARMORS:
        score -= 0.5
        why.append("zırhın yeteneğini yönetmen gerekir")
    if hits_to_die < 5.0:
        score -= 1.0 if hits_to_die < 3.0 else 0.5
        why.append(f"~{hits_to_die:.0f} vuruşta ölürsün")
    return {"score": max(1.0, round(score * 2) / 2), "why": why, "reach": REACH_TEXT[reach]}


# (boss, zorluk): kaçmakta zorlanan için zırh ve aksesuarlar; silahlar sınıfın kendi build'inden gelir, puanı motor hesaplar.
# Zırh Melee'nin olduğu için sınıf araması onu öbür sınıflarda denemez.
TANK_GEAR = {
    (35, "masochist"): ("Solar Flare Armor", {
        "`Soul of Dimensions` yoksa": ["Flight Mastery Soul", "Colossus Soul", "Soul of Terraria", "Soul of the Master", "Worm Scarf", "Star Veil", "Celestial Shell", "Soul of the Universe"],
        "`Soul of Dimensions` varsa": ["Soul of Dimensions", "Soul of Terraria", "Soul of the Master", "Colossus Soul", "Worm Scarf", "Devilshield", "Celestial Shell", "Soul of the Universe"],
    }),
}


def tank(boss: sb.BossProfile, diff_key: str) -> Optional[Dict[str, object]]:
    if (boss.index, diff_key) not in TANK_GEAR:
        return None
    armor, sets = TANK_GEAR[boss.index, diff_key]
    classes = {}
    for c in sb.build_five_class_candidates(boss, diff_key):
        rows = [max((sb.evaluate_v3(c, boss, diff_key, rf, equipped_accessories=accs, override_armor=armor, mount=None)
                     for rf in sb._reforge_pool(c, diff_key)), key=lambda x: float(x["raw_score"])) for accs in sets.values()]  # type: ignore[arg-type]
        classes[c.class_key] = {"weapons": c.weapons, "support": c.support_weapons, "results": [
            {"reforge": r["reforge"], "score": r["score"], "dmgTaken": r["dmg_taken"], "dps": round(float(r["effective_dps"]))} for r in rows]}  # type: ignore[arg-type]
    return {"armor": armor, "sets": [{"label": k, "accessories": v} for k, v in sets.items()], "classes": classes}


# Mutant kesildikten sonraki eşyalarla Mutant'ı tekrar kesmek için. Yan slotların toplamı 1-2 puan, o yüzden bütün sınıflara tek liste.
END_GEAR = {
    (35, "eternity"): ["Colossus Soul", "Worm Scarf", "Devilshield", "Celestial Shell", "Avenger Emblem", "Destroyer Emblem", "Soul of Eternity"],
    (35, "masochist"): ["Colossus Soul", "Worm Scarf", "Devilshield", "Celestial Shell", "Avenger Emblem", "Destroyer Emblem", "Mark of the Master", "Soul of Eternity"],
}
END_WEAPONS = {  # silah: (sınıf, nasıl kullanılır, tarifteki Eternal Energy)
    "Phantasmal Leash of Cthulhu": ("melee", "sol tuşu basılı tutup çevir, bossun dibinde dur: çevirirken hasarı 50 katına çıkar", 15),
    "The Penetrator": ("melee", "sol tık, orta mesafeden kılıç", 30),
    "Slime Rain": ("melee", "tepeden yağar, bossun altında dur", 15),
    "Sparkling Love": ("melee", "sol tık, balta döner ve güdümlü kalpler saçar", 30),
    "Styx Gazer": ("melee", "sol tık, etrafında dönen tırpanlar", 30),
    "The Biggest Sting": ("ranged", "uzaktan ateş et, dart ister", 15),
    "The Guardian": ("magic", "güdümlü, fırlat ve kaç", 15),
    "Sparkling Love - Summon": ("summoner", "sağ tık, hedefi kendi bulur", 30),
}


def endgame(boss: sb.BossProfile, diff_key: str) -> Optional[Dict[str, object]]:
    if (boss.index, diff_key) not in END_GEAR:
        return None
    accs = END_GEAR[boss.index, diff_key]
    classes: Dict[str, List[Dict[str, object]]] = {}
    cands = {c.class_key: c for c in sb.build_five_class_candidates(boss, diff_key)}
    for weapon, (cls, how, _) in END_WEAPONS.items():
        c = replace(cands[cls], weapons=f"`{weapon}`")
        r = max((sb.evaluate_v3(c, boss, diff_key, rf, equipped_accessories=accs, override_armor="Eternal Armor", mount=None)
                 for rf in sb._reforge_pool(c, diff_key)), key=lambda x: float(x["raw_score"]))  # type: ignore[arg-type]
        classes.setdefault(cls, []).append({"weapon": weapon, "how": how, "reforge": r["reforge"], "score": r["score"], "dmgTaken": r["dmg_taken"], "dps": round(float(r["effective_dps"]), -4)})  # type: ignore[arg-type]
    for rows in classes.values():
        rows.sort(key=lambda r: -float(r["score"]))  # type: ignore[arg-type]
    classes["mixed"] = [rows[0] for rows in classes.values()]
    return {"armor": "Eternal Armor", "accessories": accs, "classes": classes}


def easiest(rows: Sequence[Tuple[str, float, float]]) -> Optional[str]:
    """rows: (build, güç puanı, kolaylık). Birinciden belirgin rahat olan yakın build, yoksa None."""
    ranked = sorted(rows, key=lambda r: (-r[1], r[0]))
    top = ranked[0]
    best = max((r for r in ranked if r[1] >= top[1] - EASE_WINDOW), key=lambda r: (r[2], r[1]))
    return best[0] if best[2] >= top[2] + EASE_STEP else None


def table(boss: sb.BossProfile, diff_key: str, rankings: Sequence[Dict[str, object]]) -> Tuple[Dict[str, Dict[str, object]], Optional[str]]:
    cands = {c.name: c for c in sb.build_five_class_candidates(boss, diff_key)}
    rated = {str(r["build"]): rate(cands[str(r["build"])], str(r["armor"]), boss, diff_key, float(r["hits_to_die"])) for r in rankings}  # type: ignore[arg-type]
    return rated, easiest([(str(r["build"]), float(r["score"]), float(rated[str(r["build"])]["score"])) for r in rankings])  # type: ignore[arg-type]
