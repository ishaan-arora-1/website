#!/usr/bin/env python3
"""Generate a Shopify product-import CSV from data/nyochhavar-catalog.json.

Usage:
    python3 scripts/shopify-import/build_csv.py

Writes build/nyochhavar-products.csv.

IMPORTANT — images: Shopify's CSV importer can only fetch images from a public
URL. It cannot read local files. So this CSV leaves "Image Src" blank and you
attach photos afterwards, either by hand in Admin or (better) by running
push_to_shopify.py, which uploads the local JPEGs directly.

Prices are written as the placeholder from the catalog file (INR 1). Keep the
storefront password ON until real prices are in.
"""

import csv
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
CATALOG = ROOT / "data" / "nyochhavar-catalog.json"
OUT_DIR = ROOT / "build"
OUT = OUT_DIR / "nyochhavar-products.csv"

COLUMNS = [
    "Handle", "Title", "Body (HTML)", "Vendor", "Type", "Tags", "Published",
    "Option1 Name", "Option1 Value",
    "Variant SKU", "Variant Grams", "Variant Inventory Tracker",
    "Variant Inventory Qty", "Variant Inventory Policy",
    "Variant Fulfillment Service", "Variant Price", "Variant Requires Shipping",
    "Variant Taxable", "Image Src", "Image Position", "Image Alt Text",
    "Gift Card", "SEO Title", "SEO Description", "Status",
]

PLACEHOLDER_PRICE = "1.00"


def sku_for(product):
    """Stable SKU from the handle: first letters of each word + deity initials."""
    parts = [p for p in product["handle"].split("-") if p]
    return "-".join(p[:3].upper() for p in parts[:3])


def main():
    if not CATALOG.exists():
        sys.exit(f"catalog not found: {CATALOG}")
    data = json.loads(CATALOG.read_text())
    vendor = data.get("vendor", "")

    OUT_DIR.mkdir(exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        for p in data["products"]:
            w.writerow({
                "Handle": p["handle"],
                "Title": p["title"],
                "Body (HTML)": p["body"],
                "Vendor": vendor,
                "Type": p["deity"],
                "Tags": ", ".join(p.get("tags", [])),
                "Published": "TRUE",
                "Option1 Name": "Title",
                "Option1 Value": "Default Title",
                "Variant SKU": sku_for(p),
                # Deliberately blank: a wrong weight is worse than no weight,
                # because Shopify will silently quote shipping from it.
                "Variant Grams": "",
                "Variant Inventory Tracker": "",
                "Variant Inventory Qty": "0",
                "Variant Inventory Policy": "continue",
                "Variant Fulfillment Service": "manual",
                "Variant Price": PLACEHOLDER_PRICE,
                "Variant Requires Shipping": "TRUE",
                "Variant Taxable": "TRUE",
                "Image Src": "",
                "Image Position": "1",
                "Image Alt Text": p["alt"],
                "Gift Card": "FALSE",
                "SEO Title": p["seo_title"],
                "SEO Description": p["seo_description"],
                "Status": "active",
            })

    print(f"wrote {OUT.relative_to(ROOT)} ({len(data['products'])} products)")
    flagged = [p["handle"] for p in data["products"] if "_review_flag" in p]
    if flagged:
        print("\n!! needs review before publishing:")
        for h in flagged:
            print(f"   - {h}")


if __name__ == "__main__":
    main()
