#!/usr/bin/env python3
"""Upload logo / favicon / hero into Shopify Files and print their URLs.

Two-step Shopify flow: stagedUploadsCreate gives a signed Google Cloud Storage
target, we POST the bytes there as multipart, then fileCreate registers the
uploaded object as a Shopify file.

Usage:
    python3 scripts/shopify-import/upload_brand_assets.py
"""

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

ROOT = pathlib.Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("pusher", pathlib.Path(__file__).with_name("push_to_shopify.py"))
_p = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_p)

ASSETS = [
    ("build/brand/logo.png", "nyochhavar-logo.png", "Nyochhavar wordmark logo"),
    ("build/brand/favicon.png", "nyochhavar-favicon.png", "Nyochhavar favicon"),
    ("build/brand/hero.jpg", "nyochhavar-hero.jpg",
     "White marble Radha Krishna murti pair with gold detailing, hand-carved in Jaipur"),
]

API = "2025-01"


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
        raise SystemExit(f"GraphQL errors: {json.dumps(body['errors'])[:500]}")
    return body["data"]


def multipart(url, params, filename, data, content_type):
    """POST the file to the signed staged-upload target."""
    boundary = f"----{uuid.uuid4().hex}"
    parts = []
    for p in params:                      # signed params must precede the file
        parts.append(f"--{boundary}\r\nContent-Disposition: form-data; "
                     f'name="{p["name"]}"\r\n\r\n{p["value"]}\r\n'.encode())
    parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; '
                 f'filename="{filename}"\r\nContent-Type: {content_type}\r\n\r\n'.encode())
    parts.append(data)
    parts.append(f"\r\n--{boundary}--\r\n".encode())
    body = b"".join(parts)

    req = urllib.request.Request(url, data=body, method="POST")
    req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")
    try:
        with urllib.request.urlopen(req) as r:
            return r.status
    except urllib.error.HTTPError as e:
        raise SystemExit(f"staged upload failed HTTP {e.code}: {e.read().decode()[:400]}")


STAGE = """
mutation stage($input:[StagedUploadInput!]!){
  stagedUploadsCreate(input:$input){
    stagedTargets{ url resourceUrl parameters{ name value } }
    userErrors{ field message }
  }
}"""

CREATE = """
mutation create($files:[FileCreateInput!]!){
  fileCreate(files:$files){
    files{ id fileStatus alt
      ... on MediaImage { image { url width height } } }
    userErrors{ field message }
  }
}"""


def main():
    _p.load_env()
    store = os.environ.get("SHOPIFY_STORE")
    cid, sec = os.environ.get("SHOPIFY_CLIENT_ID"), os.environ.get("SHOPIFY_CLIENT_SECRET")
    if not (store and cid and sec):
        sys.exit("SHOPIFY_STORE / SHOPIFY_CLIENT_ID / SHOPIFY_CLIENT_SECRET must be set.")
    token = _p.fetch_token(store, cid, sec)

    inputs, blobs = [], []
    for rel, name, alt in ASSETS:
        path = ROOT / rel
        if not path.exists():
            sys.exit(f"missing asset: {path}")
        data = path.read_bytes()
        blobs.append((name, data, alt))
        inputs.append({
            "resource": "IMAGE", "filename": name, "httpMethod": "POST",
            "mimeType": mimetypes.guess_type(name)[0] or "application/octet-stream",
            "fileSize": str(len(data)),
        })

    targets = gql(store, token, STAGE, {"input": inputs})["stagedUploadsCreate"]
    if targets["userErrors"]:
        sys.exit(f"stagedUploadsCreate: {targets['userErrors']}")

    files = []
    for tgt, (name, data, alt) in zip(targets["stagedTargets"], blobs):
        ct = mimetypes.guess_type(name)[0] or "application/octet-stream"
        multipart(tgt["url"], tgt["parameters"], name, data, ct)
        print(f"staged {name} ({len(data):,} bytes)")
        files.append({"originalSource": tgt["resourceUrl"], "alt": alt,
                      "contentType": "IMAGE"})

    res = gql(store, token, CREATE, {"files": files})["fileCreate"]
    if res["userErrors"]:
        sys.exit(f"fileCreate: {res['userErrors']}")

    print("\nregistered in Shopify Files:")
    for f in res["files"]:
        print(f"  {f['id']}  status={f['fileStatus']}")

    # Files process asynchronously; the CDN url is blank until READY.
    print("\nwaiting for processing…")
    ids = [f["id"] for f in res["files"]]
    q = """query($ids:[ID!]!){ nodes(ids:$ids){
             ... on MediaImage { id fileStatus image{ url width height } } } }"""
    for attempt in range(12):
        time.sleep(3)
        nodes = gql(store, token, q, {"ids": ids})["nodes"]
        if all(n and n.get("fileStatus") == "READY" for n in nodes):
            for n in nodes:
                img = n.get("image") or {}
                print(f"  READY {img.get('width')}x{img.get('height')}  {img.get('url')}")
            return
    print("  still processing — check Content → Files in admin")


if __name__ == "__main__":
    main()
