#!/usr/bin/env python3
"""Point each collection cover at the matching regenerated front shot.

The product images were replaced with the AI-regenerated set, but collection
covers are a separate field in Shopify, so the "Shop by deity" tiles were still
showing the original founder photos — different backgrounds, different crops,
one of them watermarked. This makes the tiles match the grid.

Collections with no regenerated source (Ram Darbar, Saraswati Maa, Shiv
Parivar) keep whatever they have; those products are still awaiting the
founder's answer.

Usage:
  python3 scripts/shopify-import/refresh_collection_covers.py --dry-run
  python3 scripts/shopify-import/refresh_collection_covers.py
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

SETS = pathlib.Path.home() / "Desktop" / "kunal sharma arts"

# collection handle -> (folder, alt text). Always the 01_front frame, so every
# tile is shot from the same angle.
COVER_MAP = {
    "jain-murtis":    ("Mahaveer Parshavnath Bhagwan", "Mahaveer Parshvanath Bhagwan white marble murti"),
    "swaminarayan":   ("Swaminarayan Jeweled",         "Swaminarayan Bhagwan white marble murti"),
    "devi-murtis":    ("Maa Durga",                    "Maa Durga white marble murti"),
    "radha-krishna":  ("Radha Krishna",                "Radha Krishna white marble murti pair"),
    "krishna":        ("Dwarkadheesh Ji",              "Dwarkadheesh Ji black marble murti"),
    "hanuman-ji":     ("Hanumanji Seated",             "Hanuman Ji white marble murti"),
    "vishnu-ji":      ("Bhagwan Vishnu",               "Bhagwan Vishnu Ji white marble murti"),
    "shrinathji":     ("Shri Nath Ji",                 "Shri Nath Ji black marble murti"),
    "ram-darbar":     ("Ram Darbar",                   "Ram Darbar marble murti set with Shri Ram, Mata Sita, Lakshman Ji and Hanuman Ji"),
    "saraswati-maa":  ("Saraswati Maa",                "Saraswati Maa white marble murti with veena"),
    "shiv-parivar":   ("Shiv Parivar",                 "Shiv Parivar white marble murti"),
}


def front_image(folder):
    d = SETS / folder
    if not d.is_dir():
        raise SystemExit(f"missing folder: {d}")
    for f in sorted(d.iterdir()):
        if "01_front" in f.name:
            return f
    raise SystemExit(f"no 01_front frame in {d}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    plan = [(h, front_image(folder), alt) for h, (folder, alt) in COVER_MAP.items()]

    if args.dry_run:
        for h, f, alt in plan:
            print(f"{h:<18} <- {f.parent.name}/{f.name}")
        print(f"\n{len(plan)} collection covers")
        return

    _p.load_env()
    store = os.environ.get("SHOPIFY_STORE")
    cid, sec = os.environ.get("SHOPIFY_CLIENT_ID"), os.environ.get("SHOPIFY_CLIENT_SECRET")
    if not (store and cid and sec):
        sys.exit("SHOPIFY_STORE / SHOPIFY_CLIENT_ID / SHOPIFY_CLIENT_SECRET must be set.")
    api = _p.Shopify(store, _p.fetch_token(store, cid, sec))

    have = {c["handle"]: c["id"] for c in
            api.call("GET", "/custom_collections.json?limit=250")["custom_collections"]}

    for h, f, alt in plan:
        if h not in have:
            print(f"! no such collection, skipped: {h}")
            continue
        api.call("PUT", f"/custom_collections/{have[h]}.json", {"custom_collection": {
            "id": have[h],
            "image": {"attachment": base64.b64encode(f.read_bytes()).decode(),
                      "alt": alt}}})
        print(f"{h:<18} <- {f.name}")
        time.sleep(0.6)


if __name__ == "__main__":
    main()
