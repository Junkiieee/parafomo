// "Ne kadar?" — sitedeki bütün ana tutarların TEK listesi (Marka 2027). Ana sayfa, /ne-kadar/ ve ödeme takvimi buradan beslenir.
// Rakam elle yazılmaz: hepsi data/*.json ve ortak zam modülünden (zam2027.ts) hesaplanır; ayrıntı sayfasıyla aynı formül.
//   bugun  = yürürlükteki tutar
//   yeni   = 1 Ocak 2027'den (ya da bir sonraki dönemden) geçerli tutar; durum 'tahmin' ise "≈" ile yazılır, 'kesin' ise açıklanmıştır
// Ocak'ta HMB katsayısı emekli-memur.json'a girince (em.donem ≠ PERIOD[0]) tahmin sütunu kendiliğinden boşalır, "bugün" yeni tutar olur.
import em from '../../data/emekli-memur.json';
import au from '../../data/asgari-ucret.json';
import sa from '../../data/sosyal-aylik-2026.json';
import ms from '../../data/meslek-maaslari.json';
import dy from '../../data/dogum-yardimi-2026.json';
import kyk from '../../data/kyk-burs.json';
import kira from '../../data/kira-artis-2026.json';
import yd from '../../data/yeniden-degerleme.json';
import kt from '../../data/kidem-tavan.json';
import { PERIOD, memurProj, sskProj, remaining, cumKnown } from './zam2027';

export type GrupId = 'emekli' | 'memur' | 'calisan' | 'destek' | 'ogrenci' | 'ev-arac';
export type Tutar = { id: string; ad: string; href: string; bugun: string; yeni?: string; durum?: 'tahmin' | 'kesin'; not?: string; yeniYok?: string; sayi?: number; sayiYeni?: number };
export type TutarGrubu = { id: GrupId; ad: string; kim: string; satirlar: Tutar[] };

const tl = (n: number, d = 0) => '₺' + n.toLocaleString('tr-TR', { minimumFractionDigits: d, maximumFractionDigits: d });
const yz = (n: number, d = 2) => '%' + n.toLocaleString('tr-TR', { minimumFractionDigits: d, maximumFractionDigits: d });

export const TAHMIN_VAR = PERIOD[0] === em.donem;      // yürürlükteki katsayı Temmuz 2026'nınki → Ocak tahmini gösterilir
export const ZAM_KESIN = remaining === 0;
const DURUM: 'tahmin' | 'kesin' = ZAM_KESIN ? 'kesin' : 'tahmin';
const Z = memurProj.zam;
const K = em.memurKatsayi.aylikKatsayi;

/** Memur katsayısına bağlı tutar: bugün + Ocak tahmini */
const katsayili = (t: number, d = 0) => ({ bugun: tl(t, d), sayi: t, ...(TAHMIN_VAR ? { yeni: tl(Math.round(t * (1 + Z))), sayiYeni: Math.round(t * (1 + Z)), durum: DURUM } : {}) });

// 2022 s. Kanun aylıkları — /engelli-maasi ile aynı kural: Y(G×K) + Y(%5 × Y(G×K)), kuruşa yuvarlanır
const sosyal = (g: number, k: number) => {
  const taban = Math.floor((g * Math.round(k * 1e6) + 5000) / 10000);
  return (taban + Math.floor((taban * sa.ekOdeme.oran + 50) / 100)) / 100;
};
const B = (sa.butce as Record<string, { agirEngelli: number; engelli: number }>)['2027'] ?? Object.values(sa.butce as object).at(-1);
const B26 = (sa.butce as Record<string, { agirEngelli: number; engelli: number }>)['2026'] ?? B;
const k27 = Math.round(Math.round(K * 1e6) * (1 + Z)) / 1e6;
const aylik2022 = (g26: number, g27: number) => {
  const t = sosyal(g26, K);
  return { bugun: tl(t), sayi: t, ...(TAHMIN_VAR ? { yeni: tl(sosyal(g27, k27)), sayiYeni: sosyal(g27, k27), durum: DURUM } : {}) };
};

// Asgari ücret: `yeni` açıklandıysa kesin
type AU = { yil: number; net?: number | null; brut?: number | null };
const auNet = (a: AU) => a.net ?? Math.round((a.brut ?? 0) * 85) / 100;
const auG = au.guncel as AU, auY = au.yeni as AU | null;
const duz = (n: number) => tl(n, Number.isInteger(n) ? 0 : 2);
const auSatir = (carp: number) => ({ bugun: carp === 1 ? duz(auNet(auG)) : tl(auNet(auG) * carp), sayi: auNet(auG) * carp, ...(auY ? { yeni: carp === 1 ? duz(auNet(auY)) : tl(auNet(auY) * carp), sayiYeni: auNet(auY) * carp, durum: 'kesin' as const } : {}) });

