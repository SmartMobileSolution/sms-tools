#!/usr/bin/env python3
"""Build generated app listings and standard app detail pages for the SMS website.

This tool uses only the Python standard library. Existing custom detail pages are
preserved; new apps can use the standard detail template by setting
detail_page.mode = "template" in assets/data/apps.json.
"""
from __future__ import annotations

import argparse
import json
import posixpath
import re
import sys
from html import escape
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "assets" / "data" / "apps.json"
TEMPLATES = ROOT / "templates"
HOME_PATH = "index.html"
APPS_PATH = "apps/index.html"
PRIVACY_PATH = "privacy/index.html"
MARKERS = {
    HOME_PATH: ("<!-- BEGIN GENERATED APP CARDS -->", "<!-- END GENERATED APP CARDS -->"),
    APPS_PATH: ("<!-- BEGIN GENERATED APP CARDS -->", "<!-- END GENERATED APP CARDS -->"),
    PRIVACY_PATH: ("<!-- BEGIN GENERATED PRIVACY CARDS -->", "<!-- END GENERATED PRIVACY CARDS -->"),
}
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ALLOWED_PLATFORMS = {"android", "ios", "windows"}
ALLOWED_STORES = {"google_play", "app_store", "microsoft_store"}
# Each store button belongs to one platform and links only to that store's own host.
STORE_PLATFORMS = {"google_play": "android", "app_store": "ios", "microsoft_store": "windows"}
STORE_HOSTS = {"google_play": "play.google.com", "app_store": "apps.apple.com", "microsoft_store": "apps.microsoft.com"}
# Official badge artwork: accessible text, display width at 48px height, CSS class and store name.
STORE_BADGES = {
    "google_play": ("Get it on Google Play", 160, "store-badge-google", "Google Play"),
    "app_store": ("Download on the App Store", 144, "store-badge-appstore", "the App Store"),
    "microsoft_store": ("Get it from Microsoft", 176, "store-badge-microsoft", "the Microsoft Store"),
}
STATIC_BADGE_LABELS = {"google_play": "Google Play", "app_store": "App Store", "microsoft_store": "Microsoft Store"}


def app_kicker(app: dict) -> str:
    """Build the visible kicker from supported platforms and category.

    Legacy app records may keep an explicit 'kicker'; new records can provide
    only 'category' and 'platforms' to avoid repeating platform labels.
    """
    explicit = app.get("kicker")
    if explicit:
        return str(explicit)
    platform_labels = [str(platform).upper() for platform in app.get("platforms", [])]
    category = str(app.get("category", "")).strip()
    if category:
        platform_labels.append(category.upper())
    return " · ".join(platform_labels)


def app_status_label(app: dict) -> str:
    """Derive the small platform status label unless an explicit override exists."""
    explicit = app.get("status_label")
    if explicit:
        return str(explicit)
    return " · ".join(str(platform).upper() for platform in app.get("platforms", []))


def app_icon_alt(app: dict) -> str:
    """Use a predictable accessible icon label unless a specific one is supplied."""
    return str(app.get("icon_alt") or f"{app.get('name', 'App')} app icon")


class BuildError(Exception):
    pass


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise BuildError(f"Missing file: {path.relative_to(ROOT)}") from exc
    except json.JSONDecodeError as exc:
        raise BuildError(f"Invalid JSON in {path.relative_to(ROOT)}: {exc}") from exc


def html(value: object) -> str:
    return escape(str(value or ""), quote=True)


def template_text(name: str) -> str:
    path = TEMPLATES / name
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise BuildError(f"Missing template: {path.relative_to(ROOT)}") from exc


def fill_template(name: str, values: dict[str, str]) -> str:
    source = template_text(name)
    for key, value in values.items():
        source = source.replace(f"@@{key}@@", value)
    remaining = re.findall(r"@@[A-Z0-9_]+@@", source)
    if remaining:
        raise BuildError(f"Unresolved placeholders in {name}: {', '.join(sorted(set(remaining)))}")
    return source


