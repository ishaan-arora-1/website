import {Link, useLoaderData} from 'react-router';
import {useCallback, useEffect, useState} from 'react';
import type {Route} from './+types/_index';
import {
  ProductCard,
  PromiseStrip,
  QuickView,
  SizeGuideButton,
  WhatsAppLink,
  PriceTag,
  deityLabel,
  type CardProduct,
} from '~/components/Commerce';
import {isPriced} from '~/lib/format';
import {orgJsonLd, pageMeta} from '~/lib/seo';
import {SITE} from '~/lib/site';

export const meta: Route.MetaFunction = () =>
  pageMeta({
    title: SITE.homeTitle,
    description: SITE.homeDescription,
    path: '/',
    image: {url: SITE.cdn + 'ram-darbar-hero.jpg?v=1794499671'},
    jsonLd: [
      orgJsonLd,
      {
        '@context': 'https://schema.org',
        '@type': 'WebSite',
        name: SITE.name,
        url: SITE.url,
      },
    ],
  });

export async function loader({context}: Route.LoaderArgs) {
  const {storefront} = context;
  const {collection, collections} = await storefront.query(HOME_QUERY, {
    cache: storefront.CacheShort(),
  });
  return {
    products: (collection?.products.nodes ?? []) as CardProduct[],
    collections: collections.nodes,
  };
}

// The pieces that open the carousel, in this order. Anything missing is skipped.
const HERO_HANDLES = [
  'ram-darbar-murti',
  'hanuman-ji-murti',
  'saraswati-maa-white-marble-murti',
  'radha-krishna-murti',
  'swaminarayan-akshar-purushottam-murti',
  'maa-durga-murti',
];

