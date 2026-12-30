#!/usr/bin/env python3
"""
Export Fargo's Souls 2.0 (Returnal) scoring & guide data into browser-ready JS files:
  - site/data/guide-data.js  (window.GUIDE_DATA = ...;)
  - site/data/sprites.js     (window.SPRITES = ...;)

Includes per-item point breakdown (sum(points) === build.scores[diff].total)
and strictly progression-gated alternatives for every weapon, armor, and accessory.
Zero-server file:// compatible (no fetch / no CORS).
"""

from __future__ import annotations

import json
import os
import re
import sys
from dataclasses import replace
from typing import Callable, Dict, List, Sequence, Tuple
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "data"))

import ease
import score_builds as sb
import permanent
import vanilla_diff


# ---------------------------------------------------------------------------
# 1. Enriched Boss Metadata (shown on the site, also written into the guides by export_docs.py)
# ---------------------------------------------------------------------------

BOSS_META: Dict[int, Dict[str, object]] = {
    1: {
        "id": "trojan-squirrel",
        "biome": "Yüzey Forest (Herhangi bir saat)",
        "summon": "Squirrel Coat of Arms",
        "strengths": [
            "Çok parçalı mekanik gövde (baş + yan kollar) ve yoğun palamut/sincap salvosu.",
            "Erken oyunda düşük zırhla zıplama temas hasarı tehlikelidir.",
        ],
        "weaknesses": [
            "Ekstrem çoklu hitbox / delici (Piercing) zafiyeti (`Jester's Arrow`, `Vilethorn`).",
            "Saldırı animasyonu sırasında yön değiştiremez; arkasına geçmek bedava hasar penceresi açar.",
        ],
        "eternityDrop": {
            "name": "Box of Gizmos",
            "effect": "Envanterde çalışan pasif eşyalardan 12 tanesini tek slotta saklar.",
        },
        "buffs": ["Swiftness Potion", "Ironskin Potion", "Regeneration Potion", "Archery Potion", "Campfire + Heart Lantern"],
    },
    2: {
        "id": "king-slime",
        "biome": "Yüzey (Herhangi bir biyom)",
        "summon": "Slime Crown",
        "strengths": [
            "Yere indiğinde gökten slime mermileri yağdırır; %50 HP altında spike halkaları saçar.",
            "Oyuncu üstünde süzülürse yüksek zıplar ve agresif ışınlanır; `Slimed` yavaşlatır.",
        ],
        "weaknesses": [
            "Yakınında kalıp az hareket etmek zıplamalarını kısa tutar; uzağa kaçmak onu daha uzun zıplatır.",
            "`Jungle Enchantment` dash'i + AoE ile ekstra slime'ları temizlemek çok etkilidir.",
        ],
        "eternityDrop": {
            "name": "Slimy Shield",
            "effect": "+2 Defense, `Slimed` bağışıklığı, artırılmış düşüş hızı (fast-fall) ve inişte slime topları (`Supreme Deathbringer Fairy` bileşeni).",
        },
        "buffs": ["Swiftness Potion", "Ironskin Potion", "Regeneration Potion", "Well Fed", "Uzun 2 katlı platform"],
    },
    3: {
        "id": "eye-of-cthulhu",
        "biome": "Yüzey (Gece)",
        "summon": "Suspicious Looking Eye",
        "strengths": [
            "Dash sırasında `Demon Sight` izleri bırakır; Faz 2'de hızlı M-şekilli dash zincirleri yapar.",
            "Yoğun `Servant of Cthulhu` dalgaları ve `Berserked` debuff riski.",
        ],
        "weaknesses": [
            "Dikey kaçış + `Slimy Shield` fast-fall ile dash çizgilerini dik kesmek çok etkilidir.",
            "`Cactus Enchantment` veya delici silahlar Servant sürüsünü anında temizler.",
        ],
        "eternityDrop": {
            "name": "Agitating Lens",
            "effect": "`Berserked` bağışıklığı. Aktif: 5 sn +%35 saldırı hızı ve +%20 hareket, karşılığında -20 Def ve -%20 DR (`Supreme Deathbringer Fairy` bileşeni).",
        },
        "buffs": ["Swiftness Potion", "Ironskin Potion", "Regeneration Potion", "Archery Potion", "Çift katlı uzun arena"],
    },
    4: {
        "id": "cursed-coffin",
        "biome": "Pyramid / Underground Desert",
        "summon": "Cursed Urn",
        "strengths": [
            "Kapalı piramit arenası: kaçarsan kum duvarı örer veya seni zorla odaya geri çeker.",
            "Dar alanda düzensiz hareket ve kum büyüsü mermileri; gövdesi yalnızca yere çakılırken hasar verir.",
        ],
        "weaknesses": [
            "Piramit içini önceden platformlarla düzenleyip `Shield of Cthulhu` dash i-frame'i kullan.",
            "Dar odada homing/hibrit silahlar (`Snapthorn` + `Boomstick`) yüksek uptime sağlar.",
        ],
        "eternityDrop": {
            "name": "Accursed Ankh",
            "effect": "Elde tutulurken can yenilemeyi artırır, debuff sürelerini kısaltır; -10 Defense.",
        },
        "buffs": ["Ironskin Potion", "Regeneration Potion", "Endurance Potion", "Bast Statue", "Piramit içi platformlar"],
    },
    5: {
        "id": "eater-of-worlds",
        "biome": "Corruption",
        "summon": "Worm Food",
        "strengths": [
            "Segmentler koordineli `Vile Spit` / `Cursed Flame` atar ve oyuncuyu çember içine alır.",
            "Bölündüğünde ekran çoklu solucanla dolar; `Rotting` debuff'ı uygular.",
        ],
        "weaknesses": [
            "Ekstrem Piercing/AoE zafiyeti: `Jester's Arrow`, `Vilethorn`, `Spiky Ball` ve `Demon Scythe` segmentleri eritir.",
            "Yüksek platformlar altından dönen segmentlerin üzerinden atlamak için idealdir.",
        ],
        "eternityDrop": {
            "name": "Rotting Heart",
            "effect": "`Rotting` bağışıklığı, daha hızlı hareket ve dönüş, saldırırken `Rotting` uygulayan küçük eater'lar (`Pure Heart` bileşeni).",
        },
        "buffs": ["Ironskin Potion", "Regeneration Potion", "Thorns Potion", "Endurance Potion", "Yüksek 3 katlı Corruption arenası"],
    },
    6: {
        "id": "brain-of-cthulhu",
        "biome": "Crimson",
        "summon": "Bloody Spine",
        "strengths": [
            "Faz 1'de `Creeper` sürüsü kavisli `Ichor` ve `Confused` mermileri atar.",
            "Faz 2'de illüzyonlar, lazer yaylımları, `Bloodthirsty` ve `Confused` debuff baskısı.",
        ],
        "weaknesses": [
            "Faz 1'de geniş AoE/piercing (`Demon Scythe`, `Jester's Arrow`) ile Creeper sürüsünü hızla temizle.",
            "Faz 2'de ışık halkası telegraph'larını oku ve homing/yüksek knockback ile gerçek beyni vur.",
        ],
        "eternityDrop": {
            "name": "Gutted Heart",
            "effect": "`Bloodthirsty` bağışıklığı, +%10 maks. can, 60 sn'de bir mermiyi yutan creeper kalkanı (`Pure Heart` bileşeni).",
        },
        "buffs": ["Ironskin Potion", "Regeneration Potion", "Endurance Potion", "Magic Power Potion", "Geniş Crimson mağara platformları"],
    },
    7: {
        "id": "queen-bee",
        "biome": "Underground Jungle",
        "summon": "Abeemination",
        "strengths": [
            "Çok hızlı yatay dash zincirleri, `Infested` + `Poisoned` debuff'ları ve yoğun iğne yağmuru.",
            "Kapalı `Underground Jungle` arenasında hareket alanı kısıtlıdır (yüzeyde enrage olur).",
        ],
        "weaknesses": [
            "Geniş 3–4 katlı yeraltı arenası + `Slimy Shield` fast-fall ile yatay dash'lerden temiz kaçış.",
            "`Bezoar` zehir bağışıklığı + `Star Cannon`/`Imp Staff` hibrit burst DPS çok etkilidir.",
        ],
        "eternityDrop": {
            "name": "The Queen's Stinger",
            "effect": "`Infested` bağışıklığı, `Honey` altındayken +7 zırh delme, 6 sn bekleme süreli özel dash (`Supreme Deathbringer Fairy` bileşeni).",
        },
        "buffs": ["Bezoar / Honey Pool", "Ironskin Potion", "Endurance Potion", "Swiftness Potion", "3–4 katlı yeraltı Jungle arenası"],
    },
    8: {
        "id": "skeletron",
        "biome": "Dungeon Girişi (Gece)",
        "summon": "Clothier Voodoo Doll",
        "strengths": [
            "Kompleks dönen kafa saldırıları, yoğun kemik desenleri, bağımsız eller ve `Lethargic` debuff'ı.",
            "Eternity'de iki el tek can havuzunu paylaşır ve eller ölmeden kafa %75'in altına inmez; gündüz tek atar.",
        ],
        "weaknesses": [
            "Önce iki eli piercing/homing (`Bee's Knees` + `Bee Enchantment` + `Beenades`) ile hızla indir.",
            "Ardından kafanın etrafında geniş daireler çizip `Shield of Cthulhu` dash i-frame'i sakla.",
        ],
        "eternityDrop": {
            "name": "Necromantic Brew",
            "effect": "`Bone Fracture` bağışıklığı, +3 Defense, Skeletron kolu minyonları. 2.0'da dash VERMEZ (`Supreme Deathbringer Fairy` bileşeni).",
        },
        "buffs": ["Swiftness Potion", "Ironskin Potion", "Endurance Potion", "Archery Potion", "Geniş 3 katlı Dungeon girişi arenası"],
    },
    9: {
        "id": "deerclops",
        "biome": "Snow Biyomu",
        "summon": "Deer Thing",
        "strengths": [
            "Eternity'de yakınında **platformda duramazsın**; katı zemin gerekir.",
            "Karanlıkta `Shadow Hand` saldırıları, buz dalgaları ve alan kontrolü.",
        ],
        "weaknesses": [
            "İyi aydınlatılmış düz **katı kar/toprak zemin** üzerinde tek hedef yüksek burst (`Star Cannon`, `Hellwing Bow`).",
            "`The Queen's Stinger` dash'i ile buz dalgalarının üzerinden temiz atlama.",
        ],
        "eternityDrop": {
            "name": "Deer Sinew",
            "effect": "**Kalıcı tüketilir:** dash aksesuarı olmadan dash. Bedeli var: hasarın 0.95 katına iner, hasar alınca yavaşlarsın. Başka dash takınca hepsi kapanır.",
        },
        "buffs": ["Warmth Potion", "Ironskin Potion", "Endurance Potion", "Bol Meşale / Campfire", "Platformsuz düz katı zemin"],
    },
    10: {
        "id": "deviantt-2-0",
        "biome": "Yüzey (Açık Arena)",
        "summon": "Devious Aestheticus",
        "strengths": [
            "2.0 *Returnal* Touhou bullet-hell: yoğun mermi duvarları, takipçi kalpler ve **sahte can kalpleri** (hasar verir!).",
            "Çok hızlı saldırı dizileri ve `Lovestruck` debuff'ı.",
        ],
        "weaknesses": [
            "`Deer Sinew` yerleşik dash + homing/otonom DPS (`Bee's Knees`, `Star Cannon`) ile gözü karakterde tutmak şarttır.",
            "Desen ezberi + `The Queen's Stinger` dash'i ile mermi koridorlarından süzül.",
        ],
        "eternityDrop": {
            "name": "Sparkling Adoration",
            "effect": "Sahte kalpleri engeller ve **Graze** açar: mermi sıyırdıkça hasar artar (en çok `1.25x`), vurulunca sıfırlanır. `Deviating Energy` de düşer.",
        },
        "buffs": ["Swiftness Potion", "Ironskin Potion", "Endurance Potion", "Lifeforce/Heartreach", "Geniş açık 3 katlı arena"],
    },
    11: {
        "id": "wall-of-flesh",
        "biome": "Underworld",
        "summon": "Guide Voodoo Doll",
        "strengths": [
            "Mesafe kısıtlaması (`Tongue`), dönüşümlü hasar alan gözler + `Deathray` ve yenilenen `The Hungry`.",
            "Faz geçişlerinde `Cursed Flames` ve `Ichor` yaylımları.",
        ],
        "weaknesses": [
            "Uzun `Instabridge` + `Zephyrus Boots` + delici burst (`Hellwing Bow`, `Star Cannon`, `Night's Edge`).",
            "`Nekomi Armor` + `Sparkling Adoration` Graze çarpanı savaşı enrage olmadan bitirir.",
        ],
        "eternityDrop": {
            "name": "Pungent Eyeball",
            "effect": "`Blackout`/`Obstructed` bağışıklığı, daha çok nadir düşman ve imleç altındaki düşmanın savunmasını yarıya kadar indiren aura (`Pure Heart` bileşeni).",
        },
        "buffs": ["Swiftness Potion", "Obsidian Skin", "Ironskin Potion", "Endurance Potion", "Uzun Underworld Instabridge"],
    },
    12: {
        "id": "queen-slime",
        "biome": "Hallow",
        "summon": "Gelatin Crystal",
        "strengths": [
            "Faz 1 şok dalgaları + slime minyonları; Faz 2 uçuşta yoğun kristal/slime mermi yağmuru.",
            "`Sparkle Slimed` ve `Illuminated` debuff baskısı.",
        ],
        "weaknesses": [
            "İlk fazda yakınında kal ve az hareket et; kanatlanınca `Frozen Wings` + `Zephyrus Boots` ile uç. `Ankh Shield` debuff'ları keser.",
            "Erken HM kanatları + `Dart Rifle` (`Ichor`/`Crystal`) veya `Sanguine Staff` + `Nekomi` Graze.",
        ],
        "eternityDrop": {
            "name": "Gelic Wings",
            "effect": "Erken HM kanat + çift zıplama; uçarken kristal diken bırakır (`Pure Heart` bileşeni).",
        },
        "buffs": ["Ironskin Potion", "Endurance Potion", "Lifeforce Potion", "Swiftness Potion", "Uzun çok katlı Hallow arenası"],
    },
    13: {
        "id": "banished-baron",
        "biome": "Ocean",
        "summon": "Mechanical Lure",
        "strengths": [
            "**`Defenseless`:** her isabet, hasarın üçte biri kadar savunmanı siler; art arda darbe yeme.",
            "Hızlanan nükleer torpido, şarapnel mayınları ve Faz 2 **girdap (whirlpool) duvarı** daraltması.",
        ],
        "weaknesses": [
            "Defans kırıldığı için tanklamak yerine **maksimum mobilite + homing/uptime** (`Sanguine Staff` + `Dart Rifle` + `Golden Shower`) seç.",
            "Torpidoları kenara çekip patlat; Faz 2'de girdap duvarlarına çarpmadan dairesel uç.",
        ],
        "eternityDrop": {
            "name": "Rusted Oxygen Tank",
            "effect": "**Aksesuar değil:** envanterde dururken çalışır, slot harcamaz. Sıvı dışında yüzer gibi hareket, sıvı içinde yüksek hız.",
        },
        "buffs": ["Flipper / Gills (Faz 1)", "Swiftness Potion", "Endurance Potion", "Lifeforce Potion", "Okyanus üstü platform + su altı alanı"],
    },
    14: {
        "id": "the-destroyer",
        "biome": "Yüzey (Gece)",
        "summon": "Mechanical Worm",
        "strengths": [
            "Sabit/kamp arenalarını cezalandıran bölgesel lazer ızgaraları ve koordineli `Probe` sürüsü.",
            "`Lightning Rod` şok debuff'ı ve yüksek kafa temas hasarı.",
        ],
        "weaknesses": [
            "Delici silah iyi, ama Eternity'de her ek isabet 1.75 kat azalır (toplam en çok 2.33x). Bütün debuff'lara bağışık: `Ichor` işe yaramaz. `Star Veil` + `Crimson Enchantment` ile çoklu temasa dayan.",
            "Sürekli yatay/dikey uçuş ile lazer ızgaralarından çık.",
        ],
        "eternityDrop": {
            "name": "Remote Control",
            "effect": "`Electrified`/`Lightning Rod` bağışıklığı. Aktif: 12 sn'de bir yıldırım; kendine çarparsa 20 sn `Supercharged` (`Dubious Circuitry` bileşeni).",
        },
        "buffs": ["Archery Potion", "Ironskin Potion", "Endurance Potion", "Lifeforce Potion", "Yüksek gökyüzü platformları"],
    },
    15: {
        "id": "skeletron-prime",
        "biome": "Yüzey (Gece)",
        "summon": "Mechanical Skull",
        "strengths": [
            "`Defenseless`: her isabet savunmanı siler, art arda darbe yeme.",
            "4 kol eşzamanlı saldırı, yoğun kafatası halkaları, `Defenseless` ve `Nano Injection` debuff'ları.",
        ],
        "weaknesses": [
            "Kolları boş ver, Post-Destroyer açılan `Super Star Shooter` ile kafaya vur.",
            "`Golden Shower` (`Ichor` -15 Def) ile zırhı kırıp dairesel kiting yap.",
        ],
        "eternityDrop": {
            "name": "Reinforced Plating",
            "effect": "+4 Defense, %4 DR (savunma düşüren debuff altında 12 Def / %8), knockback ve `Defenseless` bağışıklığı (`Dubious Circuitry` bileşeni).",
        },
        "buffs": ["Ironskin Potion", "Endurance Potion", "Lifeforce Potion", "Rage/Wrath Potion", "Geniş gece arenası"],
    },
    16: {
        "id": "the-twins",
        "biome": "Yüzey (Gece)",
        "summon": "Mechanical Eye",
        "strengths": [
            "`Retinazer` ve `Spazmatism` yatay/dikey kaçış yollarını kapatacak şekilde senkronize saldırır.",
            "Faz 2'de üst üste dash + lazer çapraz ateşi, `Cursed Inferno` ve `Ichor` baskısı.",
        ],
        "weaknesses": [
            "**Canları ortaktır:** birini önce öldürmeye çalışma, o an hangisine rahat vuruyorsan ona vur.",
            "`Refractor Blaster` (Prime'dan düşer) + `Hallowed Armor` dodge'u + `Ankh Shield`.",
        ],
        "eternityDrop": {
            "name": "Fused Lens",
            "effect": "`Cursed Inferno`/`Ichor` bağışıklığı; bu tür debuff altındayken +%15 kritik ya da +%15 saldırı hızı (`Dubious Circuitry` bileşeni).",
        },
        "buffs": ["Ironskin Potion", "Endurance Potion", "Lifeforce Potion", "Rage/Wrath Potion", "Uzun çift katlı gökyüzü yolu"],
    },
    17: {
        "id": "lifelight",
        "biome": "Hallow (Gündüz)",
        "summon": "Crystalline Effigy",
        "strengths": [
            "Yoğun ışık rünleri, bullet-hell mermi desenleri ve hasar halkaları halinde patlayan takipçi bombalar.",
            "Keskin faz geçişleri ve yüksek hareket hızı.",
        ],
        "weaknesses": [
            "Post-3-Mech açılan `Dubious Circuitry` + `Pure Heart` + `Chlorophyte Bullets` homing uptime.",
            "`Hallowed Armor` + `Wizard`+`Tin` + `Sparkling Adoration` ile rün koridorlarından süzül.",
        ],
        "eternityDrop": {
            "name": "Life Revitalizer",
            "effect": "Ev gerektirmeden her yerde spawn noktası belirleyen QoL mobilya + güçlü Hallow temalı silahlar/materyaller.",
        },
        "buffs": ["Ironskin Potion", "Endurance Potion", "Lifeforce Potion", "Swiftness Potion", "Açık Hallow gökyüzü arenası"],
    },
    18: {
        "id": "plantera",
        "biome": "Underground Jungle",
        "summon": "Plantera's Bulb",
        "strengths": [
            "**`Ivy Venom`:** isabet başına uzayan zehir, saniyede 8 can götürür ve can yenilemeyi keser. (2.0'da `Neurotoxin` yok.)",
            "Yenilenmiş dokunaç hareketi, zıplayan diken topları ve dar yeraltı alanı.",
        ],
        "weaknesses": [
            "`City Buster` ile dev kare Jungle arenası + altta diken topu çukuru aç; dairesel kiting (OSOGOF) yap.",
            "`Biotonic` + `Dubious Circuitry` + `Megashark` (`Chlorophyte Bullets`) + `Golden Shower`.",
        ],
        "eternityDrop": {
            "name": "Magical Bulb",
            "effect": "`Acid Venom`/`Ivy Venom` bağışıklığı, ışığa göre can yenileme, saldırılar `Ivy Venom` uygular (`Verdant Doomsayer Mask` bileşeni).",
        },
        "buffs": ["Ironskin Potion", "Endurance Potion", "Lifeforce Potion", "Campfire + Heart Lantern", "Dev kare yeraltı Jungle arenası"],
    },
    19: {
        "id": "golem",
        "biome": "Jungle Temple",
        "summon": "Lihzahrd Power Cell",
        "strengths": [
            "Dar tapınak odasında senkronize yumruk + lazer + zıplama şok dalgaları ve doğal **%10 DR**.",
            "Zemini/tavanı tehlikeye atan tuzak ve yanma bazlı debuff'lar.",
        ],
        "weaknesses": [
            "Tuzakları önceden sök. Platforma güvenme: Eternity'de Golem'in yakınında platformda duramazsın.",
            "Post-Plantera 1.4.4 **`Terra Blade`** piercing dalgalarıyla yumruk + kafa + gövdeyi aynı anda erit; `Wizard`+`Spectre Enchantment` revive güvencesi verir.",
        ],
        "eternityDrop": {
            "name": "Lihzahrd Treasure Box",
            "effect": "+8 Defense, knockback/`Daybroken`/`Fused` bağışıklığı; hızlı iniş yere çarpınca kaya ve ateş çıkarır (`Verdant Doomsayer Mask` bileşeni).",
        },
        "buffs": ["Ironskin Potion", "Endurance Potion", "Lifeforce Potion", "Flask of Ichor", "Tuzakları sökülmüş tapınak odası"],
    },
    20: {
        "id": "betsy",
        "biome": "Yüzey (Old One's Army Tier 3)",
        "summon": "Eternia Crystal",
        "strengths": [
            "Çok hızlı uçuş/dash, süpüren alev duvarları, şok dalgaları ve `Betsy's Curse` (-25 Def).",
            "Aynı anda `Eternia Crystal`'ı korumak gerekir. Eternity'de canı yarıya inince 50 (Masochist 100) ordu düşmanı ölene kadar hasar almaz: alan hasarı da taşı.",
        ],
        "weaknesses": [
            "Post-Golem `Beetle Armor` + `Terra Blade`, ya da `Spooky Armor` + `Dark Harvest` + `Raven Staff`.",
            "Yüksek dikey uçuşla alev duvarlarının üstünden/altından geç ve Betsy'yi kristalden uzak tut.",
        ],
        "eternityDrop": {
            "name": "Betsy's Heart",
            "effect": "5 sn bekleme süreli ateşli dash (250 taban hasar); `Withered Weapon`/`Withered Armor` bağışıklığı (`Mark of the Master` bileşeni).",
        },
        "buffs": ["Ironskin Potion", "Endurance Potion", "Lifeforce Potion", "Flask of Ichor", "Düz OOA Tier 3 arenası"],
    },
    21: {
        "id": "duke-fishron",
        "biome": "Ocean",
        "summon": "Truffle Worm",
        "strengths": [
            "Aşırı hızlı çok aşamalı dash zincirleri, `Cthulhunado`, görünmez Faz 3 öngörülü teleport dash'leri.",
            "`Wet`, `Feral Bite` ve Masochist'te maksimum can düşüren debuff baskısı.",
        ],
        "weaknesses": [
            "Post-Betsy **`Betsy's Heart`** dash'i + **`Betsy's Wrath` (-25 Def)** ile Duke'un 50 defansını parçala!",
            "Homing silahlar (`Snowman Cannon`, `Chain Gun` + `Chlorophyte`) görünmez Faz 3'te bile %100 isabet tutar.",
        ],
        "eternityDrop": {
            "name": "Mutant Antibodies",
            "effect": "`Oceanic Maul` bağışıklığı, **elindeki silahın sınıfına +%25 hasar**; can yenilemeyi düşürür (`Mark of the Master` bileşeni).",
        },
        "buffs": ["Ironskin Potion", "Endurance Potion", "Lifeforce Potion", "Rage/Wrath Potion", "2 katlı geniş Okyanus arenası"],
    },
    22: {
        "id": "empress-of-light",
        "biome": "Hallow (Gece / Gündüz)",
        "summon": "Prismatic Lacewing",
        "strengths": [
            "Üst üste binen `Everlasting Rainbow`, takipçi `Prismatic Bolt`, yoğun `Sun Dance` lazerleri ve `Smite`.",
            "Sıkıştırılmış saldırı aralıkları ve saf ritmik bullet-hell.",
        ],
        "weaknesses": [
            "**Graze Cenneti:** Okunabilir mermi yoğunluğu `Sparkling Adoration` (`1.25x`) çarpanını sürekli dolu tutar!",
            "Post-Duke `Razorblade Typhoon` + `Fishron Wings` + `Mutant Antibodies` + `Betsy's Heart` + `Betsy's Wrath`.",
        ],
        "eternityDrop": {
            "name": "Precision Seal",
            "effect": "`Smite` bağışıklığı ve mermilere karşı daha küçük hitbox (`Mark of the Master` bileşeni).",
        },
        "buffs": ["Magic Power / Mana Regen", "Endurance Potion", "Lifeforce Potion", "Rage/Wrath Potion", "Engelsiz Hallow gökyüzü"],
    },
    23: {
        "id": "lunatic-cultist",
        "biome": "Dungeon Girişi",
        "summon": "Mysterious Tablet",
        "strengths": [
            "Elemental büyü yağmuru, gölge klon ritüelleri, `Phantasm Dragon`, `Phantasmal Deathray` ve `Marked for Death`.",
            "Işınlanma sonrası arenada kalan tehlike alanları.",
        ],
        "weaknesses": [
            "`Empress Wings` + `Terraprisma` ile ritüel sayısını düşük tut. Bütün debuff'lara bağışık: `Ichor` ve `Betsy's Curse` işlemez; güdümlü mermilerin çoğu 0.75x vurur.",
            "Ritüelde homing'in sahte klona gitmemesine dikkat edip gerçek kültisti gözle seç!",
        ],
        "eternityDrop": {
            "name": "Celestial Rune",
            "effect": "`Marked for Death` bağışıklığı, sınıfa göre ek mermi (`Verdant Doomsayer Mask` bileşeni). Yanında **`Mutant's Pact`** da düşer: kalıcı +1 slot, yalnızca Enchantment/Force/Soul.",
        },
        "buffs": ["Ironskin Potion", "Endurance Potion", "Lifeforce Potion", "Rage/Wrath Potion", "Açık Dungeon üstü arenası"],
    },
    24: {
        "id": "moon-lord",
        "biome": "Yüzey / Gökyüzü",
        "summon": "Celestial Sigil",
        "strengths": [
            "**Sınıf çağrısı:** sırayla bir sınıf çağırır (Melee → Ranged → Magic → Summon → hepsi, tur en çok 30 sn); o sınıf **+%75 hasar** verir. Diğerleri normal vurur, bağışıklık yok.",
            "`Curse of the Moon`, `Phantasmal Deathray` ve 3 `True Eye of Cthulhu` çapraz ateşi.",
        ],
        "weaknesses": [
            "**Gerçek 4-Sınıf Multiclass Rotasyonu:** `Gaia Armor` + 4 sınıf silahı (`Solar Eruption`, `Phantasm`, `Nebula Blaze`, `Kaleidoscope`) + `Terraprisma` + `Betsy's Wrath`.",
            "`Mutant's Pact` (+1 slot) + `Betsy's Heart` dash'i ile Deathray etrafında dön.",
        ],
        "eternityDrop": {
            "name": "Chalice of the Moon",
            "effect": "`Curse of the Moon` bağışıklığı, 2 kat uçuş süresi, True Eye minyonu. İksir/istasyon buff'ları **envanterdeyken de** çalışır; slot harcama.",
        },
        "buffs": ["30'lu Piggy Bank Tüm İksirler", "Betsy's Wrath (-25 Def)", "Soaring Insignia", "Uzun gökyüzü asfalt/platform yolu"],
    },
    25: {
        "id": "champion-of-timber",
        "biome": "Yüzey Forest / Purity (Gündüz)",
        "summon": "Sigil of Champions",
        "strengths": [
            "Faz 1: Dev sincap mekası, kartopu/palamut salvosu, `Top Hat Squirrel` yıldızları ve kanca çekişi.",
            "**Faz 2 Hareket Cezası:** `Death from Above` lazer yağmuru ve oyuncunun hareket hızına göre ölçeklenen saldırı yoğunluğu!",
        ],
        "weaknesses": [
            "Faz 2'de panikle koşturmak yerine düz çizgide **sakin yürüyüş** kartoplarını boşa çıkarır.",
            "Post-ML `Solar Flare Armor` + `Zenith` + `Chalice of the Moon` + `Celestial Starboard`.",
        ],
        "eternityDrop": {
            "name": "Force of Timber",
            "effect": "Savunma kıran yaprak fırtınası, 2x hızlı kancalar. Craft: `Luminite Omniforge`.",
        },
        "buffs": ["Chalice of the Moon (Otomatik Buff'lar)", "Betsy's Wrath", "Geniş Purity zemin + üst blok sığınağı"],
    },
    26: {
        "id": "champion-of-terra",
        "biome": "Underground / Cavern",
        "summon": "Sigil of Champions",
        "strengths": [
            "Dev metal/taş solucan: **yalnızca KAFASI tam hasar alır**, gövde segmentleri aşırı zırhlıdır.",
            "Sıkıca kıvrılıp hapsetme, öngörülü mızrak/küre atışları ve lazer süpürmeleri.",
        ],
        "weaknesses": [
            "`City Buster` ile yer altında dev temiz arena aç; harita katmanıyla kafayı takip et.",
            "`Zenith` + `Terraprisma` + `Betsy's Wrath` ile sadece kafaya odaklan; kıvrılma kapanından `Betsy's Heart` dash'iyle çık.",
        ],
        "eternityDrop": {
            "name": "Force of Terra",
            "effect": "Zincir yıldırım, parry başına +%25 kritik, DoT hasarında %60 azalma, daha büyük melee silahı. Craft: `Luminite Omniforge`.",
        },
        "buffs": ["Chalice of the Moon", "Betsy's Wrath", "City Buster ile açılmış dev yeraltı arenası"],
    },
    27: {
        "id": "champion-of-earth",
        "biome": "Underworld",
        "summon": "Sigil of Champions",
        "strengths": [
            "Hasar almayan iki dev yumruk **minyon olmayan oyuncu mermilerini fiziksel olarak bloklar!**",
            "Hızlanan `Orichalcum` yaprakları ve Faz 2 takip eden ateş/palladium gayzerleri.",
        ],
        "weaknesses": [
            "Yumruk kalkanını aşan duvar-delen silahlar (`Zenith`, `Slime Rain`, `Lunar Flare`) veya minyonlar (`Terraprisma`).",
            "`Force of Terra` (`Tin` %90+ crit) ile yüksek burst; yumruk yere vurunca dikey süzül.",
        ],
        "eternityDrop": {
            "name": "Force of Earth",
            "effect": "Saldırmazken biriken şarj: saldırı hızı, can yenileme ve DR; DoT'ların 2 kat vurur.",
        },
        "buffs": ["Chalice of the Moon", "Betsy's Wrath", "Geniş temizlenmiş Underworld arenası"],
    },
    28: {
        "id": "champion-of-nature",
        "biome": "Underground Snow",
        "summon": "Sigil of Champions",
        "strengths": [
            "6 başlı elemental hidra; Eternity'de **çiftler halinde (eşzamanlı 2 baş)** saldırır + dönen deathray'ler.",
            "Aura/arena sınırı dışına çıkarsan berserk/enrage olur.",
        ],
        "weaknesses": [
            "Ekstrem 6-başlı Piercing/AoE zafiyeti: `Zenith` + `Force of Earth` + `Force of Terra` başları saniyeler içinde eritir.",
            "`City Buster` ile yeraltı buz arenası aç ve aura sınırının içinde kal.",
        ],
        "eternityDrop": {
            "name": "Force of Nature",
            "effect": "Yakındaki düşmana spor bulutu: +%20 hasar, +%10 DR ve can çalma.",
        },
        "buffs": ["Chalice of the Moon", "Betsy's Wrath", "City Buster yeraltı kar arenası"],
    },
    29: {
        "id": "champion-of-life",
        "biome": "Hallow (Gündüz)",
        "summon": "Sigil of Champions",
        "strengths": [
            "Kalıcı ateş çemberi arenası kaçış alanını daraltır + dönen deathray'ler ve kaktüs/arı dalgaları.",
            "**Ağır DoT Direnci:** `Daybroken`, `Celled` vb. zamanla hasar etkileri ağır biçimde kesilir!",
        ],
        "weaknesses": [
            "Düşük HP havuzuna karşı saf doğrudan **Burst DPS** (`Zenith` + `Force of Nature` + `Force of Terra`).",
            "Ateş çemberi sınırına yakın kontrollü uçuş ve deathray için dash saklama.",
        ],
        "eternityDrop": {
            "name": "Force of Life",
            "effect": "Güçlü kanat; uçarken bıraktığın çiçekleri toplayınca +%20 hasar, +%8 DR, can yenileme. Olduğun yerde süzülünce tek vuruşluk kabuk.",
        },
        "buffs": ["Chalice of the Moon", "Betsy's Wrath", "Açık Hallow gündüz arenası"],
    },
    30: {
        "id": "champion-of-shadow",
        "biome": "Corruption / Crimson (Gece)",
        "summon": "Sigil of Champions",
        "strengths": [
            "Gölge küreleri fırlatır; bunlar düşman mermisidir, boss'u korumaz. Boss her an hasar alır.",
            "Hasar almayan gölge klon dash zincirleri ve ekran boyu tırpan bullet-hell.",
        ],
        "weaknesses": [
            "Küreleri temizlemeye uğraşma, hasarı doğrudan boss'a ver.",
            "`Force of Life` yüksek DR + `Force of Earth` saldırı hızı; klon dash sırasını geniş kavisle atlat.",
        ],
        "eternityDrop": {
            "name": "Force of Death",
            "effect": "10 sn'de bir Shadow Tendrils, çapraz gölge dash'i ve 4 sn'de bir dokunulmaz dash (iyileştiren tırpanla).",
        },
        "buffs": ["Chalice of the Moon", "Betsy's Wrath", "Açık Corruption/Crimson gece arenası"],
    },
    31: {
        "id": "champion-of-spirit",
        "biome": "Underground Desert (Doğal Duvar Önü)",
        "summon": "Sigil of Champions",
        "strengths": [
            "10 sn süren, hasar almadığı bir faz ve %50 hasar azaltan eller (elleri değil gövdeyi vur).",
            "Oyuncuyu yakalayıp kendini iyileştiren Grab saldırısı ve yeraltı çöl ruh alevleri.",
        ],
        "weaknesses": [
            "Hasar almadığı fazda yalnız kaç; tutulursan hemen kurtul, tuttuğu sürece canını yeniler.",
            "`City Buster` ile arka plan duvarını koruyarak geniş arena aç.",
        ],
        "eternityDrop": {
            "name": "Force of Spirit",
            "effect": "200 canla dirilme, +%15 iyileştirme, iksirle 150 fazla can, her sınıfla ölçeklenen kamçılar.",
        },
        "buffs": ["Chalice of the Moon", "Doğal duvarlı geniş Underground Desert arenası"],
    },
    32: {
        "id": "champion-of-will",
        "biome": "Ocean",
        "summon": "Sigil of Champions",
        "strengths": [
            "Aralıksız çapraz yukarıdan ram hücumları (`Duke Fishron` üstü tempo) ve yoğun mermi ızgaraları (grid).",
            "Panik uçuşunu cezalandıran takipçi şok dalgaları.",
        ],
        "weaknesses": [
            "Sıkı dairesel döngü + `Betsy's Heart` dash + **`Force of Spirit`** dirilme (revive) güvencesi.",
            "Soul Toggles'tan **Minimal Effects Preset** açarak mermi ızgarasında temiz koridor gör.",
        ],
        "eternityDrop": {
            "name": "Force of Will",
            "effect": "Sancaklı gladyatör ruhu, art arda vuruşta artan hasar, güçlendirilmiş binekler, Midas.",
        },
        "buffs": ["Chalice of the Moon", "Minimal Effects Preset", "Geniş Okyanus gökyüzü arenası"],
    },
    33: {
        "id": "eridanus",
        "biome": "Space (Uzay Katmanı)",
        "summon": "Sigil of Champions",
        "strengths": [
            "4 Celestial Pillar fazı: Solar dash, Vortex konum sapması, Nebula küreleri ve **Stardust zaman durdurma (time-stop)**!",
            "Uzayda düşük yerçekimi ve çok yüksek tekil vuruş hasarı.",
        ],
        "weaknesses": [
            "`Chalice of the Moon` ile uzay yerçekimini tamamen kontrol et; `Stardust` time-stop öncesi güvenli koridora geç.",
            "8 temel Force'un en güçlü kombinasyonu (`Force of Spirit` + `Force of Death` + `Force of Life`) + `Solar`/`Zenith`.",
        ],
        "eternityDrop": {
            "name": "Starstep Crystal",
            "effect": "**`Eridanus Armor`** (oyunda `Cosmic Hat/Battleplate/Starstompers`; sırayla 4 sınıfı güçlendirir) ve **`Force of Cosmos`** malzemesi. Kod adı: Starstep Crystal.",
        },
        "buffs": ["Chalice of the Moon", "Minimal Effects Preset", "Temiz Uzay arenası"],
    },
    34: {
        "id": "abominationn",
        "biome": "Yüzey (Geniş Açık Alan)",
        "summon": "Abominationn's Curse",
        "strengths": [
            "**`Abominable Presence`:** can çalma kapalı. (2.0'da Defense/DR/dodge'a dokunmaz.)",
            "Kaçılamayan dar arena çemberi, ekran boyu tırpan duvarları ve `Abominable Fang` debuff'ı.",
        ],
        "weaknesses": [
            "Post-Eridanus **`Eridanus Armor`** (4-sınıf rotasyonu) + **`Force of Cosmos`** + **`Force of Spirit`** (revive) + **`Sparkling Adoration`** (`1.25x` Graze).",
            "`Precision Seal` (küçük hitbox) ile tırpan duvarlarında ritmik mikro-dodge.",
        ],
        "eternityDrop": {
            "name": "Anabasis Cell",
            "effect": "`Abominable Fang`/`Abominable Presence` bağışıklığı; ölümcül vuruşta **1 canla hayatta kalma** (can dolunca yenilenir). `Styx Armor` ile %20'ye kadar DR. Graze VERMEZ: 1.30x için `Burning Desire`.",
        },
        "buffs": ["Chalice of the Moon", "Betsy's Wrath", "Translucent Projectiles AÇIK", "Engelsiz dev yüzey arenası"],
    },
    35: {
        "id": "mutant",
        "biome": "Yüzey (Dev Engelsiz Arena)",
        "summon": "Mutant's Curse",
        "strengths": [
            "**`Mutant Presence`** (Eternity Faz 2 · Masochist tüm savaş): dodge kapalı, can çalma kapalı, graze yarıçapı yarı, iyileştirme 0.8x. 2.0'da Defense/DR'yi YARILAMAZ.",
            "`Mutant Fang` (-10 Defense, -%30 DR, -%10 saldırı hızı ve ağır can kaybı), çok hızlı bullet-hell ve `Phantasmal Deathray` dizileri.",
        ],
        "weaknesses": [
            "Dodge'a güvenme. Çekirdek: 4 Mega Soul (`Universe`/`Dimensions`/`Terraria`/`Master`) + `Burning Desire` (graze `1.30x`) + `Anabasis Cell` (1 canla hayatta kalma).",
            "Deterministik saldırı sırasını ezberle; `Diffractor Blaster` / `Dragon's Demise` / `Zenith` ile fazları hızla erit.",
        ],
        "eternityDrop": {
            "name": "Mutant Eye",
            "effect": "`Mutant Fang` bağışıklığı, Graze tavanı +%25, 60 sn'de bir ekrandaki mermileri silen Graze Bomb. `Eternal Energy` ile **`Soul of Eternity`**, `Styx Gazer` ve `The Penetrator` yapılır.",
        },
        "buffs": ["Chalice of the Moon", "Minimal Effects + Translucent Projectiles", "Tamamen temiz dev yüzey arenası"],
    },
}


