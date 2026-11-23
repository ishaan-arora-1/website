import {useEffect, useState} from 'react';
import {Link} from 'react-router';
import {Image} from '@shopify/hydrogen';
import {formatInr, isPriced} from '~/lib/format';
import {PROMISES, whatsappLink} from '~/lib/site';
import {trackWhatsAppClick} from './Tracking';

export type CardProduct = {
  id: string;
  handle: string;
  title: string;
  productType?: string | null;
  tags?: string[];
  priceRange: {minVariantPrice: {amount: string; currencyCode: string}};
  featuredImage?: {
    id?: string | null;
    url: string;
    altText?: string | null;
    width?: number | null;
    height?: number | null;
  } | null;
  images?: {nodes: Array<{url: string; altText?: string | null}>};
  description?: string;
};

/** The deity label shown in small caps above a name, like the reference's category. */
export function deityLabel(p: CardProduct) {
  const t = p.tags ?? [];
  if (t.includes('Made to order')) {
    const other = t.find(
      (x) => x !== 'Made to order' && x !== 'Devi' && x.length > 2,
    );
    if (other) return other;
  }
  return p.productType || 'Marble murti';
}

export function PriceTag({amount, className}: {amount: string; className?: string}) {
  return isPriced(amount) ? (
    <span className={className}>
      <span className="price-from">From </span>
      {formatInr(amount)}
    </span>
  ) : (
    <span className={`${className ?? ''} price-request`}>Price on request</span>
  );
}

export function WhatsAppLink({
  message,
  source,
  className,
  children,
}: {
  message: string;
  source: string;
  className?: string;
  children: React.ReactNode;
}) {
  return (
    <a
      className={className}
      href={whatsappLink(message)}
      target="_blank"
      rel="noopener noreferrer"
      onClick={() => trackWhatsAppClick(source)}
    >
      {children}
    </a>
  );
}

export const shortTitle = (t: string) => t.split(/\s+[—–]\s+|\s+-\s+/)[0].trim();

export function ProductCard({
  product,
  onQuickView,
  loading,
  short,
}: {
  short?: boolean;
  product: CardProduct;
  onQuickView?: (p: CardProduct) => void;
  loading?: 'eager' | 'lazy';
}) {
  const img = product.featuredImage;
  return (
    <article className="pcard">
      <div className="pcard__imgwrap">
        <Link to={`/products/${product.handle}`} prefetch="intent" className="pcard__media">
          {img ? (
            <Image
              data={img}
              alt={img.altText || product.title}
              aspectRatio="4/5"
              sizes="(min-width: 1024px) 24vw, (min-width: 640px) 44vw, 78vw"
              loading={loading}
            />
          ) : null}
        </Link>
        {onQuickView ? (
          <button type="button" className="pcard__quick" onClick={() => onQuickView(product)}>
            Quick view
          </button>
        ) : null}
      </div>
      <div className="pcard__meta">
        <p className="pcard__label">{deityLabel(product)}</p>
        <h3 className="pcard__title">
          <Link to={`/products/${product.handle}`} prefetch="intent">
            {short ? shortTitle(product.title) : product.title}
          </Link>
        </h3>
        <PriceTag amount={product.priceRange.minVariantPrice.amount} className="pcard__price" />
      </div>
    </article>
  );
}

export function QuickView({
  product,
  onClose,
}: {
  product: CardProduct | null;
  onClose: () => void;
}) {
  useEffect(() => {
    if (!product) return;
    const h = (e: KeyboardEvent) => e.key === 'Escape' && onClose();
    document.addEventListener('keydown', h);
    document.body.style.overflow = 'hidden';
    return () => {
      document.removeEventListener('keydown', h);
      document.body.style.overflow = '';
    };
  }, [product, onClose]);
  if (!product) return null;
  const imgs = product.images?.nodes ?? [];
  const priced = isPriced(product.priceRange.minVariantPrice.amount);
  return (
    <div className="modal" role="dialog" aria-modal="true" aria-label={product.title}>
      <button className="modal__scrim" aria-label="Close" onClick={onClose} />
      <div className="modal__panel quick">
        <button className="modal__close" aria-label="Close" onClick={onClose}>
          ×
        </button>
        <div className="quick__media">
          {imgs[0] ? <img src={imgs[0].url} alt={imgs[0].altText || product.title} /> : null}
        </div>
        <div className="quick__body">
          <p className="eyebrow">{deityLabel(product)}</p>
          <h2>{product.title}</h2>
          <PriceTag amount={product.priceRange.minVariantPrice.amount} className="quick__price" />
          {product.description ? <p className="quick__desc">{product.description.slice(0, 220)}</p> : null}
          <div className="quick__actions">
            <Link className="btn" to={`/products/${product.handle}`} onClick={onClose}>
              {priced ? 'View & add to cart' : 'View details'}
            </Link>
            <WhatsAppLink
              className="btn btn--ghost"
              source="quick_view"
              message={`Namaste, I am interested in the ${product.title}. Could you share the size options and price?`}
            >
              Ask on WhatsApp
            </WhatsAppLink>
          </div>
        </div>
      </div>
    </div>
  );
}