const SED_TABAN = 9500 * K;                             // (1500 + 8000 ek gösterge) × katsayı (/sed-yardimi)
const hemsire = (ms.hemsire.kalemler as { id: string; tutar: number | null }[]).find((x) => x.id === 'hemsire-5-1')?.tutar;
const polis = (ms.polis.rutbeler as { id: string; tutar: number | null }[]).find((x) => x.id === 'polis-memuru')?.tutar;
const tavan = kt.donemler.at(-1)!.tavan;
const ydOran = (yd.tebligOrani ?? yd.onikiAyOrt) as number;

// Doğum yardımı: açıklanan yeni tutar (data "yeni") yürürlüğe girene kadar "Ocak 2027" sütununda, sonra "bugün"
const DY_BASLADI = !!dy.yeni && new Date(Date.now() + 3 * 3600 * 1000).toISOString().slice(0, 7) >= dy.yeni.yururluk;
const dogum = (k: 'ilk' | 'ikinciAylik' | 'ucuncuAylik') => {
  const simdi = DY_BASLADI ? dy.yeni.tutar[k] : dy.tutar[k];
  return { bugun: tl(simdi), sayi: simdi, ...(dy.yeni && !DY_BASLADI ? { yeni: tl(dy.yeni.tutar[k]), sayiYeni: dy.yeni.tutar[k], durum: 'kesin' as const } : { yeniYok: 'karar yok' }) };
};

