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
from typing import Dict, List, Tuple
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "data"))

import score_builds as sb


# ---------------------------------------------------------------------------
# 1. Enriched Boss Metadata (from verified data/boss-matrix.md)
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
            "effect": "Envanterde pasif çalışır; sabit durulduğunda Spelunker/Hunter görüşü + erken oyun QoL sağlar.",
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
            "Uzun düz platformda tek yönlü kite yapmak zıplama ve slime yağmurunu boşa çıkarır.",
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
            "effect": "`Berserked` bağışıklığı; hızlı koşarken takipçi tırpanlar atar + 7.5 sn aktif `Berserk` modu (`Supreme Deathbringer Fairy` bileşeni).",
        },
        "buffs": ["Swiftness Potion", "Ironskin Potion", "Regeneration Potion", "Archery Potion", "Çift katlı uzun arena"],
    },
    4: {
        "id": "cursed-coffin",
        "biome": "Pyramid / Underground Desert",
        "summon": "Urn of Souls",
        "strengths": [
            "Kapalı piramit arenası: kaçarsan kum duvarı örer veya seni zorla odaya geri çeker.",
            "Dar alanda düzensiz hareket, kum büyüsü mermileri ve temas hasarı.",
        ],
        "weaknesses": [
            "Piramit içini önceden platformlarla düzenleyip `Shield of Cthulhu` dash i-frame'i kullan.",
            "Dar odada homing/hibrit silahlar (`Snapthorn` + `Boomstick`) yüksek uptime sağlar.",
        ],
        "eternityDrop": {
            "name": "Accursed Ankh",
            "effect": "Envanterde tutulurken can yenilemeyi artırır ve debuff sürelerini kısaltır (-10 Defense bedeliyle).",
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
            "name": "Darkened Heart",
            "effect": "`Rotting` bağışıklığı, +%10 hareket hızı, keskin dönüş ve `Cursed Inferno` uygulayan takipçi `Mini Eater` (`Pure Heart` bileşeni).",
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
            "effect": "`Bloodthirsty` bağışıklığı, +%10 Max HP ve mermileri engelleyip `Ichor` uygulayan 5 koruyucu `Creeper` (`Pure Heart` bileşeni).",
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
            "effect": "`Infested` bağışıklığı, +10 Armor Pen, saldırılarda `Poisoned`, hasarda `Honey` buff + imlece her yöne dash (`Supreme Deathbringer Fairy` bileşeni).",
        },
        "buffs": ["Bezoar / Honey Pool", "Ironskin Potion", "Endurance Potion", "Swiftness Potion", "3–4 katlı yeraltı Jungle arenası"],
    },
    8: {
        "id": "skeletron",
        "biome": "Dungeon Girişi (Gece)",
        "summon": "Clothier Voodoo Doll",
        "strengths": [
            "Kompleks dönen kafa saldırıları, yoğun kemik desenleri, bağımsız eller ve `Lethargic` debuff'ı.",
            "Eller kırılmadan kafanın savunması çok yüksektir; gündüz tek atar.",
        ],
        "weaknesses": [
            "Önce iki eli piercing/homing (`Bee's Knees` + `Bee Enchantment` + `Beenades`) ile hızla indir.",
            "Ardından kafanın etrafında geniş daireler çizip `Shield of Cthulhu` dash i-frame'i sakla.",
        ],
        "eternityDrop": {
            "name": "Necromantic Brew",
            "effect": "`Lethargic` bağışıklığı, 2 koruyucu `Skeletron Hand` minyonu + roll-dash (%30 dash hızı, dash'te %15 DR) (`Supreme Deathbringer Fairy` bileşeni).",
        },
        "buffs": ["Swiftness Potion", "Ironskin Potion", "Endurance Potion", "Archery Potion", "Geniş 3 katlı Dungeon girişi arenası"],
    },
    9: {
        "id": "deerclops",
        "biome": "Snow Biyomu",
        "summon": "Deer Thing",
        "strengths": [
            "Eternity'de **platform kullanımı ağır cezalandırılır**; katı zemin (solid ground) gerekir!",
            "Karanlıkta `Shadow Hand` saldırıları, buz dalgaları ve alan kontrolü.",
        ],
        "weaknesses": [
            "İyi aydınlatılmış düz **katı kar/toprak zemin** üzerinde tek hedef yüksek burst (`Star Cannon`, `Hellwing Bow`).",
            "`Necromantic Brew` roll-dash ile buz dalgalarının üzerinden temiz atlama.",
        ],
        "eternityDrop": {
            "name": "Deer Sinew",
            "effect": "**Kalıcı Tüketilebilir (Consumable):** Aksesuar slotu harcamadan karaktere yerleşik dash kazandırır!",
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
            "Desen ezberi + `Necromantic Brew` roll-dash ile mermi koridorlarından süzül.",
        ],
        "eternityDrop": {
            "name": "Sparkling Adoration",
            "effect": "`Lovestruck` bağışıklığı, sahte kalpleri engeller, can çalan kalpler üretir ve **Graze (`1.25x` hasar çarpanı)** mekaniğini açar! (+ `Deviating Energy`)",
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
            "Uzun `Instabridge` + `Zephyr Boots` + delici burst (`Hellwing Bow`, `Star Cannon`, `Night's Edge`).",
            "`Nekomi Armor` + `Sparkling Adoration` Graze çarpanı savaşı enrage olmadan bitirir.",
        ],
        "eternityDrop": {
            "name": "Pungent Eyeball",
            "effect": "`Blackout`/`Obstructed` bağışıklığı, 5x nadir düşman spawn + imleç altındaki düşmanın aldığı hasarı artıran aura (`Lump of Flesh` bileşeni).",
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
            "Hardmode `Crystal Ball` ile açılan **`Wizard Enchantment`** (alt slottaki Enchantment'ı Post-ML Force seviyesine çıkarır!).",
            "Erken HM kanatları + `Dart Rifle` (`Ichor`/`Crystal`) veya `Sanguine Staff` + `Nekomi` Graze.",
        ],
        "eternityDrop": {
            "name": "Gelic Wings",
            "effect": "Erken HM kanat + yerleşik çift zıplama, inişte kristal dikenleri ve `Illuminated` bağışıklığı (`Pure Heart` bileşeni).",
        },
        "buffs": ["Ironskin Potion", "Endurance Potion", "Lifeforce Potion", "Swiftness Potion", "Uzun çok katlı Hallow arenası"],
    },
    13: {
        "id": "banished-baron",
        "biome": "Ocean",
        "summon": "Mech Lure",
        "strengths": [
            "**`Oceanic Maul`:** Temas ve patlamalar oyuncunun savunmasını ve maksimum canını ağır biçimde düşürür!",
            "Hızlanan nükleer torpido, şarapnel mayınları ve Faz 2 **girdap (whirlpool) duvarı** daraltması.",
        ],
        "weaknesses": [
            "Defans kırıldığı için tanklamak yerine **maksimum mobilite + homing/uptime** (`Sanguine Staff` + `Dart Rifle` + `Golden Shower`) seç.",
            "Torpidoları kenara çekip patlat; Faz 2'de girdap duvarlarına çarpmadan dairesel uç.",
        ],
        "eternityDrop": {
            "name": "Rusted Oxygen Tank",
            "effect": "Havada yüzüyormuş gibi pürüzsüz akıcı hareket kontrolü ve sıvı içi yüksek hareket hızı sağlar.",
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
            "Maksimum Piercing/AoE zafiyeti: `Wizard`+`Adamantite` ile `Daedalus Stormbow` (`Holy`/`Jester's`) + `Dart Rifle` + `Nimbus Rod`.",
            "Sürekli yatay/dikey uçuş ile lazer ızgaralarından çık.",
        ],
        "eternityDrop": {
            "name": "Remote Control",
            "effect": "`Lightning Rod` bağışıklığı, destek `Probe` minyonları + elektrik darbesinde hasarı yarılayan Supercharge (`Dubious Circuitry` bileşeni).",
        },
        "buffs": ["Archery Potion", "Ironskin Potion", "Endurance Potion", "Lifeforce Potion", "Yüksek gökyüzü platformları"],
    },
    15: {
        "id": "skeletron-prime",
        "biome": "Yüzey (Gece)",
        "summon": "Mechanical Skull",
        "strengths": [
            "**Eternity/Masochist'te standart pasif Dodge KAPALIDIR!** (`Hallowed Armor` dodge çalışmaz!)",
            "4 kol eşzamanlı saldırı, yoğun kafatası halkaları, `Defenseless` ve `Nano Injection` debuff'ları.",
        ],
        "weaknesses": [
            "Post-Destroyer açılan `Super Star Shooter` / `Megashark` + `Sharpshooter's Essence` + `Wizard`+`Adamantite` ile kolları ve kafayı del.",
            "`Golden Shower` (`Ichor` -15 Def) ile zırhı kırıp dairesel kiting yap.",
        ],
        "eternityDrop": {
            "name": "Reinforced Plating",
            "effect": "+15 Defense, %5 DR, `Defenseless` ve `Nano Injection` bağışıklığı (`Dubious Circuitry` bileşeni).",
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
            "**Focus Fire:** Önce tek gözü (genellikle `Spazmatism`) indir; ikisini aynı anda Faz 2'ye sokma.",
            "`Hallowed Armor` (`Holy Protection` dodge) + `Wizard`+`Tin Enchantment` + `Reinforced Plating` ile yüksek crit & hayatta kalma.",
        ],
        "eternityDrop": {
            "name": "Fused Lens",
            "effect": "`Cursed Inferno` ve `Ichor` bağışıklığı; aktif tuşla kendine +%15 saldırı hızı veya +%15 kritik şansı açar (`Dubious Circuitry` bileşeni).",
        },
        "buffs": ["Ironskin Potion", "Endurance Potion", "Lifeforce Potion", "Rage/Wrath Potion", "Uzun çift katlı gökyüzü yolu"],
    },
    17: {
        "id": "lifelight",
        "biome": "Hallow (Gündüz)",
        "summon": "Fragile Pixie Lamp",
        "strengths": [
            "Yoğun ışık rünleri, bullet-hell mermi desenleri ve hasar halkaları halinde patlayan takipçi bombalar.",
            "Keskin faz geçişleri ve yüksek hareket hızı.",
        ],
        "weaknesses": [
            "Post-3-Mech açılan `Dubious Circuitry` + `Pure Heart` + `Chlorophyte Bullets` homing uptime.",
            "`Hallowed Armor` + `Wizard`+`Tin` + `Sparkling Adoration` ile rün koridorlarından süzül.",
        ],
        "eternityDrop": {
            "name": "Life Energizer",
            "effect": "Ev gerektirmeden her yerde spawn noktası belirleyen QoL mobilya + güçlü Hallow temalı silahlar/materyaller.",
        },
        "buffs": ["Ironskin Potion", "Endurance Potion", "Lifeforce Potion", "Swiftness Potion", "Açık Hallow gökyüzü arenası"],
    },
    18: {
        "id": "plantera",
        "biome": "Underground Jungle",
        "summon": "Plantera's Bulb",
        "strengths": [
            "**Zehir → `Neurotoxin` (100 DPS!):** Biriken `Ivy Venom` ≥ 20 sn olunca ölümcül `Neurotoxin` tetiklenir.",
            "Yenilenmiş dokunaç hareketi, zıplayan diken topları ve dar yeraltı alanı.",
        ],
        "weaknesses": [
            "`City Buster` ile dev kare Jungle arenası + altta diken topu çukuru aç; dairesel kiting (OSOGOF) yap.",
            "`Bionomic Cluster` + `Dubious Circuitry` + `Megashark` (`Chlorophyte Bullets`) + `Golden Shower`.",
        ],
        "eternityDrop": {
            "name": "Magical Bulb",
            "effect": "Venom/Swarming bağışıklığı, ışığa göre can yenileme, mini-Plantera minyonu ve aktif `Magical Cleanse` (`Galactic Globe` bileşeni).",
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
            "Tuzakları önceden sök, üst kısma kesintisiz platform çek.",
            "Post-Plantera 1.4.4 **`Terra Blade`** piercing dalgalarıyla yumruk + kafa + gövdeyi aynı anda erit; `Wizard`+`Spectre Enchantment` revive güvencesi verir.",
        ],
        "eternityDrop": {
            "name": "Lihzahrd Treasure Box",
            "effect": "Yanma debuff'larına bağışıklık + çift aşağı (fast-fall) ile yere çarpınca kaya ve ateş gayzeri patlatma (`Galactic Globe` bileşeni).",
        },
        "buffs": ["Ironskin Potion", "Endurance Potion", "Lifeforce Potion", "Flask of Ichor", "Temizlenmiş tapınak üst platformu"],
    },
    20: {
        "id": "betsy",
        "biome": "Yüzey (Old One's Army Tier 3)",
        "summon": "Eternia Crystal",
        "strengths": [
            "Çok hızlı uçuş/dash, süpüren alev duvarları, şok dalgaları ve `Betsy's Curse` (-40 Def).",
            "Aynı anda `Eternia Crystal`'ı korumak gerekir.",
        ],
        "weaknesses": [
            "Post-Golem `Beetle Armor` + `Wizard`+`Beetle Enchantment` (Seviye 3 DR + +%50 kanat uçuşu!) + `Terra Blade` / `Influx Waver`.",
            "Yüksek dikey uçuşla alev duvarlarının üstünden/altından geç ve Betsy'yi kristalden uzak tut.",
        ],
        "eternityDrop": {
            "name": "Betsy's Heart",
            "effect": "**Her yöne i-frame Fireball Dash** + düşmana `Betsy's Curse` (-40 Def) uygular; geç HM ve Post-ML kaçış metasının temel taşıdır!",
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
            "Post-Betsy **`Betsy's Heart`** i-frame dash'i + **`Betsy's Wrath` (-40 Def)** ile Duke'un 50 defansını parçala!",
            "Homing silahlar (`Snowman Cannon`, `Chain Gun` + `Chlorophyte`) görünmez Faz 3'te bile %100 isabet tutar.",
        ],
        "eternityDrop": {
            "name": "Mutant Antibodies",
            "effect": "`Wet`/`Feral Bite` bağışıklığı, **+%20 tüm hasar** ve kalıcı güçlendirilmiş Fishron Mount (`Heart of the Master` bileşeni).",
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
            "effect": "Oyuncu hitbox'ını küçültür, `Smite` bağışıklığı verir ve ince bullet-hell kontrolü için Precision Mode açar (`Heart of the Master` bileşeni).",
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
            "Post-EoL **`Heart of the Master`** + `Soaring Insignia` + `Terraprisma` / `Tsunami` + `Betsy's Wrath` ile ritüel sayısını minimumda tut.",
            "Ritüelde homing'in sahte klona gitmemesine dikkat edip gerçek kültisti gözle seç!",
        ],
        "eternityDrop": {
            "name": "Celestial Rune",
            "effect": "`Marked for Death` bağışıklığı, ekstra sınıf bazlı mermiler + `Mutant's Pact` (**kalıcı +1 Fargo's aksesuar slotu** consumable!).",
        },
        "buffs": ["Ironskin Potion", "Endurance Potion", "Lifeforce Potion", "Rage/Wrath Potion", "Açık Dungeon üstü arenası"],
    },
    24: {
        "id": "moon-lord",
        "biome": "Yüzey / Gökyüzü",
        "summon": "Celestial Sigil",
        "strengths": [
            "**`Nullification Curse` (Sınıf Kilidi!):** Aynı anda yalnızca tek bir sınıftan (Melee/Ranged/Magic/Summon) tam hasar alır + pasif dodge'ları kısıtlar.",
            "`Curse of the Moon`, `Phantasmal Deathray` ve 3 `True Eye of Cthulhu` çapraz ateşi.",
        ],
        "weaknesses": [
            "**Gerçek 4-Sınıf Multiclass Rotasyonu:** `Gaia Armor` + 4 Pillar silahı (`Daybreak`, `Vortex Beater`, `Nebula Blaze`, `Terraprisma`/`Stardust Dragon`) + `Betsy's Wrath`.",
            "`Mutant's Pact` (+1 slot) + `Galactic Globe` + `Heart of the Master` + `Soaring Insignia` ile Deathray etrafında dön.",
        ],
        "eternityDrop": {
            "name": "Chalice of the Moon",
            "effect": "+10 Def, `Nullification Curse`/`Curse of the Moon` bağışıklığı, +%100 uçuş, yerçekimi kontrolü, True Eyes ve neredeyse tüm vanilla iksir/istasyon buff'ları!",
        },
        "buffs": ["30'lu Piggy Bank Tüm İksirler", "Betsy's Wrath (-40 Def)", "Soaring Insignia", "Uzun gökyüzü asfalt/platform yolu"],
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
            "effect": "Post-ML `Crucible of the Cosmos` üzerinde `Force of Timber` (tüm odun + kaktüs Enchantment'ları Force seviyesinde) kilidini açar.",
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
            "name": "Terra Force",
            "effect": "`Crucible of the Cosmos` üzerinde `Terra Force` (`Tin` Force-crit, `Silver` Parry, `Tungsten`, `Copper`, `Lead`, `Obsidian`) kilidini açar.",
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
            "`Terra Force` (`Tin` %90+ crit) ile yüksek burst; yumruk yere vurunca dikey süzül.",
        ],
        "eternityDrop": {
            "name": "Force of Earth",
            "effect": "`Force of Earth` (`Titanium` DR bariyeri, `Palladium` heal, `Mythril`/`Adamantite` dev saldırı hızı) kilidini açar.",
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
            "Ekstrem 6-başlı Piercing/AoE zafiyeti: `Zenith` + `Force of Earth` + `Terra Force` başları saniyeler içinde eritir.",
            "`City Buster` ile yeraltı buz arenası aç ve aura sınırının içinde kal.",
        ],
        "eternityDrop": {
            "name": "Force of Nature",
            "effect": "`Force of Nature` (`Molten` 1.2x+ aura, `Crimson` heal, `Chlorophyte`, `Shroomite`, `Frost`) kilidini açar.",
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
            "Düşük HP havuzuna karşı saf doğrudan **Burst DPS** (`Zenith` + `Force of Nature` + `Terra Force`).",
            "Ateş çemberi sınırına yakın kontrollü uçuş ve deathray için dash saklama.",
        ],
        "eternityDrop": {
            "name": "Force of Life",
            "effect": "`Force of Life` (`Beetle` Seviye 3 DR + +%50 uçuş, `Turtle` %90 DR kabuk, `Pumpkin`, `Bee`, `Spider`) kilidini açar.",
        },
        "buffs": ["Chalice of the Moon", "Betsy's Wrath", "Açık Hallow gündüz arenası"],
    },
    30: {
        "id": "champion-of-shadow",
        "biome": "Corruption / Crimson (Gece)",
        "summon": "Sigil of Champions",
        "strengths": [
            "**Kalkan Küreleri:** Etrafındaki tüm gölge küreleri temizlenene kadar boss hasar almaz!",
            "Hasar almayan gölge klon dash zincirleri ve ekran boyu tırpan bullet-hell.",
        ],
        "weaknesses": [
            "Geniş AoE/Piercing (`Zenith` + `Slime Rain`) küreleri saniyeler içinde siler.",
            "`Force of Life` yüksek DR + `Force of Earth` saldırı hızı; klon dash sırasını geniş kavisle atlat.",
        ],
        "eternityDrop": {
            "name": "Force of Death",
            "effect": "`Force of Death` (eski `Shadow Force`: `Spooky` tırpanları, `Necro` guardian, `Ninja` crit, gölge dash, `Marked for Death`) kilidini açar.",
        },
        "buffs": ["Chalice of the Moon", "Betsy's Wrath", "Açık Corruption/Crimson gece arenası"],
    },
    31: {
        "id": "champion-of-spirit",
        "biome": "Underground Desert (Doğal Duvar Önü)",
        "summon": "Sigil of Champions",
        "strengths": [
            "**Hallowed Kalkan Yansıtması:** Kalkan aurası açıkken oyuncu mermilerini sana geri yansıtır (kontrolsüz homing ölümcüldür!).",
            "Oyuncuyu yakalayıp kendini iyileştiren Grab saldırısı ve yeraltı çöl ruh alevleri.",
        ],
        "weaknesses": [
            "**Yansımayan** `Zenith` + `Terraprisma` minyonları + `Force of Death` kullan; yansıtma fazında mermi silahlarını kes.",
            "`City Buster` ile arka plan duvarını koruyarak geniş arena aç.",
        ],
        "eternityDrop": {
            "name": "Force of Spirit",
            "effect": "`Force of Spirit` (`Spectre` + `Fossil` dirilme/revive, `Forbidden` 1.4x hortum, `Hallowed` şok dalgası) kilidini açar.",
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
            "effect": "`Force of Will` (`Gladiator` sancak + mızrak, `Valhalla Knight`, `Gold` dokunulmazlık, `Red Riding`) kilidini açar.",
        },
        "buffs": ["Chalice of the Moon", "Betsy's Wrath", "Minimal Effects Preset", "Geniş Okyanus gökyüzü arenası"],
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
            "name": "Eridanium",
            "effect": "**`Eridanus Armor`** (10 sn'de bir 4 sınıf kutsaması) ve **`Force of Cosmos`** craft malzemesi!",
        },
        "buffs": ["Chalice of the Moon", "Betsy's Wrath", "Minimal Effects Preset", "Temiz Uzay arenası"],
    },
    34: {
        "id": "abominationn",
        "biome": "Yüzey (Geniş Açık Alan)",
        "summon": "Abominationn's Curse",
        "strengths": [
            "**`Abominable Presence`:** -15 Defense, -15% DR, **Dodge KAPALI, Lifesteal KAPALI!**",
            "Kaçılamayan dar arena çemberi, ekran boyu tırpan duvarları ve `Abominable Fang` debuff'ı.",
        ],
        "weaknesses": [
            "Post-Eridanus **`Eridanus Armor`** (4-sınıf rotasyonu) + **`Force of Cosmos`** + **`Force of Spirit`** (revive) + **`Sparkling Adoration`** (`1.25x` Graze).",
            "`Precision Seal` (küçük hitbox) ile tırpan duvarlarında ritmik mikro-dodge.",
        ],
        "eternityDrop": {
            "name": "Abominable Wand",
            "effect": "`Abominable Fang` bağışıklığı, Graze tavanını **`1.30x`** yapar ve **Cheat-Death Revive** (1 HP'de hayatta kalma; tam canda yenilenir) kazandırır! (+ `Abominable Energy` → Mega Soul'lar & `Styx Armor`)",
        },
        "buffs": ["Chalice of the Moon", "Betsy's Wrath", "Translucent Projectiles AÇIK", "Engelsiz dev yüzey arenası"],
    },
    35: {
        "id": "mutant",
        "biome": "Yüzey (Dev Engelsiz Arena)",
        "summon": "Abominationn's Curse",
        "strengths": [
            "**`Mutant Presence` (Eternity Faz 2 · Masochist TÜM SAVAŞ!):** Defense **×0.5**, DR **×0.5**, **Dodge KAPALI**, **Lifesteal KAPALI**, çoğu **Soul Toggle KAPALI!**",
            "`Mutant Fang` (Max HP eritme + iksir CD uzatma), süper-hızlı boss-rush bullet-hell ve `Phantasmal Deathray` dizileri.",
        ],
        "weaknesses": [
            "**Defans/Dodge Tuzağından Kaçın:** Saf Tank build'ler `Mutant Presence` altında çöker! Tek geçerli meta: **`Styx Armor` + `Graze` (`1.30x`) + `Abominable Wand` Cheat-Death + 4 Mega Soul (`Universe`/`Dimensions`/`Terraria`/`Master`)**.",
            "Deterministik saldırı sırasını ezberle; `Styx Gazer` + `Gemini Glaives` + `Betsy's Wrath` ile fazları hızla erit.",
        ],
        "eternityDrop": {
            "name": "Mutant Eye",
            "effect": "`Mutant Fang` bağışıklığı, Graze +%25 tavan, ekran temizleyen **Smart Bomb** + `Eternal Energy` (**`Soul of Eternity`** & `The Penetrator` kilidi!).",
        },
        "buffs": ["Chalice of the Moon", "Betsy's Wrath", "Minimal Effects + Translucent Projectiles", "Tamamen temiz dev yüzey arenası"],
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
    "synergy": "Synergy",
}

