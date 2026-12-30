# Eşya Kataloğu (Fargo's Souls 2.0)

> Bu dosyayı `python data/export_docs.py` üretir, elle düzenleme. Değerler puanlama motorundaki tabloların kendisidir.
>
> - Fargo eşyaları: mod kaynak kodu, `2.0` dalı ([FargosSoulsMod](https://github.com/Fargo-Team/FargosSoulsMod/tree/7d8653d009d03c83a36133ddb79130ef495935e7)).
> - Vanilla silahların hasarı, hızı ve manası yerel `tModLoader.dll`'den okundu. Vanilla zırh set bonusları ve aksesuarlar, oyunun `Player` kodu ekransız çalıştırılarak okundu; `ACCESSORY_DB`'de `WIKI` notu olanlar hariç.
> - Binekler: hız ve hitbox oyunun kendi kodundan (`Terraria.Mount.Initialize`), düşme oranı `ItemDropDatabase`'den okundu.
> - Vanilla silahların çoğunda kullanım başına isabet, oyunun kendi kodu ekransız çalıştırılarak **ÖLÇÜLDÜ** (60, 200 ve 400 piksel). Fargo silahlarında, topuzlarda ve birkaç silahta isabet **TAHMİN**'dir; hangisi olduğu `score_builds.py` satırındaki notta yazar.
> - Efekt DPS'i ve mobilite puanı **TAHMİN**'dir.

## Silahlar (315)

| Eşya | İlk kullanılabildiği boss | Motorun kullandığı değer |
| :--- | :--- | :--- |
| `Acorn Hammer` | #1 Trojan Squirrel | Melee: 20 hasar, useTime 30, kullanım başına ~0.7 isabet |
| `Sparkthrower` | #1 Trojan Squirrel | Ranged: 12 hasar, useTime 12, kullanım başına ~0.9 isabet |
| `Soulpiercer` | #1 Trojan Squirrel | Ranged: 30 hasar, useTime 50, kullanım başına ~1.2 isabet |
| `Ghastlight` | #1 Trojan Squirrel | Summon: 12 hasar, useTime 48, kullanım başına ~1.0 isabet, minyon |
| `Flower of Fire` | #9 Deerclops | Magic: 48 hasar, useTime 16, kullanım başına ~0.86 isabet, 12 mana |
| `Chain Guillotines` | #12 Queen Slime | Melee: 59 hasar, useTime 14, kullanım başına ~0.97 isabet |
| `Obsidian Swordfish` | #12 Queen Slime | Melee: 70 hasar, useTime 20, kullanım başına ~1.61 isabet |
| `Titanium Repeater` | #12 Queen Slime | Ranged: 43 hasar, useTime 17, kullanım başına ~1.39 isabet |
| `Magic Dagger` | #12 Queen Slime | Magic: 35 hasar, useTime 8, kullanım başına ~1.03 isabet, 6 mana |
| `Flower of Frost` | #12 Queen Slime | Magic: 60 hasar, useTime 12, kullanım başına ~0.93 isabet, 11 mana |
| `Death Sickle` | #15 Skeletron Prime | Melee: 57 hasar, useTime 24, kullanım başına ~2.14 isabet |
| `Ghastly Glaive` | #15 Skeletron Prime | Melee: 45 hasar, useTime 27, kullanım başına ~1.68 isabet |
| `Tome of Infinite Wisdom` | #15 Skeletron Prime | Magic: 36 hasar, useTime 25, kullanım başına ~4.03 isabet, 15 mana |
| `Chlorophyte Partisan` | #17 Lifelight | Melee: 49 hasar, useTime 23, kullanım başına ~2.09 isabet |
| `Venom Staff` | #17 Lifelight | Magic: 44 hasar, useTime 30, kullanım başına ~4.61 isabet, 25 mana |
| `Seedler` | #19 Golem | Melee: 50 hasar, useTime 22, kullanım başına ~4.33 isabet |
| `Nail Gun` | #19 Golem | Ranged: 85 hasar, useTime 15, kullanım başına ~1.31 isabet |
| `Resonance Scepter` | #19 Golem | Magic: 70 hasar, useTime 25, kullanım başına ~2.4 isabet, 14 mana |
| `Xenopopper` | #20 Betsy | Ranged: 45 hasar, useTime 21, kullanım başına ~4.06 isabet |
| `Staff of Earth` | #20 Betsy | Magic: 125 hasar, useTime 24, kullanım başına ~1.0 isabet, 18 mana |
| `Stellar Tune` | #23 Lunatic Cultist | Magic: 85 hasar, useTime 12, kullanım başına ~2.01 isabet, 12 mana |
| `Firecracker` | #12 Queen Slime | Summon: 37 hasar, useTime 30, kullanım başına ~2.9 isabet |
| `Copper Shortsword` | #1 Trojan Squirrel | Melee: 5 hasar, useTime 13, kullanım başına ~0.67 isabet |
| `Platinum Broadsword` | #1 Trojan Squirrel | Melee: 16 hasar, useTime 17, kullanım başına ~1.0 isabet |
| `Mace` | #1 Trojan Squirrel | Melee: 18 hasar, useTime 45, kullanım başına ~1.2 isabet |
| `Ice Boomerang` | #1 Trojan Squirrel | Melee: 21 hasar, useTime 20, kullanım başına ~0.73 isabet |
| `Enchanted Sword` | #1 Trojan Squirrel | Melee: 23 hasar, useTime 20, kullanım başına ~1.0 isabet |
| `Blade of Grass` | #1 Trojan Squirrel | Melee: 18 hasar, useTime 20, kullanım başına ~1.0 isabet |
| `Starfury` | #1 Trojan Squirrel | Melee: 25 hasar, useTime 20, kullanım başına ~0.74 isabet |
| `Leash of Cthulhu` | #25 Champion of Timber | Melee: 250 hasar, useTime 44, kullanım başına ~4.7 isabet |
| `The Rotted Fork` | #4 Cursed Coffin | Melee: 17 hasar, useTime 31, kullanım başına ~0.88 isabet |
| `Volcano` | #7 Queen Bee | Melee: 40 hasar, useTime 40, kullanım başına ~1.7 isabet |
| `Sunfury` | #9 Deerclops | Melee: 64 hasar, useTime 45, kullanım başına ~1.2 isabet |
| `Night's Edge` | #9 Deerclops | Melee: 40 hasar, useTime 25, kullanım başına ~0.96 isabet |
| `Platinum/Gold Bow` | #1 Trojan Squirrel | Ranged: 13 hasar, useTime 25, kullanım başına ~1.0 isabet |
| `Demon/Tendon Bow` | #4 Cursed Coffin | Ranged: 19 hasar, useTime 30, kullanım başına ~1.0 isabet |
| `Boomstick` | #1 Trojan Squirrel | Ranged: 14 hasar, useTime 40, kullanım başına ~3.24 isabet |
| `Minishark` | #1 Trojan Squirrel | Ranged: 6 hasar, useTime 8, kullanım başına ~1.02 isabet |
| `Musket` | #7 Queen Bee | Ranged: 31 hasar, useTime 32, kullanım başına ~1.01 isabet |
| `The Bee's Knees` | #8 Skeletron | Ranged: 23 hasar, useTime 23, kullanım başına ~2.29 isabet |
| `Molten Fury` | #7 Queen Bee | Ranged: 31 hasar, useTime 22, kullanım başına ~1.4 isabet |
| `Phoenix Blaster` | #9 Deerclops | Ranged: 30 hasar, useTime 14, kullanım başına ~1.0 isabet |
| `Hellwing Bow` | #9 Deerclops | Ranged: 22 hasar, useTime 13, kullanım başına ~1.2 isabet |
| `Beenades` | #8 Skeletron | Ranged: 12 hasar, useTime 15, kullanım başına ~2.79 isabet |
| `Star Cannon` | #7 Queen Bee | Ranged: 55 hasar, useTime 12, kullanım başına ~1.05 isabet |
| `Diamond Staff` | #1 Trojan Squirrel | Magic: 23 hasar, useTime 26, kullanım başına ~1.71 isabet, 8 mana |
| `Vilethorn` | #1 Trojan Squirrel | Magic: 10 hasar, useTime 28, kullanım başına ~2.22 isabet, 10 mana |
| `Space Gun` | #7 Queen Bee | Magic: 17 hasar, useTime 17, kullanım başına ~1.03 isabet, 6 mana |
| `Water Bolt` | #9 Deerclops | Magic: 19 hasar, useTime 17, kullanım başına ~1.5 isabet, 10 mana |
| `Demon Scythe` | #3 Eye of Cthulhu | Magic: 35 hasar, useTime 20, kullanım başına ~1.58 isabet, 14 mana |
| `Snapthorn` | #1 Trojan Squirrel | Summon: 18 hasar, useTime 30, kullanım başına ~1.0 isabet, minyonlara vuruş başına +6 hasar |
| `Spinal Tap` | #9 Deerclops | Summon: 27 hasar, useTime 30, kullanım başına ~1.0 isabet, minyonlara vuruş başına +7 hasar |
| `Shadowflame Knife` | #12 Queen Slime | Melee: 38 hasar, useTime 12, kullanım başına ~0.97 isabet |
| `Drippler Crippler` | #12 Queen Slime | Melee: 110 hasar, useTime 40, kullanım başına ~1.5 isabet |
| `Bananarang` | #12 Queen Slime | Melee: 45 hasar, useTime 11, kullanım başına ~0.99 isabet |
| `True Night's Edge` | #17 Lifelight | Melee: 70 hasar, useTime 32, kullanım başına ~1.63 isabet |
| `True Excalibur` | #17 Lifelight | Melee: 72 hasar, useTime 18, kullanım başına ~1.03 isabet |
| `Terra Blade` | #19 Golem | Melee: 85 hasar, useTime 18, kullanım başına ~1.93 isabet |
| `The Dicer` | #19 Golem | Melee: 60 hasar, useTime 15, kullanım başına ~1.4 isabet |
| `Influx Waver` | #20 Betsy | Melee: 100 hasar, useTime 20, kullanım başına ~3.03 isabet |
| `Vampire Knives` | #19 Golem | Melee: 29 hasar, useTime 16, kullanım başına ~4.75 isabet |
| `Daybreak` | #24 Moon Lord | Melee: 150 hasar, useTime 16, kullanım başına ~1.02 isabet |
| `Solar Eruption` | #24 Moon Lord | Melee: 105 hasar, useTime 20, kullanım başına ~2.46 isabet |
| `Dart Rifle` | #12 Queen Slime | Ranged: 52 hasar, useTime 38, kullanım başına ~2.6 isabet |
| `Dart Rifle/Pistol` | #12 Queen Slime | Ranged: 52 hasar, useTime 38, kullanım başına ~2.6 isabet |
| `Onyx Blaster` | #12 Queen Slime | Ranged: 24 hasar, useTime 48, kullanım başına ~6.07 isabet |
| `Daedalus Stormbow` | #12 Queen Slime | Ranged: 38 hasar, useTime 19, kullanım başına ~2.47 isabet |
| `Megashark` | #15 Skeletron Prime | Ranged: 25 hasar, useTime 7, kullanım başına ~1.02 isabet |
| `Super Star Shooter` | #15 Skeletron Prime | Ranged: 60 hasar, useTime 18, kullanım başına ~1.72 isabet |
| `Chlorophyte Shotbow` | #17 Lifelight | Ranged: 34 hasar, useTime 19, kullanım başına ~3.23 isabet |
| `Snowman Cannon` | #19 Golem | Ranged: 67 hasar, useTime 15, kullanım başına ~1.01 isabet |
| `Chain Gun` | #19 Golem | Ranged: 31 hasar, useTime 4, kullanım başına ~1.01 isabet |
| `Tsunami` | #22 Empress of Light | Ranged: 53 hasar, useTime 24, kullanım başına ~6.86 isabet |
| `Eventide` | #23 Lunatic Cultist | Ranged: 50 hasar, useTime 30, kullanım başına ~7.44 isabet |
| `Vortex Beater` | #24 Moon Lord | Ranged: 50 hasar, useTime 5, kullanım başına ~1.46 isabet |
| `Phantasm` | #24 Moon Lord | Ranged: 50 hasar, useTime 12, kullanım başına ~6.17 isabet |
| `Sky Fracture` | #12 Queen Slime | Magic: 38 hasar, useTime 30, kullanım başına ~3.06 isabet, 17 mana |
| `Crystal Serpent` | #12 Queen Slime | Magic: 40 hasar, useTime 29, kullanım başına ~2.88 isabet, 9 mana |
| `Meteor Staff` | #12 Queen Slime | Magic: 50 hasar, useTime 10, kullanım başına ~1.01 isabet, 9 mana |
| `Refractor Blaster` | #16 The Twins | Magic: 30 hasar, useTime 4, kullanım başına ~0.7 isabet, 4 mana |
| `Razorpine` | #19 Golem | Magic: 48 hasar, useTime 8, kullanım başına ~2.84 isabet, 5 mana |
| `Blizzard Staff` | #19 Golem | Magic: 58 hasar, useTime 5, kullanım başına ~1.69 isabet, 9 mana |
| `Laser Machinegun` | #20 Betsy | Magic: 60 hasar, useTime 8, kullanım başına ~2.68 isabet, 6 mana |
| `Razorblade Typhoon` | #22 Empress of Light | Magic: 85 hasar, useTime 40, kullanım başına ~4.38 isabet, 20 mana |
| `Nebula Blaze` | #24 Moon Lord | Magic: 130 hasar, useTime 12, kullanım başına ~1.43 isabet, 12 mana |
| `Nebula Arcanum` | #24 Moon Lord | Magic: 70 hasar, useTime 30, kullanım başına ~10.1 isabet, 30 mana |
| `Cool Whip` | #12 Queen Slime | Summon: 45 hasar, useTime 30, kullanım başına ~1.0 isabet, minyonlara vuruş başına +6 hasar |
| `Durendal` | #15 Skeletron Prime | Summon: 55 hasar, useTime 28, kullanım başına ~1.0 isabet, minyonlara vuruş başına +9 hasar |
| `Morning Star` | #19 Golem | Summon: 165 hasar, useTime 35, kullanım başına ~1.0 isabet, minyonlara vuruş başına +8 hasar |
| `Dark Harvest` | #19 Golem | Summon: 100 hasar, useTime 27, kullanım başına ~1.0 isabet, minyonlara vuruş başına +10 hasar |
| `Kaleidoscope` | #23 Lunatic Cultist | Summon: 180 hasar, useTime 30, kullanım başına ~1.0 isabet, minyonlara vuruş başına +20 hasar |
| `Zenith` | #25 Champion of Timber | Melee: 190 hasar, useTime 30, kullanım başına ~4.83 isabet |
| `Star Wrath` | #25 Champion of Timber | Melee: 170 hasar, useTime 16, kullanım başına ~2.28 isabet |
| `S.D.M.G.` | #25 Champion of Timber | Ranged: 85 hasar, useTime 5, kullanım başına ~1.01 isabet |
| `Dragon's Breath` | #21 Duke Fishron | Ranged: 55 hasar, useTime 5, kullanım başına ~0.9 isabet |
| `Last Prism` | #25 Champion of Timber | Magic: 100 hasar, useTime 10, kullanım başına ~5.4 isabet, 12 mana |
| `Lunar Flare` | #25 Champion of Timber | Magic: 100 hasar, useTime 10, kullanım başına ~3.01 isabet, 9 mana |
| `Terraprisma` | #23 Lunatic Cultist | Summon: 90 hasar, useTime 39.47, kullanım başına ~1.0 isabet, minyon |
| `Stardust Dragon Staff` | #24 Moon Lord | Summon: 40 hasar, useTime 16, kullanım başına ~2.4 isabet, minyon |
| `The Blender` | #35 Mutant | Melee: 198 hasar, useTime 7, kullanım başına ~1.5 isabet |
| `Gemini Glaives` | #35 Mutant | Melee: 300 hasar, useTime 60, kullanım başına ~8.0 isabet |
| `The Penetrator` | başlangıç | Melee: 1700 hasar, useTime 16, kullanım başına ~6.0 isabet |
| `Phantasmal Leash of Cthulhu` | başlangıç | Melee: 2800 hasar, useTime 20, kullanım başına ~50.0 isabet |
| `Slime Rain` | başlangıç | Melee: 6000 hasar, useTime 4, kullanım başına ~0.4 isabet |
| `Sparkling Love` | başlangıç | Melee: 1700 hasar, useTime 60, kullanım başına ~8.0 isabet |
| `Sparkling Love - Summon` | başlangıç | Summon: 1700 hasar, useTime 66, kullanım başına ~8.0 isabet, 100 mana |
| `The Biggest Sting` | başlangıç | Ranged: 7744 hasar, useTime 6, kullanım başına ~1.2 isabet |
| `The Guardian` | başlangıç | Magic: 1499 hasar, useTime 50, kullanım başına ~15.0 isabet, 100 mana |
| `Styx Gazer` | başlangıç | Melee: 1700 hasar, useTime 22, kullanım başına ~2.0 isabet |
| `Staff of Unleashed Ocean` | #35 Mutant | Summon: 240 hasar, useTime 58, kullanım başına ~0.95 isabet, minyon, 400 zırh delme |
| `Abigail's Flower` | #1 Trojan Squirrel | Summon: 6 hasar, useTime 35.93, kullanım başına ~1.0 isabet, minyon |
| `Flinx Staff` | #1 Trojan Squirrel | Summon: 8 hasar, useTime 30.0, kullanım başına ~1.0 isabet, minyon |
| `Vampire Frog Staff` | #1 Trojan Squirrel | Summon: 11 hasar, useTime 30.0, kullanım başına ~1.0 isabet, minyon |
| `Hornet Staff` | #8 Skeletron | Summon: 12 hasar, useTime 46.15, kullanım başına ~1.0 isabet, minyon |
| `Imp Staff` | #7 Queen Bee | Summon: 17 hasar, useTime 48.0, kullanım başına ~1.0 isabet, minyon |
| `Blade Staff` | #13 Banished Baron | Summon: 6 hasar, useTime 12.63, kullanım başına ~1.0 isabet, minyon, 25 zırh delme |
| `Sanguine Staff` | #12 Queen Slime | Summon: 35 hasar, useTime 65.93, kullanım başına ~1.0 isabet, minyon |
| `Raven Staff` | #19 Golem | Summon: 55 hasar, useTime 28.57, kullanım başına ~1.0 isabet, minyon |
| `Xeno Staff` | #20 Betsy | Summon: 36 hasar, useTime 27.27, kullanım başına ~1.0 isabet, minyon |
| `Stardust Cell Staff` | #24 Moon Lord | Summon: 60 hasar, useTime 40.0, kullanım başına ~1.0 isabet, minyon |
| `Houndius Shootius` | #10 Deviantt (2.0) | Summon: 24 hasar, useTime 100.0, kullanım başına ~1.0 isabet, nöbetçi |
| `Nimbus Rod` | #12 Queen Slime | Magic: 30 hasar, useTime 22, kullanım başına ~1.5 isabet |
| `Golden Shower` | #12 Queen Slime | Magic: 30 hasar, useTime 18, kullanım başına ~1.0 isabet, 7 mana, 15 zırh delme |
| `Betsy's Wrath` | #21 Duke Fishron | Magic: 100 hasar, useTime 30, kullanım başına ~1.0 isabet, 14 mana |
| `Eyeleash` | #4 Cursed Coffin | Melee: 9 hasar, useTime 25, kullanım başına ~1.8 isabet |
| `Twinrangs` | #17 Lifelight | Melee: 127 hasar, useTime 80, kullanım başına ~2.5 isabet |
| `The Big Sting` | #25 Champion of Timber | Ranged: 484 hasar, useTime 33, kullanım başına ~1.7 isabet |
| `Dragon's Demise` | #35 Mutant | Ranged: 190 hasar, useTime 6, kullanım başına ~1.05 isabet, 60 zırh delme |
| `Nuke Fishron` | #35 Mutant | Ranged: 2000 hasar, useTime 80, kullanım başına ~0.95 isabet |
| `Diffractor Blaster` | #35 Mutant | Magic: 580 hasar, useTime 6, kullanım başına ~0.8 isabet, 18 mana |
| `Omniscience Staff` | #35 Mutant | Summon: 250 hasar, useTime 61, kullanım başına ~3.2 isabet, minyon |
| `Ice Blade` | #1 Trojan Squirrel | Melee: 17 hasar, useTime 19, kullanım başına ~1.0 isabet |
| `Terragrim` | #1 Trojan Squirrel | Melee: 17 hasar, useTime 5, kullanım başına ~0.69 isabet |
| `Amazon` | #1 Trojan Squirrel | Melee: 18 hasar, useTime 10, kullanım başına ~0.54 isabet |
| `Light's Bane` | #4 Cursed Coffin | Melee: 16 hasar, useTime 20, kullanım başına ~1.0 isabet, 5.0 zırh delme |
| `Blood Butcherer` | #4 Cursed Coffin | Melee: 22 hasar, useTime 25, kullanım başına ~1.0 isabet |
| `Ball O' Hurt` | #4 Cursed Coffin | Melee: 30 hasar, useTime 45, kullanım başına ~1.2 isabet |
| `The Meatball` | #7 Queen Bee | Melee: 34 hasar, useTime 45, kullanım başına ~1.2 isabet |
| `Flamarang` | #7 Queen Bee | Melee: 49 hasar, useTime 20, kullanım başına ~0.9 isabet |
| `Bee Keeper` | #8 Skeletron | Melee: 30 hasar, useTime 19, kullanım başına ~1.0 isabet |
| `Muramasa` | #9 Deerclops | Melee: 24 hasar, useTime 17, kullanım başına ~1.0 isabet |
| `Blue Moon` | #9 Deerclops | Melee: 54 hasar, useTime 45, kullanım başına ~1.2 isabet |
| `Cascade` | #9 Deerclops | Melee: 27 hasar, useTime 10, kullanım başına ~0.63 isabet |
| `Lucy the Axe` | #10 Deviantt (2.0) | Melee: 27 hasar, useTime 14, kullanım başına ~1.0 isabet |
| `The Undertaker` | #4 Cursed Coffin | Ranged: 19 hasar, useTime 20, kullanım başına ~1.0 isabet |
| `Handgun` | #9 Deerclops | Ranged: 26 hasar, useTime 15, kullanım başına ~0.99 isabet |
| `Quad-Barrel Shotgun` | #9 Deerclops | Ranged: 14 hasar, useTime 55, kullanım başına ~7.82 isabet |
| `Blowgun` | #8 Skeletron | Ranged: 27 hasar, useTime 35, kullanım başına ~1.0 isabet |
| `Sandgun` | #1 Trojan Squirrel | Ranged: 30 hasar, useTime 16, kullanım başına ~1.4 isabet |
| `Blood Rain Bow` | #1 Trojan Squirrel | Ranged: 14 hasar, useTime 19, kullanım başına ~1.6 isabet |
| `Pew-matic Horn` | #10 Deviantt (2.0) | Ranged: 20 hasar, useTime 15, kullanım başına ~1.47 isabet |
| `Thunder Zapper` | #1 Trojan Squirrel | Magic: 20 hasar, useTime 17, kullanım başına ~1.04 isabet, 7 mana |
| `Razorleaf Staff` | #1 Trojan Squirrel | Magic: 20 hasar, useTime 60, kullanım başına ~2.5 isabet, 14 mana |
| `Ruby Staff` | #1 Trojan Squirrel | Magic: 21 hasar, useTime 28, kullanım başına ~1.73 isabet, 7 mana |
| `Emerald Staff` | #1 Trojan Squirrel | Magic: 19 hasar, useTime 32, kullanım başına ~1.78 isabet, 6 mana |
| `Crimson Rod` | #4 Cursed Coffin | Magic: 12 hasar, useTime 10, kullanım başına ~0.58 isabet |
| `Gray Zapinator` | #4 Cursed Coffin | Magic: 42 hasar, useTime 36, kullanım başına ~1.6 isabet, 16 mana |
| `Bee Gun` | #8 Skeletron | Magic: 9 hasar, useTime 12, kullanım başına ~1.75 isabet, 5 mana |
| `Magic Missile` | #9 Deerclops | Magic: 35 hasar, useTime 22, kullanım başına ~0.98 isabet, 14 mana |
| `Aqua Scepter` | #9 Deerclops | Magic: 27 hasar, useTime 8, kullanım başına ~0.66 isabet, 7 mana |
| `Book of Skulls` | #9 Deerclops | Magic: 29 hasar, useTime 26, kullanım başına ~2.77 isabet, 18 mana |
| `Flamelash` | #9 Deerclops | Magic: 32 hasar, useTime 30, kullanım başına ~2.03 isabet, 21 mana |
| `Weather Pain` | #10 Deviantt (2.0) | Magic: 13 hasar, useTime 25, kullanım başına ~0.89 isabet, 30 mana, 10.0 zırh delme |
| `Slime Staff` | #1 Trojan Squirrel | Summon: 8 hasar, useTime 30.0, kullanım başına ~1.0 isabet, minyon |
| `Breaker Blade` | #12 Queen Slime | Melee: 70 hasar, useTime 35, kullanım başına ~1.0 isabet |
| `Fetid Baghnakhs` | #12 Queen Slime | Melee: 60 hasar, useTime 7, kullanım başına ~1.0 isabet |
| `Dao of Pow` | #12 Queen Slime | Melee: 100 hasar, useTime 45, kullanım başına ~1.2 isabet |
| `Sergeant United Shield` | #12 Queen Slime | Melee: 80 hasar, useTime 36, kullanım başına ~0.98 isabet |
| `Amarok` | #12 Queen Slime | Melee: 43 hasar, useTime 10, kullanım başına ~0.65 isabet |
| `Hel-Fire` | #12 Queen Slime | Melee: 41 hasar, useTime 10, kullanım başına ~0.72 isabet |
| `Ice Sickle` | #12 Queen Slime | Melee: 50 hasar, useTime 25, kullanım başına ~1.96 isabet |
| `Yelets` | #15 Skeletron Prime | Melee: 60 hasar, useTime 10, kullanım başına ~0.8 isabet |
| `Excalibur` | #15 Skeletron Prime | Melee: 72 hasar, useTime 20, kullanım başına ~0.92 isabet |
| `Light Discs` | #15 Skeletron Prime | Melee: 60 hasar, useTime 14, kullanım başına ~1.04 isabet |
| `Clockwork Assault Rifle` | #12 Queen Slime | Ranged: 17 hasar, useTime 26, kullanım başına ~3.05 isabet |
| `Uzi` | #12 Queen Slime | Ranged: 30 hasar, useTime 9, kullanım başına ~1.0 isabet |
| `Shotgun` | #12 Queen Slime | Ranged: 24 hasar, useTime 45, kullanım başına ~4.55 isabet |
| `Gatligator` | #12 Queen Slime | Ranged: 21 hasar, useTime 7, kullanım başına ~1.0 isabet |
| `Flamethrower` | #15 Skeletron Prime | Ranged: 35 hasar, useTime 6, kullanım başına ~0.89 isabet, 15.0 zırh delme |
| `Hallowed Repeater` | #15 Skeletron Prime | Ranged: 50 hasar, useTime 17, kullanım başına ~1.42 isabet |
| `Phantom Phoenix` | #15 Skeletron Prime | Ranged: 32 hasar, useTime 18, kullanım başına ~2.62 isabet |
| `Laser Rifle` | #12 Queen Slime | Magic: 29 hasar, useTime 12, kullanım başına ~1.02 isabet, 8 mana |
| `Life Drain` | #12 Queen Slime | Magic: 35 hasar, useTime 12, kullanım başına ~0.97 isabet, 10 mana |
| `Cursed Flames` | #12 Queen Slime | Magic: 55 hasar, useTime 15, kullanım başına ~1.67 isabet, 9 mana |
| `Crystal Storm` | #12 Queen Slime | Magic: 32 hasar, useTime 7, kullanım başına ~1.01 isabet, 5 mana |
| `Frost Staff` | #12 Queen Slime | Magic: 46 hasar, useTime 12, kullanım başına ~1.06 isabet, 12 mana |
| `Medusa Head` | #12 Queen Slime | Magic: 40 hasar, useTime 30, kullanım başına ~1.67 isabet, 15 mana |
| `Unholy Trident` | #15 Skeletron Prime | Magic: 88 hasar, useTime 17, kullanım başına ~1.14 isabet, 19 mana |
| `Rainbow Rod` | #17 Lifelight | Magic: 50 hasar, useTime 25, kullanım başına ~3.02 isabet, 21 mana |
| `Magical Harp` | #17 Lifelight | Magic: 42 hasar, useTime 12, kullanım başına ~1.1 isabet, 5 mana |
| `Spider Staff` | #12 Queen Slime | Summon: 26 hasar, useTime 30.0, kullanım başına ~1.0 isabet, minyon |
| `Queen Spider Staff` | #12 Queen Slime | Summon: 26 hasar, useTime 23.08, kullanım başına ~1.0 isabet, nöbetçi |
| `Ballista Rod` | #7 Queen Bee | Summon: 30 hasar, useTime 187.5, kullanım başına ~1.0 isabet, nöbetçi |
| `Ballista Cane` | #15 Skeletron Prime | Summon: 74 hasar, useTime 187.5, kullanım başına ~1.0 isabet, nöbetçi |
| `Ballista Staff` | #20 Betsy | Summon: 156 hasar, useTime 187.5, kullanım başına ~1.0 isabet, nöbetçi |
| `Flameburst Rod` | #7 Queen Bee | Summon: 17 hasar, useTime 113, kullanım başına ~1.0 isabet, nöbetçi |
| `Flameburst Cane` | #15 Skeletron Prime | Summon: 42 hasar, useTime 113, kullanım başına ~1.0 isabet, nöbetçi |
| `Flameburst Staff` | #20 Betsy | Summon: 88 hasar, useTime 95, kullanım başına ~1.0 isabet, nöbetçi |
| `Explosive Trap Rod` | #7 Queen Bee | Summon: 24 hasar, useTime 88.2, kullanım başına ~0.35 isabet, nöbetçi |
| `Explosive Trap Cane` | #15 Skeletron Prime | Summon: 59 hasar, useTime 88.2, kullanım başına ~0.35 isabet, nöbetçi |
| `Explosive Trap Staff` | #20 Betsy | Summon: 126 hasar, useTime 88.2, kullanım başına ~0.35 isabet, nöbetçi |
| `Pirate Staff` | #12 Queen Slime | Summon: 40 hasar, useTime 46.15, kullanım başına ~1.0 isabet, minyon |
| `Optic Staff` | #17 Lifelight | Summon: 24 hasar, useTime 36.36, kullanım başına ~1.0 isabet, minyon |
| `The Eye of Cthulhu` | #19 Golem | Melee: 115 hasar, useTime 10, kullanım başına ~0.96 isabet |
| `Kraken` | #19 Golem | Melee: 95 hasar, useTime 10, kullanım başına ~0.93 isabet |
| `Paladin's Hammer` | #19 Golem | Melee: 90 hasar, useTime 15, kullanım başına ~0.92 isabet |
| `Flower Pow` | #19 Golem | Melee: 130 hasar, useTime 40, kullanım başına ~1.4 isabet |
| `Scourge of the Corruptor` | #19 Golem | Melee: 70 hasar, useTime 20, kullanım başına ~3.42 isabet |
| `The Horseman's Blade` | #19 Golem | Melee: 150 hasar, useTime 26, kullanım başına ~1.49 isabet |
| `Christmas Tree Sword` | #19 Golem | Melee: 86 hasar, useTime 22, kullanım başına ~3.09 isabet |
| `North Pole` | #19 Golem | Melee: 80 hasar, useTime 30, kullanım başına ~2.64 isabet |
| `Possessed Hatchet` | #20 Betsy | Melee: 80 hasar, useTime 14, kullanım başına ~1.02 isabet |
| `Golem Fist` | #20 Betsy | Melee: 90 hasar, useTime 24, kullanım başına ~1.74 isabet |
| `Flying Dragon` | #21 Duke Fishron | Melee: 180 hasar, useTime 19, kullanım başına ~1.09 isabet |
| `Sky Dragon's Fury` | #21 Duke Fishron | Melee: 140 hasar, useTime 30, kullanım başına ~3.81 isabet |
| `Flairon` | #22 Empress of Light | Melee: 66 hasar, useTime 20, kullanım başına ~4.31 isabet |
| `Starlight` | #23 Lunatic Cultist | Melee: 80 hasar, useTime 4, kullanım başına ~0.8 isabet |
| `Venus Magnum` | #19 Golem | Ranged: 50 hasar, useTime 9, kullanım başına ~1.0 isabet |
| `Tactical Shotgun` | #19 Golem | Ranged: 29 hasar, useTime 34, kullanım başına ~5.97 isabet |
| `Sniper Rifle` | #19 Golem | Ranged: 185 hasar, useTime 36, kullanım başına ~1.08 isabet |
| `Rocket Launcher` | #19 Golem | Ranged: 55 hasar, useTime 30, kullanım başına ~2.0 isabet |
| `Stake Launcher` | #19 Golem | Ranged: 75 hasar, useTime 12, kullanım başına ~1.0 isabet |
| `Candy Corn Rifle` | #19 Golem | Ranged: 44 hasar, useTime 9, kullanım başına ~1.25 isabet |
| `Piranha Gun` | #19 Golem | Ranged: 38 hasar, useTime 14, kullanım başına ~3.07 isabet |
| `Pulse Bow` | #19 Golem | Ranged: 80 hasar, useTime 20, kullanım başına ~1.06 isabet |
| `Stynger` | #20 Betsy | Ranged: 45 hasar, useTime 22, kullanım başına ~2.94 isabet |
| `Celebration` | #20 Betsy | Ranged: 25 hasar, useTime 30, kullanım başına ~2.04 isabet |
| `Electrosphere Launcher` | #20 Betsy | Ranged: 40 hasar, useTime 12, kullanım başına ~1.38 isabet |
| `Aerial Bane` | #21 Duke Fishron | Ranged: 39 hasar, useTime 30, kullanım başına ~8.32 isabet |
| `Nettle Burst` | #19 Golem | Magic: 35 hasar, useTime 25, kullanım başına ~2.51 isabet, 12 mana, 10.0 zırh delme |
| `Leaf Blower` | #19 Golem | Magic: 48 hasar, useTime 7, kullanım başına ~1.02 isabet, 5 mana |
| `Wasp Gun` | #19 Golem | Magic: 31 hasar, useTime 18, kullanım başına ~2.67 isabet, 10 mana, 10.0 zırh delme |
| `Magnet Sphere` | #19 Golem | Magic: 48 hasar, useTime 20, kullanım başına ~1.63 isabet, 14 mana |
| `Spectre Staff` | #19 Golem | Magic: 65 hasar, useTime 24, kullanım başına ~2.92 isabet, 15 mana |
| `Shadowbeam Staff` | #19 Golem | Magic: 80 hasar, useTime 15, kullanım başına ~0.96 isabet, 7 mana |
| `Inferno Fork` | #19 Golem | Magic: 70 hasar, useTime 30, kullanım başına ~3.11 isabet, 18 mana |
| `Toxic Flask` | #19 Golem | Magic: 52 hasar, useTime 45, kullanım başına ~5.42 isabet, 30 mana |
| `Bat Scepter` | #19 Golem | Magic: 45 hasar, useTime 12, kullanım başına ~2.54 isabet, 6 mana |
| `Rainbow Gun` | #19 Golem | Magic: 45 hasar, useTime 10, kullanım başına ~0.89 isabet |
| `Heat Ray` | #20 Betsy | Magic: 90 hasar, useTime 10, kullanım başına ~1.01 isabet, 8 mana |
| `Charged Blaster Cannon` | #20 Betsy | Magic: 100 hasar, useTime 10, kullanım başına ~1.21 isabet, 14 mana |
| `Bubble Gun` | #22 Empress of Light | Magic: 70 hasar, useTime 9, kullanım başına ~2.86 isabet, 5 mana |
| `Nightglow` | #23 Lunatic Cultist | Magic: 50 hasar, useTime 36, kullanım başına ~9.78 isabet, 23 mana |
| `Pygmy Staff` | #19 Golem | Summon: 40 hasar, useTime 31.58, kullanım başına ~1.0 isabet, minyon |
| `Deadly Sphere Staff` | #19 Golem | Summon: 40 hasar, useTime 23.08, kullanım başına ~1.0 isabet, minyon |
| `Staff of the Frost Hydra` | #19 Golem | Summon: 100 hasar, useTime 120.0, kullanım başına ~1.0 isabet, nöbetçi |
| `Tempest Staff` | #22 Empress of Light | Summon: 50 hasar, useTime 30.0, kullanım başına ~1.0 isabet, minyon |
| `Terrarian` | #25 Champion of Timber | Melee: 190 hasar, useTime 10, kullanım başına ~1.91 isabet |
| `Meowmere` | #25 Champion of Timber | Melee: 200 hasar, useTime 13, kullanım başına ~1.96 isabet |
| `Celebration Mk2` | #25 Champion of Timber | Ranged: 50 hasar, useTime 8, kullanım başına ~2.59 isabet |
| `Lunar Portal Staff` | #25 Champion of Timber | Summon: 100 hasar, useTime 10.0, kullanım başına ~1.0 isabet, nöbetçi |
| `Rainbow Crystal Staff` | #25 Champion of Timber | Summon: 130 hasar, useTime 16.22, kullanım başına ~1.0 isabet, nöbetçi |
| `Leather Whip` | #1 Trojan Squirrel | Summon: 14 hasar, useTime 30, kullanım başına ~1.0 isabet, minyonlara vuruş başına +4 hasar |
| `Splintering Chainsaw` | #2 King Slime | Melee: 15 hasar, useTime 15, kullanım başına ~1.3 isabet |
| `Acorn Cannon` | #2 King Slime | Ranged: 18 hasar, useTime 24, kullanım başına ~1.0 isabet |
| `Boreal Staff` | #2 King Slime | Magic: 12 hasar, useTime 36, kullanım başına ~2.2 isabet, 9 mana |
| `Dynamite Squirrel Staff` | #2 King Slime | Summon: 8 hasar, useTime 22, kullanım başına ~0.95 isabet, minyon |
| `Slime King's Slasher` | #3 Eye of Cthulhu | Melee: 35 hasar, useTime 33, kullanım başına ~1.0 isabet |
| `Ommatophore Staff` | #4 Cursed Coffin | Magic: 38 hasar, useTime 45, kullanım başına ~1.9 isabet, 20 mana |
| `Organ Pile` | #4 Cursed Coffin | Summon: 16 hasar, useTime 69, kullanım başına ~1.0 isabet, minyon |
| `Desert Eagle` | #4 Cursed Coffin | Ranged: 25 hasar, useTime 50.6, kullanım başına ~1.25 isabet |
| `Mantis Blade` | #4 Cursed Coffin | Melee: 45 hasar, useTime 36, kullanım başına ~1.0 isabet |
| `Gilded Sceptre` | #5 Eater of Worlds | Magic: 13 hasar, useTime 7, kullanım başına ~0.65 isabet, 4 mana |
| `Sisyphean Gauntlet` | #5 Eater of Worlds | Melee: 70 hasar, useTime 100, kullanım başına ~1.1 isabet |
| `Spirit Longbow` | #5 Eater of Worlds | Ranged: 45 hasar, useTime 74, kullanım başına ~1.6 isabet |
| `Nekhakha` | #5 Eater of Worlds | Summon: 10 hasar, useTime 40, kullanım başına ~3.5 isabet |
| `The Blastbiter` | #6 Brain of Cthulhu | Ranged: 30 hasar, useTime 25, kullanım başına ~1.3 isabet |
| `Mind Break` | #7 Queen Bee | Summon: 14 hasar, useTime 90, kullanım başına ~1.0 isabet, minyon |
| `Bursting Bulb` | #7 Queen Bee | Magic: 28 hasar, useTime 45, kullanım başına ~1.9 isabet, 20 mana |
| `Jade Dragon` | #7 Queen Bee | Ranged: 12 hasar, useTime 6, kullanım başına ~0.9 isabet, 3 zırh delme |
| `Lightning Glaive` | #6 Brain of Cthulhu | Melee: 16 hasar, useTime 95, kullanım başına ~9.0 isabet, 4 zırh delme |
| `Silver Skewer` | #1 Trojan Squirrel | Melee: 52 hasar, useTime 100, kullanım başına ~1.25 isabet |
| `Rocksong` | #4 Cursed Coffin | Magic: 18 hasar, useTime 30, kullanım başına ~1.6 isabet, 10 mana |
| `Death Bloom` | #1 Trojan Squirrel | Summon: 11 hasar, useTime 32, kullanım başına ~0.35 isabet, nöbetçi |
| `Rolling Cactus Staff` | #1 Trojan Squirrel | Magic: 20 hasar, useTime 40, kullanım başına ~2.1 isabet, 14 mana |
| `Vineslinger` | #12 Queen Slime | Melee: 80 hasar, useTime 50, kullanım başına ~2.6 isabet |
| `Mahoguny` | #12 Queen Slime | Ranged: 59 hasar, useTime 33, kullanım başına ~2.1 isabet |
| `Overgrown Key` | #12 Queen Slime | Summon: 47 hasar, useTime 28, kullanım başına ~1.0 isabet, minyon |
| `Hive Staff` | #8 Skeletron | Summon: 26 hasar, useTime 60, kullanım başına ~0.4 isabet, nöbetçi, 99 zırh delme |
| `The Small Sting` | #8 Skeletron | Ranged: 30 hasar, useTime 36, kullanım başına ~1.3 isabet |
| `The Bone Zone` | #9 Deerclops | Ranged: 32 hasar, useTime 24, kullanım başına ~1.5 isabet |
| `Dark Tome` | #7 Queen Bee | Magic: 16 hasar, useTime 175, kullanım başına ~18.0 isabet, 90 mana |
| `Flesh Hand` | #12 Queen Slime | Magic: 45 hasar, useTime 152, kullanım başına ~10.5 isabet, 70 mana |
| `Captain's Handcannon` | #12 Queen Slime | Ranged: 20 hasar, useTime 9, kullanım başına ~1.0 isabet |
| `The Pirate Canon` | #12 Queen Slime | Magic: 85 hasar, useTime 40, kullanım başına ~0.95 isabet, 20 mana |
| `Slime Queen's Scepter` | #13 Banished Baron | Summon: 34 hasar, useTime 41, kullanım başına ~1.0 isabet, minyon |
| `The Baron's Tusk` | #14 The Destroyer | Melee: 70 hasar, useTime 30, kullanım başına ~4.3 isabet |
| `Naval Rustrifle` | #14 The Destroyer | Ranged: 232 hasar, useTime 59, kullanım başına ~0.9 isabet |
| `Rose Tinted Visor` | #14 The Destroyer | Magic: 158 hasar, useTime 290, kullanım başına ~5.7 isabet, 132 mana |
| `Decrepit Airstrike Remote` | #14 The Destroyer | Summon: 250 hasar, useTime 183, kullanım başına ~0.9 isabet |
| `Destroyer Gun` | #15 Skeletron Prime | Summon: 42 hasar, useTime 70, kullanım başına ~5.0 isabet |
| `Voltaic Chain` | #15 Skeletron Prime | Summon: 69 hasar, useTime 35, kullanım başına ~2.3 isabet |
| `Tail Whip` | #1 Trojan Squirrel | Summon: 12 hasar, useTime 20, kullanım başına ~1.0 isabet, minyonlara vuruş başına +5 hasar |
| `The Destroyer Whip` | #35 Mutant | Summon: 1110 hasar, useTime 45, kullanım başına ~2.5 isabet, minyonlara vuruş başına +25 hasar |
| `Enchanted Lifeblade` | #18 Plantera | Melee: 250 hasar, useTime 53, kullanım başına ~1.0 isabet |
| `Crystalline Congregation` | #18 Plantera | Magic: 40 hasar, useTime 9, kullanım başına ~1.6 isabet, 7 mana |
| `Lightslinger` | #18 Plantera | Ranged: 22 hasar, useTime 6, kullanım başına ~1.4 isabet |
| `Expixive Staff` | #18 Plantera | Summon: 22 hasar, useTime 31, kullanım başına ~2.3 isabet, minyon |
| `The Rockslide` | #20 Betsy | Magic: 100 hasar, useTime 325, kullanım başına ~18.5 isabet, 150 mana |
| `Runeflame Staff` | #12 Queen Slime | Magic: 38 hasar, useTime 32.5, kullanım başına ~3.6 isabet, 16 mana |
| `Fish Stick` | #22 Empress of Light | Ranged: 120 hasar, useTime 16, kullanım başına ~1.4 isabet |
| `Prisma Regalia` | #23 Lunatic Cultist | Melee: 210 hasar, useTime 36, kullanım başına ~1.2 isabet |
| `Hell Zone` | #25 Champion of Timber | Ranged: 85 hasar, useTime 4, kullanım başına ~1.5 isabet |
| `Rockeater Launcher` | #25 Champion of Timber | Ranged: 344 hasar, useTime 20, kullanım başına ~1.6 isabet |
| `Miss Drakovi's Fishing Pole - Melee` | #25 Champion of Timber | Melee: 280 hasar, useTime 15, kullanım başına ~2.55 isabet |
| `Miss Drakovi's Fishing Pole - Ranged` | #25 Champion of Timber | Ranged: 260 hasar, useTime 60, kullanım başına ~11.6 isabet |
| `Miss Drakovi's Fishing Pole - Magic` | #25 Champion of Timber | Magic: 180 hasar, useTime 25, kullanım başına ~5.15 isabet, 45 mana |
| `Miss Drakovi's Fishing Pole - Minion` | #25 Champion of Timber | Summon: 108 hasar, useTime 33.7, kullanım başına ~1.0 isabet, minyon |
| `Big Brain Buster` | #25 Champion of Timber | Summon: 200 hasar, useTime 68, kullanım başına ~0.9 isabet, minyon |
| `Slime Slinging Slasher` | #25 Champion of Timber | Melee: 845 hasar, useTime 33, kullanım başına ~1.6 isabet |
| `The Regurgitator` | #25 Champion of Timber | Magic: 130 hasar, useTime 10, kullanım başına ~2.8 isabet, 20 mana |
| `Twilight Compendium` | #25 Champion of Timber | Magic: 570 hasar, useTime 50, kullanım başına ~2.8 isabet, 70 mana |
| `Destruction Cannon` | #35 Mutant | Summon: 275 hasar, useTime 70, kullanım başına ~6.0 isabet |
| `The Landslide` | #35 Mutant | Magic: 420 hasar, useTime 60, kullanım başına ~7.0 isabet, 24 mana |
| `Umbra Regalia` | #35 Mutant | Melee: 480 hasar, useTime 27, kullanım başına ~1.5 isabet |

## Zırhlar (53)

| Eşya | İlk kullanılabildiği boss | Motorun kullandığı değer |
| :--- | :--- | :--- |
| `Platinum Armor` | #1 Trojan Squirrel | +20 Defense |
| `Gladiator Armor` | #1 Trojan Squirrel | +16 Defense |
| `Ninja Armor` | #3 Eye of Cthulhu | +9 Defense, +%9 kritik, hareket +0.4 |
| `Shadow Armor` | #6 Brain of Cthulhu | +19 Defense, +%15 kritik |
| `Meteor Armor` | #7 Queen Bee | +16 Defense, +%27 hasar, hasar/kritik/hız yalnız Magic |
| `Fossil Armor` | #7 Queen Bee | +13 Defense, +%5 hasar, +%8 kritik, hasar/kritik/hız yalnız Ranged |
| `Bee Armor` | #8 Skeletron | +13 Defense, +%23 hasar, +2 minyon slotu, hasar/kritik/hız yalnız Summon |
| `Jungle Armor` | #1 Trojan Squirrel | +17 Defense, +%12 kritik, hasar/kritik/hız yalnız Magic |
| `Crimson Armor` | #7 Queen Bee | +19 Defense, +%9 hasar, +2.5 can/sn |
| `Necro Armor` | #9 Deerclops | +19 Defense, +%15 hasar, +%10 kritik, hasar/kritik/hız yalnız Ranged |
| `Obsidian Armor` | #6 Brain of Cthulhu | +15 Defense, +%31 hasar, +%15 saldırı hızı, +1 minyon slotu, hasar/kritik/hız yalnız Summon |
| `Molten Armor` | #7 Queen Bee | +25 Defense, +%17 hasar, +%7 kritik, +%7 saldırı hızı, hasar/kritik/hız yalnız Melee |
| `Nekomi Armor` | #11 Wall of Flesh | +17 Defense, +%4 DR, +%7 hasar, +%7 kritik, +2 minyon slotu, hareket +0.5, ~22 ek DPS (tahmin) |
| `Adept Armor` | #6 Brain of Cthulhu | +15 Defense, +%29 hasar, +%15 kritik, hasar/kritik/hız yalnız Summon |
| `Explorer Armor` | #1 Trojan Squirrel | +7 Defense, +0.6 can/sn, hareket +0.3 |
| `Bramblemage Armor` | #4 Cursed Coffin | +15 Defense, +%14 hasar, ~18 ek DPS (tahmin), hasar/kritik/hız yalnız Magic |
| `Squirreltech Armor` | #1 Trojan Squirrel | +8 Defense, hareket +0.7 |
| `Spider Armor` | #12 Queen Slime | +20 Defense, +%28 hasar, +3 minyon slotu, hasar/kritik/hız yalnız Summon |
| `Forbidden Armor` | #12 Queen Slime | +26 Defense, +%25 hasar, +2 minyon slotu, hasar/kritik/hız yalnız Magic ve Summon |
| `Cobalt Armor` | #12 Queen Slime | `Cobalt Helmet` ile, +32 Defense, +%3 hasar, +%5 kritik, Melee: +%15 hasar +%15 saldırı hızı (hız kırbaçta da); `Cobalt Mask` ile, +23 Defense, +%3 hasar, +%5 kritik, Ranged: +%10 hasar +%10 kritik; `Cobalt Hat` ile, +21 Defense, +%3 hasar, +%5 kritik, Magic: +%10 hasar +%9 kritik |
| `Palladium Armor` | #12 Queen Slime | `Palladium Mask` ile, +32 Defense, +%5 hasar, +%3 kritik, +2 can/sn, Melee: +%12 hasar +%12 saldırı hızı (hız kırbaçta da); `Palladium Helmet` ile, +23 Defense, +%5 hasar, +%3 kritik, +2 can/sn, Ranged: +%9 hasar +%9 kritik; `Palladium Headgear` ile, +21 Defense, +%5 hasar, +%3 kritik, +2 can/sn, Magic: +%9 hasar +%9 kritik |
| `Mythril Armor` | #12 Queen Slime | `Mythril Helmet` ile, +37 Defense, +%7 hasar, +%10 kritik, Melee: +%10 hasar +%18 kritik; `Mythril Hat` ile, +27 Defense, +%7 hasar, +%10 kritik, Ranged: +%12 hasar +%7 kritik; `Mythril Hood` ile, +24 Defense, +%7 hasar, +%10 kritik, Magic: +%15 hasar |
| `Orichalcum Armor` | #12 Queen Slime | `Orichalcum Mask` ile, +42 Defense, +%8 hasar, +%6 kritik, ~35 ek DPS (tahmin), Melee: +%11 hasar +%11 saldırı hızı (hız kırbaçta da); `Orichalcum Helmet` ile, +30 Defense, +%8 hasar, +%6 kritik, ~35 ek DPS (tahmin), Ranged: +%15 kritik; `Orichalcum Headgear` ile, +27 Defense, +%8 hasar, +%6 kritik, ~35 ek DPS (tahmin), Magic: +%18 kritik |
| `Adamantite Armor` | #12 Queen Slime | `Adamantite Helmet` ile, +50 Defense, +%8 hasar, +%7 kritik, Melee: +%14 hasar +%7 kritik +%20 saldırı hızı (hız kırbaçta da); `Adamantite Mask` ile, +36 Defense, +%8 hasar, +%7 kritik, Ranged: +%14 hasar +%10 kritik; `Adamantite Headgear` ile, +32 Defense, +%8 hasar, +%7 kritik, Magic: +%12 hasar +%12 kritik |
| `Titanium Armor` | #12 Queen Slime | `Titanium Mask` ile, +49 Defense, +%7 hasar, +%6 kritik, Melee: +%9 hasar +%9 kritik +%9 saldırı hızı (hız kırbaçta da); `Titanium Helmet` ile, +34 Defense, +%7 hasar, +%6 kritik, Ranged: +%16 hasar +%7 kritik; `Titanium Headgear` ile, +30 Defense, +%7 hasar, +%6 kritik, Magic: +%16 hasar +%7 kritik |
| `Frost Armor` | #12 Queen Slime | +43 Defense, +%26 hasar, +%11 kritik, Melee: +%10 saldırı hızı (hız kırbaçta da), hasar/kritik/hız yalnız Melee ve Ranged |
| `Crystal Assassin Armor` | #13 Banished Baron | +36 Defense, +%15 hasar, +%15 kritik, hareket +0.4, Melee: +%10 saldırı hızı (hız kırbaçta da) |
| `Hallowed Armor` | #15 Skeletron Prime | `Hallowed Mask` ile, +50 Defense, +%7 hasar, +%7 kritik, ~%12 dodge, hareket +0.4, Melee: +%10 hasar +%10 kritik +%10 saldırı hızı (hız kırbaçta da); `Hallowed Helmet` ile, +35 Defense, +%7 hasar, +%7 kritik, ~%12 dodge, hareket +0.4, Ranged: +%15 hasar +%8 kritik; `Hallowed Headgear` ile, +31 Defense, +%7 hasar, +%7 kritik, ~%12 dodge, hareket +0.4, Magic: +%12 hasar +%12 kritik; `Hallowed Hood` ile, +27 Defense, +%7 hasar, +%7 kritik, +3 minyon slotu, ~%12 dodge, hareket +0.4, Summon: +%10 hasar |
| `Chlorophyte Armor` | #17 Lifelight | `Chlorophyte Mask` ile, +51 Defense, +%5 DR, +%5 hasar, +%15 kritik, ~70 ek DPS (tahmin), Melee: +%16 hasar +%6 kritik; `Chlorophyte Helmet` ile, +44 Defense, +%5 hasar, +%15 kritik, ~70 ek DPS (tahmin), Ranged: +%16 hasar; `Chlorophyte Headgear` ile, +38 Defense, +%5 hasar, +%15 kritik, ~70 ek DPS (tahmin), Magic: +%16 hasar |
| `Squire Armor` | #15 Skeletron Prime | +58 Defense, +2 can/sn, +1 nöbetçi slotu, Melee: +%15 hasar +%15 kritik, Summon: +%30 hasar |
| `Monk Armor` | #15 Skeletron Prime | +46 Defense, +1 nöbetçi slotu, Melee: +%20 hasar +%15 kritik +%20 saldırı hızı (hız kırbaçta da), Summon: +%30 hasar |
| `Huntress Armor` | #15 Skeletron Prime | +36 Defense, +1 nöbetçi slotu, Ranged: +%20 hasar +%10 kritik, Summon: +%30 hasar |
| `Apprentice Armor` | #15 Skeletron Prime | +32 Defense, +1 nöbetçi slotu, Magic: +%20 hasar +%20 kritik, Summon: +%30 hasar |
| `Turtle Armor` | #17 Lifelight | +65 Defense, +%15 DR, +%14 hasar, +%12 kritik, hasar/kritik/hız yalnız Melee |
| `Tiki Armor` | #19 Golem | +35 Defense, +%30 hasar, +4 minyon slotu, hasar/kritik/hız yalnız Summon |
| `Shroomite Armor` | #19 Golem | +51 Defense, +%13 hasar, +%25 kritik, +%15 mermi hasarı, hareket +0.5, hasar/kritik/hız yalnız Ranged |
| `Spectre Armor` | #19 Golem | +42 Defense, +%25 hasar, +%17 kritik, hasar/kritik/hız yalnız Magic |
| `Spooky Armor` | #19 Golem | +30 Defense, +%58 hasar, +4 minyon slotu, hareket +0.5, hasar/kritik/hız yalnız Summon |
| `Beetle Armor` | #20 Betsy | +73 Defense, +%25 DR, +%11 hasar, +%5 kritik, +%6 saldırı hızı, hasar/kritik/hız yalnız Melee |
| `Beetle Scale Armor` | #20 Betsy | +61 Defense, +%34 hasar, +%8 kritik, +%32 saldırı hızı, hasar/kritik/hız yalnız Melee |
| `Valhalla Knight Armor` | #20 Betsy | +68 Defense, +4 can/sn, +2 nöbetçi slotu, Melee: +%10 hasar +%20 kritik, Summon: +%60 hasar |
| `Shinobi Infiltrator Armor` | #20 Betsy | +54 Defense, +2 nöbetçi slotu, Melee: +%20 hasar +%25 kritik +%20 saldırı hızı (hız kırbaçta da), Summon: +%60 hasar |
| `Red Riding Armor` | #20 Betsy | +48 Defense, +2 nöbetçi slotu, Ranged: +%25 hasar +%20 kritik, Summon: +%60 hasar |
| `Dark Artist Armor` | #20 Betsy | +42 Defense, +2 nöbetçi slotu, Magic: +%25 hasar +%25 kritik, Summon: +%60 hasar |
| `Gaia Armor` | #24 Moon Lord | +50 Defense, +%4 DR, +%30 hasar, +%18 kritik, +2 minyon slotu, hareket +0.6 |
| `Solar Flare Armor` | #25 Champion of Timber | +78 Defense, +%20 DR, +%29 hasar, +%26 kritik, +%15 saldırı hızı, +3 can/sn, hasar/kritik/hız yalnız Melee |
| `Vortex Armor` | #25 Champion of Timber | +62 Defense, +%36 hasar, +%27 kritik, hareket +0.5, hasar/kritik/hız yalnız Ranged |
| `Nebula Armor` | #25 Champion of Timber | +46 Defense, +%38 hasar, +%16 kritik, +5 can/sn, hareket +0.5, hasar/kritik/hız yalnız Magic |
| `Gaia Offense Armor` | #24 Moon Lord | +30 Defense, -50 maks. can, -%11 DR, +%60 hasar, +%33 kritik, +20 zırh delme, +2 minyon slotu, hareket +0.6 |
| `Stardust Armor` | #25 Champion of Timber | +38 Defense, +%66 hasar, +5 minyon slotu, +1 nöbetçi slotu, hasar/kritik/hız yalnız Summon |
| `Eridanus Armor` | #34 Abominationn | +70 Defense, +%4 DR, +%35 hasar, +%30 kritik, +4 minyon slotu, ~600 ek DPS (tahmin), aktif sınıfa ek +%55 hasar, +%20 kritik, +%30 hız |
| `Eternal Armor` | başlangıç | +170 Defense, +200 maks. can, +%30 DR, +%170 hasar, +%70 kritik, +%20 saldırı hızı, +10 minyon slotu, +7 can/sn, +10 nöbetçi slotu, ölümden döndürür (4000 can), ~20000 ek DPS (tahmin), Melee: +%40 saldırı hızı (hız kırbaçta da) |
| `Styx Armor` | #35 Mutant | +75 Defense, +%4 DR, +%55 hasar, +%30 kritik, +3 minyon slotu, +1.6 can/sn, can için bar dolmadan set tuşuna bas: her jeton 12 can verir, dolu barda ise can yerine büyük saldırı yapar |

## Enchantment'lar (62)

| Eşya | İlk kullanılabildiği boss | Motorun kullandığı değer |
| :--- | :--- | :--- |
| `Wizard Enchantment` | #12 Queen Slime | Altındaki Enchantment'ı Force seviyesine çıkarır |
| `Boreal Wood Enchantment` | #1 Trojan Squirrel | ~11 ek DPS (tahmin) |
| `Cactus Enchantment` | #1 Trojan Squirrel | ~8 ek DPS (tahmin) |
| `Pumpkin Enchantment` | #1 Trojan Squirrel | +1 can/sn, ~6 ek DPS (tahmin) |
| `Copper Enchantment` | #1 Trojan Squirrel | ~14 ek DPS (tahmin) |
| `Tin Enchantment` | #1 Trojan Squirrel | isabetle +%25'e kadar kritik |
| `Silver Enchantment` | #1 Trojan Squirrel | ~10 ek DPS (tahmin) |
| `Tungsten Enchantment` | #1 Trojan Squirrel | ~7 ek DPS (tahmin) |
| `Jungle Enchantment` | #1 Trojan Squirrel | dash, hareket +1.5, ~11 ek DPS (tahmin) |
| `Ninja Enchantment` | #3 Eye of Cthulhu | ~8 ek DPS (tahmin) |
| `Gladiator Enchantment` | #1 Trojan Squirrel | +%5 DR, ~13 ek DPS (tahmin) |
| `Fossil Enchantment` | #7 Queen Bee | +1 can/sn, ölümden döndürür (40 can) |
| `Crimson Enchantment` | #7 Queen Bee | can çalma, hareket +0.5 |
| `Shadow Enchantment` | #6 Brain of Cthulhu | ~28 ek DPS (tahmin) |
| `Bee Enchantment` | #8 Skeletron | +0.8 can/sn, hareket +1.6, ~15 ek DPS (tahmin) |
| `Obsidian Enchantment` | #7 Queen Bee | debuff bağışıklığı, ~17 ek DPS (tahmin) |
| `Molten Enchantment` | #7 Queen Bee | +%9 hasar, ~12 ek DPS (tahmin) |
| `Necro Enchantment` | #9 Deerclops | +%12 hasar |
| `Palladium Enchantment` | #12 Queen Slime | +1 can/sn, ~12 ek DPS (tahmin) |
| `Cobalt Enchantment` | #12 Queen Slime | hareket +0.8, ~25 ek DPS (tahmin) |
| `Mythril Enchantment` | #12 Queen Slime | +%8 saldırı hızı |
| `Orichalcum Enchantment` | #12 Queen Slime | ~21 ek DPS (tahmin) |
| `Adamantite Enchantment` | #12 Queen Slime | +%20 atış hızı (güdümlüde yarısı) |
| `Titanium Enchantment` | #12 Queen Slime | +%8 DR, ~27 ek DPS (tahmin) |
| `Forbidden Enchantment` | #12 Queen Slime | ~40 ek DPS (tahmin) |
| `Hallowed Enchantment` | #15 Skeletron Prime | +%10 iksir iyileştirmesi, 100 fazla can |
| `Chlorophyte Enchantment` | #17 Lifelight | dash, hareket +0.6, ~42 ek DPS (tahmin) |
| `Turtle Enchantment` | #17 Lifelight | +%3 saldırı hızı, hareket +0.8 |
| `Shroomite Enchantment` | #19 Golem | +%4 hasar, +%4 kritik, ~45 ek DPS (tahmin) |
| `Spectre Enchantment` | #19 Golem | ölümden döndürür (100 can), ~35 ek DPS (tahmin) |
| `Spooky Enchantment` | #19 Golem | ~90 ek DPS (tahmin) |
| `Beetle Enchantment` | #20 Betsy | +%11 DR, ~80 ek DPS (tahmin) |
| `Valhalla Knight Enchantment` | #20 Betsy | bu dövüşte sayısal katkısı yok |
| `Ancient Cobalt Enchantment` | #1 Trojan Squirrel | hareket +0.6, ~5 ek DPS (tahmin) |
| `Ancient Hallowed Enchantment` | #15 Skeletron Prime | ~90 ek DPS (tahmin) |
| `Ancient Shadow Enchantment` | #4 Cursed Coffin | ~16 ek DPS (tahmin) |
| `Apprentice Enchantment` | #15 Skeletron Prime | ~35 ek DPS (tahmin) |
| `Dark Artist Enchantment` | #20 Betsy | ~100 ek DPS (tahmin) |
| `Ash Wood Enchantment` | #1 Trojan Squirrel | debuff bağışıklığı, ~6 ek DPS (tahmin) |
| `Crystal Assassin Enchantment` | #13 Banished Baron | +%2 kritik, dash, hareket +2.2 |
| `Ebonwood Enchantment` | #1 Trojan Squirrel | +%5 DR, ~6 ek DPS (tahmin) |
| `Snow Enchantment` | #1 Trojan Squirrel | ~10 ek DPS (tahmin) |
| `Frost Enchantment` | #12 Queen Slime | ~60 ek DPS (tahmin) |
| `Huntress Enchantment` | #15 Skeletron Prime | ~100 ek DPS (tahmin) |
| `Red Riding Enchantment` | #21 Duke Fishron | ~220 ek DPS (tahmin) |
| `Iron Enchantment` | #1 Trojan Squirrel | +%2.5 DR |
| `Lead Enchantment` | #1 Trojan Squirrel | debuff bağışıklığı, ~8 ek DPS (tahmin) |
| `Meteor Enchantment` | #7 Queen Bee | hareket +1.2, ~7 ek DPS (tahmin) |
| `Monk Enchantment` | #15 Skeletron Prime | dash, hareket +2, ~50 ek DPS (tahmin) |
| `Shinobi Infiltrator Enchantment` | #20 Betsy | dash, hareket +2.3, ~110 ek DPS (tahmin) |
| `Nebula Enchantment` | #25 Champion of Timber | +%10 hasar, +1.5 can/sn, ~450 ek DPS (tahmin) |
| `Solar Enchantment` | #25 Champion of Timber | +%10 DR, ~950 ek DPS (tahmin) |
| `Stardust Enchantment` | #25 Champion of Timber | ~%4 dodge, ~40 ek DPS (tahmin) |
| `Vortex Enchantment` | #25 Champion of Timber | ~290 ek DPS (tahmin) |
| `Palm Wood Enchantment` | #1 Trojan Squirrel | ~11 ek DPS (tahmin) |
| `Pearlwood Enchantment` | #12 Queen Slime | +%4 kritik, ~12 ek DPS (tahmin) |
| `Rich Mahogany Enchantment` | #1 Trojan Squirrel | +%3 DR, hareket +0.4 |
| `Shadewood Enchantment` | #1 Trojan Squirrel | ~12 ek DPS (tahmin) |
| `Rain Enchantment` | #1 Trojan Squirrel | ~%3 dodge, hareket +0.2 |
| `Spider Enchantment` | #12 Queen Slime | +%8 kritik, ~60 ek DPS (tahmin) |
| `Squire Enchantment` | #15 Skeletron Prime | hareket +0.3 |
| `Tiki Enchantment` | #19 Golem | +%6 hasar, hasar/kritik/hız yalnız Summon |

## Force'lar (9)

| Eşya | İlk kullanılabildiği boss | Motorun kullandığı değer |
| :--- | :--- | :--- |
| `Force of Timber` | #25 Champion of Timber | ~500 ek DPS (tahmin) |
| `Force of Terra` | #25 Champion of Timber | +%3 kritik, ~650 ek DPS (tahmin) |
| `Force of Earth` | #25 Champion of Timber | +%12 DR, +%8 saldırı hızı, +%15 atış hızı (güdümlüde yarısı), +2.5 can/sn, ~150 ek DPS (tahmin) |
| `Force of Nature` | #25 Champion of Timber | +%20 hasar, can çalma, ~575 ek DPS (tahmin) |
| `Force of Life` | #25 Champion of Timber | +%8 DR, +%20 hasar, hareket +4.5, ~425 ek DPS (tahmin) |
| `Force of Death` | #25 Champion of Timber | dash, hareket +2.5, ~850 ek DPS (tahmin) |
| `Force of Spirit` | #25 Champion of Timber | +%15 iksir iyileştirmesi, 150 fazla can, ölümden döndürür (200 can), ~350 ek DPS (tahmin) |
| `Force of Will` | #25 Champion of Timber | +%10 DR, hareket +0.3, ~800 ek DPS (tahmin) |
| `Force of Cosmos` | #34 Abominationn | hareket +1.9, ~1500 ek DPS (tahmin) |

## Soul'lar (12)

| Eşya | İlk kullanılabildiği boss | Motorun kullandığı değer |
| :--- | :--- | :--- |
| `Berserker's Soul` | #25 Champion of Timber | +%22 hasar, +%10 kritik, +%20 saldırı hızı, ikinci yoyo (yalnız yoyo silahlarında), hasar/kritik/hız yalnız Melee |
| `Sniper's Soul` | #25 Champion of Timber | +%22 hasar, +%10 kritik, +5 zırh delme, hasar/kritik/hız yalnız Ranged |
| `Arch Wizard's Soul` | #25 Champion of Timber | +%22 hasar, +%10 kritik, hasar/kritik/hız yalnız Magic |
| `Conjurist's Soul` | #25 Champion of Timber | +%22 hasar, +3 minyon slotu, hasar/kritik/hız yalnız Summon |
| `Colossus Soul` | #25 Champion of Timber | +10 Defense, +50 maks. can, +%20 DR, +2 can/sn, +%33 iksir iyileştirmesi, debuff bağışıklığı |
| `Supersonic Soul` | #25 Champion of Timber | ~%16.7 dodge, uzun i-frame, dash, hareket +4.5, debuff bağışıklığı |
| `Flight Mastery Soul` | #25 Champion of Timber | hareket +5.2 |
| `Soul of the Universe` | #35 Mutant | +%50 hasar, +%25 kritik, +%25 saldırı hızı, +3 minyon slotu, ikinci yoyo (yalnız yoyo silahlarında) |
| `Soul of Dimensions` | #35 Mutant | +12 Defense, +100 maks. can, +%20 DR, +2 can/sn, +%33 iksir iyileştirmesi, ~%16.7 dodge, uzun i-frame, dash, hareket +7.7, debuff bağışıklığı, ~20 ek DPS (tahmin) |
| `Soul of Terraria` | #35 Mutant | +%30 DR, +%20 hasar, +%3 kritik, +%8 saldırı hızı, +%15 atış hızı (güdümlüde yarısı), +2.5 can/sn, can çalma, +%15 iksir iyileştirmesi, 150 fazla can, ölümden döndürür (300 can), dash, hareket +4.7, ~2000 ek DPS (tahmin) |
| `Soul of the Master` | #35 Mutant | +7 Defense, +50 maks. can, +%12 DR, +%12 hasar, +%24 kritik, +%20 saldırı hızı, +14 zırh delme, +2.5 can/sn, can çalma, ~%10 dodge, Precision Mode, dash, hareket +3, debuff bağışıklığı, ~1500 ek DPS (tahmin) |
| `Soul of Eternity` | başlangıç | +107 Defense, +50 maks. can, +%82 DR, +%282 hasar, +%127 kritik, +%128 saldırı hızı, +%15 atış hızı (güdümlüde yarısı), +14 zırh delme, +20 minyon slotu, +9 can/sn, +10 nöbetçi slotu, can çalma, +%48 iksir iyileştirmesi, 150 fazla can, ~%26.7 dodge, ölümden döndürür (300 can), uzun i-frame, ikinci yoyo (yalnız yoyo silahlarında), Precision Mode, dash, hareket +10.4, debuff bağışıklığı, ~3520 ek DPS (tahmin) |

## Diğer aksesuarlar (131)

| Eşya | İlk kullanılabildiği boss | Motorun kullandığı değer |
| :--- | :--- | :--- |
| `Hermes Boots` | #1 Trojan Squirrel | hareket +1.6 |
| `Flurry Boots` | #1 Trojan Squirrel | hareket +1.6 |
| `Sailfish Boots` | #1 Trojan Squirrel | hareket +1.6 |
| `Dunerider Boots` | #1 Trojan Squirrel | hareket +1.6 |
| `Spectre Boots` | #4 Cursed Coffin | hareket +2 |
| `Hermes/Spectre Boots` | başlangıç | hareket +1.8 |
| `Lightning Boots` | #7 Queen Bee | hareket +2.4 |
| `Lightning/Frostspark Boots` | #7 Queen Bee | hareket +2.5 |
| `Frostspark Boots` | #7 Queen Bee | hareket +2.6 |
| `Terraspark Boots` | #8 Skeletron | hareket +2.8, debuff bağışıklığı |
| `Terraspark/Zephyrus Boots` | başlangıç | hareket +3, debuff bağışıklığı |
| `Amphibian Boots` | #4 Cursed Coffin | hareket +2.5 |
| `Zephyrus Boots` | #11 Wall of Flesh | hareket +3.2, debuff bağışıklığı |
| `Aeolus Boots` | #17 Lifelight | hareket +3.8, debuff bağışıklığı |
| `Magiluminescence` | #1 Trojan Squirrel | hareket +1.2 |
| `Cloud in a Bottle` | #1 Trojan Squirrel | hareket +1.3 |
| `Blizzard in a Bottle` | #1 Trojan Squirrel | hareket +1.4 |
| `Sandstorm in a Bottle` | #1 Trojan Squirrel | hareket +1.6 |
| `Tsunami in a Bottle` | #1 Trojan Squirrel | hareket +1.4 |
| `Shiny Red Balloon` | #1 Trojan Squirrel | hareket +1.3 |
| `Bundle of Horseshoe Balloons` | #7 Queen Bee | hareket +2.5 |
| `Fledgling Wings` | #1 Trojan Squirrel | hareket +1.7 |
| `Fairy Wings` | #12 Queen Slime | hareket +2.4 |
| `Harpy Wings` | #12 Queen Slime | hareket +2.5 |
| `Frozen Wings` | #12 Queen Slime | hareket +2.7 |
| `Fairy/Frozen Wings` | başlangıç | hareket +2.6 |
| `Gelic Wings` | #13 Banished Baron | hareket +2.9, debuff bağışıklığı, ~10 ek DPS (tahmin) |
| `Gelic/Frozen Wings` | başlangıç | hareket +2.8, debuff bağışıklığı |
| `Gelic/Butterfly Wings` | başlangıç | hareket +3, debuff bağışıklığı |
| `Butterfly Wings` | #17 Lifelight | hareket +3.1 |
| `Flame Wings` | #17 Lifelight | hareket +3.1 |
| `Butterfly/Flame Wings` | başlangıç | hareket +3.1 |
| `Spooky Wings` | #19 Golem | hareket +3.5 |
| `Festive Wings` | #19 Golem | hareket +3.4 |
| `Steampunk/Spooky Wings` | başlangıç | hareket +3.4 |
| `Betsy's Wings` | #21 Duke Fishron | hareket +4 |
| `Fishron Wings` | #22 Empress of Light | hareket +4.1 |
| `Empress Wings` | #23 Lunatic Cultist | hareket +4.2 |
| `Fishron/Empress Wings` | başlangıç | hareket +4.2 |
| `Empress/Fishron Wings` | başlangıç | hareket +4.2 |
| `Celestial Starboard` | #25 Champion of Timber | hareket +4.8 |
| `Soaring Insignia` | #23 Lunatic Cultist | hareket +3.2 |
| `Climbing Claws` | #1 Trojan Squirrel | hareket +0.8 |
| `Shoe Spikes` | #1 Trojan Squirrel | hareket +0.8 |
| `Tiger Climbing Gear` | #4 Cursed Coffin | hareket +1.2 |
| `Shield of Cthulhu` | #4 Cursed Coffin | +2 Defense, dash, hareket +2.2 |
| `The Queen's Stinger` | #8 Skeletron | +3 zırh delme, dash, hareket +1, debuff bağışıklığı, ~9 ek DPS (tahmin) |
| `Necromantic Brew` | #9 Deerclops | +3 Defense, debuff bağışıklığı, ~45 ek DPS (tahmin) |
| `Tabi` | #19 Golem | dash, hareket +2.6 |
| `Master Ninja Gear` | #19 Golem | ~%10 dodge, dash, hareket +2.9 |
| `Betsy's Heart` | #21 Duke Fishron | dash, hareket +1.4, debuff bağışıklığı, ~50 ek DPS (tahmin) |
| `Shackle` | #1 Trojan Squirrel | +1 Defense |
| `Slimy Shield` | #3 Eye of Cthulhu | +2 Defense, hareket +0.7, debuff bağışıklığı, ~4 ek DPS (tahmin) |
| `Bezoar` | #1 Trojan Squirrel | debuff bağışıklığı |
| `Cobalt Shield` | #9 Deerclops | +1 Defense, debuff bağışıklığı |
| `Obsidian Shield` | #9 Deerclops | +2 Defense, debuff bağışıklığı |
| `Ankh Shield` | #12 Queen Slime | +4 Defense, debuff bağışıklığı |
| `Worm Scarf` | #6 Brain of Cthulhu | +%17 DR |
| `Brain of Confusion` | #7 Queen Bee | +%6 kritik, ~%14 dodge |
| `Cross Necklace` | #12 Queen Slime | uzun i-frame |
| `Star Veil` | #12 Queen Slime | uzun i-frame, ~20 ek DPS (tahmin) |
| `Charm of Myths` | #12 Queen Slime | +1 can/sn, +%33 iksir iyileştirmesi |
| `Band of Regeneration` | #1 Trojan Squirrel | +1 can/sn |
| `Mana Cloak` | #12 Queen Slime | ~20 ek DPS (tahmin) |
| `Frozen Shield` | #19 Golem | +6 Defense, +%12 DR |
| `Hero Shield` | #19 Golem | +10 Defense |
| `Paladin's Shield` | #19 Golem | +6 Defense |
| `Reinforced Plating` | #16 The Twins | +7 Defense, +%5.5 DR, debuff bağışıklığı |
| `Remote Control` | #15 Skeletron Prime | debuff bağışıklığı, ~75 ek DPS (tahmin) |
| `Fused Lens` | #17 Lifelight | -20 Defense, +%15 kritik, +%15 saldırı hızı, +15 zırh delme, -3.5 can/sn, debuff bağışıklığı, ~24 ek DPS (tahmin) |
| `Pure Heart` | #17 Lifelight | +50 maks. can, +14 zırh delme, hareket +0.9, debuff bağışıklığı, ~40 ek DPS (tahmin) |
| `Dubious Circuitry` | #17 Lifelight | -10 Defense, +%3 DR, +%12 kritik, +%20 saldırı hızı, -5 can/sn, debuff bağışıklığı, ~80 ek DPS (tahmin) |
| `Biotonic` | #11 Wall of Flesh | +4 Defense, can çalma, ~%10 dodge, debuff bağışıklığı, ~5 ek DPS (tahmin) |
| `Magical Bulb` | #19 Golem | +1.5 can/sn, debuff bağışıklığı, ~110 ek DPS (tahmin) |
| `Lihzahrd Treasure Box` | #20 Betsy | +8 Defense, hareket +0.6, debuff bağışıklığı, ~55 ek DPS (tahmin) |
| `Supreme Deathbringer Fairy` | #11 Wall of Flesh | +%3 DR, +%8 saldırı hızı, dash, hareket +1.6, debuff bağışıklığı, ~65 ek DPS (tahmin) |
| `Chalice of the Moon` | #25 Champion of Timber | hareket +1.2, debuff bağışıklığı, ~250 ek DPS (tahmin) |
| `Mutant Antibodies` | #22 Empress of Light | +%25 hasar, -0.7 can/sn, hareket +1, debuff bağışıklığı |
| `Precision Seal` | #23 Lunatic Cultist | Precision Mode, debuff bağışıklığı |
| `Agitating Lens` | #4 Cursed Coffin | -6 Defense, -%6 DR, +%11 saldırı hızı, debuff bağışıklığı |
| `Sparkling Adoration` | #11 Wall of Flesh | %25'e kadar graze hasarı, debuff bağışıklığı |
| `Shark Tooth Necklace` | #1 Trojan Squirrel | +5 zırh delme |
| `Stinger Necklace` | #8 Skeletron | +5 zırh delme, +0.5 can/sn, ~15 ek DPS (tahmin) |
| `Hive Pack` | #8 Skeletron | bu dövüşte sayısal katkısı yok |
| `Warrior Emblem` | #12 Queen Slime | +%15 hasar, hasar/kritik/hız yalnız Melee |
| `Ranger Emblem` | #12 Queen Slime | +%15 hasar, hasar/kritik/hız yalnız Ranged |
| `Sorcerer Emblem` | #12 Queen Slime | +%15 hasar, hasar/kritik/hız yalnız Magic |
| `Summoner Emblem` | #12 Queen Slime | +%15 hasar, hasar/kritik/hız yalnız Summon |
| `Avenger Emblem` | #17 Lifelight | +%12 hasar |
| `Destroyer Emblem` | #20 Betsy | +%10 hasar, +%8 kritik |
| `Fire Gauntlet` | #17 Lifelight | +%12 hasar, +%12 saldırı hızı, hasar/kritik/hız yalnız Melee |
| `Feral Claws` | #1 Trojan Squirrel | Melee: +%12 saldırı hızı (hız kırbaçta da) |
| `Yoyo Glove` | #12 Queen Slime | ikinci yoyo (yalnız yoyo silahlarında) |
| `Yoyo Bag` | #12 Queen Slime | ikinci yoyo (yalnız yoyo silahlarında) |
| `Berserker's Glove` | #12 Queen Slime | +8 Defense, Melee: +%12 saldırı hızı (hız kırbaçta da) |
| `Flesh Knuckles` | #12 Queen Slime | +8 Defense |
| `Putrid Scent` | #12 Queen Slime | +%5 hasar, +%5 kritik |
| `Magic Quiver` | #12 Queen Slime | +%10 ok hasarı |
| `Celestial Emblem` | #17 Lifelight | +%15 hasar, hasar/kritik/hız yalnız Magic |
| `Eye of the Golem` | #20 Betsy | +%10 kritik |
| `Pygmy Necklace` | #8 Skeletron | +1 minyon slotu |
| `Necromantic Scroll` | #19 Golem | +%10 hasar, +1 minyon slotu, hasar/kritik/hız yalnız Summon |
| `Hercules Beetle` | #19 Golem | +%15 hasar, hasar/kritik/hız yalnız Summon |
| `Apprentice's Scarf` | #7 Queen Bee | +%10 hasar, +1 nöbetçi slotu, hasar/kritik/hız yalnız Summon |
| `Recon Scope` | #20 Betsy | +%10 hasar, +%10 kritik, hasar/kritik/hız yalnız Ranged |
| `Celestial Shell` | #20 Betsy | +6 Defense, +%10 hasar, +%2 kritik, +1.5 can/sn, Melee: +%10 saldırı hızı (hız kırbaçta da) |
| `Papyrus Scarab` | #19 Golem | +%15 hasar, +1 minyon slotu, hasar/kritik/hız yalnız Summon |
| `Verdant Doomsayer Mask` | #24 Moon Lord | +1.5 can/sn, debuff bağışıklığı, ~125 ek DPS (tahmin) |
| `Mark of the Master` | #25 Champion of Timber | +%5 DR, +%8 hasar, +%8 kritik, Precision Mode, dash, hareket +1.6, debuff bağışıklığı, ~340 ek DPS (tahmin) |
| `Lithospheric Lantern` | #19 Golem | debuff bağışıklığı, ~60 ek DPS (tahmin) |
| `Burning Desire` | #35 Mutant | %30'e kadar graze hasarı, debuff bağışıklığı |
| `Anabasis Cell` | #35 Mutant | ölümden döndürür (1 can), debuff bağışıklığı |
| `Celestial Rune` | #24 Moon Lord | debuff bağışıklığı, ~80 ek DPS (tahmin) |
| `Crystal Skull` | #1 Trojan Squirrel | -%15 DR, +%15 hasar, debuff bağışıklığı, ~8 ek DPS (tahmin) |
| `Deerclawps` | #10 Deviantt (2.0) | +%3 DR, hareket +0.3, debuff bağışıklığı, ~15 ek DPS (tahmin) |
| `Dread Shell` | #12 Queen Slime | +2 Defense, +%8 hasar, ~%3 dodge, debuff bağışıklığı, ~35 ek DPS (tahmin) |
| `Eurus Socks` | #1 Trojan Squirrel | hareket +1.2 |
| `Freezing Lungs` | #4 Cursed Coffin | +4 Defense, debuff bağışıklığı, ~4 ek DPS (tahmin) |
| `Gutted Heart` | #7 Queen Bee | +40 maks. can, ~%2 dodge |
| `Rotting Heart` | #6 Brain of Cthulhu | hareket +0.3, ~25 ek DPS (tahmin) |
| `Pungent Eyeball` | #12 Queen Slime | +10 zırh delme, debuff bağışıklığı |
| `Ice Queen's Tiara` | #19 Golem | +5 Defense, +%5 DR, ~%3 dodge, ~50 ek DPS (tahmin) |
| `Pumpking's Cape` | #19 Golem | +%10 kritik, can çalma, ~%3 dodge |
| `Saucer Control Console` | #20 Betsy | debuff bağışıklığı, ~130 ek DPS (tahmin) |
| `Nymph's Perfume` | #1 Trojan Squirrel | can çalma, debuff bağışıklığı |
| `Squeaky Toy` | #1 Trojan Squirrel | ~%10 dodge |
| `Wretched Pouch` | #12 Queen Slime | -%5 DR, debuff bağışıklığı, ~60 ek DPS (tahmin) |
| `Wyvern Feather` | #12 Queen Slime | hareket +0.8, debuff bağışıklığı |
| `Devilshield` | #20 Betsy | +10 Defense, +%12 DR |
| `Hallowed Pendant` | #15 Skeletron Prime | uzun i-frame, ~15 ek DPS (tahmin) |
| `Cosmic Core` | #34 Abominationn | +%10 hasar, debuff bağışıklığı |

## Binekler (15)

| Eşya | İlk kullanılabildiği boss | Motorun kullandığı değer |
| :--- | :--- | :--- |
| `Fuzzy Carrot` | #1 Trojan Squirrel | ~40 mph, yerde koşar, zıplar, hitbox +20 px · Angler görev ödülü |
| `Slimy Saddle` | #3 Eye of Cthulhu | ~20 mph, yerde koşar, zıplar, hitbox +20 px · King Slime (%25, çantadan %50) |
| `Honeyed Goggles` | #8 Skeletron | ~20 mph, süreli havada kalma, hitbox +16 px · Queen Bee (%5, çantadan %11) |
| `Blessed Apple` | #12 Queen Slime | ~61 mph, yerde koşar, zıplar, hitbox +34 px · Unicorn (%2.5, Expert+ %3.3) |
| `Ancient Horn` | #12 Queen Slime | ~41 mph, yerde koşar, zıplar, hitbox +8 px · Basilisk (%2) |
| `Goat Skull` | #12 Queen Slime | ~61 mph, yerde koşar, zıplar, hitbox +34 px · Wall of Flesh (Master, %25) |
| `Scaly Truffle` | #12 Queen Slime | ~46 mph, kısa uçuş, hitbox +20 px · Hardmode'da kar + Hallow/Corruption/Crimson balıkçılığı |
| `Gelatinous Pillion` | #13 Banished Baron | ~28 mph, kısa uçuş, hitbox +20 px · Queen Slime (%25, çantadan %50) |
| `The Black Spot` | #13 Banished Baron | ~36 mph, sınırsız uçuş, hitbox +24 px · Flying Dutchman (Master, %25) |
| `Reindeer Bells` | #19 Golem | ~61 mph, kısa uçuş, hitbox +20 px · Ice Queen (Frost Moon 15. dalga, %6.7) |
| `Witch's Broom` | #19 Golem | ~46 mph, sınırsız uçuş, hitbox +0 px · Mourning Wood (Pumpkin Moon, Expert+, en çok %20) |
| `Hexxed Branch` | #19 Golem | ~82 mph, yerde koşar, zıplar, hitbox +25 px · Mourning Wood (Master, %25) |
| `Brain Scrambler` | #20 Betsy | ~41 mph, yerde koşar, zıplar, hitbox +16 px · Scutlix (Martian Madness, %3.3) |
| `Cosmic Car Key` | #20 Betsy | ~41 mph, sınırsız uçuş, hitbox +16 px · Martian Saucer (altı ödülden biri) |
| `Shrimpy Truffle` | #22 Empress of Light | ~40 mph, sınırsız uçuş, hitbox +14 px · Duke Fishron çantası (Expert+, %100) |