# ---------------------------------------------------------------------------
# 2. Item Axis Attribution & Progression-Gated Alternatives Database
# ---------------------------------------------------------------------------

AXIS_SHORT = {
    "burst": "Burst",
    "pierce": "Pierce",
    "homing": "Homing",
    "mobility": "Mobility",
    "def_dr": "Def/DR",
    "sustain": "Sustain",
    "debuff": "Debuff",
}

# Curated progression-gated alternatives:
# Each entry: (alt_name, min_boss_order, delta_points, turkish_note)
# min_boss_order guarantees NEVER suggesting an item gated behind the current or a later boss!
AMMO_ITEMS = set(sb.WEAPON_AMMO.values()) | {
    "Jester's Arrow", "Frostburn Arrow", "Frostburn/Jester's Arrow",
    "Holy/Jester's Arrow", "Holy Arrows", "Ichor/Holy Arrows", "Venom/Ichor Arrows",
    "Luminite Arrows", "Ichor Arrows",
    "Meteor Shot", "Ichor/Crystal Bullets", "Chlorophyte Bullets",
    "Luminite Bullets", "Chlorophyte/Luminite",
    "Ichor/Crystal Darts", "Crystal/Cursed Darts", "Ichor Darts",
    "Rocket III",
}



def split_weapons(cand: sb.CandidateBuild) -> Tuple[List[str], List[str], Dict[str, str], bool, str]:
    """
    Return (main weapons, support weapons, ammo per weapon, is_rotation, rotation note),
    exactly as the scoring engine reads the candidate.
    """
    weapons, _ = sb.parse_primary_weapons(cand.weapons)
    ammo = {w: a for w, a in re.findall(r"`([^`]+)`\s*\(`([^`]+)`\)", cand.weapons)}
    support = sb.parse_backtick_items(cand.support_weapons)
    is_rotation = len(weapons) > 1
    note = ""
    if is_rotation:
        note = {
            "Gaia Armor": "Her sınıfa bonus verdiği için Moon Lord'un çağırdığı sınıfa geçip +%75 hasarı kullanabilirsin.",
            "Eridanus Armor": "Eridanus Armor aktif sınıfı sırayla değiştirir (sırası gelen sınıfa ek +%55 hasar, +%20 kritik, +%30 hız); silahı onunla birlikte değiştir.",
        }.get(cand.armor.strip("`"), "Menzile ve faza göre silah değiştir. DPS, en iyi silahın %65'i + ortalamanın %35'i olarak hesaplanır.")
    return weapons, support, ammo, is_rotation, note


STAT_LABELS: Tuple[Tuple[str, str, bool], ...] = (
    ("def", "{:+g} Defense", False), ("hp", "{:+g} maks. can", False), ("dr", "{:+g}% DR", True),
    ("dmg", "{:+g}% hasar", True), ("crit", "{:+g}% kritik", True), ("atk_spd", "{:+g}% saldırı hızı", True),
    ("tin_cap", "isabetle +{:g}%'e kadar kritik", True), ("adam_spd", "{:+g}% atış hızı (güdümlüde yarısı)", True),
    ("apen", "{:+g} zırh delme", False), ("minions", "{:+g} minyon slotu", False), ("regen", "{:+g} can/sn", False),
    ("sentries", "{:+g} nöbetçi slotu", False), ("dmg_arrow", "{:+g}% ok hasarı", True), ("dmg_ammo", "{:+g}% mermi hasarı", True),
    ("lifesteal", "can çalma", False), ("heal_mult", "{:+g}% iksir iyileştirmesi", True), ("overheal", "{:g} fazla can", False),
    ("dodge", "~{:g}% dodge", True), ("graze", "{:g}%'e kadar graze hasarı", True), ("revive", "ölümden döndürür ({:g} can)", False),
    ("iframe", "uzun i-frame", False), ("yoyo", "ikinci yoyo (yalnız yoyo silahlarında)", False), ("precision", "Precision Mode", False), ("active_dash", "dash", False),
    ("mobility", "hareket {:+g}", False), ("debuff_imm", "debuff bağışıklığı", False), ("effect_dps", "~{:g} ek DPS (tahmin)", False),
)


def describe(name: str, weapon_cls: Optional[str] = None) -> str:
    """Turkish stat summary built from the engine's own row, so the text cannot drift from the maths.
    weapon_cls: name the helmet for this class; without it all helmets are listed."""
    if name == "Wizard Enchantment":
        return "Altındaki Enchantment'ı Force seviyesine çıkarır"
    row = sb.ACCESSORY_DB.get(name) or sb.ARMOR_DB.get(name) or next((t[name] for t in sb.ARMOR_PIECES if name in t), None)
    if sb.PIECE_JOIN in name:
        row = {k: v for k, v in sb.armor_row(name, weapon_cls or "Melee").items() if k != "helmet"}
    if row and "by_cls" in row:
        if weapon_cls is None:
            return "; ".join(describe(name, c) for c in row["by_cls"])  # type: ignore[attr-defined]
        row = sb.armor_row(name, weapon_cls)
    if row:
        parts = [fmt.format(round(float(row[k]) * (100 if pct else 1), 1)) for k, fmt, pct in STAT_LABELS if row.get(k)]  # type: ignore[arg-type]
        by_class = {c: [f.format(round(float(row[f"{k}_{c}"]) * 100, 1)) for k, f, _ in STAT_LABELS if f"{k}_{c}" in row] for c in sb.WEAPON_CLASSES}  # type: ignore[arg-type]
        if by_class["Melee"] and ("atk_spd_Melee" in row or row.get("cls") == "Melee" and "atk_spd" in row):
            by_class["Melee"].append("(hız kırbaçta da)")
        parts += [f"{c}: {' '.join(v)}" for c, v in by_class.items() if v]
        if "helmet" in row:
            parts.insert(0, f"`{row['helmet']}` ile")
        if "cls" in row and any(k in row for k in sb.CLASS_KEYS):
            parts.append(f"hasar/kritik/hız yalnız {str(row['cls']).replace('+', ' ve ')}")
        if "rotation" in row:
            parts.append("aktif sınıfa ek +%55 hasar, +%20 kritik, +%30 hız")
        if name == "Styx Armor":
            parts.append("can için bar dolmadan set tuşuna bas: her jeton 12 can verir, dolu barda ise can yerine büyük saldırı yapar")
        text = ", ".join(parts) or "bu dövüşte sayısal katkısı yok"
        return re.sub(r"([+-]?[0-9.]+)%", lambda m: ("-%" + m[1][1:]) if m[1][0] == "-" else ("+%" + m[1][1:]) if m[1][0] == "+" else "%" + m[1], text)
    m = sb.MOUNT_DB.get(name)
    if m:
        air = {"infinite": "sınırsız uçuş", "hover": "süreli havada kalma", "timed": "kısa uçuş"}.get(str(m["air"]), "yerde koşar, zıplar")
        # 1 px/tick = 5.11 mph on the in-game Stopwatch
        return f"~{float(m['speed']) * 5.11:.0f} mph, {air}, hitbox +{m['hitbox']} px · {m['src']}"  # type: ignore[arg-type]
    w = sb.WEAPON_DB.get(name)
    if w:
        note = f"{w['cls']}: {w['dmg']} hasar, useTime {w['use']}, kullanım başına ~{w.get('proj', 1.0)} isabet"
        if w.get("minion"):
            note += f", {'nöbetçi' if w.get('sentry') else 'minyon'}"
        if w.get("tag"):
            note += f", minyonlara vuruş başına +{w['tag']} hasar"
        if w.get("mana"):
            note += f", {w['mana']} mana"
        if w.get("apen"):
            note += f", {w['apen']} zırh delme"
        return note
    return ""


