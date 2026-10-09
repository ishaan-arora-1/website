#!/usr/bin/env python3
"""Replace the placeholder catalogue with the founder's real one.

What this does, in order:
  1. creates the collections in data/nyochhavar-catalog.json
  2. creates each product with the founder's title, description and SEO text
  3. attaches the normalised photographs from build/products/
  4. writes custom.available_sizes and custom.price_note metafields, which the
     "Request a quote" section reads
  5. sets products the founder has no photograph for to DRAFT
  6. moves superseded placeholder products to DRAFT rather than deleting them

Nothing is deleted. Old products are archived to draft so they vanish from the
storefront but remain recoverable in Admin.

Prices are deliberately not set. Every product carries a single variant at 0
with inventory untracked; the storefront runs in quote mode and never shows a
price. See the catalogue file's _notes for why.

Usage:
    python3 scripts/shopify-import/import_founder_catalog.py --dry-run
    python3 scripts/shopify-import/import_founder_catalog.py
"""

import argparse
import base64
import importlib.util
import json
import os
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
IMAGES = ROOT / "build" / "products"
CATALOG = ROOT / "data" / "nyochhavar-catalog.json"

_spec = importlib.util.spec_from_file_location(
    "pusher", pathlib.Path(__file__).with_name("push_to_shopify.py"))
_p = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_p)

# catalogue handle -> image file(s) in build/products, first one is the main image
IMAGE_MAP = {
    "mahaveer-parshvanath-bhagwan-murti": ["Mahaveer Parshavnath Bhagwan.jpg"],
    "swaminarayan-akshar-purushottam-murti": [
        "Swaminarayan.jpg", "Swaminarayan (1).jpg", "Swaminarayan (2).jpg"],
    "maa-durga-murti": ["Maa Durga.jpg"],
    "radha-krishna-murti": ["Radha krishna.jpg"],
    "maha-kali-murti": ["Maa Maha Kali.jpg"],
    "hanuman-ji-murti": ["Hanumanji.jpg"],
    "hanuman-ji-sanjeevani-mudra-murti": ["Hanumanji sanjeevni Mudra.jpg"],
    "bhagwan-vishnu-ji-murti": ["Bhagwan Vishnu.jpg"],
    "shri-nath-ji-murti": ["Shri Nath Ji.jpg"],
    "giridhar-lal-ji-murti": ["Giridhar Lal  Ji.jpg"],
    "meldi-mata-murti": ["Meldi Mata.jpg"],
    "dwarkadheesh-ji-murti": ["Dwarkadheesh ji murti.jpg"],
    "ram-darbar-murti": ["Ram Darbar.jpg"],
}

# Placeholder products from the first photo set that the founder's catalogue
# supersedes. Drafted, not deleted.
SUPERSEDE = [
    "vishnu-ji-white-marble-murti",
    "swaminarayan-white-marble-murti",
    "radha-krishna-temple-style-marble-murti",
    "radha-krishna-gold-work-marble-murti",
    "shrinathji-black-marble-murti",
    "parshvanath-white-marble-murti",
    "ram-darbar-white-marble-set",
    "hanuman-ji-white-marble-murti",
]

