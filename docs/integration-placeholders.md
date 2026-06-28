# Integration Placeholders and Activation Guide

This project ships with integration-ready scaffolding for all external dependencies that require account setup, API keys, or business verification.

## Payments

- Razorpay (India): configure in Shopify admin under payment providers after Razorpay business KYC is complete.
- PayPal (international): configure in Shopify admin using your production PayPal account.
- Stripe (optional for some regions): keep as optional fallback.
- Bank transfer / NEFT: add manual payment method details in Shopify settings and policy content.

## Shipping

- India: Shiprocket/Shyplite should be connected via app or custom app endpoint.
- International: DHL/FedEx live rates can be wired to `settings.shipping_api_endpoint`.
- UI fallback estimator already runs in theme JS when live API is unavailable.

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

- Set feed URL in `google_shopping_feed_url` after feed app is configured.
- Validate product feed fields (title, GTIN/MPN where available, image URLs, prices).

## Checkout and order confirmation

- Shopify checkout is hosted; gateway activation and shipping methods are admin-side.
- Update Shopify notification templates for order confirmation messaging:
  - fragile-safe packaging reminder
  - custom order balance payment reminder where applicable
