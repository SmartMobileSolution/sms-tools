# In Thử: Mockup bao bì 3D — Website Content Package

**Slug:** 3d-packaging-mockup  
**Package status:** DRAFT

This package contains only the source information used to prepare the app's public website content.

## Files

| File/folder | Website purpose |
|---|---|
| APP_BRIEF.md | App card and detail-page hero |
| PRODUCT_FEATURES.md | Feature cards, user workflow and any plan cards shown on the page |
| PRIVACY_DATA_FLOW.md | Verified facts used to prepare the app's Privacy Policy |
| assets/icon/ | Original app icon |
| assets/screenshots/ | Actual product screenshots |

Store platforms and exact listing URLs are entered once in `assets/data/apps.json`. Privacy Policy and Terms content are maintained in their actual website pages; do not create separate blank source-checklist documents.

## Asset filenames

- App icon: `assets/icon/app-icon.png` (or update the icon path in `assets/data/apps.json` when using another filename or format).
- Screenshots: `assets/screenshots/screen-01.png`, `screen-02.png`, etc. Use sequence numbers in display order.
- Place only genuine app captures or approved product artwork in the screenshot folder. Do not use storyboard wireframes or concept mockups as real app screenshots.
- Screenshot paths, captions and alt text are entered once in the manifest, not duplicated in Markdown.
- Preserve original assets. Any optimized web derivatives must be additional files and visually checked.
- Store badges are shared site assets and must not be copied into each app package.