def site_file_exists(site_path: str) -> bool:
    candidate = ROOT / site_path.lstrip("/")
    if site_path.endswith("/"):
        candidate = candidate / "index.html"
    return candidate.is_file()


def relative_url(source_page: str, target_path: str) -> str:
    """Return a relative URL from a generated page to a site-root-relative path."""
    source_dir = posixpath.dirname(source_page) or "."
    target = target_path.lstrip("/")
    if target.endswith("/"):
        result = posixpath.relpath(target.rstrip("/"), source_dir) + "/"
    else:
        result = posixpath.relpath(target, source_dir)
    return result


def validate_manifest(data: dict) -> tuple[dict, list[dict]]:
    if data.get("schema_version") != 1:
        raise BuildError("assets/data/apps.json must set schema_version to 1")
    site = data.get("site")
    if not isinstance(site, dict):
        raise BuildError("Manifest is missing the 'site' object")
    badge_assets = site.get("store_badges", {})
    if set(badge_assets) != ALLOWED_STORES:
        raise BuildError("site.store_badges must define google_play, app_store and microsoft_store")
    for store, path in badge_assets.items():
        if not isinstance(path, str) or not (ROOT / path).is_file():
            raise BuildError(f"Store badge asset for {store} does not exist: {path}")

    apps = data.get("apps")
    if not isinstance(apps, list):
        raise BuildError("Manifest 'apps' must be an array")
    seen: set[str] = set()
    public_apps: list[dict] = []
    for index, app in enumerate(apps):
        prefix = f"apps[{index}]"
        if not isinstance(app, dict):
            raise BuildError(f"{prefix} must be an object")
        slug = app.get("slug", "")
        if not isinstance(slug, str) or not SLUG_RE.fullmatch(slug):
            raise BuildError(f"{prefix}.slug must be lowercase kebab-case")
        if slug in seen:
            raise BuildError(f"Duplicate app slug: {slug}")
        seen.add(slug)
        visibility = app.get("website_visibility", "draft")
        if visibility not in {"draft", "public"}:
            raise BuildError(f"{prefix}.website_visibility must be draft or public")
        if visibility == "draft":
            continue

        required = ["name", "short_name", "short_description", "platforms", "icon", "stores", "detail_page"]
        missing = [key for key in required if key not in app]
        if missing:
            raise BuildError(f"{prefix} is missing: {', '.join(missing)}")
        if not isinstance(app["platforms"], list) or not app["platforms"] or not set(app["platforms"]).issubset(ALLOWED_PLATFORMS):
            raise BuildError(f"{prefix}.platforms must contain android, ios and/or windows")
        tags = app.get("tags", [])
        if not isinstance(tags, list) or any(not isinstance(tag, str) or not tag.strip() for tag in tags):
            raise BuildError(f"{prefix}.tags must be an array of non-empty strings")
        if app.get("card_style", "default") not in {"default", "secondary", "pictarow"}:
            raise BuildError(f"{prefix}.card_style must be default, secondary or pictarow")
        if not app.get("category") and not app.get("kicker"):
            raise BuildError(f"{prefix} needs a category for its app label")
        if not (ROOT / app["icon"]).is_file():
            raise BuildError(f"{prefix}.icon does not exist: {app['icon']}")

        detail_path = f"apps/{slug}/"
        detail = app["detail_page"]
        if not isinstance(detail, dict) or detail.get("mode") not in {"custom", "template"}:
            raise BuildError(f"{prefix}.detail_page.mode must be custom or template")
        if detail["mode"] == "custom" and not site_file_exists(detail_path):
            raise BuildError(f"{prefix} is custom but {detail_path}index.html does not exist")
        if detail["mode"] == "template":
            validate_template_detail(app, prefix)

        stores = app["stores"]
        if not isinstance(stores, list):
            raise BuildError(f"{prefix}.stores must be an array")
        store_seen: set[str] = set()
        for item in stores:
            store = item.get("store") if isinstance(item, dict) else None
            if store not in ALLOWED_STORES or store in store_seen:
                raise BuildError(f"{prefix}.stores contains an invalid or duplicate store: {store}")
            store_seen.add(store)
            expected_platform = STORE_PLATFORMS[store]
            if expected_platform not in app["platforms"]:
                raise BuildError(f"{prefix} advertises {store} but does not list {expected_platform}")
            if item.get("show_badge", True) and store not in badge_assets:
                raise BuildError(f"{prefix} requests missing badge asset for {store}")
            url = item.get("url")
            if url:
                parsed = urlparse(url)
                expected_host = STORE_HOSTS[store]
                if parsed.scheme != "https" or parsed.netloc.lower() != expected_host:
                    raise BuildError(f"{prefix} has an unexpected {store} URL: {url}")

        links = app.get("links", {"detail": True})
        if not isinstance(links, dict) or links.get("detail", True) is not True:
            raise BuildError(f"{prefix}.links.detail must be true for a listed app")
        privacy = app.get("privacy", {})
        if not isinstance(privacy, dict):
            raise BuildError(f"{prefix}.privacy must be an object")
        policies = privacy.get("policies", [])
        if not isinstance(policies, list):
            raise BuildError(f"{prefix}.privacy.policies must be an array")
        for policy in policies:
            policy_path = policy.get("path", "")
            if not policy_path or not site_file_exists(policy_path):
                raise BuildError(f"{prefix} privacy page does not exist: {policy_path}")
        terms_path = privacy.get("terms_path")
        if terms_path and not site_file_exists(terms_path):
            raise BuildError(f"{prefix} Terms page does not exist: {terms_path}")
        public_apps.append(app)

    public_apps.sort(key=lambda item: (int(item.get("display_order", 999)), item["slug"]))
    return site, public_apps


