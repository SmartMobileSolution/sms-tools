#!/usr/bin/env python3
"""Scaffold a standard SMS App Launch Package and a draft manifest entry."""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_DIR = ROOT / "app-packages" / "_template"
PACKAGE_DIR = ROOT / "app-packages"
MANIFEST = ROOT / "assets" / "data" / "apps.json"
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a new SMS app package and draft apps.json entry.")
    parser.add_argument("--slug", required=True, help="Stable lowercase kebab-case slug, e.g. my-new-app")
    parser.add_argument("--name", required=True, help="Public app name")
    args = parser.parse_args()

    slug = args.slug.strip()
    name = args.name.strip()
    if not SLUG_RE.fullmatch(slug):
        print("ERROR: --slug must use lowercase kebab-case (letters, digits and hyphens).", file=sys.stderr)
        return 2
    if not name:
        print("ERROR: --name cannot be empty.", file=sys.stderr)
        return 2

    package_path = PACKAGE_DIR / slug
    if package_path.exists():
        print(f"ERROR: package already exists: {package_path.relative_to(ROOT)}", file=sys.stderr)
        return 2

    try:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read {MANIFEST.relative_to(ROOT)}: {exc}", file=sys.stderr)
        return 1

    if any(item.get("slug") == slug for item in manifest.get("apps", [])):
        print(f"ERROR: slug already exists in apps.json: {slug}", file=sys.stderr)
        return 2

    if not TEMPLATE_DIR.is_dir():
        print("ERROR: app package template folder is missing.", file=sys.stderr)
        return 1

    shutil.copytree(TEMPLATE_DIR, package_path)
    replacements = {"{{APP_NAME}}": name, "{{APP_SLUG}}": slug}
    for path in package_path.rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        for old, new in replacements.items():
            text = text.replace(old, new)
        path.write_text(text, encoding="utf-8")

    draft = {
        "slug": slug,
        "display_order": 900,
        "website_visibility": "draft",
        "name": name,
        "short_name": name,
        "kicker": "",
        "short_description": "",
        "icon": f"app-packages/{slug}/assets/icon/app-icon.png",
        "icon_alt": f"{name} app icon",
        "platforms": [],
        "status_label": "",
        "card_style": "default",
        "tags": [],
        "stores": [],
        "links": {"detail": True, "terms_in_apps_directory": False},
        "privacy": {"description": "", "show_icon": True, "policies": []},
        "detail_page": {
            "mode": "template",
            "seo_description": "",
            "hero": {"eyebrow": "", "title": name, "highlight": "", "description": ""},
            "features": [],
            "workflow": [],
            "screenshots": [],
            "plans": [],
            "footer": {}
        }
    }
    manifest.setdefault("apps", []).append(draft)
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"Created app package: {package_path.relative_to(ROOT)}")
    print(f"Added draft manifest entry: {slug}")
    print("Next: complete the Markdown files, add assets, fill the draft entry in assets/data/apps.json, then set website_visibility to 'public' when approved.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
