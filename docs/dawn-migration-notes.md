# Dawn Migration Notes

The theme was rebuilt on top of Shopify's official **Dawn** theme (free,
included with every Shopify plan, maintained by Shopify) instead of the
original fully custom build. This document explains what changed, what bugs
were fixed as a side effect, and what still needs real content before launch.

## Why

An audit of the original custom theme found several real bugs (empty
sections, a malformed collection filter parameter, no working cart
quantity/remove controls, no pagination, fake "related products", video
embeds that wouldn't parse most YouTube/Vimeo URLs). These are exactly the
class of problems that show up in code that has never run inside a real
Shopify store. Dawn has none of them — it ships on hundreds of thousands of
live stores and is maintained by Shopify itself. Building on Dawn costs
nothing extra (it's free on every plan) and all of the murti-business-specific
work (custom order form, WIP gallery, craftsmanship process, testimonials,
trust badges, contact/map, FAQ) carries over — none of it is Shopify-template
functionality, so nothing already built was wasted.

## What Dawn now provides natively (previously custom, previously buggy)

| Feature | Old custom theme | Now (Dawn) |
|---|---|---|
| Collection filtering (deity/material/size/price) | Broken filter param, price had no upper bound, no pagination | Native Shopify facets via Search & Discovery app + real pagination |
| Cart quantity/remove controls | Not implemented | Native, in `main-cart-items.liquid` |
| Related/cross-sell products | Static/fake block | Real Shopify Product Recommendations API (`related-products.liquid`) |
| Product video embed | Didn't parse most YouTube/Vimeo URLs | Native `video_url` setting type with proper ID extraction (`sections/video.liquid`) |
| Canonical URL / meta description | *Corrected finding*: `canonical_url` and `page_description` are native global Shopify Liquid objects, populated automatically by Shopify on every page — Dawn's own official `layout/theme.liquid` uses them exactly the same way we did. The earlier audit's claim that these were broken/undefined was **incorrect**. This was never actually a bug. | Unchanged — still native and correct |
| Accessibility, cart drawer, predictive search, native color-scheme system | Not implemented / hand-rolled | Native Dawn features |

## What's new/custom on top of Dawn

- `sections/custom-order-form.liquid` — deity, size, material, colour/finish, base, budget, timeline, reference photo, special instructions.
- `sections/how-it-works-steps.liquid` — 3-step summary + full 8-step commission process.
- `sections/wip-gallery.liquid`, `sections/craftsmanship-process.liquid`, `sections/testimonials-grid.liquid`, `sections/trust-badges.liquid`, `sections/contact-details-map.liquid` — all ship with real seed content by default so nothing renders empty.
- `sections/product-murti-details.liquid` — material/finish/weight/dimensions spec table, size chart (metafield-driven with a variant-table fallback), customs disclaimer, WhatsApp CTA, wishlist button.
- `sections/cart-shipping-info.liquid` — shipping estimator + fragile-packing note + customs disclaimer on the cart page.
- `sections/instagram-feed.liquid`, `sections/email-capture-popup.liquid` — ported from the custom theme with the empty-container and dismiss-persistence bugs fixed.
- FAQ page uses Dawn's own native `collapsible-content` accordion (real Q&A content included) instead of a hand-built accordion.
- `snippets/product-schema-jsonld.liquid`, `breadcrumb-schema-jsonld.liquid`, `local-business-schema-jsonld.liquid`, `geo-meta-tags.liquid`, `international-disclaimer.liquid`, `payment-methods.liquid`, `shipping-estimator.liquid`, `whatsapp-bubble.liquid` — all new, wired into `layout/theme.liquid` and the relevant templates.
- A **Brand & business info** settings group was appended to `config/settings_schema.json` (business identity, WhatsApp, shipping windows, local SEO, GA4/Search Console, growth toggles) — see `docs/integration-placeholders.md` for what still needs real values.
- Brand colors are now applied through Dawn's native color-scheme system (`config/settings_data.json` → `color_schemes`) instead of a separate, disconnected `primary_color`/`accent_color` setting — so changing brand colors in the theme editor now actually affects every themed surface (buttons, cards, badges), which was not true before.

## Bugs fixed during the port

- Wishlist button now restores saved state from `localStorage` on page load instead of always showing "Add to wishlist".
- Shipping-country comparison now trims whitespace before comparing.
- Instagram feed section renders a real container `div` with a documented, overridable id for the embed script to mount into.
- Video embeds now use Dawn's native YouTube/Vimeo ID extraction.

## Post-migration audit fixes

A second pass against the requirements document found and fixed the following:

| Issue | Impact | Fix |
|---|---|---|
| Product JSON-LD emitted `money_without_currency`, e.g. `"1,29,999.00"` | Google rejects a price containing separators — no rich results, and the Merchant Center feed would error | Price is now `variant.price \| divided_by: 100.0`, a plain decimal. `sku`/`image` are omitted rather than emitted null/empty, and `material` + `seller` were added |
| Wishlist button was nested inside the `whatsapp_number != blank` guard | Wishlist disappeared entirely on any store without a WhatsApp number set | Both CTAs now live in a `.murti-details__actions` wrapper, each guarded independently |
| `origin_city` row used `\| default: settings.meta_city` *inside* a non-blank check on the metafield | The documented fallback to the theme's city could never fire | Fallback is resolved before the check |
| `geo.region` was built by truncating the region *name* to 2 characters → `IN-Ra` | Invalid ISO 3166-2 code; the local-SEO signal was junk | New `meta_region_code` setting (default `RJ`); optional `meta_latitude`/`meta_longitude` add `geo.position`/`ICBM` |
| Email popup tested `form.posted_successfully?` *outside* the `{% form %}` block | Always false, so the popup re-appeared right after a successful signup | Success is marked from inside the form and read by `custom.js`, which also persists the dismissal. Escape-to-close added |
| Cart note keyed off `cart.attributes.custom_order`, which nothing ever set | The custom-order dispatch notice was dead code | Also detects a `Custom order` line-item property or a `custom-order` product tag, plus an explicit section toggle |
| `cart-shipping-info` was `enabled_on: ["cart"]` but `page.shipping-policy.json` used it | The estimator silently never rendered on the shipping policy page | `enabled_on` now includes `page`, and the empty-cart guard only applies on the cart template |
| Requirement 3.2 asks for the shipping calculator **and** delivery timeline on the product page | Both existed only on the cart | Estimator added to the product page; the domestic/international windows now print up-front instead of only after a form submit |
| `shipping_estimator_mode` ("Live API mode") was referenced nowhere in code | A merchant could flip the switch and nothing would change | `custom.js` now calls the app-proxy endpoint in API mode and degrades to the fallback windows on any failure |
| `custom_order_notify_email` and `google_shopping_feed_url` settings did nothing | Misleading controls in the theme editor | Removed; the schema now carries an accurate note pointing at Admin → Notifications |

`shopify theme check` passes with 0 errors. The remaining warnings are all in
stock Dawn files, plus the unavoidable remote-asset warning for Google's own
`gtag.js`.

## What still needs real content/setup before launch

- Real product catalog (the 20+ SKU minimum from the go-live checklist), each with weight set on the variant and, ideally, the `custom.material`/`custom.dimensions_cm`/`custom.finish` metafields filled in (see `docs/integration-placeholders.md`).
- Real photos for WIP gallery, craftsmanship process, and testimonials (currently placeholder copy with no images attached).
- Google Maps embed URL, logo, and final brand copy.
- Search & Discovery app filters configured for deity/material (see `docs/integration-placeholders.md`).
- A real notification-recipient email set in Shopify Admin for the custom order form.

## Where the old custom theme went

The original from-scratch theme is preserved untouched at
`shopify/theme-legacy-custom/` for reference/rollback. It is not referenced by
any Shopify theme upload — only `shopify/theme/` should ever be pushed to the
store.
