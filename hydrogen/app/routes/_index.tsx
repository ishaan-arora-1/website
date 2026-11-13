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

  return (
    <>
      <Hero cards={heroCards} onQuick={setQuick} />
      <div className="wrap">
        <PromiseStrip />
      </div>

      <section className="section wrap" aria-labelledby="deity-h">
        <header className="section__head">
          <p className="eyebrow">Shop by deity</p>
          <h2 id="deity-h">Find the murti for your <em>mandir</em></h2>
        </header>
        <div className="tiles">
          {collections
            .filter((c) => !['frontpage', 'all-murtis', 'devi-murtis'].includes(c.handle) && c.image)
            .map((c) => (
              <Link key={c.id} to={`/collections/${c.handle}`} className="tile" prefetch="intent">
                <span className="tile__arch">
                  <img src={c.image!.url} alt={c.image!.altText || c.title} width={c.image!.width ?? 600} height={c.image!.height ?? 750} loading="lazy" />
                </span>
                <span className="tile__name">{c.title}</span>
              </Link>
            ))}
        </div>
      </section>

      <section className="split split--mandala" style={{'--bg-img': `url(${SITE.mandala})`} as React.CSSProperties}>
        <div className="wrap split__in">
          <div className="split__media">
            <img src={`${SITE.cdn}ram-darbar-aarti-mandir.jpg?v=1792269648`} alt="A hand offering a marigold to a white marble Ram Darbar set in a carved wooden mandir" width={1200} height={900} loading="lazy" />
          </div>
          <div className="split__body">
            <p className="eyebrow">The material</p>
            <h2>Makrana marble, worked the way it has been for centuries</h2>
            <p>
              Makrana is the marble Rajasthan is known for: dense, fine-grained
              and bright enough that carved detail holds its edge. It is the
              stone the Taj Mahal was built from.
            </p>
            <ul className="points" role="list">
              <li><b>Single-block carving</b><span>Each murti is cut from one piece. No joins, no resin filler, no casting.</span></li>
              <li><b>Hand-finished detail</b><span>Jewellery, drapery and features are worked by hand after the form is carved.</span></li>
              <li><b>Gold and silver work</b><span>Applied by specialist artisans, piece by piece.</span></li>
            </ul>
            <Link className="btn btn--ghost" to="/pages/craftsmanship">See the process</Link>
          </div>
        </div>
      </section>

      <section className="verse verse--light" aria-label="Verse">
        <span className="verse__mark" aria-hidden="true">ॐ</span>
        <p className="verse__sa" lang="sa">त्वमेव माता च पिता त्वमेव</p>
        <p className="verse__en">You alone are mother, and you alone are father.</p>
        <p className="verse__note">
          A murti is not an ornament. It is a presence you make room for, which is why every one of ours is carved by hand.
        </p>
      </section>

      {ramDarbar ? (
        <section className="feature feature--dark has-img feature--mandir" style={{'--bg-img': `url(${SITE.cdn}saraswati-flower-offering.jpg?v=1792006891)`} as React.CSSProperties}>
          <div className="wrap feature__in">
          <div className="feature__media">
            <Link to={`/products/${ramDarbar.handle}`}>
              <img src={ramDarbar.featuredImage?.url} alt={ramDarbar.featuredImage?.altText || ramDarbar.title} width={ramDarbar.featuredImage?.width ?? 900} height={ramDarbar.featuredImage?.height ?? 1125} loading="lazy" />
            </Link>
          </div>
          <div className="feature__body">
            <p className="eyebrow">The full darbar</p>
            <h2>Ram Darbar</h2>
            <p>
              Shri Ram with Mata Sita and Lakshman Ji, and Hanuman Ji kneeling
              before them. Carved as a set, so the four figures belong together.
            </p>
            <p className="feature__detail">A four-piece set · sized to your mandir</p>
            <p><PriceTag amount={ramDarbar.priceRange.minVariantPrice.amount} className="feature__price" /></p>
            <Link className="btn" to={`/products/${ramDarbar.handle}`}>View this murti</Link>
          </div>
          </div>
        </section>
      ) : null}

      <section className="bg-paper" aria-labelledby="best-h">
        <div className="wrap section">
        <header className="section__head">
          <p className="eyebrow">From the workshop</p>
          <h2 id="best-h">Pieces families <em>ask for first</em></h2>
        </header>
        <div className="grid">
          {bestsellers.map((p, i) => (
            <ProductCard key={p.id} product={p} onQuickView={setQuick} loading={i < 4 ? 'eager' : 'lazy'} />
          ))}
        </div>
        <p className="center center--cta">
          <Link className="btn btn--ghost" to="/collections/all-murtis">See all murtis</Link>
        </p>
        </div>
      </section>

      <section className="band has-img" style={{'--bg-img': `url(${SITE.cdn}mandir-aarti-scene.jpg?v=1792006891)`} as React.CSSProperties}>
        <div className="wrap band__in">
          <p className="eyebrow eyebrow--light">Breakage replacement promise</p>
          <h2>Marble travels once. We make sure it <em>arrives whole</em>.</h2>
          <p>
            Every murti is wrapped in foam, set in a wooden crate and insured
            to your door. If it still arrives broken, we carve and send a
            replacement at no cost to you.
          </p>
          <Link className="btn btn--light" to="/pages/returns-refunds">How the promise works</Link>
        </div>
      </section>

      <section className="split split--white">
        <div className="wrap split__in split__in--rev">
          <div className="split__media split__media--tall">
            <img src={`${SITE.cdn}nyochhavar-workshop-owner.jpg?v=1792394543`} alt="The owner of Nyochhavar seated beside a hand-carved white marble Parshvanath Bhagwan murti in the Jaipur works" width={1098} height={1600} loading="lazy" />
          </div>
          <div className="split__body">
            <p className="eyebrow">In your home</p>
            <h2>Carved for the room it will stand in</h2>
            <p>
              A murti has to sit right in the space that holds it: the height
              of the mandir, the light it gets, the wood around it. So we ask
              before we carve.
            </p>
            <ul className="points" role="list">
              <li><b>Sized to your mandir</b><span>Tell us the height you have. We carve to it rather than to a standard size.</span></li>
              <li><b>Finished to the room</b><span>Plain white marble, or gold and silver work, as bright or as quiet as the space needs.</span></li>
              <li><b>Crated for the journey</b><span>Foam-packed and crated. Marble travels once, so it has to travel right.</span></li>
            </ul>
            <div className="row">
              <SizeGuideButton label="Open the size guide" />
              <WhatsAppLink className="btn" source="home_sizing" message="Namaste, my mandir niche measures (H × W × D): ">
                Get free sizing help
              </WhatsAppLink>
            </div>
          </div>
        </div>
      </section>

      {swami ? (
        <section className="feature feature--rev feature--dark has-img" style={{'--bg-img': `url(${SITE.cdn}swaminarayan_jeweled_03_zoom_in.jpg?v=1791973097)`} as React.CSSProperties}>
          <div className="wrap feature__in">
          <div className="feature__media">
            <Link to={`/products/${swami.handle}`}>
              <img src={swami.featuredImage?.url} alt={swami.featuredImage?.altText || swami.title} width={swami.featuredImage?.width ?? 900} height={swami.featuredImage?.height ?? 1125} loading="lazy" />
            </Link>
          </div>
          <div className="feature__body">
            <p className="eyebrow">{deityLabel(swami)}</p>
            <h2>Swaminarayan Bhagwan</h2>
            <p>
              Standing in abhaya mudra, the hand raised in reassurance. Carved
              from a single block of white marble and finished plain or jewelled.
            </p>
            <p className="feature__detail">8 to 27 inches · white marble · plain or jewelled finish</p>
            <p><PriceTag amount={swami.priceRange.minVariantPrice.amount} className="feature__price" /></p>
            <Link className="btn" to={`/products/${swami.handle}`}>View this murti</Link>
          </div>
          </div>
        </section>
      ) : null}

      <section className="section section--sand">
        <div className="wrap">
          <header className="section__head">
            <p className="eyebrow">Commissions</p>
            <h2>Have one made for <em>your mandir</em></h2>
          </header>
          <ol className="steps">
            <li><b>Tell us what you want</b><span>Deity, size, marble, finish and base. A reference photo helps.</span></li>
            <li><b>We quote in 24–48 hours</b><span>With a realistic timeline before anything is committed.</span></li>
            <li><b>You see it take shape</b><span>Progress photographs while the piece is being carved.</span></li>
          </ol>
          <p className="center">
            <Link className="btn" to="/pages/custom-order">Start a commission</Link>
          </p>
        </div>
      </section>

      <QuickView product={quick} onClose={closeQuick} />
    </>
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
        style={{'--bg-img': `url(${SITE.cdn}ram-darbar-aarti-mandir.jpg?v=1792269648)`} as React.CSSProperties}
      />
      <div className="hero__in wrap">
        <div className="hero__copy">
          <p className="eyebrow eyebrow--light">Jaipur · Hand-carved marble</p>
          <h1>Marble murtis, <em>carved by hand</em> in Jaipur</h1>
          <p className="hero__text">
            White and black marble deity statues, finished in gold and silver
            work, or commissioned to the size of your mandir.
          </p>
          <div className="hero__cta">
            <Link className="btn btn--light" to="/collections/all-murtis">Shop all murtis</Link>
            <Link className="btn btn--outline" to="/pages/custom-order">Commission a custom murti</Link>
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
