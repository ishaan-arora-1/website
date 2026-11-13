import {ProductCard, type CardProduct} from '~/components/Commerce';

/** Search results reuse the storefront card so every grid looks the same. */
export function ProductItem({product, loading}: {product: unknown; loading?: 'eager' | 'lazy'}) {
  return <ProductCard product={product as CardProduct} loading={loading} />;
}