def _axis_profile(name: str, slot: str, is_primary_weapon: bool) -> Tuple[Dict[str, float], str]:
    """Return (axis responsibility weights, concise Turkish reason) for an item."""
    n = name.lower()

    if slot == "weapon":
        if "betsy's wrath" in n:
            return ({"debuff": 4.5, "burst": 2.0, "pierce": 0.6}, "Düşmana Eternity'de -25 (Classic/Expert -40) Defense (`Betsy's Curse`) kırarak tüm takım/silah DPS'ini katlar")
        if "golden shower" in n:
            return ({"debuff": 3.8, "burst": 1.4, "pierce": 0.6}, "Düşmana -15 Defense (`Ichor`) uygulayarak zırhlı bosslara hasarı artırır")
        if "zenith" in n or "styx gazer" in n or "gemini glaives" in n:
            return ({"burst": 5.2, "pierce": 4.2, "homing": 4.2}, "Duvar/kalkan aşan zirve çoklu-vuruş ve kesintisiz ana DPS kaynağı")
        if any(k in n for k in ("stormbow", "jester", "vilethorn", "demon scythe", "hellwing", "terra blade", "night's edge", "star cannon", "super star", "slime rain", "lunar flare", "last prism")):
            mult = 1.25 if is_primary_weapon else 0.72
            return ({k: v * mult for k, v in {"burst": 4.2, "pierce": 4.8, "homing": 2.2}.items()}, "Yüksek delici (Piercing) / alan hasarıyla çoklu hitbox ve fazları hızla eritir")
        if any(k in n for k in ("terraprisma", "sanguine", "xeno", "dragon", "imp", "flinx", "frog", "bee", "typhoon", "chlorophyte", "snowman", "s.d.m.g.", "vortex", "nebula", "dragon's breath")):
            mult = 1.25 if is_primary_weapon else 0.75
            return ({k: v * mult for k, v in {"burst": 3.6, "homing": 5.0, "pierce": 1.8}.items()}, "Otonom / güdümlü (Homing) yapısıyla kaçış sırasında %100 DPS uptime sağlar")
        mult = 1.2 if is_primary_weapon else 0.70
        return ({k: v * mult for k, v in {"burst": 4.0, "pierce": 2.4, "homing": 2.6}.items()}, "Aşamanın en yüksek verimli ana/destek hasar kaynağı")

    if slot == "support":
        if "betsy's wrath" in n:
            return ({"debuff": 4.2, "burst": 1.6}, "Düşmana Eternity'de -25 (Classic/Expert -40) Defense (`Betsy's Curse`) kırarak tüm silahların DPS'ini katlar")
        if "golden shower" in n:
            return ({"debuff": 3.4, "burst": 1.2}, "Düşmana -15 Defense (`Ichor`) uygulayarak zırhlı bosslara hasarı artırır")
        if any(k in n for k in ("kaleidoscope", "snapthorn", "spinal tap", "durendal", "dark harvest")):
            return ({"burst": 1.6, "homing": 1.6}, "Bedava whip-tag hasar/kritik bonusu ile pasif minyonları güçlendirir")
        if any(k in n for k in ("ballista", "houndius", "nimbus", "clinger", "lightning aura")):
            return ({"pierce": 1.8, "homing": 1.6}, "Bedava sentry/alan slotunu doldurarak sıfır eforla pasif DPS ekler")
        return ({"homing": 2.6, "burst": 1.4}, "Bedava 1–2 minyon slotunu doldurarak kaçış sırasında kesintisiz pasif DPS sağlar")

    if slot == "armor":
        if "flinx fur coat" in n:
            return ({"homing": 1.6, "def_dr": 1.4}, "+1 bedava minyon slotu ve +%5 summon hasarıyla karma zırhın çekirdeği")
        if "valhalla knight" in n:
            return ({"sustain": 4.2, "def_dr": 3.2, "homing": 1.4}, "+4 HP/s dev can yenileme, 24 Def ve +%30 summon hasarı (karma zırh kralı)")
        if "red riding" in n or "shinobi infiltrator" in n:
            return ({"burst": 2.4, "def_dr": 2.0, "homing": 1.4}, "Yüksek sınıf kritik/hasar + +%20–%25 pasif summon/sentry sinerjisi")
        if "frost breastplate" in n or "turtle scale mail" in n or "diamond robe" in n or "wizard hat" in n:
            return ({"burst": 2.2, "def_dr": 2.2}, "Karma zırh parçası: tam set bonusuna gerek kalmadan daha yüksek ham stat")
        if "helmet" in n or "mask" in n or "headgear" in n or "greaves" in n or "pants" in n or "leggings" in n:
            return ({"def_dr": 2.4, "burst": 1.6}, "Karma zırh parçası: yüksek savunma ve sınıf kritik/hasar katkısı")
        if "styx" in n:
            return ({"burst": 2.4, "def_dr": 3.2, "sustain": 2.6, "mobility": 1.2}, "Styx enerjisi")
        if "eridanus" in n:
            return ({"burst": 2.8, "homing": 1.8, "def_dr": 2.6, "sustain": 1.4}, "10 sn'de bir dönen 4-sınıf kutsamasıyla dev Multiclass burst çarpanı")
        if "gaia" in n:
            return ({"burst": 2.2, "debuff": 2.5, "def_dr": 2.6}, "All-Class statlarıyla Moon Lord'un sınıf çağrısına (+%75 hasar) uyar")
        if "hallowed" in n:
            return ({"def_dr": 3.6, "sustain": 2.8, "mobility": 1.4}, "`Holy Protection` (dodge; bekleme 30 sn, Eternity'de 45 sn) ile ölümcül darbeleri sıfırlar")
        if "nekomi" in n:
            return ({"burst": 2.0, "def_dr": 2.2, "sustain": 2.8}, "Graze enerjisiyle can yenileme ve patlama hasarı sağlayan Multiclass set")
        if "beetle" in n or "solar" in n or "turtle" in n or "molten" in n or "titanium" in n:
            return ({"def_dr": 4.5, "sustain": 1.8, "burst": 1.6}, "Yüksek taban Defense / DR bariyeri ile Hits-To-Die (EHP) çekirdeği")
        return ({"def_dr": 3.0, "burst": 2.2, "sustain": 1.4}, "Sınıf hasar/kritik bonusu ve aşama savunma tabanı")

    # Accessories / Enchantments / Forces / Souls
    if "wizard enchantment" in n:
        return ({"burst": 2.6, "pierce": 1.6, "homing": 1.4}, "Alt slottaki Enchantment'ı Post-ML Force seviyesine çıkararak dev çarpan sağlar")
    if "abominable wand" in n:
        return ({"sustain": 5.2, "burst": 2.4, "debuff": 2.6}, "Ölümcül vuruşta 1 canla hayatta kalma")
    if "sparkling adoration" in n:
        return ({"burst": 2.8, "sustain": 2.4, "debuff": 1.2}, "Graze ile `1.25x` çarpımsal hasar")
    if "betsy's heart" in n:
        return ({"mobility": 4.8, "debuff": 2.8, "sustain": 1.6}, "Ateşli dash")
    if "heart of the master" in n:
        return ({"mobility": 3.8, "burst": 2.2, "debuff": 3.0, "def_dr": 2.2}, "`Betsy's Heart` dash + `Precision Seal` + +%20 hasar + event bağışıklıkları")
    if "chalice of the moon" in n:
        return ({"mobility": 3.0, "debuff": 3.8, "sustain": 2.6, "def_dr": 2.4}, "Neredeyse tüm vanilla buff'lar, +%100 uçuş, yerçekimi ve debuff bağışıklığı")
    if "soul of the universe" in n:
        return ({"burst": 4.4, "pierce": 2.6, "homing": 2.6}, "4 Class Soul birleşimiyle tüm sınıflarda nihai hasar/kritik/hız çarpanı")
    if "soul of dimensions" in n:
        return ({"mobility": 5.0, "def_dr": 3.2, "sustain": 2.4, "debuff": 2.4}, "Tek slotta sınırsız uçuş, anında durma, dash ve Colossus savunma paketi")
    if "soul of terraria" in n:
        return ({"burst": 2.4, "def_dr": 2.4, "sustain": 2.6, "pierce": 1.8}, "9 Force'un tamamını tek slotta birleştirir (stat + pasif zirvesi)")
    if "soul of the master" in n:
        return ({"def_dr": 3.4, "debuff": 4.2, "sustain": 3.2, "mobility": 2.8}, "7 Eternity kombosunu tek slotta toplar: ağır DR, dash ve tam debuff kalkanı")
    if "force of spirit" in n or "spectre enchantment" in n or "fossil enchantment" in n:
        return ({"sustain": 4.4, "def_dr": 1.4}, "Ölümcül darbede dirilme (Revive) + ruh/kemik iyileştirmesi")
    if "force of life" in n or "beetle enchantment" in n or "titanium enchantment" in n:
        return ({"def_dr": 4.0, "mobility": 2.0, "sustain": 2.2}, "Yüksek DR katmanı + kanat uçuşu / hasar azaltma kalesi")
    if "force of earth" in n or "adamantite enchantment" in n or "terra force" in n or "tin enchantment" in n:
        return ({"burst": 3.2, "pierce": 2.0, "def_dr": 1.4}, "Atış hızı / %90+ kritik rampası ile saf DPS ölçekleme motoru")
    if "force of death" in n or "force of nature" in n or "force of cosmos" in n or "force of will" in n or "force of timber" in n:
        return ({"burst": 3.0, "homing": 2.4, "mobility": 2.0}, "Force-seviyesi çoklu pasif saldırı, debuff ve stat sinerjisi")
    if any(k in n for k in ("wings", "starboard", "soaring insignia", "boots", "shield of cthulhu", "deer sinew", "oxygen tank", "ninja gear", "cloud in a bottle", "jungle enchantment")):
        return ({"mobility": 4.5, "def_dr": 1.0}, "Dikey/yatay kaçış hızı, uçuş süresi ve dash i-frame temel mobilitesi")
    if any(k in n for k in ("dubious", "bionomic", "pure heart", "galactic globe", "supreme deathbringer", "reinforced plating", "bezoar", "worm scarf", "brain of confusion", "ground stick", "slimy shield", "necromantic brew", "queen's stinger")):
        return ({"def_dr": 2.8, "debuff": 3.6, "sustain": 2.2, "mobility": 1.4}, "Çoklu debuff bağışıklığı, DR/Defense ve slot konsolidasyonu")
    if any(k in n for k in ("essence", "emblem", "lump of flesh", "mutant antibodies", "bee enchantment", "molten enchantment", "spooky enchantment", "shroomite enchantment", "forbidden enchantment", "ninja enchantment", "gladiator enchantment", "tungsten enchantment", "cactus enchantment", "boreal")):
        return ({"burst": 2.8, "pierce": 1.8, "homing": 1.8}, "Doğrudan sınıf/mermi hasar, kritik ve pasif DPS çarpanı")
    return ({"sustain": 2.4, "def_dr": 2.0, "debuff": 1.6}, "Dengeli hayatta kalma ve yapısal slot desteği")


def item_axis_profile(name: str, slot: str, is_primary_weapon: bool) -> Tuple[Dict[str, float], str]:
    if slot == "mount":
        return {"mobility": 5.0}, describe(name)
    axes, fallback = _axis_profile(name, slot, is_primary_weapon)
    if name in ("Golden Shower", "Betsy's Wrath"):
        return axes, fallback
    return axes, describe(name) or fallback


def get_alternatives(
    name: str, slot: str, equipped: Sequence[str], boss: sb.BossProfile, diff_key: str,
    total: float, score_with: Callable[[str], float], mount: Optional[str], weapon_cls: Optional[str],
) -> List[Dict[str, object]]:
    """Best 2 obtainable swaps for the same role, with the score change measured by the engine."""
    table = next((t for t in sb.ARMOR_PIECES if name in t), None) if slot == "armor" else None
    options = [p for p in table if p != name and sb.piece_gate(p) <= boss.index] if table else sb.swap_options(name, slot, equipped, boss.index, diff_key, mount, weapon_cls=weapon_cls)
    found = [(score_with(alt), alt) for alt in options]
    found.sort(key=lambda x: (-x[0], x[1]))
    return [{"name": n, "delta": round(sc - total, 1), "note": describe(n, weapon_cls)} for sc, n in found[:2]]


def compute_item_breakdown(
    boss: sb.BossProfile,
    diff_key: str,
    cand: sb.CandidateBuild,
    score_entry: Dict[str, object],
    weapons: List[str],
    support_weapons: List[str],
    armor_pieces: List[str],
    accessories: List[str],
    weapon_ammo: Dict[str, str],
    mount: Optional[str],
) -> List[Dict[str, object]]:
    """
    Layer 5 Leave-One-Out Ablation:
    Measures each item's real marginal score delta (FullScore - AblatedScore)
    under the scoring engine and normalizes so sum(item.points) === total identically.
    """
    w = boss.weights
    axes: Dict[str, float] = score_entry["axes"]  # type: ignore[assignment]
    total = float(score_entry["total"])
    best_reforge = str(score_entry["reforge"])
    max_possible = sum(w[k] * 10.0 for k in w)
    axis_pools = {k: (100.0 * w[k] * float(axes[k]) / max_possible) for k in w}

    items_meta: List[Tuple[str, str, Dict[str, float], str]] = []
    equipped_names = set()

    for idx, wname in enumerate(weapons):
        if wname in equipped_names:
            continue
        equipped_names.add(wname)
        prof, reason = item_axis_profile(wname, "weapon", is_primary_weapon=(idx == 0))
        items_meta.append((wname, "weapon", prof, reason))

    for sp in support_weapons:
        if sp in equipped_names:
            continue
        equipped_names.add(sp)
        prof, reason = item_axis_profile(sp, "support", is_primary_weapon=False)
        items_meta.append((sp, "support", prof, reason))

    for ap in armor_pieces:
        if ap in equipped_names:
            continue
        equipped_names.add(ap)
        prof, reason = item_axis_profile(ap, "armor", is_primary_weapon=False)
        items_meta.append((ap, "armor", prof, reason))

    for acc in accessories:
        if acc in equipped_names:
            continue
        equipped_names.add(acc)
        prof, reason = item_axis_profile(acc, "accessory", is_primary_weapon=False)
        items_meta.append((acc, "accessory", prof, reason))

    if mount:
        prof, reason = item_axis_profile(mount, "mount", is_primary_weapon=False)
        items_meta.append((mount, "mount", prof, reason))

    # Which axes each item serves (for topAxes only)
    item_axis_contrib: List[Dict[str, float]] = [{} for _ in items_meta]
    for axis_k, pool_val in axis_pools.items():
        denom = sum(m[2].get(axis_k, 0.08) for m in items_meta)
        for i, m in enumerate(items_meta):
            share = pool_val * (m[2].get(axis_k, 0.08) / denom)
            item_axis_contrib[i][axis_k] = share

    def score_with(iname: str, slot: str, repl: str) -> float:
        """Score with `iname` swapped for `repl` ("" = removed), same reforge."""
        def swap(names: Sequence[str]) -> List[str]:
            return [x for x in (repl if n == iname else n for n in names) if x]
        ov_weps, ov_armor, accs, build = None, None, accessories, cand
        if slot == "weapon":
            ov_weps = " + ".join(f"`{x}`" for x in swap(weapons)) or "`Copper Shortsword`"
        elif slot == "armor":
            ov_armor = sb.PIECE_JOIN.join(repl if p == iname else p for p in armor_pieces)
        elif slot == "accessory":
            accs = swap(accessories)
        else:
            build = replace(cand, support_weapons=", ".join(f"`{x}`" for x in swap(support_weapons)))
        return float(sb.evaluate_v3(build, boss, diff_key, best_reforge, equipped_accessories=accs,
                                    override_weapons=ov_weps, override_armor=ov_armor,
                                    mount=(repl or None) if slot == "mount" else mount)["score"])

    # Leave-one-out: score lost when the item is removed; the floor keeps items that only matter together visible
    ablation_weights = [max(0.8, total - score_with(iname, slot, "")) for iname, slot, _, _ in items_meta]
    raw_points = [total * (aw / sum(ablation_weights)) for aw in ablation_weights]

    # Round to 1 decimal and absorb any rounding delta into the highest-scoring item
    rounded = [round(p, 1) for p in raw_points]
    diff_rem = round(total - sum(rounded), 1)
    if rounded and abs(diff_rem) >= 0.05:
        top_idx = max(range(len(rounded)), key=lambda i: rounded[i])
        rounded[top_idx] = round(rounded[top_idx] + diff_rem, 1)

    # Compute roles, percentages, topAxes, and progression-gated alternatives
    breakdown: List[Dict[str, object]] = []
    sorted_vals = sorted(rounded, reverse=True)
    crit_threshold = sorted_vals[1] if len(sorted_vals) > 1 else sorted_vals[0]

    for i, (iname, slot, _, reason) in enumerate(items_meta):
        pts = rounded[i]
        pct = round(100.0 * pts / total) if total > 0 else 0
        if pct >= 16 or (pts >= crit_threshold and pts >= 11.0):
            role = "Kritik"
        elif pct >= 9 or pts >= 7.5:
            role = "Çekirdek"
        else:
            role = "Destek"

        top2 = sorted(item_axis_contrib[i].items(), key=lambda kv: kv[1], reverse=True)[:2]
        top_axes = [AXIS_SHORT[k] for k, _ in top2]
        alts = get_alternatives(
            iname, slot, armor_pieces if slot == "armor" else accessories if slot == "accessory" else weapons + support_weapons,
            boss, diff_key, total, lambda alt, n=iname, sl=slot: score_with(n, sl, alt), mount, sb.build_armor_cls(cand),
        )

        entry_obj: Dict[str, object] = {
            "name": iname,
            "slot": slot,
            "subRole": sb.infer_sub_role(iname, slot),
            "points": pts,
            "pct": pct,
            "role": role,
            "reason": reason,
            "topAxes": top_axes,
            "alternatives": alts,
        }
        if slot == "weapon" and iname in weapon_ammo:
            entry_obj["ammo"] = weapon_ammo[iname]
        breakdown.append(entry_obj)

    return breakdown


# ---------------------------------------------------------------------------
# 3. Item Parser & Sprite URL Resolver
# ---------------------------------------------------------------------------

FARGO_ITEMS = {
    "Trojan Squirrel", "Cursed Coffin", "Deviantt (2.0)", "Deviantt",
    "Banished Baron", "Lifelight", "Champion of Timber", "Champion of Terra",
    "Champion of Earth", "Champion of Nature", "Champion of Life",
    "Champion of Shadow (Death)", "Champion of Shadow", "Champion of Spirit",
    "Champion of Will", "Eridanus, Champion of Cosmos", "Abominationn", "Mutant",
    "Squirrel Coat of Arms", "Cursed Urn", "Devious Aestheticus",
    "Mechanical Lure", "Crystalline Effigy", "Sigil of Champions", "Abominationn's Curse",
    "Box of Gizmos", "Slimy Shield", "Agitating Lens", "Accursed Ankh",
    "Rotting Heart", "Gutted Heart", "The Queen's Stinger", "Necromantic Brew",
    "Deer Sinew", "Sparkling Adoration", "Pungent Eyeball", "Gelic Wings",
    "Rusted Oxygen Tank", "Ground Stick", "Reinforced Plating", "Fused Lens",
    "Life Revitalizer", "Magical Bulb", "Lihzahrd Treasure Box", "Betsy's Heart",
    "Mutant Antibodies", "Precision Seal", "Celestial Rune", "Chalice of the Moon",
    "Starstep Crystal", "Anabasis Cell", "Mutant Eye", "Mutant's Pact",
    "Supreme Deathbringer Fairy", "Pure Heart", "Dubious Circuitry",
    "Biotonic", "Lithospheric Lantern", "Verdant Doomsayer Mask", "Mark of the Master",
    "Zephyrus Boots", "Aeolus Boots",
    "Nekomi Armor", "Gaia Armor", "Eridanus Armor", "Styx Armor",
    "Slime King's Slasher", "Leash of Cthulhu", "Twinrangs", "Refractor Blaster",
    "The Dicer", "The Blender", "Dragon's Breath", "Slime Rain", "The Big Sting",
    "Styx Gazer", "Gemini Glaives", "Sparkling Love", "The Penetrator",
    "Remote Control",
    "Acorn Hammer", "Sparkthrower", "Soulpiercer", "Ghastlight", "Vagrant Curse",
    "Force of Timber", "Force of Terra", "Force of Earth",
    "Force of Nature", "Force of Life", "Force of Spirit", "Force of Death",
    "Force of Will", "Force of Cosmos",
    "Soul of Terraria", "Soul of the Universe", "Soul of Dimensions",
    "Soul of the Master", "Soul of Eternity",
    "Berserker's Soul", "Sniper's Soul", "Arch Wizard's Soul", "Conjurist's Soul",
    "Colossus Soul", "Supersonic Soul", "Flight Mastery Soul", "Trawler Soul", "World Shaper Soul",
    "Mutant's Gift", "Instahouse", "Instabridge", "Double Obsidian Instabridge",
    "City Buster", "Battle Cry", "The Squirrel Workshop", "Instachamber",
    "Staff of Unleashed Ocean", "Crucible of the Cosmos", "Deviating Energy",
    "Abominable Energy", "Eternal Energy", "Eternity Advisor",
    "Burning Desire", "Diffractor Blaster", "Dragon's Demise", "Nuke Fishron", "Omniscience Staff", "Mutant's Curse",
    "Splintering Chainsaw", "Acorn Cannon", "Boreal Staff", "Dynamite Squirrel Staff", "Ommatophore Staff",
    "Organ Pile", "Desert Eagle", "Mantis Blade", "Gilded Sceptre", "Sisyphean Gauntlet", "Spirit Longbow",
    "Nekhakha", "The Blastbiter", "Mind Break", "Bursting Bulb", "Jade Dragon", "Lightning Glaive", "Silver Skewer",
    "Rocksong", "Death Bloom", "Rolling Cactus Staff", "Vineslinger", "Mahoguny", "Overgrown Key", "Hive Staff",
    "The Small Sting", "The Bone Zone", "Dark Tome", "Flesh Hand", "Captain's Handcannon", "The Pirate Canon",
    "Slime Queen's Scepter", "The Baron's Tusk", "Naval Rustrifle", "Rose Tinted Visor", "Decrepit Airstrike Remote",
    "Destroyer Gun", "Voltaic Chain", "The Destroyer Whip", "Enchanted Lifeblade", "Crystalline Congregation",
    "Lightslinger", "Expixive Staff", "The Rockslide", "Runeflame Staff", "Fish Stick", "Prisma Regalia", "Hell Zone",
    "Rockeater Launcher", "Big Brain Buster", "Slime Slinging Slasher", "The Regurgitator", "Twilight Compendium",
    "Destruction Cannon", "The Landslide", "Umbra Regalia", "Crystal Skull", "Deerclawps", "Dread Shell",
    "Eurus Socks", "Freezing Lungs", "Ice Queen's Tiara", "Pumpking's Cape", "Saucer Control Console",
    "Nymph's Perfume", "Squeaky Toy", "Wretched Pouch", "Wyvern Feather", "Devilshield", "Hallowed Pendant",
    "Cosmic Core", "Adept Armor", "Explorer Armor", "Bramblemage Armor", "Squirreltech Armor",
}

