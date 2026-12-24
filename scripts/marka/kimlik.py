"""Parafomo marka takımı (PIL) — kart, kapak ve sosyal görsel üreten bütün betiklerin tek kaynağı (Marka 2027).

Renk, yazı tipi, kalem halkası, sarı not, kelime işareti. Kural kitabı: agent/plan/brand.md.
Kural: bir görselde YALNIZ BİR rakam halkalanır. Metin ≤ 2 punto büyüklüğü. Fotoğraf üstüne sarı gölge, gradyan, parıltı yok.
"""
import math, os, random
from PIL import Image, ImageDraw, ImageFont

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT = os.path.join(KOK, "assets", "fonts")
SARI, SARI_INCE, SARI_GOLGE = (255, 228, 94), (255, 246, 204), (226, 196, 55)
KALEM, MUREKKEP, GRI, CIZGI, KAGIT = (43, 59, 255), (21, 22, 28), (93, 98, 117), (223, 226, 236), (255, 255, 255)
KIRMIZI, YESIL = (194, 24, 43), (11, 122, 75)


def yazi(ad, boy):
    """ad: kalin (başlık, büyük rakam) · koyu · yari · duz"""
    dosya = {"kalin": "ArchivoKalin", "koyu": "ArchivoKoyu", "yari": "ArchivoYari", "duz": "ArchivoDuz"}[ad]
    return ImageFont.truetype(os.path.join(FONT, dosya + ".ttf"), int(boy))


def _halka_noktalari(rx, ry, k, bas=-52, tur=1.12, sapma=-0.17, tohum=9, egim=-2.4, uc=0.55, n=90):
    """scripts/marka/halka.py ile aynı kalem halkası (basınçlı çizgi) — çokgen noktaları."""
    r = random.Random(tohum)
    e = math.radians(egim)
    f1, f2 = r.uniform(0, 6.28), r.uniform(0, 6.28)
    orta = []
    for i in range(n + 1):
        t = i / n
        a = math.radians(bas) + t * tur * 2 * math.pi
        s = 1 + sapma * (t - 0.5) + 0.018 * math.sin(2 * a + f1) + 0.012 * math.sin(3 * a + f2)
        x, y = rx * s * math.cos(a), ry * s * math.sin(a)
        orta.append((x * math.cos(e) - y * math.sin(e), x * math.sin(e) + y * math.cos(e)))
    sol, sag = [], []
    for i, (x, y) in enumerate(orta):
        x0, y0 = orta[max(i - 1, 0)]
        x1, y1 = orta[min(i + 1, n)]
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy) or 1
        t = i / n
        w = k * 0.5 * (0.80 + 0.20 * math.sin(t * 2 * math.pi * 1.4 + 1.1))
        if t < 0.05:
            w *= uc + (1 - uc) * t / 0.05
        if t > 0.90:
            w *= uc * 0.6 + (1 - uc * 0.6) * (1 - t) / 0.10
        sol.append((x - dy / L * w, y + dx / L * w))
        sag.append((x + dy / L * w, y - dx / L * w))
    return sol + sag[::-1]


