# Yol haritası (fikir havuzu)

> **24 Aralık 2026:** Yürürlükteki plan `/root/parafomo-data/plan/strateji-2027.md` (Kaan'ın 2027 isteği). 31 Mart 2027'ye kadar düzen donduruldu: buradaki
> maddeler kendiliğinden uygulanmaz. Yeni fikir "Durakta bakılacaklar"a yazılır; 31 Mart, 30 Haziran ve 30 Eylül'de veriyle seçilir.

## Durakta bakılacaklar (31 Mart 2027)
- [ ] Hak kontrolü: "Hakkım var mı?" üç soruluk ön kontrol (evde bakım, engelli, SED, doğum)
- [ ] Gömülebilir ödeme takvimi kutusu (kurumlar için; /embed/altin kalıbı, veri /veri/ozet.json)
- [ ] Unutulan para rehberi ve hazır dilekçe (Şubat'ta banka listeleri çıkınca; kampanya sayfası bu istisna ile Şubat'ta açılabilir)
- [ ] Kapaklarda hazır fotoğraf yerine rakamlı özgün görsel (Discover koşulu)
- [ ] Astro 7 geçişi (güvenlik; ayrı oturumda)

---

## Arşiv: önceki yol haritası (28 Ekim 2026)

**Ne işe yarar:** `week.md` kuyruğunda bugün yapılabilir görev kalmadığında günlük koşu buradan en üstteki uygun
`[ ]` maddeyi alır, week.md'ye `T<n>` olarak ekler ve uçtan uca yapar — **boş koşu yok** (10-26→10-28 koşuları 3-10 dk
sürdü, kuyruk boştu). Haftalık koşu her hafta bu listeyi gözden geçirir: biteni `[x]`, anlamsızlaşanı `[-]` yapar,
sıralar, yeni fikir ekler (açık madde ≤ 25). Biçim: `- [ ] R<n> (kanal) — **başlık** · neden · ne · Kabul: …`.
`(Kaan kararı)` etiketli madde Kaan onaylamadan yapılmaz — onay/ret `user-tasks.md` ya da panelden gelir.

## ⚠️ YENİ VİDEO YÖNÜ (Kaan kararı 2026-10-30) — video işleri önce `agent/plan/video-yon.md`
Görsel dil kodla-animasyona geçti (izometrik veri animasyonu + el çizimi "Ekonomi Makinesi" serisi). R10/R13 bu dosyadaki
V3/V-hacim kararıyla güncellendi; R14 (uzun video) → V5 olarak devam. Eski IG görsel kart cron'ları kapalı.

## Teşhis güncellemesi (haftalık koşu 2026-10-29)
- W43 gerçek erişim 81 (9 haftanın en iyisi). GSC gösterimi 2x (4.196) ama tık 40'ta kaldı: artış p80+ sıralardan.
  Tıklar sosyal ödeme sayfalarından geliyor (doğum yardımı/evde bakım/engelli p8-22) → yeni küme B261029-1 (week T24-T31).
- YouTube +7 abone/7g (60), 1000 izlenme başına abone 0,8. En iyi iki video aranan konunun blog→Short'u (Fed önizleme
  1.159, geçici vergi 1.019) → R3 başlık turu öne alındı.
- Bu haftaya alınanlar: R1 → T22 (TÜİK 4 Kasım) · R2 → T27 · R3 → T26 · R4 → T29 · R10 → T32 · R13 → V4 · R20 → M1.