EXACT_SPRITE_OVERRIDES: Dict[str, Tuple[str, str, str]] = {
    "Trojan Squirrel": ("fargo", "Trojan_Squirrel.png", "boss"),
    "King Slime": ("terraria", "King_Slime.png", "boss"),
    "Beetle Scale Armor": ("terraria", "Beetle_armor.png", "armor"),
    "Gaia Offense Armor": ("fargo", "Gaia_armor.png", "armor"),
    "Eye of Cthulhu": ("terraria", "Eye_of_Cthulhu.png", "boss"),
    "Cursed Coffin": ("fargo", "Cursed_Coffin.png", "boss"),
    "Eater of Worlds": ("terraria", "Eater_of_Worlds.png", "boss"),
    "Brain of Cthulhu": ("terraria", "Brain_of_Cthulhu.png", "boss"),
    "Queen Bee": ("terraria", "Queen_Bee.png", "boss"),
    "Skeletron": ("terraria", "Skeletron.png", "boss"),
    "Deerclops": ("terraria", "Deerclops.png", "boss"),
    "Deviantt (2.0)": ("fargo", "Deviantt_(boss).png", "boss"),
    "Wall of Flesh": ("terraria", "Wall_of_Flesh.png", "boss"),
    "Queen Slime": ("terraria", "Queen_Slime.png", "boss"),
    "Banished Baron": ("fargo", "Banished_Baron.png", "boss"),
    "The Destroyer": ("terraria", "The_Destroyer.png", "boss"),
    "Skeletron Prime": ("terraria", "Skeletron_Prime.png", "boss"),
    "The Twins": ("terraria", "The_Twins.png", "boss"),
    "Lifelight": ("fargo", "Lifelight.png", "boss"),
    "Plantera": ("terraria", "Plantera.png", "boss"),
    "Golem": ("terraria", "Golem.png", "boss"),
    "Betsy": ("terraria", "Betsy.png", "boss"),
    "Duke Fishron": ("terraria", "Duke_Fishron.png", "boss"),
    "Empress of Light": ("terraria", "Empress_of_Light.png", "boss"),
    "Lunatic Cultist": ("terraria", "Lunatic_Cultist.png", "boss"),
    "Moon Lord": ("terraria", "Moon_Lord.png", "boss"),
    "Champion of Timber": ("fargo", "Champion_of_Timber.png", "boss"),
    "Champion of Terra": ("fargo", "Champion_of_Terra.png", "boss"),
    "Champion of Earth": ("fargo", "Champion_of_Earth.png", "boss"),
    "Champion of Nature": ("fargo", "Champion_of_Nature.png", "boss"),
    "Champion of Life": ("fargo", "Champion_of_Life.png", "boss"),
    "Champion of Shadow (Death)": ("fargo", "Champion_of_Shadow.png", "boss"),
    "Champion of Spirit": ("fargo", "Champion_of_Spirit.png", "boss"),
    "Champion of Will": ("fargo", "Champion_of_Will.png", "boss"),
    "Eridanus, Champion of Cosmos": ("fargo", "Eridanus,_Champion_of_Cosmos.png", "boss"),
    "Abominationn": ("fargo", "Abominationn_(boss).png", "boss"),
    "Mutant": ("fargo", "Mutant_(boss).png", "boss"),
    "Mysterious Tablet": ("terraria", "Mysterious_Tablet.png", "summon"),
    "Plantera's Bulb": ("terraria", "Plantera%27s_Bulb.png", "summon"),
    "Lihzahrd Power Cell": ("terraria", "Lihzahrd_Power_Cell.png", "summon"),
    "Prismatic Lacewing": ("terraria", "Prismatic_Lacewing.png", "summon"),
    "Truffle Worm": ("terraria", "Truffle_Worm.png", "summon"),
    "Eternia Crystal": ("terraria", "Eternia_Crystal.png", "summon"),
    "Ground Stick": ("fargo", "Remote_Control.png", "accessory"),
    "S.D.M.G.": ("terraria", "S.D.M.G..png", "weapon"),
    "Flinx Fur Coat": ("terraria", "Flinx_Fur_Coat.png", "armor"),
    **{f"Miss Drakovi's Fishing Pole - {m}": ("fargo", "Miss_Drakovi%27s_Fishing_Pole.png", "weapon") for m in ("Melee", "Ranged", "Magic", "Minion")},
    "Platinum/Gold Bow": ("terraria", "Platinum_Bow.png", "weapon"),
    "Demon/Tendon Bow": ("terraria", "Tendon_Bow.png", "weapon"),
    "Tendon/Demon Bow": ("terraria", "Tendon_Bow.png", "weapon"),
    "Dart Rifle/Pistol": ("terraria", "Dart_Rifle.png", "weapon"),
    "Hermes/Spectre Boots": ("terraria", "Spectre_Boots.png", "accessory"),
    "Lightning/Frostspark Boots": ("terraria", "Frostspark_Boots.png", "accessory"),
    "Terraspark/Zephyrus Boots": ("fargo", "Zephyr_Boots.png", "accessory"),
    "Zephyr/Aeolus Boots": ("fargo", "Aeolus_Boots.png", "accessory"),
    "Fairy/Frozen Wings": ("terraria", "Frozen_Wings.png", "accessory"),
    "Gelic/Frozen Wings": ("fargo", "Gelic_Wings.png", "accessory"),
    "Gelic/Butterfly Wings": ("terraria", "Butterfly_Wings.png", "accessory"),
    "Butterfly/Flame Wings": ("terraria", "Flame_Wings.png", "accessory"),
    "Steampunk/Spooky Wings": ("terraria", "Spooky_Wings.png", "accessory"),
    "Fishron/Empress Wings": ("terraria", "Empress_Wings.png", "accessory"),
    "Empress/Fishron Wings": ("terraria", "Empress_Wings.png", "accessory"),
    "Crimson/Shadow Armor": ("terraria", "Crimson_armor.png", "armor"),
    "Platinum Helmet/Greaves": ("terraria", "Platinum_armor.png", "armor"),
    "Ichor/Crystal Darts": ("terraria", "Ichor_Dart.png", "weapon"),
    "Crystal/Cursed Darts": ("terraria", "Crystal_Dart.png", "weapon"),
    "Holy/Jester's Arrow": ("terraria", "Holy_Arrow.png", "weapon"),
    "Frostburn/Jester's Arrow": ("terraria", "Frostburn_Arrow.png", "weapon"),
    "Ichor/Crystal Bullets": ("terraria", "Ichor_Bullet.png", "weapon"),
    "Ichor/Holy Arrows": ("terraria", "Ichor_Arrow.png", "weapon"),
    "Venom/Ichor Arrows": ("terraria", "Venom_Arrow.png", "weapon"),
    "Chlorophyte/Luminite": ("terraria", "Chlorophyte_Bullet.png", "weapon"),
    "Chlorophyte Bullets": ("terraria", "Chlorophyte_Bullet.png", "weapon"),
    "Luminite Bullets": ("terraria", "Luminite_Bullet.png", "weapon"),
    "Luminite Arrows": ("terraria", "Luminite_Arrow.png", "weapon"),
    "Ichor Arrows": ("terraria", "Ichor_Arrow.png", "weapon"),
    "Jester's Arrow": ("terraria", "Jester%27s_Arrow.png", "weapon"),
    "Frostburn Arrow": ("terraria", "Frostburn_Arrow.png", "weapon"),
    "Meteor Shot": ("terraria", "Meteor_Shot.png", "weapon"),
    "Rocket III": ("terraria", "Rocket_III.png", "weapon"),
    "Flask of Ichor": ("terraria", "Flask_of_Ichor.png", "accessory"),
    "Mutant's Gift": ("fargo", "Mutant%27s_Gift.png", "accessory"),
    "Instahouse": ("fargo", "Instahouse.png", "accessory"),
    "Instabridge": ("fargo", "Instabridge.png", "accessory"),
    "Double Obsidian Instabridge": ("fargo", "Double_Obsidian_Instabridge.png", "accessory"),
    "City Buster": ("fargo", "City_Buster.png", "accessory"),
    "Battle Cry": ("fargo", "Battle_Cry.png", "accessory"),
    "The Squirrel Workshop": ("fargo", "The_Squirrel_Workshop.png", "accessory"),
    "Instachamber": ("fargo", "Coffin_Roominator.png", "accessory"),
    "Staff of Unleashed Ocean": ("fargo", "Staff_of_Unleashed_Ocean.png", "weapon"),
    "Crucible of the Cosmos": ("fargo", "Crucible_of_the_Cosmos.png", "accessory"),
    "Deviating Energy": ("fargo", "Deviating_Energy.png", "accessory"),
    "Abominable Energy": ("fargo", "Abominable_Energy.png", "accessory"),
    "Eternal Energy": ("fargo", "Eternal_Energy.png", "accessory"),
    "Eternity Advisor": ("fargo", "Eternity_Advisor.png", "accessory"),
    "Rare Enchantment": ("terraria", "Rare_Enchantment.png", "accessory"),
    "Fledgling Wings": ("terraria", "Fledgling_Wings.png", "accessory"),
    "Piggy Bank": ("terraria", "Piggy_Bank.png", "accessory"),
    "Aether": ("terraria", "Bottomless_Shimmer_Bucket.png", "accessory"),
    "Bottomless Shimmer Bucket": ("terraria", "Bottomless_Shimmer_Bucket.png", "accessory"),
    "Nightmare Pickaxe": ("terraria", "Nightmare_Pickaxe.png", "weapon"),
    "Deathbringer Pickaxe": ("terraria", "Deathbringer_Pickaxe.png", "weapon"),
    "Shadow Key": ("terraria", "Shadow_Key.png", "accessory"),
    "Cobalt Shield": ("terraria", "Cobalt_Shield.png", "accessory"),
    "Muramasa": ("terraria", "Muramasa.png", "weapon"),
    "Ectoplasm": ("terraria", "Ectoplasm.png", "accessory"),
    "Broken Hero Sword": ("terraria", "Broken_Hero_Sword.png", "accessory"),
    "Key of Light": ("terraria", "Key_of_Light.png", "summon"),
    "Key of Night": ("terraria", "Key_of_Night.png", "summon"),
    "Rod of Discord": ("terraria", "Rod_of_Discord.png", "accessory"),
    "Ankh Charm": ("terraria", "Ankh_Charm.png", "accessory"),
    # Mixed armor pieces & support weapons
    "Platinum Helmet": ("terraria", "Platinum_Helmet.png", "armor"),
    "Platinum Greaves": ("terraria", "Platinum_Greaves.png", "armor"),
    "Wizard Hat": ("terraria", "Wizard_Hat.png", "armor"),
    "Diamond Robe": ("terraria", "Diamond_Robe.png", "armor"),
    "Jungle Pants": ("terraria", "Jungle_Pants.png", "armor"),
    "Adamantite Mask": ("terraria", "Adamantite_Mask.png", "armor"),
    "Frost Breastplate": ("terraria", "Frost_Breastplate.png", "armor"),
    "Mythril Greaves": ("terraria", "Mythril_Greaves.png", "armor"),
    "Titanium Mask": ("terraria", "Titanium_Mask.png", "armor"),
    "Titanium Greaves": ("terraria", "Titanium_Greaves.png", "armor"),
    "Chlorophyte Mask": ("terraria", "Chlorophyte_Mask.png", "armor"),
    "Turtle Scale Mail": ("terraria", "Turtle_Scale_Mail.png", "armor"),
    "Chlorophyte Greaves": ("terraria", "Chlorophyte_Greaves.png", "armor"),
    "Valhalla Knight's Breastplate": ("terraria", "Valhalla_Knight%27s_Breastplate.png", "armor"),
    "Shinobi Infiltrator's Pants": ("terraria", "Shinobi_Infiltrator%27s_Pants.png", "armor"),
    "Shroomite Headgear": ("terraria", "Shroomite_Headgear.png", "armor"),
    "Shroomite Helmet": ("terraria", "Shroomite_Helmet.png", "armor"),
    "Shroomite Mask": ("terraria", "Shroomite_Mask.png", "armor"),
    "Hive Pack": ("terraria", "Hive_Pack.png", "accessory"),
    "Holy Arrows": ("terraria", "Holy_Arrow.png", "weapon"),
    "Remote Control": ("fargo", "Remote_Control.png", "accessory"),
    "The Blender": ("fargo", "The_Blender.png", "weapon"),
    # Fishing guide items (Vanilla 1.4.4 + Fargo's Souls 2.0)
    "Angler Enchantment": ("fargo", "Angler_Enchantment.png", "enchantment"),
    "Golden Fishing Rod": ("terraria", "Golden_Fishing_Rod.png", "weapon"),
    "Hotline Fishing Hook": ("terraria", "Hotline_Fishing_Hook.png", "weapon"),
    "Chum Caster": ("terraria", "Chum_Caster.png", "weapon"),
    "Fiberglass Fishing Pole": ("terraria", "Fiberglass_Fishing_Pole.png", "weapon"),
    "Scarab Fishing Rod": ("terraria", "Scarab_Fishing_Rod.png", "weapon"),
    "Sitting Duck's Fishing Pole": ("terraria", "Sitting_Duck%27s_Fishing_Pole.png", "weapon"),
    "Lavaproof Tackle Bag": ("terraria", "Lavaproof_Tackle_Bag.png", "accessory"),
    "Lavaproof Fishing Hook": ("terraria", "Lavaproof_Fishing_Hook.png", "accessory"),
    "Angler Tackle Bag": ("terraria", "Angler_Tackle_Bag.png", "accessory"),
    "Angler Earring": ("terraria", "Angler_Earring.png", "accessory"),
    "High Test Fishing Line": ("terraria", "High_Test_Fishing_Line.png", "accessory"),
    "Tackle Box": ("terraria", "Tackle_Box.png", "accessory"),
    "Weather Radio": ("terraria", "Weather_Radio.png", "accessory"),
    "Sextant": ("terraria", "Sextant.png", "accessory"),
    "Fisherman's Pocket Guide": ("terraria", "Fisherman%27s_Pocket_Guide.png", "accessory"),
    "Fishing Bobber": ("terraria", "Fishing_Bobber.png", "accessory"),
    "Gummy Worm": ("terraria", "Gummy_Worm.png", "accessory"),
    "Gold Worm": ("terraria", "Gold_Worm.png", "accessory"),
    "Chum Bucket": ("terraria", "Chum_Bucket.png", "accessory"),
    "Lava Charm": ("terraria", "Lava_Charm.png", "accessory"),
    "Magma Stone": ("terraria", "Magma_Stone.png", "accessory"),
    "Frog Leg": ("terraria", "Frog_Leg.png", "accessory"),
    "Bast Statue": ("terraria", "Bast_Statue.png", "accessory"),
    "Ancient Chisel": ("terraria", "Ancient_Chisel.png", "accessory"),
    "Sandstorm in a Bottle": ("terraria", "Sandstorm_in_a_Bottle.png", "accessory"),
    "Magic Conch": ("terraria", "Magic_Conch.png", "accessory"),
    "Demon Conch": ("terraria", "Demon_Conch.png", "accessory"),
    "Obsidian Lock Box": ("terraria", "Obsidian_Lock_Box.png", "accessory"),
    "Master Bait": ("terraria", "Master_Bait.png", "accessory"),
    "Bloody Tear": ("terraria", "Bloody_Tear.png", "summon"),
    "Dreadnautilus": ("terraria", "Dreadnautilus.png", "boss"),
    "Angler Armor": ("terraria", "Angler_armor.png", "armor"),
    "Armored Cavefish": ("terraria", "Armored_Cavefish.png", "accessory"),
    "Prismite": ("terraria", "Prismite.png", "accessory"),
    "Ebonkoi": ("terraria", "Ebonkoi.png", "accessory"),
    "Hemopiranha": ("terraria", "Hemopiranha.png", "accessory"),
    "Crimson Tigerfish": ("terraria", "Crimson_Tigerfish.png", "accessory"),
    "Variegated Lardfish": ("terraria", "Variegated_Lardfish.png", "accessory"),
    "Flarefin Koi": ("terraria", "Flarefin_Koi.png", "accessory"),
    "Obsidifish": ("terraria", "Obsidifish.png", "accessory"),
    "Double Cod": ("terraria", "Double_Cod.png", "accessory"),
    "Frost Minnow": ("terraria", "Frost_Minnow.png", "accessory"),
    "Honeyfin": ("terraria", "Honeyfin.png", "accessory"),
    "Seafood Dinner": ("terraria", "Seafood_Dinner.png", "accessory"),
    "Damselfish": ("terraria", "Damselfish.png", "accessory"),
    "Specular Fish": ("terraria", "Specular_Fish.png", "accessory"),
    "Endurance Potion": ("terraria", "Endurance_Potion.png", "accessory"),
    "Lifeforce Potion": ("terraria", "Lifeforce_Potion.png", "accessory"),
    "Wrath Potion": ("terraria", "Wrath_Potion.png", "accessory"),
    "Rage Potion": ("terraria", "Rage_Potion.png", "accessory"),
    "Heartreach Potion": ("terraria", "Heartreach_Potion.png", "accessory"),
    "Summoning Potion": ("terraria", "Summoning_Potion.png", "accessory"),
    "Inferno Potion": ("terraria", "Inferno_Potion.png", "accessory"),
    "Ammo Reservation Potion": ("terraria", "Ammo_Reservation_Potion.png", "accessory"),
    "Warmth Potion": ("terraria", "Warmth_Potion.png", "accessory"),
    "Calming Potion": ("terraria", "Calming_Potion.png", "accessory"),
    "Recall Potion": ("terraria", "Recall_Potion.png", "accessory"),
    "Fishing Potion": ("terraria", "Fishing_Potion.png", "accessory"),
    "Sonar Potion": ("terraria", "Sonar_Potion.png", "accessory"),
    "Crate Potion": ("terraria", "Crate_Potion.png", "accessory"),
    "Oasis Crate": ("terraria", "Oasis_Crate.png", "accessory"),
    "Sky Crate": ("terraria", "Sky_Crate.png", "accessory"),
    "Jungle Crate": ("terraria", "Jungle_Crate.png", "accessory"),
    "Obsidian Crate": ("terraria", "Obsidian_Crate.png", "accessory"),
    "Bladetongue": ("terraria", "Bladetongue.png", "weapon"),
    "Toxikarp": ("terraria", "Toxikarp.png", "weapon"),
    "Feral Claws": ("terraria", "Feral_Claws.png", "accessory"),
    "Anklet of the Wind": ("terraria", "Anklet_of_the_Wind.png", "accessory"),
    "Shiny Red Balloon": ("terraria", "Shiny_Red_Balloon.png", "accessory"),
    "Lucky Horseshoe": ("terraria", "Lucky_Horseshoe.png", "accessory"),
    "Celestial Magnet": ("terraria", "Celestial_Magnet.png", "accessory"),
    "Arctic Diving Gear": ("terraria", "Arctic_Diving_Gear.png", "accessory"),
    "Pink Horseshoe Balloon": ("terraria", "Pink_Horseshoe_Balloon.png", "accessory"),
    "Titanium Crate": ("terraria", "Titanium_Crate.png", "accessory"),
    "Shrimpy Truffle": ("terraria", "Shrimpy_Truffle.png", "accessory"),
    # Role-matched alternative sprites
    "Flurry Boots": ("terraria", "Flurry_Boots.png", "accessory"),
    "Sailfish Boots": ("terraria", "Sailfish_Boots.png", "accessory"),
    "Dunerider Boots": ("terraria", "Dunerider_Boots.png", "accessory"),
    "Magiluminescence": ("terraria", "Magiluminescence.png", "accessory"),
    "Blizzard in a Bottle": ("terraria", "Blizzard_in_a_Bottle.png", "accessory"),
    "Tsunami in a Bottle": ("terraria", "Tsunami_in_a_Bottle.png", "accessory"),
    "Bundle of Horseshoe Balloons": ("terraria", "Bundle_of_Horseshoe_Balloons.png", "accessory"),
    "Harpy Wings": ("terraria", "Harpy_Wings.png", "accessory"),
    "Fairy Wings": ("terraria", "Fairy_Wings.png", "accessory"),
    "Festive Wings": ("terraria", "Festive_Wings.png", "accessory"),
    "Tabi": ("terraria", "Tabi.png", "accessory"),
    "Shackle": ("terraria", "Shackle.png", "accessory"),
    "Paladin's Shield": ("terraria", "Paladin%27s_Shield.png", "accessory"),
    "Philosopher's Stone": ("terraria", "Philosopher%27s_Stone.png", "accessory"),
    "Honey Comb": ("terraria", "Honey_Comb.png", "accessory"),
    "Sweetheart Necklace": ("terraria", "Sweetheart_Necklace.png", "accessory"),
    "Power Glove": ("terraria", "Power_Glove.png", "accessory"),
    "Mechanical Glove": ("terraria", "Mechanical_Glove.png", "accessory"),
    "Magic Quiver": ("terraria", "Magic_Quiver.png", "accessory"),
    "Molten Quiver": ("terraria", "Molten_Quiver.png", "accessory"),
    "Sniper Scope": ("terraria", "Sniper_Scope.png", "accessory"),
    "Necromantic Scroll": ("terraria", "Necromantic_Scroll.png", "accessory"),
    "Pygmy Necklace": ("terraria", "Pygmy_Necklace.png", "accessory"),
    "Celestial Emblem": ("terraria", "Celestial_Emblem.png", "accessory"),
    "Celestial Stone": ("terraria", "Celestial_Stone.png", "accessory"),
    "Leather Whip": ("terraria", "Leather_Whip.png", "weapon"),
    "Queen Spider Staff": ("terraria", "Queen_Spider_Staff.png", "weapon"),
    "Staff of the Frost Hydra": ("terraria", "Staff_of_the_Frost_Hydra.png", "weapon"),
    "Lunar Portal Staff": ("terraria", "Lunar_Portal_Staff.png", "weapon"),
    "Rainbow Crystal Staff": ("terraria", "Rainbow_Crystal_Staff.png", "weapon"),
    "Pirate Staff": ("terraria", "Pirate_Staff.png", "weapon"),
    "Tempest Staff": ("terraria", "Tempest_Staff.png", "weapon"),
    "Cursed Flames": ("terraria", "Cursed_Flames.png", "weapon"),
    "Ice Boomerang": ("terraria", "Ice_Boomerang.png", "weapon"),
    "Enchanted Sword": ("terraria", "Enchanted_Sword_(item).png", "weapon"),
    "Ruby Staff": ("terraria", "Ruby_Staff.png", "weapon"),
    "Emerald Staff": ("terraria", "Emerald_Staff.png", "weapon"),
    "Bee Gun": ("terraria", "Bee_Gun.png", "weapon"),
    "Flamelash": ("terraria", "Flamelash.png", "weapon"),
    "Shadowflame Hex Doll": ("terraria", "Shadowflame_Hex_Doll.png", "weapon"),
    "Tome of Infinite Wisdom": ("terraria", "Tome_of_Infinite_Wisdom.png", "weapon"),
    "Nightglow": ("terraria", "Nightglow.png", "weapon"),
    "Vortex Beater": ("terraria", "Vortex_Beater.png", "weapon"),
    "Spider Staff": ("terraria", "Spider_Staff.png", "weapon"),
    "Hornet Staff": ("terraria", "Hornet_Staff.png", "weapon"),
    "Red Riding Dress": ("terraria", "Red_Riding_Dress.png", "armor"),
    "Red Riding Leggings": ("terraria", "Red_Riding_Leggings.png", "armor"),
    "Abigail's Flower": ("terraria", "Abigail%27s_Flower.png", "weapon"),
    "Finch Staff": ("terraria", "Finch_Staff.png", "weapon"),
    "Houndius Shootius": ("terraria", "Houndius_Shootius.png", "weapon"),
    "Ballista Rod": ("terraria", "Ballista_Rod.png", "weapon"),
    "Ballista Cane": ("terraria", "Ballista_Cane.png", "weapon"),
    "Ballista Staff": ("terraria", "Ballista_Staff.png", "weapon"),
    "Lightning Aura Staff": ("terraria", "Lightning_Aura_Staff.png", "weapon"),
    "Clinger Staff": ("terraria", "Clinger_Staff.png", "weapon"),
    "Celestial Shell": ("terraria", "Celestial_Shell.png", "accessory"),
    "Charm of Myths": ("terraria", "Charm_of_Myths.png", "accessory"),
    "Destroyer Emblem": ("terraria", "Destroyer_Emblem.png", "accessory"),
    "Hero Shield": ("terraria", "Hero_Shield.png", "accessory"),
    "Fire Gauntlet": ("terraria", "Fire_Gauntlet.png", "accessory"),
    "Obsidian Shield": ("terraria", "Obsidian_Shield.png", "accessory"),
    "Band of Regeneration": ("terraria", "Band_of_Regeneration.png", "accessory"),
    "Shark Tooth Necklace": ("terraria", "Shark_Tooth_Necklace.png", "accessory"),
    "Stinger Necklace": ("terraria", "Stinger_Necklace.png", "accessory"),
    "Frozen Wings": ("terraria", "Frozen_Wings.png", "accessory"),
    "Empress Wings": ("terraria", "Empress_Wings.png", "accessory"),
    "Fishron Wings": ("terraria", "Fishron_Wings.png", "accessory"),
    "Flame Wings": ("terraria", "Flame_Wings.png", "accessory"),
    "Butterfly Wings": ("terraria", "Butterfly_Wings.png", "accessory"),
    "Spooky Wings": ("terraria", "Spooky_Wings.png", "accessory"),
    "Betsy's Wings": ("terraria", "Betsy%27s_Wings.png", "accessory"),
    "Amphibian Boots": ("terraria", "Amphibian_Boots.png", "accessory"),
    "Terraspark Boots": ("terraria", "Terraspark_Boots.png", "accessory"),
    "Lightning Boots": ("terraria", "Lightning_Boots.png", "accessory"),
    "Spectre Boots": ("terraria", "Spectre_Boots.png", "accessory"),
}


