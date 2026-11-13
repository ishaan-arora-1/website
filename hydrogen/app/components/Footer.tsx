import {Link} from 'react-router';
import {SITE, whatsappLink} from '~/lib/site';
import {trackWhatsAppClick} from './Tracking';

const COLS = [
  {
    title: 'Shop',
    links: [
      ['All murtis', '/collections/all-murtis'],
      ['Ram Darbar', '/collections/ram-darbar'],
      ['Hanuman Ji', '/collections/hanuman-ji'],
      ['Radha Krishna', '/collections/radha-krishna'],
      ['Mata Ji', '/collections/devi-murtis'],
      ['Shop by deity', '/collections'],
    ],
  },
  {
    title: 'The workshop',
    links: [
      ['About us', '/pages/about'],
      ['Craftsmanship', '/pages/craftsmanship'],
      ['How it works', '/pages/how-it-works'],
      ['Custom orders', '/pages/custom-order'],
      ['Size guide', '/pages/size-guide'],
    ],
  },
  {
    title: 'Help',
    links: [
      ['Shipping', '/pages/shipping-policy'],
      ['Returns and breakage', '/pages/returns-refunds'],
      ['FAQs', '/pages/faq'],
      ['Contact', '/pages/contact'],
      ['Privacy', '/pages/privacy-policy'],
      ['Terms', '/pages/terms'],
    ],
  },
] as const;

export function Footer() {
  return (
    <footer className="site-footer">
      <div className="wrap site-footer__grid">
        <div className="site-footer__brand">
          <img className="footer-logo" src={SITE.logo} alt={SITE.name} width={SITE.logoSize.width} height={SITE.logoSize.height} loading="lazy" />
          <p className="site-footer__tag">
            Hand-carved Makrana marble murtis, made in Jaipur and sent to homes
            and temples across India and overseas.
          </p>
          <a
            className="btn btn--light"
            href={whatsappLink('Namaste, I would like to talk about a murti.')}
            target="_blank"
            rel="noopener noreferrer"
            onClick={() => trackWhatsAppClick('footer')}
          >
            Chat on WhatsApp
          </a>
        </div>
        {COLS.map((c) => (
          <nav key={c.title} aria-label={c.title}>
            <p className="site-footer__h">{c.title}</p>
            <ul role="list">
              {c.links.map(([label, to]) => (
                <li key={to}>
                  <Link to={to} prefetch="intent">
                    {label}
                  </Link>
                </li>
              ))}
            </ul>
          </nav>
        ))}
      </div>
      <div className="wrap site-footer__base">
        <p>© {new Date().getFullYear()} {SITE.name}. Jaipur, Rajasthan, India.</p>
        <p>UPI · Cards · Net banking · PayPal for overseas orders</p>
      </div>
    </footer>
  );
}
