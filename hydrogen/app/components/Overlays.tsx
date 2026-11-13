import {useEffect, useState} from 'react';
import {useFetcher, useLocation} from 'react-router';
import {SITE, whatsappLink} from '~/lib/site';
import {Icon} from './Header';
import {trackNewsletter, trackWhatsAppClick} from './Tracking';

/** Floating WhatsApp button: the business's main sales route. */
export function WhatsAppFab() {
  return (
    <a
      className="fab"
      href={whatsappLink('Namaste, I would like help choosing a murti.')}
      target="_blank"
      rel="noopener noreferrer"
      aria-label="Chat with us on WhatsApp"
      onClick={() => trackWhatsAppClick('floating_button')}
    >
      {Icon.chat}
      <span>Chat with us</span>
    </a>
  );
}

const SEEN = 'nyo_news_seen';

/**
 * The newsletter popup from the reference: picture on top, one field.
 * It waits, shows once a week at most, never on cart or checkout paths, and
 * sits behind a plain close button. A popup that blocks the first screen on a
 * phone costs more in ranking and trust than it earns in sign-ups.
 */
export function NewsletterPopup() {
  const [open, setOpen] = useState(false);
  const {pathname} = useLocation();
  const fetcher = useFetcher<{ok?: boolean; error?: string}>();

  useEffect(() => {
    if (pathname.startsWith('/cart') || pathname.startsWith('/account')) return;
    try {
      const last = Number(localStorage.getItem(SEEN) || 0);
      if (Date.now() - last < 7 * 24 * 3600 * 1000) return;
    } catch {
      return;
    }
    const t = setTimeout(() => setOpen(true), 14000);
    return () => clearTimeout(t);
  }, [pathname]);

  const close = () => {
    setOpen(false);
    try {
      localStorage.setItem(SEEN, String(Date.now()));
    } catch {
      /* private mode */
    }
  };

  useEffect(() => {
    if (fetcher.data?.ok) {
      trackNewsletter();
      try {
        localStorage.setItem(SEEN, String(Date.now() + 30 * 24 * 3600 * 1000));
      } catch {
        /* ignore */
      }
    }
  }, [fetcher.data]);

  useEffect(() => {
    if (!open) return;
    const h = (e: KeyboardEvent) => e.key === 'Escape' && close();
    document.addEventListener('keydown', h);
    return () => document.removeEventListener('keydown', h);
  }, [open]);

  if (!open) return null;
  const done = fetcher.data?.ok;

  return (
    <div className="modal" role="dialog" aria-modal="true" aria-label="Join our list">
      <button className="modal__scrim" aria-label="Close" onClick={close} />
      <div className="modal__panel news">
        <button className="modal__close" aria-label="Close" onClick={close}>
          ×
        </button>
        <div className="news__img">
          <img
            src={`${SITE.cdn}ram-darbar-aarti-mandir.jpg?v=1792269648`}
            alt="A white marble Ram Darbar in a carved wooden mandir"
            loading="lazy"
          />
        </div>
        <div className="news__body">
          {done ? (
            <>
              <h2>Thank you</h2>
              <p>You are on the list. We will write when new pieces leave the workshop.</p>
              <button className="btn" onClick={close}>Continue browsing</button>
            </>
          ) : (
            <>
              <h2>New pieces, first look</h2>
              <p>
                Join the list for new arrivals and festival collections, and
                for the free mandir size and placement guide. No spam.
              </p>
              <fetcher.Form method="post" action="/api/newsletter" className="news__form">
                <label className="sr" htmlFor="news-email">Email address</label>
                <input id="news-email" name="email" type="email" required autoComplete="email" placeholder="Enter your email" />
                <button type="submit" className="btn" disabled={fetcher.state !== 'idle'}>
                  {fetcher.state !== 'idle' ? '…' : 'Join'}
                </button>
              </fetcher.Form>
              {fetcher.data?.error ? <p className="news__err">{fetcher.data.error}</p> : null}
              <p className="news__fine">
                We use your email only to send you our updates. Unsubscribe any time.
              </p>
              <a
                className="news__wa"
                href={whatsappLink('Namaste, please send me the mandir size guide.')}
                target="_blank"
                rel="noopener noreferrer"
                onClick={() => trackWhatsAppClick('newsletter_popup')}
              >
                Prefer WhatsApp? Message us instead.
              </a>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
