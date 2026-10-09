#!/usr/bin/env python3
"""Replace every product's images with the AI-regenerated set.

Why this exists separately from import_founder_catalog.py: that script rewrites
titles, bodies, status, metafields and collection membership as a side effect.
Here we only want the images swapped, so nothing else is touched.

The regenerated sets live in ~/Desktop/kunal sharma arts/<Product>/ as
  01_front, 02_left_45, 03_zoom_in, 04_right_45

Only the first three are used. 04_right_45 is a horizontally mirrored render,
not a real right-hand camera angle: attributes change hands (Vishnu's gada and
shankh swap sides, Durga's lion faces the other way, Radha and Krishna trade
places). Publishing a mirrored murti is an iconography error, so 04 is dropped.

Usage:
  python3 scripts/shopify-import/replace_product_images.py --dry-run
  python3 scripts/shopify-import/replace_product_images.py
"""

import argparse
import base64
import importlib.util
import json
import os
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]

_spec = importlib.util.spec_from_file_location("_push", HERE / "push_to_shopify.py")
_p = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_p)

SETS = pathlib.Path.home() / "Desktop" / "kunal sharma arts"
CATALOG = ROOT / "data" / "nyochhavar-catalog.json"

# product handle -> source folder under SETS.
# "Swaminarayan Plain" is a separate finish of the same deity but the catalogue
# holds only one Swaminarayan product, so that set is unused until the founder
# decides whether the plain finish is its own product.
FOLDER_MAP = {
    "bhagwan-vishnu-ji-murti":              ["Bhagwan Vishnu"],
    "dwarkadheesh-ji-murti":                ["Dwarkadheesh Ji"],
    "giridhar-lal-ji-murti":                ["Giridhar Lal Ji"],
    "hanuman-ji-sanjeevani-mudra-murti":    ["Hanumanji Sanjeevni Mudra"],
    "hanuman-ji-murti":                     ["Hanumanji Seated"],
    "maa-durga-murti":                      ["Maa Durga"],
    "maha-kali-murti":                      ["Maa Maha Kali"],
    "mahaveer-parshvanath-bhagwan-murti":   ["Mahaveer Parshavnath Bhagwan"],
    "meldi-mata-murti":                     ["Meldi Mata"],
    "radha-krishna-murti":                  ["Radha Krishna"],
    "shri-nath-ji-murti":                   ["Shri Nath Ji"],
    "swaminarayan-akshar-purushottam-murti": ["Swaminarayan Jeweled"],
}
# ram-darbar-murti has no regenerated set, so its existing image is left alone.

KEEP = 3   # 01_front, 02_left_45, 03_zoom_in


def images_for(handle):
    out = []
    for folder in FOLDER_MAP[handle]:
        d = SETS / folder
        if not d.is_dir():
            raise SystemExit(f"missing folder: {d}")
        files = sorted(f for f in d.iterdir()
                       if f.suffix.lower() in (".jpg", ".jpeg", ".png"))
        dropped = [f.name for f in files[KEEP:]]
        out.append((folder, files[:KEEP], dropped))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    catalog = {p["handle"]: p for p in json.loads(CATALOG.read_text())["products"]}

    plan = []
    for handle in FOLDER_MAP:
        if handle not in catalog:
            raise SystemExit(f"{handle} is not in {CATALOG.name}")
        picked, dropped = [], []
        for folder, files, drop in images_for(handle):
            picked += files
            dropped += drop
        plan.append((handle, picked, dropped))

    if args.dry_run:
        for handle, picked, dropped in plan:
            print(f"\n{handle}")
            for i, f in enumerate(picked, 1):
                print(f"  {i}. {f.parent.name}/{f.name}")
            for d in dropped:
                print(f"  -  dropped: {d}")
        print(f"\n{len(plan)} products, "
              f"{sum(len(p) for _, p, _ in plan)} images to upload")
        print("untouched: ram-darbar-murti (no regenerated set)")
        return

    _p.load_env()
    store = os.environ.get("SHOPIFY_STORE")
    cid, sec = os.environ.get("SHOPIFY_CLIENT_ID"), os.environ.get("SHOPIFY_CLIENT_SECRET")
    if not (store and cid and sec):
        sys.exit("SHOPIFY_STORE / SHOPIFY_CLIENT_ID / SHOPIFY_CLIENT_SECRET must be set.")
    api = _p.Shopify(store, _p.fetch_token(store, cid, sec))

    have = {p["handle"]: p for p in api.call("GET", "/products.json?limit=250")["products"]}

    for handle, picked, _ in plan:
        prod = have.get(handle)
        if not prod:
            print(f"! not on the store, skipped: {handle}")
            continue
        pid = prod["id"]
        print(f"\n{handle}")

        for img in prod.get("images") or []:
            api.call("DELETE", f"/products/{pid}/images/{img['id']}.json")
            time.sleep(0.3)
        print(f"  removed {len(prod.get('images') or [])} old image(s)")

        alt = catalog[handle]["alt"]
        for pos, f in enumerate(picked, start=1):
            api.call("POST", f"/products/{pid}/images.json", {"image": {
                "attachment": base64.b64encode(f.read_bytes()).decode(),
                "filename": f.name,
                "alt": alt,
                "position": pos}})
            print(f"  + {pos}. {f.name}")
            time.sleep(0.6)

    print("\nram-darbar-murti left alone — no regenerated set for it.")


if __name__ == "__main__":
    main()
