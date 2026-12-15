// Zam sezonu e-posta yerleşimi (denetim 2026-11-19, gelir-huni-5).
// Haftalık bültenin hiç gerçek abonesi yok; zam sayfalarında, anasayfada ve zam konulu yazılarda bülten kutusu
// zam alarmıyla yarışıyordu. Sezon boyunca bu yerlerde tek e-posta sorusu zam alarmı; bülten diğer sayfalarda kalır.
// Sezon build anına göre kendiliğinden biter (site her gün yeniden build edilir): 16 Ocak 2027'den itibaren eski
// yerleşim (bülten kutusu) geri gelir — elle geri alma gerekmez. Yeni sezon için yalnız BITIS tarihini ilerlet.
export const ZAM_SEZONU_BITIS = new Date('2027-01-16T00:00:00+03:00');
export const ZAM_SEZONU = Date.now() < ZAM_SEZONU_BITIS.getTime();

const lower = (s: string) => s.replace(/I/g, 'ı').replace(/İ/g, 'i').toLowerCase();

/** Yazı zam alarmının konusuyla (asgari ücret, emekli ve memur zammı/maaşı) ilgili mi? Slug ya da etiketlerde bir kelime
 *  zam (zaman hariç), maaş, emekli (emeklilik/BES hariç), memur ile başlıyorsa ya da "asgari ücret" geçiyorsa
 *  ("asgari ödeme" değil). Bu yazıların sonunda sezon boyunca bülten yerine zam alarmı gösterilir. */
export function zamKonulu(slug: string, tags: string[] = []): boolean {
  const metin = ' ' + [slug.replace(/-/g, ' '), ...tags.map(lower)].join(' | ') + ' ';
  return /[\s|](zam(?!an)|maa[sş]|emekli(?!lik)|memur|asgari [üu]cret)/.test(metin);
}

/** Konuya özel zam alarmı başlığı (2026-12-15). Ocak kira artış oranı, emekli/memur zammıyla aynı TÜİK bülteninde
 *  (Aralık TÜFE'si) açıklanır; memur-emekli e-postası kira tavanını da yazar (backend/app/zam_alarm_send.py _kira,
 *  kira verisi gelmeden e-posta gitmez). Kira yazısını okuyana genel "zamlar" değil kendi sorusu vaat edilir. */
export function zamAlarmiYazi(slug: string, tags: string[] = []): { baslik?: string; metin?: string } {
  const metin = ' ' + [slug.replace(/-/g, ' '), ...tags.map(lower)].join(' | ') + ' ';
  if (/kira art[ıi][sş]/.test(metin)) {
    return {
      baslik: 'Ocak 2027 kira artış oranı açıklandığı gün e-postana gelsin',
      metin: 'TÜİK Aralık enflasyonunu açıkladığı gün (4 Ocak bekleniyor) tek e-posta: Ocak 2027 kira artış tavanı, aynı gün kesinleşen emekli ve memur zammı ve kira hesaplama bağlantısı. Bülten ya da reklam yok.',
    };
  }
  return {};
}
