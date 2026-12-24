// "Ne zaman yatar?" — ödeme ve son gün takvimi (Marka 2027). /odeme-takvimi/, ana sayfa ve .ics dosyaları buradan beslenir.
//
// KURALLARIN KAYNAĞI (kontrol 2026-12-24):
//  • Engelli/65 yaş, evde bakım, SED, doğum, koruyucu aile, Aile ve Gençlik Fonu: yasada gün yok. Beklenen gün, Aile Bakanlığı'nın
//    son 24 ayda "hesaplara yatırıldı" dediği günlerden (data/odeme-durum.json, scripts/watch/odeme_durum.py) çıkar.
//  • Memur maaşı ayın 15'i: 3472 s. Kanun md. 1. İşsizlik ödeneği ayın 5'i: 4447 s. Kanun md. 50.
//  • SSK 17–26, Bağ-Kur 25–28: SGK takvimi, tahsis numarasının son hanesi (data/emekli-memur.json → odemeGunleri).
//  • Memur emeklisi: ayın 1–5'i arası, peşin (kişiye göre; kesin gün SGK günlük ödeme sorgusunda).
//  • KYK burs/kredi 6–10: GSB, T.C. kimlik numarasının son hanesi (data/kyk-burs.json → odemeGunu).
//  • Enflasyon günleri src/data/tuik.ts; faiz kararları data/tcmb-2027.json; bayramlar data/emekli-memur.json (Diyanet).
//  • MTV Ocak ve Temmuz (197 s. K. md. 9), emlak vergisi Mart–Mayıs ve Kasım (1319 s. K. md. 30), kira geliri beyannamesi Mart
//    (GVK md. 92); son gün hafta sonuna gelirse ilk iş günü (VUK md. 18).
import durum from '../../data/odeme-durum.json';
import em from '../../data/emekli-memur.json';
import tcmb from '../../data/tcmb-2027.json';
import { releaseOf } from './tuik';
import { TAHMIN_VAR, ZAM_KESIN, kisaTutar, tutar, type GrupId } from './tutarlar';

export const AYLAR = ['Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran', 'Temmuz', 'Ağustos', 'Eylül', 'Ekim', 'Kasım', 'Aralık'];
export const GUN_KISA = ['Paz', 'Pzt', 'Sal', 'Çar', 'Per', 'Cum', 'Cmt'];   // "Paz" yalnız Pazar (Pazartesi = Pzt)
export const GUNLER = ['Pazar', 'Pazartesi', 'Salı', 'Çarşamba', 'Perşembe', 'Cuma', 'Cumartesi'];
type Yatis = { tarih: string; url: string };
const D = durum.odemeler as Record<string, Record<string, Yatis>>;

const iki = (n: number) => String(n).padStart(2, '0');
const gunSay = (y: number, m: number) => new Date(Date.UTC(y, m, 0)).getUTCDate();
export const iso = (y: number, m: number, g: number) => `${y}-${iki(m)}-${iki(Math.min(g, gunSay(y, m)))}`;
export const haftaGunu = (t: string) => new Date(t + 'T12:00:00Z').getUTCDay();
const isGunu = (t: string) => { const d = new Date(t + 'T12:00:00Z'); while (d.getUTCDay() % 6 === 0) d.setUTCDate(d.getUTCDate() + 1); return d.toISOString().slice(0, 10); };
export const gunAy = (t: string, yil = false) => `${+t.slice(8)} ${AYLAR[+t.slice(5, 7) - 1]}${yil ? ' ' + t.slice(0, 4) : ''}`;

// ── Düzenli ödemeler ────────────────────────────────────────────────────────────────────────────────
export type Odeme = {
  id: string; ad: string; kisa: string; grup: GrupId; href: string; gun: [number, number];   // [ilk, son] ayın günü
  kural: string; tutarId?: string; gecikme?: 0 | 1; hane?: [number[], number][]; haneAd?: string; izlenir?: boolean; kaynak: string;
  tutarMetin?: (zamli: boolean) => string;
};
/** Bakanlığın duyurduğu günlerden beklenen aralık: son 12 ayın en sık günü (tek gün) ya da en erken–en geç. */
const gecmisGunler = (id: string, n = 12) => Object.values(D[id] ?? {}).map((x) => +x.tarih.slice(8)).slice(0, n);
const enSik = (a: number[]) => { const s = new Map<number, number>(); a.forEach((g) => s.set(g, (s.get(g) ?? 0) + 1)); return [...s].sort((x, y) => y[1] - x[1])[0]; };
export const duzen = (id: string) => { const g = gecmisGunler(id); const [gun, kez] = enSik(g) ?? [0, 0]; return { gun, kez, toplam: g.length, en: Math.min(...g), son: Math.max(...g) }; };
const ASHB = 'Aile ve Sosyal Hizmetler Bakanlığı duyuruları';

