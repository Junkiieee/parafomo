#!/usr/bin/env python3
"""Kanal görselleri (Marka 2027) → /root/parafomo-data/marka/ : profil simgesi, YouTube kapağı, Facebook kapağı.

  python3 scripts/marka/kanal.py             görselleri üretir
  /root/.venvs/parafomo/bin/python scripts/marka/kanal.py --youtube   YouTube kapağını ve kanal açıklamasını günceller (eskisi yedeklenir)

Profil resmi API'den değişmez (YouTube, Instagram): Kaan telefondan yükler (avatar-1024.png).
"""
import calendar
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kimlik as k  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

CIKTI = "/root/parafomo-data/marka"
ACIKLAMA = """Paranı kaçırma. Maaş, zam ve yardımlar: ne kadar, hangi gün, kimlere?

Her akşam 19.00'da tek soru, tek cevap: emekli maaşı, evde bakım, engelli aylığı, memur maaşı, asgari ücret, kira artışı, KYK. Pazar günleri: bu hafta kimlere para yatıyor?

Rakamlar Resmî Gazete, TÜİK, SGK ve bakanlık duyurularından; açıklanmamış rakamı "tahmin" diye söyleriz. Seslendirme yapay zekâ ile yapılır.

Kendi gününü ve tutarını bul: https://parafomo.com
Yatırım tavsiyesi değildir. Resmî kurum kanalı değildir."""


def yaprak(boy, ay=(2027, 1), gunler=(15,)):
    """Küçük takvim yaprağı (beyaz, üst bant siyah, günler halkalı)."""
    W, H = boy, int(boy * 1.02)
    im = Image.new("RGB", (W, H), k.KAGIT)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, int(H * .035)], fill=k.MUREKKEP)
    s = W / 1000
    d.text((62 * s, 74 * s), f"{['Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran', 'Temmuz', 'Ağustos', 'Eylül', 'Ekim', 'Kasım', 'Aralık'][ay[1] - 1]} {ay[0]}", font=k.yazi("kalin", 96 * s), fill=k.MUREKKEP)
    en = (W - 124 * s) / 7
    for i, g in enumerate(("Pt", "Sa", "Ça", "Pe", "Cu", "Ct", "Pz")):
        d.text((62 * s + (i + .5) * en, 236 * s), g, font=k.yazi("yari", 36 * s), fill=k.GRI, anchor="mm")
    d.rectangle([62 * s, 268 * s, W - 62 * s, 274 * s], fill=k.MUREKKEP)
    bas, son = calendar.monthrange(*ay)
    for g in range(1, son + 1):
        n = bas + g - 1
        x, y = 62 * s + (n % 7 + .5) * en, 350 * s + (n // 7) * 116 * s
        d.text((x, y), str(g), font=k.yazi("kalin", 56 * s), fill=k.KIRMIZI if n % 7 == 6 else k.MUREKKEP, anchor="mm")
        if g in gunler:
            k.halka_ciz(im, (x - 38 * s, y - 26 * s, x + 38 * s, y + 26 * s), kalinlik=max(3, 12 * s), pay=(.42, .62))
    return im


def egik(im, aci, zemin):
    """Yaprağı hafif eğip zemin rengine oturtur (kenar yumuşatmalı)."""
    r = im.convert("RGBA").resize((im.width * 2, im.height * 2), Image.LANCZOS).rotate(aci, expand=True, resample=Image.BICUBIC)
    return r.resize((r.width // 2, r.height // 2), Image.LANCZOS)


def youtube_kapak():
    W, H = 2560, 1440   # güvenli alan: ortadaki 1546x423 (telefon); masaüstü 2560x423
    im = Image.new("RGB", (W, H), k.SARI)
    d = ImageDraw.Draw(im)
    x0, y0 = (W - 1546) // 2, (H - 423) // 2
    d.text((x0 + 40, y0 + 62), "Paranı", font=k.yazi("kalin", 142), fill=k.MUREKKEP)
    d.text((x0 + 40, y0 + 190), "kaçırma.", font=k.yazi("kalin", 142), fill=k.MUREKKEP)
    d.text((x0 + 46, y0 + 386), "Ne kadar, ne zaman? Her akşam 19.00", font=k.yazi("koyu", 38), fill=k.MUREKKEP, anchor="ls")
    y = egik(yaprak(560, (2027, 1), (15,)), -4, k.SARI)
    im.paste(y, (x0 + 1546 - 610, H // 2 - y.height // 2), y)
    return im


def facebook_kapak():
    W, H = 1640, 720
    im = Image.new("RGB", (W, H), k.SARI)
    d = ImageDraw.Draw(im)
    d.text((110, 170), "Paranı", font=k.yazi("kalin", 168), fill=k.MUREKKEP)
    d.text((110, 320), "kaçırma.", font=k.yazi("kalin", 168), fill=k.MUREKKEP)
    y = egik(yaprak(560, (2027, 1), (15,)), -4, k.SARI)
    im.paste(y, (W - 700, 80), y)
    return im


def youtube_guncelle():
    sys.path.insert(0, os.path.join(k.KOK, "scripts"))
    import importlib.util
    from googleapiclient.http import MediaFileUpload
    sp = importlib.util.spec_from_file_location("yt_ekstra", os.path.join(k.KOK, "scripts", "youtube-extras.py"))   # aynı yetkilendirme
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    yt = m.get_service()
    ch = yt.channels().list(part="brandingSettings,snippet", mine=True).execute()["items"][0]
    yedek = os.path.join(CIKTI, "youtube-kanal-yedek-2026-12-24.json")
    if not os.path.exists(yedek):
        json.dump(ch, open(yedek, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    up = yt.channelBanners().insert(media_body=MediaFileUpload(os.path.join(CIKTI, "youtube-kapak.png"), mimetype="image/png")).execute()
    b = ch["brandingSettings"]
    b.setdefault("image", {})["bannerExternalUrl"] = up["url"]
    b["channel"]["description"] = ACIKLAMA
    b["channel"]["keywords"] = 'parafomo "emekli maaşı" "evde bakım maaşı" "engelli maaşı" "memur maaşı" "asgari ücret" "kira artış oranı" "zam 2027" "ne zaman yatacak" KYK'
    yt.channels().update(part="brandingSettings", body={"id": ch["id"], "brandingSettings": b}).execute()
    print("YouTube kapağı ve açıklaması güncellendi; yedek:", yedek)


if __name__ == "__main__":
    os.makedirs(CIKTI, exist_ok=True)
    k.simge(1024).convert("RGB").save(os.path.join(CIKTI, "avatar-1024.png"), optimize=True)
    youtube_kapak().save(os.path.join(CIKTI, "youtube-kapak.png"), optimize=True)
    facebook_kapak().save(os.path.join(CIKTI, "facebook-kapak.png"), optimize=True)
    print("kanal görselleri →", CIKTI)
    if "--youtube" in sys.argv:
        youtube_guncelle()
