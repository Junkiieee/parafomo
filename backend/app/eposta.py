"""Parafomo e-posta kalıbı (Marka 2027) — onay, şifre, zam alarmı ve bülten aynı görünür.

E-posta istemcileri dış yazı tipi, SVG ve çoğu CSS'i göstermez: tablo + satır içi stil + sistem yazı tipi. Kelime işareti
metinle yazılır (görsel engellense de görünür). Sarı not = tek önemli kutu; düğme siyah, bağlantı kalem mavisi.
"""
from __future__ import annotations

import html

MUREKKEP, IKINCI, UCUNCU, KALEM, SARI, CIZGI, ZEMIN = "#15161c", "#43475a", "#5d6275", "#1c28c4", "#ffe45e", "#dfe2ec", "#f4f5f9"
BAGLANTI = f"color:{KALEM};text-decoration:underline"
_FONT = "font-family:Archivo,-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif"


def dugme(link: str, ad: str) -> str:
    return (f"<p style='margin:22px 0'><a href='{html.escape(link)}' style='display:inline-block;background:{MUREKKEP};color:#ffffff;"
            f"text-decoration:none;padding:15px 26px;border-radius:8px;font-weight:700;font-size:17px'>{html.escape(ad)}</a></p>")


def not_kutusu(icerik: str) -> str:
    """Sarı not: e-postanın tek vurgusu (yeni oran, yeni tutar). icerik HTML'dir."""
    return f"<div style='background:{SARI};padding:18px 20px;margin:0 0 18px;border-radius:4px'>{icerik}</div>"


def satir(ad: str, deger: str, alt: str = "") -> str:
    """Sarı not içindeki tutar satırı."""
    e = html.escape
    return (f"<p style='margin:0 0 12px;font-size:15px;line-height:1.35'>{e(ad)}<br>"
            f"<strong style='font-size:30px;line-height:1.15;letter-spacing:-.02em'>{e(deger)}</strong>"
            + (f"<br><span style='font-size:14px'>{e(alt)}</span>" if alt else "") + "</p>")


def kalip(icerik: str, alt: str, on_izleme: str = "") -> str:
    """Bütün e-postaların çerçevesi. icerik ve alt HTML'dir; on_izleme gelen kutusunda konudan sonra görünen satır."""
    on = f"<div style='display:none;max-height:0;overflow:hidden'>{html.escape(on_izleme)}</div>" if on_izleme else ""
    return (
        f"<div style='background:{ZEMIN};padding:20px 10px;{_FONT};color:{MUREKKEP}'>{on}"
        "<div style='max-width:560px;margin:0 auto;background:#ffffff;padding:26px 24px 24px;border-radius:4px;font-size:16px;line-height:1.55'>"
        f"<p style='margin:0 0 22px;font-size:23px;font-weight:800;letter-spacing:-.03em'><a href='https://parafomo.com/' "
        f"style='color:{MUREKKEP};text-decoration:none'>parafom<span style='color:#2b3bff'>o</span></a></p>"
        f"{icerik}</div>"
        f"<div style='max-width:560px;margin:0 auto;padding:16px 24px 6px;font-size:13px;line-height:1.5;color:{UCUNCU}'>{alt}</div></div>"
    )
