#!/usr/bin/env python3
"""Rebuild the main and footer navigation menus.

Shopify's default menus point at Home / Catalog / Contact and a lone Search
link, none of which reflect this store. This replaces both with menus built
around the deity collections and the real pages.

The four legal pages are published and linked. Reviews and Work in Progress
are deliberately absent: neither could be filled without inventing customer
quotes or workshop photographs, so both pages are unpublished and their links
removed rather than left pointing at a placeholder. Put them back here the day
real reviews and real workshop photos exist.

Usage:
    python3 scripts/shopify-import/build_menus.py --dry-run
    python3 scripts/shopify-import/build_menus.py
"""

import argparse
import importlib.util
import json
import os
import pathlib
import sys
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location(
    "pusher", pathlib.Path(__file__).with_name("push_to_shopify.py"))
_p = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_p)

API = "2025-01"

MAIN = [
    ("Shop All", "/collections/all-murtis", []),
    ("Shop by Deity", "/collections", [
        ("Radha Krishna", "/collections/radha-krishna"),
        ("Krishna", "/collections/krishna"),
        ("Shiv Parivar", "/collections/shiv-parivar"),
        ("Hanuman Ji", "/collections/hanuman-ji"),
        ("Ram Darbar", "/collections/ram-darbar"),
        ("Saraswati Maa", "/collections/saraswati-maa"),
        # The owner's own categories include one he calls "Mata ji" — Durga,
        # Mahakali, Meldi and Khodiyar. The collection existed but had never
        # been linked from anywhere, so nobody browsing the store could find
        # any of them.
        ("Mata Ji", "/collections/devi-murtis"),
        ("Vishnu Ji", "/collections/vishnu-ji"),
        ("Shrinathji", "/collections/shrinathji"),
        ("Swaminarayan", "/collections/swaminarayan"),
        # Every other entry here is a bare name, so this one is too.
        ("Jain", "/collections/jain-murtis"),
    ]),
    ("Custom Orders", "/pages/custom-order", [
        ("Commission a Murti", "/pages/custom-order"),
        ("How It Works", "/pages/how-it-works"),
    ]),
    ("Craftsmanship", "/pages/craftsmanship", []),
    ("About", "/pages/about", []),
    ("Contact", "/pages/contact", []),
]

FOOTER = [
    ("Shipping Policy", "/pages/shipping-policy", []),
    ("Returns & Refunds", "/pages/returns-refunds", []),
    ("Privacy Policy", "/pages/privacy-policy", []),
    ("Terms & Conditions", "/pages/terms", []),
    ("FAQs", "/pages/faq", []),
    ("Contact", "/pages/contact", []),
]

UPDATE = """
mutation menuUpdate($id:ID!, $title:String!, $handle:String!, $items:[MenuItemUpdateInput!]!){
  menuUpdate(id:$id, title:$title, handle:$handle, items:$items){
    menu{ id handle items{ title url items{ title url } } }
    userErrors{ field message }
  }
}"""


def gql(store, token, query, variables=None):
    req = urllib.request.Request(
        f"https://{store}/admin/api/{API}/graphql.json",
        data=json.dumps({"query": query, "variables": variables or {}}).encode(),
        method="POST")
    req.add_header("X-Shopify-Access-Token", token)
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req) as r:
            body = json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise SystemExit(f"GraphQL HTTP {e.code}: {e.read().decode()[:400]}")
    if body.get("errors"):
        raise SystemExit(f"GraphQL errors: {json.dumps(body['errors'])[:600]}")
    return body["data"]


def to_items(spec):
    out = []
    for title, url, children in spec:
        item = {"title": title, "type": "HTTP", "url": url}
        if children:
            item["items"] = [{"title": t, "type": "HTTP", "url": u} for t, u in children]
        out.append(item)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if args.dry_run:
        for label, spec in (("MAIN", MAIN), ("FOOTER", FOOTER)):
            print(f"\n{label}")
            for t, u, ch in spec:
                print(f"  {t:<22} {u}")
                for ct, cu in ch:
                    print(f"      {ct:<18} {cu}")
        return

    _p.load_env()
    store = os.environ.get("SHOPIFY_STORE")
    cid, sec = os.environ.get("SHOPIFY_CLIENT_ID"), os.environ.get("SHOPIFY_CLIENT_SECRET")
    if not (store and cid and sec):
        sys.exit("SHOPIFY_STORE / SHOPIFY_CLIENT_ID / SHOPIFY_CLIENT_SECRET must be set.")
    token = _p.fetch_token(store, cid, sec)

    menus = gql(store, token, "{ menus(first:20){ nodes{ id handle title } } }")["menus"]["nodes"]
    by_handle = {m["handle"]: m for m in menus}

    for handle, title, spec in (("main-menu", "Main menu", MAIN),
                                ("footer", "Footer menu", FOOTER)):
        menu = by_handle.get(handle)
        if not menu:
            print(f"!! no menu with handle '{handle}' — skipping")
            continue
        res = gql(store, token, UPDATE, {
            "id": menu["id"], "title": title, "handle": handle,
            "items": to_items(spec),
        })["menuUpdate"]
        if res["userErrors"]:
            sys.exit(f"{handle}: {res['userErrors']}")
        top = res["menu"]["items"]
        kids = sum(len(i.get("items") or []) for i in top)
        print(f"updated {handle}: {len(top)} top-level, {kids} sub-items")


if __name__ == "__main__":
    main()
