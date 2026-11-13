import {useEffect} from 'react';
import {useAnalytics, useNonce} from '@shopify/hydrogen';

/**
 * Meta Pixel + Google Analytics 4 + Google Ads, wired to Hydrogen's analytics
 * events so single-page navigations are counted as page views.
 *
 * Every id comes from an environment variable. With none set this renders
 * nothing and every helper is a no-op, so the site is safe to run before the
 * accounts exist.
 */
type Ids = {ga4?: string; meta?: string; ads?: string; adsLeadLabel?: string};

declare global {
  interface Window {
    dataLayer?: unknown[];
    gtag?: (...args: unknown[]) => void;
    fbq?: (...args: unknown[]) => void;
    __trk?: Ids;
  }
}

const num = (v: unknown) => {
  const n = typeof v === 'string' ? parseFloat(v) : (v as number);
  return Number.isFinite(n) ? n : 0;
};

function gtagSafe(...args: unknown[]) {
  if (typeof window !== 'undefined' && window.gtag) window.gtag(...args);
}
function fbqSafe(...args: unknown[]) {
  if (typeof window !== 'undefined' && window.fbq) window.fbq(...args);
}

export function Tracking({ids}: {ids: Ids}) {
  const nonce = useNonce();
  const {ga4, meta, ads} = ids;
  const gtagId = ga4 || ads;

  return (
    <>
      {gtagId ? (
        <>
          <script
            async
            nonce={nonce}
            src={`https://www.googletagmanager.com/gtag/js?id=${gtagId}`}
          />
          <script
            nonce={nonce}
            dangerouslySetInnerHTML={{
              __html: `window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}window.gtag=gtag;gtag('js',new Date());${
                ga4 ? `gtag('config','${ga4}',{send_page_view:false});` : ''
              }${ads ? `gtag('config','${ads}');` : ''}`,
            }}
          />
        </>
      ) : null}
      {meta ? (
        <script
          nonce={nonce}
          dangerouslySetInnerHTML={{
            __html: `!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');fbq('init','${meta}');`,
          }}
        />
      ) : null}
      <TrackingEvents ids={ids} />
    </>
  );
}

function TrackingEvents({ids}: {ids: Ids}) {
  const {subscribe, register} = useAnalytics();
  const {ready} = register('Nyochhavar tracking');

  useEffect(() => {
    window.__trk = ids;

    subscribe('page_viewed', () => {
      if (ids.ga4) gtagSafe('event', 'page_view');
      fbqSafe('track', 'PageView');
    });

    subscribe('product_viewed', ({products}) => {
      const p = products?.[0];
      if (!p) return;
      const value = num(p.price);
      gtagSafe('event', 'view_item', {
        currency: 'INR',
        value,
        items: [{item_id: p.id, item_name: p.title, price: value}],
      });
      fbqSafe('track', 'ViewContent', {
        content_ids: [p.id],
        content_name: p.title,
        content_type: 'product',
        value,
        currency: 'INR',
      });
    });

    subscribe('product_added_to_cart', ({currentLine}) => {
      const m = currentLine?.merchandise;
      if (!m) return;
      const qty = currentLine?.quantity ?? 1;
      const value = num(m.price?.amount) * qty;
      gtagSafe('event', 'add_to_cart', {
        currency: 'INR',
        value,
        items: [{item_id: m.id, item_name: m.product?.title, quantity: qty}],
      });
      fbqSafe('track', 'AddToCart', {
        content_ids: [m.id],
        content_name: m.product?.title,
        content_type: 'product',
        value,
        currency: 'INR',
      });
    });

    subscribe('search_viewed', ({searchTerm}) => {
      gtagSafe('event', 'search', {search_term: searchTerm});
      fbqSafe('track', 'Search', {search_string: searchTerm});
    });

    ready();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return null;
}

/**
 * A WhatsApp tap is this business's real conversion: most sales close in chat.
 * Records it as a lead in every platform that is switched on.
 */
export function trackWhatsAppClick(source: string) {
  const ids = typeof window !== 'undefined' ? window.__trk : undefined;
  gtagSafe('event', 'generate_lead', {method: 'whatsapp', source});
  gtagSafe('event', 'whatsapp_click', {source});
  fbqSafe('track', 'Lead', {content_category: 'whatsapp', source});
  if (ids?.ads && ids.adsLeadLabel) {
    gtagSafe('event', 'conversion', {
      send_to: `${ids.ads}/${ids.adsLeadLabel}`,
    });
  }
}

export function trackBeginCheckout(value: number) {
  gtagSafe('event', 'begin_checkout', {currency: 'INR', value});
  fbqSafe('track', 'InitiateCheckout', {currency: 'INR', value});
}

export function trackNewsletter() {
  gtagSafe('event', 'sign_up', {method: 'newsletter'});
  fbqSafe('track', 'Subscribe');
}
