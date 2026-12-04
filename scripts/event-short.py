#!/usr/bin/env python3
"""Olay SONUCU Short'u — resmî rakam açıklanınca o rakamla "açıklandı / belli oldu" videosu.

Olaylar: TÜİK enflasyon günü (TÜFE + o ay geçerliyse kira tavanı, Kasım'da yeniden değerleme oranı, Ocak/Temmuz'da
emekli zammı) · TCMB faiz kararı · Fed faiz kararı · asgari ücret.

Neden (2026-10-28 ölçümü): kanalın en çok izlenen günleri olay günleri (TCMB 22 Ekim: 1.346 izlenme/gün; Fed
önizlemesi 826 izlenme, kanal medyanı ~100). İzlenmenin %21'i YouTube ARAMASINDAN geliyor ve insanlar o gün sonucu
arıyor ("enflasyon açıklandı", "kira artış oranı kasım", "asgari ücret belli oldu"). Gündem videosu (news-daily)
açıklamadan ÖNCE çıktığı için sonucu söyleyemiyordu — 22 Ekim'de yanlış sonuç başlığı bile üretmişti.

Akış: data/*.json'da yeni ve TAZE (≤36 saat) resmî sonuç var mı? Yoksa ağa ve LLM'e hiç çıkmadan biter (ucuz →
sık çağrılabilir). Varsa: olgu metni YALNIZ veri dosyalarındaki rakamlardan kurulur → viral-daily.sh
--format event_result --facts … --must … --link … (senaryo zorunlu rakamları içermezse viral-script reddeder,
yanlış rakamlı video çıkmaz) → başarıda logs/event-shorts.json'a işaretlenir (aynı olay iki kez video olmaz).
Bir çağrıda en fazla BİR video. Gece (≥21:00 UTC) üretmez; olay tazeyse sabahki çağrıya kalır.

LLM limiti (denetim video-7, 3 Kasım dersi: iki olay da 15 dk içinde 2 denemeyi 'weekly_limit'e harcayıp kalıcı
'failed' oldu): scripts/lib/llm.py sert limit bildiriyorsa LLM hattı denenmez ve DENEME HARCANMAZ (durum
'limit_bekliyor'; olay 36 saat taze kaldıkça sonraki çağrılar yeniden dener). Çıktıda weekly_limit/session_limit
görülen başarısızlık da denemeden sayılmaz (en çok LIMIT_TEKRAR kez). LLM'siz açıklama kartı limitten etkilenmez.

Gündüz hikâyesi (video-7): resmî veri yeni geldiyse (hikaye_uret.py sec() → "yeni veri") Para hikâyesi gece 00:40'ı
beklemeden 05–14 UTC arasında arka planda üretilir (hikaye_uret.py --kuyruk --sadece-yeni-veri) → bugüne tarihli,
aynı gün 19:00'da çıkar. Aynı paket+veri için en çok GUNDUZ_DENEME başlatma; panelde video/hikâye üretimi kapalıysa
ya da LLM limitteyse başlatılmaz. Günlük: logs/hikaye-gunduz.log.

Kullanım:  python3 scripts/event-short.py                  # gerekiyorsa üret + yayınla
           python3 scripts/event-short.py --dry            # ne üreteceğini yaz (LLM/yayın yok)
           python3 scripts/event-short.py --dry --now 2026-11-03T08:00 --all   # test: tazelik + yapılmışları yok say
Çağıranlar (arka planda): policy-decisions.sh, kira-artis-update.sh, asgari-ucret-watch.py, learn-daily.sh.
"""
import datetime as dt
import fcntl
import glob
import json
import re
import os
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("EVENT_SHORT_DATA") or os.path.join(REPO, "data")       # test: sahte veri klasörü
LOGS = os.path.join(REPO, "logs")
STATE = os.environ.get("EVENT_SHORT_STATE") or os.path.join(LOGS, "event-shorts.json")
LOCK = os.path.join(LOGS, "event-short.lock")
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos",
         "Eylül", "Ekim", "Kasım", "Aralık"]
