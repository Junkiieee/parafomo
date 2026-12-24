// Sitedeki tutarlar ve ödeme takvimi tek JSON'da. Video hattı (scripts/anim/hikaye_uret.py) rakamı buradan okur: videodaki
// rakam ile sayfadaki rakam aynı kaynaktan gelir. Kurumlara verilecek gömme araçları da bunu kullanabilir (ekim 2027 planı).
import { TUTARLAR, YENI_AD, TAHMIN_VAR, ZAM_KESIN } from '../../data/tutarlar';
import { ODEMELER, TUM_OLAYLAR, YATIS_GECMISI, DURUM_GUNCEL } from '../../data/odeme-takvimi';

export function GET() {
  const ozet = {
    kaynak: 'https://parafomo.com', yeniDonem: YENI_AD, tahminVar: TAHMIN_VAR, zamKesin: ZAM_KESIN, durumGuncel: DURUM_GUNCEL,
    tutarlar: TUTARLAR.map((g) => ({ id: g.id, ad: g.ad, satirlar: g.satirlar })),
    odemeler: ODEMELER.map(({ id, ad, grup, href, gun, kural, hane, haneAd, gecikme, kaynak }) => ({ id, ad, grup, href, gun, kural, hane, haneAd, gecikme, kaynak })),
    olaylar: TUM_OLAYLAR, yatislar: YATIS_GECMISI,
  };
  return new Response(JSON.stringify(ozet), { headers: { 'Content-Type': 'application/json; charset=utf-8' } });
}
