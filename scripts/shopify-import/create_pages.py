#!/usr/bin/env python3
"""Create the Shopify pages that the theme's page templates are written for.

A `templates/page.about.json` template does nothing until a Page exists with
its template_suffix set to "about". This creates all thirteen.

Editorial policy applied here:

  * Nothing about the client's history, heritage, years in the craft or team is
    invented. Those paragraphs are left as explicit [TO WRITE] markers. Making
    up a founder story would be indistinguishable from the fake testimonials
    that were already removed from this theme.
  * The four legal pages (shipping, returns, privacy, terms) are created
    UNPUBLISHED. Publishing guessed policy terms is a genuine liability — the
    client has to supply the real return window, advance percentage and damage
    process first (see docs/client-information-request.md, Part 5).
  * Everything else is published so the storefront is navigable for review.

Usage:
    python3 scripts/shopify-import/create_pages.py --dry-run
    python3 scripts/shopify-import/create_pages.py
"""

import argparse
import importlib.util
import os
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("pusher", pathlib.Path(__file__).with_name("push_to_shopify.py"))
_pusher = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_pusher)

TODO = '<p><strong>[TO WRITE — client input needed]</strong> '

PAGES = [
    ("about", "About Us", True,
     TODO + "Founder story, how the business started, how many years or generations "
     "in the craft, and the Jaipur roots. Do not publish invented history.</p>"
     "<p>Nyochhavar makes hand-carved marble murtis in Jaipur — ready pieces and "
     "commissioned work, in white Makrana and black marble.</p>"),

    ("craftsmanship", "Our Craftsmanship", True,
     "<p>Every murti here is cut from a single block of marble and finished by hand. "
     "Nothing is cast, moulded or resin-filled.</p>" +
     TODO + "Describe each stage of your process, and send photographs of each one — "
     "sourcing the block, roughing out, detail carving, sanding, polishing, and the "
     "gold or silver work. The step-by-step section below is where those photos go.</p>"),

    ("how-it-works", "How Custom Orders Work", True,
     "<p>Commissioning a murti takes eight steps, from your first enquiry to the "
     "crate arriving at your door. The stages below set out what happens at each "
     "point and what we need from you.</p>"),

    ("custom-order", "Commission a Custom Murti", True,
     "<p>Tell us the deity, size, marble and finish you have in mind. We will come "
     "back within 24–48 hours with a quote and a realistic timeline.</p>"
     "<p>If you have a reference photograph, send it — it is the fastest way for us "
     "to understand what you want.</p>"),

    ("wip-gallery", "Work in Progress", True,
     "<p>Pieces currently being carved in our workshop. If you have commissioned a "
     "murti, this is where you can watch it take shape.</p>" +
     TODO + "Add current workshop photographs. This page only builds trust if the "
     "images are recent and change regularly.</p>"),

    ("testimonials", "Customer Reviews", True,
     "<p>What customers say about their murtis.</p>" +
     TODO + "Add real reviews only — name, city, what they bought, and their own "
     "words. Confirm each customer has agreed to their name and photo being "
     "published. The placeholder reviews that shipped with this theme were "
     "fabricated and have been deleted.</p>"),

    ("contact", "Contact Us", True,
     "<p>Questions about a piece, a commission, or an order in transit — reach us "
     "any of these ways and we will reply the same working day.</p>" +
     TODO + "Confirm the phone number, WhatsApp number, email, showroom address and "
     "opening hours. These are deliberately blank in theme settings until you supply "
     "them, because inconsistent business details damage local search ranking.</p>"),

    ("thank-you", "Thank You", True,
     "<p>Thank you for your order. You will receive a confirmation email shortly "
     "with your order number and details.</p>"
     "<p>Your murti will be crated and foam-packed before dispatch. We will send "
     "tracking details as soon as it ships.</p>"),

    ("faq", "Frequently Asked Questions", True,
     "<p>Common questions about ordering, custom commissions, shipping and packing. "
     "If your question is not answered here, message us and we will help.</p>"),

    # --- legal pages: created UNPUBLISHED, real terms required -------------
    ("shipping-policy", "Shipping Policy", False,
     TODO + "Confirm before publishing: domestic and international delivery windows, "
     "whether shipping is included in the price or charged separately, which "
     "countries you ship to, and whether shipments are insured.</p>"),

    ("returns-refunds", "Returns &amp; Refunds", False,
     TODO + "Confirm before publishing: the return window for ready stock, who pays "
     "return shipping, whether custom orders are refundable once work has begun, the "
     "damage-in-transit claim process and its time limit, and whether international "
     "returns are accepted at all.</p>"),

    ("privacy-policy", "Privacy Policy", False,
     TODO + "Needs a real privacy policy naming your business as the data "
     "controller. Shopify can generate a starting draft under Settings → Policies; "
     "have it reviewed before publishing.</p>"),

    ("terms", "Terms &amp; Conditions", False,
     TODO + "Needs real terms of sale, including custom-order advance percentage, "
     "cancellation terms and governing jurisdiction. Have these reviewed before "
     "publishing.</p>"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    _pusher.load_env()
    store = os.environ.get("SHOPIFY_STORE")

    if args.dry_run:
        for handle, title, pub, _ in PAGES:
            state = "published" if pub else "DRAFT"
            print(f"  {handle:<18} {title:<32} [{state}]")
        print(f"\nwould create {len(PAGES)} pages on {store or '<store unset>'}")
        return

    cid, secret = os.environ.get("SHOPIFY_CLIENT_ID"), os.environ.get("SHOPIFY_CLIENT_SECRET")
    if not (store and cid and secret):
        sys.exit("SHOPIFY_STORE, SHOPIFY_CLIENT_ID and SHOPIFY_CLIENT_SECRET must be set.")
    api = _pusher.Shopify(store, _pusher.fetch_token(store, cid, secret))

    existing = {p["handle"] for p in api.call("GET", "/pages.json?limit=250")["pages"]}

    for handle, title, published, body in PAGES:
        if handle in existing:
            print(f"exists, skipping: {handle}")
            continue
        api.call("POST", "/pages.json", {"page": {
            "title": title,
            "handle": handle,
            "body_html": body,
            "template_suffix": handle,
            "published": published,
        }})
        print(f"created: {handle:<18} [{'published' if published else 'DRAFT'}]")
        time.sleep(0.5)

    print("\nLegal pages were created as drafts on purpose — supply real terms "
          "before publishing them.")


if __name__ == "__main__":
    main()
