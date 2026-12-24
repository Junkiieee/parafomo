"""Kalemle çizilmiş halka üreteci: basınçlı (kalınlığı değişen) dolu yol → SVG path."""
import math, random
def yumusat(P, kapali=True):
    n=len(P); d=f"M{P[0][0]:.1f} {P[0][1]:.1f}"
    for i in range(n if kapali else n-1):
        p0,p1,p2,p3=P[(i-1)%n],P[i%n],P[(i+1)%n],P[(i+2)%n]
        c1=(p1[0]+(p2[0]-p0[0])/6,p1[1]+(p2[1]-p0[1])/6); c2=(p2[0]-(p3[0]-p1[0])/6,p2[1]-(p3[1]-p1[1])/6)
        d+=f"C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}"
    return d+("Z" if kapali else "")
def halka(rx,ry,k,bas=-128,tur=1.13,sapma=0.10,tohum=3,n=46,egim=-6,cx=0,cy=0,uc=0.35):
    """bas: başlangıç açısı; tur: kaç tur; sapma: spiral kayma oranı; k: en kalın çizgi"""
    r=random.Random(tohum); e=math.radians(egim); orta=[]
    f1,f2=r.uniform(0,6.28),r.uniform(0,6.28)
    for i in range(n+1):
        t=i/n; a=math.radians(bas)+t*tur*2*math.pi
        s=1+sapma*(t-0.5)*1.0+0.018*math.sin(2*a+f1)+0.012*math.sin(3*a+f2)
        x,y=rx*s*math.cos(a),ry*s*math.sin(a)
        orta.append((cx+x*math.cos(e)-y*math.sin(e),cy+x*math.sin(e)+y*math.cos(e)))
    sol,sag=[],[]
    for i,(x,y) in enumerate(orta):
        x0,y0=orta[max(i-1,0)]; x1,y1=orta[min(i+1,n)]; dx,dy=x1-x0,y1-y0; L=math.hypot(dx,dy) or 1
        t=i/n; w=k*(0.5)*(0.80+0.20*math.sin(t*2*math.pi*1.4+1.1))
        if t<0.05: w*=uc+(1-uc)*t/0.05
        if t>0.90: w*=uc*0.6+(1-uc*0.6)*(1-t)/0.10
        sol.append((x-dy/L*w,y+dx/L*w)); sag.append((x+dy/L*w,y-dx/L*w))
    return yumusat(sol+sag[::-1])
if __name__=="__main__":
    out=[]
    for j,(b,t,s,tk,eg) in enumerate([(-128,1.13,.10,3,-6),(-60,1.10,.12,5,-8),(-150,1.18,.14,8,-4),(-100,1.08,.08,11,-10),(150,1.15,.13,2,-7),(-40,1.2,.16,9,-5)]):
        out.append(f'<svg viewBox="-60 -60 120 120" width=220 height=220><path d="{halka(44,42,9,b,t,s,tk,egim=eg)}" fill="#2b3bff"/></svg>')
        out.append(f'<svg viewBox="-110 -50 220 100" width=400 height=182><path d="{halka(96,36,6,b,t,s,tk,egim=eg/3)}" fill="#2b3bff"/></svg>')
    open("halkalar.html","w").write("<body style='margin:20px;background:#fff;width:1320px'>"+"".join(out))
