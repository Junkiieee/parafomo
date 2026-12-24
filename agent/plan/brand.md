# Parafomo marka kitabı (Marka 2027, "İşaret")

_Bütün kanallarda (site, YouTube, Instagram, e-posta, uygulama) uygulanır. Sahibi: Kaan. İlk sürüm 2026-10-06, bugünkü hâli 2026-12-24.
31 Mart 2027'ye kadar değişmez._

## Söz
**Paranı kaçırma.** Maaşın, zammın, yardımın, kiran, vergin: ne kadar, hangi gün? Cevap ilk ekranda, kaynağıyla.
- **Gelen para:** maaş, emekli aylığı, zam, yardım.
- **Giden para:** kira, vergi, harç, kredi ve kart faizi.
- **Eriyen para:** enflasyon karşısında altın, döviz, mevduat, borsa.

Ad her yerde **Parafomo** diye yazılır (ParaFOMO değil). Resmî kurum olmadığımız her sayfanın altında yazar.

## Kimin için
Telefonundan kendi parasını arayan, çoğu 35 yaş üstü: emekli, evde bakım ve engelli yakını, memur, asgari ücretli, kiracı.
Soruları: "Ne kadar oldu?", "Hangi gün yatacak?", "Bana ne kadar düşer?", "Fazla mı ödüyorum?"

## Fikir
Herkes ödeme gününü takvimde kalemle daire içine alır. Marka da bunu yapar: **aranan tek rakam ya da gün tükenmez kalemle halkalanır**,
sonuç **sarı nota** yazılır, zemin **takvim yaprağıdır**.

## Kurallar
1. Bir sayfada, kartta ya da videoda **yalnız bir** rakam halkalanır: aranan cevap.
2. **Sarı = açıklandı, kesin.** Tahmin "≈" ve "tahmin" sözüyle yazılır, yanında ne zaman kesinleşeceği durur.
3. Yeşil ve kırmızı yalnız veride (artış, düşüş, son gün).
4. Cümle düzeni: tamamı büyük harf başlık, emoji simge, ok işareti, orta nokta zinciri, gölge kart, gradyan yok.
5. Fotoğraf yalnız yazılarda ve gerçek konuyla ilgili.

## Renk
| Ad | Kod | Nerede |
|---|---|---|
| Kâğıt | #ffffff | zemin |
| Sarı not | #ffe45e | sonuç, kapak, ana düğme; açığı #fff6cc |
| Kalem | #2b3bff | halka, işaret; koyusu #1c28c4 bağlantı |
| Mürekkep | #15161c | yazı, rakam; ikinciler #43475a, #5d6275 |
| Çizgi | #dfe2ec | ayraç; zemin tonu #f4f5f9 |
| Artış / düşüş | #0b7a4b / #c2182b | yalnız veri |

## Yazı tipi
**Archivo** (OFL). Başlık ve büyük rakam: 800, %112 genişlik ("Archivo Kalin"). Metin 400–700. Gövde en az 17 px (telefonda), küçük not en az 14 px.
Dosyalar: `public/fonts/archivo-*.woff2` (site, 44 KB), `assets/fonts/Archivo*.ttf` (kart ve video).

## Logo
Kelime işareti: "parafom" + kalem halkası (son "o"). Simge: sarı kare, mavi halka, siyah ₺. Dosyalar `public/marka/`, üretici `scripts/marka/uret_logo.py`.
Koyu zeminde açık sürüm. Halka tek başına süs olarak kullanılmaz.

## Ses
Sade, kısa, doğrudan; "sen" dili. Önce cevap, sonra sebep, sonra kaynak. Korku, ünlem ve abartı yok. "Müjde", "şok", "son dakika" yok.
Her rakamın kaynağı ve tarihi var. Yatırım tavsiyesi ve siyaset yok.
Video sesi **Orus** (tek ses). Yatay videoda Kaan'ın kendi sesi.

## Üretim araçları (hepsi aynı kimlikte)
| İş | Araç |
|---|---|
| Kart, kapak, simge | `scripts/marka/kimlik.py` (ortak takım), `simgeler.py`, `kanal.py`, `scripts/og-images.py`, `scripts/social-cards.py` |
| Video | `scripts/anim/engines/isaret.py` (hikaye motorunun varsayılan görünümü) |
| Instagram kaydırmalı ve hikâye | `scripts/marka/slayt.py` (`--ay 2027-02`, `--story`) |
| E-posta | `backend/app/eposta.py` |
| Site bileşenleri | `src/styles/global.css`, `src/styles/kit.css`, `src/components/CevapKutusu.astro` |

## İmza ürünler
1. **Ödeme takvimi** (/odeme-takvimi/): kendi ödeme günün, "yattı mı?", telefona ekle.
2. **Ne kadar?** (/ne-kadar/): bütün tutarlar tek tabloda.
3. **Zam alarmı:** rakam açıklandığı gün tek e-posta.
4. **Getiri sayfaları** (/altin-dolar-borsa/ ve altları).

## Gelir ilkesi
Önce trafik (Kaan): reklam günde ~1.000 ziyarete yaklaşınca, ortaklık 100+ olunca. Yalnız SPK/BDDK lisanslı kurum, "reklam" etiketiyle.
Forex, lisanssız kripto, bahis yok. Cevap kutusunun üstüne hiçbir zaman reklam konmaz.
