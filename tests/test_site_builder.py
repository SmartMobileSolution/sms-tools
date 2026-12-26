import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_site  # noqa: E402


class SiteBuilderTests(unittest.TestCase):
    def test_relative_urls_from_common_pages(self):
        self.assertEqual(build_site.relative_url("index.html", "apps/new-app/"), "apps/new-app/")
        self.assertEqual(build_site.relative_url("apps/index.html", "apps/new-app/"), "new-app/")
        self.assertEqual(build_site.relative_url("apps/new-app/index.html", "assets/images/app.png"), "../../assets/images/app.png")
        self.assertEqual(build_site.relative_url("privacy/index.html", "privacy/new-app/"), "new-app/")

    def test_replace_region_preserves_surrounding_content(self):
        source = "before<!-- START -->old<!-- END -->after"
        result = build_site.replace_region(source, "<!-- START -->", "<!-- END -->", "new cards", "fixture.html")
        self.assertEqual(result, "before<!-- START -->\nnew cards\n<!-- END -->after")

    def test_replace_region_requires_unique_markers(self):
        with self.assertRaises(build_site.BuildError):
            build_site.replace_region("<!-- START --><!-- START --><!-- END -->", "<!-- START -->", "<!-- END -->", "x", "fixture.html")

    def test_slug_pattern(self):
        self.assertRegex("new-app-2", build_site.SLUG_RE)
        self.assertNotRegex("New_App", build_site.SLUG_RE)
        self.assertNotRegex("-new-app", build_site.SLUG_RE)

    def test_website_labels_are_derived_without_duplicate_fields(self):
        app = {"name": "Sample App", "platforms": ["android", "ios"], "category": "productivity"}
        self.assertEqual(build_site.app_kicker(app), "ANDROID · IOS · PRODUCTIVITY")
        self.assertEqual(build_site.app_status_label(app), "ANDROID · IOS")
        self.assertEqual(build_site.app_icon_alt(app), "Sample App app icon")

    def test_legacy_kicker_and_accessibility_overrides_are_preserved(self):
        app = {
            "name": "Sample App",
            "platforms": ["android"],
            "category": "utilities",
            "kicker": "ANDROID · CUSTOM CATEGORY",
            "status_label": "ANDROID BETA",
            "icon_alt": "Sample app icon with a shield",
        }
        self.assertEqual(build_site.app_kicker(app), "ANDROID · CUSTOM CATEGORY")
        self.assertEqual(build_site.app_status_label(app), "ANDROID BETA")
        self.assertEqual(build_site.app_icon_alt(app), "Sample app icon with a shield")

    def test_minimal_template_app_renders_without_redundant_fields(self):
        site = build_site.read_json(build_site.MANIFEST_PATH)["site"]
        app = {
            "slug": "sample-app",
            "name": "Sample App",
            "short_name": "Sample App",
            "category": "utilities",
            "short_description": "A concise description.",
            "platforms": ["android"],
            "icon": "assets/images/kids-safe-icon.svg",
            "tags": ["Utility"],
            "stores": [],
            "detail_page": {
                "mode": "template",
                "hero": {"description": "A simple introduction."},
                "features": [],
                "workflow": [],
                "screenshots": [],
                "plans": [],
            },
        }
        card = build_site.render_app_card(app, site, "home")
        detail = build_site.render_detail_page(app, site)

        self.assertIn("ANDROID · UTILITIES", card)
        self.assertIn("Sample App app icon", card)
        self.assertIn(">ANDROID</div>", card)
        self.assertIn("ANDROID · UTILITIES", detail)
        self.assertIn("A simple introduction.", detail)



    def test_windows_app_with_microsoft_store_badge_renders(self):
        site = build_site.read_json(build_site.MANIFEST_PATH)["site"]
        app = {
            "slug": "sample-windows-app",
            "name": "Sample Windows App",
            "short_name": "Sample",
            "category": "productivity",
            "short_description": "A concise description.",
            "platforms": ["windows"],
            "status_label": "WINDOWS · COMING SOON",
            "icon": "assets/images/kids-safe-icon.svg",
            "stores": [{"store": "microsoft_store", "show_badge": True, "url": None}],
            "detail_page": {"mode": "template", "hero": {"description": "Intro."}},
        }
        card = build_site.render_app_card(app, site, "apps")
        self.assertIn("WINDOWS · PRODUCTIVITY", card)
        self.assertIn(">WINDOWS · COMING SOON</div>", card)
        self.assertIn("microsoftstore-badge.svg", card)
        self.assertIn('class="store-badge store-badge-static" role="img" aria-label="Microsoft Store"', card)
        linked = dict(app, stores=[{"store": "microsoft_store", "show_badge": True, "url": "https://apps.microsoft.com/detail/9abcdefghijk"}])
        self.assertIn('aria-label="Get Sample on the Microsoft Store"', build_site.render_app_card(linked, site, "apps"))

    def test_microsoft_store_needs_windows_platform_and_its_own_host(self):
        data = build_site.read_json(build_site.MANIFEST_PATH)
        app = next(item for item in data["apps"] if item["slug"] == "papercell")
        app["platforms"] = ["android"]
        with self.assertRaises(build_site.BuildError):
            build_site.validate_manifest(data)
        app["platforms"] = ["windows"]
        app["stores"] = [{"store": "microsoft_store", "show_badge": True, "url": "https://example.com/papercell"}]
        with self.assertRaises(build_site.BuildError):
            build_site.validate_manifest(data)


    def test_wide_gallery_layout_adds_its_class(self):
        data = build_site.read_json(build_site.MANIFEST_PATH)
        app = next(item for item in data["apps"] if item["slug"] == "papercell")
        page = build_site.render_detail_page(app, data["site"])
        self.assertIn("generated-app-gallery generated-app-gallery-wide", page)
        app["detail_page"]["gallery_layout"] = "tall"
        with self.assertRaises(build_site.BuildError):
            build_site.validate_manifest(data)


if __name__ == "__main__":
    unittest.main()
