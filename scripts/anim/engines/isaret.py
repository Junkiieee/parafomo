"""Marka 2027 "İşaret" görünümü — hikaye motorunun varsayılan teması (scripts/marka/kimlik.py ve agent/plan/brand.md ile aynı kimlik).

Zemin sarı not, sahne beyaz takvim yaprağı, aranan rakam tükenmez kalemle daire içine alınır; sahne değişince yaprak kopar.
Kural: bir videoda kalem halkası yalnız CEVABA çizilir (cevap kartı, takvimde gün ya da en son sayı). Harf düzeni cümle düzeni.

Eklenen sahne öğeleri (hikaye.py Sahne.build çağırır):
  "cevap":  {"ust": "Evde bakım maaşı, Ocak 2027", "on": "≈", "deger": 17239, "birim": "TL", "metin": "15 Şubat" (sayı yerine),
             "alt": "bugün 15.755 TL", "kelime": "kalemin çizmeye başladığı kelime"}
  "takvim": {"ay": "2027-02", "gun": [15] (kelimede halkalanır), "hazir": [15] (baştan halkalı), "eski": [15] (kelimede üstü çizilir),
             "baslik": ["Zamlı para", "15 Ocak'ta yok"] (büyük, ayın üstünde), "not": "…", "kelime": "…"}
"""
import calendar
import html as H_
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts", "marka"))
import kimlik  # noqa: E402

E = H_.escape
SARI, MUREKKEP, KALEM, KALEM_KOYU, KAGIT = "#ffe45e", "#15161c", "#2b3bff", "#1c28c4", "#ffffff"
FONTS = {f"{a}.ttf": os.path.join(ROOT, "assets", "fonts", f"{a}.ttf") for a in ("ArchivoKalin", "ArchivoKoyu", "ArchivoYari")}
FONTS["parafomo-yazi.svg"] = os.path.join(ROOT, "public", "marka", "parafomo-yazi.svg")
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
YAPRAK = (44, 176, 992, 1112)   # sol, üst, en, boy

FONT_FACE = ("@font-face { font-family: 'KalinP'; src: url('assets/fonts/ArchivoKalin.ttf'); font-weight: 800; }\n"
             "@font-face { font-family: 'KoyuP'; src: url('assets/fonts/ArchivoKoyu.ttf'); font-weight: 700; }\n"
             "@font-face { font-family: 'YariP'; src: url('assets/fonts/ArchivoYari.ttf'); font-weight: 600; }\n")

