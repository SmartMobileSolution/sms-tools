# SMS App Launch Pipeline

**Scope:** M1 — standard App Launch Package; M2 — manifest-driven website generator.  
**Website architecture:** static HTML/CSS/JavaScript hosted on GitHub Pages. The generator uses only Python's standard library; no frontend framework, package manager or third-party Python dependency is required.

## 1. The source of truth

assets/data/apps.json is the canonical structured registry for public website content. It controls:

- Home app cards.
- Apps Directory cards.
- Privacy Directory entries and available policy languages.
- Store badges and verified external store destinations.
- Standard template-based app detail pages.

The Markdown files inside app-packages/<slug>/ contain only website-facing app copy. Privacy Policy and Terms source content is supplied separately by the owner as plain text or a file when those pages are prepared. These source documents are not parsed by the website generator. The manifest is the single structured source for public cards, store badges, screenshot mapping and template detail pages. Do not duplicate manifest data in Markdown files.

Existing bespoke detail pages can be preserved with detail_page.mode set to custom. A new app should normally use detail_page.mode set to template so its detail page is generated from structured manifest data.

## 2. Create a package for a new app

From the repository root, run:

    python3 tools/new_app.py --slug my-new-app --name "My New App"

This creates:

    app-packages/my-new-app/
    ├── README.md
    ├── APP_BRIEF.md
    ├── PRODUCT_FEATURES.md
    └── assets/
        ├── icon/
        └── screenshots/

It also adds a website_visibility: "draft" entry to assets/data/apps.json. Draft apps do not appear on the public site and are excluded from public-page generation until reviewed and switched to public.

## 3. Complete the source package

Prepare only information that will be used by the public website:

- **APP_BRIEF.md:** app name, short name when needed, category, supported platforms, short description, tags and the detail-page hero introduction.
- **PRODUCT_FEATURES.md:** user-facing feature cards, the steps shown in the website workflow, and the plan cards that the page will actually display.
- **Assets:** the original app icon and genuine product screenshots.
- **Privacy Policy / Terms source:** send the actual approved text as plain text or a file when ready. Do not fill out a separate data-flow questionnaire or create a separate legal-source checklist.

Enter each store platform and exact public listing URL directly in `assets/data/apps.json`. If a public listing does not exist yet, keep its URL as null; the official badge can still be displayed without a link. Screenshot paths, captions and alt text also belong only in the manifest.

Do not collect package IDs, billing product IDs, target-country lists, internal app status, design documents or other technical details unless they are actually displayed on the website. The owner supplies the Privacy Policy and Terms wording; the website workflow formats that source content into pages and does not independently write, expand, translate or legally approve it.

### Asset convention

- Default icon: app-packages/<slug>/assets/icon/app-icon.png.
- Screenshots: app-packages/<slug>/assets/screenshots/screen-01.png, screen-02.png, etc.
- Preserve original files. If a smaller WebP derivative is needed, add a separate file and inspect it before use.
- Do not use storyboard wireframes or concept mockups as real product screenshots.
- Store badges are site-wide assets and do not need to be copied into each package.

## 4. Update the manifest

Edit the draft record in assets/data/apps.json:

1. Keep `website_visibility: "draft"` while the page is being prepared; set it to `"public"` only after review.
2. Fill the app name, short name when needed, category, short description, platforms, tags and icon path.
3. Add only the store badges for supported platforms and enter the exact public listing URL, or null until it exists.
4. When Privacy Policy and/or Terms text is ready, send the source as plain text or a file. The page is formatted using the existing SMS legal-page layout; the table of contents and section anchors follow the headings in the supplied source. Do not add policy topics, clauses or legal claims that are absent from the source. Keep the original language and wording unless the owner explicitly requests editing or translation. Add manifest paths only after the actual pages exist.
5. For `detail_page.mode: "template"`, enter the hero introduction and the feature, workflow, screenshot and plan content that will actually appear. The hero label is derived from platform + category; title, icon alt text, status label, card style and standard footer copy have defaults. Screenshot path, caption and alt text are managed together in the manifest.
6. Use `mode: "custom"` only when the page needs a hand-built layout; the generator preserves that custom page.

The example manifest already contains the three current SMS apps as working examples. Their bespoke detail pages are preserved and are not overwritten by the generator.

## 5. Generate and validate the site

    # Generate Home cards, Apps Directory cards, Privacy Directory entries,
    # and all template-mode detail pages.
    python3 tools/build_site.py --build

    # Check generated output without writing files.
    python3 tools/build_site.py --check

The builder checks the manifest, duplicate slugs, icon and badge files, screenshot files for template pages, store/platform compatibility, expected store URL hosts, detail pages and Privacy/Terms destinations. It then writes only the marked generated regions in the three listing pages and detail pages whose mode is template.