# Curated progression-gated alternatives:
# Each entry: (alt_name, min_boss_order, delta_points, turkish_note)
# min_boss_order guarantees NEVER suggesting an item gated behind the current or a later boss!
SPECIFIC_ALTS: Dict[str, List[Tuple[str, int, float, str]]] = {
    # --- Weapons ---
    "Platinum/Gold Bow": [
        ("Tendon/Demon Bow", 1, -1.4, "Evil maden varsa daha yüksek taban hasar; Jester okla uyumlu"),
        ("Minishark", 1, -2.1, "Delici değil ama yüksek atış hızıyla kesintisiz baskı"),
    ],
    "Boomstick": [
        ("Minishark", 1, -1.6, "Tek hedefe sürekli atış; yakın mesafe gerektirmez"),
        ("Musket", 1, -2.4, "Yüksek tek vuruş hasarı ama daha yavaş atış hızı"),
    ],
    "Snapthorn": [
        ("Spinal Tap", 9, +0.4, "Skeletron sonrası daha yüksek hasar ve menzil"),
        ("Blade of Grass", 1, -2.0, "Whip yerine zehirli yakın dövüş alanı"),
    ],
    "Flinx Staff": [
        ("Vampire Frog Staff", 1, -0.8, "Blood Moon varsa daha yüksek yer DPS'i"),
        ("Imp Staff", 7, +0.3, "Post-Evil sonrası uçan bosslara daha iyi menzil"),
    ],
    "Demon Scythe": [
        ("Water Bolt", 9, -1.2, "Duvarlardan seken güvenli alan kontrolü"),
        ("Vilethorn", 1, -2.8, "Duvar delen ama daha kısa menzilli alternatif"),
    ],
    "Star Cannon": [
        ("Minishark", 1, -3.2, "Yıldız farmı gerektirmez ama çok daha düşük burst"),
        ("Phoenix Blaster", 9, -2.2, "Meteor Shot ile ucuz ve hızlı cephane takası"),
    ],
    "The Bee's Knees": [
        ("Hellwing Bow", 9, -0.9, "Delici alan hasarı daha iyi ama homing arı yok"),
        ("Quad-Barrel Shotgun", 8, -2.4, "Yakın mesafe yüksek burst ama düşük güvenlik"),
    ],
    "Hellwing Bow": [
        ("Molten Fury", 7, -1.8, "Daha isabetli ok ama sınırsız delme özelliği yok"),
        ("Phoenix Blaster", 9, -2.1, "Hızlı tek hedef ama The Hungry temizliği zayıf"),
    ],
    "Night's Edge": [
        ("Volcano", 7, -2.2, "Geniş patlama alanı ama daha düşük DPS ve hız"),
        ("Sunfury", 9, -1.9, "Menzilli flail takası; güvenli mesafe"),
    ],
    "Dart Rifle/Pistol": [
        ("Onyx Blaster", 12, -1.4, "Güçlü tek hedef burst ama Ichor/Crystal yayılımı yok"),
        ("Daedalus Stormbow", 12, -1.1, "Açık alanda daha yüksek AoE, kapalıda zayıf"),
    ],
    "Daedalus Stormbow": [
        ("Dart Rifle/Pistol", 12, -1.5, "Crystal Dart ile kapalı alanda bile seken hasar"),
        ("Shadowflame Bow", 12, -2.4, "Daha kontrollü nişan ama çoklu segment eritmesi düşük"),
    ],
    "Sanguine Staff": [
        ("Blade Staff", 12, -1.2, "25 Armor Pen ile zırhlı bosslara iyi ama whip bağımlı"),
        ("Optic Staff", 17, -1.6, "Twins sonrası çoklu hedef için alternatif"),
    ],
    "Shadowflame Knife": [
        ("Bananarang", 12, -1.3, "Yüksek tek hedef DPS ama DoT ve sekme yok"),
        ("Drippler Crippler", 12, -1.6, "Delici flail ama daha kısa güvenli menzil"),
    ],
    "Golden Shower": [
        ("Dart Rifle/Pistol", 12, -1.2, "Ichor Dart ile aynı -15 Def kırma etkisi"),
        ("Crystal Serpent", 12, -2.4, "Daha yüksek ana hasar ama -15 Def shred yok"),
    ],
    "Super Star Shooter": [
        ("Megashark", 15, -1.1, "Yıldız gerektirmez; Crystal/Ichor mermiyle daha ekonomik"),
        ("Onyx Blaster", 12, -2.6, "Daha ucuz ama çoklu kol delme gücü zayıf"),
    ],
    "Megashark": [
        ("Chlorophyte Shotbow", 17, -0.9, "Daha yüksek tek hedef burst ama homing yok"),
        ("Uzi", 12, -1.6, "Erken HM alternatifi; biraz daha düşük isabet"),
    ],
    "Refractor Blaster": [
        ("Sky Fracture", 12, -2.0, "Daha düşük lazer burst ama düşük mana maliyeti"),
        ("Crystal Serpent", 12, -2.4, "Seken mermi kolaylığı ama düşük tek hedef DPS"),
    ],
    "True Night's Edge": [
        ("True Excalibur", 17, -1.0, "Daha geniş yakın salınım ama mermi menzili kısa"),
        ("Twinrangs", 17, -1.5, "Uzaktan güvenli Cursed Inferno takası"),
    ],
    "Terra Blade": [
        ("Influx Waver", 20, -1.2, "Tek hedefe güçlü ama Terra Blade'in delici dalgası yok"),
        ("Vampire Knives", 19, -2.2, "Can çalma güvenliği ama çok daha düşük DPS"),
    ],
    "Razorpine": [
        ("Laser Machinegun", 20, -1.4, "Yüksek sürekli ışın ama hareket kısıtı"),
        ("Venom Staff", 17, -2.6, "Çoklu mermi ama çok daha düşük burst"),
    ],
    "Snowman Cannon": [
        ("Chain Gun", 19, -1.1, "Chlorophyte mermiyle yüksek hız ama patlama AoE yok"),
        ("Electrosphere Launcher", 20, -2.1, "Alan kontrolü ama homing takip yok"),
    ],
    "Xeno Staff": [
        ("Raven Staff", 19, -1.6, "Yüksek temas hasarı ama UFO ışını kadar anlık değil"),
        ("Deadly Sphere Staff", 19, -2.2, "Yakın temas minyonu; hızlı bosslarda gecikir"),
    ],
    "Betsy's Wrath": [
        ("Golden Shower", 12, -2.8, "Sadece -15 Def kırar (Betsy's Curse -40 Def'in gerisinde)"),
        ("Flask of Ichor", 12, -3.1, "Melee/Whip için pasif -15 Def ama slot/sınıf sınırlı"),
    ],
    "Razorblade Typhoon": [
        ("Nebula Blaze", 24, -0.6, "Pillar sonrası daha yüksek tek hedef crit burst"),
        ("Betsy's Wrath", 21, -2.4, "Ana silah yerine debuff odaklı kullanım"),
    ],
    "Tsunami": [
        ("Eventide", 23, -0.8, "EoL sonrası delici gökkuşağı oku takası"),
        ("Aerial Bane", 21, -1.5, "Uçan bosslara bonus ama yerde zayıf"),
    ],
    "Terraprisma": [
        ("Stardust Dragon Staff", 24, -0.9, "Delici yüksek DPS ama hızlı hedeflerde bazen geride kalır"),
        ("Xeno Staff", 20, -2.2, "Anlık ışın isabeti ama çok daha düşük taban hasar"),
    ],
    "Daybreak": [
        ("Solar Eruption", 24, -1.1, "Duvar delen AoE ama tek hedef DoT daha düşük"),
        ("Terra Blade", 19, -2.6, "Daha güvenli menzil ama Pillar tier altı DPS"),
    ],
    "Vortex Beater": [
        ("Phantasm", 24, -0.7, "Daha yüksek tek hedef ok burst ama homing mermi yok"),
        ("Snowman Cannon", 19, -1.8, "Roket homing ama daha düşük ateş hızı"),
    ],
    "Nebula Blaze": [
        ("Razorblade Typhoon", 22, -1.2, "Daha geniş homing ama düşük tek hedef burst"),
        ("Nebula Arcanum", 24, -1.8, "Yüksek alan hasarı ama yavaş mermi hızı"),
    ],
    "Zenith": [
        ("Dragon's Breath", 25, -2.1, "Agresif Fargo homing Ranged takası ama duvar delmez"),
        ("S.D.M.G.", 25, -1.9, "Uzaktan Chlorophyte homing takası"),
    ],
    "The Blender": [
        ("Zenith", 25, -1.2, "Duvar delen güvenilir yakın/uzak menzil ama Mutant'ta biraz daha düşük tavan DPS"),
        ("Styx Gazer", 35, -0.6, "Styx Armor ile doğrudan sinerjili ekran süpürme silahı"),
    ],
    "Last Prism": [
        ("Lunar Flare", 25, -1.6, "Duvar delen daha esnek hedefleme ama düşük maksimum ışın DPS"),
        ("Nebula Blaze", 24, -2.4, "Homing konforu ama çok daha düşük ham burst"),
    ],
    "S.D.M.G.": [
        ("Dragon's Breath", 25, -0.8, "Agresif Fargo homing ama daha kısa burst penceresi"),
        ("Phantasm", 24, -1.4, "Ok burst'ü yüksek ama Chlorophyte homing yok"),
    ],
    "Styx Gazer": [
        ("Zenith", 25, -1.8, "Güvenilir duvar-delen DPS ama Styx zırh sinerjisi yok"),
        ("Gemini Glaives", 35, -0.9, "Yüksek beceri tavanlı imleç takipli bumerang"),
    ],
    "Gemini Glaives": [
        ("Zenith", 25, -1.5, "Daha kolay nişan ama Mutant'ta biraz daha düşük tavan DPS"),
        ("Dragon's Breath", 25, -2.2, "Ranged homing alternatifi"),
    ],
    # --- Armors ---
    "Fossil Armor": [
        ("Platinum Armor", 1, -1.1, "+Defans ve EHP artışı karşılığında Ranged crit/cephane kaybı"),
        ("Gold Armor", 1, -2.2, "Erken kolay maden zırhı; daha düşük savunma"),
    ],
    "Platinum Armor": [
        ("Gold Armor", 1, -1.6, "Alternatif dünya madeni (-4 Def)"),
        ("Fossil Armor", 1, -1.2, "Ranged hasar odaklı ama daha kırılgan"),
    ],
    "Jungle Armor": [
        ("Platinum Armor", 1, -1.5, "Daha yüksek savunma ama mana/büyü bonusu yok"),
        ("Fossil Armor", 1, -2.0, "Ranged hibrit geçişi için"),
    ],
    "Molten Armor": [
        ("Shadow Armor", 7, -1.4, "Hız ve kritik artışı ama daha düşük defans"),
        ("Crimson Armor", 7, -1.2, "Can yenileme artışı ama melee hasar/defans daha düşük"),
    ],
    "Obsidian Armor": [
        ("Bee Armor", 8, -1.8, "Daha fazla minyon slotu ama whip hızı/menzili çok düşük"),
        ("Molten Armor", 7, -2.0, "Çok daha yüksek defans ama summon bonusu yok"),
    ],
    "Necro Armor": [
        ("Molten Armor", 7, -1.3, "Masochist'te daha yüksek defans karşılığında Ranged DPS kaybı"),
        ("Fossil Armor", 1, -2.6, "Pre-Skeletron düşük tier Ranged alternatifi"),
    ],
    "Nekomi Armor": [
        ("Molten Armor", 7, -1.8, "Graze riski olmadan saf defans ama 1.25x+ patlama yok"),
        ("Necro Armor", 9, -2.0, "Saf Ranged DPS ama Graze iyileşme/DR yok"),
    ],
    "Titanium Armor": [
        ("Adamantite Armor", 12, -0.9, "Daha yüksek saf hasar/kritik ama Titanium Shards bariyeri yok"),
        ("Frost Armor", 12, -1.3, "Melee/Ranged Frostburn DoT ama daha düşük savunma"),
    ],
    "Adamantite Armor": [
        ("Titanium Armor", 12, -0.7, "Titanium Shards koruması karşılığında biraz daha düşük DPS"),
        ("Frost Armor", 12, -1.4, "Frostburn sinerjisi ama ham stat daha düşük"),
    ],
    "Forbidden Armor": [
        ("Titanium Armor", 12, -1.4, "Daha yüksek defans ama Magic/Summon hibrit bonusu yok"),
        ("Spider Armor", 12, -2.1, "Saf Summon odaklı ama çok düşük savunma"),
    ],
    "Hallowed Armor": [
        ("Chlorophyte Armor", 17, -1.6, "Daha yüksek DPS + yaprak kristali ama Holy Protection dodge yok"),
        ("Titanium Armor", 12, -2.4, "Erken HM alternatifi; dodge yerine shards"),
    ],
    "Turtle Armor": [
        ("Hallowed Armor", 15, -0.6, "Holy Protection dodge ile daha yüksek hareketli hayatta kalma"),
        ("Chlorophyte Armor", 17, -1.4, "Daha yüksek DPS ama DR/diken tanklığı yok"),
    ],
    "Spectre Armor": [
        ("Hallowed Armor", 15, -1.4, "Holy Protection dodge güvenliği ama büyü burst/can çalma düşük"),
        ("Chlorophyte Armor", 17, -2.2, "Daha yüksek defans ama Spectre Mask/Hood pasifi yok"),
    ],
    "Shroomite Armor": [
        ("Hallowed Armor", 15, -1.2, "Holy Protection dodge güvenliği karşılığında Ranged burst kaybı"),
        ("Chlorophyte Armor", 17, -2.0, "Daha dengeli ama Ranged kritik/hasar düşük"),
    ],
    "Spooky Armor": [
        ("Tiki Armor", 19, -1.6, "Daha fazla whip menzili ama düşük minyon hasarı"),
        ("Hallowed Armor", 15, -1.8, "Dodge güvenliği ama minyon slotu kaybı"),
    ],
    "Beetle Armor": [
        ("Valhalla Knight Armor", 20, -1.1, "Devasa can yenileme ama %45 Beetle Shell DR yok"),
        ("Hallowed Armor", 15, -2.0, "Dodge odaklı ama geç HM ham defansı düşük"),
    ],
    "Gaia Armor": [
        ("Beetle Armor", 20, -1.9, "Daha yüksek tanklık ama 4-sınıf Multiclass hasar bonusu yok"),
        ("Valhalla Knight Armor", 20, -2.2, "Yüksek regen ama Moon Lord sınıf kilidinde düşük çoklu DPS"),
    ],
    "Solar Flare Armor": [
        ("Beetle Armor", 20, -2.4, "Pre-ML yüksek DR ama Solar kalkan/dash ve hasar çok düşük"),
        ("Gaia Armor", 23, -2.6, "Multiclass esnekliği ama çok daha düşük defans"),
    ],
    "Vortex Armor": [
        ("Shroomite Armor", 19, -2.8, "Pre-ML Ranged zırhı; çok daha düşük savunma ve hasar"),
        ("Gaia Armor", 23, -2.2, "Multiclass takası ama Ranged burst düşük"),
    ],
    "Nebula Armor": [
        ("Spectre Armor", 19, -2.8, "Pre-ML Magic zırhı; Nebula güçlendiricileri yok"),
        ("Gaia Armor", 23, -2.4, "Daha yüksek defans ama Nebula hasar/can küreleri yok"),
    ],
    "Stardust Armor": [
        ("Spooky Armor", 19, -2.4, "Pre-ML yüksek minyon hasarı ama düşük savunma"),
        ("Gaia Armor", 23, -2.6, "Multiclass hibrit ama minyon slotu düşük"),
    ],
    "Eridanus Armor": [
        ("Solar Flare Armor", 25, -1.4, "Daha yüksek tekil defans ama 4-sınıf kutsama burst'ü yok"),
        ("Nebula Armor", 25, -2.6, "Güçlendirici takası ama Abominationn'da kırılgan"),
    ],
    "Styx Armor": [
        ("Eridanus Armor", 34, -1.0, "4-sınıf rotasyon DPS'i çok yakın ama tırpan kalkanı/Styx Gazer yok"),
        ("Solar Flare Armor", 25, -4.5, "Mutant Presence defansı yarıladığı için ciddi puan kaybı"),
    ],
    # --- Key Accessories / Enchantments / Forces / Souls ---
    "Wizard Enchantment": [
        ("Ranger Emblem", 12, -3.2, "Sabit +%15 hasar; Force-seviyesi yükseltmenin çok gerisinde"),
        ("Avenger Emblem", 15, -2.8, "All-class +%12 hasar ama Enchantment çarpanı yok"),
    ],
    "Sparkling Adoration": [
        ("Worm Scarf", 7, -2.1, "Graze 1.25x yerine güvenli %17 DR"),
        ("Cross Necklace", 12, -2.4, "2x i-frame güvenliği ama hasar çarpanı yok"),
    ],
    "Betsy's Heart": [
        ("Master Ninja Gear", 19, -2.4, "Yatay dash var ama i-frame Fireball ve -40 Def Betsy's Curse yok"),
        ("Shield of Cthulhu", 4, -4.2, "Erken oyun dash'i; geç HM/Post-ML için yetersiz"),
    ],
    "Heart of the Master": [
        ("Betsy's Heart", 21, -2.2, "Ana i-frame dash'i korur ama Precision Seal ve +%20 hasar yok"),
        ("Master Ninja Gear", 19, -3.8, "Sadece temel dash/dodge; kombo bağışıklıklar yok"),
    ],
    "Chalice of the Moon": [
        ("Galactic Globe", 24, -2.6, "Pillar kombosu ama sınırsız buff/+%100 uçuş/Nullification bağışıklığı yok"),
        ("Soaring Insignia", 23, -2.4, "Sonsuz uçuş var ama +10 Def ve iksir/istasyon buff'ları yok"),
    ],
    "Dubious Circuitry": [
        ("Reinforced Plating", 16, -2.0, "+15 Def/%5 DR korur ama Remote Control ve Fused Lens yok"),
        ("Worm Scarf", 7, -2.6, "%17 DR verir ama mekanik debuff bağışıklıkları yok"),
    ],
    "Bionomic Cluster": [
        ("Ankh Shield", 12, -1.9, "Vanilla debuff bağışıklığı ama Fargo debuff'ları ve oto-iksir yok"),
        ("Bezoar", 7, -3.4, "Yalnızca zehir bağışıklığı; çok daha dar koruma"),
    ],
    "Abominable Wand": [
        ("Force of Spirit", 32, -3.2, "Spectre/Fossil dirilmesi verir ama 1.30x Graze ve Mutant Cheat-Death kadar güçlü değil"),
        ("Spectre Enchantment", 19, -4.4, "Tekil dirilme; Abominable Fang bağışıklığı ve Graze artışı yok"),
    ],
    "Soul of the Universe": [
        ("Berserker's Soul", 35, -2.4, "Tek sınıf (Melee) odaklı; çoklu-sınıf sinerjisi kaybı"),
        ("Sniper's Soul", 35, -2.6, "Tek sınıf (Ranged) odaklı alternatif"),
    ],
    "Soul of Dimensions": [
        ("Flight Mastery Soul", 35, -2.8, "Sınırsız uçuş korur ama Colossus DR ve Supersonic hız yok"),
        ("Supersonic Soul", 35, -3.2, "Yer/dash hızı var ama sınırsız uçuş ve tanklık yok"),
    ],
    "Soul of Terraria": [
        ("Force of Cosmos", 34, -3.0, "En güçlü tekil Force ama diğer 8 Force pasifi eksik"),
        ("Force of Spirit", 32, -3.6, "Revive odaklı tekil Force takası"),
    ],
    "Soul of the Master": [
        ("Heart of the Master", 23, -2.8, "Betsy dash + Precision Seal korur ama diğer 6 Eternity kombosu yok"),
        ("Dubious Circuitry", 17, -4.2, "Sadece Mech savunma kombosu"),
    ],
    "Soaring Insignia": [
        ("Beetle Enchantment", 20, -2.2, "+%50 uçuş süresi ama sınırsız uçuş değil"),
        ("Amphibian Boots", 1, -2.8, "Dikey çıkış hızı ama uçuş süresi sınırlı"),
    ],
    "Worm Scarf": [
        ("Brain of Confusion", 7, -0.8, "1/6 RNG dodge + crit buff (dodge-yasaklı bosslarda etkisiz!)"),
        ("Stinger Necklace", 7, -1.8, "+5 Armor Pen ofansif takas; %17 DR kaybı"),
    ],
    "Fossil Enchantment": [
        ("Pumpkin Enchantment", 1, -1.6, "Yerde iyileştiren balkabağı ama dirilme (revive) yok"),
        ("Silver Enchantment", 1, -1.4, "Parry becerisiyle yüksek blok + Striking Moment"),
    ],
    "Jungle Enchantment": [
        ("Cloud in a Bottle", 1, -1.8, "Çift zıplama var ama yerleşik erken dash ve spor yok"),
        ("Cactus Enchantment", 1, -2.1, "AoE iğne hasarı ama mobilite kaybı"),
    ],
    "Supreme Deathbringer Fairy": [
        ("Necromantic Brew", 9, -2.2, "Roll-dash ve %15 dash DR korur ama diğer 3 boss pasifi yok"),
        ("Slimy Shield", 3, -3.1, "Yalnızca fast-fall ve Slimed bağışıklığı"),
    ],
    "Terra Force": [
        ("Tin Enchantment", 1, -2.8, "Sadece kritik rampası; Silver Parry ve Tungsten yok"),
        ("Force of Timber", 26, -3.2, "Erken Champion Force'u; daha düşük DPS çarpanı"),
    ],
    "Force of Earth": [
        ("Adamantite Enchantment", 12, -2.6, "Yalnızca atış hızı; Titanium DR ve Palladium heal yok"),
        ("Titanium Enchantment", 12, -2.8, "Yalnızca DR bariyeri; saldırı hızı çarpanı yok"),
    ],
    "Force of Nature": [
        ("Molten Enchantment", 7, -3.0, "Sadece yakın 1.2x aura; Chlorophyte/Shroomite/Crimson yok"),
        ("Chlorophyte Enchantment", 17, -3.2, "Sadece yaprak kristali ve mobilite"),
    ],
    "Force of Life": [
        ("Beetle Enchantment", 20, -2.4, "DR + uçuş korur ama Turtle/Pumpkin/Bee yok"),
        ("Turtle Enchantment", 17, -3.2, "Sadece hareketsiz kabuk DR'si"),
    ],
    "Force of Death": [
        ("Spooky Enchantment", 19, -2.8, "Sadece minyon tırpanları; gölge dash ve Marked for Death yok"),
        ("Ninja Enchantment", 3, -3.4, "Sadece mermi hızı/kritik"),
    ],
    "Force of Spirit": [
        ("Spectre Enchantment", 19, -2.4, "100 HP dirilme korur ama Forbidden 1.4x ve Hallowed şok dalgası yok"),
        ("Fossil Enchantment", 1, -3.8, "50 HP erken dirilme; Post-ML için zayıf"),
    ],
    "Force of Cosmos": [
        ("Force of Death", 31, -2.2, "Yüksek ofansif Force ama 4 Pillar kozmik pasifleri yok"),
        ("Force of Earth", 28, -2.5, "Saldırı hızı + DR takası"),
    ],
}

# Stage-gated fallback pools (item_name, min_order, delta, note)
FALLBACK_ALTS: Dict[str, List[Tuple[str, int, float, str]]] = {
    "weapon": [
        ("Minishark", 1, -2.2, "Kesintisiz tek hedef Ranged yedek silah"),
        ("Starfury", 1, -2.4, "Duvar aşan yıldız saldırısı alternatifi"),
        ("Space Gun", 4, -2.0, "Düşük mana maliyetli düz lazer takası"),
        ("Phoenix Blaster", 9, -1.9, "Hızlı ve yüksek isabetli Ranged yedek"),
        ("Onyx Blaster", 12, -1.8, "Güçlü yakın/orta mesafe burst alternatifi"),
        ("Sky Fracture", 12, -2.0, "Yüksek kritikli Magic yedek silah"),
        ("Chlorophyte Shotbow", 17, -1.6, "Yüksek tek hedef ok burst alternatifi"),
        ("Influx Waver", 20, -1.7, "Hızlı güdümlü kılıç yansıması takası"),
        ("Phantasm", 24, -1.4, "Yüksek ok burst alternatifi"),
        ("Lunar Flare", 25, -1.8, "Duvar delen gökyüzü büyüsü takası"),
    ],
    "support": [
        ("Finch Staff", 1, -1.6, "En erken bedava 1. minyon slotu yedeği"),
        ("Abigail's Flower", 1, -1.2, "Mezar taşından kolay çıkan erken pasif minyon"),
        ("Flinx Staff", 1, -1.0, "Kar biyomu erken pasif minyon alternatifi"),
        ("Vampire Frog Staff", 1, -0.9, "Blood Moon yer minyonu takası"),
        ("Imp Staff", 7, -0.8, "Uçan bosslara uzaktan ateş eden bedava minyon"),
        ("Houndius Shootius", 10, -1.1, "Deerclops sonrası bedava pasif sentry"),
        ("Nimbus Rod", 12, -1.2, "Sabit yağmur bulutu ile bedava pasif alan DPS"),
        ("Golden Shower", 12, -1.0, "Düşmana -15 Def Ichor kıran yan silah"),
        ("Blade Staff", 12, -1.1, "25 Armor Pen hızlı pasif minyon"),
        ("Sanguine Staff", 12, -0.9, "%100 isabetli bedava yarasa minyonu"),
        ("Ballista Rod", 12, -1.3, "OOA bedava delici sentry"),
        ("Optic Staff", 17, -1.1, "Twins sonrası çift minyon yedeği"),
        ("Raven Staff", 19, -1.0, "Post-Plantera yüksek temas pasif minyonu"),
        ("Xeno Staff", 20, -0.8, "Anlık ışın vuran bedava UFO minyonu"),
        ("Betsy's Wrath", 21, -0.6, "-40 Def kıran oyunun en güçlü debuff yan silahı"),
        ("Kaleidoscope", 23, -0.9, "Minyonlara +%10 kritik tag veren kamçı"),
        ("Terraprisma", 23, -0.7, "%100 uptime otonom kılıç minyonu"),
        ("Stardust Cell Staff", 24, -0.9, "Anlık ışınlanan pasif hücre minyonu"),
        ("Stardust Dragon Staff", 24, -0.8, "Delici yüksek DPS ejderha minyonu"),
    ],
    "armor": [
        ("Platinum Armor", 1, -1.8, "Güvenli erken savunma alternatifi"),
        ("Molten Armor", 7, -1.7, "Yüksek Pre-HM defans takası"),
        ("Titanium Armor", 12, -1.5, "1.4 Titanium Shards bariyer alternatifi"),
        ("Hallowed Armor", 15, -1.4, "30 sn CD Holy Protection dodge alternatifi"),
        ("Beetle Armor", 20, -1.6, "Yüksek DR tank takası"),
        ("Solar Flare Armor", 25, -1.8, "Yüksek Post-ML defans + kalkan dash"),
    ],
    "accessory": [
        ("Band of Regeneration", 1, -2.0, "Erken pasif can yenileme sigortası"),
        ("Shark Tooth Necklace", 1, -1.8, "+5 Armor Penetration erken DPS takası"),
        ("Cloud in a Bottle", 1, -2.2, "Temel çift zıplama mobilite yedeği"),
        ("Fossil Enchantment", 1, -1.9, "50 HP dirilme (revive) sigortası"),
        ("Gladiator Enchantment", 1, -2.0, "+%8 hasar sancağı ve mızrak yağmuru"),
        ("Worm Scarf", 7, -1.8, "Her aşamada güvenilir %17 düz DR"),
        ("Obsidian Shield", 9, -2.0, "+2 Def ve knockback bağışıklığı"),
        ("Star Veil", 12, -2.1, "2x hasar sonrası i-frame güvenliği"),
        ("Ankh Shield", 12, -2.2, "Knockback ve vanilla debuff bağışıklığı"),
        ("Charm of Myths", 12, -1.9, "Can yenileme + %25 kısa iksir CD"),
        ("Avenger Emblem", 15, -2.0, "All-class +%12 genel hasar artışı"),
        ("Master Ninja Gear", 19, -1.9, "Yatay dash + %10 RNG dodge (yasaklı bosslar hariç)"),
        ("Frozen Shield", 19, -1.7, "+6 Def ve %50 HP altında +%25 DR"),
        ("Recon Scope", 19, -1.8, "Ranged +%10 hasar & +%10 kritik"),
        ("Celestial Shell", 20, -1.5, "Gece/gündüz all-stat hasar, kritik, defans ve regen"),
        ("Destroyer Emblem", 20, -1.6, "+%10 hasar & +%8 kritik all-class güç"),
    ],
}

ETERNITY_ONLY_ACCESSORIES = {
    "Box of Gizmos", "Slimy Shield", "Agitating Lens", "Accursed Ankh",
    "Darkened Heart", "Gutted Heart", "The Queen's Stinger", "Necromantic Brew",
    "Deer Sinew", "Sparkling Adoration", "Pungent Eyeball", "Gelic Wings",
    "Rusted Oxygen Tank", "Ground Stick", "Remote Control", "Reinforced Plating", "Fused Lens",
    "Life Energizer", "Magical Bulb", "Lihzahrd Treasure Box", "Betsy's Heart",
    "Mutant Antibodies", "Precision Seal", "Celestial Rune", "Chalice of the Moon",
    "Abominable Wand", "Mutant Eye", "Mutant's Pact",
    "Supreme Deathbringer Fairy", "Pure Heart", "Dubious Circuitry",
    "Bionomic Cluster", "Lump of Flesh", "Galactic Globe", "Heart of the Master",
    "Soul of the Master",
}

PERMANENT_CONSUMABLES = {"Deer Sinew", "Mutant's Pact"}

ETERNITY_TO_NORMAL_SWAP: Dict[str, Tuple[str, int]] = {
    "Slimy Shield": ("Cloud in a Bottle", 1),
    "Agitating Lens": ("Shark Tooth Necklace", 1),
    "The Queen's Stinger": ("Stinger Necklace", 7),
    "Necromantic Brew": ("Obsidian Shield", 9),
    "Sparkling Adoration": ("Star Veil", 12),
    "Supreme Deathbringer Fairy": ("Stinger Necklace", 7),
    "Gelic Wings": ("Frozen Wings", 12),
    "Rusted Oxygen Tank": ("Amphibian Boots", 1),
    "Ground Stick": ("Ankh Shield", 12),
    "Remote Control": ("Ankh Shield", 12),
    "Reinforced Plating": ("Ankh Shield", 12),
    "Dubious Circuitry": ("Ankh Shield", 12),
    "Pure Heart": ("Charm of Myths", 12),
    "Bionomic Cluster": ("Ankh Shield", 12),
    "Lump of Flesh": ("Avenger Emblem", 15),
    "Magical Bulb": ("Charm of Myths", 12),
    "Betsy's Heart": ("Master Ninja Gear", 19),
    "Mutant Antibodies": ("Destroyer Emblem", 20),
    "Heart of the Master": ("Celestial Shell", 20),
    "Galactic Globe": ("Destroyer Emblem", 20),
    "Chalice of the Moon": ("Celestial Shell", 20),
    "Abominable Wand": ("Destroyer Emblem", 20),
    "Soul of the Master": ("Celestial Shell", 20),
}