CSS = f"""
html, body {{ background: {SARI}; }}
.isaret {{ font-family: 'KoyuP', sans-serif; color: {MUREKKEP}; word-spacing: .06em; }}
.isaret .yaprak {{ position: absolute; left: {YAPRAK[0]}px; top: {YAPRAK[1]}px; width: {YAPRAK[2]}px; height: {YAPRAK[3]}px; background: {KAGIT};
  border-radius: 6px; clip-path: polygon(0 0, 100% 0, 100% calc(100% - 92px), calc(100% - 92px) 100%, 0 100%); }}
.isaret .yaprak::before {{ content: ''; position: absolute; left: 0; right: 0; top: 0; height: 26px; background: {MUREKKEP}; }}
.isaret .kivrim {{ position: absolute; left: {YAPRAK[0] + YAPRAK[2] - 92}px; top: {YAPRAK[1] + YAPRAK[3] - 92}px; width: 92px; height: 92px; background: #e2c437;
  clip-path: polygon(0 0, 100% 0, 0 100%); }}
.isaret .kopan {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }}
.isaret .baslik {{ top: 262px; left: 90px; right: 90px; font-family: 'KalinP', sans-serif; font-weight: 800; font-size: 84px; line-height: 1.04; letter-spacing: -2.5px; text-shadow: none; }}
.isaret .sahne:has(.hap) .baslik {{ top: 326px; }}
.isaret .vz {{ color: {KALEM_KOYU}; }}
.isaret .hap {{ top: 228px; background: {SARI}; color: {MUREKKEP}; border-radius: 8px; font-size: 40px; padding: 10px 24px; }}
.isaret #kanca, .isaret #kanca.soru {{ top: 262px; left: 70px; right: 70px; font-family: 'KalinP', sans-serif; font-weight: 800; letter-spacing: -3.5px; line-height: 1.02;
  text-transform: none; text-shadow: none; }}
.isaret #kanca.soru .kutu {{ background: none; color: inherit; padding: 0; box-shadow: none; }}
.isaret #kanca .vz, .isaret #kanca.soru .vz {{ color: {KALEM_KOYU}; }}
.isaret #kanca .dizi {{ font-family: 'KoyuP', sans-serif; font-size: 44px; letter-spacing: 0; color: {MUREKKEP}; }}
.isaret #kanca .bolumr {{ font-family: 'KoyuP', sans-serif; font-size: 42px; letter-spacing: 0; color: {MUREKKEP}; border: 0; background: {SARI}; border-radius: 8px; }}
.isaret .capg {{ top: 1336px; }}
.isaret .capin {{ font-family: 'KoyuP', sans-serif; text-shadow: none; letter-spacing: -1.5px; }}
.isaret .capin .w {{ color: rgba(21, 22, 28, .30); }}
.isaret .capin .w.on {{ color: {MUREKKEP}; }}
.isaret .capin .w.vz.on {{ color: {KALEM_KOYU}; }}
.isaret .sayi {{ font-family: 'KalinP', sans-serif; font-weight: 800; color: {MUREKKEP}; text-shadow: none; letter-spacing: -.035em; }}
.isaret .sayi .on, .isaret .sayi .bir {{ font-size: .62em; color: {MUREKKEP}; margin: 0 .14em; letter-spacing: 0; }}
.isaret .sayi .not, .isaret .gosterge .not, .isaret .cnot {{ font-family: 'YariP', sans-serif; font-weight: 600; font-size: 44px; line-height: 1.2; color: {MUREKKEP}; margin-top: 40px; letter-spacing: 0; }}
.isaret .gosterge .gd {{ font-family: 'KalinP', sans-serif; color: {MUREKKEP}; }}
.isaret .vs-et {{ font-size: 44px; }}
.isaret .vs-et b {{ font-family: 'KalinP', sans-serif; font-size: 66px; letter-spacing: -2px; color: {MUREKKEP}; }}
.isaret .vs-rozet {{ font-family: 'KalinP', sans-serif; font-size: 60px; color: {MUREKKEP}; text-shadow: none; background: {SARI}; border-radius: 50%; }}
.isaret .tablo {{ top: 268px; left: 84px; right: 84px; }}
.isaret .tablo .tb {{ font-family: 'KalinP', sans-serif; font-size: 58px; line-height: 1.08; letter-spacing: -1.5px; color: {MUREKKEP}; text-align: left; margin-bottom: 26px; }}
.isaret .tablo table {{ border-spacing: 0; }}
.isaret .tablo th {{ font-size: 32px; color: #5d6275; padding: 0 6px 12px; border-bottom: 5px solid {MUREKKEP}; }}
.isaret .tablo td {{ font-family: 'KoyuP', sans-serif; font-size: var(--tf, 46px); background: none; padding: var(--tp, 21px) 6px; border-bottom: 2px solid #dfe2ec; }}
.isaret .tablo tr.vurgu td {{ background: {SARI}; color: {MUREKKEP}; }}
.isaret .tablo tr td:first-child, .isaret .tablo tr td:last-child {{ border-radius: 0; }}
.isaret .tablo .tnot {{ font-family: 'YariP', sans-serif; font-size: 32px; color: #43475a; text-align: left; margin-top: 22px; }}
.isaret .adim {{ left: 84px; right: 84px; }}
.isaret .adim .ab {{ font-family: 'KalinP', sans-serif; font-size: 58px; line-height: 1.08; letter-spacing: -1.5px; text-align: left; color: {MUREKKEP}; }}
.isaret .adim .ar {{ background: none; border-radius: 0; border-bottom: 2px solid #dfe2ec; padding: 18px 6px; margin-bottom: 0; height: 168px; }}
.isaret .adim .an {{ background: {MUREKKEP}; color: {KAGIT}; font-family: 'KalinP', sans-serif; font-size: 42px; flex: 0 0 72px; height: 72px; line-height: 72px; }}
.isaret .adim .am b {{ font-size: 42px; white-space: normal; }}
.isaret .adim .am small {{ font-family: 'YariP', sans-serif; color: #5d6275; font-size: 32px; }}
.isaret .adim .av {{ font-family: 'KalinP', sans-serif; font-size: 56px; letter-spacing: -1.5px; }}
.isaret .adim .ar.son {{ background: {SARI}; color: {MUREKKEP}; border: 0; padding: 18px 24px; margin: 18px -18px 0; border-radius: 6px; }}
.isaret .adim .ar.son .an {{ background: {MUREKKEP}; color: {SARI}; }}
.isaret .adim .ar.son .am small {{ color: {MUREKKEP}; }}
.isaret .anot {{ font-family: 'YariP', sans-serif; color: #43475a; }}
.isaret .liste .lk {{ background: none; box-shadow: none; background-image: repeating-linear-gradient(transparent 0 88px, #dfe2ec 88px 90px); }}
.isaret .liste .ls + .ls {{ border-left: 3px solid {KALEM}; }}
.isaret .liste .lb {{ font-family: 'KalinP', sans-serif; font-size: 54px; letter-spacing: -1px; }}
.isaret .liste .li {{ font-size: 46px; }}
.isaret .liste .li i {{ background: {KALEM}; }}
.isaret .liste .lnot {{ color: #43475a; font-family: 'YariP', sans-serif; }}
.isaret .sohbet {{ box-shadow: none; border: 3px solid {MUREKKEP}; border-radius: 22px; background: #f4f5f9; }}
.isaret .sohbet .sm.ben {{ background: {SARI}; }}
.isaret .sohbet .av {{ background: {MUREKKEP}; }}
.isaret .sohbet .geri {{ color: {MUREKKEP}; }}
.isaret .cubuk .cb {{ border-radius: 6px 6px 0 0; }}
.isaret .cubuk .cd {{ font-family: 'KalinP', sans-serif; font-size: 52px; letter-spacing: -1.5px; }}
.isaret .cubuk .cd small {{ font-family: 'KoyuP', sans-serif; }}
.isaret .cubuk .ce {{ color: {MUREKKEP}; text-align: center; }}
.isaret .kaynak {{ font-family: 'YariP', sans-serif; font-size: 29px; color: #43475a; text-shadow: none; top: 1494px; }}
.isaret #marka {{ right: 44px; bottom: 306px; width: 236px; height: 46px; background: url('assets/fonts/parafomo-yazi.svg') right center / contain no-repeat; }}
.isaret .zemin {{ background: #dfe2ec; }}
.cevap {{ position: absolute; left: 90px; right: 90px; text-align: center; }}
.cevap .cu {{ font-family: 'KoyuP', sans-serif; font-size: 50px; line-height: 1.14; }}
.cevap .cv {{ font-family: 'KalinP', sans-serif; font-weight: 800; letter-spacing: -.035em; line-height: 1; margin: 74px 0 78px; white-space: nowrap; }}
.cevap .cv span {{ display: inline-block; }}
.cevap .cv .kk {{ font-size: .6em; letter-spacing: 0; margin: 0 .16em; }}
.cevap .ca {{ font-family: 'YariP', sans-serif; font-size: 46px; line-height: 1.2; }}
.halkas {{ position: absolute; left: 0; top: 0; overflow: visible; }}
.kalem {{ position: absolute; left: 0; top: 0; width: 1px; height: 1px; overflow: visible; }}
.tkv {{ position: absolute; left: 84px; right: 84px; }}
.tkv .ta {{ font-family: 'KalinP', sans-serif; font-weight: 800; font-size: 86px; letter-spacing: -2.5px; line-height: 1; }}
.tkv .tb {{ font-family: 'KalinP', sans-serif; font-weight: 800; letter-spacing: -.03em; line-height: 1.04; margin-bottom: 34px; }}
.tkv .tb + .ta {{ font-family: 'KoyuP', sans-serif; font-size: 50px; letter-spacing: -1px; }}
.tkv .tg {{ display: grid; grid-template-columns: repeat(7, 1fr); margin-top: 26px; }}
.tkv .tg i {{ font: 600 33px/1 'YariP', sans-serif; color: #5d6275; text-align: center; padding-bottom: 16px; border-bottom: 5px solid {MUREKKEP}; margin-bottom: 8px; }}
.tkv .tg b {{ font-family: 'KalinP', sans-serif; font-weight: 800; font-size: 50px; text-align: center; letter-spacing: -1px; }}
.tkv .tg b.paz {{ color: #c2182b; }}
.tkv .tg b.sol {{ color: #aab0c4; }}
.tkv .tn {{ font-family: 'KoyuP', sans-serif; font-size: 48px; line-height: 1.16; margin-top: 24px; }}
"""