def extract_backtick_items(text: str) -> List[str]:
    items = re.findall(r"`([^`]+)`", text)
    skip = {"Holy Protection", "Ichor", "Chlorophyte", "Platinum"}
    cleaned = []
    for it in items:
        if it in skip:
            continue
        if it not in cleaned:
            cleaned.append(it)
    return cleaned


def is_fargo_item(name: str) -> bool:
    if name in FARGO_ITEMS or any(name in (*helmets, body, legs) for s, (helmets, body, legs) in sb.ARMOR_SETS.items() if s in FARGO_ITEMS):
        return True
    if name.endswith("Enchantment") or name.startswith("Force of ") or name.endswith("Force"):
        return True
    if name.endswith("Soul") or name.startswith("Soul of "):
        return True
    return False


def infer_category(name: str, hint: str = "accessory") -> str:
    if name.endswith("Enchantment"):
        return "enchantment"
    if name.startswith("Force of ") or name.endswith("Force") or name.startswith("Soul of ") or name.endswith("Soul"):
        return "soul"
    if "Armor" in name or "Coat" in name or "Helmet" in name:
        return "armor"
    return hint


def make_sprite_entry(name: str, category_hint: str = "accessory") -> Dict[str, str]:
    if name in EXACT_SPRITE_OVERRIDES:
        src, fname, cat = EXACT_SPRITE_OVERRIDES[name]
        base = "https://fargosmods.wiki.gg/wiki/Special:FilePath/" if src == "fargo" else "https://terraria.wiki.gg/wiki/Special:FilePath/"
        return {"url": base + fname, "source": src, "category": cat}

    src = "fargo" if is_fargo_item(name) else "terraria"
    cat = infer_category(name, category_hint)

    wiki_name = name
    if wiki_name.endswith(" Armor"):
        wiki_name = wiki_name[:-6] + " armor"

    fname = quote(wiki_name.replace(" ", "_"), safe="_-.,()") + ".png"
    base = "https://fargosmods.wiki.gg/wiki/Special:FilePath/" if src == "fargo" else "https://terraria.wiki.gg/wiki/Special:FilePath/"
    return {"url": base + fname, "source": src, "category": cat}


# ---------------------------------------------------------------------------
# 4. Mechanics & Export
# ---------------------------------------------------------------------------

def build_mechanics_section() -> Dict[str, object]:
    return {
        "vanillaDiff": {"tiers": vanilla_diff.TIERS, "rows": vanilla_diff.entries()},
        "permanent": {"verdicts": permanent.VERDICTS, "rows": permanent.entries()},
        "defenseFormula": {
            "formula": "DamageTaken = max(1, floor((RawDamage - ceil(EffectiveDefense * k_diff)) * (1 - EffectiveDR)))",
            "enemyFormula": "DamageDealt = max(1, RawDamage - ceil(max(0, EnemyDef - ArmorPen - DefShred) * 0.5))",
            "multipliers": [
                {"difficulty": "Normal (Classic)", "k": 0.50, "per100Def": 50, "slots": "5 / 5"},
                {"difficulty": "Expert / Eternity Mode", "k": 0.75, "per100Def": 75, "slots": "5 / 6"},
                {"difficulty": "Master / Masochist Mode", "k": 1.00, "per100Def": 100, "slots": "6 / 7"},
            ],
            "noDefenseDamage": "Darbe yemek normalde savunmanı eritmez; tek istisna `Defenseless` debuff'ıdır (başta Banished Baron, Skeletron Prime, Golem).",
            "shred": "Ichor (-15 Def) + Betsy's Curse (Eternity -25, Classic/Expert -40 Def) birlikte çalışır. The Destroyer, Lunatic Cultist ve Mutant ikisine de; Golem ve Brain of Cthulhu Eternity'de Ichor'a bağışıktır.",
        },
        "drAndReforge": {
            "drRule": "Oyuncu DR kaynakları toplanır; Eternity/Masochist'te %15 üstü azalan verimle sayılır (%75 ham → %55.6). Savunma DR'den ÖNCE düşülür.",
            "reforgeRule": "Beklenen DPS ∝ (1 + d) × (1 + c). Hangi reforge'un iyi olduğunu motor her build için ayrı dener: hayatta kalma sınırdaysa Warding/Armored, değilse Menacing/Lucky kazanır.",
            "exceptions": [
                "Saf Summoner (minyonlar kritik atamaz) → Menacing.",
                "Kritik şansı zaten %100'e yakınsa → Menacing.",
            ],
        },
        "dodgeParryGraze": [
            {
                "name": "Hallowed Armor vs Hallowed Enchantment",
                "detail": "1.4+ Hallowed Armor set bonusu Holy Protection dodge verir (bekleme 30 sn, Eternity/Masochist'te 45 sn). Hallowed Enchantment ise DODGE VERMEZ — iksir iyileştirmesini +%10 artırır (Force'ta +%15), 100 fazla can verir ve iksir içince yakındaki mermileri geri iter.",
            },
            {
                "name": "Titanium Armor (1.4) vs Titanium Enchantment",
                "detail": "1.4+ Titanium Armor'da Shadow Dodge kaldırıldı (Titanium Shards verir). Titanium Enchantment 20 shard'da %10–%30 DR ve debuff direnci sağlar (15 sn CD).",
            },
            {
                "name": "Parry (Silver Enchantment)",
                "detail": "Tam zamanında parry hasarını kısa süre +%100 artırır; Wizard/Force ile süre 3 katına çıkar.",
            },
            {
                "name": "Graze (Sparkling Adoration → Burning Desire)",
                "detail": "Mermileri sıyırarak 1.25x'e (Abominationn sonrası Burning Desire ile 1.30x'e) kadar çarpımsal hasar artışı sağlar; hasar alınca sıfırlanır. Nekomi zırhı graze ile dolar; Styx zırhı graze ile değil, verdiğin hasarla dolar.",
            },
            {
                "name": "Betsy's Heart (Ateşli Dash)",
                "detail": "Pasif RNG dodge'ların aksine aktif beceridir; 5 sn bekleme süreli ateşli bir dash atar (250 taban hasar).",
            },
        ],
        "wizardEnchantment": {
            "gate": "Hardmode (Pre-Mech) — Crystal Ball + Wizard Hat + Magic Robe + 3 mücevher cübbesi",
            "rule": "Aksesuar sütununda HEMEN ALTINDAKİ tekil Enchantment'ı Post-Moon Lord Force seviyesine yükseltir! Forces'ları yükseltmez.",
            "topCombos": [
                "Wizard → Adamantite Enchantment (+%20 → +%33 atış hızı; güdümlü silahta yarısı)",
                "Wizard → Tin Enchantment (+%25 → +%35 kritik tavanı)",
                "Wizard → Spectre Enchantment (dirilme canı 100 → 200)",
                "Wizard → Beetle Enchantment (en çok 6 → 9 böcek, her biri %2.5 DR)",
            ],
        },
        "debuffs": [
            {"name": "Ivy Venom", "source": "Plantera", "effect": "Saniyede 8 can kaybı, can yenileme durur; isabetler süreyi uzatır. Magical Bulb bağışıklık verir."},
            {"name": "Defenseless", "source": "Banished Baron, Skeletron Prime, Golem", "effect": "Her isabet, hasarın üçte biri kadar savunma siler (en çok savunmanın 2/3'ü); zamanla geri gelir."},
            {"name": "Oceanic Maul", "source": "Duke Fishron", "effect": "-10 Defense, -%10 DR ve kanama (can yenileme durur). Mutant Antibodies bağışıklık verir."},
            {"name": "Curse of the Moon", "source": "Lunatic Cultist, Moon Lord", "effect": "-20 Defense ve saniyede 5 can kaybı. Chalice of the Moon bağışıklık verir."},
            {"name": "Sınıf çağrısı", "source": "Moon Lord", "effect": "Çağrılan sınıf 1.75x hasar verir. Summon silahı eldeyken Summon turu dışında minyon hasarı yarıya iner."},
            {"name": "Abominable Presence", "source": "Abominationn", "effect": "Yalnızca can çalma kapalı. Defense/DR/dodge'a dokunmaz."},
            {"name": "Mutant Presence", "source": "Mutant (Eternity P2 / Maso Tamamı)", "effect": "Dodge ve can çalma kapalı, graze yarıçapı yarı, iyileştirme 0.8x. Defense/DR yarılanmaz."},
            {"name": "Mutant Fang", "source": "Mutant", "effect": "-10 Defense, -%30 DR, -%10 saldırı/hareket hızı ve sürekli ağır can kaybı."},
        ],
        "mutantQol": [
            "30'lu Sonsuz İksir: Üstünde, Piggy Bank'te, Safe'te veya Potion Cooler'da duran 30 aynı iksir (süresi en az 2 dakika olan) sonsuz buff verir.",
            "Instabridge & City Buster: Underworld köprüsü ve yeraltı boss arenalarını saniyeler içinde açar.",
            "Squirrel NPC: Kendi kopya aksesuar/silahlarını satın almanı sağlar (craft ağacında büyük zaman kazandırır).",
            "Translucent Projectiles & Minimal Effects: Bullet-hell savaşlarında kendi mermilerini yarı saydam yaparak görünürlüğü korur.",
        ],
        "soulOfEternityTree": {
            "root": {
                "name": "Soul of Eternity",
                "gate": "Post-Mutant (Crucible of the Cosmos + 30x Eternal Energy)",
                "desc": "Modun nihai eşyası: 4 Mega Soul'un tek aksesuar slotunda birleşimi.",
            },
            "pillars": [
                {
                    "name": "Soul of Terraria",
                    "gate": "Post-Abominationn",
                    "color": "emerald",
                    "children": [
                        "Force of Timber", "Force of Terra", "Force of Earth",
                        "Force of Nature", "Force of Life", "Force of Spirit",
                        "Force of Death", "Force of Will", "Force of Cosmos",
                    ],
                },
                {
                    "name": "Soul of the Universe",
                    "gate": "Post-Abominationn",
                    "color": "amber",
                    "children": [
                        "Berserker's Soul", "Sniper's Soul",
                        "Arch Wizard's Soul", "Conjurist's Soul",
                    ],
                },
                {
                    "name": "Soul of Dimensions",
                    "gate": "Post-Abominationn",
                    "color": "sky",
                    "children": [
                        "Colossus Soul", "Supersonic Soul", "Flight Mastery Soul",
                        "Trawler Soul", "World Shaper Soul",
                    ],
                },
                {
                    "name": "Soul of the Master",
                    "gate": "Post-Abominationn",
                    "color": "crimson",
                    "children": [
                        "Supreme Deathbringer Fairy", "Pure Heart", "Dubious Circuitry",
                        "Biotonic", "Verdant Doomsayer Mask", "Mark of the Master",
                    ],
                },
            ],
        },
    }


BOSS_FARM_TIPS: Dict[int, str] = {
    1: "Yüzeyden düşen yıldız + tahta okla 100+ `Jester's Arrow` yap; yeraltı çölünden `Desert Fossil` çıkarıp `Extractinator` ile `Fossil Armor` + `Fossil Enchantment` kas, yüzeye yakın Jungle'dan `Jungle Spores` topla.",
    2: "Underground Jungle'daki Ivy Chest'lerden `Boomstick` bul ve `Jungle Enchantment` craftla; `Dryad` geldiyse `Pumpkin Seed` ekip `Pumpkin Enchantment` yanına `Hermes Boots` + `Cloud in a Bottle` ekle.",
    3: "`King Slime`'ı 1–2 kez kesip `Slimy Shield` ve `Ninja Armor` (`Ninja Enchantment`) düşür; `Fossil Armor` + `Frostburn Arrow` (Ice Torch + Ok) ile geceye hazır gir.",
    4: "`Eye of Cthulhu` sonrası `Shield of Cthulhu` tak; haritada Piramit yoksa `Cursed Urn`'u Shimmer'a atıp `Instachamber` ile piramit odası oluştur, `Snapthorn` + `Boomstick` ile gir.",
    5: "Gece düşen yıldızlarla 200+ `Jester's Arrow` yap, `Goblin Army` varsa `Spiky Ball` stokla ve ilk `Shadow Orb`'dan `Vilethorn` düşür; `Cactus Enchantment` + `Fossil Enchantment` ile segmentleri erit.",
    6: "`Underworld` üst sınırına inip birkaç `Demon`'dan `Demon Scythe` (veya `Jester's Arrow` + `Snapthorn`) kas; `Cactus Enchantment` Faz 1 Creeper sürüsünü anında siler.",
    7: "Evil Boss'tan `Nightmare Pickaxe` / `Deathbringer Pickaxe` yapıp `Hellstone` kaz (`Molten Armor`); `Hornet` farmlayarak `Bezoar` düşür ve `Meteorite` + yıldızla `Star Cannon` hazırla.",
    8: "`Queen Bee`'yi 2–3 kez kesip `The Queen's Stinger`, `The Bee's Knees`, `Beenades` ve `Bee Armor` (`Bee Enchantment`) topla; `Terraspark Boots` parçalarını yüzey/yeraltı sandıklarından tamamla.",
    9: "Dungeon'a girip `Bone` + `Cobweb` ile `Necro Armor`, `Shadow Key` ile Underworld Shadow Chest'lerinden `Hellwing Bow` aç; `Skeletron`'dan `Necromantic Brew` düşür (`Supreme Deathbringer Fairy` malzemesi).",
    10: "`Deerclops`'u kesip **`Deer Sinew`**'i tüket (kalıcı dash; başka dash takılıyken kendiliğinden kapanır, zararı olmaz); `Bee Enchantment` + `The Bee's Knees` + `Star Cannon` + `Fossil Enchantment` ile Deviantt'a gir.",
    11: "`Deviantt`'ı 2–3 kez kesip `Sparkling Adoration` + `Deviating Energy` kas → `Nekomi Armor`, `Supreme Deathbringer Fairy` ve `Zephyrus Boots` yap; Mutant Mod **`Double Obsidian Instabridge`** ile saniyeler içinde köprü kur!",
    12: "HM açılır açılmaz `Pungent Eyeball` (5x nadir mob) + `Battle Cry` ile `Wizard NPC` bul, `Crystal Ball` + `Wizard Hat` + `Magic Robe` ve üç mücevher cübbesiyle **`Wizard Enchantment`** yap! `Key of Night`/`Key of Light` ile `Dart Rifle` ve `Daedalus Stormbow` çıkar.",
    13: "`Queen Slime`'dan `Gelic Wings` al, Blood Moon'da `Dreadnautilus`'tan `Sanguine Staff` (veya Hallow Mimic `Daedalus`) çıkar; `Golden Shower` için yeraltı Crimson'dan `Ichor` kas.",
    14: "Hallow Mimic (`Key of Light`) → `Daedalus Stormbow` + `Holy Arrow` (Unicorn Horn + Pixie Dust); `Star Veil` ve `Crimson Enchantment` tak.",
    15: "Destroyer sonrası `Hallowed Bar` + `Soul of Might` ile **`Hallowed Armor`** ve **`Super Star Shooter`** yap; Prime'a öyle gir.",
    16: "Prime'dan **`Refractor Blaster`** düşür; `Hallowed Armor` (dodge) + `Ankh Shield` ile gir.",
    17: "3 Mech sonrası `Dubious Circuitry`, `Pure Heart` (`Gelic Wings` + Evil drop) ve `Pickaxe Axe` ile `Chlorophyte` kaz (`Chlorophyte Bullets` + `Chlorophyte Shotbow`) → `Lifelight` çok kolaylaşır.",
    18: "Jungle'da `City Buster` ile dev kare arena aç; dairesel kaç; zehir bağışıklığını (`Magical Bulb`) ancak ilk Plantera kesiminden sonra alırsın.",
    19: "Plantera sonrası **Solar Eclipse** (`Mothron`) → `Broken Hero Sword` → **`Terra Blade`** yap! Post-Plantera Dungeon'da `Ectoplasm` (`Spectre Enchantment`), `Master Ninja Gear` ve `Lithospheric Lantern` kas.",
    20: "Golem'den `Beetle Husk` ile `Beetle Armor` yap ve OOA Tier 3'te Betsy'yi rahatça indir.",
    21: "Betsy'den **`Betsy's Heart`** (ateşli dash) + **`Betsy's Wrath`** (-25 Def) + `Betsy's Wings` al; Frost Moon (`Abominationn` NPC çağırıcısı!) → `Snowman Cannon` / `Chain Gun` kas, Mantar biyomundan `Truffle Worm` yakala.",
    22: "Duke Fishron'dan **`Razorblade Typhoon`**, `Fishron Wings` ve **`Mutant Antibodies`** (+%25 hasar) düşür; Hallow gecesinde `Prismatic Lacewing` yakalayıp `Sparkling Adoration` Graze ile EoL'a gir.",
    23: "EoL'dan `Soaring Insignia`, `Precision Seal` ve (Gündüz) `Terraprisma` al; **`Mark of the Master`** için Pumpking/Ice Queen/Martian Saucer parçalarını biriktir (kendisi Moon Lord sonrası yapılır).",
    24: "Cultist sonrası **`Mutant's Pact`** (+1 Fargo's slotu!) tüket, 4 Pillar'dan `Solar Eruption`, `Phantasm`, `Nebula Blaze` + **`Verdant Doomsayer Mask`** yap ve **`Gaia Armor`** ile 4-sınıf rotasyonuna gir!",
    25: "Moon Lord'dan **`Chalice of the Moon`**, `Celestial Starboard` ve `Luminite` alıp önce **`Luminite Omniforge`** (Force ve sınıf Soul'ları için yeter) + **`Sigil of Champions`** + **`Solar Flare Armor`** + **`Zenith`** craftla! (Enchantment'ları tek tek craftlamak yerine Champion'lardan düşür.)",
    26: "Timber sonrası `City Buster` ile Underground'da dev boşluk aç; `Solar Flare Armor` + `Zenith` + `Mark of the Master` (envanterde `Chalice` gerekmez, etkisi içinde) ile doğrudan kafaya odaklan.",
    27: "Terra sonrası **`Force of Terra`** craftla (parry başına +%25 kritik); duvar/yumruk aşan `Zenith` + `Terraprisma` + `Slime Rain` ile Underworld'de `Champion of Earth`'e gir.",
    28: "Earth sonrası **`Force of Earth`** (şarjla saldırı hızı ve DR) craftla; Underground Snow'da `City Buster` ile kare arena açıp `Zenith` ile 6 başı aynı anda erit.",
    29: "Nature sonrası **`Force of Nature`** (+%20 hasar, +%10 DR aurası) craftla; DoT silahlarını bırakıp saf anlık burst (`Zenith` + `Force of Terra`) ile gündüz Hallow'da gir.",
    30: "Life sonrası **`Force of Life`** (kanat yerine geçer, +%20 hasar) craftla; kalkan kürelerini anında temizlemek için `Zenith` + `Slime Rain` ile gece Evil biyomunda gir.",
    31: "Shadow/Death sonrası **`Force of Death`** craftla; Underground Desert'ta arka plan duvarını koruyarak arena aç.",
    32: "Spirit sonrası **`Force of Spirit`** (200 canla dirilme) craftla; Soul Toggles'tan **Minimal Effects Preset** aç ve Okyanus üstünde `Betsy's Heart` dash'iyle dön.",
    33: "8 Champion'ın tamamı bitince `Force of Spirit` + `Force of Death` + `Force of Life` + `Chalice of the Moon` ile Uzay katmanında `Sigil of Champions` bas.",
    34: "Eridanus'tan **`Starstep Crystal`** kas → **`Eridanus Armor`** + **`Force of Cosmos`** craftla; `Sparkling Adoration` + `Force of Spirit` + 4-sınıf silahlarla (`Zenith`, `S.D.M.G.`, `Last Prism`, `Terraprisma`) Abominationn'a gir.",
    35: "Abominationn'ı birkaç kez kesip **`Anabasis Cell`** + bol **`Abominable Energy`** kas → **`Burning Desire`**, **`Eridanus`/`Styx Armor`**, **`Diffractor Blaster`** / **`Dragon's Demise`** ve 4 Mega-Soul craftla; Mutant'a öyle gir. `Styx Gazer` Mutant'tan ÖNCE yapılamaz (`Eternal Energy` ister).",
}


