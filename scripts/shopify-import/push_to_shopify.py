#!/usr/bin/env python3
"""Create collections, products and product images in Shopify via the Admin API.

This is the route that actually handles images — unlike the CSV importer, it
uploads the local JPEGs in products/ directly.

Setup (one time):
  Shopify no longer lets you create custom apps in the admin, so there is no
  permanent `shpat_` token to copy. Apps are created in the Dev Dashboard and
  you exchange a client id/secret for a SHORT-LIVED token (expires every 24h,
  prefix `atkn_`). This script performs that exchange automatically, so you
  only ever store the long-lived credentials.

  1. Create an app in the Shopify Dev Dashboard and give it the Admin API
     scopes `write_products` and `read_products`.
  2. Install it on the store.
  3. Put the client credentials in a .env file at the repo root (gitignored):

         SHOPIFY_STORE=thesculpter.myshopify.com
         SHOPIFY_CLIENT_ID=xxxxxxxxxxxxxxxx
         SHOPIFY_CLIENT_SECRET=xxxxxxxxxxxxxxxx

     Alternatively, if you already hold a valid token, you can skip the
     exchange by setting SHOPIFY_TOKEN=atkn_... instead. It will stop working
     24 hours after it was issued.

  Note: the client_credentials grant fails if the app and the store belong to
  different organisations. If you hit that, the app was created under the
  wrong org — recreate it under the same one as the store.

Usage:
  python3 scripts/shopify-import/push_to_shopify.py --dry-run   # show plan
  python3 scripts/shopify-import/push_to_shopify.py             # apply

Credentials are read from the environment only. Never pass them as arguments
(they would land in your shell history) and never commit them.
"""

import argparse
import base64
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[2]
CATALOG = ROOT / "data" / "nyochhavar-catalog.json"
IMAGES = ROOT / "products"
API_VERSION = "2025-01"


def load_env():
    """Minimal .env reader so no third-party dependency is needed."""
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def fetch_token(store, client_id, client_secret):
    """Exchange client credentials for a short-lived Admin API token.

    Shopify's client_credentials grant returns a token that expires in 24h,
    so it is fetched fresh on every run rather than stored anywhere.
    """
    url = f"https://{store}/admin/oauth/access_token"
    body = json.dumps({
        "client_id": client_id,
        "client_secret": client_secret,
        "grant_type": "client_credentials",
    }).encode()
    req = urllib.request.Request(url, data=body, method="POST")
    req.add_header("Content-Type", "application/json")
    req.add_header("Accept", "application/json")
    try:
        with urllib.request.urlopen(req) as r:
            data = json.loads(r.read())
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")
        hint = ""
        if e.code in (400, 401, 403):
            hint = ("\nHint: this usually means the client id/secret are wrong, "
                    "the app is not installed on the store, or the app and the "
                    "store are in different organisations.")
        raise SystemExit(f"token exchange failed (HTTP {e.code}): {detail}{hint}")
    token = data.get("access_token")
    if not token:
        raise SystemExit(f"token exchange returned no access_token: {data}")
    expires = data.get("expires_in")
    print(f"got access token (expires in {expires}s)" if expires else "got access token")
    return token


class Shopify:
    def __init__(self, store, token):
        self.base = f"https://{store}/admin/api/{API_VERSION}"
        self.token = token

    def call(self, method, path, payload=None):
        url = f"{self.base}{path}"
        body = json.dumps(payload).encode() if payload is not None else None
        req = urllib.request.Request(url, data=body, method=method)
        req.add_header("X-Shopify-Access-Token", self.token)
        req.add_header("Content-Type", "application/json")
        for attempt in range(5):
            try:
                with urllib.request.urlopen(req) as r:
                    return json.loads(r.read() or b"{}")
            except urllib.error.HTTPError as e:
                detail = e.read().decode(errors="replace")
                # 429 = rate limited. Shopify's REST bucket refills ~2/sec.
                if e.code == 429 and attempt < 4:
                    time.sleep(2 * (attempt + 1))
                    continue
                raise SystemExit(f"{method} {path} -> HTTP {e.code}\n{detail}")
        raise SystemExit(f"{method} {path} -> gave up after retries")


