# What can be automated vs. what needs a human

A realistic split of the remaining work, so we don't plan around things the
tooling can't actually do.

## Shopify CLI — what it genuinely does

The Shopify CLI is a **theme** tool. Installed here: v4.5.2 (`shopify`).

| Command | What it does |
|---|---|
| `shopify theme dev` | Runs a local dev server against the real store with hot reload — a live preview URL |
| `shopify theme push` | Uploads `shopify/theme/` to the store (as a new unpublished theme, or overwrite) |
| `shopify theme pull` | Pulls changes a merchant made in the theme editor back into git |
| `shopify theme check` | Lints Liquid/JSON — already wired into this repo, currently 0 errors |
| `shopify theme console` | Liquid REPL against live store data — useful for debugging metafields |

**It requires a one-time browser login** (`shopify auth login`) that only you can
do — it's an OAuth flow in a browser. After that the session persists locally and
theme pushes are automatic.

## What the CLI cannot do (common misconception)

None of the following are theme operations, so `shopify theme *` will never
touch them:

- Creating products, collections, or variants
- Creating metafield **definitions** (`custom.material`, `custom.dimensions_cm`, …)
- Installing apps (Search & Discovery, Shiprocket, Google & YouTube)
- Configuring payment gateways (Razorpay, PayPal)
- Configuring shipping zones, rates, or carrier accounts
- Enabling Shopify Markets / multi-currency
- Notification templates and recipient emails
- Domain connection, plan selection, storefront password

## How the catalog actually gets loaded

Two workable routes. **Route A is the default recommendation.**

### Route A — CSV import (no credentials needed)
1. Client fills in the catalog spreadsheet (`docs/product-catalog-template.csv`).
2. I convert it to Shopify's product CSV format, including variants, weights,
   and SEO-optimised titles.
3. You upload it in Admin → Products → Import.

Limitation: Shopify's product CSV **cannot create metafields**. Material,
dimensions, and finish would need a second pass (Route B, or the free
Matrixify app, or manual entry).

### Route B — Admin API script (needs a token from you)
You create a **custom app** in Admin → Settings → Apps → Develop apps, grant it
`write_products`, and generate an Admin API access token. With that token a
script can create products, variants, collections, metafield definitions, and
metafield values in one pass — no manual second step.

**Important:** an Admin API token is a credential with full write access to your
catalog. Put it in a local `.env` that is gitignored — never paste it into chat
and never commit it. I'll write the script to read it from the environment so I
never need to see its value.

## What I will not do

I won't create accounts, enter KYC details, upload identity documents, or enter
payment/bank credentials anywhere — for Razorpay, PayPal, DHL, FedEx, Shiprocket,
the domain registrar, or Google. Those are yours (or the client's) to do
directly in each provider's own portal. I'll prepare everything around them:
the exact field values to enter, the theme settings, the policy copy, the
schema markup, and the test checklists.

## Realistic division of labour

| Work | Who |
|---|---|
| All theme code, sections, templates, styling | Claude |
| Catalog CSV generation + import script | Claude |
| SEO copy: titles, meta descriptions, alt text, collection copy | Claude (from client's product data) |
| Policy pages, FAQ, how-it-works copy | Claude (from client's decisions) |
| Metafield definitions + values | Claude via Admin API script, once token exists |
| Theme push + live preview | Claude via CLI, once you run `shopify auth login` once |
| Account creation + KYC (Razorpay, PayPal, DHL, Shiprocket, IEC) | You / client |
| Payment + shipping configuration in Admin | You (I'll give exact steps) |
| Google Business Profile verification | Client (postcard/phone verification) |
| Real ₹1 payment tests | You |

## Immediate unblock

1. Create the Shopify store (trial or paid) and note the `.myshopify.com` URL.
2. Run `shopify auth login` once, then I can push the theme and iterate against
   a live preview instead of reasoning about Liquid statically.
3. Send the client request in `docs/client-information-request.md`.
