# ZombieLaws.org

Static site: "ZombieLaws.org: The National Legal Transparency Project". Arizona (pilot), Nevada, Florida, California, Washington, Idaho, Montana, Wyoming, Alaska, Hawaii and Texas are the initial state investigations. Last updated December 15, 2026. Not legal advice.

- Data sources: `../cases.csv` (24 Arizona records, ZL-AZ-###) and `../nevada-cases.csv` (19 Nevada records, ZL-NV-###), `../florida-cases.csv` (15 Florida records, ZL-FL-###), `../california-cases.csv` (28 California records, ZL-CA-###) `../washington-cases.csv` (28 Washington records, ZL-WA-###) `../idaho-cases.csv` (9 Idaho records, ZL-ID-###) `../montana-cases.csv` (15 Montana records, ZL-MT-###) `../wyoming-cases.csv` (6 Wyoming records, ZL-WY-###) `../alaska-cases.csv` (9 Alaska records, ZL-AK-###) `../hawaii-cases.csv` (4 Hawaii records, ZL-HI-###) and `../texas-cases.csv` (12 Texas records, ZL-TX-###). Shared columns include judicial_outcome, statutory_status, enforcement_status and last_verified; Graveyard classes are derived in build.py.
- Build: `python3 build.py` generates every page plus `data/cases.json` and `data/cases.csv`. No network or dependencies.
- Pages: home, states, states/arizona, states/nevada, states/florida, states/california, states/washington, states/idaho, states/montana, states/wyoming, states/alaska, states/hawaii, states/texas, graveyard, methodology, sources, corrections, about. All links are relative and end in index.html, so they work under a GitHub Pages subpath, at a custom-domain root, and from file://.
- Self-hosted fonts (Barlow Condensed, Inter) in `fonts/`. No external scripts or trackers.
- Published with the owner's OK on December 15, 2026 to GitHub Pages (repo AwesomeGoy/zombielaws.org), custom domain zombielaws.org.
