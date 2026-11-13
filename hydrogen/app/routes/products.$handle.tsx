import {Link, redirect, useLoaderData} from 'react-router';
import {useState} from 'react';
import type {Route} from './+types/products.$handle';
import {
  getSelectedProductOptions,
  Analytics,
  useOptimisticVariant,
  getProductOptions,
  getAdjacentAndFirstAvailableVariants,
  useSelectedOptionInUrlParam,
} from '@shopify/hydrogen';
import {ProductForm} from '~/components/ProductForm';
import {
  PriceTag,
  ProductCard,
  PromiseStrip,
  SizeGuideButton,
  WhatsAppLink,
  deityLabel,
  type CardProduct,
} from '~/components/Commerce';
import {redirectIfHandleIsLocalized} from '~/lib/redirect';
import {formatInr, isPriced} from '~/lib/format';
import {pageMeta, plain} from '~/lib/seo';
import {SITE} from '~/lib/site';

export const meta: Route.MetaFunction = ({data}) => {
  if (!data) return [{title: 'Murti | Nyochhavar'}];
  const p = data.product;
  const priced = isPriced(p.selectedOrFirstAvailableVariant?.price.amount);
  const desc =
    p.seo.description ||
    plain(p.description) ||
    `${p.title}, hand-carved in Makrana marble in Jaipur.`;
  return pageMeta({
    title: p.seo.title || `${p.title} | Hand-Carved Marble Murti | Nyochhavar`,
    description: `${desc} Hand-carved in Jaipur. Insured delivery and a breakage replacement promise.`,
    path: `/products/${p.handle}`,
    type: 'product',
    image: p.images.nodes[0] ?? null,
    jsonLd: {
      '@context': 'https://schema.org',
      '@type': 'Product',
      name: p.title,
      description: desc,
      image: p.images.nodes.map((i) => i.url),
      brand: {'@type': 'Brand', name: SITE.name},
      material: 'Makrana marble',
      url: `${SITE.url}/products/${p.handle}`,
      ...(priced
        ? {
            offers: {
              '@type': 'Offer',
              priceCurrency: 'INR',
              price: p.selectedOrFirstAvailableVariant!.price.amount,
              availability: 'https://schema.org/InStock',
              url: `${SITE.url}/products/${p.handle}`,
            },
          }
        : {}),
    },
  });
};

export async function loader({context, params, request}: Route.LoaderArgs) {
  const {handle} = params;
  const {storefront} = context;
  if (!handle) throw new Response(null, {status: 404});

  const {product} = await storefront.query(PRODUCT_QUERY, {
    variables: {handle, selectedOptions: getSelectedProductOptions(request)},
  });
  if (!product?.id) throw new Response(null, {status: 404});
  redirectIfHandleIsLocalized(request, {handle, data: product});

  const related = storefront
    .query(RELATED_QUERY, {variables: {productId: product.id}, cache: storefront.CacheShort()})
    .then((r) => (r.productRecommendations ?? []) as CardProduct[])
    .catch(() => [] as CardProduct[]);
  return {product, related};
}