def halka_ciz(img, kutu, renk=KALEM, kalinlik=None, pay=(0.17, 0.30), tek=False):
    """kutu=(x0,y0,x1,y1): halkalanacak yazının sınırları. pay: yatay/dikey taşma (kutu ölçüsüne oran)."""
    x0, y0, x1, y1 = kutu
    w, h = x1 - x0, y1 - y0
    rx, ry = w / 2 + min(w * pay[0], h * 0.75), h / 2 + h * pay[1]
    k = kalinlik or max(4, h * 0.10)
    ayar = dict(bas=-60, tur=1.16, sapma=-0.42, tohum=11, egim=-10, uc=0.5) if tek else {}
    S = 3
    P = _halka_noktalari(rx, ry, k, **ayar)
    m = int(k * 2 + 6 + max(rx, ry) * 0.25)
    kat = Image.new("L", (int((2 * rx + 2 * m) * S), int((2 * ry + 2 * m) * S)), 0)
    ImageDraw.Draw(kat).polygon([((x + rx + m) * S, (y + ry + m) * S) for x, y in P], fill=255)
    kat = kat.resize((kat.width // S, kat.height // S), Image.LANCZOS)
    img.paste(Image.new("RGB", kat.size, renk), (int((x0 + x1) / 2 - rx - m), int((y0 + y1) / 2 - ry - m)), kat)


def kelime_isareti(yukseklik, acik=False):
    """parafom + halka; şeffaf zeminli RGBA. yukseklik: görselin toplam yüksekliği."""
    S = 4
    H = yukseklik * S
    boy = H / 1.02
    f = yazi("kalin", boy)
    metin = "parafom"
    d = ImageDraw.Draw(Image.new("L", (10, 10)))
    ara = -0.018 * boy
    gen = sum(d.textlength(c, font=f) + ara for c in metin)
    img = Image.new("RGBA", (int(gen + boy * 0.86), int(H)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x, taban = 0, H * 0.765
    for c in metin:
        d.text((x, taban), c, font=f, fill=(KAGIT if acik else MUREKKEP) + (255,), anchor="ls")
        x += d.textlength(c, font=f) + ara
    o = d.textbbox((0, 0), "o", font=f, anchor="ls")
    r = (o[3] - o[1]) / 2 * 1.10
    cx, cy = x + r * 1.02 + 0.04 * boy, taban + (o[1] + o[3]) / 2
    P = _halka_noktalari(r * 1.03, r * 0.97, 0.135 * boy, bas=-60, tur=1.16, sapma=-0.42, tohum=11, egim=-10)
    d.polygon([(px + cx, py + cy) for px, py in P], fill=(SARI if acik else KALEM) + (255,))
    return img.resize((img.width // S, img.height // S), Image.LANCZOS)


def simge(boy, zemin=SARI, kose=0.0):
    """Sarı not + halka + ₺ (avatar, uygulama simgesi). kose: köşe yarıçapı oranı (0 = kare)."""
    S = 4 if boy < 700 else 2
    n = boy * S
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if zemin:
        d.rounded_rectangle([0, 0, n - 1, n - 1], radius=int(n * kose), fill=zemin + (255,))
    b = n / 128
    f = yazi("kalin", 66 * b)
    k = d.textbbox((0, 0), "₺", font=f)
    d.text((n / 2 - (k[0] + k[2]) / 2 - 1.5 * b, n / 2 - (k[1] + k[3]) / 2 + 1 * b), "₺", font=f, fill=MUREKKEP + (255,))
    P = _halka_noktalari(45 * b, 43 * b, 11.5 * b, bas=-60, tur=1.16, sapma=-0.42, tohum=11, egim=-10, uc=0.5)
    d.polygon([(x + n / 2 - b, y + n / 2 + b) for x, y in P], fill=KALEM + (255,))
    return img.resize((boy, boy), Image.LANCZOS)


def kivrim(img, boy=64):
    """Sarı notun kıvrılmış sağ alt köşesi."""
    W, H = img.size
    d = ImageDraw.Draw(img)
    d.polygon([(W, H - boy), (W, H), (W - boy, H)], fill=KAGIT)
    d.polygon([(W, H - boy), (W - boy, H), (W - boy, H - boy)], fill=SARI_GOLGE)


def sar(d, metin, f, en):
    """Metni `en` piksele sığacak satırlara böler."""
    out, cur = [], ""
    for w in metin.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= en or not cur:
            cur = t
        else:
            out.append(cur)
            cur = w
    return out + ([cur] if cur else [])


def sigdir(d, metin, ad, en, boylar, satir=1):
    """Verilen satır sayısına sığan en büyük punto: (font, satırlar)."""
    for b in boylar:
        f = yazi(ad, b)
        L = sar(d, metin, f, en)
        if len(L) <= satir and all(d.textlength(x, font=f) <= en for x in L):
            return f, L
    return f, L[:satir]
