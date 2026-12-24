"""Archivo (OFL) → sitedeki dört küçük woff2 (public/fonts/archivo-*.woff2). Yalnız yazı tipi ayarı değişirse çalıştırılır.

Gerekenler: fonts/Archivo.ttf (google/fonts, ofl/archivo değişken dosyası) ve fonttools + brotli kurulu bir ortam. Çıktı: cikti/.
"""
import subprocess, os
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset
SRC="fonts/Archivo.ttf"
f=TTFont(SRC); print([ (a.axisTag,a.minValue,a.defaultValue,a.maxValue) for a in f["fvar"].axes])
LATIN="U+0020-007E,U+00A0-00FF,U+0131,U+0152-0153,U+02C6,U+02DA,U+02DC,U+2013-2014,U+2018-201A,U+201C-201E,U+2022,U+2026,U+2030,U+2039-203A,U+20AC,U+2122,U+2190-2193,U+2212,U+2215,U+2248,U+2260,U+2264-2265,U+00D7"
TR="U+011E-011F,U+0130,U+015E-015F,U+20BA,U+20BF"
def uret(ad,limits,ranges,feats="kern,liga,tnum,lnum,calt,ccmp,locl,mark,mkmk,case"):
    f=TTFont(SRC); f=instancer.instantiateVariableFont(f,limits)
    o=subset.Options(); o.layout_features=feats.split(","); o.flavor="woff2"; o.hinting=False; o.notdef_outline=True; o.name_IDs=[1,2,16,17]; o.desubroutinize=True
    s=subset.Subsetter(o); s.populate(unicodes=subset.parse_unicodes(ranges)); s.subset(f); subset.save_font(f,f"cikti/{ad}.woff2",o); print(ad,os.path.getsize(f"cikti/{ad}.woff2"))
os.makedirs("cikti",exist_ok=True)
uret("archivo-metin",{"wdth":100,"wght":(400,700)},LATIN)
uret("archivo-metin-tr",{"wdth":100,"wght":(400,700)},TR)
uret("archivo-baslik",{"wdth":112,"wght":(700,850)},LATIN)
uret("archivo-baslik-800",{"wdth":112,"wght":800},LATIN)
uret("archivo-baslik-800-tr",{"wdth":112,"wght":800},TR)
uret("archivo-iki-eksen",{"wdth":(88,115),"wght":(400,800)},LATIN)
uret("archivo-iki-eksen-tr",{"wdth":(88,115),"wght":(400,800)},TR)