export const TUTARLAR: TutarGrubu[] = [
  { id: 'emekli', ad: 'Emekli aylıkları', kim: 'Emekli', satirlar: [
    { id: 'emekli-zammi', ad: 'SSK ve Bağ-Kur emekli zammı', href: '/emekli-zammi-hesaplama/', bugun: '%17,75', yeni: ZAM_KESIN ? yz(cumKnown * 100) : yz(sskProj * 100, 1), durum: DURUM, not: '6 aylık enflasyon kadar' },
    { id: 'en-dusuk-emekli', ad: 'En düşük emekli aylığı', href: '/en-dusuk-emekli-maasi/', bugun: tl(em.enDusukEmekliAyligi.tutar), sayi: em.enDusukEmekliAyligi.tutar, not: 'Kanunla belirlenir, kendiliğinden artmaz', yeniYok: 'karar yok' },
    { id: 'memur-emeklisi', ad: 'En düşük memur emeklisi aylığı', href: '/en-dusuk-emekli-maasi/', ...katsayili(em.enDusukMemurEmeklisi.tutar) },
    { id: 'dul-yetim', ad: 'Dul aylığı (%75 hisse, taban)', href: '/dul-ve-yetim-maasi/', bugun: tl(em.enDusukEmekliAyligi.tutar * 0.75), sayi: em.enDusukEmekliAyligi.tutar * 0.75, not: 'En düşük emekli aylığına bağlı', yeniYok: 'karar yok' },
    { id: 'bayram', ad: 'Bayram ikramiyesi', href: '/bayram-ikramiyesi/', bugun: tl(em.bayramIkramiyesi.tutar), sayi: em.bayramIkramiyesi.tutar, not: '2027 tutarı açıklanmadı', yeniYok: 'açıklanmadı' },
  ] },
  { id: 'destek', ad: 'Engelli, bakım ve aile destekleri', kim: 'Engelli, bakım, aile', satirlar: [
    { id: 'evde-bakim', ad: 'Evde bakım maaşı', href: '/evde-bakim-maasi/', ...katsayili(Math.round(10000 * K * 100) / 100) },
    { id: 'engelli-40', ad: 'Engelli aylığı (%40–69)', href: '/engelli-maasi/', ...aylik2022(B26.engelli, B.engelli) },
    { id: 'engelli-70', ad: 'Engelli aylığı (%70 ve üzeri)', href: '/engelli-maasi/', ...aylik2022(B26.agirEngelli, B.agirEngelli) },
    { id: 'yas-65', ad: '65 yaş aylığı', href: '/engelli-maasi/#65-yas', ...aylik2022(sa.kanun.yasli, sa.kanun.yasli) },
    { id: 'sed', ad: 'SED yardımı (1–8. sınıf)', href: '/sed-yardimi/', ...katsayili(Math.round(SED_TABAN * 0.75 * 100) / 100) },
    { id: 'dogum-1', ad: 'Doğum yardımı, ilk çocuk (bir kez)', href: '/dogum-yardimi/', ...dogum('ilk'), not: 'Tek ödeme' },
    { id: 'dogum-2', ad: 'Doğum yardımı, 2. çocuk (aylık)', href: '/dogum-yardimi/', ...dogum('ikinciAylik'), not: '5 yaşına kadar' },
    { id: 'dogum-3', ad: 'Doğum yardımı, 3. çocuk ve sonrası (aylık)', href: '/dogum-yardimi/', ...dogum('ucuncuAylik'), not: '5 yaşına kadar' },
  ] },
  { id: 'memur', ad: 'Memur maaşları', kim: 'Memur', satirlar: [
    { id: 'memur-zammi', ad: 'Memur ve memur emeklisi zammı', href: '/memur-zammi-hesaplama/', bugun: yz(em.memurKatsayi.zamOrani), ...(TAHMIN_VAR ? { yeni: yz(Z * 100, ZAM_KESIN ? 2 : 1), durum: DURUM } : {}), not: 'Toplu sözleşme + enflasyon farkı' },
    { id: 'ogretmen', ad: 'Öğretmen maaşı (1/4)', href: '/ogretmen-maasi/', ...katsayili(em.ogretmen14.tutar) },
    ...(polis ? [{ id: 'polis', ad: 'Polis memuru maaşı (8/1)', href: '/polis-maasi/', ...katsayili(polis) }] : []),
    ...(hemsire ? [{ id: 'hemsire', ad: 'Hemşire maaşı (5/1)', href: '/hemsire-maasi/', ...katsayili(hemsire) }] : []),
  ] },
  { id: 'calisan', ad: 'Çalışan ve işsiz', kim: 'Çalışan, işsiz', satirlar: [
    { id: 'asgari', ad: 'Asgari ücret (net)', href: '/asgari-ucret-hesaplama/', ...auSatir(1) },
    { id: 'mesem', ad: 'MESEM maaşı (9–11. sınıf)', href: '/mesem-maasi/', ...auSatir(0.3) },
    { id: 'mesem-12', ad: 'MESEM maaşı (12. sınıf)', href: '/mesem-maasi/', ...auSatir(0.5) },
    { id: 'kidem', ad: 'Kıdem tazminatı tavanı (yıl başına)', href: '/kidem-tazminati-hesaplama/', ...katsayili(tavan) },
  ] },
  { id: 'ogrenci', ad: 'Öğrenci', kim: 'Öğrenci', satirlar: [
    { id: 'kyk', ad: 'KYK burs ve kredi (lisans)', href: '/kyk-burs-miktari/', bugun: tl(kyk.tutarlar[0].lisans), sayi: kyk.tutarlar[0].lisans, not: `${kyk.tutarlar[0].yil + 1} tutarı Ocak başında açıklanır`, yeniYok: 'açıklanmadı' },
    { id: 'kyk-yl', ad: 'KYK burs ve kredi (yüksek lisans)', href: '/kyk-burs-miktari/', bugun: tl(kyk.tutarlar[0].yuksekLisans), sayi: kyk.tutarlar[0].yuksekLisans, yeniYok: 'açıklanmadı' },
  ] },
  { id: 'ev-arac', ad: 'Kira, araç, vergi ve harç', kim: 'Kira, ev, araç', satirlar: [
    { id: 'kira', ad: `Kira artış tavanı (${kira.guncelAy})`, href: '/kira-artis-orani-hesaplama/', bugun: yz(kira.guncelOran), not: 'Her ayın başında yenilenir', yeniYok: '4 Ocak’ta' },
    { id: 'yd', ad: 'Yeniden değerleme oranı', href: '/yeniden-degerleme-orani/', bugun: yz(yd.gecmis[0].oran), yeni: yz(ydOran), durum: yd.tebligOrani != null ? 'kesin' : 'tahmin', not: 'Harç, ceza ve vergi zammında esas alınır; Cumhurbaşkanı değiştirebilir' },
  ] },
];

const DUZ = new Map(TUTARLAR.flatMap((g) => g.satirlar.map((s) => [s.id, s] as const)));
export const tutar = (id: string) => DUZ.get(id);
/** Sütun başlığı: "Ocak 2027" (tahmin varken) */
export const YENI_AD = 'Ocak 2027';
/** Kullanıcıya gösterilecek kısa tutar: yeni varsa o (tahminse ≈), yoksa bugünkü */
export const kisaTutar = (id: string, yeniMi: boolean) => {
  const t = DUZ.get(id);
  if (!t) return '';
  return yeniMi && t.yeni ? `${t.durum === 'tahmin' ? '≈ ' : ''}${t.yeni}` : t.bugun;
};
