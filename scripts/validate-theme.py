#!/usr/bin/env python3
"""Catch the theme errors that `shopify theme check` misses.

`shopify theme check` passes clean on all of these, but Shopify's server
rejects them at push time. Each rule below corresponds to a real failure hit
while pushing this theme.

Usage:
    python3 scripts/validate-theme.py

Exits non-zero if anything is found, so it can gate a push.
"""

import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
THEME = ROOT / "shopify" / "theme"

# Tags allowed in an `inline_richtext` setting. Anything else (notably <p>)
# is rejected with: Setting 'x' is invalid. Tag '<p>' is not permitted
INLINE_OK = {"b", "strong", "i", "em", "u", "a", "br", "span", "sup", "sub"}

problems = []


def schema_of(path):
    m = re.search(r"{%-?\s*schema\s*-?%}(.*?){%-?\s*endschema\s*-?%}",
                  path.read_text(encoding="utf-8"), re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(1))
    except json.JSONDecodeError as e:
        problems.append(f"{path.relative_to(THEME)}: schema is not valid JSON — {e}")
        return None


def check_filters_in_conditions():
    """Liquid forbids filters inside if/unless/elsif conditions."""
    pattern = re.compile(r"{%-?\s*(if|unless|elsif)\s+([^%]*?)-?%}")
    for f in sorted(THEME.rglob("*.liquid")):
        for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            for _, cond in pattern.findall(line):
                # `default:` inside a condition is also invalid, but flag any pipe.
                if "|" in cond:
                    problems.append(
                        f"{f.relative_to(THEME)}:{i}: filter used inside a condition "
                        f"-> {cond.strip()!r}. Assign it to a variable first.")


def check_empty_defaults():
    """A setting may omit `default`, but must not set it to an empty string."""
    p = THEME / "config" / "settings_schema.json"
    if not p.exists():
        return
    for group in json.loads(p.read_text(encoding="utf-8")):
        for s in group.get("settings", []):
            if s.get("default") == "":
                problems.append(
                    f"config/settings_schema.json: setting id={s.get('id')!r} has "
                    f'"default": "" — omit the key entirely instead.')


def check_settings_current_is_materialised():
    """`current` must be a settings object, not a preset name.

    settings_data.json may set `"current": "Dawn"` to point at a named preset.
    Shopify accepts the push without complaint, but the storefront then renders
    from schema defaults — every customised value (logo, fonts, colour schemes)
    is silently ignored. Symptom: theme pushes fine, site looks untouched.
    """
    p = THEME / "config" / "settings_data.json"
    if not p.exists():
        return
    data = json.loads(p.read_text(encoding="utf-8"))
    if isinstance(data.get("current"), str):
        problems.append(
            f'config/settings_data.json: "current" is the preset name '
            f'{data["current"]!r} rather than a settings object. The storefront '
            f"will fall back to schema defaults and ignore your settings. Copy "
            f'presets[{data["current"]!r}] into "current".')


