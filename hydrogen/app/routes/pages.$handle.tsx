import {Link, useLoaderData} from 'react-router';
import {useState} from 'react';
import type {Route} from './+types/pages.$handle';
import {redirectIfHandleIsLocalized} from '~/lib/redirect';
import {pageMeta, plain} from '~/lib/seo';
import {CRAFT_STEPS, FAQ_ROWS, HOW_STEPS} from '~/lib/pages-data';
import {SITE, whatsappLink} from '~/lib/site';
import {PromiseStrip, SizeGuideTable, WhatsAppLink} from '~/components/Commerce';
import {trackWhatsAppClick} from '~/components/Tracking';

const TITLES: Record<string, {title: string; description: string}> = {
  about: {
    title: 'About Nyochhavar | Marble Murti Makers in Jaipur',
    description:
      'Nyochhavar is a Jaipur workshop that hand-carves Makrana marble murtis for homes and temples, in India and overseas. Meet the people behind the work.',
  },
  craftsmanship: {
    title: 'How a Marble Murti Is Carved | Craftsmanship | Nyochhavar',
    description:
      'From choosing the Makrana marble block to hand polishing and crating: how every Nyochhavar murti is carved by hand in Jaipur.',
  },
  'how-it-works': {
    title: 'How a Custom Murti Order Works | Nyochhavar',
    description:
      'Submit your request, get a quote in 24-48 hours, pay a 50% advance, see progress photos and receive a crated, insured murti.',
  },
  'custom-order': {
    title: 'Commission a Custom Marble Murti | Made to Your Size | Nyochhavar',
    description:
      'Commission a hand-carved marble murti made to the size of your mandir. Tell us the deity, size and finish and get a quote in 24-48 hours.',
  },
  faq: {
    title: 'Marble Murti FAQs | Shipping, Sizes, Payment | Nyochhavar',
    description:
      'Answers on custom orders, international shipping, packing, payment, returns and breakage replacement for hand-carved marble murtis.',
  },
  contact: {
    title: 'Contact Nyochhavar | Marble Murtis, Jaipur',
    description:
      'Talk to the Nyochhavar workshop in Jaipur on WhatsApp for sizes, quotes and custom murtis. We reply quickly.',
  },
  'returns-refunds': {
    title: 'Returns, Refunds and Breakage Replacement | Nyochhavar',
    description:
      'If a murti arrives broken, we replace it at no cost. Read how the breakage replacement promise, returns and refunds work.',
  },
  'shipping-policy': {
    title: 'Shipping and Insured Delivery | Nyochhavar',
    description:
      'Foam-packed, crated and insured shipping for marble murtis across India and overseas, with delivery timelines.',
  },
  'size-guide': {
    title: 'Murti Size Guide | Choose the Right Size for Your Mandir | Nyochhavar',
    description:
      'Match murti height to your mandir niche: a size chart, how to measure your mandir, and approximate marble weights.',
  },
};

export const meta: Route.MetaFunction = ({data}) => {
  if (!data) return [{title: 'Nyochhavar'}];
  const t = TITLES[data.page.handle];
  const jsonLd =
    data.page.handle === 'faq'
      ? {
          '@context': 'https://schema.org',
          '@type': 'FAQPage',
          mainEntity: FAQ_ROWS.map((r) => ({
            '@type': 'Question',
            name: r.q,
            acceptedAnswer: {'@type': 'Answer', text: plain(r.html)},
          })),
        }
      : undefined;
  return pageMeta({
    title: t?.title ?? data.page.seo?.title ?? `${data.page.title} | Nyochhavar`,
    description:
      t?.description ??
      (data.page.seo?.description || plain(data.page.body) || SITE.homeDescription),
    path: `/pages/${data.page.handle}`,
    noindex: data.page.handle === 'thank-you',
    jsonLd,
  });
};

export async function loader({context, request, params}: Route.LoaderArgs) {
  const handle = params.handle;
  if (!handle) throw new Error('Missing page handle');

  // The size guide lives in code (see components/Commerce), not in the admin.
  if (handle === 'size-guide') {
    return {page: {handle, id: 'size-guide', title: 'Size guide', body: '', seo: null}};
  }

  const {page} = await context.storefront.query(PAGE_QUERY, {
    variables: {handle},
    cache: context.storefront.CacheShort(),
  });
  if (!page) throw new Response('Not Found', {status: 404});
  redirectIfHandleIsLocalized(request, {handle, data: page});
  return {page};
}

