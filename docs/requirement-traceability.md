# Requirement Traceability Checklist

> **Note:** The theme was rebuilt on Shopify's Dawn base — see
> `docs/dawn-migration-notes.md` for what changed and for the post-migration
> audit fixes. File references below have been re-verified against the current
> `shopify/theme/` tree.

Status legend:
- `[x]` implemented in this repository
- `[~]` implemented as scaffolding + requires external account activation
- `[>]` external business/account action (cannot be completed in code-only mode)

## 1) Platform Recommendation

- [x] Shopify-first architecture implemented (`shopify/theme/*`).
- [x] Mobile-first storefront and responsive layout.
- [x] Custom-order capable pages and workflow.
- [x] Multi-currency messaging and integration hooks.
- [x] WooCommerce alternative documented as non-selected option.

## 2) Site Architecture Pages

### Core commerce pages
- [x] Home page with hero, featured categories, bestsellers, trust badges (`templates/index.json`).
- [x] Shop/all products with filter UI for deity/material/size/price (`templates/collection.json` → `sections/main-collection-product-grid.liquid`, native Shopify facets).
- [x] Deity collection support (seed handles for Ganesh Ji, Radha Krishna, Shiv Ji, Hanuman Ji, Durga Maa, Ram Darbar, Sai Baba, Lakshmi Ji, Buddha, Saraswati Maa, others) (`data/collections.seed.json`).
- [x] Product detail page with multi-image support, size/variant selector, material details, WhatsApp CTA, related products (`sections/main-product.liquid`, `sections/product-murti-details.liquid`, `sections/related-products.liquid`).
- [x] Cart page (`templates/cart.json` → `sections/main-cart-items.liquid`, `sections/main-cart-footer.liquid`, `sections/cart-shipping-info.liquid`).
- [~] Checkout page support prepared; final gateway/shipping activation in Shopify admin.
- [~] Order confirmation/thank-you behavior documented for Shopify notification templates (`docs/integration-placeholders.md`).

### Custom/commission pages
- [x] Custom order landing page (`templates/page.custom-order.json`).
- [x] How it works page with 3-step visual (`templates/page.how-it-works.json`, `sections/how-it-works-steps.liquid`).
- [x] Custom order intake form includes deity, size, material, color, base, instructions, reference upload, budget, timeline (`sections/custom-order-form.liquid`).
- [x] Work-in-progress gallery (`templates/page.wip-gallery.json`, `sections/wip-gallery.liquid`).

### Brand and trust pages
- [x] About page template (`templates/page.about.json`).
- [x] Manufacturing/craftsmanship page template (`templates/page.craftsmanship.json`).
- [x] Testimonials page with photo-ready cards (`templates/page.testimonials.json`, `sections/testimonials-grid.liquid`).
- [x] Contact page with phone, WhatsApp, email, map embed, showroom address (`templates/page.contact.json`, `sections/contact-details-map.liquid`).

### Policy and support pages
- [x] Shipping policy page (`templates/page.shipping-policy.json`).
- [x] Returns and refund policy page (`templates/page.returns-refunds.json`).
- [x] Privacy policy page (`templates/page.privacy-policy.json`).
- [x] Terms and conditions page (`templates/page.terms.json`).
- [x] FAQ page (`templates/page.faq.json`).

## 3) Must-Have E-Commerce Features

### 3.1 Payment gateways
- [~] Razorpay integration-ready implementation and storefront messaging.
- [~] PayPal/Stripe international gateway readiness.
- [~] Optional bank transfer/NEFT path documented for admin activation.

### 3.2 Shipping and delivery
- [~] Shiprocket/Shyplite integration placeholders.
- [~] DHL/FedEx API placeholder strategy.
- [x] Shipping cost calculator UI on product page, cart, and shipping policy page (`snippets/shipping-estimator.liquid`); fallback windows by default, live app-proxy rates when `shipping_estimator_mode` is set to API mode.
- [x] Fragile packing note implemented in storefront messaging.
- [x] Estimated delivery timeline shown up-front on product and cart (domestic + international windows from theme settings).
- [x] Custom-order dispatch rule (balance before dispatch) visible in cart/custom pages.

### 3.3 Custom/commission order flow
- [x] Step 1 intake submission.
- [x] Step 2 quote in 24-48h.
- [x] Step 3 50% advance payment stage.
- [x] Step 4 production begins stage.
- [x] Step 5 progress photos stage.
- [x] Step 6 customer approval stage.
- [x] Step 7 balance payment stage.
- [x] Step 8 shipment and tracking stage.

