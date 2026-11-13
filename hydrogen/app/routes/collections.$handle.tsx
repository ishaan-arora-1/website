import {useLoaderData, Link} from 'react-router';
import {useCallback, useState} from 'react';
import type {Route} from './+types/collections.$handle';
import {ProductCard, PromiseStrip, QuickView, SizeGuideButton, WhatsAppLink, type CardProduct} from '~/components/Commerce';
import {pageMeta, plain} from '~/lib/seo';
import {isPriced} from '~/lib/format';

export const meta: Route.MetaFunction = ({data}) => {
  if (!data) return [{title: 'Collection | Nyochhavar'}];
  const c = data.collection;
  const title =
    c.handle === 'all-murtis'
      ? 'All Marble Murtis | Hand-Carved Makrana Marble from Jaipur | Nyochhavar'
      : `${c.title} Marble Murti | Hand-Carved in Jaipur | Nyochhavar`;
  const description =
    plain(c.description) ||
    `Hand-carved Makrana marble ${c.title} murtis from Jaipur, made to the size of your mandir. Insured delivery and a breakage replacement promise.`;
  return pageMeta({
    title,
    description:
      description.length > 90
        ? description
        : `${description} Hand-carved Makrana marble from Jaipur, made to your mandir size, with insured delivery and a breakage replacement promise.`,
    path: `/collections/${c.handle}`,
    image: c.image,
    jsonLd: {
      '@context': 'https://schema.org',
      '@type': 'CollectionPage',
      name: c.title,
      url: `https://nyochhavar.com/collections/${c.handle}`,
    },
  });
};

export async function loader({context, params}: Route.LoaderArgs) {
  const {handle} = params;
  const {storefront} = context;
  if (!handle) throw redirectNotFound();
  const {collection} = await storefront.query(COLLECTION_QUERY, {
    variables: {handle},
    cache: storefront.CacheShort(),
  });
  if (!collection) throw new Response(`Collection ${handle} not found`, {status: 404});
  return {collection};
}

function redirectNotFound() {
  return new Response('Not found', {status: 404});
}

export default function Collection() {
  const {collection} = useLoaderData<typeof loader>();
  const [quick, setQuick] = useState<CardProduct | null>(null);
  const close = useCallback(() => setQuick(null), []);
  // Priced first, then by title, so a visitor sees prices before enquiries.
  const products = [...(collection.products.nodes as CardProduct[])].sort(
    (a, b) =>
      Number(isPriced(b.priceRange.minVariantPrice.amount)) -
      Number(isPriced(a.priceRange.minVariantPrice.amount)),
  );
  return (
    <div className="wrap collection">
      <nav className="crumbs" aria-label="Breadcrumb">
        <Link to="/">Home</Link> <i>/</i> <Link to="/collections/all-murtis">Murtis</Link>
        {collection.handle !== 'all-murtis' ? <> <i>/</i> <span>{collection.title}</span></> : null}
      </nav>
      <header className="collection__head">
        <p className="eyebrow">{collection.handle === 'all-murtis' ? 'The collection' : 'Shop by deity'}</p>
        <h1>{collection.title}</h1>
        {collection.description ? <p className="lede">{collection.description}</p> : null}
        <div className="row row--center">
          <SizeGuideButton />
          <span className="dot">·</span>
          <WhatsAppLink className="linkbtn" source="collection" message={`Namaste, I am looking at your ${collection.title} murtis. Could you help me choose a size?`}>
            Ask us about sizes
          </WhatsAppLink>
        </div>
      </header>
      {products.length ? (
        <div className="grid">
          {products.map((p, i) => (
            <ProductCard key={p.id} product={p} onQuickView={setQuick} loading={i < 4 ? 'eager' : 'lazy'} />
          ))}
        </div>
      ) : (
        <p className="center">New pieces are being carved for this collection. <Link to="/pages/custom-order">Commission one</Link>.</p>
      )}
      <PromiseStrip compact />
      <QuickView product={quick} onClose={close} />
    </div>
  );
}

const COLLECTION_QUERY = `#graphql
  query Collection($handle: String!, $country: CountryCode, $language: LanguageCode)
    @inContext(country: $country, language: $language) {
    collection(handle: $handle) {
      id
      handle
      title
      description
      image { url width height }
      products(first: 48) {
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
  }
` as const;
