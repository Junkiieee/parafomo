#!/usr/bin/env python3
"""Instagram kaydırmalı gönderi (1080x1350) — Marka 2027. Video motorunun sahnelerini (cevap, takvim, tablo, adımlar…) slayta çevirir.

  /root/.venvs/parafomo/bin/python scripts/marka/slayt.py <spec.json>            (hikaye senaryosu .anim.json ya da {"slug","scenes","caption"})
  /root/.venvs/parafomo/bin/python scripts/marka/slayt.py --ay 2027-01           (o ayın ödeme takvimi; veri: dist/veri/ozet.json)
  --story eklenirse: aynı sahneler 1080x1920 (Instagram hikâyesi, WhatsApp durumu) → …/story-1.jpg …
  → public/social/carousel/<slug>/1.jpg … + slaytlar.json (yayın: scripts/instagram-carousel.py <slug>, önce commit + deploy)

Kural: ilk slayt soruyu ve cevabı birlikte gösterir; son slayt sitedeki sayfaya götürür; 4–8 slayt; bir slaytta bir fikir.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(KOK, "scripts", "anim"))
from engines import hikaye  # noqa: E402

CHROME = "/root/.cache/ms-playwright/chromium_headless_shell-1148/chrome-linux/headless_shell"
W, H, KAY = 1080, 1350, 112   # KAY: yaprağın üstündeki video boşluğu kadar yukarı kaydırılır
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
EK_CSS = f"""html, body {{ height: {H}px !important; }} body {{ position: relative; }} #root {{ height: {H + KAY}px !important; transform: translateY(-{KAY}px); }}
.isaret #marka {{ bottom: auto !important; top: 1372px; right: 44px; height: 52px; width: 266px; }}
.isaret .kaynak {{ top: 1330px !important; left: 48px !important; right: 330px !important; text-align: left !important; font-size: 30px !important; line-height: 1.3; }}
.capg, .kopan, #kanca {{ display: none !important; }}"""


