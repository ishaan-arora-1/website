import {Suspense, useEffect, useState} from 'react';
import {Await, Link, NavLink, useAsyncValue, useLocation} from 'react-router';
import {
  type CartViewPayload,
  useAnalytics,
  useOptimisticCart,
} from '@shopify/hydrogen';
import type {CartApiQueryFragment, HeaderQuery} from 'storefrontapi.generated';
import {useAside} from '~/components/Aside';
import {SITE, whatsappLink} from '~/lib/site';
import {trackWhatsAppClick} from './Tracking';

type Cart = Promise<CartApiQueryFragment | null>;

/** Menu links are stored as absolute URLs on the live domain. Make them relative. */
export function relUrl(url: string, domains: string[] = []) {
  if (!url) return '/';
  try {
    const u = new URL(url, 'https://x.invalid');
    if (u.host === 'x.invalid') return u.pathname + u.search;
    if (
      domains.includes(u.host) ||
      u.host.endsWith('myshopify.com') ||
      u.host === 'nyochhavar.com' ||
      u.host === 'www.nyochhavar.com'
    ) {
      return u.pathname + u.search;
    }
  } catch {
    /* fall through */
  }
  return url;
}

const Icon = {
  menu: (
    <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 7h18M3 12h18M3 17h18" /></svg>
  ),
  search: (
    <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5" /><path d="m16 16 4.5 4.5" /></svg>
  ),
  bag: (
    <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 8h14l-1 12H6L5 8Z" /><path d="M9 8V6.5a3 3 0 0 1 6 0V8" /></svg>
  ),
  home: (
    <svg viewBox="0 0 24 24" aria-hidden="true"><path d="m4 11 8-7 8 7" /><path d="M6 10v10h12V10" /></svg>
  ),
  grid: (
    <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="4" width="6.5" height="6.5" /><rect x="13.5" y="4" width="6.5" height="6.5" /><rect x="4" y="13.5" width="6.5" height="6.5" /><rect x="13.5" y="13.5" width="6.5" height="6.5" /></svg>
  ),
  chat: (
    <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 19.5 5.3 15A8 8 0 1 1 9 18.7L4 19.5Z" /></svg>
  ),
};
export {Icon};

export function Header({
  header,
  cart,
  publicStoreDomain,
}: {
  header: HeaderQuery;
  cart: Cart;
  publicStoreDomain: string;
}) {
  const {open} = useAside();
  const [scrolled, setScrolled] = useState(false);
  useEffect(() => {
    const on = () => setScrolled(window.scrollY > 8);
    on();
    window.addEventListener('scroll', on, {passive: true});
    return () => window.removeEventListener('scroll', on);
  }, []);

  const items = header.menu?.items ?? [];
  const {pathname} = useLocation();
  const overHero = pathname === '/' && !scrolled;

  return (
    <header className={`site-header${scrolled ? ' is-scrolled' : ''}${overHero ? ' is-top' : ''}`}>
      <div className="site-header__bar">
        <button className="iconbtn site-header__menu" aria-label="Open menu" onClick={() => open('mobile')}>
          {Icon.menu}
        </button>

        <Link to="/" className="wordmark" prefetch="intent" aria-label={`${SITE.name} home`}>
          <img
            className="wordmark__img"
            src={SITE.logo}
            alt={SITE.name}
            width={SITE.logoSize.width}
            height={SITE.logoSize.height}
            fetchPriority="high"
          />
        </Link>

        <nav className="site-nav" aria-label="Primary">
          {items.map((item) => {
            const url = relUrl(item.url ?? '', [publicStoreDomain]);
            const kids = item.items ?? [];
            return (
              <div className={`site-nav__item${kids.length ? ' has-sub' : ''}`} key={item.id}>
                <NavLink to={url} prefetch="intent" end={url === '/'}>
                  {item.title}
                </NavLink>
                {kids.length ? (
                  <div className="site-nav__sub">
                    {kids.map((k) => (
                      <Link key={k.id} to={relUrl(k.url ?? '', [publicStoreDomain])} prefetch="intent">
                        {k.title}
                      </Link>
                    ))}
                  </div>
                ) : null}
              </div>
            );
          })}
        </nav>

        <div className="site-header__tools">
          <button className="iconbtn" aria-label="Search" onClick={() => open('search')}>
            {Icon.search}
          </button>
          <Suspense fallback={<CartBadge count={0} />}>
            <Await resolve={cart}>
              <CartCount />
            </Await>
          </Suspense>
        </div>
      </div>
    </header>
  );
}

