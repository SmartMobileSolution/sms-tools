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


if __name__ == "__main__":
    unittest.main()