export default function Homepage() {
  const {products, collections} = useLoaderData<typeof loader>();
  const [quick, setQuick] = useState<CardProduct | null>(null);
  const closeQuick = useCallback(() => setQuick(null), []);

  const byHandle = new Map(products.map((p) => [p.handle, p]));
  const heroCards = HERO_HANDLES.map((h) => byHandle.get(h)).filter(Boolean) as CardProduct[];
  const ramDarbar = byHandle.get('ram-darbar-murti');
  const swami = byHandle.get('swaminarayan-akshar-purushottam-murti');
  // Priced pieces first: a shopper should see a price before an enquiry.
  const bestsellers = [...products]
    .sort((a, b) => Number(isPriced(b.priceRange.minVariantPrice.amount)) - Number(isPriced(a.priceRange.minVariantPrice.amount)))
    .slice(0, 8);

  const circles = collections.filter((c) => !['frontpage', 'all-murtis', 'devi-murtis'].includes(c.handle) && c.image).slice(0, 5);
  const pick = (h: string) => collections.find((c) => c.handle === h && c.image);
  const collage = ['ram-darbar', 'hanuman-ji', 'radha-krishna']
    .map(pick)
    .filter(Boolean) as typeof collections;
  const collageText: Record<string, string> = {
    'ram-darbar': 'Ram Darbar sets, carved as one family',
    'hanuman-ji': 'Hanuman Ji, in every pose and size',
    'radha-krishna': 'Radha Krishna, in white marble',
  };

  return (
    <>
      <Hero products={products} onQuick={setQuick} />

      <Marquee small items={['Hand-carved in Jaipur', 'Makrana marble', 'Insured delivery across India and overseas', 'Sized to your mandir']} />

      <section className="sn-section wrap" aria-labelledby="deity-h">
        <h2 id="deity-h" className="sn-h">Celebrate Faith with Every Collection</h2>
        <div className="sn-circles">
          {circles.map((c) => (
            <Link key={c.id} to={`/collections/${c.handle}`} className="sn-circle" prefetch="intent">
              <span className="sn-circle__img">
                <img src={c.image!.url} alt={c.image!.altText || c.title} width={c.image!.width ?? 600} height={c.image!.height ?? 750} loading="lazy" />
              </span>
              <span className="sn-circle__name">{c.title}</span>
            </Link>
          ))}
          <Link to="/collections" className="sn-circle sn-circle--all" prefetch="intent">
            <span className="sn-circle__img"><b>See all</b><i aria-hidden="true">→</i></span>
            <span className="sn-circle__name">All deities</span>
          </Link>
        </div>
      </section>

      <section className="sn-section wrap" aria-labelledby="best-h">
        <h2 id="best-h" className="sn-h sn-h--left">Pieces Families Ask For First</h2>
        <div className="grid">
          {bestsellers.map((p, i) => (
            <ProductCard short key={p.id} product={p} onQuickView={setQuick} loading={i < 4 ? 'eager' : 'lazy'} />
          ))}
        </div>
        <p className="sn-more"><Link className="sn-btn sn-btn--dark" to="/collections/all-murtis">View all murtis</Link></p>
      </section>

      <Marquee items={['Carved to Shine. Made to Last.']} />

      {collage.length ? (
        <section className="sn-section wrap" aria-labelledby="collage-h">
          <h2 id="collage-h" className="sn-h">Heirloom Murtis, Made Within Reach</h2>
          <div className="sn-collage">
            {collage.map((c) => (
              <Link key={c.id} to={`/collections/${c.handle}`} className="sn-collage__tile" prefetch="intent">
                <img src={c.image!.url} alt={c.image!.altText || c.title} width={c.image!.width ?? 900} height={c.image!.height ?? 1100} loading="lazy" />
                <span className="sn-collage__cap">{collageText[c.handle]}<i aria-hidden="true">+</i></span>
              </Link>
            ))}
          </div>
        </section>
      ) : null}

      <section className="sn-dark" aria-labelledby="purpose-h">
        <div className="wrap">
          <h2 id="purpose-h" className="sn-dark__h">Purpose in Every Detail</h2>
          <div className="sn-dark__row">
            <div className="sn-dark__text">
              <h3>Carved with Care</h3>
              <p>Every murti is cut from a single block of Makrana marble, the stone the Taj Mahal was built from, and finished by hand in our Jaipur workshop. No joins, no resin filler, no casting.</p>
              <Link className="sn-btn sn-btn--light" to="/pages/craftsmanship">See the process</Link>
            </div>
            <img className="sn-dark__img" src={`${SITE.cdn}ram-darbar-aarti-mandir.jpg?v=1792269648`} alt="A hand offering a marigold to a white marble Ram Darbar in a carved wooden mandir" width={1200} height={900} loading="lazy" />
          </div>
          <div className="sn-dark__row sn-dark__row--rev">
            <div className="sn-dark__text">
              <h3>Sized to Your Mandir</h3>
              <p>Tell us the height of your mandir and we carve to it, rather than to a standard size. Plain white marble, or gold and silver work, as bright or as quiet as the room needs.</p>
              <div className="sn-row">
                <SizeGuideButton label="Open the size guide" />
                <WhatsAppLink className="sn-btn sn-btn--light" source="home_sizing" message="Namaste, my mandir niche measures (H × W × D): ">
                  Get free sizing help
                </WhatsAppLink>
              </div>
            </div>
            <img className="sn-dark__img" src={`${SITE.cdn}nyochhavar-workshop-owner.jpg?v=1792394543`} alt="The owner of Nyochhavar seated beside a hand-carved white marble Parshvanath Bhagwan murti" width={1098} height={1600} loading="lazy" />
          </div>
        </div>
      </section>

      <Marquee items={['Murtis That Speak Your Faith']} />

      <section className="sn-banner" aria-labelledby="commission-h">
        <div className="wrap">
          <h2 id="commission-h">Have one made for your mandir</h2>
          <p>Tell us the deity, size and finish. We quote in 24 to 48 hours and send progress photographs while it is carved.</p>
          <Link className="sn-btn sn-btn--dark" to="/pages/custom-order">Start a commission</Link>
        </div>
      </section>

      <section className="sn-icons wrap" aria-label="Our promises">
        <div><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 7h11v9H3zM14 10h4l3 3v3h-7" /><circle cx="7" cy="17.5" r="1.8" /><circle cx="17" cy="17.5" r="1.8" /></svg><b>Insured delivery</b><span>Crated and insured to your door</span></div>
        <div><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3l7 3v5c0 4.5-3 8-7 10-4-2-7-5.500-7-10V6z" /><path d="m9 12 2 2 4-4" /></svg><b>Breakage replacement</b><span>Broken in transit, replaced free</span></div>
        <div><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3h9l3 3v15H6z" /><path d="M9 11h6M9 15h6" /></svg><b>GST invoice</b><span>With a certificate of authenticity</span></div>
        <div><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 19.500 5.300 15A8 8 0 1 1 9 18.700z" /></svg><b>Talk to us</b><span>WhatsApp, 9 to 7, Monday to Saturday</span></div>
      </section>

      <QuickView product={quick} onClose={closeQuick} />
    </>
  );
}

function Marquee({items, small}: {items: string[]; small?: boolean}) {
  const row = [...items, ...items, ...items, ...items];
  return (
    <div className={`sn-marquee${small ? ' sn-marquee--small' : ''}`} aria-hidden={items.length > 1 ? undefined : 'true'}>
      <div className="sn-marquee__track">
        {[0, 1].map((k) => (
          <div className="sn-marquee__set" key={k}>
            {row.map((t, i) => (
              <span key={i}>{t}{small ? <i /> : null}</span>
            ))}
          </div>
        ))}
      </div>
    </div>
  );
}

/* ---------------------------------------------------------------------- */

