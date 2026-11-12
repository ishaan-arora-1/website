#!/usr/bin/env python3
"""Put the founder's real photographs on the store, in place of the renders.

Every product on the store has been carrying AI-regenerated images since the
original import. The founder has now sent real photographs of three pieces, so
those three products — and the collection tiles that lead to them — use the
photographs instead. Nothing else is touched; the rest of the catalogue keeps
the renders until real photographs exist for it too.

The photographs are normalised into the store's product frame first, by
scripts/prep_founder_photos.py. This script only uploads.

Old images are removed only after the new ones are accepted, so a failure
half way through leaves a product with too many images rather than none.

Usage:
  python3 scripts/shopify-import/use_founder_photos.py --src build/founder --dry-run
  python3 scripts/shopify-import/use_founder_photos.py --src build/founder
"""

import argparse
import base64
import importlib.util
import os
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]

_spec = importlib.util.spec_from_file_location("_push", HERE / "push_to_shopify.py")
_p = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_p)

RAM = ("Ram Darbar marble murti set — Shri Ram, Mata Sita and Lakshman Ji "
       "on lotus bases with Hanuman Ji kneeling before them")

# product handle -> [(file stem, alt text)], in the order they should appear.
PRODUCTS = {
    "ram-darbar-murti": [
        ("ram-darbar-set", RAM),
        ("ram-darbar-set-wide", RAM),
        ("ram-darbar-trio", "Ram Darbar marble murti set: Shri Ram with Mata "
                            "Sita and Lakshman Ji, finished in gold"),
    ],
    "radha-krishna-murti": [
        ("radha-krishna", "Radha Krishna white marble murti pair, Krishna with "
                          "the flute and a peacock at his feet"),
    ],
    "mahaveer-parshvanath-bhagwan-murti": [
        ("parshvanath", "Parshvanath Bhagwan white marble murti seated in "
                        "padmasana beneath the seven-headed serpent hood"),
    ],
}

# collection handle -> (file stem, alt text). The tile takes the same frame as
# the product's first image, so the tile and the card agree.
COVERS = {
    "ram-darbar":     ("ram-darbar-set", RAM),
    "radha-krishna":  ("radha-krishna", PRODUCTS["radha-krishna-murti"][0][1]),
    "jain-murtis":    ("parshvanath", PRODUCTS["mahaveer-parshvanath-bhagwan-murti"][0][1]),
}


def b64(path):
    return base64.b64encode(path.read_bytes()).decode()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="directory of prepared photographs")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    src = pathlib.Path(args.src)
    if not src.is_absolute():
        src = ROOT / src

    files = {}
    for stem, _ in [x for v in PRODUCTS.values() for x in v] + list(COVERS.values()):
        f = src / f"{stem}.jpg"
        if not f.is_file():
            sys.exit(f"missing prepared photograph: {f}")
        files[stem] = f

    if args.dry_run:
        for handle, imgs in PRODUCTS.items():
            print(f"{handle}: " + ", ".join(s for s, _ in imgs))
        for handle, (stem, _) in COVERS.items():
            print(f"collection {handle} <- {stem}")
        return

    _p.load_env()
    store = os.environ.get("SHOPIFY_STORE")
    cid, sec = os.environ.get("SHOPIFY_CLIENT_ID"), os.environ.get("SHOPIFY_CLIENT_SECRET")
    if not (store and cid and sec):
        sys.exit("SHOPIFY_STORE / SHOPIFY_CLIENT_ID / SHOPIFY_CLIENT_SECRET must be set.")
    api = _p.Shopify(store, _p.fetch_token(store, cid, sec))

    live = {p["handle"]: p for p in api.call("GET", "/products.json?limit=250")["products"]}

    for handle, imgs in PRODUCTS.items():
        product = live.get(handle)
        if not product:
            print(f"! no such product, skipped: {handle}")
            continue
        old = [i["id"] for i in product["images"]]
        for position, (stem, alt) in enumerate(imgs, start=1):
            api.call("POST", f"/products/{product['id']}/images.json", {"image": {
                "attachment": b64(files[stem]),
                "alt": alt,
                "position": position,
            }})
            print(f"{handle} + {stem}")
            time.sleep(0.6)
        for image_id in old:
            api.call("DELETE", f"/products/{product['id']}/images/{image_id}.json")
            time.sleep(0.4)
        print(f"{handle}: removed {len(old)} render(s)")

    have = {c["handle"]: c["id"] for c in
            api.call("GET", "/custom_collections.json?limit=250")["custom_collections"]}
    for handle, (stem, alt) in COVERS.items():
        if handle not in have:
            print(f"! no such collection, skipped: {handle}")
            continue
        api.call("PUT", f"/custom_collections/{have[handle]}.json", {"custom_collection": {
            "id": have[handle],
            "image": {"attachment": b64(files[stem]), "alt": alt}}})
        print(f"collection {handle} <- {stem}")
        time.sleep(0.6)


if __name__ == "__main__":
    main()