export const ODEMELER: Odeme[] = [
  { id: 'memur-emeklisi', ad: 'Memur emeklisi aylığı', kisa: 'Memur emeklisi', grup: 'emekli', href: '/emekli-zammi-hesaplama/', gun: [1, 5], kural: 'Ayın 1’i ile 5’i arasında, peşin', kaynak: 'SGK (4/c); kesin gün e-Devlet’te' },
  { id: 'engelli', ad: 'Engelli ve 65 yaş aylığı', kisa: 'Engelli ve 65 yaş', grup: 'destek', href: '/engelli-maasi/', gun: [duzen('engelli').gun, duzen('engelli').gun], kural: 'Ayın ilk günlerinde', tutarMetin: (z) => `${kisaTutar('engelli-40', z)} – ${kisaTutar('engelli-70', z).replace('≈ ', '')}`, gecikme: 1, izlenir: true, kaynak: ASHB },
  { id: 'issizlik', ad: 'İşsizlik maaşı', kisa: 'İşsizlik maaşı', grup: 'calisan', href: '/issizlik-maasi-hesaplama/', gun: [5, 5], kural: 'Her ayın 5’i', kaynak: '4447 sayılı Kanun md. 50' },
  { id: 'kyk', ad: 'KYK burs ve kredi', kisa: 'KYK burs', grup: 'ogrenci', href: '/kyk-burs-miktari/', gun: [6, 10], kural: 'T.C. kimlik no’nun son hanesine göre', tutarId: 'kyk', hane: [[[0], 6], [[2], 7], [[4], 8], [[6], 9], [[8], 10]], haneAd: 'T.C. kimlik no son hanesi', kaynak: 'Gençlik ve Spor Bakanlığı' },
  { id: 'memur', ad: 'Memur maaşı', kisa: 'Memur maaşı', grup: 'memur', href: '/memur-zammi-hesaplama/', gun: [15, 15], kural: 'Her ayın 15’i', tutarMetin: (z) => `öğretmen ${kisaTutar('ogretmen', z)}`, kaynak: '3472 sayılı Kanun md. 1' },
  { id: 'evde-bakim', ad: 'Evde bakım maaşı', kisa: 'Evde bakım', grup: 'destek', href: '/evde-bakim-maasi/', gun: [duzen('evde-bakim').gun, duzen('evde-bakim').gun], kural: 'Her ayın 15’i', tutarId: 'evde-bakim', gecikme: 1, izlenir: true, kaynak: ASHB },
  { id: 'sed', ad: 'SED yardımı', kisa: 'SED', grup: 'destek', href: '/sed-yardimi/', gun: [duzen('sed').gun, duzen('sed').gun], kural: 'Ayın ortasında', tutarMetin: (z) => `1–8. sınıf ${kisaTutar('sed', z)}`, izlenir: true, kaynak: ASHB },
  { id: 'koruyucu-aile', ad: 'Koruyucu aile ödemesi', kisa: 'Koruyucu aile', grup: 'destek', href: '/sed-yardimi/', gun: [16, 16], kural: 'Ayın ortasında', izlenir: true, kaynak: ASHB },
  { id: 'ssk', ad: 'SSK emekli aylığı', kisa: 'SSK emeklisi', grup: 'emekli', href: '/en-dusuk-emekli-maasi/#odeme-gunleri', gun: [17, 26], kural: 'Tahsis numarasının son hanesine göre', tutarMetin: () => `en az ${kisaTutar('en-dusuk-emekli', false)}`, hane: (em.odemeGunleri.ssk as [number, number][]).map(([h, g]) => [[h], g]), haneAd: 'Tahsis no son hanesi', kaynak: 'SGK ödeme takvimi' },
  { id: 'genclik-fonu', ad: 'Evlilik kredisi (Aile ve Gençlik Fonu)', kisa: 'Evlilik kredisi', grup: 'destek', href: '/blog/evlilik-kredisi-2026-sartlar-tutar-geri-odeme/', gun: [21, 21], kural: 'Ayın 21’inde', izlenir: true, kaynak: ASHB },
  { id: 'bagkur', ad: 'Bağ-Kur emekli aylığı', kisa: 'Bağ-Kur emeklisi', grup: 'emekli', href: '/en-dusuk-emekli-maasi/#odeme-gunleri', gun: [25, 28], kural: 'Tahsis numarasının son hanesine göre', tutarMetin: () => `en az ${kisaTutar('en-dusuk-emekli', false)}`, hane: em.odemeGunleri.bagkur as [number[], number][], haneAd: 'Tahsis no son hanesi', kaynak: 'SGK ödeme takvimi' },
  { id: 'dogum', ad: 'Doğum yardımı', kisa: 'Doğum yardımı', grup: 'destek', href: '/dogum-yardimi/', gun: [duzen('dogum').en, duzen('dogum').son], kural: 'Ayın son haftası', tutarMetin: () => `${kisaTutar('dogum-2', false)} – ${kisaTutar('dogum-3', false)}`, izlenir: true, kaynak: ASHB },
];
/** Aylık hatırlatma günü: tek gün belliyse o; aralıkta (doğum) haftanın başı. */
export const hatirlatmaGunu = (o: Odeme) => (o.id === 'dogum' ? 25 : o.gun[0]);
const OM = new Map(ODEMELER.map((o) => [o.id, o]));
export const odeme = (id: string) => OM.get(id)!;

