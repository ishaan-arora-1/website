import type {MoneyV2} from '@shopify/hydrogen/storefront-api-types';
import {formatInr} from '~/lib/format';

export function ProductPrice({
  price,
  compareAtPrice,
}: {
  price?: MoneyV2;
  compareAtPrice?: MoneyV2 | null;
}) {
  return (
    <div aria-label="Price" className="product-price" role="group">
      {price ? <span>{formatInr(price.amount)}</span> : <span>&nbsp;</span>}
      {compareAtPrice ? <s>{formatInr(compareAtPrice.amount)}</s> : null}
    </div>
  );
}