## Teşhis (2026-10-28 verisi — kararları buna dayandır)
- Gerçek ziyaretçi 7g **78** (hedef 7000, %1,1). Google tıklarının **~%95'i** Google'ın gizlediği nadir uzun-kuyruk
  sorgulardan (28g 131 tıkın yalnız 6'sı görünür sorgudan); gösterimlerin %69'u 50. sıranın altında. Büyüme = sayfa ×
  uzun-kuyruk yüzeyi + olay günleri; baş sorgular otorite kilidinde.
- Discover **0**, Google News ~0 gösterim. Geri dönen ziyaretçi 28g 15 / 419 (sadakat ~0).
- YouTube 28g 8.650 izlenme → **6 abone (%0,07)**. Kaynak: Shorts akışı %78, **YouTube araması %21**. İzleyicinin
  **%68'i 35-54 yaş** (zam sezonunun kitlesi); %11'i Almanya'dan. En iyi günler olay günleri (TCMB 22 Ekim 1.346 izl/gün).
- Instagram 465 gönderi → 21 takipçi. Facebook sayfası 0 takipçi, hiç kullanılmıyor — ama GA4'te facebook.com'dan 28g
  46 ziyaretçi zaten geliyor.
- Kasım-Ocak = yılın en büyük finans arama dalgası (3 Kasım YD/TÜFE, Aralık asgari ücret, 5 Ocak emekli/memur zammı).

## Yapıldı (RC 2026-10-28) — tekrar yapma, yalnız izle
- [x] R0a (YouTube/olay) — **Olay sonucu Short motoru** → `scripts/event-short.py`: TÜİK/TCMB/Fed/asgari ücret resmî
  rakamı gelince "açıklandı" videosu (zorunlu rakam başlıkta yoksa video çıkmaz); durum `logs/event-shorts.json`,
  sağlık §3 "Dağıtım" satırı. İlk canlı: Fed 28 Ekim (policy-decisions 19:25 UTC), TÜİK 3 Kasım.
- [x] R0b (web) — **Paylaş çubuğu + Discover/News hazırlığı** → WhatsApp/Telegram/FB/X/kopyala (UTM `utm_campaign=share`,
  GA4 `share` olayı; 147 araç/veri sayfası + her yazıda 2 çubuk), Article şemasında 1600×900 kapak fotoğrafı, olay
  yazılarında NewsArticle, `/news-sitemap.xml` (robots.txt + GSC'ye gönderildi 10-28) · commit 41f42d3.
- [x] R0c (Facebook) — **Facebook Reels + link paylaşımı** → `scripts/facebook-reel.py`, `scripts/facebook-post.py`
  (izin gelene kadar sessiz atlar; `logs/fb-status.json`). Kaan'ın Meta izni bekleniyor (user-tasks).
- [x] R0d (ajan) — **Kendi kendini besleyen kuyruk + kanal metrikleri** → bu dosya, brief §1b (YouTube arama payı,
  abone/1000 izlenme, IG/FB takipçi, Discover/News, gizli sorgu payı, geri dönen, paylaş trafiği), §4 kuyruk derinliği.
- [x] R0e (video) — **Render kilidi** → üç video hattı aynı geçici klasörü kullanıyordu; artık sırayla render.

## Açık — öncelik sırası (kaldıraç × başarı olasılığı)
- [ ] R1 (olay günü — her olayda) — **Olay günü doğrulama rutini** · olay sonrası İLK günlük koşuda: `logs/event-shorts.json`
  ilgili anahtar `done` mı + YouTube linki açılıyor mu; `failed` ise `logs/event-short.log`'dan kök nedeni bul, düzelt,
  olay hâlâ tazeyse (≤36 sa) `python3 scripts/event-short.py` ile yeniden üret. Takvim: Fed 28 Ekim → 29 Ekim koşusu ·
  TÜİK 3 Kasım → 4 Kasım · TÜİK 3 Aralık · Fed 9 Aralık · TCMB 10 Aralık · asgari ücret (Aralık sonu) · TÜİK 5 Ocak.
  Kabul: her olayın videosu yayında ya da nedeni raporda.
- [x] R2 (zam sezonu · → week T27, 10-29) → iki sayfada #tutar-tablosu canlı · 2026-10-30 — — **"Maaşım ne kadar olacak?" tutar tabloları** · Ocak'ta "X TL emekli maaşı ne kadar olacak"
  türü uzun-kuyruk patlar; tıkların ~%95'i zaten uzun-kuyruktan. /emekli-zammi-hesaplama'ya (yeni sayfa DEĞİL) tutar
  tablosu bölümü: en düşük aylık + 15/20/25/30/40 bin TL… için Ocak 2027 tahmini (5 Ocak'ta kesin) — rakamlar
  `src/data/zam2027.ts`/veriden; aynısı /asgari-ucret-hesaplama için net/brüt/işveren maliyeti tablosu (Aralık'ta
  açıklanınca otomatik). Şişirme yok, tek sayfa + çapa linkler. Kabul: canlı, veriden üretilir, FAQPage güncel.
- [x] R3 (YouTube · → week T26, 10-29) → 20 video yeniden başlıklandı, baz yt-retitle-2026-11.json; kıyas haftalık 11-12 · 2026-10-30 — — **Arama odaklı başlık turu** · izlenmenin %21'i YouTube aramasından. Son 60 günün en çok izlenen 20
  videosunun başlık/açıklamasını aranan kalıba çek (konu + yıl/ay ilk 40 karakterde; yanıltıcı değil). Token
  `youtube.force-ssl` içeriyor → `videos.update part=snippet` (categoryId + tags + description geri gönder). Önce
  `scripts/youtube-retitle.py --dry` yaz, öneri listesini rapora koy, sonra uygula. Kabul: 20 video güncel + baz
  (yt_search_share) kaydı; 14 gün sonra haftalık koşu kıyaslar.
- [ ] R4 (YouTube · → week T29, 10-29; olay listesi + sabit yorum 345fc9b'de yapıldı) — **Abone dönüşümü %0,07 → %0,3** · 28g 8.650 izlenme → 6 abone. Seri playlist'leri ("Zam Sezonu 2027",
  "Faiz Kararları", "Altın") `youtube-extras.py` ile otomatik; son karede tek net vaat ("Rakam açıklanınca ilk burada —
  abone ol"); olay Short'larına sabit yorumla sıradaki olay tarihi. Kabul: playlist'ler + CTA metni canlı; brief §1b
  `yt_subs_per_1k` 4 haftalık trend.
- [ ] R5 (web/Discover) — **Olay yazılarını Discover'a uygun kur** · Discover 0. Olay önizleme/sonuç yazılarında kapak =
  kurumun gerçek fotoğrafı (1600×900, Wikimedia), başlık "kimin cebine ne" (tık tuzağı değil), ilk paragrafta rakam,
  yayın günü sabah. Kabul: §1b `discover_impr_28d` > 0 ya da 3 hafta sonra ders.
- [ ] R6 (SEO) — **İndekslenmeyen ince yazıları birleştir** · seo-audit: 24 sayfa 14+ gündür "Tarandı - dizine
  eklenmemiş" (çoğu genel "nedir"). Haftada 3-4'ünü konusu aynı güçlü sayfaya 301'le (worker REDIRECTS) ya da özgün
  veri/tablo ekle. Kabul: liste 24 → < 10; 301'ler canlıda.
- [ ] R7 (SEO/CTR) — **İlk sayfadaki sorgular için başlık/description** · p1-10'da gösterim alıp 0 tık: "gümüş mü altın mı
  daha çok kazandırdı" p7,8 · "fed toplantı tarihleri 2026" p9,2 · "euro 1 yılda ne kadar kazandırır" p7,4 · "fed faiz
  kararı takvimi 2026" p7,6. (Baş-sorgu dürtmesi DEĞİL — onlar p60+.) Sorgunun kelimesini title/description'a koy.
  Kabul: 10 sayfa; 14 gün sonra bu sorguların CTR'ı.
- [ ] R8 (WhatsApp) — **Paylaşım döngüsünü büyüt** · R0b ölçümü (§1b "paylaş butonundan gelen") 2 hafta veri toplasın;
  tık geliyorsa hesaplayıcı sonuçlarını paylaşım metnine ekle ("Ocak zammım %X çıktı — sen de hesapla: link").
  Kabul: veriyle karar (≥10 ziyaret/hafta → genişlet; 0 → bırak).
- [ ] R9 (Facebook) — **İzin gelince ilk hafta** · `logs/fb-status.json` ok:true olunca 7 gün: GA4 facebook kaynağı + sayfa
  takipçisi (§1b). Reels erişim veriyorsa blog link paylaşımı + olay Short'ları FB'de sürer; vermiyorsa ders yaz.
- [ ] R10 (Instagram · → week T32, 10-29) — **Akışı Reels'e çevir** · ölçüm (RC 10-28, son 8 gün): günde 6-7 gönderi = 3-4 Reel (ort. 1
  beğeni+yorum) + 2 BIST kartı + 1 altın kartı (ikisi de 0 etkileşim); halka arz/SPK kartları koşullu, son günlerde çıkmadı.
  465 gönderi → 21 takipçi. Öneri: BIST açılış+kapanış kartı → Story'ye (akışa değil), altın kartı haftada 3; Reels
  açıklamasında ilk satır = arama kalıbı (IG araması). Cron'u sen yazamazsın → `deploy/crontab.txt` + Kaan'a tek satırlık
  görev; script tarafı (feed yerine story) senin. (insights izni gelirse önce ölç.)
- [ ] R11 (sadakat) — **"Rakam açıklanınca haber ver" alarmı** · geri dönen ziyaretçi ~0. Bülten formunu zam sezonu
  sayfalarında "Emekli zammı/asgari ücret açıklanınca e-posta" olarak sun; olay motoru (event-short) tetiklendiğinde
  abonelere kısa mail (newsletter altyapısı + Brevo var). Kabul: form + otomatik mail + abone sayısı §12'de.
- [ ] R12 (AI asistan) — **AI cevap motorları** · ChatGPT 28g 17 ziyaretçi (gerçek trafiğin ~%8'i, Bing indeksinden).
  `/llms.txt`'i `src/data/tools.ts`'ten otomatik üret (araç + tek cümle cevap + güncelleme tarihi); araç sayfalarında
  "Kısa cevap" kutusu (rakam + tarih + kaynak) eksik olanlara. Kabul: llms.txt build'de üretiliyor.
- [ ] R13 (video · olay günü kapısı → week V4, 10-29) — **Video hacmi: günde 3-4 → 2-3 güçlü** · aynı gün aynı küme yamyamlığı + "özgün olmayan içerik" riski;
  son 45 günün en zayıfı daily-short/manim (medyan 67). Manim hattını haftada 3'e indirmeyi `deploy/crontab.txt` ile öner
  (Kaan görevi). Olay günü sonuç Short'u varsa o gün viral slotu atlansın (viral-daily.sh kapısı).
- [ ] R14 (Kaan kararı) — **Zam sezonu uzun video (5-8 dk)** · YouTube aramasında uzun video + açıklamada tıklanabilir site
  linki (Shorts'ta link yok). Kaan "önce Shorts" demişti; 35-54 yaş kitlesi + Ocak dalgası için 1 deneme öner.
- [ ] R15 (Kaan kararı) — **Gömülebilir hesaplayıcı / altın fiyatı widget'ı** · siteler ekledikçe kaynak linki = doğal
  backlink (baş sorgulardaki otorite kilidinin tek kalıcı çözümü). Kaan 10-15'te "dış link planı şimdilik yok" dedi.
- [ ] R16 (Kaan kararı) — **Açık veri sayfası** · CSV/JSON (TÜFE/kira oranı/altın-dolar getirisi/halka arz getirileri
  tarihçesi) — gazeteci/blogcu atıfı. R15 ile aynı karar.
- [ ] R18 (Kaan kararı) — **TikTok'a aynı dikey videolar** · her gün zaten 2-4 dikey video üretiyoruz; TikTok Türkiye'de
  YouTube Shorts'tan büyük kısa video kitlesi. Content Posting API: Kaan TikTok hesabı + geliştirici uygulaması açar,
  denetim (audit) onayına kadar videolar yalnız "özel" yüklenir. Onay gelirse ajan `scripts/tiktok-upload.py` yazar
  (facebook-reel.py kalıbı: izin yoksa sessiz atla). Ban riski: aynı videoyu birebir 3 platforma basmak serbest, spam değil.
- [ ] R20 (web/mobil · → week M1, 10-29) — **Mobil taşmaları düzelt** · tarayıcı testi (RC 10-28, 360 px): geniş tablolu bazı yazılar
  yatay taşıyor (ör. fed-faiz-karari-28-ekim-2026-beklentiler 495 px genişliğinde render oluyor); bülten formu 320 px'te
  7 px taşıyor. Ziyaretçinin %65'i mobil (GSC) ve Google mobil kullanılabilirliğe bakıyor. Tabloları `overflow-x:auto`
  sarmalayıcıya al (yazı şablonu/PostLayout düzeyinde, tek tek değil). Ayrıca WebApplication şeması URL'inde "hesaplama"
  geçen HER sayfaya basılıyor (araç merkezi /hesaplama-araclari/ ve ileride slug'ında 'hesaplama' geçen blog yazıları
  dahil) → yalnız gerçek hesaplayıcılara (tools.ts) daralt. Kabul: 360 px'te yatay kaydırma yok; şema yalnız araçlarda.
- [ ] R19 (bakım — TARİHLİ, 2027-01-21'den önce) — **Meta Graph API v21 → güncel sürüm** · v21.0 desteği 21 Ocak 2027'de
  bitiyor (sonra Meta çağrıları en eski açık sürüme yönlendirir — davranış değişebilir). `grep -rn "v21.0" scripts/` →
  instagram-*.py, post-*-instagram.py, facebook-*.py, metrics_instagram.py tek seferde güncel sürüme; birer --dry ile dene.
  Kabul: tüm Meta betikleri yeni sürümde, IG yayını + FB dry-run sorunsuz. (Facebook ayrıca: Meta bazı sayfalarda ayda 2
  organik link gönderisi sınırı test ediyor — FB link gönderileri reddedilirse linki yoruma taşı.)
- [ ] R21 (web — sosyal haklar kümesi 2. dalga) — **B261029-1 tutarsa kümeyi genişlet** · 11-12'de ilk 3 yeni sayfa
  (KYK, bedelli, borçlanma) gösterim alıyorsa sıradakiler: er maaşı (15,5 → /bedelli-askerlik-ucreti bölümü), 65 yaş aylığı
  (12,8 → /engelli-maasi bölümü zaten var; tools.ts `k`), yaşlılık/malullük aylığı, kreş/çocuk desteği, "emekli ikramiyesi"
  (memur) — her biri önce `agent/state/measure_topics.py` ile ölç (hacim ≥ 5). Kabul: ölçüm tablosu + en az 2 yeni sayfa.
- [ ] R22 (web/veri) — **Temettü takvimi veri sayfası** · "temettü hisseleri" 10,2 + "temettü veren hisseler" 7,3 (ölçüldü
  10-28 fırsat motoru). KAP'tan resmî temettü dağıtım tarihleri + hisse başı brüt/net tutar; tablo otomatik güncellenir
  (halka-arz-update kalıbı). Veri kaynağı KAP'tan güvenilir çekilemiyorsa AÇMA. Zirve Nisan-Mayıs (genel kurul sezonu) →
  Mart'ta hazır olmalı. Kabul: data/temettu-2027.json + /temettu-takvimi canlı.
- [ ] R17 (Kaan, 2 dk) — **Yandex Webmaster** · Türkiye'de ~%5 arama payı; IndexNow zaten Yandex'e de gidiyor, site
  doğrulaması Kaan'ın hesabıyla. Düşük öncelik.
- [ ] R23 (web/otorite · Kaan kararı: "iş olarak aç, daha sonra yapalım" 2026-11-09) — **Gömülebilir araç tanıtımı** · /sitene-ekle/ (altın tablosu + kira hesaplayıcısı) yayında ama kimse bilmiyor; backlink kodun altındaki düz linkten gelir · ne: küçük finans blogları, emlak siteleri, kuyumcu siteleri → 20-30 aday listesi + kişiye özel kısa e-posta taslakları · **Kaan onayı olmadan e-posta GÖNDERİLMEZ** (dış iletişim) · Kabul: aday listesi + taslaklar Kaan'a sunuldu.
- [ ] R24 (web/SEO · Kaan 2026-11-09 "repolarla sürekli geliştir") — **Güvenli repo hattı: SEO kapıları** · sıra: (1) lychee (Apache-2.0) dist/ kırık iç link + haftalık dış link; (2) lighthouse-ci (Apache-2.0) ~10 sayfada LCP/CLS/SEO bütçesi, upload=filesystem (genel sunucuya yükleme YOK), numberOfRuns=3; (3) Suganthans-GSC-MCP (Apache-2.0, servis hesabıyla) quick_wins p4-15 / yamyamlaşma / içerik çürümesi → mantığı scripts/learn/'e al, submit_url (Indexing API) KULLANMA; (4) adobe/structured-data-validator (Apache-2.0) build'de JSON-LD doğrulama, şema sözlüğü yerel kopya; (5) sentence-transformers + multilingual MiniLM (CPU) iç link önerisi + konu tekrarı kontrolü. Her biri: ayrı klasör/venv, sürüm sabitle, kodu oku, veriyi dışarı göndermiyor mu kontrol et · Kabul: her araç seo-audit.py raporuna bağlı ve bir kez çalışmış.
- [ ] R25 (web/GEO) — **GEO puanı aylık** · /root/video-lab/seo/venv-geo (geo-optimizer-skill 4.19.10, MIT) ile ana sayfa + 3 araç + 1 yazı denetle; 2026-11-09 başlangıç: ana 74, altın 76, kira 76→80, blog 83. ai.txt / ai/summary.json önerileri satıcı icadı — YAPMA; Google kaynaklı (G-*) maddeler öncelikli.
- [~] R26 İPTAL (2026-11-10: sayfada 2027 tahmin modu ZATEN var — başlık 'Evde Bakım Maaşı 2027 Ne Kadar Olacak? Tahmini …'; öneri doğrulanmadan yazılmıştı) — **Evde bakım maaşı 2027 bölümü** · GSC: "evde bakım maaşı ne kadar olacak 2027"
  p10,6 (30 gös/28g), ocak öncesi artacak. /evde-bakim-maasi/'ye "2027'de ne kadar olacak" bölümü: Ocak memur maaş katsayısı
  açıklanınca kesin, öncesinde formül + "örnek/tahmin" etiketli senaryo. Rakam resmî kaynaktan; tahmin açıkça etiketli.
- [x] 2026-11-10 — Altın/gümüş getiri sayfalarına **yıl yıl getiri tablosu** (#yillik-getiri; günlük seri, d7b6007). Ölçüm: 2 hafta
  sonra GSC "gümüş yıllık getirisi" (/gumus-getiri/ p43,5) ve /altin-getiri/ tık (28g 16).
- [x] R27 (2026-11-10 YAPILDI d0e3b27: data/stopaj-mevduat.json + bitiş kutuları + scripts/watch/resmi_gazete.py sabah raporunda; KALAN: karar çıkınca aynı gün güncelle, Ocak'ta GSC/bot ölçümü) (web/GEO · CEO 2026-11-10, bot verisi) — **Stopaj 2027 hazırlığı** · Cloudflare 30g: ChatGPT-User en çok
  /blog/stopaj-nedir-2026-stopaj-oranlari/ (249) + /mevduat-faizi-hesaplama/ (178) açıyor. İndirimli TL mevduat stopajı
  (11444 s. CB Kararı) 31.12.2026'da bitiyor → Aralık sonu "2027 stopaj oranı" zirvesi. Yap: yazı + hesaplayıcıya "bitiş tarihi /
  yeni karar" kutusu; Resmî Gazete takibi + karar günü otomatik güncelleme (açıklama günü motoru). Rakam yalnız Resmî Gazete'den.
- [x] R28 ilk parti 2026-11-10: GSC gösterimine göre ilk 11 sayfa ≤70 karakter (evde bakım, dolar/euro/bitcoin getiri, engelli, ihtiyaç kredisi, faiz, 2027 rehber, ABD işsizlik, döviz, BOJ). İkinci parti aynı gün: kalan 36 da ≤70 (emekli zammı başlığındaki yanıltıcı 'Kesinleşen %x' → '4 Ayda %x Birikti'). 70+ başlık: 0. Ölçüm 2 hafta sonra TO. — **Uzun başlıklar** · build denetimi 47 sayfa >70 karakter; GSC gösterimine göre ilk 10'u kısalt.
- [x] 2026-11-10 — 'Dolar mı euro mu' + 'eurobond fonu mu mevduat mı' (GSC p5-6) başlık + kısa cevap kutusu (2fb033a). Ölçüm: 2 hafta sonra sıra/TO.
- [ ] R29 (2026-11-11 CEO) — **2026 Yatırım Karnesi sayfası** (/2026-yatirim-karnesi/): altın, gümüş, dolar, euro, BIST, bitcoin, mevduat yıl başından bugüne tek sıralı tablo + reel getiri (TÜFE birikimli). Veri hazır: data/*-getiri.json `ytd` + data/tufe-aylik.json; mevduat EVDS'ten. 11 Kasım: dolar %16,9 > euro %11,4 > altın %9,6 > BIST %3,6 > bitcoin %0,5 > gümüş −%11,6; Ocak–Ekim TÜFE %27,5 → hepsi enflasyonun altında. Neden: GSC'de "2026 en çok kazandıran yatırım aracı/fon/hisse" sorguları (sıra 2, gösterim düşük ama açık niyet) + içerik takvimi 21 Aralık "2026 karnesi" haftası + Aralık sonu zirve. Efor ~2 sa (fiyat cron'u günceller). Kaan onayı bekliyor.
- [ ] R30 (2026-11-12 CEO) — **Google'ın dizine almadığı 13 genel yazı**: GSC URL denetimi "Tarandı - şu anda dizine eklenmiş değil" (data/learning/seo-index.json · seo-audit not_indexed): ab-enflasyonu-cpi, aciga-satis, acil-durum-fonu, bitcoin-nedir, borsaya-nasil-baslanir, dca, ethereum, faiz-nedir, fomc-tutanaklari, hisse-senedi-nasil-secilir, pce, risk-getiri (99–146 gündür yayında) + findeks (20 gün; bekle). Her biri için karar: güçlü bir sayfamıza birleştir (301 — bilesik-faiz, endeks-fonu, temettu vb. 6 yazıda yapıldı, örnek) ya da sitenin verisiyle (hesaplayıcı/tablo) özgünleştir. Neden: genel "nedir" yazıları büyük sitelerle yarışamıyor, Google dizine almıyor; ölçü = dizindeki sayfa oranı. Efor ~3 sa. Kaan onayı bekliyor. (2026-11-14: 13 yazı hâlâ dizinde değil; build sonrası denetim uyarıyı siliyordu, düzeltildi.) (2026-11-15: kriz-doneminde-butce-nasil-yonetilir de düştü, 118 gün → liste 14; kira-gelir-vergisi-2026 dizine girdi.) (2026-11-16: halka-arz-nedir-ipo (110 g) ve stop-loss-nedir-zarar-kesme (100 g) de düştü → liste 16.)
- [x] R31 (2026-11-14 CEO, YAPILDI efe6993) — **Kredi kartı taksit faizi bölümü** (/kredi-karti-faiz-hesaplama/#taksit): mağazada taksit (ekstre tam ödenirse faiz yok) / sonradan taksitlendirme (akdi + %30 KKDF-BSMV, eşit taksit) ayrımı + mini hesaplayıcı + TCMB azami faizinden otomatik örnek tablo + SSS. Neden: sayfada "taksit" hiç geçmiyordu, "kredi kartı (12) taksit faiz hesaplama" p73–81; ChatGPT-User 7 günde 26 okuma; 27 Kasım Kara Cuma. Ölçüm ~28 Kasım: GSC taksit sorguları sırası + bot raporunda okuma.
- [x] 2026-11-14 — /blog/temettu-takvimi-nasil-okunur/: "temettüsüz işlem tarihi nedir" (p14,9, 26 gös) için tanım H2 + SSS; örnek tablodaki "hak tarihi = ayrım tarihi" çelişkisi düzeltildi (KAP "hak kullanım tarihi" = temettüsüz ilk gün, BIST açılışta brüt temettüyü düşer). Ölçüm 2 hafta sonra sıra.
- [x] 2026-11-15 — /blog/eurobond-fonu-mu-mevduat-mi/ (p5,3, 52 gös, 0 tık): YANLIŞ iddia düzeltildi — "döviz mevduat faizi ABD Hazine faizinin 50–200 bp üstünde" → TCMB EVDS TP.USDTAS.MT06 (6 Kasım 2026) dolar tasarruf mevduatı ort. %1,28, 1 yıla kadar %1,85 (Fed %3,75–4,00: mevduat ABD faizinin altında). "%5 mevduat / %7 fon = 200 $" örneği → etiketli örnek (%1,3 → 130 $, varsayım %6 → 600 $). Açıklama TCMB rakamıyla (149 kr.). Ölçüm 24 Kasım (10 Kasım başlık değişikliğiyle birlikte). Elenen fikir: "dolar/döviz mevduat faizi" sayfası — Trends 0,5 / 0,0 ("mevduat faizi" = 100), talep yok.
- [x] 2026-11-16 — /blog/gumus-mi-altin-mi-10-yillik-getiri-karsilastirma/ (p8,0 "gümüş mü altın mı daha çok kazandırdı", 26 gös/28g): 8 Ekim rakamları eskimiş, CEVAP TERSİNE DÖNMÜŞTÜ — yazı "10 yılda gümüş kıl payı önde" diyordu; 13 Kasım verisiyle 10 ve 5 yılda altın önde (%4.864 / %4.425), gümüş 8 Ekim–13 Kasım −%15. Tablo, 10.000 TL tablosu, ons getirileri, oran, SSS, özet data/gumus-getiri.json + altin-getiri.json'dan güncellendi; kısa cevap "sıralama oynak" çerçevesine çevrildi. Ölçüm ~30 Kasım (sıra/TO).
- [ ] R32 (2026-11-16 CEO) — **Getiri karşılaştırma yazılarında tabloları veriden üret**: gümüş-altın, euro-dolar, altın hesabı yazılarında elle yazılmış getiri tabloları var (data/*-getiri.json haftalık güncelleniyor, yazılar güncellenmiyor). Kanıt: gümüş-altın yazısının 10 yıllık cevabı 5 haftada tersine döndü; euro-dolar yazısında 9 Ekim / 10 Kasım / tarihsiz üç ayrı rakam seti yan yana. Yap: frontmatter `getiri: [gumus, altin]` → PostLayout'ta veriden tablo + tarih (EventResult kalıbı); metindeki sayılar "tablodaki güncel veri"ye atıf. Neden: hafıza kuralı "yazıya elle sayı tablosu koyma"; yanlış cevap hem güven hem yapay zekâ alıntısı kaybı. Efor ~2 sa. Etki: 3 yazı + gelecek karşılaştırmalar kendiliğinden güncel.

## 2026-11-16 — Panel planları (dashboard.parafomo.com, Kaan onaylı)
- [ ] **R33 YouTube planı** (Kaan onayı 2026-11-16 23:32, panel): konu = rakipte tutan açı (o zaman/şimdi, kim ne kazanıyor, şaşırtan fiyat) × doğrulanmış veri; ilk saniye + başlık soru/şaşırtan rakam; stil değil AÇI yarışır (2 gün izlenmesi); 13:00 yuvası akşama; asgari ücret/emekli zammı açıklandığı gün video. Hedef 1.000 abone, ara hedef Aralık sonu video başına ort. 500 izlenme. (Shorts v3 bekletmesi bu onayla kalktı.)
- [ ] **R34 Instagram planı** (Kaan onayı 2026-11-16 23:32, panel): hesap durumu TEMİZ (Kaan ekranı 23:33: kısıtlama yok, tavsiye uygunluğu yeşil) → 0–2 erişim ceza değil, içerik; IG'ye özel kaydırmalı veri slaytları + yazıyla açılan Reels, günde 1+1; ölçü erişim/kaydetme/takipçi. Hedef 1.000 takipçi, ara hedef reel başına 500 erişim.
- [ ] Web planı panelde onay bekliyor (R30 + R32 + R29 + zam sezonu + haftada 2–3 "ne kadar?" sayfası).
- 2026-11-17 00:00 — Kaan panelden üç planın güncel hâlini (surum 2026-11-16b) ONAYLADI: YouTube/IG "Para hikâyeleri" formatı (Kaan'ın gönderdiği Miselyum tarzı; ilk örnek 19 Kasım'a kadar panelde), web tam yönetim (UX/UI + güvenlik + SEO; bağımlılık güncellemeleri DAHİL onaylı). İşler: S1 bağımlılık güncellemesi, S2 api/app güvenlik başlıkları, U1 başlık fontu, U2 ana sayfa, W1–W8.
- 2026-11-17 gece (RC): U1 başlık fontu KARARI = Inter 700 (Fraunces kaldırıldı); blog yazılarının telefonda yana taşması düzeltildi (.post-content width:100%; min-width:0); F10 `/2027-zam-hesaplama/` (gelir türü + net gelir + kira → Ocak 2027'de kiradan sonra kalan; oranlar zam2027.ts / asgari-ucret.json / kira-artis-2026.json'dan). Hepsi YAYIN ONAYI BEKLİYOR (deploy adımı otomatik güvenlik kontrolünce durduruldu; Kaan "yayına al" derse tek partide). Otomatik Para hikâyeleri hattı (`scripts/anim/hikaye_uret.py`, 10 aile) + yayın şeritleri (19:00 hikâye, 21:00 diğerleri) çalışma ağacında AKTİF.
- [ ] **R35 Haftalık site kontrolü** (web planı "her hafta"): `npm run build && /root/.venvs/parafomo/bin/python scripts/tasma-tara.py` (375 px yatay taşma, 0 = temiz; yeni sayfa/yazı şablonu değişince şart) + `npm audit --omit=dev` + Lighthouse (≥3 koşu, artefakt kuralı). Sonuç panelde Web sekmesine. Efor ~15 dk/hafta.
- [ ] **Fikir (2026-12-26, dondurma süresince uygulanmaz):** "Tüketici hakem heyeti sınırı 2027" sayfası. RG 25.12.2026 sayı 33471: 6502 s.K. md. 68 parasal sınırlar ve md. 77 idari para cezaları 2027 tebliğleri çıktı; sitede karşılığı yok ("Giden para" sözüne uyar). Nisan'daki yeni sayfa penceresinde talep haritasıyla tartılacak.
- [ ] **Fikir (2026-12-27, dondurma süresince uygulanmaz):** /odeme-takvimi/ "Sıradaki ödeme" kutusu devam eden aralıklı ödemeyi (ör. Bağ-Kur 25–28 Aralık, 27 Ara'da hâlâ son hane 2/0 bekliyor) atlayıp bir sonrakine (memur emeklisi 1–5 Ocak) geçiyor; `o.bas >= bugun` yerine "bit >= bugun ve henüz bitmemiş" seçimi düşünülebilir (OdemeTakvimi.astro satır 23 + istemci `sirala`). Rakam yanlışı değil, davranış tercihi.
- [ ] **Fikir (2026-12-27):** RG 26.12.2026 sayı 33472: 2027 bilirkişilik asgari ücret tarifesi, HMK gider avansı ve tanık ücreti tarifeleri çıktı; sitede karşılığı yok. Nisan penceresinde talep haritasıyla tartılacak.