// ── Takvim olayları ─────────────────────────────────────────────────────────────────────────────────
export type Olay = {
  id: string; ad: string; kisa: string; grup: GrupId | 'herkes'; bas: string; bit: string; tur: 'odeme' | 'rakam' | 'songun' | 'bayram';
  href: string; not?: string; tutar?: string; tahmini?: boolean; yatti?: Yatis; izlenir?: boolean;
};

/** Bir ayın düzenli ödemeleri; Bakanlık duyurduysa gerçek gün, yoksa beklenen gün. */
const odemeOlaylari = (y: number, m: number): Olay[] => {
  const ay = `${y}-${iki(m)}`;
  return ODEMELER.map((o) => {
    const yatti = D[o.id]?.[ay];
    const [g1, g2] = o.gun;
    const bas = yatti?.tarih ?? iso(y, m, g1), bit = yatti?.tarih ?? iso(y, m, g2);
    // Ocak zammı: SSK/Bağ-Kur/memur Ocak ödemesinde; engelli ve evde bakım bir ay sonra (2026'da Şubat ve Ağustos'ta yansıdı)
    const zamli = TAHMIN_VAR && (y > 2027 || (y === 2027 && m >= 1 + (o.gecikme ?? 0)));
    return {
      id: `${o.id}-${ay}`, ad: o.ad, kisa: o.kisa, grup: o.grup, bas, bit, tur: 'odeme' as const, href: o.href,
      not: o.kural, tutar: o.tutarMetin ? o.tutarMetin(zamli) : o.tutarId ? kisaTutar(o.tutarId, zamli) : undefined, yatti, izlenir: o.izlenir,
    };
  });
};

const rakam = (ay: string): Olay => {      // ay = verinin ait olduğu ay ('2026-12')
  const r = releaseOf(ay), m = +ay.slice(5);
  const zam = m === 12 || m === 6;
  return {
    id: `tufe-${ay}`, kisa: zam ? 'Zam oranı açıklanıyor' : 'Kira tavanı yenileniyor', grup: 'herkes', bas: r.date, bit: r.date, tur: 'rakam', tahmini: r.tahmini,
    ad: zam ? 'Emekli ve memur zammı kesinleşiyor' : `${AYLAR[m - 1]} enflasyonu ve yeni kira tavanı`,
    not: `${AYLAR[m - 1]} enflasyonu açıklanır, saat 10.00`, href: zam ? '/emekli-zammi-hesaplama/' : '/kira-artis-orani-hesaplama/',
  };
};