function CartBadge({count}: {count: number}) {
  const {open} = useAside();
  const {publish, shop, cart, prevCart} = useAnalytics();
  return (
    <a
      className="iconbtn cartbtn"
      href="/cart"
      aria-label={`Cart, ${count} items`}
      onClick={(e) => {
        e.preventDefault();
        open('cart');
        publish('cart_viewed', {cart, prevCart, shop, url: window.location.href || ''} as CartViewPayload);
      }}
    >
      {Icon.bag}
      {count > 0 ? <span className="cartbtn__count">{count}</span> : null}
    </a>
  );
}

function CartCount() {
  const original = useAsyncValue() as CartApiQueryFragment | null;
  const cart = useOptimisticCart(original);
  return <CartBadge count={cart?.totalQuantity ?? 0} />;
}

/** Drawer menu for phones: every top-level item, sub-items in an accordion. */
export function MobileMenu({
  header,
  publicStoreDomain,
}: {
  header: HeaderQuery;
  publicStoreDomain: string;
}) {
  const {close} = useAside();
  const items = header.menu?.items ?? [];
  return (
    <nav className="drawer-nav" aria-label="Menu">
      {items.map((item) => {
        const url = relUrl(item.url ?? '', [publicStoreDomain]);
        const kids = item.items ?? [];
        return kids.length ? (
          <details key={item.id}>
            <summary>{item.title}</summary>
            <Link to={url} onClick={close}>All {item.title.toLowerCase()}</Link>
            {kids.map((k) => (
              <Link key={k.id} to={relUrl(k.url ?? '', [publicStoreDomain])} onClick={close}>
                {k.title}
              </Link>
            ))}
          </details>
        ) : (
          <Link key={item.id} to={url} onClick={close} className="drawer-nav__top">
            {item.title}
          </Link>
        );
      })}
      <a
        className="btn drawer-nav__cta"
        href={whatsappLink('Namaste, I would like help choosing a murti.')}
        target="_blank"
        rel="noopener noreferrer"
        onClick={() => trackWhatsAppClick('menu')}
      >
        Chat on WhatsApp
      </a>
    </nav>
  );
}

/** The bottom tab bar from the reference, for phones only. */
export function TabBar({cart}: {cart: Cart}) {
  const {open} = useAside();
  const {pathname} = useLocation();
  const [pastHero, setPastHero] = useState(pathname !== '/');
  useEffect(() => {
    if (pathname !== '/') {
      setPastHero(true);
      return;
    }
    const check = () => {
      const hero = document.querySelector('.sh');
      const end = hero ? hero.getBoundingClientRect().bottom + window.scrollY : 600;
      setPastHero(window.scrollY > end - 80);
    };
    check();
    window.addEventListener('scroll', check, {passive: true});
    window.addEventListener('resize', check);
    return () => {
      window.removeEventListener('scroll', check);
      window.removeEventListener('resize', check);
    };
  }, [pathname]);
  return (
    <nav className={`tabbar${pastHero ? ' is-in' : ''}`} aria-label="Quick navigation">
      <Link to="/" className={pathname === '/' ? 'on' : ''}>
        {Icon.home}
        <span>Home</span>
      </Link>
      <Link to="/collections/all-murtis" className={pathname.startsWith('/collections') ? 'on' : ''}>
        {Icon.grid}
        <span>Shop</span>
      </Link>
      <button type="button" onClick={() => open('cart')}>
        {Icon.bag}
        <Suspense fallback={<span>Cart</span>}>
          <Await resolve={cart}>
            <TabCartLabel />
          </Await>
        </Suspense>
      </button>
      <button type="button" onClick={() => open('search')}>
        {Icon.search}
        <span>Search</span>
      </button>
      <a
        href={whatsappLink('Namaste, I would like help choosing a murti.')}
        target="_blank"
        rel="noopener noreferrer"
        onClick={() => trackWhatsAppClick('tabbar')}
      >
        {Icon.chat}
        <span>WhatsApp</span>
      </a>
    </nav>
  );
}

function TabCartLabel() {
  const original = useAsyncValue() as CartApiQueryFragment | null;
  const cart = useOptimisticCart(original);
  const n = cart?.totalQuantity ?? 0;
  return <span>{n > 0 ? `Cart (${n})` : 'Cart'}</span>;
}
