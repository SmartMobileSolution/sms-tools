#!/usr/bin/env python3
"""Static-site QA for Smart Mobile Solution. Standard library only."""
from __future__ import annotations

import argparse
import re
import sys
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", ".github", "__pycache__", "app-packages", "templates"}
HTML_ATTRS = {
    "a": ("href",), "area": ("href",), "link": ("href",),
    "script": ("src",), "img": ("src", "srcset"), "source": ("src", "srcset"),
    "audio": ("src",), "video": ("src", "poster"), "track": ("src",),
    "iframe": ("src",), "object": ("data",), "embed": ("src",),
    "form": ("action",), "input": ("src", "formaction"),
}
CSS_URL_RE = re.compile(r"""url\(\s*(?P<quote>['"]?)(?P<url>.*?)(?P=quote)\s*\)""", re.I)
CSS_IMPORT_RE = re.compile(r"""@import\s+(?:url\(\s*)?['"](?P<url>[^'"]+)['"]\s*\)?""", re.I)


class Audit:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.html_pages = 0
        self.local_refs = 0
        self.css_refs = 0
        self.apps_count = 0

    def error(self, message: str) -> None:
        self.errors.append(message)


class PageParser(HTMLParser):
    def __init__(self, path: Path, audit: Audit) -> None:
        super().__init__(convert_charrefs=True)
        self.path = path
        self.audit = audit
        self.ids: set[str] = set()
        self.refs: list[tuple[str, str]] = []
        self.lang = ""
        self.has_title = False
        self.title_text = ""
        self.in_title = False
        self.inline_styles: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key.lower(): (value or "") for key, value in attrs}
        if tag.lower() == "html":
            self.lang = values.get("lang", "").strip()
        if tag.lower() == "title":
            self.in_title = True
        if "id" in values:
            element_id = values["id"]
            if element_id in self.ids:
                self.audit.error(f"{self.rel}: duplicate id '{element_id}'")
            self.ids.add(element_id)
        if tag.lower() == "img" and "alt" not in values:
            self.audit.error(f"{self.rel}: img element is missing an alt attribute")
        for attr in HTML_ATTRS.get(tag.lower(), ()):
            value = values.get(attr, "").strip()
            if not value:
                continue
            if attr == "srcset":
                for candidate in value.split(","):
                    candidate = candidate.strip().split()
                    if candidate:
                        self.refs.append((attr, candidate[0]))
            else:
                self.refs.append((attr, value))
        if values.get("style"):
            self.inline_styles.append(values["style"])

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title":
            self.in_title = False
            if self.title_text.strip():
                self.has_title = True

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_text += data

    @property
    def rel(self) -> str:
        return self.path.relative_to(ROOT).as_posix()


def parse_html(path: Path, audit: Audit) -> PageParser:
    parser = PageParser(path, audit)
    try:
        parser.feed(path.read_text(encoding="utf-8"))
        parser.close()
    except Exception as exc:
        audit.error(f"{path.relative_to(ROOT)}: cannot parse HTML: {exc}")
    if not parser.lang:
        audit.error(f"{parser.rel}: <html> is missing a lang attribute")
    if not parser.has_title:
        audit.error(f"{parser.rel}: <title> is missing or empty")
    try:
        if "@@" in path.read_text(encoding="utf-8"):
            audit.error(f"{parser.rel}: unresolved template placeholder marker '@@' found")
    except OSError:
        pass
    return parser


def resolve_local_reference(root: Path, source_file: Path, raw_url: str) -> tuple[Path, str] | None:
    """Resolve a local URL to a file and fragment; None means external/data URL."""
    raw_url = unescape(raw_url.strip())
    if not raw_url or raw_url.startswith("//"):
        return None
    parsed = urlsplit(raw_url)
    if parsed.scheme or parsed.netloc:
        return None

    path_text = unquote(parsed.path)
    if not path_text:
        target = source_file.resolve()
    elif path_text.startswith("/"):
        target = (root / path_text.lstrip("/")).resolve()
    else:
        target = (source_file.parent / path_text).resolve()

    try:
        target.relative_to(root.resolve())
    except ValueError as exc:
        raise ValueError(f"reference escapes the website root: {raw_url}") from exc

    if path_text.endswith("/") or target.is_dir() or (not target.exists() and not target.suffix):
        target = target / "index.html"
    return target, unquote(parsed.fragment)