ONAY_MODU = False       # __main__'da PUBLISH_PAUSED varsa True: üret + kuyruğa yaz, yükleme yok
FRESH_H = 36            # olaydan bu kadar saat sonrasına kadar video anlamlı
WINDOW_UTC = (5, 21)    # 08:00–24:00 TSİ arası üret; dışında sabaha bırak
MAX_ATTEMPTS = 2        # aynı olay için en fazla 2 deneme (LLM/render hatası)
GAP_H = 3               # iki olay videosu arası en az bu kadar saat
LIMIT_TEKRAR = 6        # LLM limitine takılan deneme en çok bu kadar kez "harcanmadı" sayılır (sonsuz döngü olmasın)
GUNDUZ_UTC = (5, 14)    # gündüz hikâyesi bu saatlerde başlar (16:00 UTC hikâye yayınına ≥2 saat kalsın)
GUNDUZ_DENEME = 2       # aynı paket+veri için en çok bu kadar gündüz denemesi (sonrası gece hattına kalır)
VPY = "/root/.venvs/parafomo/bin/python"   # hikaye_uret bağımlılıkları venv'de (çağıranlar sistem python3 kullanıyor)
# kuyruk.py yayinla → youtube-upload.py googleapiclient ister (yalnız venv'de). 3 Ara 2026: sistem python3
# ile çağrılınca Kasım enflasyonu kartı #70 yüklenemedi (ModuleNotFoundError) → kuyruk çağrıları venv'le.
QPY = VPY if os.path.exists(VPY) else sys.executable
KONTROL = "/root/parafomo-data/dash/kontrol.json"   # panel aç/kapa (kuyruk.py ile aynı anahtarlar)


def tr(x, nd=2):
    """Türkçe sayı: 2.55 → '2,55' · 36.0 → '36' · 3.5 → '3,50' (nd=2)."""
    x = float(x)
    if abs(x - round(x)) < 1e-9 and nd == 2:
        return str(int(round(x)))
    return f"{x:.{nd}f}".replace(".", ",")


def money(x):
    """28075.5 → '28.075,50'"""
    s = f"{float(x):,.2f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def thousands(x):
    """28075.5 → '28.075' (rakam kontrolü için tam kısım)"""
    return f"{int(float(x)):,}".replace(",", ".")


