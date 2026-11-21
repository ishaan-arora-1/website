/**
 * Site-wide constants. Anything the client may want to change without touching
 * components lives here.
 */
export const SITE = {
  name: 'Nyochhavar',
  url: 'https://nyochhavar.com',
  whatsapp: '918505031349',
  tagline: 'Hand-carved marble murtis, Jaipur',
  // Homepage <title> and description. The plan's complaint was that Google
  // showed a blank listing: brand name only, no description.
  homeTitle:
    'Hand-Carved Marble Murtis from Jaipur | Makrana Marble Statues | Nyochhavar',
  homeDescription:
    'Buy hand-carved Makrana marble murtis made in Jaipur: Ram Darbar, Hanuman Ji, Radha Krishna, Saraswati, Shiv Parivar, Swaminarayan and Jain. Made to the size of your mandir, crated, insured and delivered across India and overseas.',
  cdn: 'https://cdn.shopify.com/s/files/1/0768/4669/4572/files/',
  // The wordmark the Shopify theme used, unchanged (gold on transparent).
  logo: 'https://cdn.shopify.com/s/files/1/0768/4669/4572/files/nyochhavar-logo.png?v=1786782372',
  logoSize: {width: 2352, height: 400},
  heroImg: 'https://cdn.shopify.com/s/files/1/0768/4669/4572/files/nyochhavar-sona-hero.jpg?v=1795278333',
  craftImg: 'https://cdn.shopify.com/s/files/1/0768/4669/4572/files/nyochhavar-sona-craft.jpg?v=1795278333',
  mandala: 'https://cdn.shopify.com/s/files/1/0768/4669/4572/files/nyochhavar-mandala-red.jpg?v=1794569490',
} as const;

export function whatsappLink(message: string) {
  return `https://wa.me/${SITE.whatsapp}?text=${encodeURIComponent(message)}`;
}

/** The promises we make on every page. One source so copy never drifts. */
export const PROMISES = [
  {
    title: 'Breakage replacement',
    text: 'If a murti arrives broken, we carve and send a replacement at no cost.',
  },
  {
    title: 'Insured, crated delivery',
    text: 'Foam-packed, wooden-crated and insured door to door.',
  },
  {
    title: 'Certificate and GST invoice',
    text: 'Every piece ships with a certificate of authenticity and a GST invoice.',
  },
  {
    title: 'Made to your mandir',
    text: 'Tell us the niche height. We carve to it, and quote in 24–48 hours.',
  },
] as const;
