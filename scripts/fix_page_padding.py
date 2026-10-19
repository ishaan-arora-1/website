#!/usr/bin/env python3
"""Give the content pages real vertical padding at their section boundaries.

Measured on the live Custom Order page: the `main-page` section computed to
`padding-bottom: 0`, and the section under it to `padding-top: 12px`. The last
line of body copy sat at y=364 and the next section began at y=364 — the
background colour changed in the gap between a paragraph and a heading twelve
pixels below it. Every content page was built from the same pair of values,
so every one of them collided the same way.

The numbers here are small and uniform rather than tuned per page: the first
section sits a little closer to the header, and every boundary after it gets
room on both sides of the colour change.

Usage:
    python3 scripts/fix_page_padding.py --dry-run
    python3 scripts/fix_page_padding.py
"""

import argparse
import json
import pathlib

TEMPLATES = pathlib.Path(__file__).resolve().parents[1] / "shopify" / "theme" / "templates"

FIRST_TOP = 40   # under the header, where there is no colour change to clear
TOP = 56
BOTTOM = 56


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    for path in sorted(TEMPLATES.glob("page.*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        order = data.get("order") or []
        changes = []
        for i, key in enumerate(order):
            settings = data["sections"][key].setdefault("settings", {})
            for field, want in (("padding_top", FIRST_TOP if i == 0 else TOP),
                                ("padding_bottom", BOTTOM)):
                # Only touch a section that already exposes the setting; one
                # that does not would have it silently ignored on push.
                if field not in settings:
                    continue
                if settings[field] != want:
                    changes.append(f"{key}.{field} {settings[field]} -> {want}")
                    settings[field] = want
        if not changes:
            print(f"= {path.name}")
            continue
        print(f"{'~' if args.dry_run else '>'} {path.name}: " + "; ".join(changes))
        if not args.dry_run:
            path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
