#!/usr/bin/env python3
"""Build the ZombieLaws static site from ../cases.csv (single source of truth).
Run: python3 build.py   (no network, no dependencies)"""
import csv, json, os, html, shutil
from collections import Counter
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "cases.csv")
UPDATED = "December 15, 2026"
SITE = "https://zombielaws.org/"
OG_ALT = "ZombieLaws.org. Dead laws. Live consequences. Arizona pilot: 24 court rulings, checked against primary sources"
with open(SRC, newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
N = len(rows)
e = lambda s: html.escape(s or "", quote=True)

# ---- data outputs
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
open(os.path.join(HERE, "data", "cases.json"), "w", encoding="utf-8").write(json.dumps(rows, ensure_ascii=False, indent=1) + "\n")
shutil.copyfile(SRC, os.path.join(HERE, "data", "cases.csv"))
old = os.path.join(HERE, "data", "cases.js")
if os.path.exists(old): os.remove(old)

# ---- figures that the verified data supports
cat = Counter(r["outcome_category"] for r in rows)
printed = Counter("yes" if r["still_printed_in_ars"].startswith("Yes") else "no" if r["still_printed_in_ars"].startswith("No") else "unconfirmed" for r in rows)
INVALID = ("Struck down", "Partly struck down", "Blocked")
grave = [r for r in rows if r["outcome_category"] in INVALID and r["still_printed_in_ars"].startswith("Yes")]
invalid_not_grave = [r for r in rows if r["outcome_category"] in INVALID and not r["still_printed_in_ars"].startswith("Yes")]
n_official = sum(1 for r in rows if r["ars_link"])
CLS = {"Struck down": "struck", "Partly struck down": "partly", "Blocked": "blocked", "Later reversed": "reversed"}

NOTE = ('<p class="note"><strong>Not legal advice.</strong> This site is general information compiled from court opinions and official sources. '
        'Laws and rulings change; check the official text and a qualified attorney before relying on anything here.</p>')

OFFICIAL = [
 ("Arizona Revised Statutes", "Arizona Legislature", "https://www.azleg.gov/arstitle/"),
 ("Arizona Administrative Code", "Arizona Secretary of State", "https://azsos.gov/rules/arizona-administrative-code"),
 ("Arizona Constitution", "Arizona Legislature", "https://www.azleg.gov/constitution/"),
 ("Mesa City Code", "Municode, linked from mesaaz.gov", "https://library.municode.com/az/mesa/codes/code_of_ordinances"),
 ("Maricopa County Ordinances", "Maricopa County", "https://www.maricopa.gov/733/Ordinances"),
]
def official_list():
    return '<ul class="sources">' + "".join('<li><a href="%s">%s<small>%s</small></a></li>' % (e(u), e(t), e(s)) for t, s, u in OFFICIAL) + "</ul>"

NAV = [
 ("Investigate", [("home", "index.html", "Home"), ("states", "states/index.html", "States"), ("arizona", "states/arizona/index.html", "Arizona")] +
                 ([("graveyard", "graveyard/index.html", "Graveyard")] if grave else [])),
 ("Research", [("methodology", "methodology/index.html", "Methodology"), ("sources", "sources/index.html", "Sources"), ("corrections", "corrections/index.html", "Corrections")]),
 ("Project", [("about", "about/index.html", "About")]),
]

def page(path, key, title, desc, body, js=False):
    depth = path.count("/")
    page_url = SITE + (path[: -len("index.html")] if path.endswith("index.html") else path)
    root = "../" * depth
    groups = ""
    for gname, items in NAV:
        lis = "".join('<li><a href="%s%s"%s>%s</a></li>' % (root, href, ' aria-current="page"' if k == key else "", label) for k, href, label in items)
        groups += '<div class="grp"><span class="gl">%s</span><ul>%s</ul></div>' % (gname, lis)
    doc = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="dark">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{page_url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="ZombieLaws.org">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{page_url}">
<meta property="og:image" content="https://zombielaws.org/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{OG_ALT}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="https://zombielaws.org/og-image.png">
<meta name="twitter:image:alt" content="{OG_ALT}">
<link rel="stylesheet" href="{root}assets/zombielaws.css">
</head>
<body>
<a class="skip" href="#main">Skip to the content</a>
<header class="top">
<div class="wrap">
<a class="brand" href="{root}index.html">Zombie<span>Laws</span>.org</a>
<nav class="main" aria-label="Main">{groups}</nav>
</div>
</header>
<main id="main">
{body}
</main>
<footer>
<div class="wrap">
<p class="foot-tag">ZombieLaws.org</p>
<p class="slogan2" style="font-size:1.1rem">50 states. One public record at a time.</p>
<p class="meta">Last updated {UPDATED}. Not legal advice. No tracking or analytics on this site.</p>
</div>
</footer>
{('<script src="' + root + 'assets/zl.js"></script>') if js else ''}
</body>
</html>
'''
    full = os.path.join(HERE, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(doc)

def card(r):
    cls = CLS.get(r["outcome_category"], "other")
    dl = []
    def row(k, v, raw=False):
        if v: dl.append("<dt>%s</dt><dd>%s</dd>" % (k, v if raw else e(v)))
    link = lambda u: '<a href="%s">%s</a>' % (e(u), e(u))
    row("Record ID", r["record_id"]); row("Enacted", r["law_year"]); row("Case", r["case_name"]); row("Court", r["court"])
    row("Decided", r["decision_date"]); row("Outcome", r["outcome"]); row("Still printed", r["still_printed_in_ars"])
    if r["ars_link"]: row("Official text", link(r["ars_link"]), True)
    row("Source", link(r["source_url"]), True); row("Notes", r["notes"])
    text = " ".join(r.values()).lower()
    return ('<li class="card" id="%s" data-court="%s" data-outcome="%s" data-year="%s" data-text="%s">'
            '<span class="stamp %s">%s</span><h3>%s</h3><p>%s</p><dl>%s</dl></li>') % (
        e(r["record_id"].lower()), e(r["court"]), e(r["outcome_category"]), e(r["decision_year"]), e(text),
        cls, e(r["outcome_category"]), e(r["law"]), e(r["summary"]), "".join(dl))

def cards(rs): return '<ul id="list" class="cards">' + "".join(card(r) for r in rs) + "</ul>"

AZ = "states/arizona/index.html"

# ================= HOME
phases = '''<ul class="phases">
<li><b>Phase 1: Arizona</b><span class="tag live">In progress</span><br>Set up the site, the research method, the outcome categories and the data structure.</li>
<li><b>Phase 2: Southwest</b><span class="tag">Planned</span><br>New Mexico, Nevada, Utah, Colorado and California, to test the method against different state legal systems.</li>
<li><b>Phase 3: National</b><span class="tag">Planned</span><br>The remaining states, using the same research framework.</li>
<li><b>Phase 4: Continuous monitoring</b><span class="tag">Planned</span><br>Tracking amendments, repeals, court decisions and appeals that affect existing records.</li>
</ul>
<p class="meta">This rollout is a proposal, not a commitment. Source quality and research access may change the order.</p>
<h3>Coming</h3>
<ul>
<li><strong>Database</strong>: a searchable, nationwide record set. Not built yet; it opens when there is data beyond Arizona.</li>
<li><strong>Watch</strong>: pending appeals and legal changes. Not built yet.</li>
</ul>'''
home = f'''<div class="hero">
<div class="wrap">
<p class="brandline">ZombieLaws.org</p>
<p class="kicker">The National Legal Transparency Project</p>
<h1 class="big">Dead laws. Live consequences.</h1>
<p class="lede">Investigating the difference between written law and enforceable law across all 50 states.</p>
<div class="actions">
<a class="btn primary" href="{AZ}">Explore Arizona</a>
<a class="btn ghost" href="methodology/index.html">How we verify</a>
</div>
<ul class="counters" aria-label="Project coverage">
<li><span class="n">50</span><span class="l">Target states</span></li>
<li><span class="n">01</span><span class="l">Initial state</span></li>
<li><span class="n">49</span><span class="l">Future states</span></li>
</ul>
</div>
</div>
<section aria-labelledby="h-pilot">
<div class="wrap">
<div class="pilot">
<p class="kicker">Pilot investigation</p>
<h2 id="h-pilot">Arizona</h2>
<p>Our first investigation into the relationship between statutory text, judicial rulings and enforceability. {N} records so far, each tied to a court opinion or order that was opened and checked.</p>
<p class="actions"><a class="btn primary" href="{AZ}">Explore Arizona</a></p>
</div>
<p class="slogan2" style="margin-top:22px">50 states. One public record at a time.</p>
</div>
</section>
<section aria-labelledby="h-what">
<div class="wrap cols">
<div>
<h2 id="h-what">Written law is not always enforceable law</h2>
<p>A law can stay printed in the statutes after a court has struck it down or blocked it. This project records which laws courts have ruled on, what the court decided, and whether the text is still printed, using primary sources. The mission: making the difference between written law and enforceable law visible to every American.</p>
</div>
<div>
<h2>Not a "weird laws" site</h2>
<p>ZombieLaws.org does not collect odd, funny or frequently repeated legal myths. Every record is tied to a court decision or an official source, uncertainty is marked as such, and any correction is published. The site takes no side on whether a law or a ruling was good or bad.</p>
</div>
</div>
</section>
<section aria-labelledby="h-plan">
<div class="wrap">
<h2 id="h-plan">Planned expansion</h2>
{phases}
</div>
</section>
<section>
<div class="wrap">{NOTE}</div>
</section>'''
page("index.html", "home", "ZombieLaws.org | The National Legal Transparency Project", "Dead laws. Live consequences. Investigating the difference between written law and enforceable law across all 50 states. Pilot investigation: Arizona.", home)

# ================= STATES
STATES = "Alabama Alaska Arizona Arkansas California Colorado Connecticut Delaware Florida Georgia Hawaii Idaho Illinois Indiana Iowa Kansas Kentucky Louisiana Maine Maryland Massachusetts Michigan Minnesota Mississippi Missouri Montana Nebraska Nevada New-Hampshire New-Jersey New-Mexico New-York North-Carolina North-Dakota Ohio Oklahoma Oregon Pennsylvania Rhode-Island South-Carolina South-Dakota Tennessee Texas Utah Vermont Virginia Washington West-Virginia Wisconsin Wyoming".split()
assert len(STATES) == 50
SW = {"New-Mexico", "Nevada", "Utah", "Colorado", "California"}
lis = ""
for s in STATES:
    nm = s.replace("-", " ")
    if s == "Arizona":
        lis += '<li class="live"><span class="nm"><a href="arizona/index.html">Arizona</a></span><span class="s">Live. Pilot investigation. %d records.</span></li>' % N
    else:
        lis += '<li><span class="nm">%s</span><span class="s">Not yet started%s</span></li>' % (nm, ". Proposed phase 2" if s in SW else "")
body = f'''<div class="hero"><div class="wrap">
<p class="kicker">State directory</p>
<h1>States</h1>
<p class="lede">One investigation per state, built the same way. Arizona is the pilot. The other 49 states have not been started.</p>
</div></div>
<section><div class="wrap">
<ul class="states" aria-label="All 50 states">{lis}</ul>
<p class="meta" style="margin-top:16px">Statutes are organized differently in every state, so raw totals will not be compared across states until differences in organization and research coverage can be accounted for. Proposed phase 2 states are a suggestion only.</p>
</div></section>
<section><div class="wrap">{NOTE}</div></section>'''
page("states/index.html", "states", "States | ZombieLaws.org", "Directory of the 50 states. Arizona is the live pilot investigation; the other states have not been started.", body)

# ================= ARIZONA
def stat(n, label, detail):
    nn = '<span class="n">%s</span>' % n if n != "\u2014" else '<span class="n none" aria-hidden="true">\u2014</span><span class="sr">No verified figure yet.</span>'
    return '<li class="stat">%s<span class="l">%s</span><span class="d">%s</span></li>' % (nn, label, detail)
dash = "".join([
 stat("\u2014", "Statutory sections reviewed", "Not measured. No section-by-section review of the statutes has been done."),
 stat(str(cat["Struck down"]), "Documented invalidated provisions", "Records in this list classed Struck down."),
 stat("\u2014", "Active enforcement restrictions", "%d records are classed Blocked as of their decision date. Whether each block still applies is not confirmed." % cat["Blocked"]),
 stat(str(cat["Partly struck down"]), "Partially invalidated provisions", "Records in this list classed Partly struck down."),
 stat("\u2014", "Pending legal challenges", "Appeal status is not yet tracked for every record."),
 stat("\u2014", "Subsequent repeals or amendments", "Not yet tracked."),
])
legend = "".join('<li><span class="lg %s">%s</span><span class="n">%d</span></li>' % (CLS.get(k, "other"), e(k), v) for k, v in cat.most_common())
az = f'''<div class="hero"><div class="wrap">
<p class="kicker">Pilot investigation</p>
<h1>Arizona Laws: What's on the Books and What Courts Struck Down</h1>
<p class="lede">A sourced list of {N} Arizona statutes and ballot-measure laws that courts struck down, blocked or held unconstitutional, in whole or in part, with links to the court opinions and the official text.</p>
<p class="meta">Last updated: {UPDATED}</p>
{NOTE}
</div></div>
<section aria-labelledby="h-dash"><div class="wrap">
<p class="kicker">State dashboard</p>
<h2 id="h-dash">Arizona research dashboard</h2>
<ul class="dash">{dash}</ul>
<p><strong>Figures populated only after verification.</strong> A dash means there is no verified figure yet. The counts above are records in this list, not statutory sections: one record can cover several sections.</p>
<div class="box" style="max-width:720px"><h3>Other counts from the verified data</h3>
<ul class="legend" aria-label="Records by outcome">{legend}</ul>
<p class="meta" style="margin:8px 0 0">Still printed in the A.R.S. at the {UPDATED} check: {printed["yes"]} yes, {printed["no"]} no, {printed["unconfirmed"]} unconfirmed.</p></div>
</div></section>
<section id="sources" aria-labelledby="h-sources"><div class="wrap">
<p class="kicker">Start with the official text</p>
<h2 id="h-sources">Official sources</h2>
{official_list()}
</div></section>
<section id="explain" aria-labelledby="h-explain"><div class="wrap">
<p class="kicker">Explainer</p>
<h2 id="h-explain">How this works</h2>
<p>There is no official count of Arizona laws. The Arizona Revised Statutes are organized into titles, chapters and sections that are added, amended, renumbered and repealed every session, and much law also sits in the state constitution, agency rules, and city and county codes.</p>
<p>When a court strikes down or blocks a law, the text usually stays printed in the statutes until the Legislature or voters repeal or change it. A struck-down law can't be enforced against the people the ruling covers, even though it may still appear in the official text. Some rulings block only part of a law, or only as applied to certain people, and some are later reversed on appeal.</p>
<p>Each entry links to a court opinion or order that was opened and checked. Details that could not be confirmed are marked "Unconfirmed" or left blank. See the <a href="../../methodology/index.html">methodology</a>.</p>
</div></section>
<section id="cases" aria-labelledby="h-cases"><div class="wrap">
<p class="kicker">Case files</p>
<h2 id="h-cases">Laws courts struck down, blocked or held unconstitutional</h2>
<p>Each entry links to its court opinion or order. Download the data: <a href="../../data/cases.csv">CSV</a> or <a href="../../data/cases.json">JSON</a>.</p>
<div id="filters" class="filters" role="search" hidden>
<div><label for="q">Search</label><input id="q" type="search" placeholder="Law, case, topic, A.R.S. section"></div>
<div><label for="court">Court</label><select id="court"><option value="">All courts</option></select></div>
<div><label for="outcome">Outcome</label><select id="outcome"><option value="">All outcomes</option></select></div>
<div><label for="year">Decision year</label><select id="year"><option value="">All years</option></select></div>
<div><button id="reset" type="button">Clear</button></div>
</div>
<p id="count" aria-live="polite"></p>
{cards(rows)}
</div></section>'''
page(AZ, "arizona", "Arizona | ZombieLaws.org: Arizona Laws: What's on the Books and What Courts Struck Down", "Pilot investigation: Arizona statutes and ballot measures that courts struck down, blocked or held unconstitutional, with court opinions and official sources.", az, js=True)

# ================= GRAVEYARD (only because the data records printed status)
if grave:
    gbody = f'''<div class="hero"><div class="wrap">
<p class="kicker">Arizona</p>
<h1>Graveyard</h1>
<p class="lede">{len(grave)} Arizona records where a court struck down, partly struck down or blocked a law, and the section was found printed on azleg.gov at the {UPDATED} check.</p>
<p class="meta">Printed does not mean enforceable. A ruling may cover only part of a section, or only certain people, and the law may have changed since the decision. Read each record's outcome and notes.</p>
</div></div>
<section><div class="wrap">
<p>Not listed here: records classed Later reversed or Held inapplicable (the law was not held invalid), and {len(invalid_not_grave)} struck-down, partly struck-down or blocked records whose printed status is No or Unconfirmed. All {N} records are on the <a href="../states/arizona/index.html#cases">Arizona page</a>.</p>
<ul class="cards" id="list">{"".join(card(r) for r in grave)}</ul>
</div></section>
<section><div class="wrap">{NOTE}</div></section>'''
    page("graveyard/index.html", "graveyard", "Graveyard | ZombieLaws.org", "Arizona laws that courts struck down, partly struck down or blocked and that are still printed in the statutes.", gbody)

# ================= METHODOLOGY
n_off = n_official
fields = [
 ("Unique ID", "A permanent identifier for each record.", "Present for all %d records (for example ZL-AZ-001)." % N),
 ("Jurisdiction", "The state or other body whose law is recorded.", "Arizona for all %d records. The ID prefix shows the state." % N),
 ("Statute text or citation", "What the law is, by citation or text.", "A citation or description is given for every record. The statute text itself is not reproduced; the official text is linked where found."),
 ("Official source", "A link to the official printed text.", "%d of %d records link to the official text. The others are blank." % (n_off, N)),
 ("Court decisions", "The court, case name, decision date and a link to the opinion or order.", "Present for all %d records." % N),
 ("Scope of enforceability", "What the ruling covers: the whole law, part of it, certain people, or a temporary block.", "Partly recorded, in the outcome and category fields."),
 ("Appeal status", "Whether the ruling was appealed, reversed or is still pending.", "Partly recorded. Later history is marked unconfirmed where it was not checked."),
 ("Legislative history", "Amendments, repeals and renumbering of the law.", "Not yet recorded."),
 ("Last verification date", "The date the sources for the record were last opened and checked.", "%s for all %d records." % (UPDATED, N)),
]
fl = "".join('<li><h3>%s</h3>%s<span class="st">Arizona data: %s</span></li>' % (e(a), e(b), e(c)) for a, b, c in fields)
meth = f'''<div class="hero"><div class="wrap">
<p class="kicker">Research standard</p>
<h1>Methodology</h1>
<p class="lede">How records are chosen, what each record contains, and what the categories mean.</p>
</div></div>
<section><div class="wrap">
<h2>What this site measures</h2>
<p>The difference between written law and enforceable law: laws that are printed in the statutes, and what courts have decided about whether they can be enforced. It is not a collection of odd or funny laws, and it takes no side on whether a law or ruling was good or bad. Every topic is treated the same way, with neutral wording.</p>
<h2 style="margin-top:28px">How records are chosen and checked</h2>
<ul>
<li>A record is a state statute or ballot-measure law that a court struck down, blocked or held unconstitutional, in whole or in part.</li>
<li>Each record is tied to a court opinion or order that was opened and read. Court opinions are preferred; official government pages are used for the printed text.</li>
<li>If a detail could not be confirmed from a source that was opened, it is left blank or marked "Unconfirmed". A record that could not be verified from an opened source is not published.</li>
<li>Plain-English summaries were drafted with AI assistance, then checked against the court opinions and corrected. No fact is taken from an AI tool without a source.</li>
<li>There is no official count of Arizona laws, so this list is not a complete count of invalidated laws. It is the set of records that have been verified so far.</li>
</ul>
</div></section>
<section><div class="wrap">
<h2>Record standard</h2>
<p>Every record is meant to carry the nine fields below. The data is built once and filled in gradually, so this list also shows what the Arizona data has so far.</p>
<ul class="fields">{fl}</ul>
</div></section>
<section><div class="wrap">
<h2>Outcome categories</h2>
<ul>
<li><strong>Struck down:</strong> a court held the law or provision invalid.</li>
<li><strong>Partly struck down:</strong> a court held part of the law invalid or unenforceable, or invalid in some uses, while other parts stood.</li>
<li><strong>Blocked:</strong> a court issued or upheld a preliminary injunction, or blocked the law for named plaintiffs. The final outcome may differ.</li>
<li><strong>Later reversed:</strong> a ruling that blocked or invalidated the law was later reversed, vacated or dismissed as moot by a higher court.</li>
<li><strong>Held inapplicable:</strong> a court held the law did not apply to a particular party.</li>
</ul>
<h2 style="margin-top:28px">Printed is not the same as enforceable</h2>
<p>A struck-down law can stay printed in the official statutes until it is repealed or amended, even though it can't be enforced against the people the ruling covers. "Still printed" in the data records whether the section was found on the official legislature site at the {UPDATED} check. It says nothing about whether the law can be enforced.</p>
<p>Raw totals will not be compared across states until differences in how statutes are organized, and in research coverage, can be accounted for.</p>
</div></section>
<section><div class="wrap">{NOTE}</div></section>'''
page("methodology/index.html", "methodology", "Methodology | ZombieLaws.org", "How ZombieLaws.org chooses, checks and classifies records, and the record standard each entry follows.", meth)

# ================= SOURCES
def host(u): return urlparse(u).netloc.lower()
KIND = {"azleg.gov": "Official government site", "supremecourt.gov": "Official government site", "cdn.ca9.uscourts.gov": "Official government site", "azcourts.gov": "Official government site",
        "supreme.justia.com": "Court-opinion publisher", "law.justia.com": "Court-opinion publisher", "docs.justia.com": "Court-opinion publisher", "cases.justia.com": "Court-opinion publisher",
        "openjurist.org": "Court-opinion publisher", "law.resource.org": "Court-opinion publisher", "courtlistener.com": "Court-opinion publisher", "district-cases.net": "Court-opinion publisher",
        "www.aclu.org": "Court document hosted by another organization", "media.azpm.org": "Court document hosted by another organization"}
hc = Counter(); 
for r in rows:
    hc[host(r["source_url"])] += 1
hrows = ""
for h, c in sorted(hc.items(), key=lambda x: (-x[1], x[0])):
    k = KIND.get(h) or KIND.get(h.replace("www.", "")) or "Other"
    hrows += "<li><strong>%s</strong>: %d record%s. <span class=\"meta\">%s</span></li>" % (e(h), c, "" if c == 1 else "s", e(k))
src = f'''<div class="hero"><div class="wrap">
<p class="kicker">Primary source directory</p>
<h1>Sources</h1>
<p class="lede">Where the law is printed, and where the court decisions come from.</p>
</div></div>
<section><div class="wrap">
<h2>Official sources for Arizona law</h2>
{official_list()}
<p class="meta" style="margin-top:12px">Links were opened on {UPDATED}. Mesa publishes its code through Municode, linked from mesaaz.gov.</p>
</div></section>
<section><div class="wrap">
<h2>Where the {N} court sources are hosted</h2>
<p>Each record links to the court opinion or order that was opened. Some official court sites are hard to link to directly, so many links go to publishers of court opinions. Two records use court documents hosted by other organizations; the document itself is the court's order.</p>
<ul>{hrows}</ul>
<p>The official printed text is linked on {n_official} of the {N} records, from azleg.gov.</p>
</div></section>
<section><div class="wrap">
<h2>Data</h2>
<p>All records are in one file: <a href="../data/cases.csv">cases.csv</a> or <a href="../data/cases.json">cases.json</a>.</p>
{NOTE}
</div></section>'''
page("sources/index.html", "sources", "Sources | ZombieLaws.org", "Official sources for Arizona law and the court sources behind each ZombieLaws.org record.", src)

# ================= CORRECTIONS
corr = f'''<div class="hero"><div class="wrap">
<p class="kicker">Public corrections</p>
<h1>Corrections</h1>
<p class="lede">No corrections yet, as of {UPDATED}.</p>
</div></div>
<section><div class="wrap">
<h2>Report a correction</h2>
<p>If you think a record is wrong or out of date, email <a href="mailto:hello@azbotsmith.com">hello@azbotsmith.com</a> with:</p>
<ul>
<li>the record ID (for example ZL-AZ-001),</li>
<li>what you think is wrong,</li>
<li>a link to a primary source, such as a court opinion or an official page.</li>
</ul>
<p>Corrections will be listed on this page with the date, the record ID and what changed.</p>
{NOTE}
</div></section>'''
page("corrections/index.html", "corrections", "Corrections | ZombieLaws.org", "How to report a correction to a ZombieLaws.org record. No corrections yet.", corr)

# ================= ABOUT
about = f'''<div class="hero"><div class="wrap">
<p class="kicker">Project</p>
<h1>About</h1>
<p class="lede">Methodology, data provenance and legal entity status.</p>
</div></div>
<section><div class="wrap">
<h2>Methodology</h2>
<p>ZombieLaws.org records what courts have decided about laws that are printed in the statutes. The checking and classification rules are on the <a href="../methodology/index.html">methodology page</a>.</p>
<h2 style="margin-top:28px">Data provenance</h2>
<ul>
<li>Court decisions come from opinions and orders listed on the <a href="../sources/index.html">sources page</a>, each opened and checked on {UPDATED}.</li>
<li>Statute text is checked on the official Arizona Legislature site, azleg.gov.</li>
<li>Plain-English summaries were drafted with AI assistance and checked against the opinions.</li>
<li>All records are in one file, <a href="../data/cases.csv">cases.csv</a>, and the site pages are generated from it.</li>
<li>Corrections are published on the <a href="../corrections/index.html">corrections page</a>.</li>
</ul>
<h2 style="margin-top:28px">Legal entity status</h2>
<p>ZombieLaws.org is published by D.A. Williams, who also runs <a href="https://azbotsmith.com">AZ Botsmith</a> (azbotsmith.com). It does not present itself as a company, nonprofit, law firm or government body, and no separate legal entity is stated. It is not legal advice and does not create an attorney-client relationship.</p>
{NOTE}
</div></section>'''
page("about/index.html", "about", "About | ZombieLaws.org", "Methodology, data provenance and legal entity status for ZombieLaws.org, published by D.A. Williams.", about)
print("built", N, "records;", len(grave), "graveyard;", dict(cat), dict(printed))