def validate_template_detail(app: dict, prefix: str) -> None:
    detail = app["detail_page"]
    hero = detail.get("hero")
    if not isinstance(hero, dict) or not hero.get("description"):
        raise BuildError(f"{prefix}.detail_page.hero needs a description")
    if not (hero.get("eyebrow") or app_kicker(app)):
        raise BuildError(f"{prefix}.detail_page.hero needs a platform/category label")
    for section_name in ("features", "workflow", "screenshots", "plans"):
        value = detail.get(section_name, [])
        if not isinstance(value, list):
            raise BuildError(f"{prefix}.detail_page.{section_name} must be an array")
    if detail.get("gallery_layout", "default") not in {"default", "wide"}:
        raise BuildError(f"{prefix}.detail_page.gallery_layout must be default or wide")
    for screenshot in detail.get("screenshots", []):
        path = screenshot.get("path", "")
        if not path or not (ROOT / path).is_file():
            raise BuildError(f"{prefix} screenshot does not exist: {path}")
        if not screenshot.get("alt") or not screenshot.get("caption"):
            raise BuildError(f"{prefix} screenshots need alt and caption text")
    for feature in detail.get("features", []):
        if not feature.get("title") or not feature.get("description"):
            raise BuildError(f"{prefix} features need title and description")
    for step in detail.get("workflow", []):
        if not step.get("title") or not step.get("description"):
            raise BuildError(f"{prefix} workflow items need title and description")
    for plan in detail.get("plans", []):
        if not plan.get("label") or not plan.get("title"):
            raise BuildError(f"{prefix} plans need label and title")


def replace_region(content: str, start_marker: str, end_marker: str, generated: str, path: str) -> str:
    if content.count(start_marker) != 1 or content.count(end_marker) != 1:
        raise BuildError(f"{path} must contain exactly one generated-region marker pair")
    start = content.index(start_marker) + len(start_marker)
    end = content.index(end_marker)
    if end < start:
        raise BuildError(f"Generated-region markers are reversed in {path}")
    return content[:start] + "\n" + generated.rstrip() + "\n" + content[end:]