def en(metin, ad, boy):
    f = kimlik.yazi(ad, boy)
    return f.getlength(metin)


def sigdir(metin, ad, boy, max_en, sik=0.0):
    """Metni max_en piksele sığdıran punto (sik: harf aralığı, em)."""
    g = en(metin, ad, 100) / 100 + sik * len(metin)
    return min(boy, int(max_en / max(g, 0.01)))


# ---------------------------------------------------------------- kalem halkası
def _orta(rx, ry, bas=-52, tur=1.12, sapma=-0.17, tohum=9, egim=-2.4, n=90):
    import math
    import random
    r = random.Random(tohum)
    e = math.radians(egim)
    f1, f2 = r.uniform(0, 6.28), r.uniform(0, 6.28)
    out = []
    for i in range(n + 1):
        t = i / n
        a = math.radians(bas) + t * tur * 2 * math.pi
        s = 1 + sapma * (t - 0.5) + 0.018 * math.sin(2 * a + f1) + 0.012 * math.sin(3 * a + f2)
        x, y = rx * s * math.cos(a), ry * s * math.sin(a)
        out.append((x * math.cos(e) - y * math.sin(e), x * math.sin(e) + y * math.cos(e)))
    return out


KALEM_SVG = ('<g transform="rotate(38)"><path d="M0 0 L-9 -34 L9 -34 Z" fill="#c9ccd8"/><path d="M-3 -10 L0 0 L3 -10 Z" fill="#15161c"/>'
             '<path d="M-9 -34 L-23 -92 L23 -92 L9 -34 Z" fill="#fff" stroke="#15161c" stroke-width="5" stroke-linejoin="round"/>'
             '<rect x="-23" y="-520" width="46" height="430" fill="#2b3bff" stroke="#15161c" stroke-width="5"/>'
             '<rect x="-23" y="-520" width="15" height="430" fill="#5f6bff"/><rect x="-26" y="-560" width="52" height="48" rx="6" fill="#15161c"/>'
             '<rect x="20" y="-548" width="12" height="150" rx="5" fill="#15161c"/></g>')


