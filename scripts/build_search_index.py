#!/usr/bin/env python3
"""Build the client-side search index for ZombieLaws.org search.html.

Reads only public files already in this repository:
  - data/cases.json plus each permanent record page (records/<id>/index.html),
    for the 450 court-ruling records;
  - the 50 state pages and the state directory (states/);
  - the other public pages (home, graveyard, methodology, sources, corrections,
    about), split into sections at their <h2> headings.

Writes search/index.json. Links are relative to search.html (site root), so they
work on the custom domain, under a subpath and from file://.

Excluded: search.html, google*.html verification files, 404.html.

Usage:
  python3 scripts/build_search_index.py          # write search/index.json
  python3 scripts/build_search_index.py --check  # exit 1 if search/index.json is out of date
"""
import html
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "search" / "index.json"

CATS = {
    "laws": "State Laws / Statutes",
    "states": "State Pages",
    "guides": "Guides / Reference",
}
GUIDE_PAGES = [
    ("index.html", "Home"),
    ("graveyard/index.html", "Graveyard"),
    ("methodology/index.html", "Methodology"),
    ("sources/index.html", "Sources"),
    ("corrections/index.html", "Corrections"),
    ("about/index.html", "About"),
]
DASH = "\u2014"


def clean(s):
    if s is None:
        return ""
    s = re.sub(r"<[^>]+>", " ", str(s))
    s = html.unescape(s)
    return " ".join(s.split())


def clip(s, n=240):
    s = clean(s)
    if len(s) <= n:
        return s
    cut = s[:n].rsplit(" ", 1)[0]
    return cut.rstrip(",;:.") + "\u2026"


def val(s):
    s = clean(s).replace(" not recorded", "")
    return "" if s in ("", DASH, "-") else s


