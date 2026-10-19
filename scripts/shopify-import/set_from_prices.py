#!/usr/bin/env python3
"""Set the "starts from" price on the murtis the owner has quoted.

NYOCHHAVAR does not sell at a fixed price — the same murti costs very
different amounts at 8 inches and at 27 inches, and the carving detail and
the marble both move the number. So these are opening prices, not prices:
the theme renders them as "Starts from Rs. 50,000" next to the existing note
that the final price depends on size, material and craftsmanship, and there
is still no add-to-cart anywhere on the store.

Products the owner has not quoted keep a price of 0, and the theme shows no
price at all for them rather than "Rs. 0.00".

Usage:
    python3 scripts/shopify-import/set_from_prices.py --dry-run
    python3 scripts/shopify-import/set_from_prices.py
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

# product handle -> opening price in rupees, as quoted by the owner.
#
# The owner's list named eight deities. Two of them map to more than one
# product: "Hanuman ji" covers both Hanuman murtis on the store, and
# "Mahaveer swami" is the Jain murti listed as Mahaveer Parshvanath.
FROM_PRICES = {
    "saraswati-maa-white-marble-murti":      50000,
    "maa-durga-murti":                       65000,
    "maha-kali-murti":                       60000,
    "hanuman-ji-murti":                      35000,
    "hanuman-ji-sanjeevani-mudra-murti":     35000,
    "ram-darbar-murti":                      75000,
    "swaminarayan-akshar-purushottam-murti": 65000,
    "mahaveer-parshvanath-bhagwan-murti":    35000,
    "bhagwan-vishnu-ji-murti":               55000,
}

# Left over from the original CSV import, which set a placeholder Rs. 1.00 on
# every product. That was invisible while the theme hid prices outright; now
# that a price means something it has to go, or these two read "Starts from
# Rs. 1". The owner has not quoted them, so they show no price.
ZERO = [
    "krishna-black-marble-murti",
    "shiv-parivar-white-marble-murti",
]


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

    products = api.call("GET", "/products.json?limit=250")["products"]
    by_handle = {p["handle"]: p for p in products}

    wanted = dict(FROM_PRICES, **{h: 0 for h in ZERO})
    missing = sorted(set(wanted) - set(by_handle))
    if missing:
        sys.exit(f"no such product handle(s): {missing}")

    for handle, rupees in wanted.items():
        product = by_handle[handle]
        for variant in product["variants"]:
            current = variant["price"]
            target = f"{rupees}.00"
            if current == target:
                print(f"= {handle}: already {target}")
                continue
            print(f"{'~' if args.dry_run else '>'} {handle}: {current} -> {target}")
            if args.dry_run:
                continue
            api.call("PUT", f"/variants/{variant['id']}.json",
                     {"variant": {"id": variant["id"], "price": target}})

    others = [p["handle"] for p in products
              if p["status"] == "active" and p["handle"] not in wanted
              and float(p["variants"][0]["price"]) > 0]
    if others:
        print("\nactive and still carrying a leftover price, so they would show "
              "one on the storefront:")
        for h in others:
            print(f"  {h}")


if __name__ == "__main__":
    main()