def audit_reference(root: Path, source_file: Path, attribute: str, value: str, audit: Audit,
                    page_cache: dict[Path, PageParser]) -> None:
    try:
        resolved = resolve_local_reference(root, source_file, value)
    except ValueError as exc:
        audit.error(f"{source_file.relative_to(root)}: {attribute}='{value}' ({exc})")
        return
    if resolved is None:
        return

    target, fragment = resolved
    if not target.is_file():
        try:
            shown = target.relative_to(root)
        except ValueError:
            shown = target
        audit.error(f"{source_file.relative_to(root)}: broken {attribute}='{value}' (expected {shown})")
        return
    audit.local_refs += 1
    if fragment and target.suffix.lower() in {".html", ".htm"}:
        target_parser = page_cache.get(target)
        if target_parser is None:
            target_parser = parse_html(target, audit)
            page_cache[target] = target_parser
        if fragment not in target_parser.ids:
            audit.error(f"{source_file.relative_to(root)}: missing anchor #{fragment} in {target.relative_to(root)}")


def css_urls(content: str) -> list[str]:
    urls = [match.group("url").strip() for match in CSS_URL_RE.finditer(content)]
    urls.extend(match.group("url").strip() for match in CSS_IMPORT_RE.finditer(content))
    return urls


def collect_html_files(root: Path) -> list[Path]:
    result = []
    for path in root.rglob("*.html"):
        if not any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            result.append(path)
    return sorted(result)


def validate_app_registry(audit: Audit) -> None:
    try:
        sys.path.insert(0, str(ROOT / "tools"))
        import build_site  # type: ignore
        manifest = build_site.read_json(build_site.MANIFEST_PATH)
        _, apps = build_site.validate_manifest(manifest)
        audit.apps_count = len(apps)
        for app in apps:
            path = ROOT / "apps" / app["slug"] / "index.html"
            if not path.is_file():
                audit.error(f"apps.json: {app['detail_page']['mode']} detail page is missing for '{app['slug']}'")
    except Exception as exc:
        audit.error(f"apps.json: registry validation failed: {exc}")


def run_audit() -> int:
    audit = Audit()
    validate_app_registry(audit)
    pages = collect_html_files(ROOT)
    audit.html_pages = len(pages)
    parsed_pages: dict[Path, PageParser] = {}
    for page in pages:
        parsed_pages[page] = parse_html(page, audit)

    for page, parser in parsed_pages.items():
        for attribute, value in parser.refs:
            audit_reference(ROOT, page, attribute, value, audit, parsed_pages)
        for style in parser.inline_styles:
            for value in css_urls(style):
                audit_reference(ROOT, page, "style url()", value, audit, parsed_pages)

    for css_file in sorted(ROOT.rglob("*.css")):
        if any(part in SKIP_DIRS for part in css_file.relative_to(ROOT).parts):
            continue
        try:
            content = css_file.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            audit.error(f"{css_file.relative_to(ROOT)}: cannot read CSS: {exc}")
            continue
        for value in css_urls(content):
            try:
                resolved = resolve_local_reference(ROOT, css_file, value)
            except ValueError as exc:
                audit.error(f"{css_file.relative_to(ROOT)}: url('{value}') ({exc})")
                continue
            if resolved is None:
                continue
            target, _ = resolved
            if not target.is_file():
                audit.error(f"{css_file.relative_to(ROOT)}: broken CSS url('{value}')")
            else:
                audit.css_refs += 1

    if audit.errors:
        print(f"QA FAILED — {len(audit.errors)} issue(s) found.")
        for issue in audit.errors:
            print(f" - {issue}")
        return 1
    print(
        "QA PASSED — "
        f"{audit.html_pages} HTML pages, {audit.local_refs} local HTML references, "
        f"{audit.css_refs} local CSS references, {audit.apps_count} public app records."
    )
    return 0


def main() -> int:
    argparse.ArgumentParser(description="Validate the static SMS website without network requests.").parse_args()
    return run_audit()


if __name__ == "__main__":
    raise SystemExit(main())
