#!/usr/bin/env python3
"""
Parafomo — yazı kartı üretici (1200x630 = og:image; X/WhatsApp/Telegram önizlemesi).

Marka 2027: sarı not, başlık Archivo kalın, altta kelime işareti; başlıkta rakam varsa ilki kalemle halkalanır.
Ortak marka takımı: scripts/marka/kimlik.py. Çıktı: public/social/<slug>.png.
Kaynak: YEREL içerik dosyaları (src/content/blog/*.md) — henüz yayında olmayan yazılar da build'den önce kart alır.

Kullanım:
  python3 scripts/social-cards.py            # tüm yerel yazılar (eksikleri + günceller)
  python3 scripts/social-cards.py --slug X   # tek yazı
  python3 scripts/social-cards.py --missing   # yalnız kartı olmayanları üret
"""
import glob
import os
import re
import sys

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts", "marka"))
import kimlik  # noqa: E402

OUT_DIR = os.path.join(ROOT, "public", "social")
BLOG_DIR = os.path.join(ROOT, "src", "content", "blog")
W, H, KENAR = 1200, 630, 72
# Halkalanacak rakam: tutar ya da yüzde (yıl değil): "36.521 TL", "%9,42", "24 Hafta"
RAKAM = re.compile(r"%\d+(?:[.,]\d+)?(?:[–-]\d+(?:,\d+)?)?|₺?\d{1,3}(?:\.\d{3})+(?:,\d+)?(?: TL)?|\d+(?:,\d+)? (?:TL|Hafta|Gün|Ay|Yıl)\b")


def make_card(title, category, slug):
    img = Image.new("RGB", (W, H), kimlik.SARI)
    d = ImageDraw.Draw(img)
    f, satirlar = kimlik.sigdir(d, title, "kalin", W - 2 * KENAR, range(84, 45, -2), 4)
    lh = int(f.size * 1.13)
    y = max(64, int((H - 150 - lh * len(satirlar)) / 2) + 6)
    m = RAKAM.search(title)
    hedef = m.group(0) if m else None
    for s in satirlar:
        d.text((KENAR, y), s, font=f, fill=kimlik.MUREKKEP)
        if hedef and hedef in s:
            x = KENAR + d.textlength(s[:s.index(hedef)], font=f)
            kimlik.halka_ciz(img, d.textbbox((x, y), hedef, font=f), kalinlik=9, pay=(0.10, 0.26))
            d = ImageDraw.Draw(img)
            hedef = None
        y += lh
    yz = kimlik.kelime_isareti(70)
    img.paste(yz, (KENAR - 2, H - 112), yz)
    kimlik.kivrim(img, 86)
    os.makedirs(OUT_DIR, exist_ok=True)
    out = os.path.join(OUT_DIR, f"{slug}.png")
    img.quantize(64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(out, "PNG", optimize=True)
    return out


def fm_value(text, key):
    """Frontmatter'dan basit alan çek (title/category)."""
    m = re.search(rf'^{key}:\s*"?(.*?)"?\s*$', text, re.MULTILINE)
    return m.group(1).strip() if m else ""


def posts_from_local():
    out = []
    for path in sorted(glob.glob(os.path.join(BLOG_DIR, "*.md"))):
        fm = open(path, encoding="utf-8").read().split("---", 2)
        front = fm[1] if len(fm) >= 3 else ""
        slug = os.path.splitext(os.path.basename(path))[0]
        out.append({"slug": slug, "title": fm_value(front, "title") or slug, "category": fm_value(front, "category") or "Finans"})
    return out


def main():
    only = sys.argv[sys.argv.index("--slug") + 1] if "--slug" in sys.argv else None
    missing_only = "--missing" in sys.argv
    n = 0
    for p in posts_from_local():
        if only and p["slug"] != only:
            continue
        if missing_only and os.path.exists(os.path.join(OUT_DIR, f"{p['slug']}.png")):
            continue
        make_card(p["title"], p["category"], p["slug"])
        n += 1
        print(f"[+] {p['slug']}.png  ←  {p['title'][:50]}")
    print(f"[+] {n} kart üretildi -> {OUT_DIR}")


if __name__ == "__main__":
    main()
