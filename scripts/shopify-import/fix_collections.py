#!/usr/bin/env python3
"""Bring the collections in line with the owner's own categories.

Two separate problems.

Naming. The collections were titled by hand and drifted: "Devi Murtis",
"Hanuman Ji Murtis", "Ram Darbar Sets". The owner's categories are bare deity
names — Radha Krishna, Vishnu ji, Mata ji, Swaminarayan — and the navigation
menu was already bare, so the collection titles were the odd ones out, and
"Sets" was odd even among those. Everything below is now a bare name, in the
owner's words where he has given one. Handles are untouched: they are in the
menu, in the theme and in any link anyone has already shared.

Membership. /collections/shrinathji held exactly one product and that product
is a draft, so the collection was empty on the storefront while sitting in the
main navigation — a customer clicking "Shrinathji" got nothing. The live
Shri Nath Ji murti was in Krishna Murtis only.

Usage:
    python3 scripts/shopify-import/fix_collections.py --dry-run
    python3 scripts/shopify-import/fix_collections.py
"""

import argparse
import importlib.util
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("pusher", HERE / "push_to_shopify.py")
_p = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_p)

# collection handle -> title.
#
# "Mata Ji" and "Radha Krishna" are the owner's words for those categories.
# "Jain" is not: the owner calls that murti Mahaveer Swami, but the piece is
# iconographically Parshvanath — serpent hood — and the collection holds two
# Tirthankara murtis, so it is named for the tradition rather than for a
# deity nobody has confirmed. One word to change if he says otherwise.
TITLES = {
    "all-murtis":    "All Murtis",
    "radha-krishna": "Radha Krishna",
    "krishna":       "Krishna",
    "shrinathji":    "Shrinathji",
    "shiv-parivar":  "Shiv Parivar",
    "ram-darbar":    "Ram Darbar",
    "hanuman-ji":    "Hanuman Ji",
    "vishnu-ji":     "Vishnu Ji",
    "devi-murtis":   "Mata Ji",
    "saraswati-maa": "Saraswati Maa",
    "swaminarayan":  "Swaminarayan",
    "jain-murtis":   "Jain",
}

# collection handle -> product handles that belong in it and are not already.
ADD = {
    "shrinathji": ["shri-nath-ji-murti"],
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    _p.load_env()
    store = os.environ.get("SHOPIFY_STORE")
    cid, sec = os.environ.get("SHOPIFY_CLIENT_ID"), os.environ.get("SHOPIFY_CLIENT_SECRET")
    if not (store and cid and sec):
        sys.exit("SHOPIFY_STORE / SHOPIFY_CLIENT_ID / SHOPIFY_CLIENT_SECRET must be set.")
    api = _p.Shopify(store, _p.fetch_token(store, cid, sec))

    collections = api.call("GET", "/custom_collections.json?limit=250")["custom_collections"]
    by_handle = {c["handle"]: c for c in collections}
    products = {p["handle"]: p for p in api.call("GET", "/products.json?limit=250")["products"]}

    missing = sorted(set(TITLES) - set(by_handle))
    if missing:
        sys.exit(f"no such collection handle(s): {missing}")

    for handle, title in TITLES.items():
        c = by_handle[handle]
        if c["title"] == title:
            print(f"= {handle}: already {title!r}")
            continue
        print(f"{'~' if args.dry_run else '>'} {handle}: {c['title']!r} -> {title!r}")
        if not args.dry_run:
            api.call("PUT", f"/custom_collections/{c['id']}.json",
                     {"custom_collection": {"id": c["id"], "title": title}})

    for handle, product_handles in ADD.items():
        cid_ = by_handle[handle]["id"]
        current = {c["product_id"] for c in
                   api.call("GET", f"/collects.json?collection_id={cid_}&limit=250")["collects"]}
        for ph in product_handles:
            if ph not in products:
                sys.exit(f"no such product handle: {ph}")
            pid = products[ph]["id"]
            if pid in current:
                print(f"= {handle}: already contains {ph}")
                continue
            print(f"{'~' if args.dry_run else '>'} {handle}: add {ph}")
            if not args.dry_run:
                api.call("POST", "/collects.json",
                         {"collect": {"collection_id": cid_, "product_id": pid}})

    # A collection in the navigation with no active product in it is a dead
    # link, which is how the Shrinathji problem went unnoticed.
    print("\nactive products per collection:")
    for handle in TITLES:
        c = by_handle[handle]
        ids = {x["product_id"] for x in
               api.call("GET", f"/collects.json?collection_id={c['id']}&limit=250")["collects"]}
        live = [p["handle"] for p in products.values()
                if p["id"] in ids and p["status"] == "active"]
        flag = "  <-- EMPTY ON THE STOREFRONT" if not live else ""
        print(f"  {handle:<16} {len(live)}{flag}")


if __name__ == "__main__":
    main()
