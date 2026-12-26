# Smart Mobile Solution (SMS) — Website

Official static website for **Smart Mobile Solution (SMS)**, hosted with GitHub Pages.

- **Live website:** https://smartmobilesolution.github.io/sms-tools/
- **Repository:** https://github.com/SmartMobileSolution/sms-tools
- **Default branch:** `main`
- **Support:** help.mobilesolution@gmail.com
- **Last documented:** 4 December 2026

## Website pages

| Section | Path / URL |
|---|---|
| Home | `/` |
| App directory | `/apps/` |
| Pictarow detail | `/apps/pictarow/` |
| Kids Safe detail | `/apps/kids-safe/` |
| App Locker detail | `/apps/app-locker/` |
| Privacy directory | `/privacy/` |
| Contact | `/contact/` |
| Kids Safe Privacy Policy (English) | `/privacy/kids-safe/` |
| Kids Safe Privacy Policy (Vietnamese) | `/privacy/kids-safe/vi/` |
| App Locker Privacy Policy (English) | `/privacy/app-locker/` |
| Pictarow Privacy Policy (English) | `/privacy/pictarow/` |
| Pictarow Terms of Use (English) | `/terms/pictarow/` |
| Cubosaic detail (generated from `assets/data/apps.json`) | `/apps/cubosaic/` |
| Cubosaic Privacy Policy (English) | `/privacy/cubosaic/` |
| Cubosaic Privacy Policy (Vietnamese) | `/privacy/cubosaic/vi/` |
| Papercell detail (generated from `assets/data/apps.json`) | `/apps/papercell/` |
| Papercell Privacy Policy (English) | `/privacy/papercell/` |
| Papercell Privacy Policy (Vietnamese) | `/privacy/papercell/vi/` |
| Capobara detail (generated from `assets/data/apps.json`) | `/apps/capobara/` |
| Capobara Privacy Policy (English) | `/privacy/capobara/` |
| Capobara Terms of Use (English) | `/terms/capobara/` |

## Published apps