Generated regions are delimited by HTML comments. Do not manually edit content inside those regions; update apps.json and run the builder instead.

## 6. Review and publish

Before committing:

1. Run python3 tools/build_site.py --check and python3 -m unittest discover -s tests.
2. Inspect the Home, Apps Directory, Privacy Directory and new detail page at desktop and mobile widths.
3. Check icon/screenshot sharpness, order, alt text, store destinations and whether a non-public store badge is intentionally unlinked.
4. Compare each generated Privacy Policy / Terms page against the exact owner-supplied source. Preserve its headings, order, meaning and level of detail; surface missing or unclear metadata for the owner rather than inventing it.
5. Review the diff. Preserve existing custom app detail pages and all original assets.
6. Commit to main only when the owner has assigned the task and the content is approved. Check the GitHub Pages workflow before reporting publication.

## 7. Important boundaries

- The generator does not write Privacy Policy or Terms legal content. The assistant formats the owner's supplied source text into the existing website page design, preserving the source's headings and content. It may create a contents navigation from those headings, but must not add legal provisions, claims, dates, governing law, contact details, translations or other factual material not present in the source. The owner remains responsible for the legal content and approval.
- The generator does not infer store availability or create dummy links.
- The generator does not convert, compress or overwrite source image files.
- Existing custom pages (mode: custom) remain hand-maintained. The standard detail template applies to new apps unless a custom design is explicitly required.
- apps.json is the public website's data source; package Markdown files are supporting source/review documents. Keep both aligned when an approved product fact changes.

## 8. Current examples

The manifest includes:

- Pictarow — iOS and Android badges, no public store URLs yet; custom detail page; current platform-specific Free/Premium content remains in its custom page.
- Kids Safe — Android-only, verified Google Play URL; custom detail page; English and Vietnamese Privacy Policy entries.
- App Locker — Android-only, verified Google Play URL; custom detail page; English Privacy Policy entry.


## 9. M3 — Automated QA and post-deploy smoke tests

### Pre-merge / push quality checks

The `.github/workflows/site-quality.yml` workflow runs on pull requests targeting `main`, pushes to `main`, and manual dispatch. It uses Python 3.12 and no third-party Python packages.

The quality job runs, in order:

1. Parse `assets/data/apps.json` as JSON.
2. Run all unit tests with `python -m unittest discover -s tests -v`.
3. Run `python tools/build_site.py --build`.
4. Run `python tools/build_site.py --check`.
5. Run `python tools/validate_site.py` to audit the public app registry, required HTML metadata, duplicate IDs, image alt attributes, local HTML links and anchors, local CSS asset references, and unresolved template placeholders.
6. Run `git diff --check` and fail if generation or QA leaves modified/untracked files. This means generated HTML must be committed alongside the manifest/template change.

The audit is local and deterministic; it does not make external network requests or assert that third-party store pages are available.

### Post-deploy smoke test

The `.github/workflows/site-smoke.yml` workflow listens for a successful `deployment_status` event. It can also be started manually with `workflow_dispatch`. It runs `tools/smoke_test_live.py` against:

- Home, Apps Directory and Privacy Directory.
- Pictarow, Kids Safe and App Locker detail pages.
- The owner-provided Google Play WebP and App Store SVG badge assets.

Each request must return HTTP 200, expected content type, and a small page-content marker (for HTML pages). The script retries transient failures and returns a failing check if any endpoint remains unavailable.

Manual local commands:

    python -m unittest discover -s tests -v
    python tools/build_site.py --build
    python tools/build_site.py --check
    python tools/validate_site.py
    python tools/smoke_test_live.py --base-url https://smartmobilesolution.github.io/sms-tools

### Deployment gating boundary

GitHub Pages currently uses its GitHub-managed **pages build and deployment** workflow for branch publishing; there is no repository-owned Pages workflow to insert a pre-deploy dependency into. The new quality workflow reports checks on pull requests and pushes, while the built-in Pages workflow remains responsible for deployment. A push directly to `main` can therefore start Pages deployment independently of the quality workflow.

The repository's branch-protection / required-status-check settings have intentionally not been changed. To enforce a true pre-merge gate, a repository owner must require the `Site quality checks / validate` status check for `main` in GitHub settings. The post-deploy smoke test is independent and verifies the public result after Pages deployment.

### M3 boundaries

- No frontend framework, Node package manager or third-party Python dependency was added.
- No GitHub Pages source/configuration, branch-protection rule or repository setting was changed.
- Legal policy wording is supplied by the owner and is not authored, expanded or legally approved by the website generator or CI.
- External store URLs are structurally checked by the app registry; their availability is not tested over the network.
