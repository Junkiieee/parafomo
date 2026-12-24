#!/usr/bin/env bash
#
# ParaFOMO — "canlı" fiyat sayfalarını gün içinde tazeler (cron).
# Neden (denetim 2026-10-22): altın/DXY/tahvil verisi yalnız hafta içi 06:00 UTC'de
# (daily-content.sh) yenileniyordu; Cuma fiyatı Pazartesi'ye kadar duruyordu.
# Burada piyasa saatlerinde ve Cumartesi tazelenir; değişiklik yoksa hiçbir şey
# yapmaz, varsa commit + push (Cloudflare otomatik deploy).
#
# Kullanım: prices-refresh.sh [--dry-run]   (--dry-run: veriyi çeker, commit/push yapmaz)
# Cron: 30 8,10,12,14,16 * * 1-6

set -uo pipefail
export PATH="/root/.local/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
export HOME="/root"

REPO="/root/parafomo"
. "$REPO/scripts/lib/gitsync.sh"
cd "$REPO" || { echo "HATA: repo yok"; exit 1; }
DRY=0; [ "${1:-}" = "--dry-run" ] && DRY=1

echo "[$(date -u '+%F %T UTC')] Fiyat tazeleme başladı"
[ $DRY -eq 1 ] || git_sync >/dev/null 2>&1 || echo "UYARI: pull başarısız (devam)"

python3 "$REPO/scripts/altin-fiyat.py" 2>&1 | sed 's/^/  [altin] /'
# Günlük fiyat arşivi (altın türü sayfalarının "son günler" tablosu); yalnız gerçek kotasyon, gün içi son değer kalır.
if [ $DRY -eq 1 ]; then python3 "$REPO/scripts/altin-gecmis.py" --dry-run 2>&1 | sed 's/^/  [altin-gecmis] /'
else python3 "$REPO/scripts/altin-gecmis.py" 2>&1 | sed 's/^/  [altin-gecmis] /'; fi
python3 "$REPO/scripts/dxy.py" 2>&1 | sed 's/^/  [dxy] /'
python3 "$REPO/scripts/us-tahvil.py" 2>&1 | sed 's/^/  [tahvil] /'

# "Yattı mı?" gözcüsü (2026-12-24): Aile Bakanlığı ödeme duyurusu gelince data/odeme-durum.json'a yazar → /odeme-takvimi/,
# ana sayfa ve tutar sayfaları aynı deploy'da "Yattı" der. 10 = yeni ödeme, 1 = kaynak okunamadı (eski veri kalır).
ODEME=0
if [ $DRY -eq 1 ]; then python3 "$REPO/scripts/watch/odeme_durum.py" --kuru 2>&1 | sed 's/^/  [ödeme] /'
else
  timeout 180 python3 "$REPO/scripts/watch/odeme_durum.py" > /tmp/parafomo-odeme.log 2>&1; [ $? -eq 10 ] && ODEME=1
  sed 's/^/  [ödeme] /' /tmp/parafomo-odeme.log
fi

FILES=(data/altin-fiyat.json data/altin-fiyat-gecmis.json data/dxy.json data/us-tahvil.json data/odeme-durum.json)
if git diff --quiet -- "${FILES[@]}"; then
  echo "  değişiklik yok"
  exit 0
fi
# Yalnız guncellenme/guncellemeEtiket değişen dosya (ör. Cumartesi DXY/tahvil: piyasa kapalı) geri alınır; commit'e
# yalnız verisi GERÇEKTEN değişen dosyalar girer, hiçbiri yoksa deploy yok. Neden (denetim 2026-11-18, zamanlama-5):
# zaman-damgası-yalnız commit'ler build + deploy tetikliyor, "son güncelleme"yi ve lastmod'u sahte ilerletiyordu.
TS_ONLY='^ *"(guncellenme|guncellemeEtiket)": *"[^"]*",? *$'
REAL=()
for f in "${FILES[@]}"; do
  git diff --quiet -- "$f" && continue
  if git diff --quiet -I"$TS_ONLY" -- "$f"; then
    if [ $DRY -eq 1 ]; then echo "  [dry] yalnız zaman damgası: $f (gerçekte geri alınır)"
    else git_locked git checkout -q -- "$f"; fi
  else
    REAL+=("$f")
  fi
done
if [ ${#REAL[@]} -eq 0 ]; then
  echo "  değişiklik yok (yalnız zaman damgası)"
  exit 0
fi
if [ $DRY -eq 1 ]; then
  git diff --stat -- "${REAL[@]}"
  echo "  --dry-run: commit/push yapılmadı"
  exit 0
fi
git_add_commit "fiyat: gün içi tazeleme ($(date -u '+%F %H:%M') UTC)" "${REAL[@]}" || { echo "HATA: commit"; exit 1; }
git_push_retry main && echo "  push tamam (deploy tetiklendi)"
# Yeni ödeme duyurusu: arama motorlarına (Bing/Yandex) haber ver; Google sitemap lastmod'dan görür
[ $ODEME -eq 1 ] && { sleep 150; python3 "$REPO/scripts/indexnow.py" https://parafomo.com/ https://parafomo.com/odeme-takvimi/ https://parafomo.com/ne-kadar/ 2>&1 | sed 's/^/  [indexnow] /'; } || true