const SABIT: Olay[] = [
  { id: 'asgari-2027', ad: 'Yeni asgari ücret yürürlükte', kisa: 'Yeni asgari ücret', grup: 'calisan', bas: '2027-01-01', bit: '2027-01-01', tur: 'rakam', href: '/asgari-ucret-hesaplama/', tutar: tutar('asgari')?.yeni ?? tutar('asgari')?.bugun, not: 'Ocak ayı ücretinden başlar' },
  { id: 'mtv-1', ad: 'MTV 1. taksit son gün', kisa: 'MTV son gün', grup: 'ev-arac', bas: isGunu('2027-01-31'), bit: isGunu('2027-01-31'), tur: 'songun', href: '/mtv-hesaplama/', not: '31 Ocak Pazar; süre ilk iş gününe uzar' },
  { id: 'kira-beyan', ad: 'Kira geliri beyannamesi başlıyor', kisa: 'Kira beyannamesi', grup: 'ev-arac', bas: '2027-03-01', bit: isGunu('2027-03-31'), tur: 'songun', href: '/gelir-vergisi-hesaplama/', not: 'Son gün 31 Mart; 1. taksit de aynı gün' },
  { id: 'ramazan', ad: 'Ramazan Bayramı', kisa: 'Ramazan Bayramı', grup: 'herkes', bas: em.bayramlar2027.ramazan.baslangic, bit: em.bayramlar2027.ramazan.bitis, tur: 'bayram', href: '/bayram-ikramiyesi/', not: 'Emekli bayram ikramiyesi bayramdan önce yatar' },
  { id: 'kurban', ad: 'Kurban Bayramı', kisa: 'Kurban Bayramı', grup: 'herkes', bas: em.bayramlar2027.kurban.baslangic, bit: em.bayramlar2027.kurban.bitis, tur: 'bayram', href: '/bayram-ikramiyesi/', not: 'Emekli bayram ikramiyesi bayramdan önce yatar' },
  { id: 'emlak-1', ad: 'Emlak vergisi 1. taksit son gün', kisa: 'Emlak vergisi son gün', grup: 'ev-arac', bas: isGunu('2027-05-31'), bit: isGunu('2027-05-31'), tur: 'songun', href: '/emlak-vergisi-hesaplama/' },
  { id: 'mtv-2', ad: 'MTV 2. taksit son gün', kisa: 'MTV son gün', grup: 'ev-arac', bas: isGunu('2027-07-31'), bit: isGunu('2027-07-31'), tur: 'songun', href: '/mtv-hesaplama/', not: '31 Temmuz Cumartesi; süre ilk iş gününe uzar' },
  { id: 'emlak-2', ad: 'Emlak vergisi 2. taksit son gün', kisa: 'Emlak vergisi son gün', grup: 'ev-arac', bas: isGunu('2027-11-30'), bit: isGunu('2027-11-30'), tur: 'songun', href: '/emlak-vergisi-hesaplama/' },
];
const FAIZ: Olay[] = (tcmb.meetings as { decisionDate: string }[]).map((t) => ({ id: `ppk-${t.decisionDate}`, ad: 'Merkez Bankası faiz kararı', kisa: 'Faiz kararı', grup: 'herkes', bas: t.decisionDate, bit: t.decisionDate, tur: 'rakam', href: '/tcmb-faiz-takvimi/', not: 'Saat 14.00' }));

export const ayOlaylari = (y: number, m: number): Olay[] => {
  const ay = `${y}-${iki(m)}`;
  const tuf = rakam(m === 1 ? `${y - 1}-12` : `${y}-${iki(m - 1)}`);
  return [...odemeOlaylari(y, m), tuf, ...SABIT.filter((s) => s.bas.startsWith(ay)), ...FAIZ.filter((s) => s.bas.startsWith(ay))]
    .sort((a, b) => a.bas.localeCompare(b.bas) || a.bit.localeCompare(b.bit) || a.ad.localeCompare(b.ad, 'tr'));
};

/** Aralık 2026'dan Aralık 2027'ye bütün aylar */
export const AYLIK = Array.from({ length: 13 }, (_, i) => { const y = i === 0 ? 2026 : 2027, m = i === 0 ? 12 : i; return { y, m, ay: `${y}-${iki(m)}`, ad: `${AYLAR[m - 1]} ${y}`, olaylar: ayOlaylari(y, m) }; });
export const TUM_OLAYLAR = AYLIK.flatMap((a) => a.olaylar);
export const YATIS_GECMISI = D;
export const DURUM_GUNCEL = (durum as { guncellenme?: string }).guncellenme;
export { ZAM_KESIN };
