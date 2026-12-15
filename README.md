# ZombieLaws.org (local, not published)

Static site: "ZombieLaws.org: The National Legal Transparency Project". Arizona is the pilot investigation. Last updated December 15, 2026. Not legal advice.

- Single data source: `../cases.csv` (24 verified Arizona records, with a `record_id` column such as ZL-AZ-001).
- Build: `python3 build.py` generates every page plus `data/cases.json` and `data/cases.csv`. No network or dependencies.
- Pages: home, states, states/arizona, graveyard, methodology, sources, corrections, about. All links are relative and end in index.html, so they work under a GitHub Pages subpath, at a custom-domain root, and from file://.
- Self-hosted fonts (Barlow Condensed, Inter) in `fonts/`. No external scripts or trackers.
- Published with the owner's OK on December 15, 2026 to GitHub Pages (repo AwesomeGoy/zombielaws.org), custom domain zombielaws.org.
