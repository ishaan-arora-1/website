# Nyochhavar storefront (Hydrogen)

Custom React storefront on Shopify's Storefront API, replacing the Dawn theme.
Store: `r1eies-mx.myshopify.com` (primary domain nyochhavar.com).
Hydrogen storefront id: `1000185425`.

## Run locally

```bash
cd hydrogen
npm install
npm run dev          # http://localhost:3000
npm run typecheck
npm run build
```

`.env` is gitignored. It holds the storefront tokens (copy from Shopify admin →
Hydrogen → Nyochhavar → Storefront settings → Environments and variables).

| Variable | What it is |
| --- | --- |
| `PUBLIC_STORE_DOMAIN`, `PUBLIC_STOREFRONT_API_TOKEN`, `PRIVATE_STOREFRONT_API_TOKEN`, `PUBLIC_STOREFRONT_ID`, `SESSION_SECRET`, `PUBLIC_CUSTOMER_ACCOUNT_API_*`, `SHOP_ID` | From the Hydrogen channel |
| `PUBLIC_GA4_ID` | Google Analytics 4 measurement id (`G-J65XVWBHL8`) |
| `PUBLIC_META_PIXEL_ID` | Meta Pixel id. Not set yet |
| `PUBLIC_GOOGLE_ADS_ID` | Google Ads tag, `AW-XXXXXXXXXX`. Not set yet |
| `PUBLIC_GOOGLE_ADS_LEAD_LABEL` | Conversion label of the "WhatsApp click" conversion action. Not set yet |

Tracking turns itself on for each id that is present and does nothing for the
rest. Events: page view, view item, add to cart, begin checkout, search,
newsletter sign-up, and **WhatsApp click** (reported as a lead, since most sales
close in chat).

Set the same variables in Shopify admin → Hydrogen → Nyochhavar → Storefront
settings → Environments and variables, so the deployed site gets them too.

## Deploy to Oxygen

```bash
cd hydrogen
npx shopify hydrogen link --storefront "Nyochhavar"   # one-off; logs in with an emailed code
npx shopify hydrogen deploy
```

Then, in Shopify admin → Hydrogen → Nyochhavar, attach `nyochhavar.com` to the
production environment (Domains) when you are ready to cut over. Until then the
Dawn theme keeps serving the live site.

## Where things live

- `app/lib/site.ts` — name, WhatsApp number, homepage title/description, promises
- `app/lib/seo.ts` — meta/JSON-LD helpers; page titles live in each route
- `app/components/Commerce.tsx` — product card, quick view, size guide table
- `app/routes/_index.tsx` — homepage (carousel hero modelled on the reference video)
- `app/routes/pages.$handle.tsx` — content pages, FAQ, custom-order form (opens WhatsApp)
- Size guide: `/pages/size-guide` and the modal on product pages (edit `SIZE_ROWS`)
- Breakage replacement promise: announcement bar, product page, homepage band,
  returns page (the returns page text is in `scripts/shopify-import/write_site_copy.py`)
