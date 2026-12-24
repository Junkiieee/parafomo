#!/usr/bin/env python3
"""Parafomo — "Yattı mı?" bekçisi (Marka 2027).

Aile ve Sosyal Hizmetler Bakanlığı her ödemeyi tarihli bir haberle duyuruyor ("Evde Bakım Yardımı … hesaplara yatırıldı").
Bu betik duyuru listesini okur, ödemeyi tanır ve data/odeme-durum.json'a ay ay yazar. Site (/odeme-takvimi/, ana sayfa,
ilgili tutar sayfaları) "Yattı · 15 Aralık" bilgisini ve geçmiş yatış günlerini buradan gösterir.

  python3 scripts/watch/odeme_durum.py            ilk 3 liste sayfası (günlük kullanım; değişiklik yoksa dosyaya dokunmaz)
  python3 scripts/watch/odeme_durum.py --arsiv    2025 başına kadar bütün arşiv (ilk kurulum)
  python3 scripts/watch/odeme_durum.py --kuru     yazmadan göster

Kural: tarih = Bakanlık haberinin tarihi. Aynı ay için ilk duyuru esas alınır (sonraki tekrar haberleri tarihi değiştirmez).
Çıkış: 0 değişiklik yok · 10 yeni ödeme kaydedildi (çağıran betik commit/deploy eder) · 1 kaynak okunamadı.
Çağıran: scripts/prices-refresh.sh (gün içi, 2 saatte bir) ve sabah rutini.
"""
import html, json, os, re, sys, time, urllib.request

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CIKTI = os.path.join(KOK, "data", "odeme-durum.json")
LISTE = "https://aile.gov.tr/haberler/"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"}
AYLAR = ["ocak", "şubat", "mart", "nisan", "mayıs", "haziran", "temmuz", "ağustos", "eylül", "ekim", "kasım", "aralık"]

# ödeme → (başlıkta geçmesi gerekenler [hepsi], geçmemesi gerekenler, duyurunun gelebileceği ay günleri)
YATTI = r"hesaplar[ıi]?n?a?|yat[ıi]r|yatt|ödeme yap[ıi]ld[ıi]|aktar[ıi]l"
ODEMELER = {
    "engelli": ([r"engelli ayl[ıi]k", YATTI], [r"dijital", r"art[ıi]ş[ıi] aç[ıi]kla"], (1, 12)),
    "evde-bakim": ([r"evde bak[ıi]m yard[ıi]m", YATTI], [r"son üç y[ıi]l", r"kapsam[ıi]nda son"], (10, 20)),
    "sed": ([r"\bsed\b|sosyal ve ekonomik destek|sosyal ekonomik destek", YATTI], [], (10, 22)),
    "dogum": ([r"doğum yard[ıi]m", YATTI], [r"may[ıi]sta", r"ilişkin aç[ıi]klama"], (20, 31)),
    "koruyucu-aile": ([r"koruyucu ailelere yönelik ödeme", YATTI], [], (10, 22)),
    "genclik-fonu": ([r"aile ve gençlik fonu", r"ödeme yap[ıi]ld[ıi]"], [], (15, 31)),
}


def kucuk(s):
    return s.replace("I", "ı").replace("İ", "i").lower()


def getir(url):
    for d in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode("utf-8", "ignore")
        except Exception:
            time.sleep(2 + 3 * d)
    return ""


def haberler(sayfa):
    s = getir(LISTE + (f"?page={sayfa}" if sayfa > 1 else ""))
    out = []
    for m in re.finditer(r'<a href="(/haberler/[^"]+)" title="[^"]*">.*?<div class="card-date">\s*([\d.]+)\s*</div>\s*'
                         r'<h6 class="card-title">(.*?)</h6>', s, re.S):
        baslik = re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", "", m[3]))).strip()
        g, a, y = m[2].split(".")
        out.append((f"{y}-{a}-{g}", baslik, "https://aile.gov.tr" + m[1]))
    return out


def tani(tarih, baslik):
    b, gun = kucuk(baslik), int(tarih[8:10])
    for ad, (sart, yasak, (g1, g2)) in ODEMELER.items():
        if g1 <= gun <= g2 and all(re.search(x, b) for x in sart) and not any(re.search(x, b) for x in yasak):
            return ad
    return None


def donem(tarih, baslik):
    """Hangi ayın ödemesi: başlıkta "Aralık ayı" geçiyorsa o ay, yoksa haberin ayı."""
    y, m = int(tarih[:4]), int(tarih[5:7])
    b = kucuk(baslik)
    for i, ad in enumerate(AYLAR, 1):
        if re.search(rf"\b{ad} ay[ıi]", b):
            if i > m + 1:      # Ocak'ta çıkan "Aralık ayı" haberi önceki yılındır
                y -= 1
            return f"{y}-{i:02d}"
    return f"{y}-{m:02d}"


def main():
    arsiv, kuru = "--arsiv" in sys.argv, "--kuru" in sys.argv
    veri = json.load(open(CIKTI, encoding="utf-8")) if os.path.exists(CIKTI) else {
        "_aciklama": "Ödemelerin gerçekten hesaba yattığı günler. Kaynak: Aile ve Sosyal Hizmetler Bakanlığı haberleri "
                     "(aile.gov.tr/haberler). Yazan: scripts/watch/odeme_durum.py. Elle düzeltme serbest; betik var olan ayı ezmez.",
        "odemeler": {}}
    yeni, okunan = [], 0
    for sayfa in range(1, 75 if arsiv else 4):
        liste = haberler(sayfa)
        okunan += len(liste)
        if not liste:
            break
        for tarih, baslik, url in liste:
            ad = tani(tarih, baslik)
            if not ad or tarih < "2025-01-01":
                continue
            ay = donem(tarih, baslik)
            kayit = veri["odemeler"].setdefault(ad, {})
            eski = kayit.get(ay)
            if eski is None or (arsiv and tarih < eski["tarih"]):
                kayit[ay] = {"tarih": tarih, "url": url}
                yeni.append((ad, ay, tarih, baslik))
        if arsiv and liste[-1][0] < "2025-01-01":
            break
        time.sleep(0.4)
    if not okunan:
        print("[odeme] UYARI: duyuru listesi okunamadı — dosyaya dokunulmadı")
        return 1
    for x in yeni:
        print("[odeme] YENİ", *x[:3], "·", x[3][:90])
    if not yeni:
        print("[odeme] yeni ödeme duyurusu yok")
        return 0
    if kuru:
        return 0
    for ad in veri["odemeler"]:
        veri["odemeler"][ad] = dict(sorted(veri["odemeler"][ad].items(), reverse=True))
    veri["guncellenme"] = time.strftime("%Y-%m-%dT%H:%M:%S+03:00", time.gmtime(time.time() + 10800))
    with open(CIKTI + ".tmp", "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=1)
        f.write("\n")
    os.replace(CIKTI + ".tmp", CIKTI)
    return 10


if __name__ == "__main__":
    sys.exit(main())