def load_badges(site: dict, app: dict, source_page: str) -> str:
    blocks = []
    for item in app.get("stores", []):
        if not item.get("show_badge", True):
            continue
        store = item["store"]
        asset = relative_url(source_page, site["store_badges"][store])
        alt, width, css, store_name = STORE_BADGES[store]
        image = f'<img class="store-badge-image {css}" src="{html(asset)}" width="{width}" height="48" alt="{html(alt)}" decoding="async">'
        url = item.get("url")
        if url:
            label = f"Get {app['short_name']} on {store_name}"
            blocks.append(f'<a class="store-badge store-badge-link" href="{html(url)}" target="_blank" rel="noopener noreferrer" aria-label="{html(label)}">{image}</a>')
        else:
            label = STATIC_BADGE_LABELS[store]
            static_image = image.replace(f' alt="{html(alt)}"', ' alt=""')
            blocks.append(f'<span class="store-badge store-badge-static" role="img" aria-label="{label}">{static_image}</span>')
    if not blocks:
        return ""
    return '<div class="pictarow-card-store-links app-card-store-links" aria-label="App store badges">' + "".join(blocks) + "</div>"


def make_text_link(source_page: str, path: str, label: str) -> str:
    href = relative_url(source_page, path)
    return f'<a class="text-link" href="{html(href)}">{html(label)} ↗</a>'


def render_app_card(app: dict, site: dict, page: str) -> str:
    is_home = page == "home"
    article_classes = ["app-card"]
    card_style = app.get("card_style", "default")
    if is_home and card_style in {"secondary", "pictarow"}:
        article_classes.append("app-card-secondary")
    if card_style == "pictarow":
        article_classes.append("pictarow-listing")
    if not is_home:
        article_classes.append("standalone")

    source_page = HOME_PATH if is_home else APPS_PATH
    icon_url = relative_url(source_page, app["icon"])
    heading_tag = "h3" if is_home else "h2"
    tags = "".join(f"<span>{html(tag)}</span>" for tag in app.get("tags", []))
    links: list[str] = []
    detail_url = f"apps/{app['slug']}/"
    links.append(make_text_link(source_page, detail_url, f"Explore {app['short_name']}"))
    policies = app.get("privacy", {}).get("policies", [])
    if policies:
        links.append(make_text_link(source_page, policies[0]["path"], "Privacy Policy"))
    if not is_home and app.get("links", {}).get("terms_in_apps_directory"):
        terms = app.get("privacy", {}).get("terms_path")
        if terms:
            links.append(make_text_link(source_page, terms, "Terms of Use"))
    link_html = '<span class="app-link-divider">·</span>'.join(links)
    badges = load_badges(site, app, source_page)
    values = {
        "ARTICLE_CLASS": html(" ".join(article_classes)),
        "ICON_URL": html(icon_url),
        "ICON_ALT": html(app_icon_alt(app)),
        "ICON_CLASS_SUFFIX": " pictarow-listing-icon" if card_style == "pictarow" else "",
        "KICKER": html(app_kicker(app)),
        "HEADING_TAG": heading_tag,
        "APP_NAME": html(app["name"]),
        "DESCRIPTION": html(app["short_description"]),
        "TAGS": tags,
        "LINKS": link_html,
        "BADGES": badges,
        "STATUS_LABEL": html(app_status_label(app)),
    }
    return fill_template("app-card.html", values)


def render_privacy_card(app: dict, site: dict) -> str:
    privacy = app.get("privacy", {})
    source_page = PRIVACY_PATH
    icon_html = ""
    if privacy.get("show_icon", True):
        icon_url = relative_url(source_page, app["icon"])
        icon_html = f'<img class="app-icon" src="{html(icon_url)}" alt="{html(app_icon_alt(app))}">'
    languages = "".join(f"<span>{html(policy.get('label', policy.get('language', '')))}</span>" for policy in privacy.get("policies", []))
    links: list[str] = []
    for policy in privacy.get("policies", []):
        label = policy.get("link_label") or f"Privacy Policy — {policy.get('label', policy.get('language', ''))}"
        links.append(make_text_link(source_page, policy["path"], label))
    terms = privacy.get("terms_path")
    if terms:
        links.append(make_text_link(source_page, terms, "Terms of Use"))
    link_html = '<span class="app-link-divider">·</span>'.join(links)
    return fill_template("privacy-card.html", {
        "ICON_HTML": icon_html,
        "KICKER": html(privacy.get("kicker", app_kicker(app))),
        "APP_NAME": html(app["name"]),
        "DESCRIPTION": html(privacy.get("description", app["short_description"])),
        "LANGUAGE_TAGS": languages,
        "LINKS": link_html,
    })