type Slide = {handle: string; title: string; text: string; bg: string};
const C = 'https://cdn.shopify.com/s/files/1/0768/4669/4572/files/';
const SLIDES: Slide[] = [
  {handle: 'ram-darbar-murti', title: 'The full Ram Darbar, carved as one family', text: 'Four figures, one block each, sized to your mandir.', bg: C + 'ram-darbar-aarti-mandir.jpg?v=1792269648'},
  {handle: 'saraswati-maa-white-marble-murti', title: 'Saraswati Maa, in pure white marble', text: 'Fine hand-finished detail in Makrana stone.', bg: C + 'saraswati-flower-offering.jpg?v=1792006891'},
  {handle: 'hanuman-ji-murti', title: 'Hanuman Ji, strength carved in stone', text: 'In every pose and size, for home and temple.', bg: C + 'nyochhavar-sona-hanuman.jpg?v=1795279866'},
  {handle: 'swaminarayan-akshar-purushottam-murti', title: 'Swaminarayan Bhagwan, in abhaya mudra', text: 'Plain white marble, or finished in gold and silver.', bg: C + 'swaminarayan_jeweled_03_zoom_in.jpg?v=1791973097'},
  {handle: 'radha-krishna-murti', title: 'Radha Krishna, devotion in white marble', text: 'A pair carved together, ready for your mandir.', bg: C + 'mandir-aarti-scene.jpg?v=1792006891'},
];

function Hero({products, onQuick}: {products: CardProduct[]; onQuick: (p: CardProduct) => void}) {
  const slides = SLIDES.map((sl) => ({sl, p: products.find((x) => x.handle === sl.handle)})).filter((x) => x.p) as {sl: Slide; p: CardProduct}[];
  const [i, setI] = useState(0);
  const [paused, setPaused] = useState(false);
  const [touchX, setTouchX] = useState<number | null>(null);
  const n = slides.length;
  useEffect(() => {
    if (paused || n < 2) return;
    const t = window.setInterval(() => setI((v) => (v + 1) % n), 6500);
    return () => window.clearInterval(t);
  }, [paused, n]);
  if (!n) return null;
  const go = (d: number) => setI((v) => (v + d + n) % n);
  return (
    <section className="sh" aria-roledescription="carousel" aria-label="Featured murtis" onMouseEnter={() => setPaused(true)} onMouseLeave={() => setPaused(false)} onTouchStart={(e) => { setPaused(true); setTouchX(e.touches[0].clientX); }} onTouchEnd={(e) => { if (touchX !== null) { const dx = e.changedTouches[0].clientX - touchX; if (Math.abs(dx) > 40) go(dx < 0 ? 1 : -1); } setTouchX(null); }}>
      {slides.map(({sl, p}, k) => (
        <div key={sl.handle} className={`sh__slide${k === i ? ' is-on' : ''}`} aria-hidden={k !== i} role="group" aria-label={`${k + 1} of ${n}`}>
          <div className="sh__bg" style={{backgroundImage: `url(${sl.bg})`}} />
          <div className="wrap sh__in">
            <div className="sh__copy">
              {k === 0 ? <h1 className="sh__h">{sl.title}</h1> : <h2 className="sh__h">{sl.title}</h2>}
              <div className="sh__cta">
                <Link className="sn-btn sn-btn--paper" to={`/products/${p.handle}`} tabIndex={k === i ? 0 : -1}>Shop now</Link>
                <Link className="sn-btn sn-btn--ghost" to="/collections/all-murtis" tabIndex={k === i ? 0 : -1}>View all murtis</Link>
              </div>
            </div>
            <div className="sh__cardwrap">
              <div className="sh__card">
                <ProductCard short product={p} onQuickView={onQuick} loading={k < 2 ? 'eager' : 'lazy'} />
              </div>
              <button type="button" className="sh__arr sh__arr--l" aria-label="Previous" tabIndex={k === i ? 0 : -1} onClick={() => go(-1)}>←</button>
              <button type="button" className="sh__arr sh__arr--r" aria-label="Next" tabIndex={k === i ? 0 : -1} onClick={() => go(1)}>→</button>
            </div>
          </div>
        </div>
      ))}
      <div className="sh__ctrl wrap">
        <div className="sh__dots">
          {slides.map((x, k) => (
            <button key={x.sl.handle} type="button" className={k === i ? 'on' : ''} aria-label={`Show slide ${k + 1}`} onClick={() => setI(k)} />
          ))}
        </div>
      </div>
    </section>
  );
}

const HOME_QUERY = `#graphql
  query Home($country: CountryCode, $language: LanguageCode)
    @inContext(country: $country, language: $language) {
    collection(handle: "all-murtis") {
      products(first: 30) {
        nodes {
          id
          handle
          title
          productType
          tags
          description
          priceRange { minVariantPrice { amount currencyCode } }
          featuredImage { id url altText width height }
          images(first: 3) { nodes { url altText } }
        }
      }
    }
    collections(first: 20) {
      nodes {
        id
        handle
        title
        image { url altText width height }
      }
    }
  }
` as const;
