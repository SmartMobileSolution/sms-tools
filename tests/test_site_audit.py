import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import validate_site  # noqa: E402


class SiteReferenceAuditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "apps" / "new-app").mkdir(parents=True)
        (self.root / "assets").mkdir()
        (self.root / "apps" / "new-app" / "index.html").write_text(
            '<html lang="en"><head><title>New App</title></head><body id="top"></body></html>',
            encoding="utf-8",
        )
        (self.root / "apps" / "index.html").write_text(
            '<html lang="en"><head><title>Apps</title></head><body><a href="new-app/#top">New</a></body></html>',
            encoding="utf-8",
        )
        (self.root / "assets" / "icon.svg").write_text("<svg/>", encoding="utf-8")
        self.source = self.root / "apps" / "index.html"

    def tearDown(self):
        self.temp.cleanup()

    def test_relative_directory_and_anchor_resolution(self):
        result = validate_site.resolve_local_reference(self.root, self.source, "new-app/#top")
        self.assertEqual(result, ((self.root / "apps" / "new-app" / "index.html").resolve(), "top"))

    def test_site_root_reference(self):
        result = validate_site.resolve_local_reference(self.root, self.source, "/assets/icon.svg")
        self.assertEqual(result, ((self.root / "assets" / "icon.svg").resolve(), ""))

    def test_external_and_data_urls_are_ignored(self):
        self.assertIsNone(validate_site.resolve_local_reference(self.root, self.source, "https://example.com/page"))
        self.assertIsNone(validate_site.resolve_local_reference(self.root, self.source, "mailto:help@example.com"))
        self.assertIsNone(validate_site.resolve_local_reference(self.root, self.source, "data:image/png;base64,AA=="))

    def test_path_escape_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_site.resolve_local_reference(self.root, self.source, "../../../outside.html")

    def test_missing_fragment_is_detectable(self):
        target, fragment = validate_site.resolve_local_reference(self.root, self.source, "new-app/#not-there")
        self.assertTrue(target.is_file())
        self.assertNotEqual(fragment, "top")


if __name__ == "__main__":
    unittest.main()