def render_detail_sections(app: dict, site: dict, source_page: str) -> dict[str, str]:
    detail = app["detail_page"]
    sections: dict[str, str] = {"GALLERY_SECTION": "", "FEATURES_SECTION": "", "WORKFLOW_SECTION": "", "PLANS_SECTION": ""}

    screenshots = detail.get("screenshots", [])
    if screenshots:
        cards = []
        for item in screenshots:
            src = relative_url(source_page, item["path"])
            width = f' width="{int(item["width"])}"' if item.get("width") else ""
            height = f' height="{int(item["height"])}"' if item.get("height") else ""
            cards.append(f'<figure class="screenshot-card"><img src="{html(src)}"{width}{height} alt="{html(item["alt"])}" loading="lazy" decoding="async"><figcaption>{html(item["caption"])}</figcaption></figure>')
        gallery_class = "generated-app-gallery generated-app-gallery-wide" if detail.get("gallery_layout") == "wide" else "generated-app-gallery"
        sections["GALLERY_SECTION"] = f'''<section class="container product-gallery-section {gallery_class}" aria-label="{html(app['short_name'])} screenshots"><div class="section-heading"><div><div class="eyebrow">APP PREVIEW</div><h2>A closer look at {html(app['short_name'])}.</h2></div></div><div class="screenshot-gallery">{"".join(cards)}</div></section>'''

    features = detail.get("features", [])
    if features:
        cards = "".join(f'<article class="feature-card"><h3>{html(item["title"])}</h3><p>{html(item["description"])}</p></article>' for item in features)
        sections["FEATURES_SECTION"] = f'''<section id="features" class="container product-section"><div class="section-heading"><div><div class="eyebrow">APP FEATURES</div><h2>What you can do with {html(app['short_name'])}.</h2></div></div><div class="feature-grid">{cards}</div></section>'''

    workflow = detail.get("workflow", [])
    if workflow:
        cards = "".join(f'<article class="feature-card"><div class="feature-number">{index:02d}</div><h3>{html(item["title"])}</h3><p>{html(item["description"])}</p></article>' for index, item in enumerate(workflow, 1))
        sections["WORKFLOW_SECTION"] = f'''<section id="how-it-works" class="container product-section"><div class="section-heading"><div><div class="eyebrow">HOW IT WORKS</div><h2>{html(detail.get('workflow_heading', 'A simple workflow'))}</h2></div></div><div class="feature-grid">{cards}</div></section>'''

    plans = detail.get("plans", [])
    if plans:
        cards = []
        for plan in plans:
            items = "".join(f"<li>{html(item)}</li>" for item in plan.get("items", []))
            description = f'<p>{html(plan["description"])}</p>' if plan.get("description") else ""
            cards.append(f'''<article class="generated-plan-card"><div class="pictarow-plan-label">{html(plan['label'])}</div><h3>{html(plan['title'])}</h3>{description}<ul>{items}</ul></article>''')
        sections["PLANS_SECTION"] = f'''<section id="plans" class="container product-section"><div class="section-heading"><div><div class="eyebrow">PLANS</div><h2>{html(detail.get('plans_heading', 'Choose the plan that works for you.'))}</h2></div></div><div class="generated-plan-grid">{"".join(cards)}</div></section>'''
    return sections


