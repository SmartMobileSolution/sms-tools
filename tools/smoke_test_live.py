#!/usr/bin/env python3
"""Post-deploy HTTP smoke test for the published SMS GitHub Pages site."""
from __future__ import annotations

import argparse
import os
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

DEFAULT_BASE = "https://smartmobilesolution.github.io/sms-tools"
PAGES = [
    ("/", "Smart Mobile Solution"),
    ("/apps/", "Apps with a purpose"),
    ("/apps/pictarow/", "Pictarow"),
    ("/apps/kids-safe/", "Kids Safe"),
    ("/apps/app-locker/", "App Locker"),
    ("/privacy/", "Privacy Policies"),
    ("/privacy/3d-packaging-mockup/", "In Thử Privacy Policy"),
    ("/privacy/3d-packaging-mockup/vi/", "Chính sách quyền riêng tư của In Thử"),
    ("/terms/3d-packaging-mockup/", "In Thử Terms of Use"),
    ("/terms/3d-packaging-mockup/vi/", "Điều khoản sử dụng In Thử"),
    ("/apps/cubosaic/", "Cubosaic"),
    ("/privacy/cubosaic/", "Cubosaic Privacy Policy"),
    ("/privacy/cubosaic/vi/", "Chính sách quyền riêng tư của Cubosaic"),
    ("/apps/papercell/", "Papercell"),
    ("/privacy/papercell/", "Papercell privacy policy"),
    ("/privacy/papercell/vi/", "Chính sách quyền riêng tư của Papercell"),
    ("/apps/capobara/", "Capobara"),
    ("/privacy/capobara/", "Capobara Privacy Policy"),
    ("/terms/capobara/", "Capobara Terms of Use"),
]
ASSETS = [
    ("/assets/images/googleplay-badge.webp", "image/"),
    ("/assets/images/appstore-badge.svg", "image/"),
    ("/app-packages/3d-packaging-mockup/assets/icon/app-icon.png", "image/"),
    ("/assets/images/cubosaic-icon.webp", "image/"),
    ("/assets/images/microsoftstore-badge.svg", "image/"),
    ("/assets/images/papercell-icon.webp", "image/"),
    ("/assets/images/capobara-icon.webp", "image/"),
    ("/assets/images/capobara/screenshots/screen-01.webp", "image/"),
]


def fetch(url: str, attempts: int = 4) -> tuple[int, str, bytes]:
    last_error: Exception | None = None
    for attempt in range(1, attempts + 1):
        try:
            request = Request(url, headers={"User-Agent": "SMS-Site-Smoke-Test/1.0"})
            with urlopen(request, timeout=25) as response:
                return response.status, response.headers.get("Content-Type", ""), response.read()
        except (HTTPError, URLError, TimeoutError) as exc:
            last_error = exc
            if attempt < attempts:
                time.sleep(5 * attempt)
    raise RuntimeError(f"request failed after {attempts} attempts: {last_error}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Check key pages and official badge assets after GitHub Pages deployment.")
    parser.add_argument("--base-url", default=os.environ.get("SITE_BASE_URL", DEFAULT_BASE))
    args = parser.parse_args()
    base = args.base_url.rstrip("/")
    failures: list[str] = []

    for path, marker in PAGES:
        try:
            status, content_type, body = fetch(base + path)
            page = body.decode("utf-8", errors="replace")
            if status != 200:
                failures.append(f"{path}: HTTP {status}")
            elif "text/html" not in content_type.lower():
                failures.append(f"{path}: unexpected content type {content_type!r}")
            elif marker.casefold() not in page.casefold():
                failures.append(f"{path}: expected marker {marker!r} not found")
            else:
                print(f"OK page {path} — HTTP {status}")
        except Exception as exc:
            failures.append(f"{path}: {exc}")

    for path, expected_type in ASSETS:
        try:
            status, content_type, body = fetch(base + path)
            if status != 200:
                failures.append(f"{path}: HTTP {status}")
            elif not content_type.lower().startswith(expected_type):
                failures.append(f"{path}: unexpected content type {content_type!r}")
            elif not body:
                failures.append(f"{path}: empty response body")
            else:
                print(f"OK asset {path} — HTTP {status}, {content_type}")
        except Exception as exc:
            failures.append(f"{path}: {exc}")

    if failures:
        print(f"POST-DEPLOY SMOKE TEST FAILED — {len(failures)} issue(s).")
        for failure in failures:
            print(f" - {failure}")
        return 1
    print(f"POST-DEPLOY SMOKE TEST PASSED — {len(PAGES)} pages and {len(ASSETS)} assets.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