def load(name):
    try:
        with open(os.path.join(DATA, name), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def meetings(prefix, extra_key=None):
    out = []
    for p in sorted(glob.glob(os.path.join(DATA, f"{prefix}-20*.json"))):
        try:
            d = json.load(open(p, encoding="utf-8"))
        except Exception:
            continue
        out += d.get("meetings", [])
        if extra_key:
            out += d.get(extra_key, [])
    seen, uniq = set(), []
    for m in sorted(out, key=lambda m: m.get("decisionDate", "")):
        if m.get("decisionDate") and m["decisionDate"] not in seen:
            seen.add(m["decisionDate"]); uniq.append(m)
    return uniq


def utc(d, hh, mm=0):
    return dt.datetime(d.year, d.month, d.day, hh, mm, tzinfo=dt.timezone.utc)


# ------------------------------------------------------------------ olay dedektörleri
def ev_tuik(now):
    """TÜİK günü → 1-2 olay: her ay 'enflasyon + kira tavanı'; Ekim verisinde ayrıca '<yıl> yeniden değerleme
    oranı', Haziran/Aralık verisinde ayrıca 'emekli zammı' (yılın en büyük iki sorgusu ayrı video hak ediyor)."""
    tufe = load("tufe-aylik.json").get("months") or []
    if len(tufe) < 2:
        return []
    m0, m1 = tufe[0], tufe[1]
    y, mo = map(int, m0["ay"].split("-"))
    covers = f"{AYLAR[mo - 1]} {y}"
    rel = None
    for p in sorted(glob.glob(os.path.join(DATA, "tuik-enflasyon-*.json"))):
        for r in (load(os.path.basename(p)).get("releases") or []):
            if r.get("covers") == covers:
                rel = dt.date.fromisoformat(r["date"])
    if rel is None:
        rel = dt.date(y + (mo == 12), 1 if mo == 12 else mo + 1, 3)
        while rel.weekday() >= 5:   # hafta sonuysa ilk iş günü (src/data/tuik.ts ile aynı kural)
            rel += dt.timedelta(days=1)
    when = utc(rel, 7)   # 10:00 TSİ
    app = f"{AYLAR[rel.month - 1]} {rel.year}"   # kira tavanı uygulama ayıyla anılır
    tufe_line = (f"TÜİK {covers} enflasyonu ({rel:%d.%m.%Y} açıklandı): TÜFE aylık %{tr(m0['aylik'])}, "
                 f"yıllık %{tr(m0['yillik'])}. Bir önceki ay ({AYLAR[(mo - 2) % 12]}) yıllık enflasyon %{tr(m1['yillik'])} idi.")
    base = {"key": f"tuik:{m0['ay']}", "when": when, "prio": 1, "facts": [tufe_line], "must": [tr(m0["yillik"])],
            "link": "/enflasyon-hesaplama/", "topic": f"{covers} enflasyonu açıklandı", "pending": [], "wait_h": 2}
    kira_ok = False
    for p in sorted(glob.glob(os.path.join(DATA, "kira-artis-*.json")), reverse=True):
        k = load(os.path.basename(p))
        if k.get("guncelAy") == app and k.get("guncelOran") is not None:
            base["facts"].append(f"Kira artış tavanı ({app} döneminde yenilenen sözleşmeler, 12 aylık TÜFE ortalaması): "
                                 f"%{tr(k['guncelOran'])}.")
            base["must"].append(tr(k["guncelOran"]))
            base["link"] = "/kira-artis-orani-hesaplama/"
            base["topic"] += f" — {app} kira artış oranı belli oldu"
            kira_ok = True
            break
    if not kira_ok:
        base["pending"].append("kira tavanı")   # en fazla 2 saat bekle, sonra kirasız çık
    evs = [base]
    if mo == 10:   # Ekim verisi → yeniden değerleme oranı kesinleşir (Kasım'ın en büyük sorgusu)
        yd = load("yeniden-degerleme.json")
        hy = yd.get("hedefYil") or y + 1
        e = {"key": f"yd:{hy}", "when": when, "prio": 0, "link": "/yeniden-degerleme-orani/", "pending": [],
             "wait_h": 6, "topic": f"{hy} yeniden değerleme oranı belli oldu (MTV, harç ve ceza zammı)"}
        if yd.get("sonAy") == m0["ay"] and yd.get("onikiAyOrt") is not None:
            e["facts"] = [f"{hy} yeniden değerleme oranı kesinleşti: %{tr(yd['onikiAyOrt'])} (TÜİK Yİ-ÜFE 12 aylık ortalama, "
                          f"{rel:%d.%m.%Y}). MTV, harçlar ve birçok vergi/ceza tutarı {hy} yılında bu orana göre artar; "
                          f"Cumhurbaşkanı MTV ve harçlarda daha düşük bir oran belirleyebilir.", tufe_line]
            e["must"] = [tr(yd["onikiAyOrt"])]
            evs.append(e)
    if mo in (6, 12):   # Haziran/Aralık verisi → SSK/Bağ-Kur emekli zammı (6 aylık TÜFE farkı)
        want = [f"{y}-{x:02d}" for x in range(mo - 5, mo + 1)]
        by = {r["ay"]: r for r in tufe}
        if all(a in by for a in want):
            cum = 1.0
            for a in want:
                cum *= 1 + float(by[a]["aylik"]) / 100
            zy, zm = (y + 1, "Ocak") if mo == 12 else (y, "Temmuz")
            evs.append({"key": f"emekli:{zy}-{zm}", "when": when, "prio": 0, "link": "/emekli-zammi-hesaplama/",
                        "pending": [], "topic": f"SSK ve Bağ-Kur emekli zammı {zm} {zy} belli oldu",
                        "facts": [f"SSK ve Bağ-Kur emeklilerinin {zm} {zy} zammı (son 6 ayın enflasyon farkı, TÜİK "
                                  f"{rel:%d.%m.%Y}): %{tr((cum - 1) * 100)}.", tufe_line],
                        "must": [tr((cum - 1) * 100)]})
    return evs


def _next_range(ms, after):
    nxt = next((m for m in ms if m["decisionDate"] > after), None)
    return f"{nxt['range']} {nxt['decisionDate'][:4]}" if nxt else ""


def ev_tcmb(now):
    ms = meetings("tcmb")
    done = [m for m in ms if (m.get("result") or {}).get("rate") is not None]
    if not done:
        return None
    m = done[-1]; r = m["result"]
    d = dt.date.fromisoformat(m["decisionDate"])
    prev = r.get("prev")
    if prev is None and len(done) > 1:
        prev = done[-2]["result"].get("rate")
    word = {"cut": "indirim", "hike": "artırım", "hold": "değişiklik yok"}.get(r.get("decision"), "")
    bp = abs(int(r.get("bp") or 0))
    facts = [f"TCMB Para Politikası Kurulu {m['range']} {d.year} kararı: politika faizi (1 hafta vadeli repo) "
             + (f"önceki %{tr(prev)} → yeni %{tr(r['rate'])}" if prev is not None else f"%{tr(r['rate'])}")
             + (f" ({bp} baz puan {word})." if bp else " (değişiklik yok, sabit).")]
    if r.get("lending") is not None and r.get("borrowing") is not None:
        facts.append(f"Gecelik borç verme faizi %{tr(r['lending'])}, gecelik borçlanma faizi %{tr(r['borrowing'])}.")
    nr = _next_range(ms, m["decisionDate"])
    if nr:
        facts.append(f"Sıradaki PPK toplantısı: {nr}.")
    return {"key": f"tcmb:{m['decisionDate']}", "when": utc(d, 11), "topic": f"TCMB faiz kararı açıklandı ({m['range']} {d.year})",
            "facts": facts, "must": [tr(r["rate"])], "link": "/tcmb-faiz-takvimi/", "pending": []}


def ev_fed(now):
    ms = meetings("fomc", "meetings2027")
    done = [m for m in ms if (m.get("result") or {}).get("upper") is not None]
    if not done:
        return None
    m = done[-1]; r = m["result"]
    d = dt.date.fromisoformat(m["decisionDate"])
    hh = int((m.get("tsiTime") or "21:00")[:2]) - 3
    p = done[-2]["result"] if len(done) > 1 else None
    word = {"cut": "indirim", "hike": "artırım", "hold": "değişiklik yok"}.get(r.get("decision"), "")
    bp = abs(int(r.get("bp") or 0))
    facts = [f"Fed (FOMC) {m['range']} {d.year} toplantısı kararı: politika faizi aralığı %{tr(r['lower'])}–%{tr(r['upper'])}"
             + (f" (önceki %{tr(p['lower'])}–%{tr(p['upper'])})" if p else "")
             + (f"; {bp} baz puan {word}." if bp else "; değişiklik yok, sabit tutuldu.")]
    nr = _next_range(ms, m["decisionDate"])
    if nr:
        facts.append(f"Sıradaki Fed toplantısı: {nr}.")
    return {"key": f"fed:{m['decisionDate']}", "when": utc(d, hh), "topic": f"Fed faiz kararı açıklandı ({m['range']} {d.year})",
            "facts": facts, "must": [tr(r["upper"])], "link": "/fed-faiz-takvimi/", "pending": []}


def ev_asgari(now):
    a = load("asgari-ucret.json")
    y = a.get("yeni") or {}
    if not (y.get("aciklanma") and (y.get("net") or y.get("brut"))):
        return None
    if y.get("otomatik") and len(y.get("kaynak") or []) < 3:   # haberden tespit + az kaynak → videoya dayanak değil
        return None
    d = dt.date.fromisoformat(y["aciklanma"])
    net = float(y.get("net") or float(y["brut"]) * 0.85)
    brut = float(y.get("brut") or net / 0.85)
    g = a.get("guncel") or {}
    facts = [f"{y['yil']} asgari ücreti açıklandı ({d:%d.%m.%Y}): net {money(net)} TL, brüt {money(brut)} TL."]
    if g.get("net"):
        facts.append(f"{g.get('yil')} net asgari ücreti {money(g['net'])} TL idi; net artış %{tr((net / float(g['net']) - 1) * 100)}.")
    return {"key": f"asgari:{y['yil']}", "when": utc(d, 12), "topic": f"{y['yil']} asgari ücreti belli oldu",
            "facts": facts, "must": [thousands(net)], "link": "/asgari-ucret-hesaplama/", "pending": []}


DETECTORS = (ev_tuik, ev_tcmb, ev_fed, ev_asgari)


# ------------------------------------------------------------------ durum + çalıştırma
def load_state():
    try:
        return json.load(open(STATE, encoding="utf-8"))
    except Exception:
        return {}


def save_state(st):
    os.makedirs(LOGS, exist_ok=True)
    tmp = STATE + ".tmp"
    json.dump(st, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(tmp, STATE)


def candidates(now, st, ignore_state=False):
    found = []
    for det in DETECTORS:
        try:
            r = det(now)
        except Exception as ex:
            print(f"[event-short] {det.__name__} okunamadı: {type(ex).__name__}: {str(ex)[:120]}")
            continue
        found += r if isinstance(r, list) else ([r] if r else [])
    # Tazelik = takvim saati ile verinin İLK görüldüğü anın geç olanı. Neden: TÜİK takviminde tarih yoksa (ör. Aralık
    # verisi Ocak'ta) ayın 3'ü varsayılır; açıklama 5'inde gelirse olay "36 saatten eski" sayılıp en büyük video
    # (Ocak emekli zammı) kaçardı. İlk kurulumda (durum dosyası boş) o an var olan olaylar video OLMAZ (geriye dönük yok).
    seen = st.setdefault("_seen", {})
    boot = not seen and not [k for k in st if not k.startswith("_")]
    out = []
    for e in found:
        first = seen.get(e["key"])
        if first is None:
            first = seen[e["key"]] = now.isoformat(timespec="seconds")
            if boot:
                st[e["key"]] = {"status": "skip", "ts": first, "note": "ilk kurulumda zaten vardı"}
        eff = max(e["when"], dt.datetime.fromisoformat(first))
        age_h = (now - eff).total_seconds() / 3600
        rec = st.get(e["key"], {})
        e["age_h"] = age_h
        if ignore_state:
            out.append(e); continue
        if age_h < 0 or age_h > FRESH_H:
            continue
        if rec.get("status") in ("done", "skip", "onayda") or rec.get("attempts", 0) >= MAX_ATTEMPTS:
            continue
        if e["pending"] and age_h < e.get("wait_h", 0):
            print(f"[event-short] {e['key']}: bekleniyor ({', '.join(e['pending'])} henüz gelmedi, {age_h:.1f} sa)")
            continue
        out.append(e)
    return sorted(out, key=lambda e: (e["when"], e.get("prio", 1)))


def kart_dene(e, st, now):
    """TÜİK enflasyon günü: önce LLM'SİZ açıklama kartı (scripts/anim/aciklama_karti.py; biçim kataloğu #9).
    3 Kasım'da LLM kotası dolunca enflasyon günü videosuz geçmişti. Kart yalnız veri dosyalarından kurulur
    (enflasyon + Ocak 2027 emekli zammı tablosu). Başarısızsa None döner → eski LLM hattı denenir."""
    if not e["key"].startswith("tuik:") or st.get(e["key"], {}).get("kart") == "denendi" or "--dry" in sys.argv:
        return None
    rec = st.setdefault(e["key"], {})
    rec["kart"] = "denendi"; save_state(st)
    print(f"[event-short] {e['key']} → LLM'siz açıklama kartı deneniyor")
    try:
        p = subprocess.run([sys.executable, os.path.join(REPO, "scripts", "anim", "aciklama_karti.py")], cwd=REPO,
                           capture_output=True, text=True, timeout=3000)
    except subprocess.TimeoutExpired:
        print("[event-short] kart: zaman aşımı → LLM hattı"); return None
    slug = next((ln.split()[1] for ln in (p.stdout or "").splitlines() if ln.startswith("RENDER_OK ")), "")
    if p.returncode != 0 or not slug:
        print("[event-short] kart başarısız → LLM hattı:", (p.stdout or "")[-300:], (p.stderr or "")[-300:]); return None
    title = json.load(open(os.path.join(REPO, "public", "social", f"short-{slug}.json"), encoding="utf-8")).get("title", e["topic"])
    if "#Shorts" not in title:
        title += " #Shorts"
    gun = (now + dt.timedelta(hours=3)).date().isoformat()
    k = subprocess.run([QPY, os.path.join(REPO, "scripts", "anim", "kuyruk.py"), "ekle", slug, "--title", title,
                        "--style", "hikaye", "--format", "para_hikayesi", "--tarih", gun], cwd=REPO, capture_output=True, text=True)
    print(k.stdout.strip(), k.stderr[-300:])
    m = re.search(r"eklendi:\s*(\d+)", k.stdout or "")
    oto = os.path.join("/root/parafomo-data", "onay", "oto.json")
    if m and os.path.exists(oto) and "onaylandı" in (k.stdout or ""):   # otomatik dönem: bekletmeden yayınla
        y = subprocess.run([QPY, os.path.join(REPO, "scripts", "anim", "kuyruk.py"), "yayinla", "--no", m.group(1)],
                           cwd=REPO, capture_output=True, text=True, timeout=3600)
        print(y.stdout[-600:], y.stderr[-300:])
        rec.update({"status": "done" if "✅" in (y.stdout or "") else "onayda", "slug": slug, "topic": title, "yol": "kart"})
    else:
        rec.update({"status": "onayda", "slug": slug, "topic": title, "yol": "kart"})
    rec.pop("error", None); save_state(st)
    print(f"[event-short] {e['key']}: açıklama kartı → {slug} ({rec['status']})")
    return 0


def llm_engeli():
    """scripts/lib/llm.py sert limit (weekly/session) bitiş zamanı ya da None. Okunamazsa None (eski davranış)."""
    try:
        sys.path.insert(0, os.path.join(REPO, "scripts", "lib"))
        import llm
        return llm.blocked_until()
    except Exception:
        return None


LIMIT_RE = re.compile(r"\b(weekly_limit|session_limit)\b")


def limit_bekle(e, rec, st, neden):
    """LLM limiti: denemeyi harcamadan 'limit_bekliyor' bırak (olay taze kaldıkça sonraki çağrı yeniden dener)."""
    rec["status"] = "limit_bekliyor"
    rec["error"] = neden[-300:]
    save_state(st)
    print(f"[event-short] {e['key']}: {neden[:160]} — deneme harcanmadı "
          f"({rec.get('attempts', 0)}/{MAX_ATTEMPTS}), sonraki çağrıda yeniden")
    return 0


def run(e, st, now):
    k = kart_dene(e, st, now)
    if k is not None:
        return k
    until = llm_engeli()
    if until:   # 3 Kasım: limit dolu iken iki deneme 15 dk'da yandı → olay kalıcı 'failed' oldu
        return limit_bekle(e, st.setdefault(e["key"], {}), st, f"LLM limiti {until:%Y-%m-%d %H:%M} UTC'ye kadar dolu")
    facts = " ".join(e["facts"])
    cmd = ["bash", os.path.join(REPO, "scripts", "viral-daily.sh"), "--format", "event_result",
           "--topic", e["topic"], "--facts", facts, "--must", "|".join(e["must"]), "--link", e["link"]]
    if ONAY_MODU:
        cmd.append("--render-only")
    rec = st.setdefault(e["key"], {})
    rec["attempts"] = rec.get("attempts", 0) + 1
    rec["ts"] = now.isoformat(timespec="seconds")
    save_state(st)
    print(f"[event-short] {e['key']} → video üretiliyor: {e['topic']} | zorunlu: {e['must']} | link {e['link']}")
    try:
        p = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, timeout=2400)
    except subprocess.TimeoutExpired:
        rec.update({"status": "failed", "error": "viral-daily.sh 40 dk'da bitmedi (zaman aşımı)"})
        save_state(st)
        print(f"[event-short] {e['key']}: ZAMAN AŞIMI (deneme {rec['attempts']}/{MAX_ATTEMPTS})")
        return 2
    tail = (p.stdout or "")[-1500:]
    print(tail)
    if p.returncode != 0:
        print((p.stderr or "")[-800:])
        lm = LIMIT_RE.search((p.stdout or "") + (p.stderr or ""))
        if lm and rec.get("limit_tekrar", 0) < LIMIT_TEKRAR:   # kota hatası içerik hatası değil → deneme geri
            rec["attempts"] = max(0, rec["attempts"] - 1)
            rec["limit_tekrar"] = rec.get("limit_tekrar", 0) + 1
            return limit_bekle(e, rec, st, f"LLM limiti ({lm.group(1)}) — viral-daily.sh başarısız")
        rec["status"] = "failed"
        rec["error"] = ((p.stderr or "") + tail)[-300:]
        save_state(st)
        print(f"[event-short] {e['key']}: BAŞARISIZ (deneme {rec['attempts']}/{MAX_ATTEMPTS})")
        return 2
    if ONAY_MODU:
        slug = next((ln.split()[1] for ln in tail.splitlines() if ln.startswith("RENDER_OK ")), "")
        if not slug:
            rec.update({"status": "failed", "error": "onay modu: RENDER_OK satırı yok"}); save_state(st); return 2
        title = e["topic"]
        try:
            title = json.load(open(os.path.join(REPO, "public", "social", f"short-{slug}.json"), encoding="utf-8")).get("title", title)
        except Exception:
            pass
        k = subprocess.run([QPY, os.path.join(REPO, "scripts", "anim", "kuyruk.py"), "ekle", slug, "--title", title,
                            "--style", "iso", "--format", "event_result"], cwd=REPO, capture_output=True, text=True)
        print(k.stdout.strip(), k.stderr[-300:])
        m = re.search(r"eklendi:\s*(\d+)", k.stdout or "")
        oto = os.path.join("/root/parafomo-data", "onay", "oto.json")
        if m and os.path.exists(oto) and "onaylandı" in (k.stdout or ""):   # otomatik hafta: bekletmeden yayınla
            y = subprocess.run([QPY, os.path.join(REPO, "scripts", "anim", "kuyruk.py"), "yayinla", "--no", m.group(1)],
                               cwd=REPO, capture_output=True, text=True, timeout=3600)
            print(y.stdout[-600:], y.stderr[-300:])
            rec.update({"status": "done" if "✅" in (y.stdout or "") else "onayda", "slug": slug, "topic": e["topic"]})
            rec.pop("error", None); save_state(st)
            return 0
        rec.update({"status": "onayda", "slug": slug, "topic": e["topic"]})
        rec.pop("error", None); save_state(st)
        print(f"[event-short] {e['key']}: üretildi, Kaan'ın onayını bekliyor (kuyruk) → {slug}")
        return 0
    url = ""
    for ln in tail.splitlines():
        if "Tamamlandı:" in ln and "→" in ln:
            url = ln.rsplit("→", 1)[1].strip()
    if not url:   # hat bitti ama YouTube'a yüklenmedi (kota/ağ) → başarı sayma, bir kez daha denensin
        rec.update({"status": "failed", "error": "YouTube URL yok — yükleme başarısız olabilir (logs/event-short.log)"})
        save_state(st)
        print(f"[event-short] {e['key']}: YouTube'a yüklenmedi (deneme {rec['attempts']}/{MAX_ATTEMPTS})")
        return 2
    rec.update({"status": "done", "youtube_url": url, "topic": e["topic"]})
    rec.pop("error", None)
    save_state(st)
    print(f"[event-short] {e['key']}: yayınlandı {url}")
    return 0


def main(argv):
    dry = "--dry" in argv
    now = dt.datetime.now(dt.timezone.utc)
    if "--now" in argv:
        now = dt.datetime.fromisoformat(argv[argv.index("--now") + 1]).replace(tzinfo=dt.timezone.utc)
    os.makedirs(LOGS, exist_ok=True)
    lockf = open(LOCK, "w")
    try:
        fcntl.flock(lockf, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("[event-short] başka bir event-short çalışıyor — çıkış")
        return 0
    st = load_state()
    before = json.dumps(st, sort_keys=True)
    cands = candidates(now, st, ignore_state="--all" in argv)
    if not dry and json.dumps(st, sort_keys=True) != before:
        save_state(st)
    if dry:
        if not cands:
            print("[event-short] üretilecek taze olay yok")
        for e in cands:
            print(f"- {e['key']} · {e['age_h']:.1f} sa önce · {e['topic']}\n  olgular: {' '.join(e['facts'])}\n"
                  f"  zorunlu: {e['must']} · link {e['link']}" + (f" · eksik: {e['pending']}" if e['pending'] else ""))
        gunduz_hikaye(now, st, dry=True)
        return 0
    rc = olay_videosu(cands, st, now)
    gunduz_hikaye(now, st)
    return rc


def panel_acik(anahtar):
    try:
        return bool(json.load(open(KONTROL, encoding="utf-8")).get(anahtar, True))
    except Exception:
        return True


def gunduz_hikaye(now, st, dry=False):
    """Resmî veri yeni geldiyse Para hikâyesini gündüz, arka planda başlat (bkz. modül notu). Hata hattı bozmaz."""
    try:
        if not dry and not (GUNDUZ_UTC[0] <= now.hour < GUNDUZ_UTC[1]):
            return
        hu = os.path.join(REPO, "scripts", "anim", "hikaye_uret.py")
        py = VPY if os.path.exists(VPY) else sys.executable
        p = subprocess.run([py, hu, "--sadece-yeni-veri", "--yokla"], cwd=REPO, capture_output=True, text=True, timeout=120)
        satir = next((ln for ln in (p.stdout or "").splitlines() if ln.startswith("YENI_VERI")), "")
        if not satir.startswith("YENI_VERI "):
            if p.returncode != 0 or not satir:
                print("[event-short] gündüz hikâyesi yoklanamadı:", ((p.stderr or "") + (p.stdout or ""))[-300:])
            elif dry:
                print("[event-short] gündüz hikâyesi: yeni resmî veri yok")
            return
        y = json.loads(satir.split(" ", 1)[1])
        key = f"hikaye:{y['paket']}:{y['olay']}"
        rec = st.get("_gunduz_hikaye", {}).get(key, {})   # '_' alanı: brief/health olay listesine karışmaz
        if dry:
            print(f"[event-short] gündüz hikâyesi: {key} üretilirdi (deneme {rec.get('attempts', 0)}/{GUNDUZ_DENEME})")
            return
        if rec.get("attempts", 0) >= GUNDUZ_DENEME:
            return   # sessiz: gece 00:40 hattı yine dener
        if not (panel_acik("video_uretim") and panel_acik("hikaye_uretim")):
            print(f"[event-short] {key}: panelde video/hikâye üretimi kapalı — gündüz hikâyesi başlatılmadı")
            return
        until = llm_engeli()
        if until:
            print(f"[event-short] {key}: LLM limiti {until:%H:%M} UTC'ye kadar — gündüz hikâyesi başlatılmadı")
            return
        kilit = os.path.join(LOGS, "hikaye-gunduz.lock")
        with open(kilit, "w") as kf:   # önceki gündüz üretimi sürüyorsa ikincisini başlatma (deneme de harcanmaz)
            try:
                fcntl.flock(kf, fcntl.LOCK_EX | fcntl.LOCK_NB)
                fcntl.flock(kf, fcntl.LOCK_UN)
            except BlockingIOError:
                print(f"[event-short] {key}: gündüz hikâyesi zaten üretiliyor")
                return
        rec["attempts"] = rec.get("attempts", 0) + 1
        rec["ts"] = now.isoformat(timespec="seconds")
        st.setdefault("_gunduz_hikaye", {})[key] = rec
        save_state(st)
        log = open(os.path.join(LOGS, "hikaye-gunduz.log"), "a")
        log.write(f"\n[{now:%Y-%m-%d %H:%M} UTC] {key} deneme {rec['attempts']}/{GUNDUZ_DENEME}\n")
        log.flush()
        # flock -n: kilidi ÇOCUK tutar (event-short kendi kilidini bırakıp çıkar; render saatler sürebilir)
        subprocess.Popen(["flock", "-n", kilit, py, hu, "--kuyruk", "--sadece-yeni-veri"], cwd=REPO,
                         stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
        print(f"[event-short] {key}: resmî veri yeni → gündüz Para hikâyesi arka planda başladı (logs/hikaye-gunduz.log)")
    except Exception as ex:
        print(f"[event-short] gündüz hikâyesi atlandı: {type(ex).__name__}: {str(ex)[:200]}")


def olay_videosu(cands, st, now):
    if not cands:
        return 0
    if not (WINDOW_UTC[0] <= now.hour < WINDOW_UTC[1]):
        print(f"[event-short] {cands[0]['key']} hazır ama saat {now:%H:%M} UTC — sabaha bırakıldı")
        return 0
    # iki olay videosu arası ≥ GAP_H: aynı gün art arda iki video birbirinin akış dağıtımını yiyor (V2, 10-15)
    last = max((v.get("ts", "") for k, v in st.items() if not k.startswith("_") and v.get("status") == "done"), default="")
    if last:
        gap = (now - dt.datetime.fromisoformat(last)).total_seconds() / 3600
        if gap < GAP_H:
            print(f"[event-short] {cands[0]['key']} hazır ama son olay videosu {gap:.1f} sa önce — {GAP_H} sa aralık bekleniyor")
            return 0
    return run(cands[0], st, now)


if __name__ == "__main__":
    # YAYIN DURDURMA BAYRAĞI (Kaan 2026-10-30): dosya varsa hiçbir şey yayınlanmaz (--dry serbest)
    import os as _os, sys as _sys
    # Kaan 2026-10-31: olay videosu YİNE üretilir ama yayınlanmaz → onay kuyruğuna "bekliyor" (kuyruk.py), Kaan onaylayınca çıkar.
    if _os.path.exists("/root/parafomo-data/PUBLISH_PAUSED") and "--dry" not in _sys.argv and _os.environ.get("ONAYLI_YAYIN") != "1":
        ONAY_MODU = True
        print("[event-short] PUBLISH_PAUSED var → onay modu: video üretilir, kuyruğa 'bekliyor' yazılır, yayın yok.")
    sys.exit(main(sys.argv[1:]))