| App | Google Play | Website detail | Privacy Policy |
|---|---|---|---|
| Kids Safe: Parent Control | [Google Play](https://play.google.com/store/apps/details?id=org.app.kidsmode) · package `org.app.kidsmode` | [Kids Safe detail](/apps/kids-safe/) | English and Vietnamese |
| App Locker: Lock Apps | [Google Play](https://play.google.com/store/apps/details?id=org.app.secure.locker) · package `org.app.secure.locker` | [App Locker detail](/apps/app-locker/) | English only |
| Pictarow: Photo to Table | App Store listing not added here | [Pictarow detail](/apps/pictarow/) | [Privacy Policy](/privacy/pictarow/) · [Terms of Use](/terms/pictarow/) |
| Cubosaic: Cube Pattern Puzzle | Not yet published; Google Play badge shown without a link | [Cubosaic detail](/apps/cubosaic/) (template page) | English and Vietnamese |
| Papercell (Windows) | Not yet on the Microsoft Store; Microsoft Store badge shown without a link and a "Coming soon" status | [Papercell detail](/apps/papercell/) (template page) | English and Vietnamese |
| Capobara: Guitar Chords & Tabs | Not yet published; Google Play badge shown without a link | [Capobara detail](/apps/capobara/) (template page) | [Privacy Policy](/privacy/capobara/) · [Terms of Use](/terms/capobara/) (English only) |

Google Play URLs were supplied by the site owner. Do not infer or invent additional store links.

## Project structure

```text
.
├── index.html
├── apps/
│   ├── index.html
│   ├── pictarow/
│   │   └── index.html
│   ├── app-locker/
│   │   └── index.html
│   └── kids-safe/
│       └── index.html
├── contact/
│   └── index.html
├── privacy/
│   ├── index.html
│   ├── app-locker/
│   │   └── index.html
│   └── kids-safe/
│       ├── index.html
│       └── vi/
│           └── index.html
├── assets/
│   ├── css/
│   │   └── styles.css
│   ├── js/
│   │   └── site.js
│   └── images/
│       ├── company-logo.png
│       ├── pictarow-icon.webp
│       ├── pictarow/
│       │   └── screenshots/
│       │       └── screen-01.webp … screen-05.webp
│       ├── kids-safe-icon.svg
│       ├── app-locker-icon.webp
│       └── app-locker/
│           └── screenshots/
│               ├── screen-01.webp … screen-05.webp
│               └── (Kids Safe: ../kids-safe/screenshots/screen-01.webp … screen-06.webp)
└── docs/
    └── Website_Handover_Smart_Mobile_Solution.md
```

This is a lightweight static website built with HTML, CSS and JavaScript. It has no frontend framework or Node package manager. Python standard-library scripts generate app listings and standard detail pages; GitHub Actions runs quality checks and a post-deploy smoke test. GitHub Pages continues to publish the static site from the `main` branch.

## Current implementation notes

- The Home page lists Pictarow, Kids Safe and App Locker using the shared `.app-card` styling. All app cards use the owner-committed official store badge artwork: Pictarow displays Google Play and App Store badges without links until public URLs are supplied; Kids Safe and App Locker display clickable Google Play badges only.
- The Apps directory lists Pictarow, Kids Safe and App Locker. All three have dedicated detail pages.
- Pictarow detail is at `/apps/pictarow/`. It uses the approved 1024px Scan to Grid master exported as `assets/images/pictarow-icon.webp`, describes the confirmed product workflow and current platform-specific Free/Premium model, and links to the existing Privacy Policy and Terms of Use. The official Google Play and App Store badge artwork is displayed without links until public listing URLs are supplied; no “Coming soon” text is shown.
- Pictarow detail includes a five-image promotional gallery using owner-committed WebP files `assets/images/pictarow/screenshots/screen-01.webp` through `screen-05.webp`. The images are 1320 × 2868 each, use lazy loading, and preserve their complete portrait artwork without cropping.
- App Locker's detail page contains a five-image promotional screenshot gallery. The gallery now uses optimized WebP files `screen-01.webp` through `screen-05.webp` under `assets/images/app-locker/screenshots/`, with lazy loading and responsive columns.
- App Locker's hero icon is displayed directly without an outer decorative card, frame, background panel, or glow layer.
- Kids Safe and App Locker use the official Google Play badge on Home, Apps Directory and their detail pages. The badges open their exact supplied Play Store URLs in a new tab. Both apps are Android-only; no App Store badge is shown.
- Each app has its own Privacy Policy URL. Do not copy one app's policy to another app without verifying that app's actual data practices and SDKs.

## Extending the website

- Keep `/apps/` as the central app directory.
- Give every app a stable lowercase slug, such as `kids-safe`.
- Use a consistent card structure: app name, icon, platform/category, short description, tags, and only the actions/links that exist for that app (Google Play, detail page, Privacy Policy).
- Add `/apps/<app-slug>/` when an app needs its own landing/detail page. Do not create a placeholder page merely because another app has one.
- Add an English Privacy Policy at `/privacy/<app-slug>/`; add `/privacy/<app-slug>/vi/` only when a Vietnamese version is supplied and approved.
- Keep `/privacy/` as the directory linking to each app's available policy language(s).
- `assets/data/apps.json` is the canonical structured registry for public app cards, store badges, Privacy Directory entries and standard template-based detail pages. Home, Apps and Privacy Directory content is generated by `python3 tools/build_site.py` into marked regions; do not edit generated regions manually.
- Build each app's Privacy Policy and Terms pages from the exact source text supplied by the owner (plain text or file). Preserve its headings, order, language and meaning; generate only layout, section anchors and a contents navigation. Do not invent clauses or legal statements.
- Keep translated legal pages aligned in meaning only when the owner supplies or requests the translation; do not translate automatically.
- New app onboarding uses the concise package in `app-packages/_template/`. Collect only copy and assets used by the public app pages; the manifest is the sole location for store URLs and screenshot captions/alt text. See `docs/APP_LAUNCH_PIPELINE.md`.

## Brand and image assets

- Company logo: `assets/images/company-logo.png`. This is the site owner's original PNG. Use it as-is; do not redraw, crop, recolor, recompress, or convert it. Adjust display size with CSS only.
- Kids Safe icon: `assets/images/kids-safe-icon.svg`. It is used unchanged on the Kids Safe detail page.
- Capobara: icon `assets/images/capobara-icon.webp` (512 px WebP from the 1024 px master `app-packages/capobara/assets/icon/app-icon.png`); eight 810 × 1440 WebP store images in `assets/images/capobara/screenshots/`, originals in `app-packages/capobara/assets/screenshots/`. Generated galleries with seven or more pictures show four per row, and two per row on phones.
- Pictarow icon: `assets/images/pictarow-icon.webp`, a WebP web derivative of the owner-approved 1024×1024 master; the Library master PNG remains the source.
- App Locker icon: `assets/images/app-locker-icon.webp`, used on Home, Apps, the App Locker detail page, and its Privacy Policy.
- App Locker screenshots: five optimized WebP files at `assets/images/app-locker/screenshots/screen-01.webp` through `screen-05.webp`; the App Locker detail gallery references these WebP paths. Kids Safe screenshots: six WebP files at `assets/images/kids-safe/screenshots/screen-01.webp` through `screen-06.webp`. The Kids Safe icon remains `assets/images/kids-safe-icon.svg`.
- Papercell: icon `assets/images/papercell-icon.webp` (512 px WebP from the designer's master `app-packages/papercell/assets/icon/app-icon.png`); four 1600 × 900 window captures in `assets/images/papercell/screenshots/screen-01.webp` … `screen-04.webp`, shown two per row on its detail page (`detail_page.gallery_layout: "wide"`).
- Search all HTML, CSS, favicon and JavaScript references before renaming or replacing any asset.

## Local preview

No special build step is required. From the repository root:

```bash
python3 -m http.server 8000
```

Then open http://localhost:8000/. When the repository is served beneath a parent directory as `/sms-tools/`, use http://localhost:8000/sms-tools/ instead.

## Repository working rules

The site owner has authorized direct work on `SmartMobileSolution/sms-tools`: edit files and commit/push to `main` when assigned a task.

- Do not merge pull requests or branches.
- Do not change repository settings, GitHub Pages configuration, workflows, branch protection, or other repository configuration unless the owner explicitly authorizes that specific change.
- Read the latest `main` files before editing; never assume previous notes are newer than the repository.
- Preserve unrelated content and assets.
- Use a descriptive commit message and verify the expected branch head before updating it.
- Verify the GitHub Pages workflow and live website before claiming a change is published.

## Change checklist

1. Read the current files on `main` before editing.
2. Identify every page and asset reference affected by the task.
3. Keep unrelated layout, copy and behavior unchanged.
4. Check relative paths at every directory depth, including images, CSS, JavaScript and favicons.
5. Check navigation, Privacy Policy links/language switches, external Google Play links and responsive behavior.
6. Review the diff and ensure no obsolete asset references remain.
7. Commit/push only within the owner's granted scope; never merge or alter repository configuration without explicit instruction.
8. Verify the GitHub Pages deployment and inspect the live page before reporting the change as live.

## Handover

Read **[Website Handover — Smart Mobile Solution (SMS)](docs/Website_Handover_Smart_Mobile_Solution.md)** before making substantial changes or handing the work to another agent. It records the app-specific details, confirmed Kids Safe privacy facts, current website state, asset rules, deployment checkpoint and a ready-to-use onboarding prompt.

This repository and these notes cover the **SMS website only**. They do not transfer or document the Android application source code for Kids Safe or App Locker.


## Store tile presentation

- Google Play and App Store tiles use a leading store icon followed by the store name on one line; no subtitle or arrow is shown.
- Pictarow store tiles remain non-clickable and retain a compact **Coming soon** status until official public listing URLs are supplied.
- Kids Safe and App Locker show only the Google Play tile, with their verified Play Store URLs; both are Android-only.


## Official store badge assets

- Google Play: `assets/images/googleplay-badge.webp` (owner-committed WebP).
- App Store: `assets/images/appstore-badge.svg` (owner-committed SVG).
- Microsoft Store: `assets/images/microsoftstore-badge.svg`, the official English "dark" badge (for light backgrounds) copied unchanged from Microsoft's badge repository `microsoft/app-store-badge` (`src/images/en-us dark.svg`, the same artwork the Microsoft Store badge generator serves). Microsoft asks that the badge is not altered (color, text or elements). Store links for Windows apps use `apps.microsoft.com`.
- The original badge files are used directly and are not redrawn or modified.
- Pictarow displays both badges without links while its public store URLs are not yet available. Kids Safe and App Locker display the Google Play badge only, linked to their verified Android listings.


## Pictarow Free and Premium access model

- **Android Free:** table recognition has no fixed run quota, but users must view ads to use recognition.
- **iOS Free:** includes 3 recognition runs total for the lifetime of the app; the allowance does not reset monthly.
- Library, editing, XLSX export and CSV export remain available after the iOS free recognition allowance is used.
- **Premium:** unlimited recognition, ad-free experience, and optional iCloud Sync on iOS, as described on the Pictarow detail page.


## Pictarow screenshot gallery rendering

- The five Pictarow promo screenshots remain the original 1320 × 2868 WebP files.
- The gallery has a dedicated three-column desktop, two-column tablet and one-column mobile layout so the tall promo artwork is shown at a useful size.
- The Pictarow-specific image rule uses the source aspect ratio (1320:2868) and `object-fit: contain`; it must not inherit App Locker's 928:1645 / `object-fit: cover` image rule.


## App Launch Pipeline (M1 + M2)

See [docs/APP_LAUNCH_PIPELINE.md](docs/APP_LAUNCH_PIPELINE.md) for the repeatable process.

- M1: run `python3 tools/new_app.py --slug my-new-app --name "My New App"` to create a draft package under `app-packages/<slug>/` with product, feature, monetization, privacy/data-flow, store, legal-source and asset sections.
- M2: complete the draft in `assets/data/apps.json`. The generator creates Home, Apps Directory and Privacy Directory cards, plus template-mode detail pages.
- Existing Pictarow, Kids Safe and App Locker detail pages remain custom and are not overwritten.
- Commands: `python3 tools/build_site.py --build`, `python3 tools/build_site.py --check`, `python3 -m unittest discover -s tests`.
- Store URLs stay null until real public listings exist. Legal content remains owner-approved and is not inferred from data-flow notes.


## App Launch Pipeline — M3 automated QA

- Pull requests and pushes to `main` run **Site quality checks**: JSON parsing, Python unit tests, manifest-driven generation, generated-output verification, HTML/local-link/CSS-asset audit and whitespace checks.
- The QA job fails when generator output is not committed. Run `python tools/build_site.py --build`, review and commit generated pages before merging.
- After GitHub Pages emits a successful deployment-status event, the **Post-deploy site smoke test** checks the live Home, Apps, three app detail pages, Privacy Directory and official Google Play/App Store badge assets over HTTPS. It can also be started manually with `workflow_dispatch`.
- Local static validation is network-independent. Only the post-deploy smoke test requests the public website.
- Repository branch protection / required-check settings have not been changed. To make QA a mandatory merge gate, require the `Site quality checks / validate` check in GitHub branch protection. The built-in Pages deployment remains GitHub-managed.