def build_farming_arcs() -> List[Dict[str, object]]:
    return [
        {
            "id": "arc-0",
            "arcNumber": 0,
            "stage": "Pre-HM",
            "title": "Arc 0: İlk 10 Dakika (Madene İnmeden Önce)",
            "subtitle": "Yüzey hazırlığı, Mutant Mod QoL kurulumu ve bedava ilk ekipmanlar",
            "bossRange": "Pre-Boss (Dakika 0–10)",
            "checklist": [
                {
                    "id": "a0-1",
                    "title": "Eternity Mode & Temel Ayarları Aç",
                    "detail": "Başlangıç envanterindeki `Mutant's Gift` ile Eternity Mode'u aktif et. Fargo ayarlarından `Translucent Projectiles` seçeneğini aç.",
                    "items": ["Mutant's Gift"],
                },
                {
                    "id": "a0-2",
                    "title": "Hızlı NPC Evleri & Piggy Bank Kur",
                    "detail": "Odun toplayıp Mutant Mod `Instahouse` ile 6–8 hızlı NPC evi dik; `Merchant` gelir gelmez `Piggy Bank` al (30'lu sonsuz iksir deposu için!).",
                    "items": ["Instahouse", "Piggy Bank"],
                },
                {
                    "id": "a0-3",
                    "title": "Yüzey Sandıkları, Odun & Çöl/Balkabağı Hazırlığı",
                    "detail": "Yüzeyi iki uca tara (`Hermes Boots` / `Cloud in a Bottle`), `Boreal Wood` ve `Cactus` keserek `Boreal Wood Enchantment` + `Cactus Enchantment` için temel malzemeyi topla; `Dryad` gelince `Pumpkin` ek.",
                    "items": ["Hermes Boots", "Boreal Wood Enchantment", "Cactus Enchantment", "Pumpkin Enchantment"],
                },
                {
                    "id": "a0-4",
                    "title": "Sky Island Baskını & Squirrel Workshop",
                    "detail": "Halat (Rope) veya `Gravitation Potion` ile Gökyüzü Adalarını yağmala: `Fledgling Wings` ve `Starfury` erken oyunu tamamen kırar. `The Squirrel Workshop` ile kopya/craft hazırlığı yap.",
                    "items": ["Fledgling Wings", "Starfury", "The Squirrel Workshop"],
                },
            ],
            "fastFarmTips": [
                "Gece yüzeyde yürürken düşen yıldızları topla — 100+ `Jester's Arrow` ilk 3 boss'u saniyeler içinde eritir.",
                "`Wood Enchantment` envanterde/vanity slotunda bile Bestiary & Banner hızını 2x yapar ve NPC indirimleri açar.",
            ],
            "avoidMistakes": [
                "Madene inmeden önce NPC evlerini erteleme: `Deviantt`, `Squirrel` ve `LumberJack` erken açıldıkça grind yarı yarıya düşer.",
                "İksirleri tek tek içip harcama; her temel iksiri 30'layıp `Piggy Bank`'e koyarak sonsuz buff'a çevir.",
            ],
        },
        {
            "id": "arc-1",
            "arcNumber": 1,
            "stage": "Pre-HM",
            "title": "Arc 1: İlk Maden & Erken Biyom Baskını",
            "subtitle": "Maden önceliği, yeraltı çöl/orman baskını ve ilk 3 boss",
            "bossRange": "Trojan Squirrel → King Slime → Eye of Cthulhu",
            "checklist": [
                {
                    "id": "a1-1",
                    "title": "Platinum/Gold & Can Kristali Rotası",
                    "detail": "Yeraltında 400 HP (`Life Crystal`) + `Platinum Armor` / `Platinum/Gold Bow` + `Silver`/`Tungsten` madenlerini topla.",
                    "items": ["Platinum Armor", "Platinum/Gold Bow", "Silver Enchantment"],
                },
                {
                    "id": "a1-2",
                    "title": "Erken Underground Desert (`Fossil Enchantment`)",
                    "detail": "`Desert Fossil` kazıp `Extractinator` ile `Sturdy Fossil` çıkar → `Fossil Armor` + **50 HP dirilme veren `Fossil Enchantment`** erken oyunun en güçlü sigortasıdır.",
                    "items": ["Fossil Armor", "Fossil Enchantment"],
                },
                {
                    "id": "a1-3",
                    "title": "Erken Underground Jungle Baskını",
                    "detail": "Ivy Chest'lerden `Boomstick` ara, `Jungle Spores` + `Stinger` ile `Snapthorn`, `Blade of Grass` ve yerleşik dash veren **`Jungle Enchantment`** craftla.",
                    "items": ["Boomstick", "Snapthorn", "Jungle Enchantment"],
                },
                {
                    "id": "a1-4",
                    "title": "Trojan Squirrel → King Slime → EoC Zinciri",
                    "detail": "`Trojan Squirrel` kesilince `Deviantt` NPC doğar (`Eternity Advisor` al!). Ardından `King Slime` (`Slimy Shield` + `Ninja Enchantment`) ve `Eye of Cthulhu` (`Shield of Cthulhu` + `Agitating Lens`) kes.",
                    "items": ["Eternity Advisor", "Slimy Shield", "Ninja Enchantment", "Shield of Cthulhu"],
                },
            ],
            "fastFarmTips": [
                "`Squirrel` NPC'si envanterinde bulunan Enchantment/aksesuarların kopyasını satar — craft ağaçlarında aynı parçayı iki kez farmlama!",
                "`Trojan Squirrel`'dan düşen `Box of Gizmos` envanterde pasif `Spelunker`/`Hunter` görüşü verir; maden hızını katlar.",
            ],
            "avoidMistakes": [
                "Eternity/Masochist Pre-HM'de tüm aksesuarları `Menacing` basma — `Warding` (-15/-24 hasar/vuruş) erken oyunda %30+ daha fazla hayatta kalma verir.",
                "`Wizard Enchantment`'ı Pre-HM'de aramaya çalışma (`Crystal Ball` Hardmode kapılıdır).",
            ],
        },
        {
            "id": "arc-2",
            "arcNumber": 2,
            "stage": "Pre-HM",
            "title": "Arc 2: Piramit, Evil Biyom & Hellstone",
            "subtitle": "Cursed Coffin, EoW/BoC, Queen Bee ve Underworld zırh sıçraması",
            "bossRange": "Cursed Coffin → EoW / BoC → Queen Bee",
            "checklist": [
                {
                    "id": "a2-1",
                    "title": "Piramit & `Cursed Coffin` Hazırlığı",
                    "detail": "Dünyada Piramit yoksa `Cursed Urn`'u **Shimmer**'a atıp **`Instachamber`** üret ve kendi piramit odanı oluştur. İçini platformla düzenleyip `Cursed Coffin` kes.",
                    "items": ["Cursed Urn", "Instachamber", "Accursed Ankh"],
                },
                {
                    "id": "a2-2",
                    "title": "Evil Bosslar (`EoW` / `BoC`) & `Demon Scythe`",
                    "detail": "`Jester's Arrow` + `Vilethorn` / `Demon Scythe` ile Evil Boss'u kesip `Worm Scarf` / `Brain of Confusion`, `Rotting Heart` / `Gutted Heart` ve **`Nightmare Pickaxe` / `Deathbringer Pickaxe`** aç.",
                    "items": ["Demon Scythe", "Worm Scarf", "Nightmare Pickaxe", "Deathbringer Pickaxe"],
                },
                {
                    "id": "a2-3",
                    "title": "Hellstone Madenciliği (`Molten` & `Obsidian`)",
                    "detail": "`Obsidian Skin Potion` ile Underworld'den `Hellstone` kaz → `Molten Armor`, `Obsidian Armor`, `Volcano` ve `Molten Enchantment` hazırla.",
                    "items": ["Molten Armor", "Obsidian Armor", "Volcano", "Molten Enchantment"],
                },
                {
                    "id": "a2-4",
                    "title": "Underground Jungle & `Queen Bee` Farmı",
                    "detail": "Yeraltı Jungle'da 3–4 katlı arena aç, `Bezoar` düşür, `Queen Bee`'yi 2–3 kez kesip `The Queen's Stinger`, `The Bee's Knees`, `Beenades` ve `Bee Enchantment` topla.",
                    "items": ["Bezoar", "The Queen's Stinger", "The Bee's Knees", "Bee Enchantment"],
                },
            ],
            "fastFarmTips": [
                "Eğer tek Evil biyomun varsa `Dryad` NPC'sini Graveyard biyomunda ziyaret edip karşı Evil tohumunu alabilirsin (`Worm Scarf` + `Brain of Confusion` ikisi birden!).",
                "`Meteorite` düştükten sonra `Star Cannon` craftlayıp `Queen Bee` ve `Skeletron` savaşlarını yarı sürede bitirebilirsin.",
            ],
            "avoidMistakes": [
                "`Queen Bee`'yi yüzeye çekme — yüzeyde enrage olur ve hız/hasarı katlanır.",
                "Skeletron öncesi `Hellwing Bow` aramaya çalışma (Shadow Key Dungeon'dadır).",
            ],
        },
        {
            "id": "arc-3",
            "arcNumber": 3,
            "stage": "Pre-HM",
            "title": "Arc 3: Dungeon, Shadow Chest & Pre-WoF Zirvesi",
            "subtitle": "Skeletron, Deerclops, Deviantt 2.0 ve Wall of Flesh final hazırlığı",
            "bossRange": "Skeletron → Deerclops → Deviantt (2.0) → Wall of Flesh",
            "checklist": [
                {
                    "id": "a3-1",
                    "title": "Skeletron & Dungeon Yağması",
                    "detail": "`Skeletron`'dan `Necromantic Brew` düşür. Dungeon'da `Cobalt Shield`, `Muramasa` (→ **`Night's Edge`**), `Shadow Key` ve `Bone` (→ `Necro Armor`, `Spinal Tap`) topla.",
                    "items": ["Necromantic Brew", "Cobalt Shield", "Muramasa", "Shadow Key", "Night's Edge"],
                },
                {
                    "id": "a3-2",
                    "title": "Shadow Chest'ler & `Deerclops` (`Deer Sinew`)",
                    "detail": "`Shadow Key` ile Underworld Shadow Chest'lerinden **`Hellwing Bow`** ve `Sunfury` aç. Kar biyomunda **platformsuz düz katı zeminde** `Deerclops` kesip **`Deer Sinew`** tüket (kalıcı dash; hasarı 0.95 katına indirir, başka dash takılıyken ikisi de kapanır).",
                    "items": ["Hellwing Bow", "Deer Sinew"],
                },
                {
                    "id": "a3-3",
                    "title": "Deviantt 2.0 Farmı → `Nekomi` & `SDF`",
                    "detail": "`Deviantt`'ı 2–3 kez kesip **`Sparkling Adoration`** (1.25x Graze!) ve `Deviating Energy` kas → **`Nekomi Armor`**, **`Supreme Deathbringer Fairy`**, **`Biotonic`** ve **`Zephyrus Boots`** craftla.",
                    "items": ["Sparkling Adoration", "Deviating Energy", "Nekomi Armor", "Supreme Deathbringer Fairy", "Biotonic", "Zephyrus Boots"],
                },
                {
                    "id": "a3-4",
                    "title": "Double Obsidian Instabridge & WoF",
                    "detail": "Mutant Mod **`Double Obsidian Instabridge`** ile tek tıkta tüm Underworld boyunca pürüzsüz köprü kur ve `Wall of Flesh`'i kes (`Pungent Eyeball` düşür!).",
                    "items": ["Double Obsidian Instabridge", "Pungent Eyeball"],
                },
            ],
            "fastFarmTips": [
                "`Double Obsidian Instabridge` hem lavı engeller hem de Hardmode'da `Champion of Earth` arenası olarak kalır.",
                "WoF'tan önce 30'lu temel iksir (`Ironskin`, `Endurance`, `Regeneration`, `Swiftness`, `Lifeforce` hariç) stokunu `Piggy Bank`'te tamamla.",
            ],
            "avoidMistakes": [
                "`Deerclops` savaşında platforma güvenme: Eternity'de yakınındayken platformdan düşersin, kanca ve uçan binek de çalışmaz.",
                "`Deviantt` savaşında düşen **sahte can kalplerine** dokunma (hasar verirler; ancak `Sparkling Adoration` taktıktan sonra güvenli olur).",
            ],
        },
        {
            "id": "arc-4",
            "arcNumber": 4,
            "stage": "HM",
            "title": "Arc 4: Hardmode İlk 30 Dakika (Hızlı Sıçrama)",
            "subtitle": "Wizard Enchantment, Biome Mimic farmı ve ilk 2 Hardmode boss",
            "bossRange": "Queen Slime → Banished Baron",
            "checklist": [
                {
                    "id": "a4-1",
                    "title": "Wizard NPC + `Crystal Ball` → **`Wizard Enchantment`**!",
                    "detail": "Yeraltında `Wizard NPC` kurtar (`Pungent Eyeball` + `Hunter Potion`), `Crystal Ball` al; `Wizard Hat`, `Magic Robe` ve üç mücevher cübbesiyle **`Wizard Enchantment`** yap! Hemen altına `Adamantite` veya `Tin Enchantment` tak.",
                    "items": ["Crystal Ball", "Wizard Enchantment", "Adamantite Enchantment"],
                },
                {
                    "id": "a4-2",
                    "title": "Pungent Eyeball (5x) + Battle Cry Biome Mimic Farmı",
                    "detail": "`Soul of Light`/`Night` ile `Key of Light` / `Key of Night` yapıp boş sandığa koy → **`Daedalus Stormbow`**, **`Dart Rifle/Pistol`** ve `Fetid Baghnakhs` dakikalar içinde düşer.",
                    "items": ["Pungent Eyeball", "Battle Cry", "Key of Light", "Key of Night", "Daedalus Stormbow", "Dart Rifle/Pistol"],
                },
                {
                    "id": "a4-3",
                    "title": "Ichor (`Golden Shower`) & Erken Kanat/Zırh",
                    "detail": "Yeraltı Crimson'dan `Ichor` kas (`Golden Shower` -15 Def tüm sınıflarda yan silah!). `Titanium Armor` / `Adamantite Armor`, `Zephyrus Boots` ve erken kanatlar (`Fairy/Frozen Wings` → `Queen Slime` `Gelic Wings`) tamamla.",
                    "items": ["Golden Shower", "Titanium Armor", "Gelic Wings", "Zephyrus Boots"],
                },
                {
                    "id": "a4-4",
                    "title": "Queen Slime → Banished Baron (`Pure Heart` parçaları)",
                    "detail": "`Queen Slime`'dan `Gelic Wings` alıp **`Pure Heart`** kombosunu kur; Blood Moon'da `Sanguine Staff` çıkarıp Okyanus'ta `Banished Baron` kes (`Rusted Oxygen Tank`: envanterde çalışır).",
                    "items": ["Pure Heart", "Sanguine Staff", "Rusted Oxygen Tank"],
                },
            ],
            "fastFarmTips": [
                "`Pungent Eyeball` (5x nadir mob) + `Battle Cry` (3x spawn, etkinlikte 2x) açıkken Hallow/Evil/Blood Moon farmı hızlanır; `War Horn` bunu 6x'e (etkinlikte 3.25x) çıkarır.",
                "`Wizard Enchantment` sadece **hemen altındaki** tekil Enchantment'ı Force seviyesine çıkarır — yanlış slota koyarsan 'Inactive' yazar!",
            ],
            "avoidMistakes": [
                "Hardmode başında saatlerce normal maden kazma — birkaç altar kırıp `Spelunker` + `Adamantite/Titanium` seti hızla bitir ve hemen `Wizard Enchantment` + Mimic silahlarına geç.",
                "`Banished Baron`'a saf tank zırhıyla güvenme (`Defenseless`: her isabet savunmandan siler).",
            ],
        },
        {
            "id": "arc-5",
            "arcNumber": 5,
            "stage": "HM",
            "title": "Arc 5: Mech Bosslar & Post-Mech Patlaması",
            "subtitle": "Optimal Mech sırası (Destroyer → Prime → Twins) ve Lifelight",
            "bossRange": "The Destroyer → Skeletron Prime → The Twins → Lifelight",
            "checklist": [
                {
                    "id": "a5-1",
                    "title": "1. Mech: `The Destroyer` → `Hallowed Armor` & `Super Star Shooter`",
                    "detail": "`Daedalus Stormbow` + `Holy Arrow` ile `Destroyer`'ı kes (`Remote Control`). Anında **`Hallowed Armor`**, **`Super Star Shooter`** ve **`Megashark`** açılır!",
                    "items": ["Remote Control", "Hallowed Armor", "Super Star Shooter", "Megashark"],
                },
                {
                    "id": "a5-2",
                    "title": "2. Mech: `Skeletron Prime` (Dodge KAPALI!)",
                    "detail": "`Adamantite`/`Titanium` + `Super Star Shooter` ile kesip **`Reinforced Plating`** (+4 Def/%4 DR) ve `Refractor Blaster` al.",
                    "items": ["Reinforced Plating", "Refractor Blaster"],
                },
                {
                    "id": "a5-3",
                    "title": "3. Mech: `The Twins` → **`Dubious Circuitry`**",
                    "detail": "`Hallowed Armor` (`Holy Protection` dodge!) + `Refractor Blaster` ile `Twins`'i kes (`Fused Lens`) ve 3 Mech kombosu **`Dubious Circuitry`** craftla.",
                    "items": ["Refractor Blaster", "Fused Lens", "Dubious Circuitry"],
                },
                {
                    "id": "a5-4",
                    "title": "Chlorophyte Madenciliği & `Lifelight`",
                    "detail": "`Pickaxe Axe` ile Jungle'da `Chlorophyte` kaz (`Chlorophyte Bullets`, `True Night's Edge`, `Turtle Armor`) ve gündüz Hallow'da `Lifelight` kes.",
                    "items": ["Chlorophyte Bullets", "True Night's Edge", "Life Revitalizer"],
                },
            ],
            "fastFarmTips": [
                "Mech'leri **Destroyer → Skeletron Prime → The Twins** sırasıyla kesmek en kolay eğridir: her boss bir sonrakinin en güçlü eşyasını açar.",
                "Jungle'da `Chlorophyte` madenini blok blok kazıp 1 parça bırakarak veya mud bloklarına ekerek pasif çoğaltabilirsin.",
            ],
            "avoidMistakes": [
                "`Hallowed Enchantment`'ı dodge için takma — 1.4+ dodge sadece **`Hallowed Armor`** set bonusundadır!",
                "`The Twins`'te iki gözü aynı anda Faz 2'ye sokma; tek göze odaklan.",
            ],
        },
        {
            "id": "arc-6",
            "arcNumber": 6,
            "stage": "HM",
            "title": "Arc 6: Plantera, Post-Plantera Dungeon & Moon Event Farmı",
            "subtitle": "Plantera arenası, Terra Blade, Spectre ve Pumpkin/Frost Moon",
            "bossRange": "Plantera → Golem",
            "checklist": [
                {
                    "id": "a6-1",
                    "title": "Dev Plantera Arenası (`City Buster`) & `Plantera`",
                    "detail": "Underground Jungle'da `City Buster` ile dev kare arena + altta diken topu çukuru aç. `Durendal` + `Sanguine Staff` ya da `Refractor Blaster` ile kes (`Magical Bulb` düşer).",
                    "items": ["City Buster", "Refractor Blaster", "Magical Bulb"],
                },
                {
                    "id": "a6-2",
                    "title": "Solar Eclipse (`Terra Blade`) & Post-Plantera Dungeon",
                    "detail": "Plantera sonrası Solar Eclipse'ten `Broken Hero Sword` düşürüp 1.4.4 **`Terra Blade`** yap! Dungeon'da `Ectoplasm` (`Spectre Armor`/`Spectre Enchantment`), **`Master Ninja Gear`** ve **`Lithospheric Lantern`** kas.",
                    "items": ["Broken Hero Sword", "Terra Blade", "Ectoplasm", "Spectre Enchantment", "Master Ninja Gear", "Lithospheric Lantern"],
                },
                {
                    "id": "a6-3",
                    "title": "Abominationn NPC ile Pumpkin & Frost Moon Farmı",
                    "detail": "Pumpkin Moon (`Spooky Armor`, `Spooky Enchantment`, `Dark Harvest`, `Pumpking's Cape`) ve Frost Moon (`Razorpine`, `Snowman Cannon`, `Chain Gun`, `Ice Queen's Tiara`) eşyalarını topla.",
                    "items": ["Spooky Armor", "Razorpine", "Snowman Cannon", "Chain Gun"],
                },
                {
                    "id": "a6-4",
                    "title": "Jungle Temple Temizliği & `Golem`",
                    "detail": "Eternity'de önce sunağa yaklaşıp `Lihzahrd Blessing` al, sonra tapınak odasındaki tuzakları sök (platform işe yaramaz) ve `Terra Blade` + `Spectre Enchantment` ile `Golem` kes (`Lihzahrd Treasure Box` + `Beetle Husk`).",
                    "items": ["Lihzahrd Treasure Box", "Beetle Armor", "Beetle Enchantment"],
                },
            ],
            "fastFarmTips": [
                "`City Buster` Jungle Temple dışındaki Plantera arenasını 3 saniyede kusursuz kareye çevirir.",
                "`Magical Bulb` zehir bağışıklığı ve ışıkta can yenileme verir.",
            ],
            "avoidMistakes": [
                "Plantera'yı küçük bir mağarada kesmeye çalışma — `Ivy Venom` ve zıplayan diken topları dar alanda kaçışı imkânsız kılar.",
                "Golem'i tapınak dışına çıkarma (enrage olur).",
            ],
        },
        {
            "id": "arc-7",
            "arcNumber": 7,
            "stage": "HM",
            "title": "Arc 7: Gaia Armor, Betsy, Fishron, EoL & Pillars",
            "subtitle": "Geç Hardmode güç zirvesi ve Moon Lord 4-sınıf rotasyonu",
            "bossRange": "Betsy → Duke Fishron → Empress of Light → Lunatic Cultist → Moon Lord",
            "checklist": [
                {
                    "id": "a7-1",
                    "title": "Martian Madness & OOA Tier 3 (`Betsy`)",
                    "detail": "Post-Golem Martian Madness (`Xeno Staff`, `Influx Waver`, `Saucer Control Console`) ve OOA Tier 3 (`Betsy`) kes → **`Betsy's Heart`** (ateşli dash) + **`Betsy's Wrath`** (-25 Def).",
                    "items": ["Xeno Staff", "Betsy's Heart", "Betsy's Wrath"],
                },
                {
                    "id": "a7-2",
                    "title": "Duke Fishron & Empress of Light",
                    "detail": "`Truffle Worm` ile `Duke Fishron` (`Razorblade Typhoon`, `Tsunami`, `Fishron Wings`, `Mutant Antibodies`) ve `Prismatic Lacewing` ile `EoL` (`Soaring Insignia`, `Precision Seal`, `Terraprisma`) kes. İkisi de Moon Lord sonrası **`Mark of the Master`** malzemesi.",
                    "items": ["Razorblade Typhoon", "Mutant Antibodies", "Soaring Insignia", "Precision Seal", "Terraprisma"],
                },
                {
                    "id": "a7-3",
                    "title": "Lunatic Cultist → `Mutant's Pact` & `Verdant Doomsayer Mask`",
                    "detail": "`Lunatic Cultist` kesip **`Mutant's Pact`** (+1 kalıcı Fargo's slotu!) tüket ve `Celestial Rune` + 4 Pillar Fragment ile **`Verdant Doomsayer Mask`** craftla.",
                    "items": ["Mutant's Pact", "Celestial Rune", "Verdant Doomsayer Mask"],
                },
                {
                    "id": "a7-4",
                    "title": "`Gaia Armor` + 4 Pillar Silahı → `Moon Lord`",
                    "detail": "Moon Lord'un çağırdığı sınıf +%75 vurduğu için **`Gaia Armor`** + 4 sınıf silahı (`Solar Eruption`, `Phantasm`, `Nebula Blaze`, `Kaleidoscope`) + `Terraprisma` hazırla ve **`Chalice of the Moon`** düşür!",
                    "items": ["Gaia Armor", "Daybreak", "Vortex Beater", "Nebula Blaze", "Stardust Dragon Staff", "Chalice of the Moon"],
                },
            ],
            "fastFarmTips": [
                "OOA Tier 3'te platform/hoik + `Valhalla Knight` Ballista/Sentry kurulumu 7. dalgaya kadar AFK'ya yakın hız sağlar.",
                "`Betsy's Wrath` (-25 Def) Post-Betsy'den Abominationn'a kadar (Mutant bağışık) oyundaki en yüksek DPS destek yan silahıdır — asla kasaya kaldırma!",
            ],
            "avoidMistakes": [
                "Eternity/Masochist `Moon Lord`'a tek sınıfla girme: çağrılan sınıfın +%75 hasarını beş turun üçünde kaçırırsın.",
                "Post-ML `Force` eşyalarını Moon Lord öncesi craftlamaya çalışma (`Luminite Omniforge` 25 `Luminite Bar` ister).",
            ],
        },
        {
            "id": "arc-8",
            "arcNumber": 8,
            "stage": "Post-ML",
            "title": "Arc 8: Post-Moon Lord & 8 Champion Anti-Grind Kısayolu",
            "subtitle": "Luminite Omniforge, Zenith, Champion drop kısayolu ve Eridanus",
            "bossRange": "8 Champions → Eridanus, Champion of Cosmos",
            "checklist": [
                {
                    "id": "a8-1",
                    "title": "`Luminite Omniforge`, `Zenith` & Lunar Zırhlar",
                    "detail": "`25x Luminite Bar` + `5x Gizmo Parts` + `Ancient Manipulator`, `Crystal Ball`, `Autohammer`, HM örs ve HM fırınla **`Luminite Omniforge`** yap (Force ve sınıf Soul'larına yeter; `Crucible of the Cosmos` Mega-Soul'lara kadar bekleyebilir). `Ancient Manipulator`'da **`Sigil of Champions`** üret; `Solar Flare Armor` + **`Zenith`** + `Celestial Starboard` hazırla.",
                    "items": ["Crucible of the Cosmos", "Sigil of Champions", "Solar Flare Armor", "Zenith", "Celestial Starboard"],
                },
                {
                    "id": "a8-2",
                    "title": "Anti-Grind: 8 Champion'dan Hazır Enchantment Düşür!",
                    "detail": "Tek tek onlarca Enchantment farmlamak yerine 8 Champion'ı kolaydan zora (Timber → Terra → Earth → Nature → Life → Death → Spirit → Will) kes — her Champion kendi Force'unun Enchantment'larını doğrudan düşürür!",
                    "items": ["Force of Timber", "Force of Terra", "Force of Earth", "Force of Nature", "Force of Life", "Force of Death", "Force of Spirit", "Force of Will"],
                },
                {
                    "id": "a8-3",
                    "title": "Uzay Arenası & `Eridanus, Champion of Cosmos`",
                    "detail": "`Force of Spirit` + `Force of Death` + `Force of Life` + `Chalice of the Moon` ile Uzay'da `Eridanus` kes → **`Starstep Crystal`** topla.",
                    "items": ["Starstep Crystal"],
                },
                {
                    "id": "a8-4",
                    "title": "`Eridanus Armor` & **`Force of Cosmos`**",
                    "detail": "`Starstep Crystal` ile 4-sınıf rotasyon zırhı **`Eridanus Armor`** ve 9. Force olan **`Force of Cosmos`** craftla.",
                    "items": ["Eridanus Armor", "Force of Cosmos"],
                },
            ],
            "fastFarmTips": [
                "Champion'ları birden fazla keserek eksik tüm Enchantment'ları toplayıp `Squirrel` NPC'den kopyalamak, Vanilla'da tek tek maden/zırh kasmaktan 5–10 kat hızlıdır!",
                "`Champion of Spirit` için `City Buster` kullanırken **arka plan çöl duvarını kırma** (doğal duvar gerekir).",
            ],
            "avoidMistakes": [
                "`Champion of Spirit`'te ellere değil gövdeye vur: eller hasarın yarısını alır.",
                "`Champion of Life`'ta DoT silahlarına güvenme (ağır DoT direnci vardır).",
            ],
        },
        {
            "id": "arc-9",
            "arcNumber": 9,
            "stage": "Post-ML",
            "title": "Arc 9: Final Hazırlığı, Mutant & Soul of Eternity",
            "subtitle": "Abominationn çoklu farmı, 4 Mega-Soul, Styx Armor ve final zaferi",
            "bossRange": "Abominationn → Mutant → Soul of Eternity",
            "checklist": [
                {
                    "id": "a9-1",
                    "title": "`Abominationn` Çoklu Farm → `Abominable Energy` & `Anabasis Cell`",
                    "detail": "`Eridanus Armor` + `Force of Cosmos` + `Force of Spirit` + `Sparkling Adoration` ile `Abominationn`'ı birkaç kez kes: **`Anabasis Cell`** (Cheat-Death!) ve 4 Mega-Soul için bol **`Abominable Energy`** topla.",
                    "items": ["Anabasis Cell", "Abominable Energy"],
                },
                {
                    "id": "a9-2",
                    "title": "4 Mega-Soul Craftı (`Crucible of the Cosmos`)",
                    "detail": "`Abominable Energy` ile 4 ana sütunu birleştir: **`Soul of Terraria`** (9 Force), **`Soul of the Universe`** (4 Class Soul), **`Soul of Dimensions`** (5 Utility Soul) ve **`Soul of the Master`** (6 Eternity kombosu).",
                    "items": ["Soul of Terraria", "Soul of the Universe", "Soul of Dimensions", "Soul of the Master"],
                },
                {
                    "id": "a9-3",
                    "title": "`Styx Armor` + Final Silahlar + Soul Toggles Temizliği",
                    "detail": "**`Eridanus`** ya da **`Styx Armor`**, **`Burning Desire`** ve sınıf silahını (`Diffractor Blaster`, `Dragon's Demise`, `Gemini Glaives`) craftla; `Staff of Unleashed Ocean` çantadan düşer. Soul Toggles'tan **Minimal Effects Preset** açarak ekranı temizle.",
                    "items": ["Styx Armor", "Burning Desire", "Diffractor Blaster", "Dragon's Demise", "Gemini Glaives", "Staff of Unleashed Ocean"],
                },
                {
                    "id": "a9-4",
                    "title": "`Mutant` Zaferi → **`Soul of Eternity`**",
                    "detail": "`Mutant Presence` dodge'u ve can çalmayı kapatır: **`Burning Desire` graze'i (`1.30x`) + `Anabasis Cell`** işe yarar. Mutant sonrası `Mutant Eye`, `Eternal Energy`, `The Penetrator` `Styx Gazer` ve **`Soul of Eternity`** craftla!",
                    "items": ["Mutant Eye", "Eternal Energy", "The Penetrator", "Soul of Eternity"],
                },
            ],
            "fastFarmTips": [
                "`Abominationn`'ı ilk kestikten sonra `Styx Armor` + `Anabasis Cell` kuşanıp 2.–3. kesimleri yarı sürede yapabilirsin.",
                "`Mutant` savaşında `Translucent Projectiles` + `Minimal Effects Preset` açık olmazsa kendi mermilerin ölümcül `Phantasmal Deathray`'leri gizler!",
            ],
            "avoidMistakes": [
                "Mutant'ta dodge ve can çalmaya dayanan build'le girme (`Mutant Presence` ikisini de kapatır).",
                "`Anabasis Cell`'ı (Cheat-Death) takmadan Mutant Faz 2 / Masochist'e girme.",
            ],
        },
    ]


