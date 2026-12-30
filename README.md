# Fargo's Souls 2.0 Build Rehberi ve Puanlama Motoru

[![CI](https://github.com/BatuhanUyurca/fargos-souls-build-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/BatuhanUyurca/fargos-souls-build-engine/actions/workflows/ci.yml)

**Canlı rehber (GitHub Pages):** [batuhanuyurca.github.io/fargos-souls-build-engine](https://batuhanuyurca.github.io/fargos-souls-build-engine/) — repoyu klonlamadan doğrudan tarayıcıda çalışır.

Terraria'nın Fargo's Souls 2.0 (*Returnal*) modu için, her boss öncesi en güçlü ekipmanı **hesaplayan** bir Python motoru ve onun sonuçlarını gösteren sunucusuz bir web rehberi.

> **English:** A Python engine that searches for the strongest gear before each of 35 bosses in Terraria's Fargo's Souls 2.0 mod, at 4 difficulties and for 5 class setups (700 builds). Scores come from a damage and survival model, not from hand-written tier lists. The static site runs the same engine in the browser through Pyodide, so you can swap an item and see the score change. The site and guides are in Turkish.

![Moon Lord için beş sınıfın puan karşılaştırması](docs/build-karsilastirma.png)

## Ne yapıyor

- **700 build:** 35 boss × 5 sınıf × 4 zorluk. Silah, zırh, aksesuar ve reforge her zorluk için ayrı aranır.
- **Eşya Değiştir paneli:** Bir eşyayı değiştirince DPS, dayanma olasılığı ve puan yeniden hesaplanır. Motor tarayıcıda çalışır.
- **Rehber:** Boss taktikleri, kolaylık notu, vanilla farkları, savunma hesaplayıcısı ve eşya ağacı.

![Eşya Değiştir paneli](docs/esya-degistir.png)

## Nasıl çalışıyor

```
data/score_builds.py ──► export_site_data.py ──► site/data/*.js ──► site/index.html
   (motor + veri)    └─► export_docs.py ───────► Markdown rehberler
```

Puan 100 üzerindendir:

| Bileşen | Ağırlık |
|---|---:|
| Öldürme hızı | 45 |
| Dayanma olasılığı | 45 |
| Debuff bağışıklığı | 10 |

Öne çıkan teknik kararlar:

- **Elle verilmiş puan yok.** DPS ve dayanıklılık, kuşanılan eşyaların statlarından çıkar. Bir öneri yanlışsa puan değil, kaynak veri düzeltilir.
- **Tek motor, iki ortam.** Komut satırındaki Python dosyasının aynısı tarayıcıda Pyodide ile çalışır. Site testi, kopyanın güncel olduğunu ve 700 build'in aynı puanı verdiğini denetler.
- **Üretilen belgeler.** Site verisi ve rehberlerdeki tablolar motordan yazılır, elle güncellenmez.
- **Sunucu yok.** Site düz HTML, CSS ve JavaScript'tir; dosyadan açılır.

## Çalıştırma

Siteyi görmek için `site/index.html` dosyasını tarayıcıda aç. Eşya görselleri, yazı tipleri ve Eşya Değiştir paneli internet ister.

Motor yalnız Python standart kütüphanesini kullanır (Python 3.13 ile denendi):

```powershell
python data/score_builds.py             # özet tablo; 700 build'i arar, 15 dakikayı bulabilir
python data/score_builds.py --boss 35   # aynı hesap, tek bossun ayrıntısı
python data/export_site_data.py         # site verisini yeniden üret
python data/export_docs.py              # rehberleri yeniden üret
```

Testler:

```powershell
python data/test_score_builds.py        # 36 motor testi
pip install playwright
playwright install chromium
python data/test_site.py                # tarayıcıda site testi
```

## Verinin güvenilirliği

Değerler mod kaynak kodundan, oyun dosyalarından ve wiki'lerden alınır; Souls 2.0.0.17 sürümüne göredir. Koddan okunamayan girdiler (örneğin bazı silahların isabet sayısı) `TAHMİN`, kaynağı bulunamayanlar `DOĞRULANMADI` diye işaretlidir. Puanlar karşılaştırma içindir, oyun içi ölçüm değildir. Motor, bir isabet tahmini %25 şaşsa öne geçebilecek sınıfları "Yakın seçenek" olarak gösterir.

Formüller: [mechanics-and-formulas.md](data/mechanics-and-formulas.md) · Değişiklikler ve kaynaklar: [v4-degisiklikler.md](data/v4-degisiklikler.md)

## Rehberler

[İçindekiler](00-INDEX.md) · [Sistemler ve zorluklar](01-Sistemler-ve-Zorluklar.md) · [Pre-Hardmode](02-Pre-Hardmode-Buildler.md) · [Hardmode](03-Hardmode-Buildler.md) · [Post-Moon Lord](04-Post-Moon-Lord-Buildler.md) · [Puanlama](05-Puanlama-Sistemi-ve-En-Yuksek-Puanli-Buildler.md)

---

Resmî olmayan bir hayran projesidir; Re-Logic veya Fargo ekibiyle bağlantısı yoktur. Eşya görselleri [terraria.wiki.gg](https://terraria.wiki.gg) ve [fargosmods.wiki.gg](https://fargosmods.wiki.gg) üzerinden yüklenir. [MIT Lisansı](LICENSE) ile lisanslanmıştır.
