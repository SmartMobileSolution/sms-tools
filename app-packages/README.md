# SMS App Website Packages

This folder contains the concise source package used to prepare each app's public website content.

- Start from `_template/`; do not rename or edit it.
- Create a package with: `python3 tools/new_app.py --slug your-app-slug --name "Your App Name"`.
- Complete only the website-facing content in `APP_BRIEF.md` and `PRODUCT_FEATURES.md`.
- Provide the app's Privacy Policy and/or Terms source as plain text or a file when those pages are ready; the website pages will be formatted from that supplied content.
- Place the original icon and actual screenshots in the package asset folders.
- Enter store platforms, exact public listing URLs, screenshot captions/alt text and privacy-page destinations once in `assets/data/apps.json`.
- The website generator reads structured website fields from `assets/data/apps.json`; Markdown files are source material and are not parsed by the generator.
- A newly scaffolded app starts as `draft` and does not appear publicly until its manifest entry is reviewed and switched to `public`.
- Preserve original artwork. Do not overwrite, recompress, recolor or crop source assets.

The package intentionally excludes internal product planning, design references, package identifiers, billing product IDs and duplicate screenshot inventories unless a specific item must be displayed on the website.

See `docs/APP_LAUNCH_PIPELINE.md` for the workflow.