def halka(kimlik_, cx, cy, rx, ry, t, sure=0.75, k=15, bas_oran=0.0, kalem=True, kalem_git=0.35):
    """(html, js): (cx, cy) çevresine t anında çizilen halka + çizen kalem. bas_oran: t anında zaten çizili oran (ilk kare boş kalmasın)."""
    P = [(x + cx, y + cy) for x, y in _orta(rx, ry)]
    D = kimlik._halka_noktalari(rx, ry, k)
    dolu = "M" + "L".join(f"{x + cx:.1f} {y + cy:.1f}" for x, y in D) + "Z"
    orta = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in P)
    h = (f'<svg class="halkas" id="{kimlik_}s" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore><defs><mask id="{kimlik_}m" maskUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1920">'
         f'<path id="{kimlik_}y" d="{orta}" fill="none" stroke="#fff" stroke-width="{k * 2.4:.0f}" stroke-linecap="round" stroke-linejoin="round" pathLength="1000" stroke-dasharray="1000 1400" stroke-dashoffset="{1000 * (1 - bas_oran):.0f}"/>'
         f'</mask></defs><path d="{dolu}" fill="{KALEM}" mask="url(#{kimlik_}m)"/></svg>')
    if kalem:
        x0, y0 = P[int(bas_oran * (len(P) - 1))]
        h += (f'<svg class="kalem" id="{kimlik_}k" data-layout-ignore style="transform:translate({x0:.1f}px,{y0:.1f}px)" width="1" height="1">{KALEM_SVG}</svg>')
    # Kalem ucu tam halkanın üstünde: aynı orandaki noktayı izler (onUpdate her kare aranırken de çalışır)
    noktalar = json.dumps([[round(x, 1), round(y, 1)] for x, y in P])
    js = (f"(() => {{ const P = {noktalar}, o = {{ p: {bas_oran} }}, y = document.getElementById('{kimlik_}y'), k = document.getElementById('{kimlik_}k'); "
          f"const kur = () => {{ y.setAttribute('stroke-dashoffset', (1000 * (1 - o.p)).toFixed(1)); if (k) {{ const i = o.p * (P.length - 1), a = Math.floor(i), b = Math.min(a + 1, P.length - 1), f = i - a; "
          f"k.style.transform = `translate(${{(P[a][0] + (P[b][0] - P[a][0]) * f).toFixed(1)}}px, ${{(P[a][1] + (P[b][1] - P[a][1]) * f).toFixed(1)}}px)`; }} }}; kur(); "
          f"tl.to(o, {{ p: 1, duration: {sure}, ease: 'power1.inOut', onUpdate: kur }}, {t:.3f}); }})();")
    out = [js]
    if kalem:
        if bas_oran == 0:   # kalem çizmeden az önce kâğıdın sağından gelir
            out.append(f"tl.fromTo('#{kimlik_}k', {{ opacity: 0 }}, {{ opacity: 1, duration: 0.12, ease: 'none' }}, {max(0.0, t - 0.14):.3f});")
        out.append(f"tl.to('#{kimlik_}k', {{ opacity: 0, duration: 0.2, ease: 'none' }}, {t + sure + kalem_git:.3f});")
    return h, out


