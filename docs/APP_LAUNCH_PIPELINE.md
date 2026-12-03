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

The Markdown documents inside app-packages/<slug>/ are the supporting product/launch source pack for owner and agent review. They are not parsed by the website generator. Confirmed, approved website-ready facts must be transferred into the matching apps.json record before a draft app is published.

Existing bespoke detail pages can be preserved with detail_page.mode set to custom. A new app should normally use detail_page.mode set to template so its detail page is generated from structured manifest data.

## 2. Create a package for a new app

From the repository root, run:

    python3 tools/new_app.py --slug my-new-app --name "My New App"

This creates:

    app-packages/my-new-app/
    ├── README.md
    ├── APP_BRIEF.md
    ├── PRODUCT_FEATURES.md
    ├── MONETIZATION.md
    ├── PRIVACY_DATA_FLOW.md
    ├── STORE_INFORMATION.md
    ├── PRIVACY_POLICY_SOURCE.md
    ├── TERMS_SOURCE.md
    └── assets/
        ├── icon/
        └── screenshots/

It also adds a website_visibility: "draft" entry to assets/data/apps.json. Draft apps do not appear on the public site and are excluded from public-page generation until reviewed and switched to public.

## 3. Complete the source package

Fill the Markdown files with confirmed information. Distinguish decisions as AGREED, PROPOSED or OPEN. Do not present a planned feature as shipped functionality.

### Required before website publication

- App name, short name, lowercase slug, category/kicker, supported platforms and short description.
- App icon and approved screenshot assets, with approved captions and alt text.
- Confirmed features, user workflow, product limitations and supported use cases.
- Free/Premium rules separated by Android and iOS where they differ; ad requirements, subscription terms and trial availability.
- Android package ID / iOS Bundle ID and real store listing URLs where public listings exist.
- Privacy/data-flow inventory, SDKs, permissions, local/server/cloud behavior and deletion/retention facts.
- Owner-approved Privacy Policy and Terms source where these documents are to be published.

A store URL must be a real listing URL. Leave it null in the manifest until the public listing exists. The official badge can be displayed without a link.

### Asset convention

- Default icon: app-packages/<slug>/assets/icon/app-icon.png.
- Screenshots: app-packages/<slug>/assets/screenshots/screen-01.png, screen-02.png, etc.
- Preserve original files. If a smaller WebP derivative is needed, add a separate file and inspect it before use.
- Do not use storyboard wireframes or concept mockups as real product screenshots.
- Store badges are site-wide assets and do not need to be copied into each package.

## 4. Update the manifest

Edit the draft record in assets/data/apps.json:

1. Set website_visibility to public only after the content is approved.
2. Fill kicker, short_description, platforms, status_label, tags, icon and icon_alt.
3. Add only the stores supported by the app. Set url to the exact public listing URL or null; set show_badge according to the desired display.
4. Add real Privacy Policy and Terms paths only when those pages exist and the owner has approved their content.
5. Complete the detail_page fields. For a new app, keep mode: template and fill hero, features, workflow, screenshots, plans and optional footer copy.
6. If the detail page requires a bespoke layout, use mode: custom and create apps/<slug>/index.html manually. The generator will preserve that custom page.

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
4. Confirm Privacy Policy and Terms claims match the app's actual data practices and owner-approved source documents.
5. Review the diff. Preserve existing custom app detail pages and all original assets.
6. Commit to main only when the owner has assigned the task and the content is approved. Check the GitHub Pages workflow before reporting publication.

## 7. Important boundaries

- The generator does not write Privacy Policy or Terms legal content from an unverified data-flow summary. Those pages must be owner-approved and created separately; the generator only adds their existing links to the Privacy Directory and cards.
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

The `.github/workflows/site-smoke.yml` workflow listens for a successful `deployment_status` event in the `github-pages` environment. It can also be started manually with `workflow_dispatch`. It runs `tools/smoke_test_live.py` against:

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
- Legal policy text is not generated or approved by CI.
- External store URLs are structurally checked by the app registry; their availability is not tested over the network.