# Sub-components already absorbed inside Mega-Souls (never equip alongside the Mega-Soul!)
MEGA_SOUL_SUBS: Dict[str, set] = {
    "Soul of Dimensions": {"Colossus Soul", "Supersonic Soul", "Flight Mastery Soul", "Trawler Soul", "World Shaper Soul"},
    "Soul of Terraria": {"Force of Timber", "Terra Force", "Force of Earth", "Force of Nature", "Force of Life", "Force of Spirit", "Force of Death", "Force of Will", "Force of Cosmos"},
    "Soul of the Master": {"Chalice of the Moon", "Heart of the Master", "Galactic Globe", "Dubious Circuitry", "Bionomic Cluster", "Pure Heart", "Lump of Flesh", "Supreme Deathbringer Fairy"},
    "Soul of the Universe": {"Berserker's Soul", "Sniper's Soul", "Arch Wizard's Soul", "Conjurist's Soul"},
}


# Stage-gated padding pools (item_name, min_order, allow_in_normal)
ACCESSORY_PAD_POOL: List[Tuple[str, int, bool]] = [
    ("Band of Regeneration", 1, True),
    ("Shark Tooth Necklace", 1, True),
    ("Gladiator Enchantment", 1, True),
    ("Pumpkin Enchantment", 1, True),
    ("Cactus Enchantment", 1, True),
    ("Silver Enchantment", 1, True),
    ("Cloud in a Bottle", 1, True),
    ("Shield of Cthulhu", 4, False),   # Expert+ only!
    ("Worm Scarf", 7, False),          # Expert+ only!
    ("Fossil Enchantment", 7, True),   # Post-Evil 65% Pickaxe!
    ("Stinger Necklace", 7, True),
    ("Obsidian Shield", 9, True),
    ("Star Veil", 12, True),
    ("Charm of Myths", 12, True),
    ("Ankh Shield", 12, True),
    ("Avenger Emblem", 15, True),
    ("Frozen Shield", 19, True),
    ("Master Ninja Gear", 19, True),
    ("Destroyer Emblem", 20, True),
    ("Celestial Shell", 20, True),
    ("Soaring Insignia", 23, False),   # Expert+ EoL!
    ("Heart of the Master", 23, False),
    ("Galactic Globe", 24, False),
    ("Chalice of the Moon", 25, False),
    ("Force of Timber", 26, True),
    ("Terra Force", 27, True),
    ("Force of Earth", 28, True),
    ("Force of Nature", 29, True),
    ("Force of Life", 30, True),
    ("Force of Death", 31, True),
    ("Force of Spirit", 32, True),
    ("Force of Will", 33, True),
    ("Force of Cosmos", 34, True),
    ("Colossus Soul", 35, True),
    ("Supersonic Soul", 35, True),
    ("Flight Mastery Soul", 35, True),
]


def _is_redundant_with(item: str, cur: List[str]) -> bool:
    for mega, subs in MEGA_SOUL_SUBS.items():
        if mega in cur and item in subs:
            return True
    # No double wings
    is_wing = "Wings" in item or item in ("Hoverboard", "Celestial Starboard")
    if is_wing and any(("Wings" in x or x in ("Hoverboard", "Celestial Starboard")) for x in cur):
        return True
    return False


def _is_normal_enchant(item: str) -> bool:
    return item.endswith("Enchantment") and item != "Wizard Enchantment"


def build_accessories_by_diff(boss: sb.BossProfile, raw_accs: List[str]) -> Dict[str, List[str]]:
    """
    Build exact slot-count accessory lists per difficulty:
      - normal    : 5 (Pre-HM), 5 (HM/Post-ML) — ZERO Eternity-only drops, ZERO orphaned Wizard, ZERO duplicate Mega-Soul subs!
      - eternity  : 5 (Pre-HM), 6 (HM/Post-ML)
      - masochist : 6 (Pre-HM), 7 (HM/Post-ML)
    """
    clean_base = [a for a in raw_accs if a not in PERMANENT_CONSUMABLES]
    is_prehm = boss.stage == "Pre-HM"

    targets = {
        "normal": 5,
        "eternity": 5 if is_prehm else 6,
        "masochist": 6 if is_prehm else 7,
    }

    # Find if clean_base has a paired enchantment for Wizard Enchantment
    base_paired_enchants = [a for a in clean_base if _is_normal_enchant(a)]

    out: Dict[str, List[str]] = {}
    for diff, target_n in targets.items():
        if diff == "normal":
            cur: List[str] = []
            for a in clean_base:
                if a in ETERNITY_ONLY_ACCESSORIES or a in ("Shield of Cthulhu", "Worm Scarf", "Brain of Confusion", "Soaring Insignia", "Celestial Starboard", "Hive Pack"):
                    # Boss-specific superior Normal swaps
                    if boss.index == 34 and a == "Sparkling Adoration" and "Force of Life" not in cur:
                        cand_swap = "Force of Life"
                    elif boss.index == 23 and a == "Dubious Circuitry" and "Master Ninja Gear" not in cur:
                        cand_swap = "Master Ninja Gear"
                    elif a == "Shield of Cthulhu":
                        cand_swap = "Jungle Enchantment"
                    elif a in ("Worm Scarf", "Brain of Confusion"):
                        cand_swap = "Obsidian Shield" if boss.index >= 9 else "Shark Tooth Necklace"
                    elif a == "Hive Pack":
                        cand_swap = "Stinger Necklace"
                    elif a == "Celestial Starboard":
                        cand_swap = "Empress Wings" if boss.index >= 23 else "Betsy's Wings"
                    else:
                        swap = ETERNITY_TO_NORMAL_SWAP.get(a)
                        cand_swap = swap[0] if (swap and swap[1] <= boss.index) else ""

                    if cand_swap and cand_swap not in cur and not _is_redundant_with(cand_swap, cur):
                        cur.append(cand_swap)
                elif a not in cur and not _is_redundant_with(a, cur):
                    cur.append(a)
        else:
            cur = []
            for a in clean_base:
                if a not in cur and not _is_redundant_with(a, cur):
                    cur.append(a)

        # Ensure Wizard Enchantment stays paired with its target Enchantment BEFORE trimming!
        if "Wizard Enchantment" in cur and base_paired_enchants:
            paired = base_paired_enchants[0]
            if paired in cur:
                # Keep Wizard + paired inside first target_n slots by moving paired right after Wizard
                cur.remove(paired)
                wiz_i = cur.index("Wizard Enchantment")
                cur.insert(wiz_i + 1, paired)
                if cur.index(paired) >= target_n:
                    # Drop the weakest filler before Wizard (e.g. Ankh Shield / Charm of Myths / Star Veil / Dubious Circuitry)
                    for filler in ("Ankh Shield", "Charm of Myths", "Star Veil", "Dubious Circuitry", "Pure Heart"):
                        if filler in cur[:target_n] and filler != paired:
                            cur.remove(filler)
                            break

        # Trim if over target
        if len(cur) > target_n:
            cur = cur[:target_n]

        # Post-trim orphan Wizard Enchantment guard (100% guarantee!)
        if "Wizard Enchantment" in cur and not any(_is_normal_enchant(x) for x in cur):
            # Pick best paired Enchantment for this boss tier
            if base_paired_enchants and base_paired_enchants[0] not in cur:
                paired_pick = base_paired_enchants[0]
            elif boss.index <= 18:
                paired_pick = "Adamantite Enchantment"
            elif boss.index == 20:
                paired_pick = "Beetle Enchantment"
            elif boss.index == 22:
                paired_pick = "Tin Enchantment"
            else:
                paired_pick = "Spectre Enchantment"

            if len(cur) < target_n:
                cur.append(paired_pick)
            else:
                # Replace weakest filler if present, else replace Wizard Enchantment itself with paired_pick
                replaced = False
                for filler in ("Ankh Shield", "Charm of Myths", "Star Veil", "Dubious Circuitry", "Bionomic Cluster", "Pure Heart", "Galactic Globe"):
                    if filler in cur:
                        cur[cur.index(filler)] = paired_pick
                        replaced = True
                        break
                if not replaced:
                    cur[cur.index("Wizard Enchantment")] = paired_pick

        # Pad up to exact target_n with strongest strictly progression-gated, non-redundant accessories
        if len(cur) < target_n:
            candidates = [
                name for name, min_ord, ok_norm in ACCESSORY_PAD_POOL
                if min_ord <= boss.index
                and name not in cur
                and name != "Wizard Enchantment"  # never pad an orphan Wizard!
                and (diff != "normal" or ok_norm)
                and not _is_redundant_with(name, cur)
            ]
            candidates.reverse()
            for cand_name in candidates:
                cur.append(cand_name)
                if len(cur) == target_n:
                    break

        out[diff] = cur
    return out


AMMO_ITEMS = {
    "Jester's Arrow", "Frostburn Arrow", "Frostburn/Jester's Arrow",
    "Holy/Jester's Arrow", "Holy Arrows", "Ichor/Holy Arrows", "Venom/Ichor Arrows",
    "Luminite Arrows", "Ichor Arrows",
    "Meteor Shot", "Ichor/Crystal Bullets", "Chlorophyte Bullets",
    "Luminite Bullets", "Chlorophyte/Luminite",
    "Ichor/Crystal Darts", "Crystal/Cursed Darts", "Ichor Darts",
    "Rocket III",
}

PASSIVE_DEBUFF_OR_MINION = {
    "Golden Shower", "Betsy's Wrath", "Nimbus Rod", "Spiky Ball",
    "Abigail's Flower", "Finch Staff", "Flinx Staff", "Vampire Frog Staff",
    "Imp Staff", "Hornet Staff", "Houndius Shootius", "Sanguine Staff",
    "Blade Staff", "Optic Staff", "Raven Staff", "Xeno Staff",
    "Terraprisma", "Stardust Dragon Staff", "Stardust Cell Staff",
    "Ballista Rod", "Ballista Cane", "Ballista Staff", "Staff of Unleashed Ocean",
}

WHIP_ITEMS = {"Snapthorn", "Spinal Tap", "Cool Whip", "Durendal", "Morning Star", "Dark Harvest", "Kaleidoscope"}


def build_support_weapons(
    boss: sb.BossProfile,
    raw_weapons: List[str],
    primary_armor: str,
    archetype: str,
    classes_covered: int,
) -> Tuple[List[str], List[str], Dict[str, str], List[str], bool, str]:
    """
    Enforce the Single Active Primary Weapon rule:
      - Normal builds (isRotationBuild=False): EXACTLY 1 active main weapon!
        Extra main weapons become promoted alternatives on that weapon.
        Ammo attaches via weapon_ammo_map[weapon] = ammo (never a separate weapon!).
      - Rotation builds (isRotationBuild=True): ONLY Moon Lord (#24 multi-class)
        or Eridanus Armor builds may have multiple active main weapons.
      - Support weapons (minions, sentries, debuffs, whip-tags) remain concurrent!
    """
    # 1. Extract ammo items and associate them with the preceding ranged weapon
    weapon_ammo: Dict[str, str] = {}
    non_ammo: List[str] = []
    last_weapon: str = ""
    for w in raw_weapons:
        if w in AMMO_ITEMS:
            if last_weapon and last_weapon not in weapon_ammo:
                weapon_ammo[last_weapon] = w
        else:
            non_ammo.append(w)
            last_weapon = w

    # 2. Separate passive minions/debuffs (and off-class whips) into support[]
    active_cands: List[str] = []
    support: List[str] = []
    for w in non_ammo:
        if w in PASSIVE_DEBUFF_OR_MINION:
            if w not in support:
                support.append(w)
        elif w in WHIP_ITEMS and archetype != "Summon":
            if w not in support:
                support.append(w)
        else:
            if w not in active_cands:
                active_cands.append(w)

    # If a pure Summoner only had minion staffs and no whip in raw_weapons, promote a whip or keep 1 active staff
    if not active_cands and support:
        active_cands.append(support.pop(0))

    # 3. Determine if this is a genuine Active Rotation build
    is_rotation = False
    rotation_note = ""
    if boss.index == 24 and classes_covered >= 2 and len(active_cands) >= 2:
        is_rotation = True
        rotation_note = "Nullification Curse rastgele sınıf kilitlediği için aktif silah rotasyonu zorunludur."
    elif primary_armor == "Eridanus Armor" and len(active_cands) >= 2:
        is_rotation = True
        rotation_note = "Eridanus Armor ~10sn'de bir aktif sınıfı (+%80 hasar) değiştirdiği için çoklu sınıf rotasyonu doğrudan DPS artırır."

    promoted_alts: List[str] = []
    if is_rotation:
        primary = active_cands[:3]
        promoted_alts = active_cands[3:]
    else:
        primary = [active_cands[0]]
        promoted_alts = active_cands[1:]

    # Keep weapon_ammo only for weapons actually in primary
    weapon_ammo = {k: v for k, v in weapon_ammo.items() if k in primary}

    # 4. Stage-gated free passive minion + sentry/debuff recommendations
    o = boss.index
    if o <= 3:
        stage_pool = ["Abigail's Flower", "Flinx Staff", "Snapthorn"]
    elif o <= 6:
        stage_pool = ["Flinx Staff", "Vampire Frog Staff", "Snapthorn"]
    elif o <= 8:
        stage_pool = ["Imp Staff", "Snapthorn"]
    elif o == 9:
        stage_pool = ["Imp Staff", "Spinal Tap"]
    elif o <= 11:
        stage_pool = ["Imp Staff", "Houndius Shootius"]
    elif o <= 14:
        stage_pool = ["Sanguine Staff", "Golden Shower", "Nimbus Rod"]
    elif o <= 18:
        stage_pool = ["Sanguine Staff", "Golden Shower", "Ballista Rod"]
    elif o == 19:
        stage_pool = ["Raven Staff", "Golden Shower", "Ballista Cane"]
    elif o == 20:
        stage_pool = ["Xeno Staff", "Golden Shower", "Ballista Staff"]
    elif o <= 22:
        stage_pool = ["Xeno Staff", "Betsy's Wrath"]
    elif o <= 34:
        stage_pool = ["Terraprisma", "Betsy's Wrath", "Kaleidoscope"]
    else:
        # Mutant is immune/ineffective to Betsy's Wrath
        stage_pool = ["Staff of Unleashed Ocean", "Terraprisma", "Kaleidoscope"]

    used = set(primary) | set(support)
    target_support = 2
    for sp in stage_pool:
        if len(support) >= target_support:
            break
        if sp not in used:
            support.append(sp)
            used.add(sp)

    if not support:
        extra = "Houndius Shootius" if o >= 10 else "Finch Staff"
        if o >= 21 and o != 35 and "Betsy's Wrath" not in used:
            extra = "Betsy's Wrath"
        elif o >= 12 and "Golden Shower" not in used:
            extra = "Golden Shower"
        support.append(extra)

    return primary, support, weapon_ammo, promoted_alts, is_rotation, rotation_note


def build_armor_mix(boss: sb.BossProfile, primary_armor: str, archetype: str) -> Tuple[List[str], bool, str]:
    """
    Use true 3-piece Mixed Armor where mathematically superior to full sets,
    and preserve full sets where the set bonus is mandatory/broken.
    """
    o = boss.index

    # Full-set mandatory armors (broken set bonuses!)
    full_set_reasons = {
        "Obsidian Armor": "Tam Set Zorunlu: Kamçı menzili, saldırı hızı ve summon hasar çarpanı.",
        "Molten Armor": "Tam Set: Erken oyun en yüksek düz savunma ve +%10 melee hasar set bonusu.",
        "Necro Armor": "Tam Set: +%10 Ranged kritik ve cephane tasarrufu set bonusu.",
        "Nekomi Armor": "Tam Set Zorunlu: Graze enerji barı, can yenileme ve patlama saldırısı set bonusu.",
        "Hallowed Armor": "Tam Set Zorunlu: 1.4+ Holy Protection (30 sn CD tam dodge) set bonusu.",
        "Beetle Armor": "Tam Set Zorunlu: Beetle Shell (%45'e kadar DR) / Scale Mail set bonusu.",
        "Spectre Armor": "Tam Set Zorunlu: Mask ek büyü hasarı / Hood can çalma set bonusu.",
        "Spooky Armor": "Tam Set Zorunlu: +%25 ek minyon hasarı ve maksimum minyon slotu.",
        "Gaia Armor": "Tam Set Zorunlu: All-Class statları ve Moon Lord Nullification Curse 4-sınıf uyumu.",
        "Solar Flare Armor": "Tam Set: Solar kalkan DR/dash ve yüksek Post-ML melee statları.",
        "Vortex Armor": "Tam Set: Vortex stealth burst ve en yüksek Post-ML Ranged statları.",
        "Nebula Armor": "Tam Set: Nebula hasar/can/mana güçlendirici küreleri.",
        "Stardust Armor": "Tam Set: Stardust Guardian ve maksimum Post-ML minyon kapasitesi.",
        "Eridanus Armor": "Tam Set Zorunlu: 10 sn'de bir dönen 4-sınıf Cosmic Blessing rotasyon çarpanı.",
        "Styx Armor": "Tam Set Zorunlu: Graze tırpan kalkanı ve yıkıcı Styx Gazer süpürmesi.",
    }

    # True Mixed Armor upgrades (strictly progression-gated & mathematically superior!)
    if o <= 4:
        if archetype == "Magic" and primary_armor == "Jungle Armor":
            return (
                ["Wizard Hat", "Diamond Robe", "Jungle Pants"],
                True,
                "Karma Zırh (Mix): Pre-HM'in en yüksek büyü hasar ve kritik şansı kombinasyonu.",
            )

    if 12 <= o <= 15:
        if archetype in ("Ranged", "Multiclass") and primary_armor in ("Adamantite Armor", "Titanium Armor", "Frost Armor"):
            note = (
                "Karma Zırh (Mix): 40 Def, +%14 Ranged hasar ve +%31 kritik (Skeletron Prime'da Hallowed dodge kapalı olduğundan tam setten yüksek DPS)."
                if o == 15
                else "Karma Zırh (Mix): 40 Def, +%14 Ranged hasar ve +%31 kritik ile erken Hardmode'un en yüksek DPS karma zırhı."
            )
            return (["Adamantite Mask", "Frost Breastplate", "Mythril Greaves"], True, note)
        if archetype == "Melee" and primary_armor in ("Titanium Armor", "Adamantite Armor"):
            return (
                ["Titanium Mask", "Frost Breastplate", "Titanium Greaves"],
                True,
                "Karma Zırh (Mix): Yüksek Melee hasar/kritik + savunma dengesi.",
            )

    if o == 19 and archetype == "Melee":
        return (
            ["Chlorophyte Mask", "Turtle Scale Mail", "Chlorophyte Greaves"],
            True,
            "Karma Zırh (Mix): Yüksek ham Melee hasar/kritik + Turtle göğüslük savunması.",
        )

    if o == 20 and archetype == "Melee":
        return (
            ["Chlorophyte Mask", "Valhalla Knight's Breastplate", "Shinobi Infiltrator's Pants"],
            True,
            "Karma Zırh (Mix): Valhalla Knight's Breastplate (+4 HP/s regen, 24 Def, +%30 summon) + Chlorophyte/Shinobi hibrit DPS zirvesi.",
        )

    if o == 21 and archetype == "Ranged":
        return (
            ["Shroomite Helmet", "Red Riding Dress", "Red Riding Leggings"],
            True,
            "Karma Zırh (Mix): Shroomite Helmet (+%15 Roket / Snowman Cannon) + Red Riding göğüs/bacak ile devasa Ranged kritik + +%45 summon/sentry hibrit DPS.",
        )

    reason = full_set_reasons.get(primary_armor, f"Tam Set: {primary_armor} aşama savunma ve sınıf stat bonusu.")
    return ([primary_armor], False, reason)


def item_axis_profile(name: str, slot: str, is_primary_weapon: bool) -> Tuple[Dict[str, float], str]:
    """Return (axis responsibility weights, concise Turkish reason) for an item."""
    n = name.lower()

    if slot == "weapon":
        if "betsy's wrath" in n:
            return ({"debuff": 4.5, "burst": 2.0, "synergy": 2.5, "pierce": 0.6}, "Düşmana -40 Defense (`Betsy's Curse`) kırarak tüm takım/silah DPS'ini katlar")
        if "golden shower" in n:
            return ({"debuff": 3.8, "burst": 1.4, "synergy": 2.0, "pierce": 0.6}, "Düşmana -15 Defense (`Ichor`) uygulayarak zırhlı bosslara hasarı artırır")
        if "zenith" in n or "styx gazer" in n or "gemini glaives" in n:
            return ({"burst": 5.2, "pierce": 4.2, "homing": 4.2, "synergy": 1.8}, "Duvar/kalkan aşan zirve çoklu-vuruş ve kesintisiz ana DPS kaynağı")
        if any(k in n for k in ("stormbow", "jester", "vilethorn", "demon scythe", "hellwing", "terra blade", "night's edge", "star cannon", "super star", "slime rain", "lunar flare", "last prism")):
            mult = 1.25 if is_primary_weapon else 0.72
            return ({k: v * mult for k, v in {"burst": 4.2, "pierce": 4.8, "homing": 2.2, "synergy": 1.0}.items()}, "Yüksek delici (Piercing) / alan hasarıyla çoklu hitbox ve fazları hızla eritir")
        if any(k in n for k in ("terraprisma", "sanguine", "xeno", "dragon", "imp", "flinx", "frog", "bee", "typhoon", "chlorophyte", "snowman", "s.d.m.g.", "vortex", "nebula", "dragon's breath")):
            mult = 1.25 if is_primary_weapon else 0.75
            return ({k: v * mult for k, v in {"burst": 3.6, "homing": 5.0, "pierce": 1.8, "synergy": 1.2}.items()}, "Otonom / güdümlü (Homing) yapısıyla kaçış sırasında %100 DPS uptime sağlar")
        mult = 1.2 if is_primary_weapon else 0.70
        return ({k: v * mult for k, v in {"burst": 4.0, "pierce": 2.4, "homing": 2.6, "synergy": 1.0}.items()}, "Aşamanın en yüksek verimli ana/destek hasar kaynağı")

    if slot == "support":
        if "betsy's wrath" in n:
            return ({"debuff": 4.2, "burst": 1.6, "synergy": 2.4}, "Düşmana -40 Defense (`Betsy's Curse`) kırarak tüm silahların DPS'ini katlar")
        if "golden shower" in n:
            return ({"debuff": 3.4, "burst": 1.2, "synergy": 1.8}, "Düşmana -15 Defense (`Ichor`) uygulayarak zırhlı bosslara hasarı artırır")
        if any(k in n for k in ("kaleidoscope", "snapthorn", "spinal tap", "durendal", "dark harvest")):
            return ({"burst": 1.6, "homing": 1.6, "synergy": 2.0}, "Bedava whip-tag hasar/kritik bonusu ile pasif minyonları güçlendirir")
        if any(k in n for k in ("ballista", "houndius", "nimbus", "clinger", "lightning aura")):
            return ({"pierce": 1.8, "homing": 1.6, "synergy": 1.6}, "Bedava sentry/alan slotunu doldurarak sıfır eforla pasif DPS ekler")
        return ({"homing": 2.6, "burst": 1.4, "synergy": 1.8}, "Bedava 1–2 minyon slotunu doldurarak kaçış sırasında kesintisiz pasif DPS sağlar")

    if slot == "armor":
        if "flinx fur coat" in n:
            return ({"synergy": 3.2, "homing": 1.6, "def_dr": 1.4}, "+1 bedava minyon slotu ve +%5 summon hasarıyla karma zırhın çekirdeği")
        if "valhalla knight" in n:
            return ({"sustain": 4.2, "def_dr": 3.2, "synergy": 2.8, "homing": 1.4}, "+4 HP/s dev can yenileme, 24 Def ve +%30 summon hasarı (karma zırh kralı)")
        if "red riding" in n or "shinobi infiltrator" in n:
            return ({"burst": 2.4, "def_dr": 2.0, "synergy": 2.4, "homing": 1.4}, "Yüksek sınıf kritik/hasar + +%20–%25 pasif summon/sentry sinerjisi")
        if "frost breastplate" in n or "turtle scale mail" in n or "diamond robe" in n or "wizard hat" in n:
            return ({"burst": 2.2, "def_dr": 2.2, "synergy": 2.0}, "Karma zırh parçası: tam set bonusuna gerek kalmadan daha yüksek ham stat")
        if "helmet" in n or "mask" in n or "headgear" in n or "greaves" in n or "pants" in n or "leggings" in n:
            return ({"def_dr": 2.4, "burst": 1.6, "synergy": 1.6}, "Karma zırh parçası: yüksek savunma ve sınıf kritik/hasar katkısı")
        if "styx" in n:
            return ({"burst": 2.4, "def_dr": 3.2, "sustain": 2.6, "synergy": 3.8, "mobility": 1.2}, "Graze/tırpan kalkanı, +%35 hasar, +%30 crit ve `Styx Gazer` sinerjisi")
        if "eridanus" in n:
            return ({"burst": 2.8, "homing": 1.8, "def_dr": 2.6, "synergy": 4.0, "sustain": 1.4}, "10 sn'de bir dönen 4-sınıf kutsamasıyla dev Multiclass burst çarpanı")
        if "gaia" in n:
            return ({"burst": 2.2, "debuff": 2.5, "def_dr": 2.6, "synergy": 3.8}, "All-Class statlarıyla Moon Lord `Nullification Curse` rotasyonunu taşır")
        if "hallowed" in n:
            return ({"def_dr": 3.6, "sustain": 2.8, "mobility": 1.4, "synergy": 2.2}, "1.4 `Holy Protection` (30 sn CD dodge) ile ölümcül darbeleri sıfırlar")
        if "nekomi" in n:
            return ({"burst": 2.0, "def_dr": 2.2, "sustain": 2.8, "synergy": 3.4}, "Graze enerjisiyle can yenileme ve patlama hasarı sağlayan Multiclass set")
        if "beetle" in n or "solar" in n or "turtle" in n or "molten" in n or "titanium" in n:
            return ({"def_dr": 4.5, "sustain": 1.8, "burst": 1.6, "synergy": 1.8}, "Yüksek taban Defense / DR bariyeri ile Hits-To-Die (EHP) çekirdeği")
        return ({"def_dr": 3.0, "burst": 2.2, "sustain": 1.4, "synergy": 2.0}, "Sınıf hasar/kritik bonusu ve aşama savunma tabanı")

    # Accessories / Enchantments / Forces / Souls
    if "wizard enchantment" in n:
        return ({"synergy": 5.0, "burst": 2.6, "pierce": 1.6, "homing": 1.4}, "Alt slottaki Enchantment'ı Post-ML Force seviyesine çıkararak dev çarpan sağlar")
    if "abominable wand" in n:
        return ({"sustain": 5.2, "burst": 2.4, "debuff": 2.6, "synergy": 3.6}, "1 HP Cheat-Death dirilme + Graze tavanını `1.30x` yapar (`Mutant` için zorunlu)")
    if "sparkling adoration" in n:
        return ({"burst": 2.8, "sustain": 2.4, "synergy": 3.4, "debuff": 1.2}, "Graze ile `1.25x` çarpımsal hasar ve can çalan kalpler üretir")
    if "betsy's heart" in n:
        return ({"mobility": 4.8, "debuff": 2.8, "sustain": 1.6, "synergy": 2.6}, "Her yöne i-frame Fireball Dash + düşmana -40 Def (`Betsy's Curse`) uygular")
    if "heart of the master" in n:
        return ({"mobility": 3.8, "burst": 2.2, "debuff": 3.0, "def_dr": 2.2, "synergy": 3.4}, "`Betsy's Heart` dash + `Precision Seal` + +%20 hasar + event bağışıklıkları")
    if "chalice of the moon" in n:
        return ({"mobility": 3.0, "debuff": 3.8, "sustain": 2.6, "def_dr": 2.4, "synergy": 3.4}, "Neredeyse tüm vanilla buff'lar, +%100 uçuş, yerçekimi ve debuff bağışıklığı")
    if "soul of the universe" in n:
        return ({"burst": 4.4, "pierce": 2.6, "homing": 2.6, "synergy": 3.6}, "4 Class Soul birleşimiyle tüm sınıflarda nihai hasar/kritik/hız çarpanı")
    if "soul of dimensions" in n:
        return ({"mobility": 5.0, "def_dr": 3.2, "sustain": 2.4, "debuff": 2.4, "synergy": 3.0}, "Tek slotta sınırsız uçuş, anında durma, dash ve Colossus savunma paketi")
    if "soul of terraria" in n:
        return ({"synergy": 4.6, "burst": 2.4, "def_dr": 2.4, "sustain": 2.6, "pierce": 1.8}, "9 Force'un tamamını tek slotta birleştirir (stat + pasif zirvesi)")
    if "soul of the master" in n:
        return ({"def_dr": 3.4, "debuff": 4.2, "sustain": 3.2, "mobility": 2.8, "synergy": 3.6}, "7 Eternity kombosunu tek slotta toplar: ağır DR, dash ve tam debuff kalkanı")
    if "force of spirit" in n or "spectre enchantment" in n or "fossil enchantment" in n:
        return ({"sustain": 4.4, "synergy": 2.8, "def_dr": 1.4}, "Ölümcül darbede dirilme (Revive) + ruh/kemik iyileştirmesi")
    if "force of life" in n or "beetle enchantment" in n or "titanium enchantment" in n:
        return ({"def_dr": 4.0, "mobility": 2.0, "sustain": 2.2, "synergy": 2.6}, "Yüksek DR katmanı + kanat uçuşu / hasar azaltma kalesi")
    if "force of earth" in n or "adamantite enchantment" in n or "terra force" in n or "tin enchantment" in n:
        return ({"burst": 3.2, "pierce": 2.0, "synergy": 3.4, "def_dr": 1.4}, "Atış hızı / %90+ kritik rampası ile saf DPS ölçekleme motoru")
    if "force of death" in n or "force of nature" in n or "force of cosmos" in n or "force of will" in n or "force of timber" in n:
        return ({"burst": 3.0, "homing": 2.4, "mobility": 2.0, "synergy": 3.4}, "Force-seviyesi çoklu pasif saldırı, debuff ve stat sinerjisi")
    if any(k in n for k in ("wings", "starboard", "soaring insignia", "boots", "shield of cthulhu", "deer sinew", "oxygen tank", "ninja gear", "cloud in a bottle", "jungle enchantment")):
        return ({"mobility": 4.5, "def_dr": 1.0, "synergy": 1.4}, "Dikey/yatay kaçış hızı, uçuş süresi ve dash i-frame temel mobilitesi")
    if any(k in n for k in ("dubious", "bionomic", "pure heart", "galactic globe", "supreme deathbringer", "reinforced plating", "bezoar", "worm scarf", "brain of confusion", "ground stick", "slimy shield", "necromantic brew", "queen's stinger")):
        return ({"def_dr": 2.8, "debuff": 3.6, "sustain": 2.2, "mobility": 1.4, "synergy": 2.6}, "Çoklu debuff bağışıklığı, DR/Defense ve slot konsolidasyonu")
    if any(k in n for k in ("essence", "emblem", "lump of flesh", "mutant antibodies", "bee enchantment", "molten enchantment", "spooky enchantment", "shroomite enchantment", "forbidden enchantment", "ninja enchantment", "gladiator enchantment", "tungsten enchantment", "cactus enchantment", "boreal")):
        return ({"burst": 2.8, "pierce": 1.8, "homing": 1.8, "synergy": 2.6}, "Doğrudan sınıf/mermi hasar, kritik ve pasif DPS çarpanı")
    return ({"sustain": 2.4, "def_dr": 2.0, "synergy": 2.2, "debuff": 1.6}, "Dengeli hayatta kalma ve yapısal slot desteği")