def build_anti_grind_shortcuts() -> List[Dict[str, object]]:
    return [
        {
            "id": "sc-squirrel",
            "title": "Squirrel NPC Kopyalama Hilesi",
            "category": "Mutant Mod",
            "detail": "Envanterinde bulunan çoğu Enchantment, aksesuar ve silahın kopyasını `Squirrel` NPC'sinden doğrudan para karşılığı alabilirsin. Aynı parçayı iki farklı Force/Soul için asla iki kez farmlama!",
            "items": ["The Squirrel Workshop", "Wizard Enchantment"],
        },
        {
            "id": "sc-deviantt",
            "title": "Deviantt Nadir Mob & Boss Çağırıcıları",
            "category": "Mutant Mod",
            "detail": "`Deviantt` NPC'si nadir düşmanların (Mimic, Tim, Rune Wizard, Pinky, Nymph vb.) ve mini-bossların çağırıcılarını satar. `Eternity Advisor` ile o aşamada eksik olan her eşyayı canlı gör.",
            "items": ["Eternity Advisor", "Deviating Energy"],
        },
        {
            "id": "sc-pungent-battlecry",
            "title": "Pungent Eyeball (5x) + Battle Cry (3x)",
            "category": "Hızlı Drop",
            "detail": "Wall of Flesh drop'u `Pungent Eyeball` nadir mob spawn oranını 5 kat artırır; Mutant Mod `Battle Cry` spawn hızını 3 katına (etkinlikte 2), `War Horn` 6 katına (etkinlikte 3.25) çıkarır. Birlikte `Rod of Discord`, `Ectoplasm` ve Biome Mimic farmını hızlandırır.",
            "items": ["Pungent Eyeball", "Battle Cry", "Rod of Discord"],
        },
        {
            "id": "sc-30potions",
            "title": "30'lu Sonsuz İksir (Piggy Bank)",
            "category": "QoL",
            "detail": "Aynı iksirden 30 adet yapıp `Piggy Bank` veya envanterde tuttuğunda sınırsız pasif buff verir. Boss öncesi tek tek iksir basma derdi biter; `Chalice of the Moon` sonrası neredeyse hepsi tek slotta toplanır.",
            "items": ["Piggy Bank", "Chalice of the Moon"],
        },
        {
            "id": "sc-builders",
            "title": "Tek Tık Arena: Instahouse, Instabridge & City Buster",
            "category": "Arena",
            "detail": "`Instahouse` ile anında NPC evi, `Double Obsidian Instabridge` ile saniyeler içinde Underworld köprüsü, `City Buster` ile dev Plantera / Champion yeraltı arenaları aç.",
            "items": ["Instahouse", "Double Obsidian Instabridge", "City Buster"],
        },
        {
            "id": "sc-shimmer",
            "title": "Kritik Shimmer (Aether) Dönüşümleri",
            "category": "Shimmer",
            "detail": "`Cursed Urn` → `Instachamber` (piramit oluşturma), `Ankh Charm` / `Terraspark` ikili aksesuar parçaları arası anlık takas, fazla `Life Crystal` / `Mana Crystal` → kalıcı can/mana yenileme yükseltmesi!",
            "items": ["Bottomless Shimmer Bucket", "Instachamber", "Ankh Charm"],
        },
    ]


CLASS_KEY_FROM_ARCH = {
    "Melee": "melee",
    "Ranged": "ranged",
    "Magic": "magic",
    "Summon": "summoner",
    "Multiclass": "mixed",
}

CLASS_LABEL_FROM_KEY = {
    "melee": "Melee",
    "ranged": "Ranged",
    "magic": "Magic",
    "summoner": "Summoner",
    "mixed": "Mixed",
}

def build_fishing_guide() -> Dict[str, object]:
    """Verified Vanilla 1.4.4 + Fargo's Souls 2.0 & Mutant Mod Fishing Guide (from #80 & #85)."""
    return {
        "arcWorthTable": [
            {
                "arc": "Arc 0 (İlk 10 Dk)",
                "verdict": "ATLA",
                "where": "Yüzey sandıkları & NPC evleri",
                "when": "Madene inmeden önce (oltasız/düşük yemle)",
                "targets": ["Instahouse", "Piggy Bank"],
                "why": "Düşük olta ve yemle zaman kaybıdır; önce yüzey sandıklarını, NPC evlerini ve Piggy Bank'i kur.",
            },
            {
                "arc": "Arc 1 (Pre-Boss → King Slime/EoC)",
                "verdict": "OPSİYONEL",
                "where": "Oasis (Çöl), Sky (Gökyüzü), Bal (50+ blok)",
                "when": "Haritada Bast Statue / Fledgling Wings çıkmadıysa",
                "targets": ["Bast Statue", "Sandstorm in a Bottle", "Fledgling Wings", "Honeyfin"],
                "why": "Oasis'ten +5 DEF Bast Statue, Sky'dan Fledgling Wings ve Baldan 120 HP Honeyfin erken oyunu rahatlatır.",
            },
            {
                "arc": "Arc 2 (Post-EoW/BoC → Queen Bee)",
                "verdict": "WORTH",
                "where": "UG/Yüzey Jungle & Underworld Lav (2 kaynak)",
                "when": "Evil Boss sonrası, Yağmurda veya 04:30–06:00 / 18:00–19:30",
                "targets": ["Variegated Lardfish", "Double Cod", "Obsidian Crate", "Lavaproof Fishing Hook", "Flarefin Koi"],
                "why": "30'lu Summoning/Ammo iksirleri + Lavda 2-kaynakla >2× hızlı Obsidian Crate & Lavaproof Hook açılır.",
            },
            {
                "arc": "Arc 3 (Post-Skeletron → WoF)",
                "verdict": "WORTH",
                "where": "Cavern, Evil Biyom & Kar Biyomu",
                "when": "Deerclops/WoF öncesi; Angler günlük görevleriyle",
                "targets": ["Armored Cavefish", "Ebonkoi", "Hemopiranha", "Frost Minnow"],
                "why": "30'lu Endurance/Wrath/Rage/Warmth iksirlerini tamamla ve Angler görevlerini biriktir (1.4.4'te HM için Pre-HM sandık biriktirme!).",
            },
            {
                "arc": "Arc 4 (Hardmode İlk 30 Dk)",
                "verdict": "ÇOK WORTH",
                "where": "Hallow & Blood Moon (Chum Caster ile)",
                "when": "WoF kesilir kesilmez! (En verimli balıkçılık dönemi)",
                "targets": ["Prismite", "Crystal Serpent", "Chum Caster", "Dreadnautilus", "Sanguine Staff", "Titanium Crate"],
                "why": "Sıfır HM boss kesmeden 30'lu Lifeforce (Prismite), Crystal Serpent, Dreadnautilus'tan %100 Sanguine Staff ve HM maden sandıkları!",
            },
            {
                "arc": "Arc 5–6 (Mech → Plantera → Golem)",
                "verdict": "ATLA",
                "where": "Sadece Angler NPC + Shimmer",
                "when": "Yalnızca eksik Tackle/Fish Finder parçası kaldıysa",
                "targets": ["Angler Tackle Bag", "High Test Fishing Line"],
                "why": "30'lu iksirlerin tamamsa balık tutarak vakit kaybetme; fazla Angler ödüllerini Shimmer'da döndürüp bosslara odaklan.",
            },
            {
                "arc": "Arc 7 (Post-Golem → Duke Fishron)",
                "verdict": "WORTH",
                "where": "UG Glowing Mushroom → Okyanus (1,000+ su)",
                "when": "Betsy sonrası (Betsy's Heart + Betsy's Wrath ile)",
                "targets": ["Truffle Worm", "Mutant Antibodies", "Razorblade Typhoon", "Shrimpy Truffle"],
                "why": "Truffle Worm ile Duke Fishron çağır; +%25 hasarlı Mutant Antibodies, Razorblade Typhoon ve kalıcı güçlendirilmiş Shrimpy Truffle al.",
            },
            {
                "arc": "Arc 8–9 (Post-ML → Soul of Eternity)",
                "verdict": "ZORUNLU",
                "where": "Luminite Omniforge (Trawler), Crucible of the Cosmos (Dimensions) + Squirrel NPC",
                "when": "Post-Moon Lord / Abominationn sonrası",
                "targets": ["Trawler Soul", "Golden Fishing Rod", "Lavaproof Tackle Bag", "Angler Enchantment", "Soul of Dimensions"],
                "why": "Soul of Dimensions → Soul of Eternity için Trawler Soul zorunludur (+10 olta/lure ve kalıcı Sonar/Crate buff'ı).",
            },
        ],
        "mechanics": {
            "poolSizes": [
                {"liquid": "Su (Water)", "minTiles": 75, "zeroPenalty": "300+ blok", "note": "Üstte sarkık bloklar altındaki sütunları keser; temiz dikdörtgen havuz yap."},
                {"liquid": "Lav (Lava)", "minTiles": 75, "zeroPenalty": "300+ blok", "note": "En az 2 lav kaynağı birleştirildiğinde ısırma hızı >2 kat artar (660 → 240 tick!)."},
                {"liquid": "Bal (Honey)", "minTiles": 50, "zeroPenalty": "200+ blok", "note": "50–199 blok arası ceza uygulanır ama avlanabilir (`Honeyfin` = 120 HP!)."},
                {"liquid": "Okyanus (Ocean)", "minTiles": 1000, "zeroPenalty": "1,000+ blok", "note": "Harita kenarından 380 blok mesafe içinde geçerlidir (`Duke Fishron` arenası)."},
            ],
            "fpFormula": "Fishing Power = (Olta + Yem + Zırh + Aksesuarlar + Buff'lar + Gummy Worm + Chum) × Saat × Hava × Ay × Göl Cezası",
            "fpStacking": [
                {"name": "Lavaproof Tackle Bag", "bonus": "+10 FP", "note": "Angler Tackle Bag + Angler Earring ile FP'si toplamsal birikir (+30 FP toplam)!"},
                {"name": "Angler Tackle Bag", "bonus": "+10 FP", "note": "Olta kopmama & yem tasarrufu birikmez ama +10 FP stacklenir."},
                {"name": "Angler Earring", "bonus": "+10 FP", "note": "Tackle Bag'lerle birlikte takıldığında +10 ekstra FP verir."},
                {"name": "Angler Armor", "bonus": "+15 FP", "note": "10 / 15 / 20 Angler göreviyle kazanılır (1.4.4'te Shimmer döngüsü YOKTUR!)."},
                {"name": "Fishing Bobber", "bonus": "+10 FP", "note": "Görev ödülü (+10 FP); biyom varyantlarıyla tek başına +10 sağlar."},
                {"name": "Gummy Worm", "bonus": "+3 Kalıcı FP", "note": "Gold Worm'u Shimmer'a atarak karakter başına 1 kez kalıcı tüketilir."},
                {"name": "Chum Bucket", "bonus": "+11 / +17 / +20 FP", "note": "Suya 1 / 2 / 3 adet atılır (Blood Moon balıkçılık moblarından %50 düşer)."},
                {"name": "Fishing Potion", "bonus": "+15 FP", "note": "Mutant Mod'da 30'layıp Piggy Bank'e koyarak sonsuz aktif tut!"},
            ],
            "lavaFishing": {
                "sources": ["Hotline Fishing Hook", "Lavaproof Fishing Hook", "Lavaproof Tackle Bag"],
                "speedRule": "3 yöntem vardır: (1) Hotline Fishing Hook, (2) Lavaproof Fishing Hook / Tackle Bag, (3) Underworld lav böcekleri (Magma Snail, Lavafly, Hell Butterfly). Tek kaynak yavaştır (660 tick); herhangi 2 kaynağı birleştirmek ısırma eşiğini 240 tick'e (>2× hız!) düşürür (3.'sü ekstra hız vermez).",
            },
            "crateWarning144": "1.4.4 Kuralı: Pre-Hardmode sandıkları (Wooden, Iron, Golden, Jungle, Sky, Oasis, Obsidian) Hardmode sandıklarından (Pearlwood, Mythril, Titanium, Bramble, Azure, Mirage, Hellstone) TAMAMEN AYRIDIR. Pre-HM sandık biriktirip Hardmode'da açmak HM madeni DÜŞÜRMEZ!",
            "shimmerCycles": [
                {
                    "title": "Tackle Trio Döngüsü (Angler Anti-Grind)",
                    "cycle": ["High Test Fishing Line", "Angler Earring", "Tackle Box"],
                    "note": "Fazla düşen parçayı Shimmer'a atarak eksik Angler Tackle Bag parçasını anında al!",
                },
                {
                    "title": "Fish Finder Trio Döngüsü (Cell Phone / Shellphone)",
                    "cycle": ["Sextant", "Weather Radio", "Fisherman's Pocket Guide"],
                    "note": "Aynı bilgi aksesuarından iki tane düşerse Shimmer'da döngüye sok.",
                },
                {
                    "title": "Bonus Shimmer Kısayolları",
                    "cycle": ["Gold Worm", "Gummy Worm", "Magma Stone", "Lava Charm"],
                    "note": "Gold Worm → Gummy Worm (+3 kalıcı FP) | Magma Stone → Lava Charm (Terraspark için!).",
                },
            ],
            "factChecks144": [
                "1.4.4 Nerf: `Seafood Dinner` artık Exquisitely Stuffed değil, 14 dakikalık Plenty Satisfied (Orta seviye yemek) verir.",
                "1.4.4 Kuralı: `Angler Hat`, `Angler Vest` ve `Angler Pants` Shimmer'da birbirine DÖNÜŞMEZ (10/15/20 görev).",
                "1.4.4 Kuralı: `Lava Charm` doğrudan Obsidian Crate'ten değil, içinden %100 çıkan `Obsidian Lock Box`'tan (Shadow Key) veya `Magma Stone`'u Shimmer'a atarak çıkar.",
            ],
        },
        "potionFish": [
            {"fish": "Armored Cavefish", "potion": "Endurance Potion", "effect": "-%10 alınan hasar (DR)", "biome": "Çöl hariç her biyom", "layer": "Underground / Cavern", "stage": "Pre-HM"},
            {"fish": "Prismite", "potion": "Lifeforce Potion", "effect": "+%20 Maksimum HP", "biome": "Hallow", "layer": "Her katman", "stage": "HM"},
            {"fish": "Ebonkoi", "potion": "Wrath Potion", "effect": "+%10 tüm hasar", "biome": "Corruption", "layer": "Her katman", "stage": "Pre-HM"},
            {"fish": "Hemopiranha", "potion": "Rage Potion", "effect": "+%10 kritik şansı", "biome": "Crimson", "layer": "Her katman", "stage": "Pre-HM"},
            {"fish": "Crimson Tigerfish", "potion": "Heartreach Potion", "effect": "Dev kalp toplama menzili", "biome": "Crimson", "layer": "Her katman", "stage": "Pre-HM"},
            {"fish": "Variegated Lardfish", "potion": "Summoning Potion", "effect": "+1 bedava minyon slotu", "biome": "Jungle", "layer": "Underground / Cavern", "stage": "Pre-HM"},
            {"fish": "Flarefin Koi", "potion": "Inferno Potion", "effect": "Etrafında yakan ateş halkası (+2 Obsidifish)", "biome": "Lav (Lava)", "layer": "Her katman (Lav)", "stage": "Pre-HM"},
            {"fish": "Obsidifish", "potion": "Inferno Potion", "effect": "Inferno & Warmth/Obsidian sinerjisi", "biome": "Lav (Lava)", "layer": "Her katman (Lav)", "stage": "Pre-HM"},
            {"fish": "Double Cod", "potion": "Ammo Reservation Potion", "effect": "%20 cephane tasarrufu", "biome": "Jungle", "layer": "Surface / Sky", "stage": "Pre-HM"},
            {"fish": "Frost Minnow", "potion": "Warmth Potion", "effect": "-%30 buz/soğuk hasarı (Deerclops/Frost Moon)", "biome": "Snow", "layer": "Her katman", "stage": "Pre-HM"},
            {"fish": "Honeyfin", "potion": "Honeyfin", "effect": "Doğrudan tüketilir: 120 HP anlık iyileşme (Pre-HM #1!)", "biome": "Bal (50+ blok)", "layer": "Her katman", "stage": "Pre-HM"},
            {"fish": "Seafood Dinner", "potion": "Seafood Dinner", "effect": "Plenty Satisfied (14 dk Orta yemek — 1.4.4 nerf)", "biome": "Herhangi 2 balık @ Cooking Pot", "layer": "Her katman", "stage": "Pre-HM"},
            {"fish": "Damselfish", "potion": "Calming Potion", "effect": "Düşman spawn hızını düşürür", "biome": "Saf Purity", "layer": "Sky (Gökyüzü)", "stage": "Pre-HM"},
            {"fish": "Specular Fish", "potion": "Recall Potion", "effect": "Anlık eve dönüş (& Wormhole Potion)", "biome": "Purity / Snow", "layer": "Underground / Cavern", "stage": "Pre-HM"},
        ],
        "cratesAndCatches": [
            {
                "name": "Oasis Crate",
                "biome": "Desert / Oasis (Mirage Crate: HM)",
                "stage": "Pre-HM+",
                "drops": ["Bast Statue", "Ancient Chisel", "Sandstorm in a Bottle", "Magic Conch", "Scarab Fishing Rod"],
                "highlight": "Sınırsız +5 DEF `Bast Statue` ve `Sandstorm in a Bottle` için erken oyunun en iyi sandığı!",
            },
            {
                "name": "Sky Crate",
                "biome": "Sky (Azure Crate: HM)",
                "stage": "Pre-HM+",
                "drops": ["Fledgling Wings", "Starfury", "Shiny Red Balloon", "Lucky Horseshoe", "Celestial Magnet"],
                "highlight": "Gökyüzü adalarında çıkmadıysa 1.4.4'te sınırsız `Fledgling Wings` ve `Starfury` kaynağı.",
            },
            {
                "name": "Jungle Crate",
                "biome": "Jungle (Bramble Crate: HM)",
                "stage": "Pre-HM+",
                "drops": ["Feral Claws", "Anklet of the Wind", "Boomstick", "Fiberglass Fishing Pole"],
                "highlight": "Erken `Boomstick`, `Anklet of the Wind` (Terraspark) ve `Feral Claws` (Melee/Whip hızı).",
            },
            {
                "name": "Obsidian Crate",
                "biome": "Lava (Hellstone Crate: HM)",
                "stage": "Pre-HM+",
                "drops": ["Obsidian Lock Box", "Lavaproof Fishing Hook", "Demon Conch", "Hellwing Bow", "Lava Charm"],
                "highlight": "`Obsidian Lock Box` (Shadow Key ile `Hellwing Bow`, `Lava Charm`) + doğrudan `Lavaproof Fishing Hook`!",
            },
            {
                "name": "Chum Caster",
                "biome": "Blood Moon Balıkçılığı (HM: Dreadnautilus)",
                "stage": "Pre-HM → HM",
                "drops": ["Chum Caster", "Chum Bucket", "Dreadnautilus", "Sanguine Staff", "Bloody Tear"],
                "highlight": "Blood Moon mob şansını 2x yapar! HM Blood Moon'da `Dreadnautilus` %100 (Expert/Master) **`Sanguine Staff`** düşürür!",
            },
            {
                "name": "Crystal Serpent",
                "biome": "HM Biyom Silahları & Özel Avlar",
                "stage": "HM",
                "drops": ["Crystal Serpent", "Bladetongue", "Toxikarp", "Frog Leg", "Truffle Worm"],
                "highlight": "Erken HM'de sıfır boss keserek Hallow/Crimson/Corruption'dan S-tier silah + her sudan `Frog Leg` (`Amphibian Boots`).",
            },
        ],
        "multiBiomeHub": {
            "thresholds": [
                {"biome": "Jungle", "tiles": "140 blok", "layer": "Surface / Cavern", "note": "Double Cod (Surface) ve Variegated Lardfish (Cavern)"},
                {"biome": "Hallow", "tiles": "125 blok", "layer": "Her katman (HM)", "note": "Prismite (Lifeforce Potion) ve Crystal Serpent"},
                {"biome": "Corruption / Crimson", "tiles": "300 blok", "layer": "Her katman", "note": "Ebonkoi (Wrath) veya Hemopiranha/Tigerfish (Rage/Heartreach); Hallow ile birbirini nötrler!"},
                {"biome": "Snow", "tiles": "1,500 blok", "layer": "Her katman", "note": "Frost Minnow (Warmth Potion)"},
                {"biome": "Desert / Oasis", "tiles": "1,500 blok", "layer": "Surface / Cavern", "note": "Oasis/Mirage Crate (Bast Statue, Sandstorm)"},
                {"biome": "Glowing Mushroom", "tiles": "100 blok", "layer": "Underground (HM)", "note": "Truffle Worm (666% yem — Duke Fishron çağırıcısı)"},
                {"biome": "Ocean", "tiles": "1,000 su bloku", "layer": "Kenardan ≤380 blok", "note": "Duke Fishron & Banished Baron arenası"},
            ],
            "priorityOrder": [
                "Lava", "Honey", "Corruption / Crimson (50/50)", "Hallow",
                "Snow", "Jungle", "Glowing Mushroom", "Desert / Oasis", "Ocean", "Forest (Purity)",
            ],
            "hubTips": [
                "Tek bir 300+ blokluk temiz dikdörtgen su havuzunun etrafına Surface ve Cavern katmanlarında ayrı biyom cepleri kur.",
                "Corruption/Crimson (300 blok) ve Hallow (125 blok) birbirini iptal eder ve Snow/Jungle/Desert'ı ezer — bunları mesafeli veya Actuator ile açılıp kapanabilir blok kümeleri olarak yerleştir!",
                "Yanına 300+ blok Lav havuzu ve 200+ blok Bal havuzu eklersen 14 iksir balığının tamamını tek merkezden kasarsın.",
            ],
        },
        "fargoFishing": {
            "items": [
                {
                    "name": "Angler Enchantment",
                    "gate": "Pre-HM (Demon/Crimson Altar)",
                    "recipeSummary": "`Angler Armor` (Hat/Vest/Pants) + temel balıkçılık eşyaları (kesin 2.0 tarifi için `Recipe Browser` kontrol et).",
                    "effect": "Yüksek Fishing Power, neredeyse anlık ısırma ve `Lavaproof Tackle Bag` (lavda avlanma + kopmayan olta) etkisi; `Trawler Soul` ana bileşenidir.",
                    "feedsInto": "Trawler Soul",
                },
                {
                    "name": "Trawler Soul",
                    "gate": "Post-Moon Lord (`Luminite Omniforge`)",
                    "recipeSummary": "`Angler Enchantment` + `Golden Fishing Rod` + `Sitting Duck's Fishing Pole` + `Lavaproof Tackle Bag` + `Arctic Diving Gear` + `Pink Horseshoe Balloon`.",
                    "effect": "**+10 ekstra olta/mantar (lure)**, devasa Fishing Power, anlık ısırma, kalıcı **Sonar & Crate** iksir buff'ı, lav balıkçılığı ve su içi üst düzey mobilite!",
                    "feedsInto": "Soul of Dimensions → Soul of Eternity",
                },
            ],
            "mutantQol": [
                "30'lu Sonsuz Balıkçılık İksirleri: 30× `Fishing Potion`, `Sonar Potion` ve `Crate Potion`'ı Piggy Bank'te tut → sonsuz aktif buff!",
                "`Squirrel` NPC Kopyalama: Craftladığın veya düşürdüğün balıkçılık aksesuarlarını/Enchantment'larını para karşılığı kopyala — Angler görevlerini iki kez farmlama!",
                "`Deviantt` & `Abominationn` Çağırıcıları: `Bloody Tear` (Blood Moon) ile istediğin an `Chum Caster` ve `Dreadnautilus` (`Sanguine Staff`) farmla.",
                "`FargoConfig` Extra Lures & Instalakes: Config'den ekstra mantar (lure) ve Mutant Mod'un tek tık `Instalake` / Angler QoL kolaylıklarını kullan.",
                "`Fargo's Best of Both Worlds`: Tek dünyada hem Corruption (`Ebonkoi`) hem Crimson (`Hemopiranha`/`Crimson Tigerfish`) ve çift Shimmer imkânı verir.",
            ],
        },
    }


