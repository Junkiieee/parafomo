import { BESLEMELER, icsMetni, type Besleme } from '../../data/ics';
import { DURUM_GUNCEL } from '../../data/odeme-takvimi';
export const getStaticPaths = () => BESLEMELER.map((b) => ({ params: { ad: b.ad }, props: { b } }));
// DTSTAMP veri tarihinden: rakam değişmedikçe dosya da değişmez (her build'de sahte güncelleme olmaz).
const damga = new Date(DURUM_GUNCEL ?? '2026-12-24T12:00:00+03:00').toISOString().replace(/[-:]/g, '').replace(/\.\d+/, '');
export const GET = ({ props }: { props: { b: Besleme } }) =>
  new Response(icsMetni(props.b, damga), { headers: { 'Content-Type': 'text/calendar; charset=utf-8' } });