### 3.4 International buyer features
- [~] Multi-currency readiness via Shopify Markets references.
- [~] Local-currency continuity prepared; final behavior controlled by Markets/payment configuration.
- [x] International shipping calculator UX with fallback estimator.
- [x] Customs and import duty disclaimer on product/cart.
- [x] WhatsApp contact flow for international buyers.
- [x] International-facing messaging avoids INR-only framing.

### 3.5 Product catalog requirements
- [x] Minimum 5 product photo requirement encoded in seed docs and product UX fallback text.
- [x] Neutral-background primary image guidance captured in seed notes.
- [x] Product video supported natively as Shopify product media (`snippets/product-media.liquid`) plus the standalone `sections/video.liquid`.
- [x] Product variants support (size and finish).
- [x] Weight and dimensions fields included via metafield references and seed requirements.
- [x] SEO title pattern captured in seeded catalog data.

## 4) SEO and Discoverability Baseline

### 4.1 Technical SEO
- [~] Search Console token slot implemented in theme settings.
- [~] GA4 measurement ID slot and script hook implemented.
- [>] Sitemap submission to Google/Bing is post-deploy admin action.
- [x] Canonical URLs in meta snippet.
- [x] Product schema JSON-LD.
- [x] Breadcrumb schema JSON-LD.
- [x] WebP/performance guidance included in implementation docs.
- [x] Mobile-responsive layout implemented.

### 4.2 On-page SEO
- [x] Keyword-rich collection title logic scaffolded in SEO snippet.
- [x] Meta description handling for all pages.
- [x] Alt text paths for product/category images in section templates.
- [x] Unique H1 in key templates/sections.
- [x] Internal linking patterns (product->collection, About/brand pages, policy links in footer).

### 4.3 Local and maps SEO
- [>] Google Business Profile claim/verify is external action.
- [x] Geo meta tags (Jaipur, IN-RJ) from settings (`snippets/geo-meta-tags.liquid`); region uses the ISO 3166-2 `meta_region_code` setting, with optional lat/long for `geo.position`/`ICBM`.
- [x] Google Maps embed on contact page.
- [x] NAP centralized in theme settings.
- [x] Google review CTA in testimonials section.

### 4.4 Starter keyword strategy
- [x] India and international starter keyword intent reflected in collection/product/blog copy scaffolds.

## 5) Phase-Coverage Requirements

### Phase 1 requirements (foundation)
- [x] Theme setup + branding controls.
- [x] Core pages scaffolded.
- [x] Catalog structure + seeded data.
- [~] Razorpay and PayPal activation points prepared.
- [~] Shiprocket integration points prepared.
- [x] Mobile optimization and baseline SEO.

### Phase 2 requirements (commerce depth)
- [x] Custom intake + workflow pages.
- [~] Multi-currency with geo-switch readiness.
- [~] International shipping API readiness.
- [x] WhatsApp widget-style CTAs throughout journey.
- [x] Testimonials/manufacturing/policy pages.
- [~] Search Console and GA4 hookup points.
- [>] Google Business profile verification remains external.
- [x] Product + breadcrumb schema added.

### Phase 3 requirements (growth layer)
- [x] Email capture popup (`sections/email-capture-popup.liquid`) with working post-signup suppression and Escape-to-close.
- [~] Abandoned cart automation connector documented.
- [x] Blog section scaffolding for festival content.
- [~] Instagram embed placeholder.
- [x] Product video embeds.
- [>] Google Shopping feed via the Google & YouTube sales channel (app-side; no theme setting — see `docs/integration-placeholders.md`).
- [x] Wishlist local-storage scaffold.
- [x] WIP gallery.
- [x] Cross-sell/upsell sections.

## 6) Budget and planning transparency

- [x] Build is structured to fit requirement scope while separating code work from account-creation tasks.
- [x] External account dependencies documented to avoid hidden blockers.

## 7) Action Items This Week (from requirements doc)

- [>] Domain registration: external task.
- [>] Shopify account trial/opening: external task.
- [>] Razorpay business account and KYC: external task.
- [>] Product photography collection: external task.
- [>] Product master sheet completion: external task (seed templates provided in `data/*`).
- [>] Google Business Profile verification: external task.
- [>] Brand assets handoff (logo/colors/fonts): external task.
- [~] Go-live gate (payment + >=20 products + shipping tests) documented in go-live checklist.
- [>] Real INR 1 transaction test on Razorpay and PayPal: external post-activation test.
- [x] Custom order form workflow built and ready for end-to-end test once notification paths are activated.
