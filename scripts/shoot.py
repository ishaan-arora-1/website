#!/usr/bin/env python3
"""Full-page screenshots of the storefront, plus a spacing audit.

The in-app browser pane cannot reliably screenshot scrolled content, which is
why layout problems went unnoticed. This renders headlessly with Playwright and
captures the whole page in one image, at any viewport.

Run with the venv python:
    .venv-shots/bin/python scripts/shoot.py                  # default pages, desktop
    .venv-shots/bin/python scripts/shoot.py --mobile
    .venv-shots/bin/python scripts/shoot.py --url /products/foo --name product

Images land in build/shots/.
"""

import argparse
import json
import pathlib
import sys

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "build" / "shots"
BASE = "https://nyochhavar.com"

PAGES = [
    ("home", "/"),
    ("collection", "/collections/all-murtis"),
    ("product", "/products/shiv-parivar-white-marble-murti"),
    ("about", "/pages/about"),
    ("custom-order", "/pages/custom-order"),
]


def audit(page):
    """Measure vertical gaps between top-level sections and flag layout smells."""
    return page.evaluate("""() => {
      const secs=[...document.querySelectorAll('.shopify-section')];
      const rows=secs.map(s=>{
        const r=s.getBoundingClientRect();
        const cs=getComputedStyle(s);
        const inner=s.querySelector('.page-width, .section, .banner');
        const ics=inner?getComputedStyle(inner):null;
        return {
          id:s.id.replace(/^shopify-section-(template--\\d+__|sections--\\d+__)?/,''),
          top:Math.round(r.top+scrollY), h:Math.round(r.height),
          padT:cs.paddingTop, padB:cs.paddingBottom,
          innerPadL: ics? ics.paddingLeft : null,
          innerMaxW: ics? ics.maxWidth : null
        };
      });
      // horizontal overflow is the classic "no padding" symptom
      const de=document.documentElement;
      const overflow = de.scrollWidth > de.clientWidth
        ? {scrollWidth:de.scrollWidth, clientWidth:de.clientWidth} : null;
      const wide=[...document.querySelectorAll('body *')]
        .filter(e=>e.getBoundingClientRect().right > de.clientWidth+1)
        .slice(0,6).map(e=>({tag:e.tagName, cls:(e.className||'').toString().slice(0,60),
                             right:Math.round(e.getBoundingClientRect().right)}));
      return {sections:rows, overflow, offenders:wide,
              docHeight:Math.round(de.scrollHeight)};
    }""")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mobile", action="store_true")
    ap.add_argument("--url")
    ap.add_argument("--name", default="custom")
    ap.add_argument("--base", default=BASE)
    args = ap.parse_args()

    targets = [(args.name, args.url)] if args.url else PAGES
    width, height, tag = (390, 844, "mobile") if args.mobile else (1440, 900, "desktop")

    OUT.mkdir(parents=True, exist_ok=True)
    report = {}

    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": width, "height": height},
                                  device_scale_factor=2 if args.mobile else 1)
        page = ctx.new_page()
        for name, path in targets:
            url = args.base + path
            page.goto(url, wait_until="networkidle", timeout=60000)
            # nudge lazy content into loading, then return to top
            page.evaluate("()=>window.scrollTo(0,document.body.scrollHeight)")
            page.wait_for_timeout(1200)
            page.evaluate("()=>window.scrollTo(0,0)")
            page.wait_for_timeout(400)
            shot = OUT / f"{name}-{tag}.png"
            page.screenshot(path=str(shot), full_page=True)
            report[name] = audit(page)
            print(f"{shot.relative_to(ROOT)}  ({report[name]['docHeight']}px tall)")
        browser.close()

    (OUT / f"audit-{tag}.json").write_text(json.dumps(report, indent=1))

    print(f"\n--- spacing audit ({tag}) ---")
    for name, data in report.items():
        print(f"\n{name}:")
        if data["overflow"]:
            print(f"  !! HORIZONTAL OVERFLOW {data['overflow']}")
            for o in data["offenders"]:
                print(f"     {o['tag']}.{o['cls']} right={o['right']}")
        for s in data["sections"]:
            print(f"  {s['id'][:34]:<34} h={s['h']:>5}  padT={s['padT']:>6} "
                  f"padB={s['padB']:>6}  innerPadL={s['innerPadL']}")


if __name__ == "__main__":
    main()