export default function Page() {
  const {page} = useLoaderData<typeof loader>();
  const h = page.handle;

  return (
    <div className={`wrap page page--${h}`}>
      <header className="page__head">
        <p className="eyebrow">{h === 'size-guide' ? 'Size guide' : 'Nyochhavar'}</p>
        <h1>
          {h === 'size-guide' ? 'Choosing the right murti for your mandir' : page.title}
        </h1>
      </header>

      {h === 'returns-refunds' ? (
        <div className="callout">
          <p className="callout__h">Breakage replacement promise</p>
          <p>
            If a murti arrives broken, we carve and send a replacement at no
            cost to you. Photograph the crate before you open it, and message
            us within 48 hours of delivery.
          </p>
        </div>
      ) : null}

      {page.body ? <div className="rte page__body" dangerouslySetInnerHTML={{__html: page.body}} /> : null}

      {h === 'size-guide' ? (
        <>
          <p className="lede">
            A murti looks right when the niche gives it a little air above the
            crown and room at the sides. Find your niche height in the table
            and see the murti that suits it.
          </p>
          <SizeGuideTable />
          <p className="center">
            <WhatsAppLink className="btn" source="size_guide_page" message="Namaste, I need help choosing a murti size. My mandir niche measures (H × W × D): ">
              Get free sizing help on WhatsApp
            </WhatsAppLink>
          </p>
        </>
      ) : null}

      {h === 'craftsmanship' ? (
        <ol className="steps steps--stack">
          {CRAFT_STEPS.map((s) => (
            <li key={s.title}>
              <b>{s.title}</b>
              <span dangerouslySetInnerHTML={{__html: s.html}} />
            </li>
          ))}
        </ol>
      ) : null}

      {h === 'how-it-works' || h === 'custom-order' ? (
        <ol className="steps">
          {HOW_STEPS.map((s) => (
            <li key={s.title}><b>{s.title}</b><span>{s.text}</span></li>
          ))}
        </ol>
      ) : null}

      {h === 'faq' ? (
        <div className="acc acc--faq">
          {FAQ_ROWS.map((r) => (
            <details key={r.q}>
              <summary>{r.q}</summary>
              <div className="rte" dangerouslySetInnerHTML={{__html: r.html}} />
            </details>
          ))}
        </div>
      ) : null}

      {h === 'custom-order' ? <CustomOrderForm /> : null}
      {h === 'contact' ? <ContactBlock /> : null}

      {['about', 'craftsmanship', 'how-it-works', 'custom-order', 'shipping-policy'].includes(h) ? (
        <PromiseStrip compact />
      ) : null}
    </div>
  );
}

/**
 * Sales here close on WhatsApp, so the form composes the enquiry and opens the
 * chat with it filled in. Nothing is stored: there is no server to lose it on,
 * and the conversation is where the quote happens anyway.
 */
function CustomOrderForm() {
  const [sent, setSent] = useState(false);
  return (
    <form
      className="form"
      id="request"
      onSubmit={(e) => {
        e.preventDefault();
        const f = new FormData(e.currentTarget);
        const v = (k: string) => String(f.get(k) ?? '').trim() || '-';
        const msg = [
          'Namaste, I would like to commission a murti.',
          `Name: ${v('name')}`,
          `Deity / design: ${v('deity')}`,
          `Preferred height: ${v('size')}`,
          `Mandir niche (H x W x D): ${v('niche')}`,
          `Marble: ${v('material')}`,
          `Finish: ${v('finish')}`,
          `Budget: ${v('budget')}`,
          `Needed by: ${v('timeline')}`,
          `Notes: ${v('notes')}`,
        ].join('\n');
        trackWhatsAppClick('custom_order_form');
        window.open(whatsappLink(msg), '_blank', 'noopener');
        setSent(true);
      }}
    >
      <h2>Request a custom murti</h2>
      <p className="lede">
        Fill in as much as you can. This opens WhatsApp with your details ready
        to send, and we quote within 24-48 hours. You can attach reference
        photos in the chat.
      </p>
      <div className="form__grid">
        <label>Your name<input name="name" required autoComplete="name" /></label>
        <label>Deity / design<input name="deity" required placeholder="e.g. Ganesh Ji, Radha Krishna" /></label>
        <label>Preferred height<input name="size" placeholder="e.g. 18 inches" /></label>
        <label>Mandir niche (H × W × D)<input name="niche" placeholder="e.g. 22 × 16 × 12 inches" /></label>
        <label>Marble
          <select name="material" defaultValue="White Makrana marble">
            <option>White Makrana marble</option>
            <option>Black marble</option>
            <option>Green marble</option>
            <option>Not sure, need guidance</option>
          </select>
        </label>
        <label>Finish
          <select name="finish" defaultValue="Plain white marble">
            <option>Plain white marble</option>
            <option>Gold work</option>
            <option>Gold and silver work</option>
            <option>Not sure, need guidance</option>
          </select>
        </label>
        <label>Budget
          <select name="budget" defaultValue="Not sure yet">
            <option>Not sure yet</option>
            <option>₹35,000 – ₹60,000</option>
            <option>₹60,000 – ₹1,00,000</option>
            <option>₹1,00,000 – ₹2,00,000</option>
            <option>Above ₹2,00,000</option>
          </select>
        </label>
        <label>Needed by
          <select name="timeline" defaultValue="Flexible">
            <option>Flexible</option>
            <option>Within 1 month</option>
            <option>Within 3 months</option>
            <option>For a specific festival or date</option>
          </select>
        </label>
      </div>
      <label className="form__wide">Anything else
        <textarea name="notes" rows={4} placeholder="Gold work, base style, where it will stand, anything we should know" />
      </label>
      <button className="btn" type="submit">Send on WhatsApp</button>
      {sent ? <p className="form__ok">WhatsApp should have opened with your request. If it did not, message us on +{SITE.whatsapp}.</p> : null}
    </form>
  );
}

function ContactBlock() {
  return (
    <div className="contact">
      <div className="contact__card">
        <h2>The quickest way is WhatsApp</h2>
        <p>Sizes, quotes, progress photos and delivery all happen in chat. We reply as soon as we can, usually within minutes in working hours.</p>
        <WhatsAppLink className="btn" source="contact_page" message="Namaste, I would like to talk about a murti.">Chat on WhatsApp</WhatsAppLink>
        <p className="contact__line">+{SITE.whatsapp.slice(0, 2)} {SITE.whatsapp.slice(2)}</p>
      </div>
      <div className="contact__card">
        <h2>Prefer to commission?</h2>
        <p>Send the deity, size and finish through the request form.</p>
        <Link className="btn btn--ghost" to="/pages/custom-order#request">Request a custom murti</Link>
      </div>
    </div>
  );
}

const PAGE_QUERY = `#graphql
  query Page($language: LanguageCode, $country: CountryCode, $handle: String!)
  @inContext(language: $language, country: $country) {
    page(handle: $handle) {
      handle
      id
      title
      body
      seo { description title }
    }
  }
` as const;
