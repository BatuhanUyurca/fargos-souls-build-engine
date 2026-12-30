"""
What differs from vanilla Terraria, most important first. Single source for the 01 guide block and the site tab.

Row: (tier, title, scope, silent, vanilla, here, do, source)
  scope  E = Eternity + Masochist, M = Masochist only, H = every difficulty
  silent True = easy to miss: no item tooltip, buff icon or message at the moment it matters
  source file in the mod's 2.0 branch, or the installed 2.0.0.17 / Mutant Mod 3.4.0.7 build
The order inside the list is a judgement call; the facts are not.
"""

from __future__ import annotations

from typing import Dict, List

TIERS = {
    1: "Önce bunları bil: dövüşü değiştirir",
    2: "Build'ini değiştirir",
    3: "Dünyada seni öldürür",
    4: "Kolaylıklar: bilmezsen boşa uğraşırsın",
}
SCOPE = {"E": "Eternity + Masochist", "M": "Masochist", "H": "Her zorluk"}
GH = "https://github.com/Fargo-Team/FargosSoulsMod/blob/7d8653d009d03c83a36133ddb79130ef495935e7/"
DLL = "kurulu Souls 2.0.0.17"
MM = "kurulu Mutant Mod 3.4.0.7"

ROWS = [
    # --- 1: fights ---
    (1, "Boss'lar baştan yazıldı", "E", False,
     "Saldırıları ezbere bilirsin.",
     "Vanilla boss'ların yeni saldırıları ve fazları var; bazılarında eski taktik seni öldürür (ör. Twins'in canı ortak).",
     "Dövüşten önce Boss Rehberi'ndeki `Taktik` kısmını oku.", "Content/Bosses/VanillaEternity"),
    (1, "Savunman dövüşte eriyebilir", "E", False,
     "Savunma sabittir.",
     "`Defenseless` varken her isabet, hasarın üçte biri kadar savunma siler (en çok 2/3'ü). Başta Banished Baron, Skeletron Prime, Golem ve bazı Champion'larda var.",
     "Bu boss'larda savunmaya değil kaçmaya, DR'ye ve cana güven.", "Core/ModPlayers/HitEffectsPlayer.cs"),
    (1, "Platform ve kanca bazı boss'larda çalışmaz", "E", False,
     "Platform arenası her yerde işe yarar.",
     "`Low Ground` varken platformda ve sıvı üstünde duramazsın, kanca ve uçan binek kullanamazsın. Deerclops, Golem ve Tyrantlion'da var.",
     "Bu üçü için düz, dolu bloktan zemin hazırla.", "Content/Bosses/VanillaEternity/Deerclops.cs"),
    (1, "Nurse boss başına bir kez iyileştirir", "E", False,
     "Parası olan dövüşte istediği kadar iyileşir.",
     "Boss yaşarken ilk iyileştirmeden sonra `Rush Job` gelir, boss ölene kadar bir daha iyileştirmez.",
     "Tek hakkını son faza sakla.", "Core/ModPlayers/EModePlayer.cs"),
    (1, "Rod of Discord ağır ceza verir", "E", False,
     "`Chaos State`'te tekrar ışınlanırsan can kaybedersin.",
     "`Chaos State` sürdüğü sürece hasarın ve savunman 0.6 katına iner, DR'n 40 puan düşer. `Rod of Harmony` Mutant ölmeden yapılamaz.",
     "Yalnızca kurtulmak için kullan, hasar turunda kullanma.", "Core/ModPlayers/EModePlayer.cs"),
    (1, "Hasar alınca can yenilenmesi sıfırdan başlar", "E", True,
     "Eşya ve iksirden gelen yenilenme darbeden etkilenmez.",
     "Her darbede pozitif can yenilenmesi sıfırlanır ve 5 saniyede tam güce çıkar.",
     "Sık vuran boss'ta yenilenme eşyası yerine savunma, DR veya can tak.", "Core/ModPlayers/EModePlayer.cs"),
    (1, "Debuff'tan kurtulmak senin elinde", "E", True,
     "Debuff süresi sabittir, zehir ve ateş öldürebilir.",
     "1 saniye saldırmaz ve darbe almazsan çoğu debuff iki kat hızlı geçer. Zamanla can götüren debuff'lar 10 canın altında öldürmez.",
     "Ağır debuff yediğinde kısa süre ateşi kes ve yalnızca kaç.", "Content/Buffs/FargoGlobalBuff.cs"),
    (1, "Masochist'te takım arkadaşı dönmez", "M", False,
     "Boss sürerken istediğin kadar doğarsın.",
     "Çok oyunculuda her oyuncu boss başına yalnızca bir kez yeniden doğar.",
     "İlk ölümden sonra güvenli oyna.", DLL),
    # --- 2: builds ---
    (2, "DR toplanmaz, azalan verimle sayılır", "E", True,
     "DR kaynakları düz toplanır.",
     "%15 üstü azalan verime girer: %30 → %27.8, %60 → %47.8, %75 → %55.6.",
     "Zaten çok DR'n varsa kalan slotu can, savunma veya hasara ver.", "Core/ModPlayers/HitEffectsPlayer.cs"),
    (2, "Eski zırhını satma", "H", False,
     "Yeni zırh gelince eskisi çöptür.",
     "Zırh setleri `Enchanted Tree`'de `Enchantment`'a, onlar da ileride `Force` ve `Soul`'a dönüşür.",
     "Her setten birini sakla. Ağaç `Deviantt`'ın başlangıç çantasından çıkar.", "Content/Items/Misc/DevianttStarterBag.cs"),
    (2, "Beceri tuşlarını kendin atamalısın", "H", True,
     "Aksesuar takınca çalışır.",
     "Bazı eşyalar aktif beceri verir (`Betsy's Heart` dash'i gibi) ve tuş atamadan hiçbir şey yapmaz. Etkiler menüden tek tek kapatılabilir.",
     "Ayarlar → Kontroller'de `Active Skill 1/2/3` ve `Active Skill Menu` tuşlarını ata.", DLL),
    (2, "Warding erken oyunda zayıf", "E", False,
     "`Warding` +4, `Armored` +3, `Hard` +1 savunma verir. `Violent` yalnızca melee hızıdır.",
     "`Warding` Hardmode öncesi +2, Hardmode'da Moon Lord ölene kadar +3, sonra +4. `Armored` +%3, `Hard` +%1.5 DR verir. `Violent` her sınıfa +%2 saldırı hızı verir.",
     "Reforge'u alışkanlıkla değil, build kartındaki öneriye göre seç.", "Content/Items/EModeGlobalItem.cs"),
    (2, "Bildiğin en iyi silah nerf yemiş olabilir", "E", False,
     "`Zenith`, `Daedalus Stormbow`, `Stardust Dragon` kendi döneminin kralıdır.",
     "Örnek hasar çarpanları: `Star Cannon` 0.6, `Stardust Dragon` 0.67, `Razorpine` 0.7, `Last Prism` 0.75. `Daedalus Stormbow` 0.7 hızla atar, `Zenith` daha seyrek vurur. Buff alanlar da var: `Stynger` 1.5, `Paladin's Hammer` 1.3.",
     "Eşyanın açıklamasına bak: yeşil satır buff, kırmızı satır nerf.", "Content/Items/EModeItemBalance.cs"),
    (2, "Dodge'lar daha seyrek", "E", False,
     "`Hallowed Armor` 30 saniyede bir darbeyi siler.",
     "Bekleme 45 saniye. `Cross Necklace`'ın uzun dokunulmazlığı da art arda gelen darbelerde çalışmaz.",
     "Dodge'u plan değil sigorta say.", DLL),
    (2, "Kırbaç değiştirmek daha az kazandırır", "E", False,
     "Her kırbacın etiket hasarı tam eklenir.",
     "Düşmanda 2 etiket varsa her biri 0.75, 3 etiket varsa 0.67 güçle çalışır.",
     "Tek iyi kırbaca odaklan, ikinciyi yalnızca özel etkisi için kullan.", DLL),
    (2, "Erken iksirler kısıldı", "E", False,
     "`Ironskin` +8 savunma, `Rage` ve `Wrath` %10, `Warmth` %30 verir.",
     "`Ironskin` Hardmode'a kadar +4. `Rage` ve `Wrath`, Eater of Worlds veya Brain of Cthulhu ölene kadar %5. `Warmth` %15.",
     "Yine iç, ama hesabını eski değerlere göre yapma.", "Content/Items/EModeItemBalance.cs"),
    # --- 3: world ---
    (3, "Fırtınada şimşek seni hedef alır", "E", True,
     "Fırtına yalnızca görüntüdür.",
     "Yüzeyde, arkanda duvar yokken en az 17 saniyede bir düşebilir (taban 60, Hardmode'da 120 hasar). Boss varken düşmez; Masochist'te 10 saniyede bir ve boss'ta da düşer.",
     "Fırtınada boss çağırma. Elinde `Umbrella` ya da başında `Umbrella Hat` tut veya duvarlı yere gir.", "Core/ModPlayers/EnvironmentalEffects.cs"),
    (3, "Zindana erken girme", "E", True,
     "Skeletron'dan önce girişte gezebilirsin, `Dungeon Guardian` derinde gelir.",
     "Skeletron ölmeden zindan biyomuna girdiğin an `Dungeon Guardian` gelir.",
     "Skeletron'u kesmeden yaklaşma.", "Core/ModPlayers/EnvironmentalEffects.cs"),
    (3, "Uzayda nefesin biter", "E", False,
     "Uzayda yalnızca yerçekimi düşüktür.",
     "Nefesin yaklaşık 70 saniyede biter, sonra boğulursun.",
     "`Fish Bowl`, dalış başlığı veya tam `Meteor Armor` giy.", "Core/ModPlayers/EnvironmentalEffects.cs"),
    (3, "Küre kırınca Goblin Army anında gelebilir", "E", True,
     "Küre ordu ihtimalini açar, ordu sonra gelir.",
     "Goblin'ler yenilmemişse ve canın 200+ ise `Shadow Orb` veya `Crimson Heart` kırınca ordu hemen başlar.",
     "Kırmadan önce evini ve iksirini hazırla.", DLL),
    (3, "Kötü havada miniboss gelir", "E", False,
     "Hardmode öncesi yüzey kum fırtınası ve kar yağışında güvenlidir.",
     "Hardmode öncesi 300+ canla: çöl fırtınasında 40 saniye sonra `Tyrantlion`, kar yağışında `Escarghost`. 400+ canla uzayın kenarlarında 200 saniye sonra `Wyvern`. İlk ikisi yenilince durur.",
     "\"A mighty foe is approaching\" yazısı 10 saniye önce çıkar: savaşmayacaksan biyomdan ayrıl.", DLL),
    (3, "Hardmode düşmanları erken çıkar", "E", True,
     "`Mimic`, `Wyvern` ve benzerleri Hardmode'da gelir.",
     "Hardmode öncesi de çıkabilirler. Hardmode ganimetleri kilitlidir, yerine başka eşya düşürürler.",
     "Güçsüzsen kaç. Erken Hardmode silahı umma.", "Core/Globals/EModeNPCLoot.cs"),
    (3, "Tapınak tuzağı sunaksız sökülmez", "E", False,
     "Jungle Temple tuzaklarını kazmayla sökersin.",
     "Tuzak ve basınç plakaları `Lihzahrd Blessing` olmadan kırılmaz. Buff'ı sunağı görecek kadar yaklaşınca alırsın, 10 dakika sürer ve düşman doğmasını da azaltır.",
     "Önce sunağa git, buff varken tuzakları sök, sonra Golem'i çağır.", DLL),
    (3, "Bazı biyomlar pasif olarak yıpratır", "E", True,
     "Biyom tek başına zarar vermez.",
     "Yeraltı karında buz sarkıtları düşer. Yeraltı Hallow'da ışık arttıkça DR'n 25 puana kadar düşer. Kötü biyomun suyu ara ara `Ichor` veya `Cursed Inferno` verir.",
     "`Pure Heart` çoğunu kapatır. Hallow'da arkana kendi duvarını koymak yeter.", "Core/ModPlayers/EnvironmentalEffects.cs"),
    # --- 4: conveniences ---
    (4, "30 iksir = sonsuz iksir", "H", True,
     "Her boss'tan önce iksir içersin.",
     "Süresi en az 2 dakika olan iksirden 30 tane üstünde, `Piggy Bank`'te, `Safe`'te ya da `Potion Cooler`'da durursa etkisi bitmez, iksir harcanmaz.",
     "Her iksirden 30'a tamamla ve `Piggy Bank`'e at.", MM),
    (4, "Çağırma eşyası kaybedince gitmez", "E", False,
     "Her denemede yeni çağırma eşyası gerekir.",
     "O boss'u ilk kez yenene kadar çağırma eşyası harcanmaz.",
     "Bir tane yap ve istediğin kadar dene.", "Content/Items/EModeGlobalItem.cs"),
    (4, "Boss'u istediğin zaman çağır", "H", True,
     "Geceyi, biyomu veya etkinliği beklersin.",
     "`Mutant`, `Deviantt` ve `Abominationn`'ın sattığı çağırıcılar koşul aramaz, saati de ayarlar. Boss yaşarken başka düşman doğmaz.",
     "Bir boss kesince gelen `Mutant`'tan satın al.", MM),
    (4, "Bedava temel güç", "E", True,
     "Expert'te yemek yemezsen can yenilenmen yarıya iner.",
     "Hep +%25 hareket hızı, +%25 blok koyma hızı, +50 mana, daha hızlı mana yenilenmesi var, aç kalma cezası yok. Tam canla doğarsın, düşmanlar %30 fazla para düşürür.",
     "Yemek hâlâ stat verir ama zorunlu değil; büyü silahlarını erkenden dene.", "Core/ModPlayers/EModePlayer.cs"),
    (4, "Mermi bitmez", "H", True,
     "Mermi harcanır.",
     "Hardmode'da 3996 ve üstü mermi ya da atılan silah harcanmaz.",
     "Kullandığın mermiden dört yığın yap, bir daha uğraşma.", MM),
    (4, "Kasmayı kısaltan küçük kurallar", "H", True,
     "Biyom kurar, NPC taşır, balık görevi için gün beklersin.",
     "Çeşme yanındaki alanı kendi biyomu sayar. Böcek ağı köylü NPC'yi yakalar. Angler görevi anında yenilenir. Bilgi eşyaları `Piggy Bank`'te de çalışır. Banner'dan nadir eşya üretilir.",
     "Kasmaya başlamadan Mutant Mod ayarlarına bir kez göz at.", MM),
]


def entries() -> List[Dict[str, object]]:
    return [
        {"n": n, "tier": t, "title": title, "scope": SCOPE[scope], "silent": silent, "vanilla": van, "here": here, "do": do,
         "source": src, "url": GH + src if "/" in src else ""}
        for n, (t, title, scope, silent, van, here, do, src) in enumerate(ROWS, 1)
    ]
