import {Link, useLoaderData} from 'react-router';
import type {Route} from './+types/collections._index';
import {pageMeta} from '~/lib/seo';

export const meta: Route.MetaFunction = () =>
  pageMeta({
    title: 'Shop Marble Murtis by Deity | Nyochhavar, Jaipur',
    description:
      'Browse hand-carved Makrana marble murtis by deity: Ram Darbar, Hanuman Ji, Radha Krishna, Krishna, Shiv Parivar, Saraswati, Mata Ji, Vishnu Ji, Shrinathji, Swaminarayan and Jain.',
    path: '/collections',
  });

export async function loader({context}: Route.LoaderArgs) {
  const {collections} = await context.storefront.query(Q, {cache: context.storefront.CacheShort()});
  return {collections: collections.nodes.filter((c) => c.handle !== 'frontpage')};
}

export default function Collections() {
  const {collections} = useLoaderData<typeof loader>();
  return (
    <div className="wrap collection">
      <header className="collection__head">
        <p className="eyebrow">Shop by deity</p>
        <h1>Every deity we carve</h1>
      </header>
      <div className="tiles">
        {collections.map((c) => (
          <Link key={c.id} to={`/collections/${c.handle}`} className="tile" prefetch="intent">
            <span className="tile__arch">
              {c.image ? <img src={c.image.url} alt={c.image.altText || c.title} width={c.image.width ?? 600} height={c.image.height ?? 750} loading="lazy" /> : null}
            </span>
            <span className="tile__name">{c.title}</span>
          </Link>
        ))}
      </div>
    </div>
  );
}

const Q = `#graphql
  query Collections($country: CountryCode, $language: LanguageCode) @inContext(country: $country, language: $language) {
    collections(first: 30) { nodes { id handle title image { url altText width height } } }
  }
` as const;