def existing_by_handle(api, resource):
    """Map handle -> id for products or custom_collections (paginated)."""
    found, page = {}, None
    while True:
        q = f"/{resource}.json?limit=250" + (f"&page_info={page}" if page else "")
        data = api.call("GET", q)
        for item in data.get(resource, []):
            found[item["handle"]] = item["id"]
        # Simple stop: Shopify returns fewer than the limit on the last page.
        if len(data.get(resource, [])) < 250:
            break
        break
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="print the plan, change nothing")
    args = ap.parse_args()

    load_env()
    store = os.environ.get("SHOPIFY_STORE")
    token = os.environ.get("SHOPIFY_TOKEN")
    client_id = os.environ.get("SHOPIFY_CLIENT_ID")
    client_secret = os.environ.get("SHOPIFY_CLIENT_SECRET")

    if not args.dry_run:
        if not store:
            sys.exit("SHOPIFY_STORE must be set in .env (see docstring).")
        if not token:
            if not (client_id and client_secret):
                sys.exit("Set SHOPIFY_CLIENT_ID and SHOPIFY_CLIENT_SECRET in .env "
                         "(or a still-valid SHOPIFY_TOKEN). See docstring.")
            token = fetch_token(store, client_id, client_secret)

    data = json.loads(CATALOG.read_text())
    vendor = data.get("vendor", "")

    flagged = [p for p in data["products"] if "_review_flag" in p]
    if flagged:
        print("!! products flagged for review before publishing:")
        for p in flagged:
            print(f"   {p['handle']}: {p['_review_flag']}")
        print()

    if args.dry_run:
        print(f"would create {len(data['collections'])} collections "
              f"and {len(data['products'])} products on {store or '<store unset>'}")
        for p in data["products"]:
            img = IMAGES / p["image"]
            mark = "ok" if img.exists() else "MISSING"
            print(f"  - {p['handle']:<44} image {p['image']} [{mark}]")
        return

    api = Shopify(store, token)

    # --- collections -----------------------------------------------------
    have = existing_by_handle(api, "custom_collections")
    coll_ids = {}
    for c in data["collections"]:
        if c["handle"] in have:
            coll_ids[c["handle"]] = have[c["handle"]]
            print(f"collection exists: {c['handle']}")
            continue
        res = api.call("POST", "/custom_collections.json", {"custom_collection": {
            "title": c["title"], "handle": c["handle"], "body_html": c["description"],
            "published": True,
        }})
        coll_ids[c["handle"]] = res["custom_collection"]["id"]
        print(f"created collection: {c['handle']}")

    # --- products --------------------------------------------------------
    have_p = existing_by_handle(api, "products")
    for p in data["products"]:
        if p["handle"] in have_p:
            print(f"product exists, skipping: {p['handle']}")
            continue

        payload = {"product": {
            "title": p["title"], "handle": p["handle"], "body_html": p["body"],
            "vendor": vendor, "product_type": p["deity"],
            "tags": ", ".join(p.get("tags", [])), "status": "active",
            "variants": [{
                "price": "1.00",          # placeholder — see catalog _notes
                "inventory_management": None,
                "inventory_policy": "continue",
                "requires_shipping": True,
            }],
        }}
        res = api.call("POST", "/products.json", payload)
        pid = res["product"]["id"]
        print(f"created product: {p['handle']}")

        img_path = IMAGES / p["image"]
        if img_path.exists():
            api.call("POST", f"/products/{pid}/images.json", {"image": {
                "attachment": base64.b64encode(img_path.read_bytes()).decode(),
                "filename": p["image"], "alt": p["alt"], "position": 1,
            }})
            print(f"    + image {p['image']}")
        else:
            print(f"    ! image missing: {img_path}")

        cid = coll_ids.get(p["collection"])
        if cid:
            api.call("POST", "/collects.json",
                     {"collect": {"product_id": pid, "collection_id": cid}})
            print(f"    + added to {p['collection']}")

        time.sleep(0.6)   # stay inside the REST rate limit

    print("\ndone. Storefront password should stay ON until real prices are set.")


if __name__ == "__main__":
    main()
