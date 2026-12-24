"""Meta Graph API sürümü TEK yerde (denetim sosyal-6, 2026-11-18).

2026-12-24: v21.0 (2027-01-21'de kapanıyor) → v27.0; okuma, istatistik ve görsel kapsayıcı istekleri v27.0 ile denendi. Yükseltme: önce
META_GRAPH_VERSION=v2X.0 ile her betiği --dry / --no-publish koştur, sonra buradaki varsayılanı değiştir.
Bu dosyayı kullananlar: instagram-reel.py, facebook-reel.py, instagram-carousel.py, anim/kuyruk.py, token-health.py.
"""
import os

GRAPH_VERSION = os.environ.get("META_GRAPH_VERSION") or "v27.0"
API = f"https://graph.facebook.com/{GRAPH_VERSION}"
RUPLOAD = f"https://rupload.facebook.com/video-upload/{GRAPH_VERSION}"