def check_range_steps():
    """A `range` setting value must sit exactly on min + n*step.

    Shopify rejects the whole template file with "Setting 'x' must be a step in
    the range" — and the CLI reports the push as succeeding while silently
    keeping the previous version, so the change just appears not to happen.
    """
    ranges = {}
    for f in (THEME / "sections").glob("*.liquid"):
        sch = schema_of(f)
        if not sch:
            continue
        for s in sch.get("settings", []):
            if s.get("type") == "range":
                ranges[(f.stem, s["id"])] = (s.get("min", 0), s.get("max"), s.get("step", 1))

    for tpl in sorted((THEME / "templates").rglob("*.json")):
        try:
            data = json.loads(tpl.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        for sec in (data.get("sections") or {}).values():
            stype = sec.get("type")
            for sid, val in (sec.get("settings") or {}).items():
                spec = ranges.get((stype, sid))
                if not spec or not isinstance(val, (int, float)):
                    continue
                lo, hi, step = spec
                if hi is not None and not (lo <= val <= hi):
                    problems.append(
                        f"templates/{tpl.name}: '{stype}' setting '{sid}'={val} "
                        f"is outside its range {lo}-{hi}.")
                elif step and (val - lo) % step != 0:
                    problems.append(
                        f"templates/{tpl.name}: '{stype}' setting '{sid}'={val} "
                        f"is not a step of {step} from {lo}. Nearest valid: "
                        f"{lo + round((val - lo) / step) * step}.")


def check_template_sections():
    """Every section a JSON template uses must exist and be allowed there."""
    available = {p.stem for p in (THEME / "sections").glob("*.liquid")}
    for tpl in sorted((THEME / "templates").rglob("*.json")):
        try:
            data = json.loads(tpl.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            problems.append(f"templates/{tpl.name}: invalid JSON — {e}")
            continue

        # index.json -> "index", page.about.json -> "page"
        tpl_kind = tpl.stem.split(".")[0]

        for name, sec in (data.get("sections") or {}).items():
            stype = sec.get("type")
            if stype not in available:
                problems.append(
                    f"templates/{tpl.name}: section '{name}' has type "
                    f"'{stype}' but sections/{stype}.liquid does not exist.")
                continue

            sch = schema_of(THEME / "sections" / f"{stype}.liquid") or {}
            enabled = (sch.get("enabled_on") or {}).get("templates")
            disabled = (sch.get("disabled_on") or {}).get("templates")
            if enabled is not None and tpl_kind not in enabled and "*" not in enabled:
                problems.append(
                    f"templates/{tpl.name}: section '{stype}' is only enabled on "
                    f"{enabled}, not '{tpl_kind}'.")
            if disabled and (tpl_kind in disabled or "*" in disabled):
                problems.append(
                    f"templates/{tpl.name}: section '{stype}' is disabled on "
                    f"'{tpl_kind}'.")


def check_template_setting_ids():
    """Every setting a JSON template sets must exist in that section's schema.

    Shopify ignores a setting whose id is not in the schema. No error, no
    warning — the value simply never reaches the page. This cost a whole
    paragraph on the homepage: editorial-split calls its body field `text`,
    the template said `body`, the push reported success and the copy was
    just missing. Same failure mode as `current: "Dawn"` above: the push
    looks fine and the storefront quietly ignores what you wrote.
    """
    for tpl in sorted((THEME / "templates").rglob("*.json")):
        try:
            data = json.loads(tpl.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue  # check_template_sections already reports bad JSON

        for name, sec in (data.get("sections") or {}).items():
            sch = schema_of(THEME / "sections" / f"{sec.get('type')}.liquid")
            if not sch:
                continue

            ids = {s["id"] for s in (sch.get("settings") or []) if s.get("id")}
            for key in (sec.get("settings") or {}):
                if key not in ids:
                    problems.append(
                        f"templates/{tpl.name}: section '{name}' "
                        f"({sec.get('type')}) sets '{key}', which is not in "
                        f"its schema — Shopify will ignore it silently.")

            per_block = {
                b.get("type"): {s["id"] for s in (b.get("settings") or [])
                                if s.get("id")}
                for b in (sch.get("blocks") or [])
            }
            for bname, blk in (sec.get("blocks") or {}).items():
                known = per_block.get(blk.get("type"))
                if known is None:
                    continue
                for key in (blk.get("settings") or {}):
                    if key not in known:
                        problems.append(
                            f"templates/{tpl.name}: block '{name}.{bname}' "
                            f"({blk.get('type')}) sets '{key}', which is not "
                            f"in its schema — Shopify will ignore it silently.")


def check_contact_settings():
    """Contact settings that silently delete a CTA when they are blank.

    `shopify theme push` uploads config/settings_data.json, so a stale local
    copy overwrites whatever was set in the theme editor. That happened: the
    WhatsApp number was entered in the editor, a later push reset it to "",
    and every WhatsApp link on the store — the floating bubble and the quote
    button that is the only call to action on a product page — disappeared
    without any error. Nothing in a push warns you.
    """
    data = THEME / "config" / "settings_data.json"
    if not data.exists():
        return
    try:
        current = (json.loads(data.read_text(encoding="utf-8")) or {}).get("current")
    except json.JSONDecodeError:
        return  # check_settings_current_is_materialised reports this
    if not isinstance(current, dict):
        return

    required = {
        "whatsapp_number":
            "every wa.me link disappears, including the product quote button",
        "business_name":
            "the storefront falls back to the Shopify shop name",
    }
    for key, effect in required.items():
        if key in current and not str(current[key]).strip():
            problems.append(
                f"config/settings_data.json: '{key}' is blank — {effect}. "
                f"Pushing this overwrites whatever is set in the theme editor.")


def check_inline_richtext():
    """Block-level tags in an inline_richtext setting are rejected."""
    # Map (section type, setting id) -> is inline_richtext
    inline = set()
    for f in (THEME / "sections").glob("*.liquid"):
        sch = schema_of(f)
        if not sch:
            continue
        for s in sch.get("settings", []):
            if s.get("type") == "inline_richtext":
                inline.add((f.stem, None, s.get("id")))
        for b in sch.get("blocks", []):
            for s in b.get("settings", []):
                if s.get("type") == "inline_richtext":
                    inline.add((f.stem, b.get("type"), s.get("id")))

    tag_re = re.compile(r"<\s*([a-zA-Z][a-zA-Z0-9]*)")
    for tpl in sorted((THEME / "templates").rglob("*.json")):
        try:
            data = json.loads(tpl.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        for sec in (data.get("sections") or {}).values():
            stype = sec.get("type")
            scopes = [(None, sec.get("settings") or {})]
            for blk in (sec.get("blocks") or {}).values():
                scopes.append((blk.get("type"), blk.get("settings") or {}))
            for btype, settings in scopes:
                for sid, val in settings.items():
                    if (stype, btype, sid) not in inline or not isinstance(val, str):
                        continue
                    bad = {t.lower() for t in tag_re.findall(val)} - INLINE_OK
                    if bad:
                        problems.append(
                            f"templates/{tpl.name}: '{stype}' setting '{sid}' is "
                            f"inline_richtext but contains {sorted(bad)}. "
                            f"Only {sorted(INLINE_OK)} are permitted.")


def main():
    if not THEME.exists():
        sys.exit(f"theme directory not found: {THEME}")
    check_filters_in_conditions()
    check_empty_defaults()
    check_settings_current_is_materialised()
    check_template_sections()
    check_range_steps()
    check_inline_richtext()
    check_template_setting_ids()
    check_contact_settings()

    if problems:
        print(f"{len(problems)} problem(s) found:\n")
        for p in problems:
            print(f"  - {p}")
        sys.exit(1)
    print("validate-theme: no problems found")


if __name__ == "__main__":
    main()