def render_detail_page(app: dict, site: dict) -> str:
    detail = app["detail_page"]
    source_page = f"apps/{app['slug']}/index.html"
    hero = detail["hero"]
    highlight = f'<br><span>{html(hero["highlight"])}</span>' if hero.get("highlight") else ""
    icon_url = relative_url(source_page, app["icon"])
    tags = "".join(f"<span>{html(tag)}</span>" for tag in app.get("tags", []))
    badges = load_badges(site, app, source_page)
    if badges:
        badges = badges.replace('class="pictarow-card-store-links app-card-store-links"', 'class="pictarow-store-actions"')
    sections = render_detail_sections(app, site, source_page)
    privacy = app.get("privacy", {})
    policy_path = privacy.get("policies", [{}])[0].get("path") if privacy.get("policies") else None
    footer_links = []
    if policy_path:
        footer_links.append(f'<a class="button secondary" href="{html(relative_url(source_page, policy_path))}">Privacy Policy</a>')
    if privacy.get("terms_path"):
        footer_links.append(f'<a class="button secondary" href="{html(relative_url(source_page, privacy["terms_path"]))}">Terms of Use</a>')
    footer = detail.get("footer", {})
    return fill_template("app-detail.html", {
        "PAGE_TITLE": html(detail.get("page_title", app["name"])),
        "SEO_DESCRIPTION": html(detail.get("seo_description", app["short_description"])),
        "APP_CLASS": "generated-app-detail",
        "HERO_EYEBROW": html(hero.get("eyebrow") or app_kicker(app)),
        "HERO_TITLE": html(hero.get("title", app["short_name"])),
        "HERO_HIGHLIGHT": highlight,
        "HERO_DESCRIPTION": html(hero["description"]),
        "ICON_URL": html(icon_url),
        "ICON_ALT": html(app_icon_alt(app)),
        "STORE_BADGES": badges,
        "TAGS": tags,
        **sections,
        "FOOTER_EYEBROW": html(footer.get("eyebrow", "PRIVACY & SUPPORT")),
        "FOOTER_TITLE": html(footer.get("title", f"Learn more about {app['short_name']}.")),
        "FOOTER_DESCRIPTION": html(footer.get("description", f"Contact {site.get('brand_name', 'Smart Mobile Solution')} for support.")),
        "FOOTER_LINKS": "".join(footer_links),
        "SUPPORT_EMAIL": html(site.get("support_email", "")),
        "YEAR_LABEL": html(site.get("brand_name", "Smart Mobile Solution")),
    })


def build_outputs(data: dict) -> dict[str, str]:
    site, apps = validate_manifest(data)
    home = (ROOT / HOME_PATH).read_text(encoding="utf-8")
    apps_page = (ROOT / APPS_PATH).read_text(encoding="utf-8")
    privacy_page = (ROOT / PRIVACY_PATH).read_text(encoding="utf-8")
    home_cards = "\n".join(render_app_card(app, site, "home") for app in apps)
    directory_cards = "\n".join(render_app_card(app, site, "apps") for app in apps)
    privacy_cards = "\n".join(render_privacy_card(app, site) for app in apps if app.get("privacy", {}).get("policies"))
    outputs = {
        HOME_PATH: replace_region(home, *MARKERS[HOME_PATH], home_cards, HOME_PATH),
        APPS_PATH: replace_region(apps_page, *MARKERS[APPS_PATH], directory_cards, APPS_PATH),
        PRIVACY_PATH: replace_region(privacy_page, *MARKERS[PRIVACY_PATH], privacy_cards, PRIVACY_PATH),
    }
    for app in apps:
        if app["detail_page"]["mode"] == "template":
            path = f"apps/{app['slug']}/index.html"
            outputs[path] = render_detail_page(app, site)
    return outputs


def run_build(check_only: bool) -> int:
    try:
        data = read_json(MANIFEST_PATH)
        outputs = build_outputs(data)
    except (BuildError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    drift = []
    for relative_path, generated in outputs.items():
        path = ROOT / relative_path
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current != generated:
            drift.append(relative_path)
            if not check_only:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(generated, encoding="utf-8")
                print(f"UPDATED {relative_path}")
    if check_only:
        if drift:
            print("Generated files are out of date:")
            for path in drift:
                print(f" - {path}")
            return 1
        print(f"OK: {len(outputs)} generated pages are up to date.")
        return 0
    print(f"Build complete. {len(outputs)} generated files checked; {len(drift)} updated.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate SMS app listings and template-based app detail pages.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Check generated output without writing files.")
    mode.add_argument("--build", action="store_true", help="Generate app cards, privacy entries and standard detail pages (default).")
    args = parser.parse_args()
    return run_build(check_only=args.check)


if __name__ == "__main__":
    raise SystemExit(main())
