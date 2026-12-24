// Telefon takvimine ekleme bağlantıları (tarayıcıda çalışır).
// iPhone: webcal:// aboneliği (biz güncelledikçe değişir). Android: Google Takvim uygulaması yeni takvime abone olamadığı için
// her ay tekrarlayan tek etkinlik (support.google.com/calendar/answer/37100; kontrol 2026-12-24).
export const iosMu = () => /iPhone|iPad|iPod|Macintosh/.test(navigator.userAgent);
const iki = (n: number) => String(n).padStart(2, '0');
export function googleBagi(ad: string, gun: number, not = '') {
  const b = new Date(Date.now() + 3 * 3600e3);
  let y = b.getUTCFullYear(), m = b.getUTCMonth() + 1;
  if (b.getUTCDate() > gun) { m += 1; if (m > 12) { m = 1; y += 1; } }
  const t = (g: Date) => `${g.getUTCFullYear()}${iki(g.getUTCMonth() + 1)}${iki(g.getUTCDate())}`;
  const ilk = new Date(Date.UTC(y, m - 1, gun)), son = new Date(Date.UTC(y, m - 1, gun + 1));
  const p = new URLSearchParams({
    action: 'TEMPLATE', text: `${ad} yatıyor`, dates: `${t(ilk)}/${t(son)}`, recur: `RRULE:FREQ=MONTHLY;BYMONTHDAY=${gun}`,
    details: `${not ? not + '. ' : ''}Yattı mı, kaç lira oldu? https://parafomo.com/odeme-takvimi/?utm_source=takvim&utm_medium=google`,
  });
  return 'https://calendar.google.com/calendar/render?' + p;
}
