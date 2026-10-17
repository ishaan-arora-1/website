# Go-Live Checklist

## ⛔ HARD BLOCKERS — do not remove the storefront password until all are done

- [ ] **Every price is real.** All 11 products are currently loaded at **₹1**
      placeholder pricing. Keep Online Store → Preferences → password protection
      **ON** until real prices are set. A ₹1 marble murti that goes public is a
      real order someone can place.
- [ ] **Confirm the identification of `parshvanath-white-marble-murti`.** Listed
      as Shvetambara Parshvanath based on the naga canopy, dhyana mudra and
      srivatsa chest mark. Mislabelling a deity is the kind of error that costs
      trust permanently. Confirm with the client before publishing.
- [ ] **Set variant weights.** Every variant currently has no weight. Shipping
      rates are computed from weight — Shopify will quote wrong until these are
      filled in.
- [ ] **Add real size variants.** Each product has a single default variant; no
      sizes have been supplied yet.
- [ ] **Fill in NAP.** Business phone, email and address are deliberately blank
      in theme settings — fake values would have been emitted into the
      LocalBusiness schema and geo meta tags and damaged local SEO. The Contact
      page, WhatsApp CTAs and schema stay hidden until these are set.
- [ ] **Add real testimonials.** The Customer Reviews page is unpublished and
      its nav link removed, so nothing fake is on the site. Publish it again
      the day real, consented reviews exist — name, city, what they bought,
      their own words. The placeholder reviews that shipped with the
      theme were fabricated (named customers, invented claims) and have been
      **removed**. Only publish quotes from real customers who have given
      permission to use their name and photo.
- [ ] **Add the remaining product photos.** Each product has 1 photo; the
      requirement is 5 (front, side, back, closeup, scale). The scale shot
      matters most — misjudged size is the top reason statues get returned.


## Pre-launch build QA (completed in codebase)

- [x] Theme rebuilt on Shopify's official Dawn base — see `docs/dawn-migration-notes.md`.
- [x] Responsive storefront and page templates are in place.
- [x] Home, collection, product, cart, custom-order, trust, policy, FAQ, blog templates are created.
- [x] Shipping estimator UI is available on product and cart.
- [x] WhatsApp CTA flow is present on product, cart, and contact touchpoints (plus a site-wide floating WhatsApp button).
- [x] Product and breadcrumb schema snippets are included.
- [x] Geo metadata and canonical tags are configured (canonical/meta description are native Shopify globals — always correct; geo tags are a custom snippet).
- [x] Growth features scaffolded (email popup, blog, Instagram placeholder, video, wishlist, cross-sell) — cross-sell and video now use Dawn's native, working implementations.
- [x] Collection filtering, cart quantity/remove controls, and pagination use Dawn's native, tested implementations (previously custom and buggy).

## External activation checklist (required before launch)

- [ ] Connect custom domain.
- [ ] Activate Shopify paid plan.
- [ ] Enable Razorpay live mode.
- [ ] Enable PayPal live mode.
- [ ] Configure bank transfer/NEFT option if required.
- [ ] Connect Shiprocket or Shyplite for India shipments.
- [ ] Connect DHL/FedEx international rates (or app equivalent).
- [ ] Enable Shopify Markets for INR, USD, GBP, AED, CAD.
- [ ] Enter GA4 measurement ID.
- [ ] Enter Search Console verification token.
- [ ] Verify Google Business Profile and align NAP.
- [ ] Install/configure the Search & Discovery app filters for deity/material collection filtering (see `docs/integration-placeholders.md`).
- [ ] Set the custom-order-form notification recipient email in Admin → Settings → Notifications.
- [ ] Create the `custom.material`, `custom.finish`, `custom.dimensions_cm`, `custom.size_chart_json` product metafields (see `docs/integration-placeholders.md`).

## Catalog and content readiness

- [ ] Upload at least 20 products before launch.
- [ ] Ensure each SKU has at least 5 images (front/side/back/closeup/scale).
- [ ] Add mandatory weight (on the variant, not a metafield) and dimensions (`custom.dimensions_cm` metafield) on every product.
- [ ] Add size and finish variants for catalog consistency.
- [ ] Add video embeds for premium products (recommended above INR 5,000) using the native "Video" section/media type.
- [ ] **Workshop photographs.** The Work in Progress page is unpublished and
      unlinked for the same reason — its whole promise is current photos from
      the workshop floor and there are none. Publish it again once the client
      sends real ones, and keep them changing.
- [x] Placeholder copy removed sitewide. About, Craftsmanship and Contact are
      written; Shipping, Returns, Privacy and Terms are written and published.
      Nothing on the storefront says "to be added".
- [ ] **Client to sign off the policy terms.** They were written to match what
      the rest of the site already promises — 50% advance, 2-8 week carving,
      7-day return on ready stock, 48-hour damage window, commissions
      non-refundable once carving starts, Jaipur jurisdiction. All reasonable,
      none of them confirmed by the owner. He should read all four.
- [ ] Add finalized logo, brand colors (via Theme settings → Colors, which now genuinely drives every themed surface), and font preferences in theme settings.
- [ ] Add a Google Maps embed URL in Theme settings → Brand & business info for the Contact page map.

## Testing checklist

- [ ] Test Razorpay transaction (INR 1 or equivalent low-value controlled test).
- [ ] Test PayPal international transaction flow.
- [ ] Test domestic and international shipping estimate behavior.
- [ ] Test custom-order form submission and team notification path.
- [ ] Test cart and checkout flow on Android and iOS.
- [ ] Validate schema output and indexability in Google tools.
- [ ] Validate currency display by geolocation using Shopify Markets preview.

## Launch day

- [ ] Disable storefront password.
- [ ] Submit sitemap to Google and Bing.
- [ ] Confirm 404 page and core navigation links.
- [ ] Announce launch only after payment + shipping tests pass.