export default function Product() {
  const {product, related} = useLoaderData<typeof loader>();
  const selectedVariant = useOptimisticVariant(
    product.selectedOrFirstAvailableVariant,
    getAdjacentAndFirstAvailableVariants(product),
  );
  // Single-variant murtis have no real option to put in the URL; skip the
  // `?Title=Default+Title` the skeleton would otherwise append.
  const hasChoices = product.options.some((o) => o.optionValues.length > 1);
  useSelectedOptionInUrlParam(hasChoices ? selectedVariant.selectedOptions : []);
  const productOptions = getProductOptions({
    ...product,
    selectedOrFirstAvailableVariant: selectedVariant,
  });

  const images = product.images.nodes;
  const [active, setActive] = useState(0);
  const hero = images[active] ?? selectedVariant?.image;
  const amount = selectedVariant?.price.amount ?? '0';
  const priced = isPriced(amount);
  const label = deityLabel(product as unknown as CardProduct);
  const enquiry = `Namaste, I am interested in the ${product.title}${priced ? ` (${formatInr(amount)})` : ''}. My mandir niche measures (H × W × D): `;

  return (
    <div className="wrap pdp">
      <nav className="crumbs" aria-label="Breadcrumb">
        <Link to="/">Home</Link> <i>/</i> <Link to="/collections/all-murtis">Murtis</Link> <i>/</i>{' '}
        <span>{product.title}</span>
      </nav>

      <div className="pdp__grid">
        <div className="pdp__gallery">
          <div className="pdp__stage">
            {hero ? (
              <img
                key={hero.url}
                src={hero.url}
                alt={('altText' in hero && hero.altText) || product.title}
                width={('width' in hero && hero.width) || 1000}
                height={('height' in hero && hero.height) || 1250}
                fetchPriority="high"
              />
            ) : null}
          </div>
          {images.length > 1 ? (
            <div className="pdp__thumbs" role="list">
              {images.map((im, i) => (
                <button
                  key={im.id ?? im.url}
                  type="button"
                  role="listitem"
                  className={i === active ? 'on' : ''}
                  onClick={() => setActive(i)}
                  aria-label={`Show photo ${i + 1}`}
                >
                  <img src={im.url} alt="" width={120} height={150} loading="lazy" />
                </button>
              ))}
            </div>
          ) : null}
        </div>

        <div className="pdp__info">
          <p className="eyebrow">{label}</p>
          <h1>{product.title}</h1>
          <PriceTag amount={amount} className="pdp__price" />
          {priced ? <p className="pdp__tax">Inclusive of GST where applicable. Final size and finish confirmed in writing before carving.</p> : <p className="pdp__tax">Priced to size and finish. Send us your mandir measurements and we quote within 24–48 hours.</p>}

          {priced ? (
            <ProductForm productOptions={productOptions} selectedVariant={selectedVariant} />
          ) : null}
          <WhatsAppLink className={`btn ${priced ? 'btn--ghost' : ''} pdp__wa`} source="product_page" message={enquiry}>
            {priced ? 'Ask a question on WhatsApp' : 'Get a quote on WhatsApp'}
          </WhatsAppLink>

          <div className="pdp__sizing">
            <SizeGuideButton label="Which size suits my mandir?" />
          </div>

          <div className="pdp__promise">
            <p className="pdp__promise-h">Breakage replacement promise</p>
            <p>
              Arrives broken? We carve and send a replacement at no cost.
              Photograph the crate before opening it and message us within 48
              hours of delivery.{' '}
              <Link to="/pages/returns-refunds">Read the terms</Link>.
            </p>
          </div>

          <div className="acc">
            <details open>
              <summary>About this murti</summary>
              <div className="rte" dangerouslySetInnerHTML={{__html: product.descriptionHtml}} />
            </details>
            <details>
              <summary>Size and weight</summary>
              <div className="rte">
                <p>
                  Made to order in heights from 9 to 27 inches and above, to
                  fit the niche you have. A 15-inch murti, for example, suits
                  a niche about 19 inches high, and weighs roughly 14–20 kg in
                  solid white marble.
                </p>
                <p><SizeGuideButton label="See the full size guide" /></p>
              </div>
            </details>
            <details>
              <summary>Material and finish</summary>
              <div className="rte">
                <p>Carved from a single block of Makrana marble. No joins, no resin filler, no casting. Choose plain white marble, or gold and silver work applied by hand.</p>
              </div>
            </details>
            <details>
              <summary>Delivery, insurance and invoice</summary>
              <div className="rte">
                <p>Foam-packed, wooden-crated and insured to your door, in India and overseas. Every piece ships with a GST invoice and a certificate of authenticity. See <Link to="/pages/shipping-policy">shipping</Link>.</p>
              </div>
            </details>
            <details>
              <summary>Care</summary>
              <div className="rte">
                <p>Wipe with a soft dry cotton cloth. Avoid acidic cleaners, lemon and vinegar, which dull marble. Keep gold work away from abrasive polish.</p>
              </div>
            </details>
          </div>
        </div>
      </div>

      <PromiseStrip compact />

      <RelatedBlock related={related} />

      <Analytics.ProductView
        data={{
          products: [
            {
              id: product.id,
              title: product.title,
              price: amount,
              vendor: product.vendor,
              variantId: selectedVariant?.id || '',
              variantTitle: selectedVariant?.title || '',
              quantity: 1,
            },
          ],
        }}
      />
    </div>
  );
}

import {Await} from 'react-router';
import {Suspense} from 'react';

function RelatedBlock({related}: {related: Promise<CardProduct[]>}) {
  return (
    <Suspense fallback={null}>
      <Await resolve={related}>
        {(items) =>
          items.length ? (
            <section className="section" aria-labelledby="rel-h">
              <header className="section__head">
                <p className="eyebrow">You may also like</p>
                <h2 id="rel-h">More from the workshop</h2>
              </header>
              <div className="grid grid--4">
                {items.slice(0, 4).map((p) => (
                  <ProductCard key={p.id} product={p} />
                ))}
              </div>
            </section>
          ) : null
        }
      </Await>
    </Suspense>
  );
}

const RELATED_QUERY = `#graphql
  query Related($productId: ID!, $country: CountryCode, $language: LanguageCode)
    @inContext(country: $country, language: $language) {
    productRecommendations(productId: $productId) {
      id
      handle
      title
      productType
      tags
      priceRange { minVariantPrice { amount currencyCode } }
      featuredImage { id url altText width height }
    }
  }
` as const;

const PRODUCT_VARIANT_FRAGMENT = `#graphql
  fragment ProductVariant on ProductVariant {
    availableForSale
    compareAtPrice {
      amount
      currencyCode
    }
    id
    image {
      __typename
      id
      url
      altText
      width
      height
    }
    price {
      amount
      currencyCode
    }
    product {
      title
      handle
    }
    selectedOptions {
      name
      value
    }
    sku
    title
    unitPrice {
      amount
      currencyCode
    }
  }
` as const;

const PRODUCT_FRAGMENT = `#graphql
  fragment Product on Product {
    id
    title
    vendor
    handle
    descriptionHtml
    description
    encodedVariantExistence
    encodedVariantAvailability
    options {
      name
      optionValues {
        name
        firstSelectableVariant {
          ...ProductVariant
        }
        swatch {
          color
          image {
            previewImage {
              url
            }
          }
        }
      }
    }
    selectedOrFirstAvailableVariant(selectedOptions: $selectedOptions, ignoreUnknownOptions: true, caseInsensitiveMatch: true) {
      ...ProductVariant
    }
    adjacentVariants (selectedOptions: $selectedOptions) {
      ...ProductVariant
    }
    seo {
      description
      title
    }
    productType
    tags
    images(first: 8) {
      nodes { id url altText width height }
    }
  }
  ${PRODUCT_VARIANT_FRAGMENT}
` as const;

const PRODUCT_QUERY = `#graphql
  query Product(
    $country: CountryCode
    $handle: String!
    $language: LanguageCode
    $selectedOptions: [SelectedOptionInput!]!
  ) @inContext(country: $country, language: $language) {
    product(handle: $handle) {
      ...Product
    }
  }
  ${PRODUCT_FRAGMENT}
` as const;
