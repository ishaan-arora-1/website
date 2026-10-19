#!/usr/bin/env python3
"""Upload one or more images to Shopify Files and print their CDN urls.

upload_brand_assets.py does the same thing for a fixed list baked into the
file. This one takes paths on the command line, because the sections on this
theme take an `image_url` rather than an image_picker — Shopify strips picker
references that are set outside the theme editor — so every new photograph
needs a CDN url before it can go on a page.

Usage:
    python3 scripts/shopify-import/upload_image.py path.jpg --alt "Alt text"
    python3 scripts/shopify-import/upload_image.py a.jpg b.jpg      # alt from filename
"""

import argparse
import importlib.util
import json
import mimetypes
import os
import pathlib
import sys
import time
import urllib.error
import urllib.request
import uuid

HERE = pathlib.Path(__file__).resolve().parent

_spec = importlib.util.spec_from_file_location("pusher", HERE / "push_to_shopify.py")
_p = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_p)

_aspec = importlib.util.spec_from_file_location("brand", HERE / "upload_brand_assets.py")
_a = importlib.util.module_from_spec(_aspec)
_aspec.loader.exec_module(_a)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--alt", action="append", default=[],
                    help="Alt text, repeat once per file, in order.")
    ap.add_argument("--name", action="append", default=[],
                    help="Filename to store it under, repeat once per file.")
    args = ap.parse_args()

    _p.load_env()
    store = os.environ.get("SHOPIFY_STORE")
    cid, sec = os.environ.get("SHOPIFY_CLIENT_ID"), os.environ.get("SHOPIFY_CLIENT_SECRET")
    if not (store and cid and sec):
        sys.exit("SHOPIFY_STORE / SHOPIFY_CLIENT_ID / SHOPIFY_CLIENT_SECRET must be set.")
    token = _p.fetch_token(store, cid, sec)

    inputs, blobs = [], []
    for i, rel in enumerate(args.paths):
        path = pathlib.Path(rel).expanduser()
        if not path.exists():
            sys.exit(f"missing file: {path}")
        name = args.name[i] if i < len(args.name) else path.name
        alt = args.alt[i] if i < len(args.alt) else path.stem.replace("-", " ")
        data = path.read_bytes()
        blobs.append((name, data, alt))
        inputs.append({
            "resource": "IMAGE", "filename": name, "httpMethod": "POST",
            "mimeType": mimetypes.guess_type(name)[0] or "application/octet-stream",
            "fileSize": str(len(data)),
        })

    targets = _a.gql(store, token, _a.STAGE, {"input": inputs})["stagedUploadsCreate"]
    if targets["userErrors"]:
        sys.exit(f"stagedUploadsCreate: {targets['userErrors']}")

    files = []
    for tgt, (name, data, alt) in zip(targets["stagedTargets"], blobs):
        ct = mimetypes.guess_type(name)[0] or "application/octet-stream"
        _a.multipart(tgt["url"], tgt["parameters"], name, data, ct)
        print(f"staged {name} ({len(data):,} bytes)")
        files.append({"originalSource": tgt["resourceUrl"], "alt": alt,
                      "contentType": "IMAGE"})

    res = _a.gql(store, token, _a.CREATE, {"files": files})["fileCreate"]
    if res["userErrors"]:
        sys.exit(f"fileCreate: {res['userErrors']}")

    # Files process asynchronously; the CDN url is blank until READY.
    ids = [f["id"] for f in res["files"]]
    q = """query($ids:[ID!]!){ nodes(ids:$ids){
             ... on MediaImage { id fileStatus image{ url width height } } } }"""
    for _ in range(30):
        nodes = _a.gql(store, token, q, {"ids": ids})["nodes"]
        if all(n and n.get("fileStatus") == "READY" for n in nodes):
            print()
            for n in nodes:
                im = n["image"]
                print(f'{im["url"]}   ({im["width"]}x{im["height"]})')
            return
        time.sleep(2)
    sys.exit("timed out waiting for Shopify to finish processing the upload")


if __name__ == "__main__":
    main()
