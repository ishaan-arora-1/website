import {Link, useLoaderData} from 'react-router';
import {useCallback, useRef, useState} from 'react';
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

  const circles = collections.filter((c) => !['frontpage', 'all-murtis', 'devi-murtis'].includes(c.handle) && c.image);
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
      <Hero cards={heroCards} onQuick={setQuick} />

      <Marquee small items={['Hand-carved in Jaipur', 'Makrana marble', 'Breakage replacement promise', 'Insured delivery across India and overseas', 'Sized to your mandir']} />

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
        </div>
      </section>

      <section className="sn-section wrap" aria-labelledby="best-h">
        <h2 id="best-h" className="sn-h sn-h--left">Pieces Families Ask For First</h2>
        <div className="grid">
          {bestsellers.map((p, i) => (
            <ProductCard key={p.id} product={p} onQuickView={setQuick} loading={i < 4 ? 'eager' : 'lazy'} />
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
            <img className="sn-dark__img" src={SITE.craftImg} alt="An artisan's hands carving a white marble murti" width={900} height={1200} loading="lazy" />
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

function Hero({cards, onQuick}: {cards: CardProduct[]; onQuick: (p: CardProduct) => void}) {
  const track = useRef<HTMLDivElement>(null);
  const step = (dir: 1 | -1) => {
    const el = track.current;
    if (!el) return;
    const card = el.querySelector<HTMLElement>('.pcard');
    const w = (card?.offsetWidth ?? 280) + 20;
    el.scrollBy({left: dir * w, behavior: 'smooth'});
  };
  return (
    <section className="hero" aria-label="Featured murtis">
      <div
        className="hero__bg"
        aria-hidden="true"
        style={{'--bg-img': `url(${SITE.heroImg})`} as React.CSSProperties}
      />
      <div className="hero__in wrap">
        <div className="hero__copy">
          <h1>Marble that holds your devotion, carved by hand in Jaipur</h1>
          <div className="hero__cta">
            <Link className="sn-btn sn-btn--paper" to="/collections/all-murtis">Shop now</Link>
            <Link className="sn-btn sn-btn--ghost" to="/pages/custom-order">Commission a murti</Link>
          </div>
        </div>

        <div className="hero__rail">
          <div className="hero__track" ref={track} tabIndex={0} aria-label="Featured murtis, scroll sideways">
            {cards.map((p, i) => (
              <ProductCard key={p.id} product={p} onQuickView={onQuick} loading={i < 2 ? 'eager' : 'lazy'} />
            ))}
          </div>
          <button type="button" className="hero__arrow hero__arrow--l" aria-label="Previous" onClick={() => step(-1)}>←</button>
          <button type="button" className="hero__arrow hero__arrow--r" aria-label="Next" onClick={() => step(1)}>→</button>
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
