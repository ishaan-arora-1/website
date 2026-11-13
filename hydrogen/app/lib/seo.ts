import {SITE} from './site';

type Img = {url: string; width?: number | null; height?: number | null} | null;

const clip = (s: string, n: number) =>
  s.length <= n ? s : s.slice(0, n - 1).replace(/\s+\S*$/, '') + '…';

/** Strip tags/entities from rich text so it can be used in a meta description. */
export const plain = (html?: string | null) =>
  (html ?? '')
    .replace(/<[^>]+>/g, ' ')
    .replace(/&nbsp;/g, ' ')
    .replace(/&amp;/g, '&')
    .replace(/\s+/g, ' ')
    .trim();

export function pageMeta(opts: {
  title: string;
  description: string;
  path: string;
  image?: Img;
  type?: 'website' | 'product' | 'article';
  noindex?: boolean;
  jsonLd?: object | object[];
}) {
  const url = SITE.url + opts.path;
  const description = clip(opts.description, 158);
  const tags: Array<Record<string, unknown>> = [
    {title: opts.title},
    {name: 'description', content: description},
    {tagName: 'link', rel: 'canonical', href: url},
    {property: 'og:site_name', content: SITE.name},
    {property: 'og:type', content: opts.type ?? 'website'},
    {property: 'og:title', content: opts.title},
    {property: 'og:description', content: description},
    {property: 'og:url', content: url},
    {name: 'twitter:card', content: 'summary_large_image'},
  ];
  if (opts.image?.url) {
    tags.push({property: 'og:image', content: opts.image.url});
    tags.push({name: 'twitter:image', content: opts.image.url});
  }
  if (opts.noindex) tags.push({name: 'robots', content: 'noindex'});
  if (opts.jsonLd) {
    tags.push({'script:ld+json': opts.jsonLd});
  }
  return tags;
}

export const orgJsonLd = {
  '@context': 'https://schema.org',
  '@type': 'Organization',
  name: SITE.name,
  url: SITE.url,
  logo: SITE.url + '/favicon.svg',
  description: SITE.homeDescription,
  address: {'@type': 'PostalAddress', addressLocality: 'Jaipur', addressRegion: 'Rajasthan', addressCountry: 'IN'},
  contactPoint: [{'@type': 'ContactPoint', contactType: 'sales', telephone: '+' + SITE.whatsapp, availableLanguage: ['en', 'hi']}],
};