# ---------------------------------------------------------------- yaprak
def yaprak():
    return '<div class="yaprak" data-layout-ignore></div><div class="kivrim" data-layout-ignore></div>'


def kopan(i, t):
    """Sahne değişiminde kopup giden boş yaprak (ayrı katman, 0,38 sn)."""
    h = (f'<div id="kp{i}" class="clip kopan" data-start="{t:.3f}" data-duration="0.420" data-track-index="8" data-layout-ignore><div id="kpi{i}" style="position:absolute;inset:0">{yaprak()}</div></div>')
    js = (f"tl.fromTo('#kpi{i}', {{ y: 0, rotation: 0, opacity: 1 }}, {{ y: -1500, rotation: {-16 if i % 2 else 13}, opacity: 1, duration: 0.40, ease: 'power2.in', transformOrigin: '{20 if i % 2 else 80}% 0%' }}, {t:.3f});")
    return h, js


# ---------------------------------------------------------------- öğeler (Sahne üstünden çağrılır)
def _bicim(v):
    d = 0 if abs(v - round(v)) < 1e-9 else (1 if abs(v * 10 - round(v * 10)) < 1e-9 else 2)
    return f"{v:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def cevap(s, c, t):
    """s: Sahne. Büyük cevap kartı; ilk sahnedeyse halka ilk karede zaten çizilmeye başlamıştır."""
    if c.get("metin"):
        on, orta, bir = "", str(c["metin"]), ""
    else:
        on, orta, bir = c.get("on", ""), _bicim(float(c["deger"])), c.get("birim", "TL")
        if bir == "%":
            on, bir = (on + " %").strip() if on else "%", ""
    tam = f"{on}{' ' if on and on != '%' else ''}{orta}{' ' if bir else ''}{bir}"
    boy = sigdir(tam, "kalin", 190, 700, -0.02)
    y = int(c.get("y", 330))
    ust = c.get("ust", "")
    satir = max(1, len(kimlik.sar(_cizici(), ust, kimlik.yazi("koyu", 50), 880))) if ust else 0
    cy = y + satir * 57 + 74 + boy / 2
    parca = [f'<div class="cevap" style="top:{y}px">' + (f'<div class="cu">{E(ust)}</div>' if ust else "")
             + f'<div class="cv" style="font-size:{boy}px">' + (f'<span class="kk">{E(on)}</span>' if on else "") + f"<span>{E(orta)}</span>"
             + (f'<span class="kk">{E(bir)}</span>' if bir else "") + "</div>" + (f'<div class="ca">{s.vurgula(c["alt"])}</div>' if c.get("alt") else "") + "</div>"]
    kk = en(on, "kalin", boy * .6) + en(bir, "kalin", boy * .6) + (0.16 * boy * .6 * ((1 if on else 0) + (1 if bir else 0)))
    gen = en(orta, "kalin", boy) - 0.035 * boy * len(orta) + kk
    ilk = s.i == 0
    h, js = halka(f"s{s.i}hk", 540, cy + boy * 0.02, gen / 2 + 62, boy * 0.62 + 34, 0.10 if ilk else t, sure=0.95 if ilk else 0.75, k=16, bas_oran=0.16 if ilk else 0.0)
    return parca + [h], js