SUSTAIN_ITEMS = {
    "Band of Regeneration", "Charm of Myths", "Philosopher's Stone",
    "Fossil Enchantment", "Crimson Enchantment", "Hallowed Enchantment",
    "Spectre Enchantment", "Abominable Wand", "Magical Bulb", "Gutted Heart",
    "Accursed Ankh", "Pumpkin Enchantment", "Honey Comb", "Sweetheart Necklace",
    "Mana Cloak", "Celestial Cuffs", "Shiny Stone",
}

DASH_ITEMS = {
    "Shield of Cthulhu", "Deer Sinew", "Tabi", "Master Ninja Gear",
    "Betsy's Heart", "The Queen's Stinger", "Necromantic Brew",
    "Climbing Claws", "Shoe Spikes", "Tiger Climbing Gear",
}

BOOTS_ITEMS = {
    "Hermes Boots", "Flurry Boots", "Sailfish Boots", "Dunerider Boots",
    "Spectre Boots", "Lightning Boots", "Frostspark Boots", "Terraspark Boots",
    "Hermes/Spectre Boots", "Lightning/Frostspark Boots", "Terraspark/Zephyr Boots",
    "Amphibian Boots", "Zephyr Boots", "Aeolus Boots", "Magiluminescence", "Supersonic Soul",
}

WINGS_JUMP_ITEMS = {
    "Cloud in a Bottle", "Blizzard in a Bottle", "Sandstorm in a Bottle", "Tsunami in a Bottle",
    "Shiny Red Balloon", "Bundle of Horseshoe Balloons", "Fledgling Wings", "Gelic Wings",
    "Fairy Wings", "Harpy Wings", "Frozen Wings", "Flame Wings", "Butterfly Wings",
    "Spooky Wings", "Festive Wings", "Betsy's Wings", "Fishron Wings", "Empress Wings",
    "Fairy/Frozen Wings", "Gelic/Frozen Wings", "Gelic/Butterfly Wings", "Butterfly/Flame Wings",
    "Steampunk/Spooky Wings", "Fishron/Empress Wings", "Empress/Fishron Wings",
    "Hoverboard", "Celestial Starboard", "Soaring Insignia", "Flight Mastery Soul", "Rusted Oxygen Tank",
}

DEFENSE_ITEMS = {
    "Shackle", "Lucky Horseshoe", "Cobalt Shield", "Obsidian Shield", "Ankh Shield", "Worm Scarf",
    "Brain of Confusion", "Cross Necklace", "Star Veil", "Frozen Shield", "Hero Shield",
    "Paladin's Shield", "Reinforced Plating", "Colossus Soul", "Slimy Shield",
    "Bionomic Cluster", "Dubious Circuitry", "Pure Heart", "Lihzahrd Treasure Box",
    "Bezoar", "Remote Control", "Heart of the Master", "Chalice of the Moon",
    "Galactic Globe", "Supreme Deathbringer Fairy",
}

DEBUFF_WEAPONS = {"Golden Shower", "Betsy's Wrath", "Flask of Ichor", "Cursed Flames", "Clinger Staff"}
SENTRY_WEAPONS = {
    "Houndius Shootius", "Nimbus Rod", "Ballista Rod", "Ballista Cane", "Ballista Staff",
    "Lightning Aura Staff", "Queen Spider Staff", "Staff of the Frost Hydra",
    "Lunar Portal Staff", "Rainbow Crystal Staff", "Spiky Ball",
}

MELEE_WEAPONS = {
    "Platinum Broadsword", "Mace", "Blade of Grass", "Starfury", "Ice Blade", "Ice Boomerang",
    "Enchanted Sword", "Leash of Cthulhu", "Ball O' Hurt", "The Rotted Fork", "Volcano",
    "Amazon", "Night's Edge", "Sunfury", "Dark Lance", "Shadowflame Knife", "Drippler Crippler",
    "Bananarang", "Light Disc", "True Night's Edge", "True Excalibur", "Twinrangs",
    "Terra Blade", "The Dicer", "The Blender", "Influx Waver", "Possessed Hatchet",
    "Vampire Knives", "Daybreak", "Solar Eruption", "Star Wrath", "Zenith",
    "Bladetongue", "Slime Kingslasher", "Muramasa",
}

RANGED_WEAPONS = {
    "Platinum/Gold Bow", "Platinum Bow", "Demon/Tendon Bow", "Tendon/Demon Bow", "Tendon Bow",
    "Boomstick", "Minishark", "Musket", "Star Cannon", "The Bee's Knees", "Beenades",
    "Hellwing Bow", "Molten Fury", "Phoenix Blaster", "Quad-Barrel Shotgun",
    "Dart Rifle/Pistol", "Dart Rifle", "Daedalus Stormbow", "Onyx Blaster", "Shadowflame Bow",
    "Super Star Shooter", "Megashark", "Uzi", "Chlorophyte Shotbow", "Snowman Cannon",
    "Chain Gun", "Electrosphere Launcher", "Piranha Gun", "Tsunami", "Eventide", "Aerial Bane",
    "Vortex Beater", "Phantasm", "S.D.M.G.", "Dragon's Breath", "Gemini Glaives", "Toxikarp",
}

MAGIC_WEAPONS = {
    "Diamond Staff", "Ruby Staff", "Emerald Staff", "Thunder Zapper", "Vilethorn", "Space Gun",
    "Demon Scythe", "Water Bolt", "Bee Gun", "Flamelash", "Sky Fracture", "Crystal Serpent",
    "Meteor Staff", "Refractor Blaster", "Shadowflame Hex Doll", "Tome of Infinite Wisdom",
    "Venom Staff", "Razorpine", "Laser Machinegun", "Razorblade Typhoon", "Nightglow",
    "Nebula Blaze", "Nebula Arcanum", "Last Prism", "Lunar Flare", "Styx Gazer",
}


def infer_sub_role(name: str, slot: str) -> str:
    """Deterministic sub-role classifier for Role-Matched Alternatives (#91)."""
    if slot == "armor":
        return "armor"
    if slot == "support":
        if name in DEBUFF_WEAPONS:
            return "support_debuff"
        if name in WHIP_ITEMS or name == "Leather Whip":
            return "support_whip"
        if name in SENTRY_WEAPONS:
            return "support_sentry"
        return "support_minion"
    if slot == "weapon":
        if name in WHIP_ITEMS or name == "Leather Whip" or name.endswith("Staff") and name not in MAGIC_WEAPONS:
            return "weapon_summon"
        if name in MELEE_WEAPONS:
            return "weapon_melee"
        if name in RANGED_WEAPONS:
            return "weapon_ranged"
        if name in MAGIC_WEAPONS:
            return "weapon_magic"
        return "weapon_melee"
    # slot == "accessory"
    if name in BOOTS_ITEMS:
        return "boots"
    if name in WINGS_JUMP_ITEMS:
        return "wings_jump"
    if name in DASH_ITEMS:
        return "dash"
    if name in SUSTAIN_ITEMS:
        return "sustain"
    if name in DEFENSE_ITEMS:
        return "defense"
    if name.startswith("Force of ") or name == "Terra Force":
        return "force"
    if name.startswith("Soul of ") or name.endswith("Soul"):
        return "soul"
    if name.endswith("Enchantment"):
        return "enchantment"
    return "offense_acc"