def ciz(spec, hedef, story=False):
    sahneler = spec.get("scenes") or spec["data"]["scenes"]
    sahneler = [dict(s, line=f"s{i}") for i, s in enumerate(sahneler)]
    lines = [{"id": f"s{i}", "t0": i * 3 + 0.05, "t1": i * 3 + 2.6, "cap": "a b c d"} for i in range(len(sahneler))]
    is_ = {"slug": spec["slug"], "title": spec.get("title", ""), "data": {"scenes": sahneler}}
    hikaye_uret_yerlesim(is_)
    wd = tempfile.mkdtemp(prefix="slayt-")
    try:
        proj = hikaye.project(is_, lines, len(sahneler) * 3.0, wd)
        kaynak = open(os.path.join(proj, "index.html"), encoding="utf-8").read()
        os.makedirs(hedef, exist_ok=True)
        from PIL import Image
        for i, s in enumerate(sahneler):
            bas = 0.0 if i == 0 else i * 3 - 0.07
            t = 1.12 if i == 0 else bas + 1.62   # halka tamam, kalem hâlâ kâğıdın üstünde
            if not (s.get("cevap") or len((s.get("takvim") or {}).get("gun") or []) == 1):
                t = bas + 2.85
            boy, stil, on = (1920, "", "story-") if story else (H, EK_CSS, "")
            if story:   # hikâye: video düzeni olduğu gibi; altyazı yok, kaynak satırı altyazının yerine çıkar
                stil = ".capg, .kopan, #kanca { display: none !important; } .isaret .kaynak { top: 1346px !important; font-size: 40px !important; line-height: 1.25; }"
            js = (f"<style>{stil}</style><script>addEventListener('load', () => {{ window.__timelines.main.seek({t:.2f}, false); "
                  f"document.querySelectorAll('.sahne').forEach((e) => {{ if (e.id !== 'sc{i}') e.style.display = 'none'; }}); }});</script></body>")
            hp, png = os.path.join(proj, f"s{i}.html"), os.path.join(proj, f"s{i}.png")
            open(hp, "w", encoding="utf-8").write(kaynak.replace("</body>", js))
            subprocess.run(["nice", "-n", "19", CHROME, "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                            f"--window-size={W},{boy}", "--virtual-time-budget=2500", f"--screenshot={png}", "file://" + hp], capture_output=True, timeout=120)
            Image.open(png).convert("RGB").save(os.path.join(hedef, f"{on}{i + 1}.jpg"), quality=92, optimize=True)
        for ad in os.listdir(hedef):   # önceki sürümden kalan fazla slaytlar
            if ad.endswith(".jpg") and ad[:-4].isdigit() and int(ad[:-4]) > len(sahneler):
                os.remove(os.path.join(hedef, ad))
    finally:
        shutil.rmtree(wd, ignore_errors=True)
    if story:
        print(f"[slayt] {len(sahneler)} hikâye karesi → {hedef}")
        return
    json.dump({"slug": spec["slug"], "title": spec.get("title", ""), "caption": spec["caption"], "slaytlar": sahneler},
              open(os.path.join(hedef, "slaytlar.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"[slayt] {len(sahneler)} slayt → {hedef}")


def hikaye_uret_yerlesim(spec):
    try:
        import hikaye_uret
        hikaye_uret.yerlesim_duzelt(spec)
    except Exception as ex:   # yerleşim düzeltmesi olmadan da çizilir
        print("[slayt] yerleşim düzeltmesi atlandı:", ex)


def ay_slaytlari(ay):
    """O ayın ödeme takvimi: kapak (takvimde bütün ödeme günleri) + grup tabloları + zam notu + kapanış."""
    o = json.load(open(os.path.join(KOK, "dist", "veri", "ozet.json"), encoding="utf-8"))
    y, m = int(ay[:4]), int(ay[5:])
    ad = f"{AYLAR[m - 1]} {y}"
    ol = [x for x in o["olaylar"] if x["bas"].startswith(ay) and x["tur"] == "odeme"]
    gun = lambda x: str(int(x["bas"][8:])) if x["bas"] == x["bit"] else f"{int(x['bas'][8:])}–{int(x['bit'][8:])}"   # noqa: E731
    ek = {"Ocak": "ta", "Şubat": "ta", "Mart": "ta", "Nisan": "da", "Mayıs": "ta", "Haziran": "da", "Temmuz": "da", "Ağustos": "ta", "Eylül": "de", "Ekim": "de", "Kasım": "da", "Aralık": "ta"}[AYLAR[m - 1]]
    tek = sorted({int(x["bas"][8:]) for x in ol if x["bas"] == x["bit"]})
    S = [{"takvim": {"ay": ay, "baslik": [f"{AYLAR[m - 1]}'{ek} kim", "hangi gün alıyor?"], "hazir": tek, "gun": []}, "kaynak": "Kaydır, kendi gününü bul"}]
    def tablo(baslik, idler, not_=""):
        r = [[x["kisa"], gun(x) + " " + AYLAR[m - 1]] for i in idler for x in ol if x["id"].startswith(i + "-2")]
        if r:
            S.append({"tablo": {"baslik": baslik, "sutunlar": ["Ödeme", "Gün"], "satirlar": r, "hemen": True, **({"not": not_} if not_ else {})}, "kaynak": "Kaynak: SGK, Aile Bakanlığı, GSB"})
    tablo("Emekliler", ["memur-emeklisi", "ssk", "bagkur"], "SSK ve Bağ-Kur'da gün, tahsis numarasının son hanesine göre.")
    tablo("Engelli, bakım, aile", ["engelli", "evde-bakim", "sed", "koruyucu-aile", "dogum"], "Kesin günü Bakanlık her ay duyurur.")
    tablo("Memur, öğrenci, işsiz", ["memur", "kyk", "issizlik"], "KYK'da gün, T.C. kimlik numarasının son hanesine göre.")
    if ay == "2027-01":
        S.append({"takvim": {"ay": "2027-02", "baslik": ["Evde bakım zammı", "15 Şubat'ta"], "gun": [15]}, "kaynak": "Son dört zamda da bir ay sonra yattı (Bakanlık duyuruları)"})
    S.append({"cevap": {"ust": "Son hanene göre kendi gününü bul, telefon takvimine ekle", "metin": "parafomo.com", "alt": "Ödeme takvimi"}, "oyuncular": [{"k": "emekli", "ifade": "mutlu", "olcek": 0.58}], "kaynak": "Kaydet, ay boyunca lazım olur"})
    cap = (f"{ad} ödeme takvimi: emekli aylığı, engelli ve 65 yaş aylığı, evde bakım, SED, memur maaşı, KYK ve işsizlik maaşı hangi gün yatıyor?\n\n"
           "Son hanene göre kendi gününü bulmak ve telefon takvimine eklemek için: parafomo.com/odeme-takvimi\n\n"
           "Kaynak: SGK, Aile ve Sosyal Hizmetler Bakanlığı, GSB ödeme günleri. Yatış günlerinde değişiklik olursa sitede güncellenir.\n\n"
           f"#emeklimaaşı #evdebakım #engellimaaşı #kyk #{AYLAR[m - 1].lower()}{y}")
    return {"slug": f"odeme-takvimi-{ay}", "title": f"{ad} ödeme takvimi", "scenes": S, "caption": cap}


def main():
    if "--ay" in sys.argv:
        spec = ay_slaytlari(sys.argv[sys.argv.index("--ay") + 1])
    else:
        spec = json.load(open(sys.argv[1], encoding="utf-8"))
        spec.setdefault("caption", spec.get("description", ""))
    ciz(spec, os.path.join(KOK, "public", "social", "carousel", spec["slug"]), story="--story" in sys.argv)


if __name__ == "__main__":
    main()
