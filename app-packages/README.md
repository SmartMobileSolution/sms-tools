# SMS App Launch Packages

This folder contains the standard source package for each new app submitted to the SMS website workflow.

- Start from the **_template/** folder; do not rename or edit it.
- Create a package with: **python3 tools/new_app.py --slug your-app-slug --name "Your App Name"**.
- Fill the Markdown brief files and place the original icon/screenshots in the package assets folder.
- The website generator reads structured website fields from **assets/data/apps.json**. Markdown files are review/source material; they are not parsed by the website generator.
- A newly scaffolded app starts as **draft** and does not appear publicly until its manifest entry is reviewed and switched to **public**.
- Preserve original supplied artwork. Do not overwrite, recompress, recolor or crop source assets.

See **docs/APP_LAUNCH_PIPELINE.md** for the complete workflow.