class MainText(HTMLParser):
    """Collect the visible text of <main>, split into sections at <h2>."""

    SKIP = {"script", "style", "noscript", "template"}
    BLOCK = {"p", "li", "h1", "h2", "h3", "h4", "dt", "dd", "tr", "div", "section", "summary", "caption", "th", "td", "option", "label", "button"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_main = 0
        self.skip = 0
        self.sr_depth = 0
        self.sr_stack = []
        self.h1 = ""
        self.in_h1 = False
        self.lede = ""
        self.in_lede = False
        self.sections = []  # list of dict(title, anchor, text=[])
        self.cur = {"title": "", "anchor": "", "text": []}
        self.sections.append(self.cur)
        self.in_h2 = False
        self.h2_buf = ""
        self.pending_section_id = ""
        self.last_section_id = ""

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "main":
            self.in_main += 1
            return
        if not self.in_main:
            return
        if tag in self.SKIP:
            self.skip += 1
            return
        if tag not in ("br", "img", "input", "hr", "meta", "link"):
            is_sr = "sr" in (a.get("class") or "").split()
            self.sr_stack.append(is_sr)
            if is_sr:
                self.sr_depth += 1
        if tag == "section":
            self.last_section_id = a.get("id", "") or ""
        if tag == "h1":
            self.in_h1 = True
        if tag == "p" and "lede" in (a.get("class") or "") and not self.lede:
            self.in_lede = True
        if tag == "h2":
            self.cur = {"title": "", "anchor": a.get("id") or self.last_section_id, "text": []}
            self.sections.append(self.cur)
            self.in_h2 = True
            self.h2_buf = ""
        self.cur["text"].append(" ")

    def handle_endtag(self, tag):
        if tag == "main" and self.in_main:
            self.in_main -= 1
            return
        if not self.in_main:
            return
        if tag in self.SKIP and self.skip:
            self.skip -= 1
            return
        if tag == "h1":
            self.in_h1 = False
        if tag == "p" and self.in_lede:
            self.in_lede = False
        if tag == "h2" and self.in_h2:
            self.in_h2 = False
            self.cur["title"] = " ".join(self.h2_buf.split())
        self.cur["text"].append(" ")
        if self.sr_stack and self.sr_stack.pop():
            self.sr_depth -= 1

    def handle_data(self, data):
        if not self.in_main or self.skip or self.sr_depth:
            return
        if self.in_h1:
            self.h1 += " " + data
        if self.in_lede:
            self.lede += " " + data
        if self.in_h2:
            self.h2_buf += data
            return
        self.cur["text"].append(data)
        if self.in_h1 or self.in_lede:
            pass


def parse_main(path):
    p = MainText()
    p.feed(path.read_text(encoding="utf-8"))
    secs = []
    for s in p.sections:
        t = " ".join("".join(s["text"]).split())
        secs.append({"title": s["title"], "anchor": s["anchor"], "text": t})
    return {"h1": " ".join(p.h1.split()), "lede": " ".join(p.lede.split()), "sections": secs}


def ids_in(path):
    return set(re.findall(r'\bid="([^"]+)"', path.read_text(encoding="utf-8")))


def page_url(rel, anchor=""):
    url = rel[: -len("index.html")] if rel.endswith("index.html") else rel
    if url == "":
        url = "./"
    return url + ("#" + anchor if anchor else "")


def graveyard_classes():
    out = {}
    for f in sorted((ROOT / "records").glob("*/index.html")):
        s = f.read_text(encoding="utf-8")
        m = re.search(r'<dt>Graveyard class</dt><dd>(.*?)</dd>', s, re.S)
        out[f.parent.name] = clean(m.group(1)) if m else ""
    return out


def law_records():
    data = json.loads((ROOT / "data" / "cases.json").read_text(encoding="utf-8"))
    gclass = graveyard_classes()
    recs = []
    for r in data:
        rid = r["record_id"]
        slug = rid.lower()
        page = ROOT / "records" / slug / "index.html"
        if not page.exists():
            raise SystemExit("missing record page: %s" % page)
        g = gclass.get(slug, "")
        where = " \u00b7 ".join(x for x in [r["state"], rid, r.get("legal_topic", "")] if x)
        facts = []
        if g:
            facts.append(g)
        if r.get("outcome_category"):
            facts.append(r["outcome_category"])
        if r.get("court"):
            facts.append(r["court"])
        if r.get("decision_year"):
            facts.append("Decided " + r["decision_year"])
        case = r.get("case_name", "")
        kw = [rid, r["state"], r["law"], r.get("law_year", ""), r.get("summary", ""), r.get("court", ""), case,
              r.get("decision_date", ""), r.get("outcome_category", ""), r.get("judicial_outcome", ""),
              r.get("statutory_status", ""), r.get("enforcement_status", ""), r.get("legal_topic", ""),
              r.get("scope_of_ruling", ""), val(r.get("exact_invalidated_wording", "")), r.get("notes", ""), g]
        recs.append({
            "d": "laws", "dl": CATS["laws"],
            "t": clean(r["law"]),
            "w": where,
            "m": " \u00b7 ".join(facts),
            "cs": clean(case),
            "sn": clip(r.get("summary", "")),
            "u": "records/%s/" % slug,
            "ul": "Open record " + rid,
            "g": g,
            "st": r["state"],
            "k": clean(" ".join(str(x) for x in kw if x)).lower(),
        })
    return recs


def state_records():
    recs = []
    sdir = ROOT / "states"
    # State directory page
    idx = sdir / "index.html"
    pm = parse_main(idx)
    body = " ".join(s["text"] for s in pm["sections"])
    recs.append({
        "d": "states", "dl": CATS["states"],
        "t": "States: all 50 states",
        "w": "State directory",
        "sn": clip(pm["lede"] or body),
        "u": "states/",
        "ul": "Open the state directory",
        "k": clean("states directory all 50 states " + pm["h1"] + " " + pm["lede"] + " " + body).lower(),
    })
    for d in sorted(p for p in sdir.iterdir() if p.is_dir()):
        f = d / "index.html"
        if not f.exists():
            continue
        pm = parse_main(f)
        title = pm["h1"]
        state = title.split(" Laws:")[0].strip() if " Laws:" in title else d.name.replace("-", " ").title()
        ids = ids_in(f)
        body = " ".join((s["title"] + " " + s["text"]) for s in pm["sections"] if s["anchor"] != "h-cases")
        n = re.search(r"sourced list of (\d+)", pm["lede"])
        recs.append({
            "d": "states", "dl": CATS["states"],
            "t": title,
            "w": state + " \u00b7 State page" + (" \u00b7 %s records" % n.group(1) if n else ""),
            "sn": clip(pm["lede"] or body),
            "u": "states/%s/" % d.name,
            "ul": "Open the %s page" % state,
            "st": state,
            "k": clean(state + " state page " + title + " " + pm["lede"] + " " + body).lower(),
        })
        # Sections of the state page that have stable anchors.
        for s in pm["sections"]:
            if s["anchor"] and s["anchor"] in ids and s["title"] and s["anchor"] != "h-cases":
                recs.append({
                    "d": "states", "dl": CATS["states"] + " \u00b7 Section",
                    "t": s["title"] if s["title"].lower().startswith(state.lower()) else state + ": " + s["title"],
                    "w": state + " \u00b7 State page section",
                    "sn": clip(s["text"]),
                    "u": "states/%s/#%s" % (d.name, s["anchor"]),
                    "ul": "Open this section on the %s page" % state,
                    "st": state,
                    "k": clean(state + " " + s["title"] + " " + s["text"]).lower(),
                })
    return recs


def guide_records():
    recs = []
    for rel, name in GUIDE_PAGES:
        f = ROOT / rel
        pm = parse_main(f)
        ids = ids_in(f)
        body = " ".join((s["title"] + " " + s["text"]) for s in pm["sections"]
                        if not (rel == "graveyard/index.html" and s["anchor"] == "h-dir"))
        recs.append({
            "d": "guides", "dl": CATS["guides"],
            "t": name if rel != "index.html" else "Home: " + pm["h1"],
            "w": "Page",
            "sn": clip(pm["lede"] or body),
            "u": page_url(rel),
            "ul": "Open " + name,
            "k": clean(name + " " + pm["h1"] + " " + pm["lede"] + " " + body).lower(),
        })
        for s in pm["sections"]:
            if not s["title"]:
                continue
            if rel == "graveyard/index.html" and s["anchor"] == "h-dir":
                s = dict(s, text="A directory of all %d records. Search by law, case, court or wording, or filter by state, Graveyard class, court outcome, legal topic and scope of the ruling." % len(json.loads((ROOT / "data" / "cases.json").read_text(encoding="utf-8"))))
            anchor = s["anchor"] if s["anchor"] in ids else ""
            recs.append({
                "d": "guides", "dl": CATS["guides"] + " \u00b7 Section",
                "t": s["title"],
                "w": name + " \u00b7 Section",
                "sn": clip(s["text"]),
                "u": page_url(rel, anchor),
                "ul": "Open this section on " + name,
                "k": clean(name + " " + s["title"] + " " + s["text"]).lower(),
            })
    return recs


def build():
    laws = law_records()
    states = state_records()
    guides = guide_records()
    records = laws + states + guides
    counts = {"laws": len(laws), "states": len(states), "guides": len(guides), "all": len(records)}
    counts["state_pages"] = sum(1 for r in states if "Section" not in r["dl"])
    counts["state_sections"] = len(states) - counts["state_pages"]
    counts["guide_pages"] = sum(1 for r in guides if "Section" not in r["dl"])
    counts["guide_sections"] = len(guides) - counts["guide_pages"]
    return {
        "generated_from": ["data/cases.json", "records/*/index.html", "states/*/index.html", "index.html",
                           "graveyard/index.html", "methodology/index.html", "sources/index.html",
                           "corrections/index.html", "about/index.html"],
        "categories": CATS,
        "counts": counts,
        "records": records,
    }


def main():
    text = json.dumps(build(), ensure_ascii=False, separators=(",", ":")) + "\n"
    if "--check" in sys.argv[1:]:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            print("search/index.json is out of date; run python3 scripts/build_search_index.py")
            return 1
        print("search/index.json is up to date")
        return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    c = json.loads(text)["counts"]
    print("wrote %s (%d bytes): %s" % (OUT.relative_to(ROOT), len(text.encode("utf-8")), json.dumps(c)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
