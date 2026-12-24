"""Marka işaretlerini tek yerden üretir: kelime işareti, avatar/simge, geniş halka. Çıktı: cikti/*.svg"""
import math, os
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from halka import halka
os.makedirs("cikti",exist_ok=True)
F=instancer.instantiateVariableFont(TTFont("fonts/Archivo.ttf"),{"wdth":112,"wght":800}); GS=F.getGlyphSet(); CM=F.getBestCmap(); UPM=F["head"].unitsPerEm
import fontTools.ttLib
def kern(a,b):
    return 0
def yazi(metin,boy,x=0,y=0,aralik=0.0):
    s=boy/UPM; d=[]; cx=x
    for ch in metin:
        g=CM[ord(ch)]; p=SVGPathPen(GS,ntos=lambda v:f"{v:.1f}".rstrip("0").rstrip(".")); GS[g].draw(TransformPen(p,(s,0,0,-s,cx,y))); d.append(p.getCommands()); cx+=GS[g].width*s+aralik*boy
    return "".join(d),cx
def kutu(ch,boy):
    s=boy/UPM; b=BoundsPen(GS); GS[CM[ord(ch)]].draw(b); return [v*s for v in b.bounds]
HV=dict(bas=-60,tur=1.16,sapma=-.42,tohum=11,egim=-10,uc=.5)
B="#2b3bff";Y="#ffe45e";I="#15161c"
# --- kelime işareti: parafom + kalem halkası (o)
boy=100; d,cx=yazi("parafom",boy,0,0,-0.018)
xo=kutu("o",boy); xh=xo[3]-xo[1]                      # o yüksekliği
r=xh/2*1.10; hx=cx+r*1.02+4; hy=-(xo[3]+xo[1])/2
ring=halka(r*1.03,r*0.97,13.5,HV["bas"],HV["tur"],HV["sapma"],HV["tohum"],egim=HV["egim"],uc=.55,cx=hx,cy=hy)
W=hx+r*1.52; ust=-78; alt=24
def kelime(ink,pen): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {ust} {W:.0f} {alt-ust}" role="img" aria-label="Parafomo"><path fill="{ink}" d="{d}"/><path fill="{pen}" d="{ring}"/></svg>'
open("cikti/parafomo-yazi.svg","w").write(kelime(I,B)); open("cikti/parafomo-yazi-acik.svg","w").write(kelime("#ffffff",Y)); open("cikti/parafomo-yazi-sari.svg","w").write(kelime(I,B))
# --- simge: sarı not + halka + ₺
def simge(bg,pen,ink,k=11.5,fs=66,rx=45,ry=43,kose=0,dy=0):
    s=fs/UPM; b=kutu("₺",fs); w=b[2]-b[0]; h=b[3]-b[1]
    t,_=yazi("₺",fs,-w/2-b[0]-1.5,h/2+b[1]*0+dy+(-b[1] if b[1]<0 else 0)+1)
    rr=halka(rx,ry,k,HV["bas"],HV["tur"],HV["sapma"],HV["tohum"],egim=HV["egim"],uc=.5,cx=-1,cy=1)
    arka=f'<rect x="-64" y="-64" width="128" height="128" rx="{kose}" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-64 -64 128 128" role="img" aria-label="Parafomo">{arka}<path fill="{ink}" d="{t}"/><path fill="{pen}" d="{rr}"/></svg>'
open("cikti/simge.svg","w").write(simge(Y,B,I)); open("cikti/simge-yuvarlak-kose.svg","w").write(simge(Y,B,I,kose=26))
open("cikti/simge-seffaf.svg","w").write(simge(None,B,I)); open("cikti/simge-koyu.svg","w").write(simge(I,Y,"#ffffff")); open("cikti/simge-mavi.svg","w").write(simge(B,Y,"#ffffff"))
# küçük boy simge (favicon): kalın halka, büyük ₺
open("cikti/favicon.svg","w").write(simge(Y,B,I,k=15,fs=72,rx=49,ry=47,kose=22))
# --- geniş halka (rakamı daire içine alma) – esneyen SVG; CSS mask olarak kullanılır
g=halka(96,34,7,-52,1.12,-.17,9,egim=-2.4,uc=.55)
open("cikti/halka.svg","w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-110 -45 220 90" preserveAspectRatio="none"><path fill="#000" d="{g}"/></svg>')
g2=halka(43,41,9,-60,1.16,-.42,11,egim=-10,uc=.5)
open("cikti/halka-tek.svg","w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-60 -58 120 116" preserveAspectRatio="none"><path fill="#000" d="{g2}"/></svg>')
print("ok",W)
