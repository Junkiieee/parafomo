/**
 * Parafomo — merkezi site ayarları.
 * Marka bilgisi, navigasyon ve sosyal linkler buradan yönetilir.
 */
export const SITE = {
  name: 'Parafomo',
  tagline: 'Paranı kaçırma.',
  description:
    'Maaş, zam, emekli aylığı, sosyal yardım ve ödeme günleri: ne kadar, ne zaman, kimlere? Resmî rakamlarla, sade Türkçe ve ücretsiz hesaplayıcılarla.',
  url: 'https://parafomo.com',
  locale: 'tr_TR',
  lang: 'tr',
  author: 'Parafomo',
  // Kurucu ve yayın sorumlusu: Hakkımızda, KVKK veri sorumlusu, iletişim ve Organization.founder şeması.
  owner: 'Kaan Özdemir',
  email: 'info@parafomo.com',
  twitter: '@parafomo',
  // Kaan 2026-11-17: yalnız 3 kanal (site, Instagram, YouTube). Boş bırakılan link
  // footer, iletişim sayfası ve sameAs şemasında görünmez.
  social: {
    x: '',
    instagram: 'https://instagram.com/parafomo',
    youtube: 'https://www.youtube.com/@parafomo',
    telegram: '',
  },
};

// Google ile giriş (portföy paneli). Herkese açık değer — güvenlik Google
// tarafında "Authorized JavaScript origins" ile sağlanır. Boşsa Google butonu gizli.
// Env (PUBLIC_GOOGLE_CLIENT_ID) verilirse onu, yoksa buradakini kullanır.
export const GOOGLE_CLIENT_ID =
  '1020605001020-3o64jftksul1tkqj2gov24j7qj4o18f4.apps.googleusercontent.com';

export const NAV = [
  // Marka 2027: menü ziyaretçinin sorusuyla adlandırılır. `alt` yalnız telefonda görünür.
  { label: 'Ne zaman yatar?', href: '/odeme-takvimi/', alt: 'Maaş, aylık ve yardımların ödeme günleri' },
  { label: 'Ne kadar?', href: '/ne-kadar/', alt: '2027 maaş, yardım, ücret ve harç tutarları' },
  { label: 'Hesapla', href: '/hesaplama-araclari/', alt: 'Maaş, kira, kredi, vergi ve tazminat hesapları' },
  { label: 'Altın ve döviz', href: '/altin-fiyatlari/', alt: 'Güncel fiyatlar ve geçmiş getiriler' },
  { label: 'Yazılar', href: '/blog/', alt: 'Sade dille açıklamalar' },
];

export const CATEGORIES = [
  { name: 'Yatırım', slug: 'yatirim', desc: 'Uzun vadeli servet inşası, portföy ve varlık dağılımı.' },
  { name: 'Borsa', slug: 'borsa', desc: 'BIST ve global piyasalar, hisse analizi, temettü.' },
  { name: 'Kripto', slug: 'kripto', desc: 'Bitcoin, altcoin, blokzincir ve risk yönetimi.' },
  { name: 'Kişisel Finans', slug: 'kisisel-finans', desc: 'Bütçe, tasarruf, borç ve harcama disiplini.' },
  { name: 'Ekonomi', slug: 'ekonomi', desc: 'Enflasyon, faiz, döviz ve makroekonomi.' },
  { name: 'Emeklilik', slug: 'emeklilik', desc: 'BES, uzun vadeli planlama ve finansal özgürlük.' },
];

/** Kategori adından URL slug'ına çeviri. */
export function categorySlug(name: string): string {
  const map: Record<string, string> = {
    'Yatırım': 'yatirim',
    'Borsa': 'borsa',
    'Kripto': 'kripto',
    'Kişisel Finans': 'kisisel-finans',
    'Ekonomi': 'ekonomi',
    'Emeklilik': 'emeklilik',
  };
  return map[name] ?? name.toLowerCase();
}
