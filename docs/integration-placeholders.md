# Integration Placeholders and Activation Guide

This project ships with integration-ready scaffolding for all external dependencies that require account setup, API keys, or business verification.

**As of the Dawn migration**, the theme is built on Shopify's official Dawn base
(`shopify/theme`) with our murti-business sections layered on top. See
`docs/dawn-migration-notes.md` for what changed and why. The previous fully
custom theme is preserved at `shopify/theme-legacy-custom` for reference only —
it is not used by the store.

## Payments

- Razorpay (India): configure in Shopify admin under payment providers after Razorpay business KYC is complete.
- PayPal (international): configure in Shopify admin using your production PayPal account.
- Stripe (optional for some regions): keep as optional fallback.
- Bank transfer / NEFT: add manual payment method details in Shopify settings and policy content.

## Shipping

- India: Shiprocket/Shyplite should be connected via app or custom app endpoint.
- International: DHL/FedEx live rates are wired through
  `settings.shipping_api_endpoint` (default `/apps/shipping-estimator`, i.e. a
  Shopify **app proxy**).
- The estimator appears on the **product page** (Murti material & specs
  section), the **cart page**, and the **shipping policy page**.

### Switching the estimator to live rates

1. Stand up an app-proxy endpoint that accepts
   `GET ?country=<name>&grams=<int>&variant_id=<id>` and returns JSON:
   `{"rate": "₹450", "eta": "6-9 days"}` (either key may be omitted).
2. Set **Theme settings → Brand & business info → Shipping estimator mode** to
   *Live API mode* and confirm the endpoint path.

Until then the estimator runs in fallback mode, showing the domestic and
international delivery windows from theme settings. If a live lookup fails or
returns nothing, the widget degrades to those same windows rather than showing
an error.

## Multi-currency and international

- Enable Shopify Markets for INR, USD, GBP, AED, CAD.
- Configure market-specific duties/taxes messaging.
- Theme already shows customs disclaimer and local-currency oriented messaging.

## WhatsApp support

- Set `whatsapp_number` in theme settings with country code (for example: `919000000000`).
- Product, cart, and contact page CTAs auto-link to WhatsApp.

## Analytics and search

- GA4: add `ga4_measurement_id` in theme settings.
- Search Console: add verification token in theme settings.
- Submit Shopify sitemap to Google and Bing after domain go-live.

## Google Business Profile and local SEO

- Complete Google Business verification externally.
- Keep NAP (name, address, phone) consistent with theme settings values.

## Email flows and retention

- Email popup is active and collects subscriber emails.
- Connect Klaviyo or Mailchimp automation for:
  - welcome email sequence
  - abandoned cart sequence

## Google Shopping

- Install the **Google & YouTube** channel from the Shopify App Store and
  connect the Merchant Center account. The feed is generated and served by that
  channel — there is nothing for the theme to render, so the previous
  `google_shopping_feed_url` theme setting has been removed (it was inert).
- Validate product feed fields (title, GTIN/MPN where available, image URLs, prices).
- The product JSON-LD emitted by `snippets/product-schema-jsonld.liquid` uses a
  plain decimal price (e.g. `"12999.00"`), which is what Merchant Center and
  Google rich results require.

## Checkout and order confirmation

- Shopify checkout is hosted; gateway activation and shipping methods are admin-side.
- Update Shopify notification templates for order confirmation messaging:
  - fragile-safe packaging reminder
  - custom order balance payment reminder where applicable
- `templates/page.thank-you.json` is a plain content page for post-checkout
  messaging (e.g. linked from a redirect or email) — it is **not** Shopify's
  real order confirmation screen. The actual checkout success page is
  controlled by Shopify Checkout settings (Settings → Checkout), not by the
  theme, unless you're on Shopify Plus with checkout.liquid access.

## Required product metafields (create these in Shopify Admin → Settings → Custom data → Products)

The `product-murti-details` section and size chart read from these metafields.
None of them are auto-created — the store owner or whoever loads the catalog
needs to define them once, then fill them in per product:

- `custom.material` (single line text) — e.g. "White Makrana marble".
- `custom.finish` (single line text) — e.g. "Hand-painted", "Antique gold".
- `custom.dimensions_cm` (single line text) — e.g. "60 x 30 x 20".
- `custom.origin_city` (single line text, optional) — defaults to the theme's
  `meta_city` setting if left blank.
- `custom.size_chart_json` (JSON) — optional array of
  `{"size": "24 inch", "height_cm": "61", "weight": "18 kg"}` objects, for
  products where size varies by more than just price/availability. If this
  metafield is empty, the section automatically falls back to listing each
  variant's price/availability instead.
- Product **weight** is not a metafield — set it on each variant directly
  (Admin → Product → Variant → Weight) so both the theme's spec table and
  Shopify's real shipping-rate calculation use the same number.

## Collection filtering (deity / material / size / price)

Dawn's collection template uses Shopify's native filtering (facets), which is
far more reliable than a hand-built filter form. To activate real filters:

1. Install the free **Search & Discovery** app from the Shopify App Store
   (usually pre-installed).
2. In the app, go to the collection(s) → Filters, and add filters for the
   product metafields/tags you want customers to filter by (e.g. deity via
   tags, material via the `custom.material` metafield, price — built in).
3. No theme code changes are needed once filters are configured — they appear
   automatically because `enable_filtering: true` is already set in
   `templates/collection.json`.

## Custom order form notifications and file attachments

- The custom order form (`sections/custom-order-form.liquid`) uses Shopify's
  native contact form. Submissions are emailed to whichever address is set in
  **Admin → Settings → Notifications → Staff order notifications /
  Customer contact recipients** — there is no theme setting that can override
  this; it must be set in Admin. (The former `custom_order_notify_email` theme
  setting has been removed for exactly this reason: the native contact form has
  no recipient override, so that setting could never have taken effect.)
- Shopify's native contact form **cannot reliably deliver file attachments**
  (it isn't a multipart-capable endpoint). The reference-photo file input on
  the form is best-effort only. The on-page copy already tells customers to
  also send their photo via WhatsApp or email. For guaranteed in-form file
  delivery, install one of the form apps already suggested in the
  requirements doc (Hulk Forms, Infinite Options, or a Typeform/Jotform embed)
  and swap the section's form action accordingly.
