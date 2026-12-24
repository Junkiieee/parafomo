// Telefon takvimi beslemeleri (.ics): /takvim/<ad>.ics. Abone olan telefonda ödeme günleri kendiliğinden güncellenir.
// Ödeme başına bir besleme (evde-bakim, memur…) + kişinin son hanesine göre tek günlük beslemeler (ssk-9, bagkur-3, kyk-0).
// iPhone'da abonelik olarak açılır. Google Takvim'in telefon uygulaması yeni takvime abone OLAMADIĞI için Android'de bunun
// yerine her ay tekrarlayan tek etkinlik bağlantısı verilir (src/components/OdemeTakvimi.astro → googleBagi).
import { AYLIK, ODEMELER, iso, type Olay } from './odeme-takvimi';

export type Besleme = { ad: string; baslik: string; olaylar: Olay[] };
const tum = AYLIK.flatMap((a) => a.olaylar);
const tek = (id: string) => tum.filter((o) => o.tur === 'odeme' && o.id.replace(/-\d{4}-\d{2}$/, '') === id);
const haneli = (id: string, hane: number): Olay[] => {
  const o = ODEMELER.find((x) => x.id === id)!;
  const gun = o.hane!.find(([h]) => h.includes(hane))![1];
  return AYLIK.map((a) => {
    const e = a.olaylar.find((x) => x.id === `${id}-${a.ay}`)!, t = iso(a.y, a.m, gun);
    return { ...e, id: `${id}-${hane}-${a.ay}`, bas: t, bit: t, not: `${o.haneAd} ${hane} olanların günü` };
  });
};
export const BESLEMELER: Besleme[] = [
  ...ODEMELER.filter((o) => !o.hane).map((o) => ({ ad: o.id, baslik: `Parafomo: ${o.ad}`, olaylar: tek(o.id) })),
  ...ODEMELER.filter((o) => o.hane).flatMap((o) => o.hane!.flatMap(([hs]) => hs).sort().map((h) => ({ ad: `${o.id}-${h}`, baslik: `Parafomo: ${o.ad} (son hane ${h})`, olaylar: haneli(o.id, h) }))),
];

const kac = (s: string) => s.replace(/\\/g, '\\\\').replace(/;/g, '\;').replace(/,/g, '\\,').replace(/\n/g, '\\n');
/** RFC 5545: satır en çok 75 sekizli; devam satırı boşlukla başlar (Türkçe harf ortadan bölünmesin). */
const kat = (s: string) => {
  const out: string[] = []; let cur = '', n = 0;
  for (const ch of s) { const b = Buffer.byteLength(ch); if (n + b > (out.length ? 74 : 75)) { out.push(cur); cur = ''; n = 0; } cur += ch; n += b; }
  return [...out, cur].join('\r\n ');
};
const gunArti = (t: string) => { const d = new Date(t + 'T12:00:00Z'); d.setUTCDate(d.getUTCDate() + 1); return d.toISOString().slice(0, 10).replace(/-/g, ''); };
export const icsMetni = (b: Besleme, damga: string) => kat_birlestir([
  'BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Parafomo//Odeme Takvimi//TR', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH',
  `X-WR-CALNAME:${kac(b.baslik)}`, 'X-WR-TIMEZONE:Europe/Istanbul', 'REFRESH-INTERVAL;VALUE=DURATION:PT12H', 'X-PUBLISHED-TTL:PT12H',
  ...b.olaylar.flatMap((o) => [
    'BEGIN:VEVENT', `UID:${o.id}@parafomo.com`, `DTSTAMP:${damga}`,
    `DTSTART;VALUE=DATE:${o.bas.replace(/-/g, '')}`, `DTEND;VALUE=DATE:${gunArti(o.bit)}`,
    `SUMMARY:${kac(o.ad + (o.yatti ? ' (yattı)' : o.tutar ? `: ${o.tutar}` : ''))}`,
    `DESCRIPTION:${kac(`${o.not ?? ''}${o.tahmini ? ' (gün bekleniyor)' : ''}\nYattı mı, kaç lira oldu? https://parafomo.com/odeme-takvimi/?utm_source=takvim&utm_medium=ics`)}`,
    `URL:https://parafomo.com${o.href}`, 'TRANSP:TRANSPARENT',
    'BEGIN:VALARM', 'ACTION:DISPLAY', `DESCRIPTION:${kac(o.ad)}`, 'TRIGGER:PT9H', 'END:VALARM', 'END:VEVENT',
  ]),
  'END:VCALENDAR',
]);
const kat_birlestir = (s: string[]) => s.map(kat).join('\r\n') + '\r\n';