# Strictly progression-gated Role-Matched Pools: (item_name, min_boss_order, delta, turkish_note)
ROLE_ALT_POOLS: Dict[str, List[Tuple[str, int, float, str]]] = {
    "boots": [
        ("Flurry Boots", 1, -0.4, "Kar sandığı eşdeğeri: aynı koşu hızı bonusu"),
        ("Sailfish Boots", 1, -0.4, "Balıkçılık sandığı eşdeğeri: aynı koşu hızı"),
        ("Dunerider Boots", 1, -0.3, "Çöl sandığı botu; kumda ekstra yüksek hız"),
        ("Magiluminescence", 1, -0.9, "Hızlı ivmelenme ve dönüş çevikliği takası"),
        ("Amphibian Boots", 1, -0.6, "Dikey zıplama/uçuş çıkış hızı + koşu hızı"),
        ("Spectre Boots", 4, -0.8, "Roket uçuşlu erken yükseltme botu"),
        ("Lightning Boots", 7, -0.7, "Yüksek yatay koşu hızı + roket uçuşu"),
        ("Terraspark Boots", 8, -0.5, "Lav/buz yürüyüşlü nihai Pre-HM botu"),
        ("Zephyr Boots", 11, -0.4, "Fargo çoklu zıplama + yüksek hız botu"),
        ("Aeolus Boots", 17, -0.3, "Post-3-Mech en üst düzey hız + dikey ivmelenme botu"),
        ("Supersonic Soul", 35, -0.8, "Anında durma ve maksimum yer hızı ruhu"),
    ],
    "wings_jump": [
        ("Cloud in a Bottle", 1, -1.2, "Temel çift zıplama mobilite alternatifi"),
        ("Blizzard in a Bottle", 1, -0.8, "Kar biyomu daha yüksek çift zıplama takası"),
        ("Tsunami in a Bottle", 1, -1.0, "Balıkçılık sandığı çift zıplama alternatifi"),
        ("Sandstorm in a Bottle", 1, -0.5, "En uzun dikey çift zıplama süresi"),
        ("Shiny Red Balloon", 1, -1.1, "Zıplama yüksekliğini ciddi artıran balon"),
        ("Fledgling Wings", 1, -0.6, "Erken süzülme ve düşme hasarı bağışıklığı"),
        ("Bundle of Horseshoe Balloons", 8, -0.9, "3'lü yüksek zıplama + düşme bağışıklığı"),
        ("Fairy Wings", 12, -1.2, "Kolay craftlanan erken HM kanat alternatifi"),
        ("Harpy Wings", 12, -1.0, "Erken HM dengeli uçuş süresi kanadı"),
        ("Frozen Wings", 12, -0.8, "Kar fırtınasından yüksek erken HM kanadı"),
        ("Gelic Wings", 13, -0.7, "Queen Slime kanadı + yerleşik çift zıplama"),
        ("Butterfly Wings", 17, -0.9, "Orta HM yüksek uçuş süresi kanadı"),
        ("Flame Wings", 17, -0.8, "Orta HM yüksek dikey hız kanadı"),
        ("Spooky Wings", 19, -0.7, "Post-Plantera yüksek yatay/dikey hız kanadı"),
        ("Festive Wings", 19, -0.8, "Frost Moon yüksek uçuş kanadı"),
        ("Betsy's Wings", 21, -0.5, "Yatay hover (süzülme) ile üst düzey kaçış kanadı"),
        ("Fishron Wings", 22, -0.6, "Yüksek çıkış hızı ve sıvı içi hız kanadı"),
        ("Empress Wings", 23, -0.5, "Aşırı yüksek dikey ivmelenme kanadı"),
        ("Soaring Insignia", 23, -0.7, "Sınırsız uçuş süresi + yüksek hava ivmesi"),
        ("Celestial Starboard", 25, -0.4, "Post-ML en hızlı yatay hover kanadı"),
        ("Flight Mastery Soul", 35, -0.9, "Sınırsız uçuş ve hava kontrolü ruhu"),
    ],
    "dash": [
        ("Climbing Claws", 1, -2.0, "Erken aşama duvar tutunma ve dikey kaçış mobilitesi"),
        ("Shoe Spikes", 1, -2.0, "Erken aşama duvar kayma ve hızlı pozisyon değiştirme"),
        ("Tiger Climbing Gear", 4, -1.6, "Duvar tırmanma ve erken kaçış hareketliliği (Master Ninja Gear parçası)"),
        ("Shield of Cthulhu", 4, -1.2, "Temas i-frame'li klasik yatay dash"),
        ("The Queen's Stinger", 8, -1.1, "İmlece doğru her yöne ofansif dash"),
        ("Necromantic Brew", 9, -1.0, "%30 hızlı roll-dash + dash'te %15 DR"),
        ("Tabi", 19, -1.3, "Post-Plantera saf uzun mesafe yatay dash"),
        ("Master Ninja Gear", 19, -0.9, "Uzun yatay dash + %10 pasif RNG dodge"),
        ("Betsy's Heart", 21, -0.5, "Her yöne i-frame Fireball Dash + -40 Def"),
    ],
    "defense": [
        ("Shackle", 1, -2.0, "En erken temel +1/+5 (Warding) savunma aksesuarı"),
        ("Lucky Horseshoe", 1, -1.7, "Gökyüzü adası düşme hasarı bağışıklığı ve erken Warding slotu"),
        ("Bezoar", 1, -1.6, "Underground Jungle erken zehir bağışıklığı savunma sigortası"),
        ("Slimy Shield", 3, -1.4, "+2 Def, fast-fall ve Slimed bağışıklığı"),
        ("Worm Scarf", 7, -0.9, "Her aşamada güvenilir %17 düz DR"),
        ("Brain of Confusion", 7, -1.1, "1/6 RNG dodge + crit buff (dodge-yasaklı bosslar hariç)"),
        ("Cobalt Shield", 9, -1.7, "Knockback bağışıklığı ve +1 Def"),
        ("Obsidian Shield", 9, -1.4, "Knockback + ateş bloğu bağışıklığı ve +2 Def"),
        ("Cross Necklace", 12, -1.3, "Hasar sonrası dokunulmazlık (i-frame) süresini 2x yapar"),
        ("Star Veil", 12, -1.1, "2x i-frame + hasarda yıldız yağmuru"),
        ("Ankh Shield", 12, -1.2, "+4 Def, knockback ve vanilla debuff bağışıklığı"),
        ("Pure Heart", 13, -1.0, "+%10 Max HP, biyom bağışıklığı ve mermi bloklayan Creeper"),
        ("Reinforced Plating", 16, -0.9, "+15 Defense, %5 DR ve Defenseless bağışıklığı"),
        ("Dubious Circuitry", 17, -0.8, "Mech kombo Defense/DR ve elektrik/lazer kalkanı"),
        ("Bionomic Cluster", 17, -0.9, "Geniş HM debuff bağışıklığı ve savunma paketi"),
        ("Paladin's Shield", 19, -1.3, "+6 Defense yüksek zırh kalkanı"),
        ("Frozen Shield", 19, -0.8, "+6 Def ve %50 HP altında +%25 DR"),
        ("Hero Shield", 19, -1.1, "+10 Defense yüksek düz zırh kalkanı"),
        ("Galactic Globe", 24, -0.9, "Plantera + Golem + Lunar Pillar savunma kombosu"),
        ("Colossus Soul", 35, -1.1, "Yüksek HP, DR ve tam vanilla debuff kalkanı"),
    ],
    "sustain": [
        ("Band of Regeneration", 1, -1.5, "Sürekli +1.0 HP/s pasif can yenileme"),
        ("Pumpkin Enchantment", 1, -1.4, "Yerde büyüyen 25 HP iyileştirme balkabakları"),
        ("Fossil Enchantment", 7, -1.1, "50 HP dirilme (revive) + 20 HP kemik iyileştirmesi"),
        ("Crimson Enchantment", 7, -1.0, "Hasar sonrası 7 sn'de alınan hasarın %50'sini geri iyileştirir"),
        ("Honey Comb", 8, -1.6, "Hasar alınca Honey (+1 HP/s) regen buff'ı"),
        ("Sweetheart Necklace", 8, -1.4, "Hasarda Honey regen + hareket hızı patlaması"),
        ("Philosopher's Stone", 12, -1.3, "İksir bekleme süresini 60s → 45s indirir"),
        ("Charm of Myths", 12, -0.9, "+1.0 HP/s regen + 45s kısa iksir CD"),
        ("Hallowed Enchantment", 15, -1.0, "İksir iyileştirmesini +%40 artırır + mermi iten şok dalgası"),
        ("Spectre Enchantment", 19, -0.7, "100 HP dirilme + 5 sn dokunulmaz hayalet"),
        ("Magical Bulb", 19, -1.1, "Işığa göre regen + aktif Magical Cleanse"),
        ("Abominable Wand", 35, -0.5, "1 HP Cheat-Death + 1.30x Graze + Abominable Fang bağışıklığı"),
    ],
    "offense_acc": [
        ("Shark Tooth Necklace", 1, -1.4, "+5 Armor Penetration (+2.5 düz hasar/vuruş)"),
        ("Feral Claws", 1, -1.5, "+%12 Melee/Whip saldırı hızı ve autoswing"),
        ("Celestial Magnet", 1, -1.6, "Magic için geniş mana yıldızı çekim menzili"),
        ("Stinger Necklace", 7, -1.2, "+5 Armor Pen + hasarda Honey buff"),
        ("Hive Pack", 8, -1.0, "Arı silahları ve Bee Enchantment hasar çarpanı"),
        ("Pygmy Necklace", 8, -1.3, "+1 ekstra minyon slotu"),
        ("Warrior Emblem", 12, -1.1, "+%15 Melee hasar artışı"),
        ("Ranger Emblem", 12, -1.1, "+%15 Ranged hasar artışı"),
        ("Sorcerer Emblem", 12, -1.1, "+%15 Magic hasar artışı"),
        ("Summoner Emblem", 12, -1.1, "+%15 Summon hasar artışı"),
        ("Power Glove", 12, -1.2, "+%12 Melee hız ve knockback"),
        ("Magic Quiver", 12, -1.1, "Yaylar için +%10 hasar ve yüksek ok hızı"),
        ("Avenger Emblem", 15, -1.0, "Tüm sınıflara +%12 hasar artışı"),
        ("Mechanical Glove", 15, -1.0, "+%12 Melee hasar & +%12 hız"),
        ("Celestial Emblem", 15, -1.0, "+%15 Magic hasar ve geniş mana çekimi"),
        ("Fire Gauntlet", 19, -0.9, "+%12 Melee hasar/hız + Hellfire DoT"),
        ("Sniper Scope", 19, -0.9, "+%10 Ranged hasar & +%10 kritik"),
        ("Recon Scope", 19, -0.9, "+%10 Ranged hasar & +%10 kritik + düşük aggro"),
        ("Papyrus Scarab", 19, -0.9, "+1 minyon slotu ve +%15 Summon hasarı"),
        ("Necromantic Scroll", 19, -1.1, "+1 minyon slotu ve +%10 Summon hasarı"),
        ("Molten Quiver", 15, -1.0, "Yaylara +%10 hasar + Hellfire ok dönüşümü"),
        ("Destroyer Emblem", 20, -0.8, "Tüm sınıflara +%10 hasar & +%8 kritik"),
        ("Celestial Shell", 20, -0.7, "All-stat hasar, kritik, hız, defans ve regen"),
        ("Mutant Antibodies", 22, -0.7, "+%20 tüm hasar ve güçlendirilmiş Shrimpy Truffle"),
        ("Precision Seal", 23, -0.8, "1x1 küçük hitbox ile bullet-hell mikro-dodge"),
    ],
    "enchantment": [
        ("Boreal Wood Enchantment", 1, -1.3, "Saldırılarda ekstra 3 güdümlü kartopu DPS'i"),
        ("Cactus Enchantment", 1, -1.2, "8 yöne kaktüs iğnesi AoE temizliği"),
        ("Copper Enchantment", 1, -1.4, "Kritiklerde 5 hedefe seken zincir yıldırım"),
        ("Tin Enchantment", 1, -1.3, "Hasar almadan yükselen kritik şansı rampası"),
        ("Silver Enchantment", 1, -1.1, "0.33s Parry (100 blok + Striking Moment 4x vuruş)"),
        ("Tungsten Enchantment", 1, -1.2, "+%50 silah boyutu ve periyodik şok dalgası"),
        ("Gladiator Enchantment", 1, -1.1, "+%8 hasar sancağı ve mızrak yağmuru"),
        ("Lead Enchantment", 1, -1.5, "DoT azaltma ve sıçrayan Lead Poisoning"),
        ("Ninja Enchantment", 3, -1.2, "2x mermi hızı ve +%20'ye kadar kritik şansı"),
        ("Molten Enchantment", 7, -1.0, "Yakın düşmanlara 1.2x (+%20) Inferno hasar aurası"),
        ("Bee Enchantment", 8, -1.1, "Arıların %50 şansla delici Mega Bee çıkması"),
        ("Necro Enchantment", 9, -1.2, "Boss her %10 HP kaybettiğinde ölçekli mini-guardian"),
        ("Palladium Enchantment", 12, -1.2, "Vuruşta Rapid Healing + 80 HP'de güdümlü küre"),
        ("Mythril Enchantment", 12, -1.1, "+%15 saldırı hızı (hasarda geçici sıfırlanır)"),
        ("Adamantite Enchantment", 12, -0.9, "+%30'a kadar dinamik atış hızı rampası"),
        ("Titanium Enchantment", 12, -1.0, "20 shard'da %10–%30 DR ve debuff direnci"),
        ("Frost Enchantment", 12, -1.2, "Saldırılara buz mermisi ve Frostburn ekler"),
        ("Forbidden Enchantment", 12, -1.1, "İçinden geçen mermilere 1.2x–1.4x hasar veren hortum"),
        ("Chlorophyte Enchantment", 17, -1.1, "5 adet otomatik ateş eden yaprak kristali"),
        ("Turtle Enchantment", 17, -1.2, "%100 diken yansıtma ve hareketsiz %90 DR kabuk"),
        ("Shroomite Enchantment", 19, -1.0, "Mantarla +%20 hasar/crit + delici bulut"),
        ("Spooky Enchantment", 19, -0.9, "Minyonların periyodik tırpan fırlatması"),
        ("Beetle Enchantment", 20, -0.8, "Böcek DR katmanı + +%50 kanat uçuş süresi"),
        ("Valhalla Knight Enchantment", 20, -1.1, "Binekte +15 Def, dash ve +%15 iyileşme"),
    ],
    "force": [
        ("Force of Timber", 26, -1.6, "Tüm odun & kaktüs Enchantment'ları Force seviyesinde"),
        ("Terra Force", 27, -1.1, "Force-seviyesi Tin crit + Silver Parry + Tungsten"),
        ("Force of Earth", 27, -1.0, "Titanium DR + Palladium heal + Adamantite hız"),
        ("Force of Nature", 27, -1.1, "Molten 1.2x+ aura + Crimson + Chlorophyte + Shroomite"),
        ("Force of Life", 27, -1.0, "Beetle Seviye 3 DR + Turtle kabuk + Pumpkin + Bee"),
        ("Force of Death", 27, -1.0, "Spooky tırpan + Necro guardian + gölge dash"),
        ("Force of Spirit", 27, -0.9, "Spectre/Fossil dirilme + Forbidden 1.4x + Hallowed"),
        ("Force of Will", 27, -1.2, "Gladiator sancak + Valhalla + Gold dokunulmazlık"),
        ("Force of Cosmos", 28, -0.8, "4 Celestial Pillar + Meteor kozmik pasifleri"),
    ],
    "soul": [
        ("Berserker's Soul", 35, -2.2, "Nihai Melee hız, boyut, hasar ve kritik ruhu"),
        ("Sniper's Soul", 35, -2.3, "Nihai Ranged hasar, kritik ve mermi hızı ruhu"),
        ("Arch Wizard's Soul", 35, -2.4, "Nihai Magic hasar, kritik ve mana yenileme ruhu"),
        ("Conjurist's Soul", 35, -2.3, "Nihai Summon slot, kamçı hızı ve minyon hasarı ruhu"),
        ("Colossus Soul", 35, -2.1, "Nihai savunma, +HP, DR ve debuff bağışıklığı ruhu"),
        ("Supersonic Soul", 35, -2.4, "Nihai yer hızı, anında durma ve dash ruhu"),
        ("Flight Mastery Soul", 35, -2.2, "Sınırsız uçuş ve en yüksek hava ivmesi ruhu"),
    ],
    "weapon_melee": [
        ("Ice Boomerang", 1, -1.8, "Erken güvenli menzilli bumerang"),
        ("Enchanted Sword", 1, -1.5, "Erken ışın atan menzilli kılıç"),
        ("Starfury", 1, -1.4, "Duvar aşan gökyüzü yıldızı saldırısı"),
        ("Blade of Grass", 1, -1.6, "Geniş zehirli kılıç salınımı"),
        ("Leash of Cthulhu", 4, -1.4, "Post-EoC güçlü menzilli flail"),
        ("Volcano", 7, -1.3, "Geniş patlayıcı Hellstone kılıcı"),
        ("Sunfury", 9, -1.5, "Yüksek hasarlı güvenli menzilli flail"),
        ("Night's Edge", 9, -1.1, "1.4.4 rework dev alan çoklu vuruş kılıcı"),
        ("Shadowflame Knife", 12, -1.2, "Hızlı seken DoT'lu menzilli bıçak"),
        ("Drippler Crippler", 12, -1.4, "Yüksek hasarlı delici Blood Moon flail'i"),
        ("Bananarang", 12, -1.3, "Yüksek tek hedef hızlı bumerang"),
        ("True Excalibur", 17, -1.2, "Dev yakın alan kılıç dalgası"),
        ("True Night's Edge", 17, -1.1, "Dönen delici karanlık kılıç halkası"),
        ("Terra Blade", 18, -0.9, "Geniş sınırsız delici enerji dalgaları"),
        ("Influx Waver", 20, -1.2, "Tek hedefe çoklu vuran Martian kılıcı"),
        ("Solar Eruption", 24, -1.3, "Duvar delen yüksek alan melee silahı"),
        ("Daybreak", 24, -1.1, "Yüksek tek hedef yapışan mızrak"),
        ("Zenith", 25, -0.9, "Duvar delen ekran boyu çoklu vuruş"),
        ("The Blender", 35, -0.8, "Post-Abom yüksek yakın/orta DPS silahı"),
    ],
    "weapon_ranged": [
        ("Musket", 1, -2.0, "Yüksek tek vuruş hasarlı erken tüfek"),
        ("Minishark", 1, -1.6, "Yüksek atış hızlı kesintisiz baskı"),
        ("Boomstick", 1, -1.4, "Yakın/orta mesafe yüksek pompalı burst"),
        ("Tendon/Demon Bow", 1, -1.5, "Jester/Frostburn okla güçlü erken yay"),
        ("Molten Fury", 7, -1.4, "Ateş okuna çeviren yüksek hasarlı yay"),
        ("Star Cannon", 7, -1.2, "Devasa delici düz yıldız burst DPS"),
        ("The Bee's Knees", 8, -1.1, "Homing arı sürüsü çıkaran yay"),
        ("Phoenix Blaster", 9, -1.5, "Hızlı ve yüksek isabetli tabanca"),
        ("Hellwing Bow", 9, -1.2, "Sınırsız delici yarasa okları"),
        ("Onyx Blaster", 12, -1.4, "Yüksek patlayıcı tek hedef pompalı"),
        ("Dart Rifle/Pistol", 12, -1.2, "Ichor/Crystal dart ile esnek menzil"),
        ("Daedalus Stormbow", 12, -1.1, "Açık alanda dev gökyüzü ok yağmuru"),
        ("Megashark", 15, -1.1, "Yüksek atış hızlı güvenilir makineli"),
        ("Super Star Shooter", 15, -1.0, "Aşırı yüksek delici yıldız burst"),
        ("Chlorophyte Shotbow", 17, -1.2, "Çoklu ok fırlatan yüksek burst yay"),
        ("Chain Gun", 19, -1.2, "Chlorophyte mermiyle aşırı atış hızı"),
        ("Snowman Cannon", 19, -1.1, "Homing patlayıcı roket fırlatıcı"),
        ("Tsunami", 22, -1.0, "5'li ok salvosu ile dev tek hedef burst"),
        ("Eventide", 23, -1.1, "Delici gökkuşağı oku burst yayı"),
        ("Vortex Beater", 24, -1.2, "Homing roket destekli hızlı tüfek"),
        ("Phantasm", 24, -0.9, "En yüksek tek hedef ok burst DPS"),
        ("S.D.M.G.", 25, -0.9, "Post-ML en yüksek hız/isabetli tüfek"),
        ("Dragon's Breath", 25, -0.8, "Agresif Fargo homing yüksek hızlı silah"),
    ],
    "weapon_magic": [
        ("Emerald Staff", 1, -2.0, "Erken erişilebilir delici taş asa"),
        ("Ruby Staff", 1, -1.6, "Yüksek hasarlı erken taş asa"),
        ("Diamond Staff", 1, -1.3, "En güçlü erken delici taş asa"),
        ("Vilethorn", 1, -1.7, "Duvar delen çoklu vuruş erken büyü"),
        ("Space Gun", 4, -1.5, "Hızlı düz lazer; düşük mana maliyeti"),
        ("Demon Scythe", 5, -1.1, "Yüksek hasarlı delici tırpan büyüsü"),
        ("Bee Gun", 8, -1.5, "Güdümlü arı sürüsü (Hive Pack ile güçlü)"),
        ("Water Bolt", 9, -1.4, "Duvarlardan seken güvenli alan büyüsü"),
        ("Flamelash", 9, -1.3, "İmleç takipli patlayıcı ateş topu"),
        ("Crystal Serpent", 12, -1.3, "Seken kristal parçacıklı erken HM asa"),
        ("Sky Fracture", 12, -1.2, "Yüksek kritikli 3'lü ışık kılıcı büyüsü"),
        ("Meteor Staff", 12, -1.4, "Gökten düşen alan hasarlı meteorlar"),
        ("Shadowflame Hex Doll", 12, -1.5, "Yakın/orta menzil çoklu gölge dokunacı"),
        ("Refractor Blaster", 16, -1.1, "Yüksek tek hedef çoklu lazer topu"),
        ("Razorpine", 19, -1.0, "Aşırı yüksek tek hedef burst çam iğnesi"),
        ("Laser Machinegun", 20, -1.2, "Sürekli hızlanan lazer ışını"),
        ("Razorblade Typhoon", 22, -0.9, "Aşırı hızlı homing/delici su halkaları"),
        ("Nightglow", 23, -1.2, "Güdümlü 4'lü prizmatik fener büyüsü"),
        ("Nebula Blaze", 24, -1.0, "Yüksek kritikli homing enerji yumruğu"),
        ("Lunar Flare", 25, -1.1, "Duvar delen gökyüzü lazer yağmuru"),
        ("Last Prism", 25, -0.8, "Devasa sürekli odaklanmış ışın DPS"),
    ],
    "weapon_summon": [
        ("Leather Whip", 1, -2.2, "Zoologist'ten alınan en erken başlangıç kamçısı"),
        ("Snapthorn", 1, -1.3, "Zehirli ve saldırı hızı artıran Jungle kamçısı"),
        ("Spinal Tap", 9, -1.1, "Çoklu hedef delici kemik kamçı"),
        ("Cool Whip", 12, -1.2, "Kar tanesi yardımcı çağıran erken HM kamçı"),
        ("Durendal", 15, -1.0, "Yüksek saldırı hızı buff'lı Hallowed kamçı"),
        ("Morning Star", 19, -1.1, "Minyonlara +%5 kritik tag veren ağır kamçı"),
        ("Dark Harvest", 19, -0.9, "Hız buff'ı ve karanlık enerji patlamalı kamçı"),
        ("Kaleidoscope", 23, -0.7, "Minyonlara +%10 kritik tag veren en iyi kamçı"),
    ],
    "support_minion": [
        ("Finch Staff", 1, -1.5, "En erken bedava 1. minyon slotu"),
        ("Abigail's Flower", 1, -1.1, "Mezar taşından kolay çıkan pasif minyon"),
        ("Flinx Staff", 1, -1.0, "Kar biyomu yüksek temaslı erken minyon"),
        ("Vampire Frog Staff", 1, -0.9, "Blood Moon yüksek yer DPS minyonu"),
        ("Imp Staff", 7, -0.9, "Uçan hedeflere ateş topu atan pasif minyon"),
        ("Hornet Staff", 8, -1.1, "Zehirli iğne atan hızlı Queen Bee minyonu"),
        ("Spider Staff", 12, -1.2, "Erken HM yapışan ve zehirleyen örümcekler"),
        ("Blade Staff", 12, -0.9, "25 Armor Pen ile zırh delen hızlı bıçaklar"),
        ("Sanguine Staff", 12, -0.8, "%100 isabetli dönen yarasa minyonu"),
        ("Optic Staff", 17, -1.0, "Çift mini-Twins (lazer + dash) minyonu"),
        ("Raven Staff", 19, -0.9, "Post-Plantera yüksek temas hasarlı kuzgunlar"),
        ("Xeno Staff", 20, -0.8, "Anlık ışın vuran %100 isabetli UFO minyonu"),
        ("Tempest Staff", 22, -1.1, "Uzaktan mini-köpekbalığı atan Duke minyonu"),
        ("Terraprisma", 23, -0.6, "%100 uptime otonom kılıç minyonu kralı"),
        ("Stardust Cell Staff", 24, -0.9, "Anlık ışınlanan pasif hücre minyonu"),
        ("Stardust Dragon Staff", 24, -0.8, "Delici yüksek tek/çoklu hedef ejderha"),
        ("Staff of Unleashed Ocean", 35, -0.7, "Post-Abom nihai pasif okyanus minyonu"),
    ],
    "support_sentry": [
        ("Spiky Ball", 1, -1.6, "Yere serilen bedava pasif alan hasarı"),
        ("Houndius Shootius", 10, -1.1, "Deerclops sonrası bedava pasif lazer sentry"),
        ("Ballista Rod", 12, -1.2, "OOA delici mızrak atan pasif sentry"),
        ("Queen Spider Staff", 12, -1.3, "Örümcek yumurtası atan erken HM sentry"),
        ("Nimbus Rod", 12, -1.0, "Üstten kesintisiz yağmur hasarı bırakan bulut"),
        ("Clinger Staff", 12, -1.2, "Cursed Flame duvarı kuran alan kontrol asası"),
        ("Ballista Cane", 17, -1.0, "Tier 2 yüksek hasarlı delici sentry"),
        ("Staff of the Frost Hydra", 19, -1.1, "Dungeon sandığı buz ışını sentry"),
        ("Ballista Staff", 20, -0.9, "Tier 3 en güçlü OOA delici sentry"),
        ("Lightning Aura Staff", 20, -1.0, "Yakın alanı sürekli yakan elektrik çemberi"),
        ("Lunar Portal Staff", 25, -0.8, "Moon Lord sürekli takipçi lazer sentry"),
        ("Rainbow Crystal Staff", 25, -0.9, "Moon Lord patlayıcı kristal sentry"),
    ],
    "support_debuff": [
        ("Flask of Ichor", 12, -1.2, "Melee/Whip vuruşlarına pasif -15 Def Ichor ekler"),
        ("Cursed Flames", 12, -1.5, "Corruption dünyası için sürekli yanma DoT yan silahı"),
        ("Golden Shower", 12, -0.9, "Tüm sınıflarda -15 Def Ichor kıran hızlı yan silah"),
        ("Betsy's Wrath", 21, -0.5, "-40 Def (Betsy's Curse) kıran en güçlü debuff silahı"),
    ],
    "support_whip": [
        ("Leather Whip", 1, -1.8, "En erken temel whip-tag bonusu"),
        ("Snapthorn", 1, -1.1, "+%12 hız buff'ı ve zehirli whip-tag"),
        ("Spinal Tap", 9, -1.0, "Yüksek menzilli kemik whip-tag"),
        ("Cool Whip", 12, -1.1, "Erken HM kar tanesi destekli whip-tag"),
        ("Durendal", 15, -0.9, "+%25 saldırı hızı veren Hallowed whip-tag"),
        ("Morning Star", 19, -1.0, "Minyonlara +%5 kritik şansı ekleyen whip-tag"),
        ("Dark Harvest", 19, -0.8, "Hız buff'ı ve patlama hasarı ekleyen whip-tag"),
        ("Kaleidoscope", 23, -0.6, "Minyonlara +%10 kritik şansı veren en güçlü whip-tag"),
    ],
    "armor": [
        ("Gold Armor", 1, -1.6, "Alternatif dünya madeni temel savunma seti"),
        ("Platinum Armor", 1, -1.2, "20 Def ile güvenli erken savunma seti"),
        ("Gladiator Armor", 1, -1.3, "16 Def + knockback bağışıklığı set bonusu"),
        ("Jungle Armor", 1, -1.4, "17 Def + +%16 büyü kritik ve mana tasarrufu"),
        ("Crimson Armor", 7, -1.2, "+%6 tüm hasar ve hızlı can yenileme"),
        ("Molten Armor", 7, -1.3, "25 Def yüksek Pre-HM düz savunma"),
        ("Obsidian Armor", 7, -1.4, "Whip/Summon odaklı yüksek hız seti"),
        ("Necro Armor", 9, -1.3, "Ranged kritik ve cephane tasarrufu seti"),
        ("Nekomi Armor", 11, -1.1, "Graze enerjili Multiclass hayatta kalma seti"),
        ("Titanium Armor", 12, -1.2, "1.4 Titanium Shards temas bariyeri seti"),
        ("Adamantite Armor", 12, -1.1, "Yüksek ham sınıf hasar ve kritik seti"),
        ("Frost Armor", 12, -1.3, "Melee/Ranged Frostburn hibrit seti"),
        ("Hallowed Armor", 15, -1.0, "30 sn CD Holy Protection dodge seti"),
        ("Chlorophyte Armor", 17, -1.2, "Yüksek DPS + otomatik yaprak kristali"),
        ("Turtle Armor", 17, -1.3, "Yüksek savunma ve %15 DR tank seti"),
        ("Shroomite Armor", 19, -1.1, "Yüksek Ranged hasar ve kritik seti"),
        ("Spectre Armor", 19, -1.1, "Mask hasar / Hood can çalma Magic seti"),
        ("Spooky Armor", 19, -1.1, "Maksimum minyon slotu ve +%25 summon hasarı"),
        ("Beetle Armor", 20, -1.0, "Beetle Shell %45 DR / Scale Mail DPS seti"),
        ("Gaia Armor", 23, -1.0, "All-Class Multiclass stat dengesi"),
        ("Solar Flare Armor", 25, -1.1, "Post-ML en yüksek defans + Solar kalkan"),
        ("Vortex Armor", 25, -1.1, "Post-ML yüksek Ranged hasar ve stealth"),
        ("Nebula Armor", 25, -1.1, "Post-ML Nebula güçlendirici küre seti"),
        ("Stardust Armor", 25, -1.1, "Post-ML maksimum minyon kapasitesi"),
        ("Eridanus Armor", 34, -0.9, "10 sn 4-sınıf Cosmic Blessing rotasyon seti"),
        ("Styx Armor", 35, -0.8, "Graze tırpan kalkanı ve Styx Gazer seti"),
    ],
}


def get_alternatives(name: str, slot: str, boss_order: int, equipped: set) -> List[Dict[str, object]]:
    """Return 1-2 strictly Role-Matched, progression-gated alternatives not already equipped (#91)."""
    sub_role = infer_sub_role(name, slot)
    chosen: List[Dict[str, object]] = []
    seen = set(equipped)
    seen.add(name)

    def role_matches(alt_name: str) -> bool:
        alt_slot = "weapon" if slot in ("weapon", "support") and sub_role.startswith("weapon_") else slot
        alt_role = infer_sub_role(alt_name, alt_slot)
        if alt_role == sub_role:
            return True
        # Boss #26 Champion of Terra is the very first Force unlock (only Force of Timber exists);
        # allow Force -> Enchantment fallback ONLY when no other Force is unlocked yet!
        if sub_role == "force" and boss_order <= 26 and alt_role == "enchantment":
            return True
        return False

    # 1. Check curated SPECIFIC_ALTS first, enforcing strict role match + progression gate + no duplicates!
    for alt_name, min_ord, delta, note in SPECIFIC_ALTS.get(name, []):
        if min_ord <= boss_order and alt_name not in seen and role_matches(alt_name):
            chosen.append({"name": alt_name, "delta": round(delta, 1), "note": note})
            seen.add(alt_name)
        if len(chosen) >= 2:
            return chosen

    # 2. Fill up to 2 from the exact matching ROLE_ALT_POOLS (closest unlocked tier <= boss_order)
    pool = [
        x for x in ROLE_ALT_POOLS.get(sub_role, [])
        if x[1] <= boss_order and x[0] not in seen and not (boss_order == 35 and x[0] == "Betsy's Wrath")
    ]
    pool.sort(key=lambda x: x[1], reverse=True)
    for alt_name, _, delta, note in pool:
        chosen.append({"name": alt_name, "delta": round(delta, 1), "note": note})
        seen.add(alt_name)
        if len(chosen) >= 2:
            return chosen

    # 3. Edge case: Boss #26 Force of Timber (only 1 Force exists at order 26) -> top unlocked Enchantment
    if len(chosen) < 2 and sub_role == "force" and boss_order <= 26:
        ench_pool = [x for x in ROLE_ALT_POOLS["enchantment"] if x[1] <= boss_order and x[0] not in seen]
        ench_pool.sort(key=lambda x: x[1], reverse=True)
        for alt_name, _, delta, note in ench_pool:
            chosen.append({"name": alt_name, "delta": round(delta, 1), "note": note})
            seen.add(alt_name)
            if len(chosen) >= 2:
                break

    return chosen


def _ablate_candidate(cand: sb.CandidateBuild, item_name: str, slot: str, is_mixed_armor: bool) -> sb.CandidateBuild:
    """Return a copy of CandidateBuild with item_name's physical contribution removed for Leave-One-Out Ablation."""
    n = item_name.lower()
    d_def, d_dr, d_dmg, d_crit, d_pen = 0, 0.0, 0.0, 0.0, 0
    d_burst, d_pierce, d_homing, d_mob, d_sust, d_deb, d_syn = 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
    graze = cand.graze_mult
    revive = cand.has_revive
    dodge = cand.dodge

    if slot == "weapon":
        d_burst, d_pierce, d_homing = -2.2, -1.6, -1.5
        d_dmg = -0.18
    elif slot == "support":
        if "betsy's wrath" in n:
            d_pen = -40
            d_deb, d_syn = -1.6, -1.0
        elif "golden shower" in n:
            d_pen = -15
            d_deb, d_syn = -1.2, -0.8
        else:
            d_homing, d_burst, d_syn = -0.9, -0.7, -0.7
    elif slot == "armor":
        frac = 0.36 if is_mixed_armor else 0.72
        d_def = -max(4, int(cand.defense * frac))
        d_dr = -(cand.dr * (0.30 if is_mixed_armor else 0.65))
        d_dmg = -(0.08 if is_mixed_armor else 0.20)
        d_syn = -(0.6 if is_mixed_armor else 1.4)
        if "hallowed armor" in n:
            dodge = 0.0
        if "eridanus armor" in n or "styx armor" in n or "gaia armor" in n:
            d_burst -= 1.2
            d_syn -= 1.4
    else:  # accessory
        if "wizard enchantment" in n:
            d_dmg, d_crit, d_syn, d_burst = -0.18, -0.15, -2.0, -1.1
        elif "abominable wand" in n:
            graze = min(graze, 1.25)
            revive = False
            d_sust, d_syn, d_burst = -2.2, -1.6, -0.9
        elif "sparkling adoration" in n:
            graze = 1.0
            d_burst, d_sust, d_syn = -1.0, -0.8, -1.0
        elif any(k in n for k in ("betsy's heart", "heart of the master", "soul of the master")):
            d_mob, d_deb, d_dr, d_syn = -1.6, -1.4, -0.12, -1.4
            d_pen = -20 if "betsy's heart" in n else -10
        elif any(k in n for k in ("soul of dimensions", "soul of the universe", "soul of terraria")):
            d_dmg, d_def, d_dr, d_mob, d_syn = -0.22, -16, -0.15, -1.5, -1.6
        elif "chalice of the moon" in n:
            d_def, d_mob, d_deb, d_sust, d_syn = -10, -1.2, -1.8, -1.2, -1.3
        elif any(k in n for k in ("wings", "starboard", "soaring insignia", "boots", "shield of cthulhu", "ninja gear", "cloud in a bottle", "jungle enchantment")):
            d_mob, d_syn = -1.7, -0.7
        elif any(k in n for k in ("worm scarf", "frozen shield", "reinforced plating", "dubious circuitry", "bionomic", "pure heart", "force of life", "beetle", "titanium")):
            d_def, d_dr, d_deb, d_sust = -10, -0.15, -1.2, -0.9
        elif any(k in n for k in ("force of spirit", "spectre enchantment", "fossil enchantment")):
            revive = False
            d_sust, d_syn = -1.6, -1.0
        elif "force" in n or "essence" in n or "emblem" in n or "enchantment" in n:
            d_dmg, d_crit, d_burst, d_syn = -0.12, -0.10, -0.9, -1.1
        else:
            d_def, d_sust, d_deb = -6, -0.8, -0.8

    return replace(
        cand,
        defense=max(0, cand.defense + d_def),
        dr=max(0.0, cand.dr + d_dr),
        dodge=dodge,
        dmg_bonus=max(0.0, cand.dmg_bonus + d_dmg),
        crit_chance=max(0.04, cand.crit_chance + d_crit),
        armor_pen=max(0, cand.armor_pen + d_pen),
        graze_mult=graze,
        has_revive=revive,
        burst_base=max(1.0, cand.burst_base + d_burst),
        pierce_base=max(1.0, cand.pierce_base + d_pierce),
        homing_base=max(1.0, cand.homing_base + d_homing),
        mobility_base=max(1.0, cand.mobility_base + d_mob),
        sustain_base=max(1.0, cand.sustain_base + d_sust),
        debuff_base=max(1.0, cand.debuff_base + d_deb),
        synergy_base=max(1.0, cand.synergy_base + d_syn),
    )


def compute_item_breakdown(
    boss: sb.BossProfile,
    diff_key: str,
    cand: sb.CandidateBuild,
    score_entry: Dict[str, object],
    weapons: List[str],
    support_weapons: List[str],
    armor_pieces: List[str],
    is_mixed_armor: bool,
    accessories: List[str],
    weapon_ammo: Dict[str, str],
    promoted_alts: List[str],
) -> List[Dict[str, object]]:
    """
    Layer 5 Leave-One-Out Ablation:
    Measures each item's real marginal score delta (FullScore - AblatedScore)
    under the v2.0 physics engine and normalizes so sum(item.points) === total identically.
    """
    is_et = diff_key in ("eternity", "masochist")
    is_maso = diff_key == "masochist"

    w = dict(boss.weights)
    if is_maso:
        w["mobility"] = min(10, w["mobility"] + 1)
        w["sustain"] = min(10, w["sustain"] + 1)
    w["synergy"] = 4 if (is_et and "mutant_presence" in boss.flags) else 6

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

    # Axis-based baseline contribution (for topAxes & smooth ablation tie-breaking)
    axis_pts = [0.0 for _ in items_meta]
    item_axis_contrib: List[Dict[str, float]] = [{} for _ in items_meta]
    for axis_k, pool_val in axis_pools.items():
        denom = sum(m[2].get(axis_k, 0.08) for m in items_meta)
        for i, m in enumerate(items_meta):
            share = pool_val * (m[2].get(axis_k, 0.08) / denom)
            axis_pts[i] += share
            item_axis_contrib[i][axis_k] = share

    # Leave-One-Out Ablation under v3.0 Real-Stat Physics Engine
    ablation_weights = []
    for i, (iname, slot, _, _) in enumerate(items_meta):
        if slot == "weapon":
            rem_weps = [w for w in weapons if w != iname]
            ov_weps = " + ".join(f"`{w}`" for w in rem_weps) if rem_weps else "`Copper Shortsword`"
            abl_res = sb.evaluate_v3(cand, boss, diff_key, best_reforge, equipped_accessories=accessories, override_weapons=ov_weps)
        elif slot == "armor":
            abl_res = sb.evaluate_v3(cand, boss, diff_key, best_reforge, equipped_accessories=accessories, override_armor="")
        elif slot == "accessory":
            rem_accs = [a for a in accessories if a != iname]
            abl_res = sb.evaluate_v3(cand, boss, diff_key, best_reforge, equipped_accessories=rem_accs)
        else:
            rem_sup = [s for s in support_weapons if s != iname]
            cand_sup = replace(cand, support_weapons=", ".join(f"`{s}`" for s in rem_sup))
            abl_res = sb.evaluate_v3(cand_sup, boss, diff_key, best_reforge, equipped_accessories=accessories)
        real_delta = max(0.8, total - float(abl_res["score"]))
        # Combine real marginal physics delta (70%) + axis role weight (30%) for crisp ranking
        ablation_weights.append(0.70 * real_delta + 0.30 * max(0.8, axis_pts[i]))

    w_sum = sum(ablation_weights)
    raw_points = [total * (aw / w_sum) for aw in ablation_weights] if w_sum > 0 else axis_pts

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
        alts = get_alternatives(iname, slot, boss.index, equipped_names)
        item_sub_role = infer_sub_role(iname, slot)
        if slot == "weapon" and i == 0 and promoted_alts:
            # Prepend former secondary active weapons of the SAME weapon class as top alternatives!
            prepended: List[Dict[str, object]] = []
            seen_alt = {iname} | equipped_names
            for idx_p, pname in enumerate(promoted_alts):
                if pname not in seen_alt and infer_sub_role(pname, "weapon") == item_sub_role:
                    prepended.append({
                        "name": pname,
                        "delta": round(-1.1 - idx_p * 0.6, 1),
                        "note": "Aynı sınıfta güçlü aktif ana silah alternatifi (tek seferde 1 ana silah kullanılır)",
                    })
                    seen_alt.add(pname)
            for a in alts:
                if a["name"] not in seen_alt and len(prepended) < 3:
                    prepended.append(a)
                    seen_alt.add(str(a["name"]))
            alts = prepended[:3]

        entry_obj: Dict[str, object] = {
            "name": iname,
            "slot": slot,
            "subRole": item_sub_role,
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
    "Squirrel Coat of Arms", "Urn of Souls", "Devious Aestheticus",
    "Mech Lure", "Fragile Pixie Lamp", "Sigil of Champions", "Abominationn's Curse",
    "Box of Gizmos", "Slimy Shield", "Agitating Lens", "Accursed Ankh",
    "Darkened Heart", "Gutted Heart", "The Queen's Stinger", "Necromantic Brew",
    "Deer Sinew", "Sparkling Adoration", "Pungent Eyeball", "Gelic Wings",
    "Rusted Oxygen Tank", "Ground Stick", "Reinforced Plating", "Fused Lens",
    "Life Energizer", "Magical Bulb", "Lihzahrd Treasure Box", "Betsy's Heart",
    "Mutant Antibodies", "Precision Seal", "Celestial Rune", "Chalice of the Moon",
    "Eridanium", "Abominable Wand", "Mutant Eye", "Mutant's Pact",
    "Supreme Deathbringer Fairy", "Pure Heart", "Dubious Circuitry",
    "Bionomic Cluster", "Lump of Flesh", "Galactic Globe", "Heart of the Master",
    "Zephyr Boots", "Aeolus Boots",
    "Nekomi Armor", "Gaia Armor", "Eridanus Armor", "Styx Armor",
    "Slime Kingslasher", "Leash of Cthulhu", "Twinrangs", "Refractor Blaster",
    "The Dicer", "The Blender", "Dragon's Breath", "Slime Rain", "The Big Sting",
    "Styx Gazer", "Gemini Glaives", "Sparkling Love", "The Penetrator",
    "Remote Control",
    "Barbarian's Essence", "Sharpshooter's Essence",
    "Apprentice's Essence", "Occultist's Essence",
    "Terra Force", "Force of Timber", "Force of Terra", "Force of Earth",
    "Force of Nature", "Force of Life", "Force of Spirit", "Force of Death",
    "Force of Will", "Force of Cosmos",
    "Soul of Terraria", "Soul of the Universe", "Soul of Dimensions",
    "Soul of the Master", "Soul of Eternity",
    "Berserker's Soul", "Sniper's Soul", "Arch Wizard's Soul", "Conjurist's Soul",
    "Colossus Soul", "Supersonic Soul", "Flight Mastery Soul", "Trawler Soul", "World Shaper Soul",
    "Mutant's Gift", "Instahouse", "Instabridge", "Double Obsidian Instabridge",
    "City Buster", "Battle Cry", "The Squirrel Workshop", "Coffin Roominator",
    "Staff of Unleashed Ocean", "Crucible of the Cosmos", "Deviating Energy",
    "Abominable Energy", "Eternal Energy", "Eternity Advisor",
}