export function PromiseStrip({compact}: {compact?: boolean}) {
  return (
    <ul className={`promises${compact ? ' promises--compact' : ''}`} role="list">
      {PROMISES.map((p) => (
        <li key={p.title}>
          <span className="promises__title">{p.title}</span>
          {compact ? null : <span className="promises__text">{p.text}</span>}
        </li>
      ))}
    </ul>
  );
}

/* ----------------------------------------------------------------------- */
/* Size guide                                                               */
/* ----------------------------------------------------------------------- */

/**
 * Height of the murti against the mandir niche that suits it. The niche rule is
 * the murti height plus about 3–4 inches of clearance above the head, and a
 * width of roughly 1.4 times the base so the piece can be seen from the side
 * and the lamp has room. Weights are for solid white marble and are
 * approximate, since every piece is hand-carved.
 */
export const SIZE_ROWS = [
  {h: '9"', niche: '12 × 10 × 8"', kg: '4–6 kg', fit: 'Wall shelf or compact travel mandir'},
  {h: '12"', niche: '16 × 12 × 10"', kg: '8–12 kg', fit: 'Small home mandir'},
  {h: '15"', niche: '19 × 14 × 11"', kg: '14–20 kg', fit: 'Standard home mandir'},
  {h: '18"', niche: '22 × 16 × 12"', kg: '22–32 kg', fit: 'Large home mandir or cabinet'},
  {h: '21"', niche: '26 × 18 × 14"', kg: '35–50 kg', fit: 'Pooja room alcove'},
  {h: '24"', niche: '30 × 20 × 15"', kg: '55–75 kg', fit: 'Dedicated pooja room'},
  {h: '27"+', niche: '33 × 24 × 16"+', kg: '80 kg +', fit: 'Pooja room, hall or temple'},
] as const;

export function SizeGuideTable() {
  return (
    <div className="sizeguide">
      <div className="sizeguide__scroll">
        <table>
          <thead>
            <tr>
              <th>Murti height</th>
              <th>Mandir niche (H × W × D)</th>
              <th>Approx. weight</th>
              <th>Suits</th>
            </tr>
          </thead>
          <tbody>
            {SIZE_ROWS.map((r) => (
              <tr key={r.h}>
                <th scope="row">{r.h}</th>
                <td>{r.niche}</td>
                <td>{r.kg}</td>
                <td>{r.fit}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <h4>How to measure your mandir</h4>
      <ol>
        <li>Measure the inside height from the floor of the niche to its ceiling.</li>
        <li>Subtract 3–4 inches so the crown and any jewellery clear the top.</li>
        <li>Measure the inside width and depth. Leave room for a diya and flowers in front.</li>
        <li>Send us the three numbers and we will carve to them. Between sizes is fine.</li>
      </ol>
      <p className="sizeguide__note">
        Heights are measured with the base. Hand-carved marble varies by a few
        percent, and weights are for solid white marble. We confirm the exact
        height and weight in writing before carving.
      </p>
    </div>
  );
}

export function SizeGuideButton({label = 'Size guide'}: {label?: string}) {
  const [open, setOpen] = useState(false);
  useEffect(() => {
    if (!open) return;
    const h = (e: KeyboardEvent) => e.key === 'Escape' && setOpen(false);
    document.addEventListener('keydown', h);
    document.body.style.overflow = 'hidden';
    return () => {
      document.removeEventListener('keydown', h);
      document.body.style.overflow = '';
    };
  }, [open]);
  return (
    <>
      <button type="button" className="linkbtn" onClick={() => setOpen(true)}>
        {label}
      </button>
      {open ? (
        <div className="modal" role="dialog" aria-modal="true" aria-label="Size guide">
          <button className="modal__scrim" aria-label="Close" onClick={() => setOpen(false)} />
          <div className="modal__panel sizeguide-modal">
            <button className="modal__close" aria-label="Close" onClick={() => setOpen(false)}>
              ×
            </button>
            <p className="eyebrow">Size guide</p>
            <h2>Choosing the right murti for your mandir</h2>
            <SizeGuideTable />
            <WhatsAppLink
              className="btn"
              source="size_guide"
              message="Namaste, I need help choosing a murti size. My mandir niche measures (H × W × D): "
            >
              Get free sizing help on WhatsApp
            </WhatsAppLink>
          </div>
        </div>
      ) : null}
    </>
  );
}
