#!/usr/bin/env python3
"""Site simgeleri, varsayılan paylaşım görseli ve eski adlı kelime işareti dosyaları → public/ (tek sefer; marka değişirse).

Kullanım: python3 scripts/marka/simgeler.py
"""
import os
import kimlik as k
from PIL import Image, ImageDraw

P = os.path.join(k.KOK, "public")
for ad, boy, kose in (("favicon-16.png", 16, .18), ("favicon-32.png", 32, .18), ("favicon-512.png", 512, 0), ("apple-touch-icon.png", 180, 0), ("app-icon-1024.png", 1024, 0)):
    g = k.simge(boy, kose=kose)
    (g if kose else g.convert("RGB")).save(os.path.join(P, ad), "PNG", optimize=True)
k.simge(256, kose=.18).save(os.path.join(P, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])
# Eski adla duran kelime işareti (video/kart betikleri kullanıyor); koyu zeminli kartlar için açık sürüm ayrı
y = k.kelime_isareti(240)
y.save(os.path.join(P, "parafomo-wordmark.png"), "PNG", optimize=True)
y.save(os.path.join(P, "parafomo-wordmark.webp"), "WEBP", lossless=True)
k.kelime_isareti(60).save(os.path.join(P, "parafomo-wordmark-60.webp"), "WEBP", lossless=True)
k.kelime_isareti(240, acik=True).save(os.path.join(P, "parafomo-wordmark-acik.png"), "PNG", optimize=True)
# app.parafomo.com simgeleri (deploy-app.sh yayınlar); maskable = kenarda boşluk bırakılmış sürüm
A = os.path.join(k.KOK, "app")
k.simge(192).convert("RGB").save(os.path.join(A, "icon-192.png"), "PNG", optimize=True)
k.simge(512).convert("RGB").save(os.path.join(A, "icon-512.png"), "PNG", optimize=True)
m = Image.new("RGB", (512, 512), k.SARI)
ic = k.simge(400, zemin=None)
m.paste(ic, (56, 56), ic)
m.save(os.path.join(A, "icon-maskable-512.png"), "PNG", optimize=True)
# Varsayılan paylaşım görseli
W, H = 1200, 630
img = Image.new("RGB", (W, H), k.SARI)
d = ImageDraw.Draw(img)
d.text((72, 60), "Paranı", font=k.yazi("kalin", 176), fill=k.MUREKKEP)
d.text((72, 216), "kaçırma.", font=k.yazi("kalin", 176), fill=k.MUREKKEP)
d.text((78, 474), "Maaş, zam, yardım: ne kadar, ne zaman?", font=k.yazi("yari", 40), fill=k.MUREKKEP, anchor="ls")
yz = k.kelime_isareti(74)
img.paste(yz, (74, H - 116), yz)
k.kivrim(img, 86)
img.save(os.path.join(P, "og-default.png"), "PNG", optimize=True)
print("simgeler yazıldı")