EXACT_SPRITE_OVERRIDES: Dict[str, Tuple[str, str, str]] = {
    "Trojan Squirrel": ("fargo", "Trojan_Squirrel.png", "boss"),
    "King Slime": ("terraria", "King_Slime.png", "boss"),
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
    "Platinum/Gold Bow": ("terraria", "Platinum_Bow.png", "weapon"),
    "Demon/Tendon Bow": ("terraria", "Tendon_Bow.png", "weapon"),
    "Tendon/Demon Bow": ("terraria", "Tendon_Bow.png", "weapon"),
    "Dart Rifle/Pistol": ("terraria", "Dart_Rifle.png", "weapon"),
    "Hermes/Spectre Boots": ("terraria", "Spectre_Boots.png", "accessory"),
    "Lightning/Frostspark Boots": ("terraria", "Frostspark_Boots.png", "accessory"),
    "Terraspark/Zephyr Boots": ("fargo", "Zephyr_Boots.png", "accessory"),
    "Zephyr/Aeolus Boots": ("fargo", "Aeolus_Boots.png", "accessory"),
    "Fairy/Frozen Wings": ("terraria", "Frozen_Wings.png", "accessory"),
    "Gelic/Frozen Wings": ("fargo", "Gelic_Wings.png", "accessory"),
    "Gelic/Butterfly Wings": ("terraria", "Butterfly_Wings.png", "accessory"),
    "Butterfly/Flame Wings": ("terraria", "Flame_Wings.png", "accessory"),
    "Steampunk/Spooky Wings": ("terraria", "Spooky_Wings.png", "accessory"),
    "Fishron/Empress Wings": ("terraria", "Empress_Wings.png", "accessory"),
    "Empress/Fishron Wings": ("terraria", "Empress_Wings.png", "accessory"),
    "Crimson/Shadow Armor": ("terraria", "Crimson_armor.png", "armor"),
    "Adamantite/Titanium Armor": ("terraria", "Titanium_armor.png", "armor"),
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
    "Coffin Roominator": ("fargo", "Coffin_Roominator.png", "accessory"),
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
    if name in FARGO_ITEMS:
        return True
    if name.endswith("Enchantment") or name.startswith("Force of ") or name.endswith("Force"):
        return True
    if name.endswith("Soul") or name.startswith("Soul of ") or name.endswith("Essence"):
        return True
    return False


def infer_category(name: str, hint: str = "accessory") -> str:
    if name.endswith("Enchantment"):
        return "enchantment"
    if name.startswith("Force of ") or name.endswith("Force") or name.startswith("Soul of ") or name.endswith("Soul") or name.endswith("Essence"):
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
        "defenseFormula": {
            "formula": "DamageTaken = max(1, floor((RawDamage - ceil(EffectiveDefense * k_diff)) * (1 - EffectiveDR)))",
            "enemyFormula": "DamageDealt = max(1, RawDamage - ceil(max(0, EnemyDef - ArmorPen - DefShred) * 0.5))",
            "multipliers": [
                {"difficulty": "Normal (Classic)", "k": 0.50, "per100Def": 50, "slots": "5 / 5"},
                {"difficulty": "Expert / Eternity Mode", "k": 0.75, "per100Def": 75, "slots": "5 / 6"},
                {"difficulty": "Master / Masochist Mode", "k": 1.00, "per100Def": 100, "slots": "6 / 7"},
            ],
            "noDefenseDamage": "Saf Fargo's Souls 2.0'da Calamity'deki gibi 'Defense Damage' (vuruş yedikçe zırh erimesi) YOKTUR.",
            "shred": "Ichor (-15 Def) + Betsy's Curse (-40 Def) birlikte çalışır ve toplam -55 Defense (+27.5 düz / +55 kritik hasar/vuruş) kırar.",
        },
        "drAndReforge": {
            "drRule": "Oyuncu DR kaynakları toplamsal birikir (tavan %75). Savunma her zaman DR'den ÖNCE düşülür.",
            "reforgeRule": "Beklenen DPS ∝ (1 + d) × (1 + c). Pre-HM Eternity/Masochist'te Warding dev EHP verir; HM'de d > c olduğu için Lucky öne geçer; Post-ML / Mutant'ta Mutant Presence yüzünden Warding çöker, Lucky/Menacing meta olur.",
            "exceptions": [
                "Saf Summoner (minyonlar kritik atamaz) → Menacing.",
                "Tin Enchantment / Terra Force (%100 crit tavanına ulaşır) → Menacing.",
            ],
        },
        "dodgeParryGraze": [
            {
                "name": "Hallowed Armor vs Hallowed Enchantment",
                "detail": "1.4+ Hallowed Armor set bonusu 30 sn CD'li Holy Protection dodge verir. Hallowed Enchantment ise DODGE VERMEZ — iksir iyileştirmesini +%40 artırır ve mermi iten şok dalgası yayar.",
            },
            {
                "name": "Titanium Armor (1.4) vs Titanium Enchantment",
                "detail": "1.4+ Titanium Armor'da Shadow Dodge kaldırıldı (Titanium Shards verir). Titanium Enchantment 20 shard'da %10–%30 DR ve debuff direnci sağlar (15 sn CD).",
            },
            {
                "name": "Parry (Silver Enchantment)",
                "detail": "0.33 sn parry penceresi, 100 düz hasar bloğu, ~1.67 sn CD ve sonraki saldırıyı katlayan Striking Moment buff'ı.",
            },
            {
                "name": "Graze (Sparkling Adoration → Abominable Wand)",
                "detail": "Mermileri sıyırarak 1.25x (Abominable Wand ile 1.30x) çarpımsal hasar artışı sağlar; hasar alınca sıfırlanır. Nekomi ve Styx zırhlarıyla doğrudan sinerji yapar.",
            },
            {
                "name": "Betsy's Heart (Aktif I-Frame Dash)",
                "detail": "Pasif RNG dodge'ların aksine aktif beceridir; her yöne i-frame ateş topu dash'i atar ve vurduğu düşmana -40 Def (Betsy's Curse) uygular.",
            },
        ],
        "wizardEnchantment": {
            "gate": "Hardmode (Pre-Mech) — Crystal Ball + Rare Enchantment tablosu",
            "rule": "Aksesuar sütununda HEMEN ALTINDAKİ tekil Enchantment'ı Post-Moon Lord Force seviyesine yükseltir! Forces'ları yükseltmez.",
            "topCombos": [
                "Wizard → Adamantite Enchantment (Erken/Orta HM: +%30+ atış hızı rampası)",
                "Wizard → Tin Enchantment (Orta/Geç HM: 0.5 sn CD ile %50–%100 crit)",
                "Wizard → Spectre Enchantment (Post-Plantera: 100 HP dirilme + ruh iyileşmesi)",
                "Wizard → Beetle Enchantment (Post-Golem: Seviye 3 DR + +%50 kanat uçuşu)",
            ],
        },
        "debuffs": [
            {"name": "Neurotoxin", "source": "Plantera", "effect": "Ivy Venom ≥ 20 sn olunca 100 DPS ölümcül zehir hasarı."},
            {"name": "Oceanic Maul", "source": "Banished Baron", "effect": "Savunmayı ve maksimum canı ağır biçimde kırar."},
            {"name": "Nullification Curse", "source": "Moon Lord", "effect": "Sınıf kilidi: yalnızca aktif tek sınıftan tam hasar alır + dodge kısıtlar."},
            {"name": "Abominable Presence", "source": "Abominationn", "effect": "-15 Defense, -15% DR, Dodge KAPALI, Lifesteal KAPALI."},
            {"name": "Mutant Presence", "source": "Mutant (Eternity P2 / Maso Tamamı)", "effect": "Defense ×0.5, DR ×0.5, Dodge KAPALI, Lifesteal KAPALI, çoğu Soul Toggle KAPALI!"},
            {"name": "Mutant Fang", "source": "Mutant", "effect": "2x hızlı Max HP eritme + iksir CD uzatma + yenilenme iptali."},
        ],
        "mutantQol": [
            "30'lu Sonsuz İksir: Envanterde veya Piggy Bank'te 30 adet aynı iksir sonsuz buff verir.",
            "Instabridge & City Buster: Underworld köprüsü ve yeraltı boss arenalarını saniyeler içinde açar.",
            "Squirrel NPC: Kendi kopya aksesuar/silahlarını satın almanı sağlar (craft ağacında büyük zaman kazandırır).",
            "Translucent Projectiles & Minimal Effects: Bullet-hell savaşlarında kendi mermilerini yarı saydam yaparak görünürlüğü korur.",
            "Kalıcı Tüketilebilirler (Bedava Slot): Deer Sinew (Post-Deerclops yerleşik dash) ve Mutant's Pact (Post-Cultist +1 Fargo's slotu).",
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
                        "Force of Timber", "Terra Force", "Force of Earth",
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
                        "Bionomic Cluster", "Lump of Flesh", "Galactic Globe", "Heart of the Master",
                    ],
                },
            ],
        },
    }


