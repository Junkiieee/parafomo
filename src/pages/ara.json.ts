// Site içi arama listesi (src/components/Ara.astro): araç ve veri sayfaları + yazılar. Build'de üretilir, ilk aramada iner.
// Biçim: [adres, ad, açıklama, ek anahtar kelimeler, tür] — kısa tutulur (gzip'li ~15 KB).
import { getCollection } from 'astro:content';
import { GRUPLAR } from '../data/tools';

const EK: [string, string, string, string][] = [
  ['/odeme-takvimi/', 'Ödeme takvimi: ne zaman yatar?', 'Maaş, emekli aylığı ve yardımların ödeme günleri', 'yattı mı ne zaman yatacak ödeme günü takvim maaş emekli engelli evde bakım sed kyk doğum işsizlik memur'],
  ['/ne-kadar/', 'Ne kadar? 2027 tutarları', 'Maaş, yardım, ücret ve harçlar tek tabloda', 'ne kadar tutar 2027 liste tablo'],
  ['/zam-alarmi/', 'Zam alarmı', 'Rakam açıklandığı gün e-posta', 'haber ver bildirim'],
  ['/iletisim/', 'İletişim', 'Bize yaz', 'hata bildir e-posta'],
];

export async function GET() {
  const yazilar = (await getCollection('blog', ({ data }) => !data.draft)).sort((a, b) => b.data.pubDate.getTime() - a.data.pubDate.getTime());
  const liste = [
    ...EK.map(([h, a, d, k]) => [h, a, d, k, 's']),
    ...GRUPLAR.flatMap((g) => g.araclar.map((t) => [t.href, t.ad, t.aciklama, t.k.join(' '), 's'])),
    ...yazilar.map((p) => [`/blog/${p.id}/`, p.data.title, '', (p.data.tags ?? []).join(' '), 'y']),
  ];
  return new Response(JSON.stringify(liste), { headers: { 'Content-Type': 'application/json; charset=utf-8' } });
}