_c = None


def _cizici():
    global _c
    if _c is None:
        from PIL import Image, ImageDraw
        _c = ImageDraw.Draw(Image.new("L", (8, 8)))
    return _c


def takvim(s, tk, t):
    y, m = int(tk["ay"][:4]), int(tk["ay"][5:7])
    ust = int(tk.get("y", 252))
    bas, son = calendar.monthrange(y, m)   # bas: ayın ilk günü (0 = Pazartesi)
    satir = (bas + son + 6) // 7
    baslik = [str(x) for x in (tk.get("baslik") or [])][:2]
    bboy = min([sigdir(x.replace("*", ""), "kalin", 104, 900, -0.03) for x in baslik] or [0])
    by = round(len(baslik) * bboy * 1.04) + 34 if baslik else 0
    ay_boy = 50 if baslik else 86
    y0 = ust + by + ay_boy + 26 + 33 + 16 + 5 + 8
    not_boy = 0
    if tk.get("not"):
        not_boy = 24 + 56 * max(1, len(kimlik.sar(_cizici(), str(tk["not"]).replace("*", ""), kimlik.yazi("koyu", 48), 890)))
    hy = min(136, int((YAPRAK[1] + YAPRAK[3] - (62 if not_boy else 92) - not_boy - y0) / satir))   # satır yüksekliği: yaprağı dolduracak kadar
    h = [f'<div class="tkv" style="top:{ust}px">'
         + (f'<div class="tb" style="font-size:{bboy}px">' + "<br>".join(s.vurgula(x) for x in baslik) + "</div>" if baslik else "")
         + f'<div class="ta">{AYLAR[m - 1]} {y}</div><div class="tg">'
         + "".join(f"<i>{g}</i>" for g in ("Pt", "Sa", "Ça", "Pe", "Cu", "Ct", "Pz")) + "<b></b>" * bas]
    for g in range(1, son + 1):
        sinif = ' class="paz"' if (bas + g - 1) % 7 == 6 else ""
        h.append(f'<b{sinif} style="height:{hy}px;line-height:{hy}px">{g}</b>')
    h.append("</div>" + (f'<div class="tn">{s.vurgula(tk["not"])}</div>' if tk.get("not") else "") + "</div>")
    parca, js = ["".join(h)], []
    hucre = (1080 - 168) / 7
    rx, ry = 68, min(56, hy * 0.5)

    def merkez(g):
        k = bas + g - 1
        return 84 + (k % 7 + 0.5) * hucre, y0 + (k // 7) * hy + hy / 2
    for n, g in enumerate(tk.get("hazir") or []):   # baştan işaretli gün (herkesin beklediği gün)
        h2, _ = halka(f"s{s.i}th{n}", *merkez(g), rx, ry, 0, k=12, bas_oran=1.0, kalem=False)
        parca.append(h2)
    for n, g in enumerate(tk.get("eski") or []):   # yanlış bilinen gün: üstü kalemle çizilir
        cx, cy = merkez(g)
        cid = f"s{s.i}ec{n}"
        parca.append(f'<svg class="halkas" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore><path id="{cid}" d="M{cx - 74:.0f} {cy + 46:.0f} C{cx - 24:.0f} {cy + 14:.0f} {cx + 26:.0f} {cy - 20:.0f} {cx + 78:.0f} {cy - 50:.0f}" '
                     f'fill="none" stroke="#c2182b" stroke-width="15" stroke-linecap="round" pathLength="100" stroke-dasharray="100 200" stroke-dashoffset="101"/></svg>')
        js.append(f"tl.to('#{cid}', {{ attr: {{ 'stroke-dashoffset': 0 }}, duration: 0.24, ease: 'power2.out' }}, {t + n * 0.2:.3f});")
    for n, g in enumerate(tk.get("gun") or []):
        cx, cy = merkez(g)
        ilk = s.i == 0 and n == 0 and not tk.get("hazir")
        h2, j2 = halka(f"s{s.i}tk{n}", cx, cy, rx, ry, 0.10 if ilk else t + n * 0.45, sure=0.7 if ilk else 0.42, k=12, bas_oran=0.18 if ilk else 0.0, kalem_git=0.5)
        parca.append(h2)
        js += j2
    return parca, js