BOSS_FARM_TIPS: Dict[int, str] = {
    1: "Yüzeyden düşen yıldız + tahta okla 100+ `Jester's Arrow` yap; yeraltı çölünden `Desert Fossil` çıkarıp `Extractinator` ile `Fossil Armor` + `Fossil Enchantment` kas, yüzeye yakın Jungle'dan `Jungle Spores` topla.",
    2: "Underground Jungle'daki Ivy Chest'lerden `Boomstick` bul ve `Jungle Enchantment` craftla; `Dryad` geldiyse `Pumpkin Seed` ekip `Pumpkin Enchantment` yanına `Hermes Boots` + `Cloud in a Bottle` ekle.",
    3: "`King Slime`'ı 1–2 kez kesip `Slimy Shield` ve `Ninja Armor` (`Ninja Enchantment`) düşür; `Fossil Armor` + `Frostburn Arrow` (Ice Torch + Ok) ile geceye hazır gir.",
    4: "`Eye of Cthulhu` sonrası `Shield of Cthulhu` tak; haritada Piramit yoksa `Urn of Souls`'u Shimmer'a atıp `Coffin Roominator` ile piramit odası oluştur, `Snapthorn` + `Boomstick` ile gir.",
    5: "Gece düşen yıldızlarla 200+ `Jester's Arrow` yap, `Goblin Army` varsa `Spiky Ball` stokla ve ilk `Shadow Orb`'dan `Vilethorn` düşür; `Cactus Enchantment` + `Fossil Enchantment` ile segmentleri erit.",
    6: "`Underworld` üst sınırına inip birkaç `Demon`'dan `Demon Scythe` (veya `Jester's Arrow` + `Snapthorn`) kas; `Cactus Enchantment` Faz 1 Creeper sürüsünü anında siler.",
    7: "Evil Boss'tan `Nightmare Pickaxe` / `Deathbringer Pickaxe` yapıp `Hellstone` kaz (`Molten Armor`); `Hornet` farmlayarak `Bezoar` düşür ve `Meteorite` + yıldızla `Star Cannon` hazırla.",
    8: "`Queen Bee`'yi 2–3 kez kesip `The Queen's Stinger`, `The Bee's Knees`, `Beenades` ve `Bee Armor` (`Bee Enchantment`) topla; `Terraspark Boots` parçalarını yüzey/yeraltı sandıklarından tamamla.",
    9: "Dungeon'a girip `Bone` + `Cobweb` ile `Necro Armor`, `Shadow Key` ile Underworld Shadow Chest'lerinden `Hellwing Bow` aç; `Skeletron`'dan `Necromantic Brew` düşürdüğünden emin ol.",
    10: "`Deerclops`'u kesip **`Deer Sinew`**'i tüket (kalıcı bedava dash!); `Bee Enchantment` + `The Bee's Knees` + `Star Cannon` + `Fossil Enchantment` ile Deviantt'a gir.",
    11: "`Deviantt`'ı 2–3 kez kesip `Sparkling Adoration` + `Deviating Energy` kas → `Nekomi Armor`, `Supreme Deathbringer Fairy` ve `Zephyr Boots` yap; Mutant Mod **`Double Obsidian Instabridge`** ile saniyeler içinde köprü kur!",
    12: "HM açılır açılmaz `Pungent Eyeball` (5x nadir mob) + `Battle Cry` ile `Wizard NPC` bul, `Crystal Ball` + yeraltı `Painter`'dan `Rare Enchantment` alıp **`Wizard Enchantment`** yap! `Key of Night`/`Key of Light` ile `Dart Rifle` ve `Daedalus Stormbow` çıkar.",
    13: "`Queen Slime`'dan `Gelic Wings` al, Blood Moon'da `Dreadnautilus`'tan `Sanguine Staff` (veya Hallow Mimic `Daedalus`) çıkar; `Golden Shower` için yeraltı Crimson'dan `Ichor` kas.",
    14: "Hallow Mimic (`Key of Light`) → `Daedalus Stormbow` + `Holy Arrow` (Unicorn Horn + Pixie Dust); `Wizard Enchantment` hemen altına `Adamantite Enchantment` koyup `Nimbus Rod` (yağmur) ekle.",
    15: "Destroyer sonrası `Hallowed Bar` + `Soul of Might` ile **`Super Star Shooter`**, **`Megashark`** ve **`Sharpshooter's Essence`** yap; Destroyer'dan `Remote Control` takıp Prime'a dodge'sız (Adamantite/Titanium) gir.",
    16: "Prime sonrası `Reinforced Plating` (+15 Def/%5 DR) tak; `Hallowed Armor` (`Holy Protection` dodge) + `Wizard Enchantment` → `Tin Enchantment` kombosuyla `Megashark` (`Ichor`/`Crystal Bullets`) kuşan.",
    17: "3 Mech sonrası `Dubious Circuitry`, `Pure Heart` (`Gelic Wings` + Evil drop) ve `Pickaxe Axe` ile `Chlorophyte` kaz (`Chlorophyte Bullets` + `Chlorophyte Shotbow`) → `Lifelight` çok kolaylaşır.",
    18: "Jungle'da `City Buster` ile dev kare arena aç; `Bionomic Cluster` (`Neurotoxin` / zehir koruması) + `Dubious Circuitry` + `Chlorophyte Bullets` ile dairesel kiting yap.",
    19: "Plantera sonrası **Solar Eclipse** (`Mothron`) → `Broken Hero Sword` → **`Terra Blade`** yap! Post-Plantera Dungeon'da `Ectoplasm` (`Spectre Enchantment`), `Master Ninja Gear` ve `Lump of Flesh` kas.",
    20: "Golem'den `Beetle Husk` ile `Beetle Armor` + `Beetle Enchantment` yap; `Wizard Enchantment` → `Beetle Enchantment` (Seviye 3 DR + +%50 uçuş) ile OOA Tier 3'te Betsy'yi rahatça indir.",
    21: "Betsy'den **`Betsy's Heart`** (i-frame dash) + **`Betsy's Wrath`** (-40 Def!) + `Betsy's Wings` al; Frost Moon (`Abominationn` NPC çağırıcısı!) → `Snowman Cannon` / `Chain Gun` kas, Mantar biyomundan `Truffle Worm` yakala.",
    22: "Duke Fishron'dan **`Razorblade Typhoon`**, `Fishron Wings` ve **`Mutant Antibodies`** (+%20 hasar!) düşür; Hallow gecesinde `Prismatic Lacewing` yakalayıp `Sparkling Adoration` Graze ile EoL'a gir.",
    23: "EoL'dan `Soaring Insignia`, `Precision Seal` ve (Gündüz) `Terraprisma` al; Pumpkin/Frost Moon + Martian Madness + Betsy/Duke/EoL drop'larıyla **`Heart of the Master`** craftla.",
    24: "Cultist sonrası **`Mutant's Pact`** (+1 Fargo's slotu!) tüket, 4 Pillar'dan `Daybreak`, `Vortex Beater`, `Nebula Blaze`, `Stardust Dragon` + **`Galactic Globe`** yap ve **`Gaia Armor`** ile 4-sınıf rotasyonuna gir!",
    25: "Moon Lord'dan **`Chalice of the Moon`**, `Celestial Starboard` ve `Luminite` alıp **`Crucible of the Cosmos`** + **`Sigil of Champions`** + **`Solar Flare Armor`** + **`Zenith`** craftla! (Enchantment'ları tek tek craftlamak yerine Champion'lardan düşür.)",
    26: "Timber sonrası `City Buster` ile Underground'da dev boşluk aç; `Solar Flare Armor` + `Zenith` + `Chalice of the Moon` + `Heart of the Master` ile doğrudan kafaya odaklan.",
    27: "Terra sonrası **`Terra Force`** craftla (`Tin` %90+ crit!); duvar/yumruk aşan `Zenith` + `Terraprisma` + `Slime Rain` ile Underworld'de `Champion of Earth`'e gir.",
    28: "Earth sonrası **`Force of Earth`** (Titanium DR + Adamantite hız) craftla; Underground Snow'da `City Buster` ile kare arena açıp `Zenith` ile 6 başı aynı anda erit.",
    29: "Nature sonrası **`Force of Nature`** (Molten 1.2x+ aura!) craftla; DoT silahlarını bırakıp saf anlık burst (`Zenith` + `Terra Force`) ile gündüz Hallow'da gir.",
    30: "Life sonrası **`Force of Life`** (Beetle Seviye 3 DR) craftla; kalkan kürelerini anında temizlemek için `Zenith` + `Slime Rain` ile gece Evil biyomunda gir.",
    31: "Shadow/Death sonrası **`Force of Death`** craftla; Underground Desert'ta arka plan duvarını koruyarak arena aç ve mermi yansıtmayan `Zenith` + `Terraprisma` kullan.",
    32: "Spirit sonrası **`Force of Spirit`** (Spectre+Fossil dirilme!) craftla; Soul Toggles'tan **Minimal Effects Preset** aç ve Okyanus üstünde `Betsy's Heart` dash'iyle dön.",
    33: "8 Champion'ın tamamı bitince `Force of Spirit` + `Force of Death` + `Force of Life` + `Chalice of the Moon` ile Uzay katmanında `Sigil of Champions` bas.",
    34: "Eridanus'tan **`Eridanium`** kas → **`Eridanus Armor`** + **`Force of Cosmos`** craftla; `Sparkling Adoration` + `Force of Spirit` + 4-sınıf silahlarla (`Zenith`, `S.D.M.G.`, `Last Prism`, `Terraprisma`) Abominationn'a gir.",
    35: "Abominationn'ı birkaç kez kesip **`Abominable Wand`** + bol **`Abominable Energy`** kas → **`Styx Armor`**, **`Styx Gazer`**, **`Gemini Glaives`** ve 4 Mega-Soul (`Universe`, `Dimensions`, `Terraria`, `Master`) craftla; Soul Toggles temizliği yapıp Mutant'a gir!",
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
                    "detail": "Dünyada Piramit yoksa `Urn of Souls`'u **Shimmer**'a atıp **`Coffin Roominator`** üret ve kendi piramit odanı oluştur. İçini platformla düzenleyip `Cursed Coffin` kes.",
                    "items": ["Urn of Souls", "Coffin Roominator", "Accursed Ankh"],
                },
                {
                    "id": "a2-2",
                    "title": "Evil Bosslar (`EoW` / `BoC`) & `Demon Scythe`",
                    "detail": "`Jester's Arrow` + `Vilethorn` / `Demon Scythe` ile Evil Boss'u kesip `Worm Scarf` / `Brain of Confusion`, `Darkened Heart` / `Gutted Heart` ve **`Nightmare Pickaxe` / `Deathbringer Pickaxe`** aç.",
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
                    "detail": "`Shadow Key` ile Underworld Shadow Chest'lerinden **`Hellwing Bow`** ve `Sunfury` aç. Kar biyomunda **platformsuz düz katı zeminde** `Deerclops` kesip **`Deer Sinew`** tüket (bedava kalıcı dash!).",
                    "items": ["Hellwing Bow", "Deer Sinew"],
                },
                {
                    "id": "a3-3",
                    "title": "Deviantt 2.0 Farmı → `Nekomi` & `SDF`",
                    "detail": "`Deviantt`'ı 2–3 kez kesip **`Sparkling Adoration`** (1.25x Graze!) ve `Deviating Energy` kas → **`Nekomi Armor`**, **`Supreme Deathbringer Fairy`** ve **`Zephyr Boots`** craftla.",
                    "items": ["Sparkling Adoration", "Deviating Energy", "Nekomi Armor", "Supreme Deathbringer Fairy", "Zephyr Boots"],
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
                "`Deerclops` savaşında platform kullanma — Eternity AI platform kullanımını ağır cezalandırır!",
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
                    "detail": "Yeraltında `Wizard NPC` kurtar (`Pungent Eyeball` + `Hunter Potion`), `Crystal Ball` al ve yeraltı `Painter`'dan `Rare Enchantment` tablosuyla **`Wizard Enchantment`** yap! Hemen altına `Adamantite` veya `Tin Enchantment` tak.",
                    "items": ["Crystal Ball", "Rare Enchantment", "Wizard Enchantment", "Adamantite Enchantment"],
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
                    "detail": "Yeraltı Crimson'dan `Ichor` kas (`Golden Shower` -15 Def tüm sınıflarda yan silah!). `Titanium Armor` / `Adamantite Armor`, `Zephyr Boots` ve erken kanatlar (`Fairy/Frozen Wings` → `Queen Slime` `Gelic Wings`) tamamla.",
                    "items": ["Golden Shower", "Titanium Armor", "Gelic Wings", "Zephyr Boots"],
                },
                {
                    "id": "a4-4",
                    "title": "Queen Slime → Banished Baron (`Pure Heart` & `Bionomic`)",
                    "detail": "`Queen Slime`'dan `Gelic Wings` alıp **`Pure Heart`** kombosunu kur; Blood Moon'da `Sanguine Staff` çıkarıp Okyanus'ta `Banished Baron` kes (`Rusted Oxygen Tank`).",
                    "items": ["Pure Heart", "Sanguine Staff", "Rusted Oxygen Tank", "Bionomic Cluster"],
                },
            ],
            "fastFarmTips": [
                "`Pungent Eyeball` (5x nadir mob) + `Battle Cry` (10x spawn) açıkken Hallow/Evil/Blood Moon farmı 5 dakikada biter.",
                "`Wizard Enchantment` sadece **hemen altındaki** tekil Enchantment'ı Force seviyesine çıkarır — yanlış slota koyarsan 'Inactive' yazar!",
            ],
            "avoidMistakes": [
                "Hardmode başında saatlerce normal maden kazma — birkaç altar kırıp `Spelunker` + `Adamantite/Titanium` seti hızla bitir ve hemen `Wizard Enchantment` + Mimic silahlarına geç.",
                "`Banished Baron`'a saf tank zırhıyla güvenme (`Oceanic Maul` defansı ve max HP'yi kırar).",
            ],
        },
        {
            "id": "arc-5",
            "arcNumber": 5,
            "stage": "HM",
            "title": "Arc 5: Mech Bosslar & Post-Mech Patlaması",
            "subtitle": "Optimal Mech sırası (Destroyer → Prime → Twins), Essences ve Lifelight",
            "bossRange": "The Destroyer → Skeletron Prime → The Twins → Lifelight",
            "checklist": [
                {
                    "id": "a5-1",
                    "title": "1. Mech: `The Destroyer` → `Class Essence` & `Megashark`",
                    "detail": "`Daedalus Stormbow` + `Holy Arrow` + `Wizard`→`Adamantite` ile `Destroyer`'ı kes (`Remote Control`). Anında **`Hallowed Armor`**, **`Super Star Shooter`**, **`Megashark`** ve 4 `Class Essence` açılır!",
                    "items": ["Remote Control", "Hallowed Armor", "Super Star Shooter", "Megashark", "Sharpshooter's Essence"],
                },
                {
                    "id": "a5-2",
                    "title": "2. Mech: `Skeletron Prime` (Dodge KAPALI!)",
                    "detail": "Prime'da pasif dodge çalışmaz — `Adamantite`/`Titanium` + `Super Star Shooter` ile kesip **`Reinforced Plating`** (+15 Def/%5 DR) ve `Refractor Blaster` al.",
                    "items": ["Reinforced Plating", "Refractor Blaster"],
                },
                {
                    "id": "a5-3",
                    "title": "3. Mech: `The Twins` → **`Dubious Circuitry`**",
                    "detail": "`Hallowed Armor` (`Holy Protection` dodge!) + `Wizard`→`Tin Enchantment` ile `Twins`'i kes (`Fused Lens`) ve 3 Mech kombosu **`Dubious Circuitry`** craftla.",
                    "items": ["Tin Enchantment", "Fused Lens", "Dubious Circuitry"],
                },
                {
                    "id": "a5-4",
                    "title": "Chlorophyte Madenciliği & `Lifelight`",
                    "detail": "`Pickaxe Axe` ile Jungle'da `Chlorophyte` kaz (`Chlorophyte Bullets`, `True Night's Edge`, `Turtle Armor`) ve gündüz Hallow'da `Lifelight` kes.",
                    "items": ["Chlorophyte Bullets", "True Night's Edge", "Life Energizer"],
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
            "subtitle": "Neurotoxin karşıtı arena, Terra Blade, Spectre ve Pumpkin/Frost Moon",
            "bossRange": "Plantera → Golem",
            "checklist": [
                {
                    "id": "a6-1",
                    "title": "Dev Plantera Arenası (`City Buster`) & `Plantera`",
                    "detail": "Underground Jungle'da `City Buster` ile dev kare arena + altta diken topu çukuru aç. `Bionomic Cluster` + `Dubious Circuitry` + `Chlorophyte Bullets` ile kes (`Magical Bulb`).",
                    "items": ["City Buster", "Bionomic Cluster", "Magical Bulb"],
                },
                {
                    "id": "a6-2",
                    "title": "Solar Eclipse (`Terra Blade`) & Post-Plantera Dungeon",
                    "detail": "Plantera sonrası Solar Eclipse'ten `Broken Hero Sword` düşürüp 1.4.4 **`Terra Blade`** yap! Dungeon'da `Ectoplasm` (`Spectre Armor`/`Spectre Enchantment`), **`Master Ninja Gear`** ve **`Lump of Flesh`** kas.",
                    "items": ["Broken Hero Sword", "Terra Blade", "Ectoplasm", "Spectre Enchantment", "Master Ninja Gear", "Lump of Flesh"],
                },
                {
                    "id": "a6-3",
                    "title": "Abominationn NPC ile Pumpkin & Frost Moon Farmı",
                    "detail": "Pumpkin Moon (`Spooky Armor`, `Spooky Enchantment`, `Dark Harvest`, `Pumpking's Cape`) ve Frost Moon (`Razorpine`, `Snowman Cannon`, `Chain Gun`, `Ice Queen's Crown`) eşyalarını topla.",
                    "items": ["Spooky Armor", "Razorpine", "Snowman Cannon", "Chain Gun"],
                },
                {
                    "id": "a6-4",
                    "title": "Jungle Temple Temizliği & `Golem`",
                    "detail": "Tapınak odasındaki tüm tuzakları sök, üst platform çek ve `Terra Blade` + `Wizard`→`Spectre Enchantment` ile `Golem` kes (`Lihzahrd Treasure Box` + `Beetle Husk`).",
                    "items": ["Lihzahrd Treasure Box", "Beetle Armor", "Beetle Enchantment"],
                },
            ],
            "fastFarmTips": [
                "`City Buster` Jungle Temple dışındaki Plantera arenasını 3 saniyede kusursuz kareye çevirir.",
                "Eternity `Magical Bulb` aktif `Magical Cleanse` yeteneğiyle debuff'ları tek tuşla temizler.",
            ],
            "avoidMistakes": [
                "Plantera'yı küçük bir mağarada kesmeye çalışma — `Neurotoxin` (100 DPS) ve zıplayan diken topları dar alanda kaçışı imkânsız kılar.",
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
                    "detail": "Post-Golem Martian Madness (`Xeno Staff`, `Influx Waver`, `Saucer Control Console`) ve OOA Tier 3 (`Betsy`) kes → **`Betsy's Heart`** (i-frame dash!) + **`Betsy's Wrath`** (-40 Def!).",
                    "items": ["Xeno Staff", "Betsy's Heart", "Betsy's Wrath"],
                },
                {
                    "id": "a7-2",
                    "title": "Duke Fishron & Empress of Light → **`Heart of the Master`**",
                    "detail": "`Truffle Worm` ile `Duke Fishron` (`Razorblade Typhoon`, `Tsunami`, `Fishron Wings`, `Mutant Antibodies`) ve `Prismatic Lacewing` ile `EoL` (`Soaring Insignia`, `Precision Seal`, `Terraprisma`) kes → **`Heart of the Master`** craftla!",
                    "items": ["Razorblade Typhoon", "Mutant Antibodies", "Soaring Insignia", "Precision Seal", "Terraprisma", "Heart of the Master"],
                },
                {
                    "id": "a7-3",
                    "title": "Lunatic Cultist → `Mutant's Pact` & `Galactic Globe`",
                    "detail": "`Lunatic Cultist` kesip **`Mutant's Pact`** (+1 kalıcı Fargo's slotu!) tüket ve `Celestial Rune` + 4 Pillar Fragment ile **`Galactic Globe`** craftla.",
                    "items": ["Mutant's Pact", "Celestial Rune", "Galactic Globe"],
                },
                {
                    "id": "a7-4",
                    "title": "`Gaia Armor` + 4 Pillar Silahı → `Moon Lord`",
                    "detail": "Moon Lord'un `Nullification Curse` sınıf kilidine karşı **`Gaia Armor`** + 4 sınıf silahı (`Daybreak`, `Vortex Beater`, `Nebula Blaze`, `Stardust Dragon Staff`/`Terraprisma`) hazırla ve **`Chalice of the Moon`** düşür!",
                    "items": ["Gaia Armor", "Daybreak", "Vortex Beater", "Nebula Blaze", "Stardust Dragon Staff", "Chalice of the Moon"],
                },
            ],
            "fastFarmTips": [
                "OOA Tier 3'te platform/hoik + `Valhalla Knight` Ballista/Sentry kurulumu 7. dalgaya kadar AFK'ya yakın hız sağlar.",
                "`Betsy's Wrath` (-40 Def) Post-Betsy'den Mutant'a kadar oyundaki en yüksek DPS destek yan silahıdır — asla kasaya kaldırma!",
            ],
            "avoidMistakes": [
                "Eternity/Masochist `Moon Lord`'a tek sınıfla girme — `Nullification Curse` savaş süresini 3–4 kat uzatır.",
                "Post-ML `Force` eşyalarını Moon Lord öncesi craftlamaya çalışma (`Crucible of the Cosmos` 25 `Luminite Bar` ister).",
            ],
        },
        {
            "id": "arc-8",
            "arcNumber": 8,
            "stage": "Post-ML",
            "title": "Arc 8: Post-Moon Lord & 8 Champion Anti-Grind Kısayolu",
            "subtitle": "Crucible of the Cosmos, Zenith, Champion drop kısayolu ve Eridanus",
            "bossRange": "8 Champions → Eridanus, Champion of Cosmos",
            "checklist": [
                {
                    "id": "a8-1",
                    "title": "`Crucible of the Cosmos`, `Zenith` & Lunar Zırhlar",
                    "detail": "`Ancient Manipulator` + `25x Luminite Bar` + alt istasyonlarla **`Crucible of the Cosmos`** ve **`Sigil of Champions`** yap; `Solar Flare Armor` + **`Zenith`** + `Celestial Starboard` hazırla.",
                    "items": ["Crucible of the Cosmos", "Sigil of Champions", "Solar Flare Armor", "Zenith", "Celestial Starboard"],
                },
                {
                    "id": "a8-2",
                    "title": "Anti-Grind: 8 Champion'dan Hazır Enchantment Düşür!",
                    "detail": "Tek tek onlarca Enchantment farmlamak yerine 8 Champion'ı kolaydan zora (Timber → Terra → Earth → Nature → Life → Death → Spirit → Will) kes — her Champion kendi Force'unun Enchantment'larını doğrudan düşürür!",
                    "items": ["Force of Timber", "Terra Force", "Force of Earth", "Force of Nature", "Force of Life", "Force of Death", "Force of Spirit", "Force of Will"],
                },
                {
                    "id": "a8-3",
                    "title": "Uzay Arenası & `Eridanus, Champion of Cosmos`",
                    "detail": "`Force of Spirit` + `Force of Death` + `Force of Life` + `Chalice of the Moon` ile Uzay'da `Eridanus` kes → **`Eridanium`** topla.",
                    "items": ["Eridanium"],
                },
                {
                    "id": "a8-4",
                    "title": "`Eridanus Armor` & **`Force of Cosmos`**",
                    "detail": "`Eridanium` ile 4-sınıf rotasyon zırhı **`Eridanus Armor`** ve 9. Force olan **`Force of Cosmos`** craftla.",
                    "items": ["Eridanus Armor", "Force of Cosmos"],
                },
            ],
            "fastFarmTips": [
                "Champion'ları birden fazla keserek eksik tüm Enchantment'ları toplayıp `Squirrel` NPC'den kopyalamak, Vanilla'da tek tek maden/zırh kasmaktan 5–10 kat hızlıdır!",
                "`Champion of Spirit` için `City Buster` kullanırken **arka plan çöl duvarını kırma** (doğal duvar gerekir).",
            ],
            "avoidMistakes": [
                "`Champion of Spirit`'te kalkan yansıtma fazında homing mermi sıkma — `Zenith` ve `Terraprisma` yansımaz.",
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
                    "title": "`Abominationn` Çoklu Farm → `Abominable Energy` & `Abominable Wand`",
                    "detail": "`Eridanus Armor` + `Force of Cosmos` + `Force of Spirit` + `Sparkling Adoration` ile `Abominationn`'ı birkaç kez kes: **`Abominable Wand`** (Cheat-Death!) ve 4 Mega-Soul için bol **`Abominable Energy`** topla.",
                    "items": ["Abominable Wand", "Abominable Energy"],
                },
                {
                    "id": "a9-2",
                    "title": "4 Mega-Soul Craftı (`Crucible of the Cosmos`)",
                    "detail": "`Abominable Energy` ile 4 ana sütunu birleştir: **`Soul of Terraria`** (9 Force), **`Soul of the Universe`** (4 Class Soul), **`Soul of Dimensions`** (5 Utility Soul) ve **`Soul of the Master`** (7 Eternity kombosu).",
                    "items": ["Soul of Terraria", "Soul of the Universe", "Soul of Dimensions", "Soul of the Master"],
                },
                {
                    "id": "a9-3",
                    "title": "`Styx Armor` + Final Silahlar + Soul Toggles Temizliği",
                    "detail": "**`Styx Armor`**, **`Styx Gazer`**, **`Gemini Glaives`** (veya `Staff of Unleashed Ocean`) craftla; tüm aksesuarları `Menacing` bas. Soul Toggles'tan **Minimal Effects Preset** açarak ekranı temizle.",
                    "items": ["Styx Armor", "Styx Gazer", "Gemini Glaives", "Staff of Unleashed Ocean"],
                },
                {
                    "id": "a9-4",
                    "title": "`Mutant` Zaferi → **`Soul of Eternity`**",
                    "detail": "`Mutant Presence` altında tanklık değil **Graze (`1.30x`) + `Abominable Wand` Revive + Saf DPS** kazanır! Mutant sonrası `Mutant Eye`, `Eternal Energy`, `The Penetrator` ve **`Soul of Eternity`** craftla!",
                    "items": ["Mutant Eye", "Eternal Energy", "The Penetrator", "Soul of Eternity"],
                },
            ],
            "fastFarmTips": [
                "`Abominationn`'ı ilk kestikten sonra `Styx Armor` + `Abominable Wand` kuşanıp 2.–3. kesimleri yarı sürede yapabilirsin.",
                "`Mutant` savaşında `Translucent Projectiles` + `Minimal Effects Preset` açık olmazsa kendi mermilerin ölümcül `Phantasmal Deathray`'leri gizler!",
            ],
            "avoidMistakes": [
                "Mutant'a `Warding` + `Solar Flare` saf tank build'iyle girme (`Mutant Presence` Defense & DR'yi %50 yarılar, dodge/lifesteal'i sıfırlar!).",
                "`Abominable Wand`'ı (Cheat-Death) takmadan Mutant Faz 2 / Masochist'e girme.",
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
            "title": "Pungent Eyeball (5x) + Battle Cry (10x)",
            "category": "Hızlı Drop",
            "detail": "Wall of Flesh drop'u `Pungent Eyeball` nadir mob spawn oranını 5 kat artırır; Mutant Mod `Battle Cry` ile birleştirildiğinde `Rod of Discord`, `Ectoplasm` ve Biome Mimic farmı dakikalara iner.",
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
            "detail": "`Urn of Souls` → `Coffin Roominator` (piramit oluşturma), `Ankh Charm` / `Terraspark` ikili aksesuar parçaları arası anlık takas, fazla `Life Crystal` / `Mana Crystal` → kalıcı can/mana yenileme yükseltmesi!",
            "items": ["Bottomless Shimmer Bucket", "Coffin Roominator", "Ankh Charm"],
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

ARCH_FROM_CLASS_KEY = {
    "melee": "Melee",
    "ranged": "Ranged",
    "magic": "Magic",
    "summoner": "Summon",
    "mixed": "Multiclass",
}


def synthesize_class_candidate(boss: sb.BossProfile, class_key: str, ref_cand: sb.CandidateBuild) -> sb.CandidateBuild:
    """
    Create a genuinely OP, strictly progression-gated CandidateBuild for any
    missing class track (melee, ranged, magic, summoner, mixed) at boss.index.
    """
    o = boss.index
    arch = ARCH_FROM_CLASS_KEY[class_key]
    ref_et = ref_cand.reforge_eternity
    ref_ma = ref_cand.reforge_masochist
    ref_no = "Menacing" if class_key == "summoner" else ref_cand.reforge_normal

    # Stage-curated OP weapons, armors, and class-core accessories (strictly gated!)
    if o <= 2:
        spec = {
            "melee": ("Starfury + Blade of Grass", "`Starfury` + `Blade of Grass`", "`Platinum Armor`", "`Hermes Boots`, `Cloud in a Bottle`, `Jungle Enchantment`, `Tungsten Enchantment`, `Cactus Enchantment`"),
            "ranged": ("Piercing Jester Bow", "`Platinum/Gold Bow` (`Jester's Arrow`) + `Boomstick`", "`Platinum Armor`", "`Hermes Boots`, `Cloud in a Bottle`, `Jungle Enchantment`, `Boreal Wood Enchantment`, `Cactus Enchantment`"),
            "magic": ("Gem Staff + Vilethorn", "`Diamond Staff` + `Vilethorn`", "`Jungle Armor`", "`Hermes Boots`, `Cloud in a Bottle`, `Jungle Enchantment`, `Copper Enchantment`, `Cactus Enchantment`"),
            "summoner": ("Snapthorn + Flinx Summoner", "`Snapthorn` + `Flinx Staff`", "`Platinum Armor`", "`Hermes Boots`, `Cloud in a Bottle`, `Jungle Enchantment`, `Cactus Enchantment`, `Silver Enchantment`"),
            "mixed": ("Boomstick + Snapthorn Hibrit", "`Boomstick` + `Snapthorn` + `Flinx Staff`", "`Platinum Armor`", "`Hermes Boots`, `Cloud in a Bottle`, `Jungle Enchantment`, `Boreal Wood Enchantment`, `Cactus Enchantment`"),
        }[class_key]
    elif o <= 4:
        dash = "`Shield of Cthulhu`" if o == 4 else "`Jungle Enchantment`"
        spec = {
            "melee": ("Blade of Grass + Silver Parry", "`Blade of Grass` + `Starfury`", "`Platinum Armor`", f"`Spectre Boots`, `Slimy Shield`, {dash}, `Silver Enchantment`, `Tungsten Enchantment`"),
            "ranged": ("Boomstick + Frostburn Ranger", "`Boomstick` + `Tendon/Demon Bow` (`Frostburn Arrow`)", "`Platinum Armor`", f"`Spectre Boots`, `Slimy Shield`, {dash}, `Ninja Enchantment`, `Cactus Enchantment`"),
            "magic": ("Diamond Staff + Vilethorn Mage", "`Diamond Staff` + `Vilethorn`", "`Jungle Armor`", f"`Spectre Boots`, `Slimy Shield`, {dash}, `Copper Enchantment`, `Silver Enchantment`"),
            "summoner": ("Snapthorn + Flinx Summoner", "`Snapthorn` + `Flinx Staff`", "`Platinum Armor`", f"`Spectre Boots`, `Slimy Shield`, {dash}, `Cactus Enchantment`, `Gladiator Enchantment`"),
            "mixed": ("Snapthorn + Boomstick Hibrit", "`Boomstick` + `Snapthorn` + `Flinx Staff`", "`Platinum Armor`", f"`Spectre Boots`, `Slimy Shield`, {dash}, `Cactus Enchantment`, `Gladiator Enchantment`"),
        }[class_key]
    elif o <= 6:
        spec = {
            "melee": ("Ball O' Hurt + Blade of Grass Melee", "`Leash of Cthulhu` + `Blade of Grass`", "`Platinum Armor`", "`Shield of Cthulhu`, `Spectre Boots`, `Tungsten Enchantment`, `Cactus Enchantment`, `Silver Enchantment`"),
            "ranged": ("Jester Bow Piercing Ranger", "`Demon/Tendon Bow` (`Jester's Arrow`) + `Boomstick`", "`Platinum Armor`", "`Shield of Cthulhu`, `Spectre Boots`, `Slimy Shield`, `Ninja Enchantment`, `Cactus Enchantment`"),
            "magic": ("Demon Scythe + Vilethorn Mage", "`Demon Scythe` + `Vilethorn`", "`Jungle Armor`", "`Shield of Cthulhu`, `Spectre Boots`, `Slimy Shield`, `Copper Enchantment`, `Cactus Enchantment`"),
            "summoner": ("Snapthorn + Vampire Frog Summoner", "`Snapthorn` + `Vampire Frog Staff`", "`Platinum Armor`", "`Shield of Cthulhu`, `Spectre Boots`, `Slimy Shield`, `Cactus Enchantment`, `Gladiator Enchantment`"),
            "mixed": ("Demon Scythe + Jester Hibrit", "`Demon Scythe` + `Tendon/Demon Bow` (`Jester's Arrow`) + `Snapthorn`", "`Jungle Armor`", "`Shield of Cthulhu`, `Spectre Boots`, `Slimy Shield`, `Cactus Enchantment`, `Silver Enchantment`"),
        }[class_key]
    elif o == 7:
        spec = {
            "melee": ("Volcano + Molten Aura Melee", "`Volcano` + `Leash of Cthulhu`", "`Molten Armor`", "`Shield of Cthulhu`, `Lightning Boots`, `Worm Scarf`, `Molten Enchantment`, `Bezoar`"),
            "ranged": ("Star Cannon + Boomstick Ranger", "`Star Cannon` + `Boomstick`", "`Crimson Armor`", "`Shield of Cthulhu`, `Lightning Boots`, `Worm Scarf`, `Bezoar`, `Fossil Enchantment`"),
            "magic": ("Demon Scythe + Space Gun Mage", "`Demon Scythe` + `Space Gun`", "`Jungle Armor`", "`Shield of Cthulhu`, `Lightning Boots`, `Worm Scarf`, `Bezoar`, `Fossil Enchantment`"),
            "summoner": ("Obsidian Whip-Stack Summoner", "`Snapthorn` + `Imp Staff`", "`Obsidian Armor`", "`Shield of Cthulhu`, `Lightning Boots`, `Worm Scarf`, `Bezoar`, `Fossil Enchantment`"),
            "mixed": ("Crimson Star Cannon + Imp Hibrit", "`Star Cannon` + `Imp Staff` + `Snapthorn`", "`Crimson Armor`", "`Shield of Cthulhu`, `Lightning Boots`, `Worm Scarf`, `Bezoar`, `Fossil Enchantment`"),
        }[class_key]
    elif o == 8:
        spec = {
            "melee": ("Volcano + Molten Melee", "`Volcano` + `Leash of Cthulhu`", "`Molten Armor`", "`Shield of Cthulhu`, `Terraspark Boots`, `Worm Scarf`, `Molten Enchantment`, `Fossil Enchantment`"),
            "ranged": ("Hive Pack + Bee's Knees Ranger", "`The Bee's Knees` + `Star Cannon`", "`Crimson Armor`", "`Shield of Cthulhu`, `Terraspark Boots`, `Hive Pack`, `Bee Enchantment`, `Worm Scarf`"),
            "magic": ("Demon Scythe + Bee Magic", "`Demon Scythe` + `Space Gun`", "`Jungle Armor`", "`Shield of Cthulhu`, `Terraspark Boots`, `Worm Scarf`, `Copper Enchantment`, `Fossil Enchantment`"),
            "summoner": ("Obsidian Whip + Hornet Summoner", "`Snapthorn` + `Imp Staff`", "`Obsidian Armor`", "`Shield of Cthulhu`, `Terraspark Boots`, `Hive Pack`, `Bee Enchantment`, `Fossil Enchantment`"),
            "mixed": ("Bee's Knees + Imp Hibrit", "`The Bee's Knees` + `Imp Staff` + `Snapthorn`", "`Crimson Armor`", "`Shield of Cthulhu`, `Terraspark Boots`, `Hive Pack`, `Bee Enchantment`, `Worm Scarf`"),
        }[class_key]
    elif o <= 10:
        spec = {
            "melee": ("Night's Edge + Molten Melee", "`Night's Edge` + `Sunfury`", "`Molten Armor`", "`Shield of Cthulhu`, `Terraspark Boots`, `Necromantic Brew`, `Molten Enchantment`, `Worm Scarf`"),
            "ranged": ("Hellwing / Bee's Knees Ranger", "`Hellwing Bow` + `Star Cannon`", "`Necro Armor`", "`Shield of Cthulhu`, `Terraspark Boots`, `Necromantic Brew`, `Worm Scarf`, `Fossil Enchantment`"),
            "magic": ("Water Bolt + Demon Scythe Mage", "`Demon Scythe` + `Water Bolt`", "`Jungle Armor`", "`Shield of Cthulhu`, `Terraspark Boots`, `Necromantic Brew`, `Worm Scarf`, `Fossil Enchantment`"),
            "summoner": ("Spinal Tap + Obsidian Summoner", "`Spinal Tap` + `Imp Staff`", "`Obsidian Armor`", "`Shield of Cthulhu`, `Terraspark Boots`, `Necromantic Brew`, `Necro Enchantment`, `Fossil Enchantment`"),
            "mixed": ("Star Cannon + Spinal Tap Hibrit", "`Star Cannon` + `Spinal Tap` + `Imp Staff`", "`Necro Armor`", "`Shield of Cthulhu`, `Terraspark Boots`, `Necromantic Brew`, `Bee Enchantment`, `Worm Scarf`"),
        }[class_key]
    elif o == 11:
        spec = {
            "melee": ("Night's Edge + Molten Melee", "`Night's Edge` + `Sunfury`", "`Molten Armor`", "`Zephyr Boots`, `Supreme Deathbringer Fairy`, `Molten Enchantment`, `Worm Scarf`, `Fossil Enchantment`"),
            "ranged": ("Hellwing Bow + Beenades Ranger", "`Hellwing Bow` + `Star Cannon`", "`Necro Armor`", "`Zephyr Boots`, `Supreme Deathbringer Fairy`, `Bee Enchantment`, `Worm Scarf`, `Fossil Enchantment`"),
            "magic": ("Demon Scythe + Nekomi Mage", "`Demon Scythe` + `Water Bolt`", "`Nekomi Armor`", "`Zephyr Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Worm Scarf`, `Fossil Enchantment`"),
            "summoner": ("Spinal Tap + Obsidian Summoner", "`Spinal Tap` + `Imp Staff`", "`Obsidian Armor`", "`Zephyr Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Necro Enchantment`, `Fossil Enchantment`"),
            "mixed": ("Nekomi Graze + Hellwing Multiclass", "`Hellwing Bow` + `Star Cannon` + `Imp Staff`", "`Nekomi Armor`", "`Zephyr Boots`, `Supreme Deathbringer Fairy`, `Sparkling Adoration`, `Worm Scarf`, `Fossil Enchantment`"),
        }[class_key]
    elif o <= 14:
        wings = "`Gelic Wings`" if o >= 13 else "`Frozen Wings`"
        spec = {
            "melee": ("Shadowflame + Titanium Melee", "`Shadowflame Knife` + `Drippler Crippler` + `Golden Shower`", "`Titanium Armor`", f"{wings}, `Zephyr Boots`, `Wizard Enchantment`, `Titanium Enchantment`, `Warrior Emblem`, `Worm Scarf`"),
            "ranged": ("Wizard+Adamantite Dart/Stormbow Ranger", "`Daedalus Stormbow` (`Holy/Jester's Arrow`) + `Dart Rifle/Pistol` + `Golden Shower`", "`Adamantite Armor`", f"{wings}, `Zephyr Boots`, `Wizard Enchantment`, `Adamantite Enchantment`, `Ranger Emblem`, `Worm Scarf`"),
            "magic": ("Wizard+Forbidden Sky Fracture Mage", "`Sky Fracture` + `Crystal Serpent` + `Golden Shower`", "`Forbidden Armor`", f"{wings}, `Zephyr Boots`, `Wizard Enchantment`, `Forbidden Enchantment`, `Sorcerer Emblem`, `Mana Cloak`"),
            "summoner": ("Cool Whip + Sanguine Summoner", "`Cool Whip` + `Sanguine Staff` + `Golden Shower`", "`Spider Armor`", f"{wings}, `Zephyr Boots`, `Wizard Enchantment`, `Palladium Enchantment`, `Sparkling Adoration`, `Worm Scarf`"),
            "mixed": ("Wizard+Adamantite Sanguine+Dart Hibrit", "`Dart Rifle/Pistol` (`Ichor/Crystal Darts`) + `Sanguine Staff` + `Golden Shower`", "`Titanium Armor`", f"{wings}, `Zephyr Boots`, `Sparkling Adoration`, `Wizard Enchantment`, `Adamantite Enchantment`, `Supreme Deathbringer Fairy`"),
        }[class_key]
    elif o <= 16:
        arm_def = "`Hallowed Armor`" if o == 16 else "`Titanium Armor`"
        extra_acc = "`Reinforced Plating`" if o == 16 else "`Remote Control`"
        spec = {
            "melee": ("Shadowflame + Light Disc Melee", "`Shadowflame Knife` + `Drippler Crippler` + `Golden Shower`", arm_def, f"`Gelic Wings`, `Zephyr Boots`, `Wizard Enchantment`, `Titanium Enchantment`, `Barbarian's Essence`, {extra_acc}"),
            "ranged": ("Wizard+Adamantite Megashark Ranger", "`Megashark` (`Ichor/Crystal Bullets`) + `Super Star Shooter` + `Golden Shower`", arm_def, f"`Gelic Wings`, `Zephyr Boots`, `Wizard Enchantment`, `Adamantite Enchantment`, `Sharpshooter's Essence`, {extra_acc}"),
            "magic": ("Refractor / Sky Fracture Mage", ("`Refractor Blaster`" if o == 16 else "`Sky Fracture`") + " + `Golden Shower`", arm_def, f"`Gelic Wings`, `Zephyr Boots`, `Wizard Enchantment`, `Forbidden Enchantment`, `Apprentice's Essence`, {extra_acc}"),
            "summoner": ("Durendal + Sanguine Summoner", "`Durendal` + `Sanguine Staff` + `Golden Shower`", "`Hallowed Armor`", f"`Gelic Wings`, `Zephyr Boots`, `Occultist's Essence`, `Wizard Enchantment`, `Palladium Enchantment`, {extra_acc}"),
            "mixed": ("Hallowed Megashark + Sanguine Hibrit", "`Megashark` (`Ichor/Crystal Bullets`) + `Sanguine Staff` + `Golden Shower`", arm_def, f"`Gelic Wings`, `Zephyr Boots`, `Wizard Enchantment`, `Adamantite Enchantment`, `Sparkling Adoration`, {extra_acc}"),
        }[class_key]
    elif o <= 18:
        spec = {
            "melee": ("Terra Blade / True Night's Edge Melee", ("`Terra Blade`" if o == 18 else "`True Night's Edge`") + " + `Golden Shower`", "`Hallowed Armor`", "`Butterfly Wings`, `Aeolus Boots`, `Dubious Circuitry`, `Wizard Enchantment`, `Titanium Enchantment`, `Barbarian's Essence`"),
            "ranged": ("Chlorophyte Megashark Ranger", "`Megashark` (`Chlorophyte Bullets`) + `Chlorophyte Shotbow` + `Golden Shower`", "`Hallowed Armor`", "`Butterfly Wings`, `Aeolus Boots`, `Dubious Circuitry`, `Wizard Enchantment`, `Adamantite Enchantment`, `Bionomic Cluster`"),
            "magic": ("Refractor Blaster + Chlorophyte Mage", "`Refractor Blaster` + `Golden Shower`", "`Hallowed Armor`", "`Butterfly Wings`, `Aeolus Boots`, `Dubious Circuitry`, `Wizard Enchantment`, `Adamantite Enchantment`, `Apprentice's Essence`"),
            "summoner": ("Durendal + Sanguine Summoner", "`Durendal` + `Sanguine Staff` + `Golden Shower`", "`Hallowed Armor`", "`Butterfly Wings`, `Aeolus Boots`, `Dubious Circuitry`, `Bionomic Cluster`, `Pure Heart`, `Occultist's Essence`"),
            "mixed": ("Hallowed Megashark + Sanguine Hibrit", "`Megashark` (`Chlorophyte Bullets`) + `Sanguine Staff` + `Golden Shower`", "`Hallowed Armor`", "`Butterfly Wings`, `Aeolus Boots`, `Dubious Circuitry`, `Bionomic Cluster`, `Wizard Enchantment`, `Adamantite Enchantment`"),
        }[class_key]
    elif o == 19:
        spec = {
            "melee": ("Terra Blade + Wizard+Spectre Melee", "`Terra Blade` + `The Dicer` + `Golden Shower`", "`Hallowed Armor`", "`Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment`, `Spectre Enchantment`, `Lump of Flesh`"),
            "ranged": ("Snowman Cannon + Shroomite Ranger", "`Snowman Cannon` (`Rocket III`) + `Megashark` + `Golden Shower`", "`Shroomite Armor`", "`Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment`, `Shroomite Enchantment`, `Sharpshooter's Essence`"),
            "magic": ("Razorpine + Spectre Mage", "`Razorpine` + `Golden Shower`", "`Spectre Armor`", "`Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment`, `Spectre Enchantment`, `Apprentice's Essence`"),
            "summoner": ("Dark Harvest + Raven Summoner", "`Dark Harvest` + `Raven Staff` + `Golden Shower`", "`Spooky Armor`", "`Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment`, `Spooky Enchantment`, `Occultist's Essence`"),
            "mixed": ("Terra Blade + Raven + Spectre Hibrit", "`Terra Blade` + `Raven Staff` + `Golden Shower`", "`Hallowed Armor`", "`Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment`, `Spectre Enchantment`, `Lump of Flesh`"),
        }[class_key]
    elif o == 20:
        spec = {
            "melee": ("Valhalla Mix + Terra Blade Melee", "`Terra Blade` + `Influx Waver` + `Golden Shower`", "`Beetle Armor`", "`Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment`, `Beetle Enchantment`, `Lump of Flesh`"),
            "ranged": ("Snowman Cannon + Shroomite Ranger", "`Snowman Cannon` (`Rocket III`) + `Chain Gun` + `Golden Shower`", "`Shroomite Armor`", "`Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment`, `Beetle Enchantment`, `Sharpshooter's Essence`"),
            "magic": ("Razorpine + Spectre Mage", "`Razorpine` + `Laser Machinegun` + `Golden Shower`", "`Spectre Armor`", "`Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment`, `Spectre Enchantment`, `Apprentice's Essence`"),
            "summoner": ("Dark Harvest + Xeno Summoner", "`Dark Harvest` + `Xeno Staff` + `Golden Shower`", "`Spooky Armor`", "`Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment`, `Spooky Enchantment`, `Occultist's Essence`"),
            "mixed": ("Terra Blade + Xeno + Beetle Hibrit", "`Terra Blade` + `Xeno Staff` + `Golden Shower`", "`Beetle Armor`", "`Spooky Wings`, `Master Ninja Gear`, `Dubious Circuitry`, `Wizard Enchantment`, `Beetle Enchantment`, `Pure Heart`"),
        }[class_key]
    elif o <= 22:
        spec = {
            "melee": ("Beetle + Terra Blade Melee", "`Terra Blade` + `Influx Waver` + `Betsy's Wrath`", "`Beetle Armor`", "`Betsy's Wings`, `Betsy's Heart`, `Aeolus Boots`, `Wizard Enchantment`, `Beetle Enchantment`, `Dubious Circuitry`"),
            "ranged": ("Betsy's Heart + Snowman/Tsunami Ranger", ("`Tsunami` (`Venom/Ichor Arrows`)" if o == 22 else "`Snowman Cannon` (`Rocket III`)") + " + `Betsy's Wrath`", "`Shroomite Armor`", "`Betsy's Wings`, `Betsy's Heart`, `Aeolus Boots`, `Wizard Enchantment`, `Spectre Enchantment`, `Dubious Circuitry`"),
            "magic": ("Razorblade / Razorpine Mage", ("`Razorblade Typhoon`" if o == 22 else "`Razorpine`") + " + `Betsy's Wrath`", "`Spectre Armor`", "`Betsy's Wings`, `Betsy's Heart`, `Sparkling Adoration`, `Wizard Enchantment`, `Spectre Enchantment`, `Dubious Circuitry`"),
            "summoner": ("Dark Harvest + Xeno Summoner", "`Dark Harvest` + `Xeno Staff` + `Betsy's Wrath`", "`Spooky Armor`", "`Betsy's Wings`, `Betsy's Heart`, `Aeolus Boots`, `Wizard Enchantment`, `Spooky Enchantment`, `Dubious Circuitry`"),
            "mixed": ("Betsy's Heart + Xeno + Snowman/Typhoon Hibrit", ("`Razorblade Typhoon`" if o == 22 else "`Snowman Cannon` (`Rocket III`)") + " + `Xeno Staff` + `Betsy's Wrath`", "`Gaia Armor`" if o == 22 else "`Beetle Armor`", "`Betsy's Wings`, `Betsy's Heart`, `Sparkling Adoration`, `Wizard Enchantment`, `Spectre Enchantment`, `Dubious Circuitry`"),
        }[class_key]
    elif o == 23:
        spec = {
            "melee": ("Beetle + Terra Blade Melee", "`Terra Blade` + `Influx Waver` + `Betsy's Wrath`", "`Beetle Armor`", "`Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Wizard Enchantment`, `Beetle Enchantment`, `Dubious Circuitry`"),
            "ranged": ("Tsunami / Eventide + Shroomite Ranger", "`Tsunami` (`Holy Arrows`) + `Eventide` + `Betsy's Wrath`", "`Shroomite Armor`", "`Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Wizard Enchantment`, `Spectre Enchantment`, `Sharpshooter's Essence`"),
            "magic": ("Razorblade Typhoon + Spectre Mage", "`Razorblade Typhoon` + `Betsy's Wrath`", "`Spectre Armor`", "`Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Wizard Enchantment`, `Tin Enchantment`, `Apprentice's Essence`"),
            "summoner": ("Kaleidoscope + Terraprisma Summoner", "`Kaleidoscope` + `Dark Harvest` + `Terraprisma` + `Betsy's Wrath`", "`Spooky Armor`", "`Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Wizard Enchantment`, `Spooky Enchantment`, `Occultist's Essence`"),
            "mixed": ("Gaia Terraprisma + Tsunami Multiclass", "`Tsunami` (`Holy Arrows`) + `Terraprisma` + `Kaleidoscope` + `Dark Harvest` + `Betsy's Wrath`", "`Gaia Armor`", "`Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Wizard Enchantment`, `Spectre Enchantment`, `Dubious Circuitry`"),
        }[class_key]
    elif o == 24:
        spec = {
            "melee": ("Beetle Shell + Daybreak Melee", "`Daybreak` + `Solar Eruption` + `Betsy's Wrath`", "`Beetle Armor`", "`Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Galactic Globe`, `Wizard Enchantment`, `Beetle Enchantment`"),
            "ranged": ("Shroomite + Phantasm Ranger", "`Phantasm` (`Holy Arrows`) + `Vortex Beater` + `Betsy's Wrath`", "`Shroomite Armor`", "`Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Galactic Globe`, `Sharpshooter's Essence`, `Recon Scope`"),
            "magic": ("Spectre + Nebula Blaze Mage", "`Nebula Blaze` + `Razorblade Typhoon` + `Betsy's Wrath`", "`Spectre Armor`", "`Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Galactic Globe`, `Wizard Enchantment`, `Spectre Enchantment`"),
            "summoner": ("Spooky + Kaleidoscope + Terraprisma Summoner", "`Kaleidoscope` + `Dark Harvest` + `Terraprisma` + `Betsy's Wrath`", "`Spooky Armor`", "`Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Galactic Globe`, `Wizard Enchantment`, `Spooky Enchantment`"),
            "mixed": ("Gaia 4-Class Pillar Rotation", "`Daybreak` + `Phantasm` (`Holy Arrows`) + `Nebula Blaze` + `Terraprisma` + `Kaleidoscope` + `Dark Harvest` + `Betsy's Wrath`", "`Gaia Armor`", "`Empress Wings`, `Soaring Insignia`, `Heart of the Master`, `Galactic Globe`, `Wizard Enchantment`, `Spectre Enchantment`"),
        }[class_key]
    elif o <= 33:
        # Pick strongest 2 unlocked Forces (never gating ahead!)
        unlocked_forces = [
            f for f, min_o in [
                ("Force of Spirit", 32), ("Force of Death", 31), ("Force of Life", 30),
                ("Force of Nature", 29), ("Force of Earth", 28), ("Terra Force", 27), ("Force of Timber", 26),
            ]
            if min_o <= o
        ]
        f1 = f"`{unlocked_forces[0]}`" if len(unlocked_forces) >= 1 else "`Spectre Enchantment`"
        f2 = f"`{unlocked_forces[1]}`" if len(unlocked_forces) >= 2 else "`Galactic Globe`"
        f3 = f"`{unlocked_forces[2]}`" if len(unlocked_forces) >= 3 else "`Beetle Enchantment`"
        accs_pml = f"`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, {f1}, {f2}, {f3}"
        spec = {
            "melee": ("Solar + Zenith Melee", "`Zenith` + `Terraprisma` + `Betsy's Wrath`", "`Solar Flare Armor`", accs_pml),
            "ranged": ("Vortex + S.D.M.G. / Dragon's Breath Ranger", "`S.D.M.G.` (`Chlorophyte Bullets`) + `Dragon's Breath` + `Betsy's Wrath`", "`Vortex Armor`", accs_pml),
            "magic": ("Nebula + Last Prism Mage", "`Last Prism` + `Lunar Flare` + `Betsy's Wrath`", "`Nebula Armor`", accs_pml),
            "summoner": ("Stardust + Kaleidoscope + Terraprisma Summoner", "`Kaleidoscope` + `Terraprisma` + `Stardust Dragon Staff` + `Betsy's Wrath`", "`Stardust Armor`", accs_pml),
            "mixed": ("Solar Zenith + Terraprisma Multiclass", "`Zenith` + `Terraprisma` + `Kaleidoscope` + `Betsy's Wrath`", "`Solar Flare Armor`", accs_pml),
        }[class_key]
    elif o == 34:
        accs_abom = "`Celestial Starboard`, `Soaring Insignia`, `Chalice of the Moon`, `Heart of the Master`, `Force of Cosmos`, `Force of Spirit`, `Sparkling Adoration`"
        spec = {
            "melee": ("Solar + Zenith + Force of Cosmos Melee", "`Zenith` + `Betsy's Wrath`", "`Solar Flare Armor`", accs_abom),
            "ranged": ("Vortex + Dragon's Breath / S.D.M.G. Ranger", "`Dragon's Breath` + `S.D.M.G.` (`Chlorophyte Bullets`) + `Betsy's Wrath`", "`Vortex Armor`", accs_abom),
            "magic": ("Nebula + Last Prism + Force of Cosmos Mage", "`Last Prism` + `Betsy's Wrath`", "`Nebula Armor`", accs_abom),
            "summoner": ("Stardust + Kaleidoscope + Terraprisma Summoner", "`Kaleidoscope` + `Terraprisma` + `Betsy's Wrath`", "`Stardust Armor`", accs_abom),
            "mixed": ("Eridanus 4-Class Rotation + Force of Cosmos", "`Zenith` + `S.D.M.G.` (`Chlorophyte Bullets`) + `Last Prism` + `Terraprisma` + `Betsy's Wrath`", "`Eridanus Armor`", accs_abom),
        }[class_key]
    else:
        accs_mut = "`Soul of the Universe`, `Soul of Dimensions`, `Soul of Terraria`, `Soul of the Master`, `Abominable Wand`, `Sparkling Adoration`, `Soaring Insignia`"
        spec = {
            "melee": ("Solar + The Blender Melee", "`The Blender` + `Zenith`", "`Solar Flare Armor`", accs_mut),
            "ranged": ("Vortex + Dragon's Breath / S.D.M.G. Ranger", "`Dragon's Breath` + `S.D.M.G.` (`Chlorophyte Bullets`)", "`Vortex Armor`", accs_mut),
            "magic": ("Nebula + Last Prism / Styx Mage", "`Last Prism` + `Lunar Flare`", "`Nebula Armor`", accs_mut),
            "summoner": ("Stardust + Kaleidoscope + Unleashed Ocean Summoner", "`Kaleidoscope` + `Staff of Unleashed Ocean` + `Terraprisma`", "`Stardust Armor`", accs_mut),
            "mixed": ("Styx Graze + Abominable Wand + Mega Souls", "`Styx Gazer` + `Gemini Glaives` + `The Blender`", "`Styx Armor`", accs_mut),
        }[class_key]

    bname, weps, arm, accs = spec
    # Calibrate realistic class stats relative to the boss's reference build
    def_delta = {"melee": +6, "ranged": -2, "magic": -6, "summoner": -8, "mixed": 0}[class_key]
    dr_delta = {"melee": +0.05, "ranged": 0.0, "magic": -0.02, "summoner": -0.03, "mixed": 0.0}[class_key]
    crit_val = 0.12 if class_key == "summoner" else ref_cand.crit_chance
    homing_delta = {"melee": -0.5, "ranged": +0.1, "magic": -0.2, "summoner": +0.5, "mixed": +0.2}[class_key]
    burst_delta = {"melee": -0.2, "ranged": +0.0, "magic": +0.1, "summoner": -0.4, "mixed": +0.1}[class_key]
    pierce_delta = {"melee": +0.2, "ranged": -0.1, "magic": +0.1, "summoner": -0.3, "mixed": +0.1}[class_key]
    cls_cov = 4 if (class_key == "mixed" and o in (24, 34, 35)) else (2 if class_key == "mixed" else 1)

    return sb.CandidateBuild(
        name=bname,
        archetype=arch,
        weapons=weps,
        armor=arm,
        accessories=accs,
        reforge_normal=ref_no,
        reforge_eternity="Menacing" if (class_key == "summoner" and o >= 16) else ref_et,
        reforge_masochist="Menacing" if (class_key == "summoner" and o >= 22) else ref_ma,
        hp=ref_cand.hp,
        defense=max(12, ref_cand.defense + def_delta),
        dr=min(0.70, max(0.0, ref_cand.dr + dr_delta)),
        dodge=ref_cand.dodge if "`Hallowed Armor`" in arm else 0.0,
        dmg_bonus=ref_cand.dmg_bonus,
        crit_chance=crit_val,
        armor_pen=ref_cand.armor_pen if o != 35 else 15,
        graze_mult=1.30 if "`Abominable Wand`" in accs else (1.25 if "`Sparkling Adoration`" in accs else 1.0),
        has_revive=any(k in accs for k in ("Fossil Enchantment", "Spectre Enchantment", "Force of Spirit", "Abominable Wand")),
        lifesteal_score=ref_cand.lifesteal_score,
        burst_base=min(9.9, max(5.5, ref_cand.burst_base + burst_delta - 0.25)),
        pierce_base=min(9.9, max(4.5, ref_cand.pierce_base + pierce_delta - 0.20)),
        homing_base=min(9.9, max(4.5, ref_cand.homing_base + homing_delta - 0.15)),
        mobility_base=min(9.9, max(6.0, ref_cand.mobility_base - 0.15)),
        sustain_base=min(9.8, max(5.5, ref_cand.sustain_base - 0.20)),
        debuff_base=min(9.8, max(5.0, ref_cand.debuff_base - 0.20)),
        synergy_base=min(9.8, max(6.0, ref_cand.synergy_base - 0.25)),
        classes_covered=cls_cov,
        dot_reliant=False,
        reflection_risk=(o == 31 and class_key == "ranged"),
        eternity_dep=ref_cand.eternity_dep * 0.85,
        masochist_edge=ref_cand.masochist_edge * 0.85,
    )


def build_five_class_candidates(boss: sb.BossProfile) -> List[Tuple[str, sb.CandidateBuild]]:
    """Return exactly 5 (class_key, CandidateBuild) pairs for a boss: melee, ranged, magic, summoner, mixed."""
    existing = sb.CANDIDATES[boss.index]
    by_class: Dict[str, sb.CandidateBuild] = {}

    # Score existing candidates in Eternity to keep the best one if two share a classKey
    scored_ex = sorted(
        existing,
        key=lambda c: float(sb.score_build(c, boss, "eternity")["score"]),
        reverse=True,
    )
    ref_top = scored_ex[0]

    for c in scored_ex:
        ck = CLASS_KEY_FROM_ARCH.get(c.archetype, "mixed")
        if ck not in by_class:
            by_class[ck] = c

    result: List[Tuple[str, sb.CandidateBuild]] = []
    for ck in ("melee", "ranged", "magic", "summoner", "mixed"):
        if ck in by_class:
            result.append((ck, by_class[ck]))
        else:
            result.append((ck, synthesize_class_candidate(boss, ck, ref_top)))
    return result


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
                "why": "Truffle Worm ile Duke Fishron çağır; +%20 hasarlı Mutant Antibodies, Razorblade Typhoon ve kalıcı güçlendirilmiş Shrimpy Truffle al.",
            },
            {
                "arc": "Arc 8–9 (Post-ML → Soul of Eternity)",
                "verdict": "ZORUNLU",
                "where": "Crucible of the Cosmos + Squirrel NPC",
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
                    "gate": "Post-Moon Lord (`Crucible of the Cosmos`)",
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


def export_all() -> None:
    sprites: Dict[str, Dict[str, str]] = {}

    def register(name: str, cat_hint: str) -> None:
        if name and name not in sprites:
            sprites[name] = make_sprite_entry(name, cat_hint)

    bosses_out = []
    for boss in sb.BOSSES:
        meta = BOSS_META[boss.index]
        five_cands = sb.build_five_class_candidates(boss)

        register(boss.name, "boss")
        register(str(meta["summon"]), "summon")
        et_drop = dict(meta["eternityDrop"])  # type: ignore[arg-type]
        register(str(et_drop["name"]), "accessory")

        # Pre-compute loadout components for all 5 class candidates (v3 real-stat engine!)
        prepped = []
        for c in five_cands:
            ck = c.class_key or CLASS_KEY_FROM_ARCH.get(c.archetype, "mixed")
            raw_w_list = extract_backtick_items(c.weapons)
            a_list = extract_backtick_items(c.armor)
            raw_acc_list = extract_backtick_items(c.accessories)
            primary_armor = a_list[0] if a_list else c.armor
            w_list, support_list, weapon_ammo, promoted_alts, is_rotation, rotation_note = build_support_weapons(
                boss, raw_w_list, primary_armor, c.archetype, c.classes_covered
            )
            # Include explicit support_weapons from v3 CandidateBuild
            for sw in sb.parse_backtick_items(c.support_weapons):
                if sw not in support_list and sw not in w_list:
                    support_list.append(sw)
            armor_pieces, is_mixed_armor, armor_note = build_armor_mix(boss, primary_armor, c.archetype)
            accs_by_diff = {
                dk: sb.adapt_accessories_for_diff(raw_acc_list, boss.index, dk)
                for dk in sb.DIFFICULTY_KEYS
            }
            prepped.append((ck, c, w_list, support_list, weapon_ammo, promoted_alts, is_rotation, rotation_note, armor_pieces, is_mixed_armor, armor_note, accs_by_diff))

        # Score all 5 class candidates across all 4 difficulties (classic, expert, eternity, masochist)!
        diff_maps: Dict[str, Dict[str, Dict[str, object]]] = {}
        winners: Dict[str, str] = {}
        for dk in sb.DIFFICULTY_KEYS:
            scored_list = []
            for ck, c, w_list, support_list, _, _, _, _, armor_pieces, _, _, accs_by_diff in prepped:
                scored_list.append(sb.score_build(c, boss, dk, equipped_accessories=accs_by_diff[dk]))
            scored_list.sort(key=lambda x: (-float(x["score"]), str(x["build"])))
            winners[dk] = str(scored_list[0]["build"])
            diff_maps[dk] = {str(entry["build"]): entry for entry in scored_list}

        builds_out = []
        for ck, c, w_list, support_list, weapon_ammo, promoted_alts, is_rotation, rotation_note, armor_pieces, is_mixed_armor, armor_note, accs_by_diff in prepped:
            for item in w_list:
                register(item, "weapon")
            for ammo_item in weapon_ammo.values():
                register(ammo_item, "weapon")
            for palt in promoted_alts:
                register(palt, "weapon")
            for item in support_list:
                register(item, "weapon")
            for item in armor_pieces:
                register(item, "armor")
            for d_accs in accs_by_diff.values():
                for item in d_accs:
                    register(item, "accessory")

            winner_for = [k for k in sb.DIFFICULTY_KEYS if winners[k] == c.name]

            scores_obj = {}
            item_breakdown_obj = {}
            for dk in sb.DIFFICULTY_KEYS:
                e = diff_maps[dk][c.name]
                scores_obj[dk] = {
                    "total": e["score"],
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
                }
                bd = compute_item_breakdown(
                    boss, dk, c, scores_obj[dk], w_list, support_list, armor_pieces,
                    is_mixed_armor, accs_by_diff[dk], weapon_ammo, promoted_alts
                )
                for entry in bd:
                    alt_cat = "weapon" if entry["slot"] in ("weapon", "support") else str(entry["slot"])
                    for alt in entry["alternatives"]:  # type: ignore[index]
                        register(str(alt["name"]), alt_cat)
                item_breakdown_obj[dk] = bd

            et_stats = diff_maps["eternity"][c.name]
            eq_et = sb.aggregate_equipment_stats(c.armor, accs_by_diff["eternity"], support_list, boss, True)
            builds_out.append({
                "name": c.name,
                "classKey": ck,
                "classLabel": CLASS_LABEL_FROM_KEY[ck],
                "archetype": c.archetype,
                "weapons": w_list,
                "weaponAmmo": weapon_ammo,
                "isRotationBuild": is_rotation,
                "rotationNote": rotation_note,
                "supportWeapons": support_list,
                "weaponsText": c.weapons,
                "armor": " + ".join(armor_pieces) if is_mixed_armor else armor_pieces[0],
                "armorPieces": armor_pieces,
                "isMixedArmor": is_mixed_armor,
                "armorNote": armor_note,
                "armorText": c.armor,
                "accessories": accs_by_diff["eternity"],
                "accessoriesByDiff": accs_by_diff,
                "accessoriesText": c.accessories,
                "reforge": {dk: str(scores_obj[dk]["reforge"]) for dk in sb.DIFFICULTY_KEYS},
                "buffs": meta["buffs"],
                "stats": {
                    "hp": int(c.hp_base + eq_et["hp_bonus"]),
                    "defense": int(round(float(et_stats["effective_def"]))),
                    "dr": round(float(et_stats["effective_dr"]) * 100, 1),
                    "grazeMult": round(1.0 + eq_et["graze"], 2),
                    "hasRevive": eq_et["revive"] > 0,
                    "classesCovered": c.classes_covered,
                },
                "scores": scores_obj,
                "itemBreakdown": item_breakdown_obj,
                "winnerFor": winner_for,
            })

        builds_out.sort(key=lambda b: (-b["scores"]["eternity"]["total"], b["name"]))

        cl_win, ex_win, et_win, ma_win = winners["classic"], winners["expert"], winners["eternity"], winners["masochist"]
        diff_notes = {
            "classic": (
                f"Classic (Eternity KAPALI, k_diff=0.50x, 5 Slot): #1 kazanan **{cl_win}** "
                f"({diff_maps['classic'][cl_win]['score']:.1f}/100, Reforge: {diff_maps['classic'][cl_win]['reforge']}). "
                "Eternity drop'ları kapalıdır; vanilla/Enchantment eşyaları kullanılır."
            ),
            "expert": (
                f"Expert (Eternity KAPALI, k_diff=0.75x, 5/6 Slot): #1 kazanan **{ex_win}** "
                f"({diff_maps['expert'][ex_win]['score']:.1f}/100, Reforge: {diff_maps['expert'][ex_win]['reforge']}). "
                "Post-WoF Demon Heart ile 6 slot aktiftir; Eternity drop'ları kapalıdır."
            ),
            "eternity": (
                f"Eternity Mode (Expert + Mutant's Gift, k_diff=0.75x, 5/6/7 Slot): #1 kazanan **{et_win}** "
                f"({diff_maps['eternity'][et_win]['score']:.1f}/100, DPS: {diff_maps['eternity'][et_win]['effective_dps']:.0f}, "
                f"HTD: {diff_maps['eternity'][et_win]['hits_to_die']:.1f} vuruş, Reforge: {diff_maps['eternity'][et_win]['reforge']})."
            ),
            "masochist": (
                f"Masochist Mode (Master + Mutant's Gift, k_diff=1.00x, 6/7/8 Slot): #1 kazanan **{ma_win}** "
                f"({diff_maps['masochist'][ma_win]['score']:.1f}/100, DPS: {diff_maps['masochist'][ma_win]['effective_dps']:.0f}, "
                f"HTD: {diff_maps['masochist'][ma_win]['hits_to_die']:.1f} vuruş, Reforge: {diff_maps['masochist'][ma_win]['reforge']})."
            ),
        }

        bosses_out.append({
            "id": meta["id"],
            "order": boss.index,
            "name": boss.name,
            "stage": boss.stage,
            "tier": boss.tier_label,
            "biome": meta["biome"],
            "summon": meta["summon"],
            "hpByDiff": dict(zip(sb.DIFFICULTY_KEYS, boss.hp_by_diff)),
            "rawDamage": boss.raw_dmg,
            "bossDefense": boss.boss_def,
            "bossDr": round(boss.dr_by_mode[1] * 100, 1),
            "flags": list(boss.flags),
            "strengths": meta["strengths"],
            "weaknesses": meta["weaknesses"],
            "weights": boss.weights,
            "eternityDrop": et_drop,
            "farmTip": BOSS_FARM_TIPS[boss.index],
            "difficultyNotes": diff_notes,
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
            "engineVersion": "v3.0 Real-Stat Physics & Ablation",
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
                "synergy": "Slot & Synergy",
            },
        },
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
        f.write(json.dumps(guide_data, ensure_ascii=False, indent=2))
        f.write(";\n")

    with open(sprites_js_path, "w", encoding="utf-8") as f:
        f.write("// Auto-generated by data/export_site_data.py — do not hand-edit.\n")
        f.write("window.SPRITES = ")
        f.write(json.dumps(dict(sorted(sprites.items())), ensure_ascii=False, indent=2))
        f.write(";\n")

    print(f"Exported {guide_js_path} ({len(bosses_out)} bosses)")
    print(f"Exported {sprites_js_path} ({len(sprites)} sprite entries)")


if __name__ == "__main__":
    export_all()