def export_engine() -> None:
    """The scoring engine as text: the site's item swap panel runs it in the browser."""
    path = os.path.join(ROOT, "site", "data", "engine.js")
    with open(os.path.join(ROOT, "data", "score_builds.py"), encoding="utf-8") as f:
        source = f.read()
    with open(path, "w", encoding="utf-8") as f:
        f.write("// Auto-generated by data/export_site_data.py — do not hand-edit.\n")
        f.write(f"window.ENGINE_SOURCE = {json.dumps(source, ensure_ascii=False)};\n")
    print(f"Exported {path}")


def export_all() -> None:
    sprites: Dict[str, Dict[str, str]] = {}

    def register(name: str, cat_hint: str) -> None:
        if name and name not in sprites:
            sprites[name] = make_sprite_entry(name, cat_hint)

    sb.warm_gear()
    bosses_out = []
    for boss in sb.BOSSES:
        meta = BOSS_META[boss.index]
        cands = {dk: {c.class_key: c for c in sb.build_five_class_candidates(boss, dk)} for dk in sb.DIFFICULTY_KEYS}

        register(boss.name, "boss")
        register(str(meta["summon"]), "summon")
        et_drop = dict(meta["eternityDrop"])  # type: ignore[arg-type]
        register(str(et_drop["name"]), "accessory")

        # Score all 5 class candidates across all 4 difficulties (classic, expert, eternity, masochist)!
        diff_maps: Dict[str, Dict[str, Dict[str, object]]] = {}
        winners: Dict[str, str] = {}
        ease_maps: Dict[str, Dict[str, Dict[str, object]]] = {}
        easiest: Dict[str, str | None] = {}
        close: Dict[str, List[str]] = {}  # classes within the hits-per-use uncertainty of #1
        for dk in sb.DIFFICULTY_KEYS:
            scored_list = []
            for c in cands[dk].values():
                scored_list.append(sb.score_build(c, boss, dk))
            scored_list.sort(key=lambda x: (-float(x["score"]), str(x["build"])))
            winners[dk] = str(scored_list[0]["build"])
            close[dk] = sb.close_options(list(cands[dk].values()), boss, dk)
            diff_maps[dk] = {str(entry["build"]): entry for entry in scored_list}
            ease_maps[dk], easiest[dk] = ease.table(boss, dk, scored_list)

        builds_out = []
        for ck in cands["eternity"]:
            by_diff, scores_obj, item_breakdown_obj, ease_obj = {}, {}, {}, {}
            for dk in sb.DIFFICULTY_KEYS:
                c = cands[dk][ck]
                e = diff_maps[dk][c.name]
                w_list, support_list, weapon_ammo, is_rotation, rotation_note = split_weapons(c)
                armor, accs, mount = sb.best_gear(c, boss.index, dk)
                armor_cls = sb.build_armor_cls(c) or str(sb.WEAPON_DB[w_list[0]]["cls"])
                rep = sb.mount_report(c, boss.index, dk)
                if rep:
                    rep["tie"] = abs(float(rep["delta"])) < sb.MOUNT_MARGIN  # type: ignore[arg-type]
                    rep["note"] = describe(str(rep["name"]))
                    register(str(rep["name"]), "mount")
                for item in [*w_list, *weapon_ammo.values(), *support_list]:
                    register(item, "weapon")
                pieces = armor.split(sb.PIECE_JOIN)  # one name for a full set
                for item in pieces:
                    register(item, "armor")
                for item in accs:
                    register(item, "accessory")

                scores_obj[dk] = {
                    "total": e["score"],
                    "parts": {k: round(float(v), 1) for k, v in e["parts"].items()},  # type: ignore[attr-defined]
                    "pWin": round(float(e["p_win"]), 3),  # type: ignore[arg-type]
                    "regime": e["regime"],
                    "isImmortal": e["is_immortal"],
                    "hardFail": e["hard_fail"],
                    "hardFailReason": e["hard_fail_reason"],
                    "effectiveDps": e["effective_dps"],
                    "effectiveDef": e["effective_def"],
                    "effectiveDr": round(float(e["effective_dr"]) * 100, 1),
                    "dmgTaken": e["dmg_taken"],
                    "dmgTakenMaxRoll": e["dmg_taken_max"],
                    "iframeSec": e["iframe_sec"],
                    "netSustainHps": e["net_sustain_hps"],
                    "incomingDps": e["incoming_dps"],
                    "ttkSec": e["ttk_sec"],
                    "ttdSec": e["ttd_sec"],
                    "timeLimitSec": e["time_limit_sec"],
                    "reforge": e["reforge"],
                    "reforgeDelta": e["reforge_delta"],
                    "hitsToDie": e["hits_to_die"],
                    "slotsUsed": e["slots_used"],
                    "note": e["note"],
                    "axes": e["axes"],
                    "panel": e["panel"],
                }
                bd = compute_item_breakdown(
                    boss, dk, replace(c, armor=armor), scores_obj[dk], w_list, support_list, pieces, list(accs), weapon_ammo, mount,
                )
                for entry in bd:
                    alt_cat = "weapon" if entry["slot"] in ("weapon", "support") else str(entry["slot"])
                    for alt in entry["alternatives"]:  # type: ignore[index]
                        register(str(alt["name"]), alt_cat)
                item_breakdown_obj[dk] = bd
                ease_obj[dk] = ease_maps[dk][c.name]
                eq = sb.aggregate_equipment_stats(armor, accs, support_list, boss, dk in ("eternity", "masochist"), armor_cls)
                by_diff[dk] = {
                    "name": c.name,
                    "weapons": w_list,
                    "weaponAmmo": weapon_ammo,
                    "isRotationBuild": is_rotation,
                    "rotationNote": rotation_note,
                    "supportWeapons": support_list,
                    "weaponsText": c.weapons,
                    "armor": armor,
                    "armorNote": f"{'Karışık zırh, set bonusu yok' if sb.is_mix(armor) else 'Tam set'}: {describe(armor, armor_cls)}.",
                    "mount": rep,
                    "accessories": list(accs),
                    "stats": {
                        "hp": int(e["panel"]["hp"]),  # type: ignore[index]
                        "defense": int(round(float(e["effective_def"]))),  # type: ignore[arg-type]
                        "dr": round(float(e["effective_dr"]) * 100, 1),  # type: ignore[arg-type]
                        "grazeMult": round(1.0 + eq["graze"], 2),
                        "hasRevive": eq["revive"] > 0,
                        "classesCovered": c.classes_covered,
                    },
                }
            builds_out.append({
                "classKey": ck,
                "classLabel": CLASS_LABEL_FROM_KEY[ck],
                "archetype": cands["eternity"][ck].archetype,
                "buffs": meta["buffs"],
                "byDiff": by_diff,  # weapons and gear of each difficulty; app.js copies the chosen one onto the build
                "reforge": {dk: str(scores_obj[dk]["reforge"]) for dk in sb.DIFFICULTY_KEYS},
                "scores": scores_obj,
                "itemBreakdown": item_breakdown_obj,
                "winnerFor": [dk for dk in sb.DIFFICULTY_KEYS if winners[dk] == by_diff[dk]["name"]],
                "ease": ease_obj,
            })

        builds_out.sort(key=lambda b: (-b["scores"]["eternity"]["total"], b["byDiff"]["eternity"]["name"]))

        cl_win, ex_win, et_win, ma_win = winners["classic"], winners["expert"], winners["eternity"], winners["masochist"]
        diff_notes = {
            "classic": (
                f"Classic (Eternity KAPALI, k_diff=0.50x, 5 Slot): en yüksek puan **{cl_win}** "
                f"({diff_maps['classic'][cl_win]['score']:.1f}/100, Reforge: {diff_maps['classic'][cl_win]['reforge']}). "
                "Eternity drop'ları kapalıdır; vanilla/Enchantment eşyaları kullanılır."
            ),
            "expert": (
                f"Expert (Eternity KAPALI, k_diff=0.75x, 5/6 Slot): en yüksek puan **{ex_win}** "
                f"({diff_maps['expert'][ex_win]['score']:.1f}/100, Reforge: {diff_maps['expert'][ex_win]['reforge']}). "
                "Post-WoF Demon Heart ile 6 slot aktiftir; Eternity drop'ları kapalıdır."
            ),
            "eternity": (
                f"Eternity Mode (Expert + Mutant's Gift, k_diff=0.75x, 5/6/7 Slot): en yüksek puan **{et_win}** "
                f"({diff_maps['eternity'][et_win]['score']:.1f}/100, DPS: {diff_maps['eternity'][et_win]['effective_dps']:.0f}, "
                f"HTD: {diff_maps['eternity'][et_win]['hits_to_die']:.1f} vuruş, Reforge: {diff_maps['eternity'][et_win]['reforge']})."
            ),
            "masochist": (
                f"Masochist Mode (Master + Mutant's Gift, k_diff=1.00x, 6/7/8 Slot): en yüksek puan **{ma_win}** "
                f"({diff_maps['masochist'][ma_win]['score']:.1f}/100, DPS: {diff_maps['masochist'][ma_win]['effective_dps']:.0f}, "
                f"HTD: {diff_maps['masochist'][ma_win]['hits_to_die']:.1f} vuruş, Reforge: {diff_maps['masochist'][ma_win]['reforge']})."
            ),
        }

        for dk, keys in close.items():
            if keys:
                diff_notes[dk] += " ≈ Yakın seçenekler: " + ", ".join(CLASS_LABEL_FROM_KEY[k] for k in keys) + "; fark, silah başına isabet tahmininin hata payı içinde."

        bosses_out.append({
            "id": meta["id"],
            "order": boss.index,
            "name": boss.name,
            "stage": boss.stage,
            "tier": boss.tier_label,
            "biome": meta["biome"],
            "summon": meta["summon"],
            "hpByDiff": dict(zip(sb.DIFFICULTY_KEYS, boss.hp_by_diff)),
            "rawDamageByDiff": dict(zip(sb.DIFFICULTY_KEYS, boss.dmg_by_diff)),
            "bossDefense": boss.boss_def,
            "bossDr": boss.dr_by_mode[1],
            "flags": list(boss.flags),
            "strengths": meta["strengths"],
            "weaknesses": meta["weaknesses"],
            "weights": boss.weights,
            "eternityDrop": et_drop,
            "farmTip": BOSS_FARM_TIPS[boss.index],
            "difficultyNotes": diff_notes,
            "closeOptions": close,
            "tactics": [t.replace("[G]", "").replace("[K]", "").strip() for t in ease.BOSS_PLAY[boss.index][2]],
            "easiest": easiest,
            **({"tank": tanks} if (tanks := {dk: t for dk in sb.DIFFICULTY_KEYS if (t := ease.tank(boss, dk))}) else {}),
            **({"endgame": ends} if (ends := {dk: e for dk in sb.DIFFICULTY_KEYS if (e := ease.endgame(boss, dk))}) else {}),
            "after": {dk: ease.after(boss.index, dk) for dk in sb.DIFFICULTY_KEYS},
            "builds": builds_out,
        })

    mechanics = build_mechanics_section()
    farming_arcs = build_farming_arcs()
    anti_grind_shortcuts = build_anti_grind_shortcuts()
    fishing_guide = build_fishing_guide()

    # Register all items referenced in fishingGuide
    for row in fishing_guide["arcWorthTable"]:  # type: ignore[index]
        for t in row["targets"]:
            register(str(t), "accessory")
    for fp in fishing_guide["mechanics"]["fpStacking"]:  # type: ignore[index]
        register(str(fp["name"]), "accessory")
    for src in fishing_guide["mechanics"]["lavaFishing"]["sources"]:  # type: ignore[index]
        register(str(src), "accessory")
    for cyc in fishing_guide["mechanics"]["shimmerCycles"]:  # type: ignore[index]
        for it in cyc["cycle"]:
            register(str(it), "accessory")
    for pf in fishing_guide["potionFish"]:  # type: ignore[index]
        register(str(pf["fish"]), "accessory")
        register(str(pf["potion"]), "accessory")
    for cr in fishing_guide["cratesAndCatches"]:  # type: ignore[index]
        register(str(cr["name"]), "accessory")
        for dr in cr["drops"]:
            register(str(dr), "accessory")
    for fi in fishing_guide["fargoFishing"]["items"]:  # type: ignore[index]
        register(str(fi["name"]), "soul" if "Soul" in str(fi["name"]) else "enchantment")
    for extra_fish in ("Golden Fishing Rod", "Sitting Duck's Fishing Pole", "Arctic Diving Gear", "Pink Horseshoe Balloon", "Sonar Potion", "Crate Potion", "Master Bait"):
        register(extra_fish, "accessory")

    # Register all items referenced in farmingArcs & antiGrindShortcuts
    for arc in farming_arcs:
        for step in arc["checklist"]:  # type: ignore[index]
            for it in step["items"]:
                register(str(it), "accessory")
    for sc in anti_grind_shortcuts:
        for it in sc["items"]:  # type: ignore[index]
            register(str(it), "accessory")
    tree = mechanics["soulOfEternityTree"]
    register(tree["root"]["name"], "soul")  # type: ignore[index]
    for pillar in tree["pillars"]:  # type: ignore[index]
        register(pillar["name"], "soul")
        for child in pillar["children"]:
            register(child, "soul")

    for extra, cat in [
        ("Wizard Enchantment", "enchantment"),
        ("Silver Enchantment", "enchantment"),
        ("Hallowed Enchantment", "enchantment"),
        ("Titanium Enchantment", "enchantment"),
        ("Crystal Ball", "accessory"),
    ]:
        register(extra, cat)

    guide_data = {
        "meta": {
            "title": "Fargo's Souls Mod 2.0 (Returnal) — İnteraktif Build & Puanlama Rehberi",
            "version": "2.0 (Returnal)",
            "engineVersion": "v7.0",
            "totalBosses": len(bosses_out),
            "totalEvaluations": len(bosses_out) * 5 * 4,
            "classes": [
                {"key": "all", "label": "Tümü (En OP)"},
                {"key": "melee", "label": "Melee"},
                {"key": "ranged", "label": "Ranged"},
                {"key": "magic", "label": "Magic"},
                {"key": "summoner", "label": "Summoner"},
                {"key": "mixed", "label": "Mixed"},
            ],
            "difficulties": {
                "classic": {"label": "Classic", "defMult": 0.50, "slotsPreHM": 5, "slotsHM": 5, "slotsPostCultist": 5, "eternityDrops": False},
                "expert": {"label": "Expert", "defMult": 0.75, "slotsPreHM": 5, "slotsHM": 6, "slotsPostCultist": 6, "eternityDrops": False},
                "eternity": {"label": "Eternity Mode", "defMult": 0.75, "slotsPreHM": 5, "slotsHM": 6, "slotsPostCultist": 7, "eternityDrops": True},
                "masochist": {"label": "Masochist Mode", "defMult": 1.00, "slotsPreHM": 6, "slotsHM": 7, "slotsPostCultist": 8, "eternityDrops": True},
            },
            "axisLabels": {
                "burst": "Burst DPS",
                "pierce": "Piercing / AoE",
                "homing": "Homing / Uptime",
                "mobility": "Mobility / Dash",
                "def_dr": "Defense / DR (EHP)",
                "sustain": "Sustain / Revive",
                "debuff": "Debuff Immunity",
            },
        },
        "weaponAmmo": sb.WEAPON_AMMO,
        "bosses": bosses_out,
        "mechanics": mechanics,
        "farmingArcs": farming_arcs,
        "antiGrindShortcuts": anti_grind_shortcuts,
        "fishingGuide": fishing_guide,
    }

    site_data_dir = os.path.join(ROOT, "site", "data")
    os.makedirs(site_data_dir, exist_ok=True)

    guide_js_path = os.path.join(site_data_dir, "guide-data.js")
    sprites_js_path = os.path.join(site_data_dir, "sprites.js")

    with open(guide_js_path, "w", encoding="utf-8") as f:
        f.write("// Auto-generated by data/export_site_data.py — do not hand-edit.\n")
        f.write("window.GUIDE_DATA = ")
        f.write(json.dumps(guide_data, ensure_ascii=False, separators=(",", ":")))
        f.write(";\n")

    with open(sprites_js_path, "w", encoding="utf-8") as f:
        f.write("// Auto-generated by data/export_site_data.py — do not hand-edit.\n")
        f.write("window.SPRITES = ")
        f.write(json.dumps(dict(sorted(sprites.items())), ensure_ascii=False, separators=(",", ":")))
        f.write(";\n")

    print(f"Exported {guide_js_path} ({len(bosses_out)} bosses)")
    print(f"Exported {sprites_js_path} ({len(sprites)} sprite entries)")


if __name__ == "__main__":
    export_engine()
    if "--engine-only" not in sys.argv:  # seconds instead of minutes, when no value or rule changed
        export_all()