# Real products with photographs that are NOT in the founder's written list.
# Left alone until he confirms whether they stay.
AWAITING_CONFIRMATION = [
    "saraswati-maa-white-marble-murti",
    "shiv-parivar-white-marble-murti",
    "krishna-black-marble-murti",
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    data = json.loads(CATALOG.read_text())
    vendor = data.get("vendor", "")

    if args.dry_run:
        print(f"{'handle':<44}{'status':<9}{'images':<8}sizes")
        for p in data["products"]:
            imgs = IMAGE_MAP.get(p["handle"], [])
            missing = [i for i in imgs if not (IMAGES / i).exists()]
            mark = f"{len(imgs)}" + ("!" if missing else "")
            print(f"  {p['handle'][:42]:<42}{p['status']:<9}{mark:<8}{len(p['sizes'])}")
            for mi in missing:
                print(f"      MISSING IMAGE: {mi}")
        print(f"\nwould draft {len(SUPERSEDE)} superseded products")
        print(f"would leave {len(AWAITING_CONFIRMATION)} products untouched (await founder)")
        return

    _p.load_env()
    store = os.environ.get("SHOPIFY_STORE")
    cid, sec = os.environ.get("SHOPIFY_CLIENT_ID"), os.environ.get("SHOPIFY_CLIENT_SECRET")
    if not (store and cid and sec):
        sys.exit("SHOPIFY_STORE / SHOPIFY_CLIENT_ID / SHOPIFY_CLIENT_SECRET must be set.")
    api = _p.Shopify(store, _p.fetch_token(store, cid, sec))

    # ---- collections ------------------------------------------------------
    existing = {c["handle"]: c["id"]
                for c in api.call("GET", "/custom_collections.json?limit=250")["custom_collections"]}
    coll_ids = {}
    for c in data["collections"]:
        if c["handle"] in existing:
            coll_ids[c["handle"]] = existing[c["handle"]]
            print(f"collection exists: {c['handle']}")
        else:
            r = api.call("POST", "/custom_collections.json", {"custom_collection": {
                "title": c["title"], "handle": c["handle"],
                "body_html": c["description"], "published": True}})
            coll_ids[c["handle"]] = r["custom_collection"]["id"]
            print(f"created collection: {c['handle']}")
            time.sleep(0.5)

    # ---- products ---------------------------------------------------------
    have = {p["handle"]: p for p in api.call("GET", "/products.json?limit=250")["products"]}

    for p in data["products"]:
        handle = p["handle"]
        payload = {"product": {
            "title": p["title"], "handle": handle, "body_html": p["body"],
            "vendor": vendor, "product_type": p["deity"],
            "tags": ", ".join(p.get("tags", [])),
            "status": p["status"],
            "variants": [{
                "price": "0.00",          # never shown; the store is in quote mode
                "inventory_management": None,
                "inventory_policy": "continue",
                "requires_shipping": True,
            }],
        }}

        if handle in have:
            pid = have[handle]["id"]
            api.call("PUT", f"/products/{pid}.json",
                     {"product": dict(payload["product"], id=pid)})
            print(f"updated: {handle} [{p['status']}]")
        else:
            pid = api.call("POST", "/products.json", payload)["product"]["id"]
            print(f"created: {handle} [{p['status']}]")
        time.sleep(0.5)

        # metafields consumed by sections/product-quote.liquid
        for key, value, mtype in (
            ("available_sizes", json.dumps(p["sizes"]), "json"),
            ("price_note", p["price_note"], "single_line_text_field"),
        ):
            api.call("POST", f"/products/{pid}/metafields.json", {"metafield": {
                "namespace": "custom", "key": key, "value": value, "type": mtype}})
            time.sleep(0.4)

        # images
        current = {i["id"] for i in (have.get(handle, {}).get("images") or [])}
        if current:
            for iid in current:
                api.call("DELETE", f"/products/{pid}/images/{iid}.json")
                time.sleep(0.3)
        for pos, fname in enumerate(IMAGE_MAP.get(handle, []), start=1):
            f = IMAGES / fname
            if not f.exists():
                print(f"    ! missing image {fname}")
                continue
            api.call("POST", f"/products/{pid}/images.json", {"image": {
                "attachment": base64.b64encode(f.read_bytes()).decode(),
                "filename": fname.replace(" ", "-"),
                "alt": p["alt"], "position": pos}})
            print(f"    + image {fname}")
            time.sleep(0.6)

        cid_ = coll_ids.get(p["collection"])
        if cid_:
            try:
                api.call("POST", "/collects.json",
                         {"collect": {"product_id": pid, "collection_id": cid_}})
            except SystemExit:
                pass        # already in the collection
            time.sleep(0.4)

    # ---- retire superseded placeholders -----------------------------------
    print()
    for handle in SUPERSEDE:
        prod = have.get(handle)
        if not prod:
            continue
        api.call("PUT", f"/products/{prod['id']}.json",
                 {"product": {"id": prod["id"], "status": "draft"}})
        print(f"drafted superseded: {handle}")
        time.sleep(0.4)

    print("\nLeft alone pending the founder's answer:")
    for h in AWAITING_CONFIRMATION:
        print(f"  {h}  ({'present' if h in have else 'not found'})")


if __name__ == "__main__":
    main()
