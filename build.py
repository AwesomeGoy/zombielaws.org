#!/usr/bin/env python3
"""Build the ZombieLaws static site from the state CSV files (single source of truth):
../cases.csv (Arizona) and ../nevada-cases.csv (Nevada).
Run: python3 build.py   (no network, no dependencies)"""
import csv, json, os, html, shutil
from collections import Counter, OrderedDict
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCES = [("Arizona", os.path.join(HERE, "..", "cases.csv")), ("Nevada", os.path.join(HERE, "..", "nevada-cases.csv")), ("Florida", os.path.join(HERE, "..", "florida-cases.csv")), ("California", os.path.join(HERE, "..", "california-cases.csv")), ("Washington", os.path.join(HERE, "..", "washington-cases.csv")), ("Idaho", os.path.join(HERE, "..", "idaho-cases.csv")), ("Montana", os.path.join(HERE, "..", "montana-cases.csv")), ("Wyoming", os.path.join(HERE, "..", "wyoming-cases.csv")), ("Alaska", os.path.join(HERE, "..", "alaska-cases.csv")), ("Hawaii", os.path.join(HERE, "..", "hawaii-cases.csv")), ("Texas", os.path.join(HERE, "..", "texas-cases.csv")), ("Oklahoma", os.path.join(HERE, "..", "oklahoma-cases.csv")), ("Kansas", os.path.join(HERE, "..", "kansas-cases.csv")), ("South Dakota", os.path.join(HERE, "..", "south-dakota-cases.csv")), ("Nebraska", os.path.join(HERE, "..", "nebraska-cases.csv")), ("North Dakota", os.path.join(HERE, "..", "north-dakota-cases.csv")), ("Minnesota", os.path.join(HERE, "..", "minnesota-cases.csv")), ("Iowa", os.path.join(HERE, "..", "iowa-cases.csv")), ("Missouri", os.path.join(HERE, "..", "missouri-cases.csv")), ("Wisconsin", os.path.join(HERE, "..", "wisconsin-cases.csv")), ("Illinois", os.path.join(HERE, "..", "illinois-cases.csv")), ("Michigan", os.path.join(HERE, "..", "michigan-cases.csv")), ("Indiana", os.path.join(HERE, "..", "indiana-cases.csv")), ("Kentucky", os.path.join(HERE, "..", "kentucky-cases.csv")), ("Ohio", os.path.join(HERE, "..", "ohio-cases.csv")), ("Alabama", os.path.join(HERE, "..", "alabama-cases.csv")), ("Arkansas", os.path.join(HERE, "..", "arkansas-cases.csv")), ("Colorado", os.path.join(HERE, "..", "colorado-cases.csv")), ("Connecticut", os.path.join(HERE, "..", "connecticut-cases.csv")), ("Delaware", os.path.join(HERE, "..", "delaware-cases.csv")), ("Georgia", os.path.join(HERE, "..", "georgia-cases.csv")), ("Louisiana", os.path.join(HERE, "..", "louisiana-cases.csv")), ("Maine", os.path.join(HERE, "..", "maine-cases.csv")), ("Maryland", os.path.join(HERE, "..", "maryland-cases.csv")), ("Massachusetts", os.path.join(HERE, "..", "massachusetts-cases.csv")), ("Mississippi", os.path.join(HERE, "..", "mississippi-cases.csv")), ("New Hampshire", os.path.join(HERE, "..", "new-hampshire-cases.csv")), ("New Jersey", os.path.join(HERE, "..", "new-jersey-cases.csv")), ("New Mexico", os.path.join(HERE, "..", "new-mexico-cases.csv")), ("New York", os.path.join(HERE, "..", "new-york-cases.csv")), ("North Carolina", os.path.join(HERE, "..", "north-carolina-cases.csv")), ("Oregon", os.path.join(HERE, "..", "oregon-cases.csv")), ("Pennsylvania", os.path.join(HERE, "..", "pennsylvania-cases.csv")), ("Rhode Island", os.path.join(HERE, "..", "rhode-island-cases.csv")), ("South Carolina", os.path.join(HERE, "..", "south-carolina-cases.csv")), ("Tennessee", os.path.join(HERE, "..", "tennessee-cases.csv")), ("Utah", os.path.join(HERE, "..", "utah-cases.csv")), ("Vermont", os.path.join(HERE, "..", "vermont-cases.csv")), ("Virginia", os.path.join(HERE, "..", "virginia-cases.csv")), ("West Virginia", os.path.join(HERE, "..", "west-virginia-cases.csv"))]
UPDATED = "December 23, 2026"
SITE = "https://zombielaws.org/"
OG_ALT = "ZombieLaws.org. Dead laws. Live consequences. 50 states: 450 court rulings, checked against primary sources"
rows = []
for st, path in SOURCES:
    with open(path, newline="", encoding="utf-8") as f:
        rows += list(csv.DictReader(f))
RESEARCH = {r["record_id"]: r.pop("research_notes") for r in rows}   # internal working notes: never published
COLS = list(rows[0].keys())
assert "research_notes" not in COLS
NEWF = ["legal_topic", "scope_of_ruling", "date_invalidated", "date_corrected", "verification_status", "revision_history", "exact_invalidated_wording"]
TOPICS = ["Voting and elections", "Speech and press", "Criminal law", "Abortion and reproduction", "Marriage and family", "Taxation", "Commerce and regulation",
          "Religion", "Guns", "Immigration", "Labor", "Property and land", "Courts and procedure", "Education", "Other"]
SCOPES = [("Entire provision", "The court held the whole challenged provision invalid."),
          ("Subsection or clause", "The court held a subsection, clause or listed part of the law invalid and left the rest."),
          ("Specific application or words", "The court held the law invalid in a particular application or class of cases, or struck particular words.")]
for r in rows:
    assert all(r.get(c) for c in NEWF), r["record_id"]
    assert r["date_invalidated"] == r["decision_date"], r["record_id"]
    assert r["legal_topic"] in TOPICS and r["scope_of_ruling"] in [x for x, _ in SCOPES] and r["verification_status"] in ("full", "partial"), r["record_id"]
N = len(rows)
e = lambda s: html.escape(s or "", quote=True)
by_state = OrderedDict((st, [r for r in rows if r["state"] == st]) for st, _ in SOURCES)

# ---- data outputs (all states in one file)
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
open(os.path.join(HERE, "data", "cases.json"), "w", encoding="utf-8").write(json.dumps([dict(r, revision_history=r["revision_history"].split(" | ")) for r in rows], ensure_ascii=False, indent=1) + "\n")
with open(os.path.join(HERE, "data", "cases.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, COLS); w.writeheader(); w.writerows(rows)
old = os.path.join(HERE, "data", "cases.js")
if os.path.exists(old): os.remove(old)

# ---- classification
ENF = ["Unenforceable (verified)", "Partly unenforceable", "Revived (later overturned)", "Removed from code", "Under review"]
for r in rows:
    assert r["enforcement_status"] in ENF, (r["record_id"], r["enforcement_status"])
    assert r["last_verified"][:4].isdigit() and len(r["last_verified"]) == 10, r["record_id"]
def printed(r):
    s = r["statutory_status"]
    return "yes" if s.startswith("Yes") else "no" if s.startswith("No") else "unconfirmed"
GCLASSES = [
 ("Zombie", "zombie", "The court's ruling is final and verified, and the invalidated wording is still published in the official text."),
 ("Partial zombie", "partial", "Part of the law is verified unenforceable, and that wording is still published."),
 ("Under review", "review", "Later history, appeals, overruled precedent or the current printed wording are not yet confirmed. Most records start here."),
 ("Buried", "buried", "The invalidated wording has been removed or replaced, or was never printed in the code."),
 ("Revived", "revived", "A ruling against the law was later reversed or vacated, so the law can be enforced again."),
]
def gclass(r):
    enf = r["enforcement_status"]
    if enf == "Revived (later overturned)": return "Revived"
    if enf == "Removed from code" or printed(r) == "no": return "Buried"
    if printed(r) == "yes" and enf == "Unenforceable (verified)": return "Zombie"
    if printed(r) == "yes" and enf == "Partly unenforceable": return "Partial zombie"
    return "Under review"
for r in rows: r["_g"] = gclass(r)
GCSS = {k: c for k, c, _ in GCLASSES}
cat = Counter(r["outcome_category"] for r in rows)
gcount = Counter(r["_g"] for r in rows)
CLS = {"Struck down": "struck", "Partly struck down": "partly", "Blocked": "blocked", "Later reversed": "reversed"}

NOTE = ('<p class="note"><strong>Not legal advice.</strong> This site is general information compiled from court opinions and official sources. '
        'Laws and rulings change; check the official text and a qualified attorney before relying on anything here.</p>')

STATE_INFO = OrderedDict([
 ("Arizona", dict(slug="arizona", code="A.R.S.", site="azleg.gov", kicker="Pilot investigation",
   h1="Arizona Laws: What's on the Books and What Courts Struck Down",
   official=[("Arizona Revised Statutes", "Arizona Legislature", "https://www.azleg.gov/arstitle/"),
             ("Arizona Administrative Code", "Arizona Secretary of State", "https://azsos.gov/rules/arizona-administrative-code"),
             ("Arizona Constitution", "Arizona Legislature", "https://www.azleg.gov/constitution/"),
             ("Mesa City Code", "Municode, linked from mesaaz.gov", "https://library.municode.com/az/mesa/codes/code_of_ordinances"),
             ("Maricopa County Ordinances", "Maricopa County", "https://www.maricopa.gov/733/Ordinances")],
   law_word="Arizona statutes and ballot-measure laws",
   explain="There is no official count of Arizona laws. The Arizona Revised Statutes are organized into titles, chapters and sections that are added, amended, renumbered and repealed every session, and much law also sits in the state constitution, agency rules, and city and county codes.")),
 ("Nevada", dict(slug="nevada", code="NRS", site="leg.state.nv.us", kicker="Initial state investigation",
   h1="Nevada Laws: What's on the Books and What Courts Struck Down",
   official=[("Nevada Revised Statutes (NRS)", "Nevada Legislature", "https://www.leg.state.nv.us/NRS/"),
             ("Nevada Constitution", "Nevada Legislature", "https://www.leg.state.nv.us/Const/NvConst.html"),
             ("Nevada Administrative Code (NAC)", "Nevada Legislature", "https://www.leg.state.nv.us/NAC/"),
                         ("Nevada Reports (court opinions)", "Nevada Appellate Courts", "https://nvcourts.gov/supreme/decisions/nevada_reports")],
   law_word="Nevada statutes, constitutional provisions and session laws",
   explain="There is no official count of Nevada laws. The Nevada Revised Statutes are organized into titles, chapters and sections that change every legislative session, and some law sits only in the Nevada Constitution or in uncodified session laws (the Statutes of Nevada).")),
 ("Florida", dict(slug="florida", code="Fla. Stat.", site="leg.state.fl.us", kicker="Initial state investigation",
   h1="Florida Laws: What's on the Books and What Courts Struck Down",
   official=[("Florida Statutes", "Online Sunshine, Florida Legislature", "https://www.leg.state.fl.us/statutes/"),
             ("Florida Constitution", "Online Sunshine, Florida Legislature", "https://www.leg.state.fl.us/statutes/index.cfm?submenu=3"),
             ("Florida Supreme Court opinions", "Florida Courts", "https://supremecourt.flcourts.gov/Opinions"),
             ("Eleventh Circuit opinions (Florida is in the Eleventh Circuit)", "U.S. Court of Appeals for the Eleventh Circuit", "https://www.ca11.uscourts.gov/published-opinions")],
   law_word="Florida statutes",
   explain="There is no official count of Florida laws. The Florida Statutes are organized into titles, chapters and sections that are revised after each legislative session. Federal cases about Florida law go to the U.S. Court of Appeals for the Eleventh Circuit.")),
 ("California", dict(slug="california", code="Cal. codes", site="leginfo.legislature.ca.gov", kicker="Initial state investigation",
   h1="California Laws: What's on the Books and What Courts Struck Down",
   official=[("California Codes", "California Legislative Information", "https://leginfo.legislature.ca.gov/faces/codes.xhtml"),
             ("California Constitution", "California Legislative Information", "https://leginfo.legislature.ca.gov/faces/codes_displayText.xhtml?lawCode=CONS&division=&title=&part=&chapter=&article="),
             ("California court opinions", "Judicial Branch of California", "https://courts.ca.gov/opinions"),
             ("Ninth Circuit opinions (California is in the Ninth Circuit)", "U.S. Court of Appeals for the Ninth Circuit", "https://www.ca9.uscourts.gov/decisions/opinions/")],
   law_word="California statutes, initiatives and constitutional provisions",
   explain="There is no official count of California laws. California law is spread across 29 codes, each organized into divisions, parts, chapters and sections, plus the California Constitution and laws adopted by ballot initiative. Sections are added, amended, renumbered and repealed every session. Federal cases about California law go to the U.S. Court of Appeals for the Ninth Circuit.")),
 ("Washington", dict(slug="washington", code="RCW", site="app.leg.wa.gov", kicker="Initial state investigation",
   h1="Washington Laws: What's on the Books and What Courts Struck Down",
   official=[("Revised Code of Washington (RCW)", "Washington State Legislature", "https://app.leg.wa.gov/RCW/"),
             ("Washington State Constitution", "Washington State Legislature", "https://leg.wa.gov/state-laws-and-rules/washington-state-constitution/"),
             ("Washington court opinions", "Washington Courts", "https://www.courts.wa.gov/opinions/"),
             ("Ninth Circuit opinions (Washington is in the Ninth Circuit)", "U.S. Court of Appeals for the Ninth Circuit", "https://www.ca9.uscourts.gov/decisions/opinions/")],
   law_word="Washington statutes, initiatives and constitutional provisions",
   explain="There is no official count of Washington laws. Washington's statutes are collected in the Revised Code of Washington (RCW), organized into titles, chapters and sections, alongside the Washington Constitution and laws adopted by voter initiative. Sections are added, amended, renumbered and repealed every session. Federal cases about Washington law go to the U.S. Court of Appeals for the Ninth Circuit.")),
  ("Idaho", dict(slug="idaho", code="Idaho Code", site="legislature.idaho.gov", kicker="Initial state investigation",
   h1="Idaho Laws: What's on the Books and What Courts Struck Down",
   official=[("Idaho Statutes (Idaho Code)", "Idaho Legislature", "https://legislature.idaho.gov/statutesrules/idstat/"),
             ("Idaho Constitution", "Idaho Legislature", "https://legislature.idaho.gov/statutesrules/idconst/"),
             ("Idaho Supreme Court opinions", "Idaho Supreme Court", "https://isc.idaho.gov/"),
             ("Ninth Circuit opinions (Idaho is in the Ninth Circuit)", "U.S. Court of Appeals for the Ninth Circuit", "https://www.ca9.uscourts.gov/decisions/opinions/")],
   law_word="Idaho statutes, initiatives and constitutional provisions",
   explain="There is no official count of Idaho laws. Idaho's statutes are collected in the Idaho Code, organized into titles, chapters and sections, alongside the Idaho Constitution and laws adopted by voter initiative. Sections are added, amended, renumbered and repealed every session. Federal cases about Idaho law go to the U.S. Court of Appeals for the Ninth Circuit.")),
  ("Montana", dict(slug="montana", code="MCA", site="mca.legmt.gov", kicker="Initial state investigation",
   h1="Montana Laws: What's on the Books and What Courts Struck Down",
   official=[("Montana Code Annotated (MCA)", "Montana Legislature", "https://mca.legmt.gov/bills/mca/"),
             ("Montana Supreme Court", "Montana Judicial Branch", "https://courts.mt.gov/"),
             ("Ninth Circuit opinions (Montana is in the Ninth Circuit)", "U.S. Court of Appeals for the Ninth Circuit", "https://www.ca9.uscourts.gov/decisions/opinions/")],
   law_word="Montana statutes, referendums and constitutional provisions",
   explain="There is no official count of Montana laws. Montana's statutes are collected in the Montana Code Annotated (MCA), organized into titles, chapters, parts and sections, alongside the Montana Constitution and laws adopted by voter initiative or referred to voters by the Legislature. Sections are added, amended, renumbered and repealed every session. Federal cases about Montana law go to the U.S. Court of Appeals for the Ninth Circuit.")),
  ("Wyoming", dict(slug="wyoming", code="Wyo. Stat.", site="wyoleg.gov", kicker="Initial state investigation",
   h1="Wyoming Laws: What's on the Books and What Courts Struck Down",
   official=[("Wyoming Statutes (title PDFs)", "Wyoming Legislature", "https://wyoleg.gov/StateStatutes/StatutesDownload"),
             ("Wyoming Supreme Court opinions", "Wyoming Judicial Branch", "https://www.wyocourts.gov/wy-supreme-court-opinions/")],
   law_word="Wyoming statutes and constitutional provisions",
   explain="There is no official count of Wyoming laws. Wyoming's statutes are collected in the Wyoming Statutes, organized into titles, chapters and sections, alongside the Wyoming Constitution. Sections are added, amended, renumbered and repealed every session. Federal cases about Wyoming law go to the U.S. Court of Appeals for the Tenth Circuit.")),
  ("Alaska", dict(slug="alaska", code="Alaska Stat.", site="akleg.gov", kicker="Initial state investigation",
   h1="Alaska Laws: What's on the Books and What Courts Struck Down",
   official=[("Alaska Statutes", "Alaska State Legislature", "https://www.akleg.gov/basis/statutes.asp"),
             ("Alaska appellate courts", "Alaska Court System", "https://courts.alaska.gov/appellate/")],
   law_word="Alaska statutes, initiatives and constitutional provisions",
   explain="There is no official count of Alaska laws. Alaska's statutes are collected in the Alaska Statutes (AS), organized into titles, chapters and sections, alongside the Alaska Constitution and laws adopted by voter initiative. Sections are added, amended, renumbered and repealed every session. Federal cases about Alaska law go to the U.S. Court of Appeals for the Ninth Circuit.")),
  ("Hawaii", dict(slug="hawaii", code="HRS", site="capitol.hawaii.gov", kicker="Initial state investigation",
   h1="Hawaii Laws: What's on the Books and What Courts Struck Down",
   official=[("Hawaii Revised Statutes", "Hawaii State Legislature", "https://www.capitol.hawaii.gov/hrscurrent/"),
             ("Hawaii Constitution", "Legislative Reference Bureau", "https://lrb.hawaii.gov/constitution/"),
             ("Hawaii appellate opinions and orders", "Hawaii State Judiciary", "https://www.courts.state.hi.us/opinions_and_orders")],
   law_word="Hawaii statutes and constitutional provisions",
   explain="There is no official count of Hawaii laws. Hawaii's statutes are collected in the Hawaii Revised Statutes (HRS), organized into titles, chapters and sections, alongside the Hawaii Constitution. Sections are added, amended, renumbered and repealed every session. Federal cases about Hawaii law go to the U.S. Court of Appeals for the Ninth Circuit.")),
  ("Texas", dict(slug="texas", code="Tex. Code", site="statutes.capitol.texas.gov", kicker="Initial state investigation",
   h1="Texas Laws: What's on the Books and What Courts Struck Down",
   official=[("Texas Constitution and Statutes", "Texas Legislature", "https://statutes.capitol.texas.gov/"),
             ("Texas appellate courts", "Texas Judicial Branch", "https://www.txcourts.gov/")],
   law_word="Texas statutes and constitutional provisions",
   explain="There is no official count of Texas laws. Texas's statutes are collected in subject-matter codes (for example the Penal Code, Family Code and Election Code) and some stand-alone statutes, alongside the Texas Constitution. Sections are added, amended, renumbered and repealed every session. Federal cases about Texas law go to the U.S. Court of Appeals for the Fifth Circuit.")),
  ("Oklahoma", dict(slug="oklahoma", code="Okla. Stat.", site="oscn.net", kicker="Initial state investigation",
   h1="Oklahoma Laws: What's on the Books and What Courts Struck Down",
   official=[("Oklahoma Statutes and Constitution", "Oklahoma Supreme Court Network (OSCN)", "https://www.oscn.net/applications/oscn/index.asp?ftdb=STOKST63&level=1"),
             ("Oklahoma Supreme Court opinions", "Oklahoma Supreme Court Network (OSCN)", "https://www.oscn.net/")],
   law_word="Oklahoma statutes and constitutional provisions",
   explain="There is no official count of Oklahoma laws. Oklahoma's statutes are collected in numbered titles (for example Title 21, Crimes and Punishments, and Title 63, Public Health and Safety), alongside the Oklahoma Constitution. Sections are added, amended, renumbered and repealed every session. Federal cases about Oklahoma law go to the U.S. Court of Appeals for the Tenth Circuit.")),
  ("Kansas", dict(slug="kansas", code="K.S.A.", site="ksrevisor.gov", kicker="Initial state investigation",
   h1="Kansas Laws: What's on the Books and What Courts Struck Down",
   official=[("Kansas Statutes Annotated and Constitution", "Office of the Revisor of Statutes", "https://www.ksrevisor.gov/ksa.html"),
             ("Kansas appellate opinions", "Kansas Judicial Branch", "https://www.kscourts.gov/")],
   law_word="Kansas statutes and constitutional provisions",
   explain="There is no official count of Kansas laws. Kansas's statutes are collected in the Kansas Statutes Annotated (K.S.A.), organized by numbered chapters (for example Chapter 8, Automobiles and Other Vehicles, and Chapter 65, Public Health), alongside the Kansas Constitution. Sections are added, amended, renumbered and repealed every session. Federal cases about Kansas law go to the U.S. Court of Appeals for the Tenth Circuit.")),
  ("South Dakota", dict(slug="south-dakota", code="SDCL", site="sdlegislature.gov", kicker="Initial state investigation",
   h1="South Dakota Laws: What's on the Books and What Courts Struck Down",
   official=[("South Dakota Codified Laws and Constitution", "South Dakota Legislature", "https://sdlegislature.gov/Statutes"),
             ("South Dakota court opinions", "South Dakota Unified Judicial System", "https://ujs.sd.gov/")],
   law_word="South Dakota statutes and constitutional provisions",
   explain="There is no official count of South Dakota laws. South Dakota's statutes are collected in the South Dakota Codified Laws (SDCL), organized by numbered titles and chapters (for example Title 2, Legislature and Statutes, and Title 12, Elections), alongside the South Dakota Constitution. Sections are added, amended and repealed every session. Federal cases about South Dakota law go to the U.S. Court of Appeals for the Eighth Circuit.")),
  ("Nebraska", dict(slug="nebraska", code="Neb. Rev. Stat.", site="nebraskalegislature.gov", kicker="Initial state investigation",
   h1="Nebraska Laws: What's on the Books and What Courts Struck Down",
   official=[("Nebraska Revised Statutes and Constitution", "Nebraska Legislature", "https://nebraskalegislature.gov/laws/browse-statutes.php"),
             ("Nebraska court opinions", "Nebraska Judicial Branch", "https://supremecourt.nebraska.gov/")],
   law_word="Nebraska statutes and constitutional provisions",
   explain="There is no official count of Nebraska laws. Nebraska's statutes are collected in the Revised Statutes of Nebraska (Neb. Rev. Stat.), organized by numbered chapters (for example Chapter 28, Crimes and Punishments, and Chapter 32, Elections), alongside the Nebraska Constitution. Sections are added, amended and repealed every session. Federal cases about Nebraska law go to the U.S. Court of Appeals for the Eighth Circuit.")),
  ("North Dakota", dict(slug="north-dakota", code="N.D.C.C.", site="ndlegis.gov", kicker="Initial state investigation",
   h1="North Dakota Laws: What's on the Books and What Courts Struck Down",
   official=[("North Dakota Century Code and Constitution", "North Dakota Legislative Assembly", "https://ndlegis.gov/general-information/north-dakota-century-code"),
             ("North Dakota court opinions", "North Dakota Court System", "https://www.ndcourts.gov/")],
   law_word="North Dakota statutes and constitutional provisions",
   explain="There is no official count of North Dakota laws. North Dakota's statutes are collected in the North Dakota Century Code (N.D.C.C.), organized by numbered titles and chapters (for example Title 12.1, Criminal Code, Title 14, Domestic Relations and Persons, and Title 39, Motor Vehicles), alongside the North Dakota Constitution. Sections are added, amended and repealed every session. Federal cases about North Dakota law go to the U.S. Court of Appeals for the Eighth Circuit.")),
  ("Ohio", dict(slug="ohio", code="R.C.", site="codes.ohio.gov", kicker="Initial state investigation",
   h1="Ohio Laws: What's on the Books and What Courts Struck Down",
   official=[("Ohio Revised Code", "Ohio Legislative Service Commission", "https://codes.ohio.gov/ohio-revised-code"),
             ("Ohio Constitution", "Ohio Legislative Service Commission", "https://codes.ohio.gov/ohio-constitution"),
             ("Supreme Court of Ohio opinions", "Supreme Court of Ohio", "https://www.supremecourt.ohio.gov/rod/docs/")],
   law_word="Ohio statutes and constitutional provisions",
   explain="There is no official count of Ohio laws. Ohio statutes are collected in the Ohio Revised Code, which the Legislative Service Commission publishes on codes.ohio.gov by section (for example R.C. 2905.05), alongside the Ohio Constitution. Each section page shows its effective date, the latest bill that changed it, and earlier versions. The code pages do not note court rulings. Federal cases about Ohio law go to the U.S. Court of Appeals for the Sixth Circuit.")),
  ("Kentucky", dict(slug="kentucky", code="KRS", site="legislature.ky.gov", kicker="Initial state investigation",
   h1="Kentucky Laws: What's on the Books and What Courts Struck Down",
   official=[("Kentucky Revised Statutes (KRS)", "Kentucky Legislative Research Commission", "https://apps.legislature.ky.gov/law/statutes/"),
             ("Constitution of Kentucky", "Kentucky Legislative Research Commission", "https://apps.legislature.ky.gov/law/constitution"),
             ("Kentucky Court of Justice", "Commonwealth of Kentucky (Supreme Court opinions)", "https://kycourts.gov/")],
   law_word="Kentucky statutes and constitutional provisions",
   explain="There is no official count of Kentucky laws. Kentucky statutes are collected in the Kentucky Revised Statutes (KRS), maintained by the Legislative Research Commission and published on legislature.ky.gov by chapter and section (for example KRS 402.005), alongside the Constitution of Kentucky. Sections changed by court rulings sometimes carry Legislative Research Commission notes describing the decision, and each section lists its history of amendments by year and acts chapter. Federal cases about Kentucky law go to the U.S. Court of Appeals for the Sixth Circuit.")),
  ("Indiana", dict(slug="indiana", code="IC", site="iga.in.gov", kicker="Initial state investigation",
   h1="Indiana Laws: What's on the Books and What Courts Struck Down",
   official=[("Indiana Code (IC)", "Indiana General Assembly", "https://iga.in.gov/laws/current/ic"),
             ("Indiana General Assembly Archives", "Indiana General Assembly (past sessions and enrolled acts)", "https://archive.iga.in.gov/"),
             ("U.S. Court of Appeals for the Seventh Circuit", "United States Courts (court opinions)", "https://www.ca7.uscourts.gov/")],
   law_word="Indiana statutes and constitutional provisions",
   explain="There is no official count of Indiana laws. Indiana statutes are collected in the Indiana Code (IC), published by the Indiana General Assembly on iga.in.gov and organized by title, article, chapter and section (for example IC 31-11-1-1). Repealed sections stay listed as 'Repealed' with their history, sometimes noting the citation used before a recodification. Statutes are changed by numbered Public Laws (P.L.) every session, and older enrolled acts are kept in the General Assembly archives. Federal cases about Indiana law go to the U.S. Court of Appeals for the Seventh Circuit.")),
  ("Michigan", dict(slug="michigan", code="MCL", site="legislature.mi.gov", kicker="Initial state investigation",
   h1="Michigan Laws: What's on the Books and What Courts Struck Down",
   official=[("Michigan Compiled Laws (MCL)", "Michigan Legislature (Legislative Service Bureau)", "https://www.legislature.mi.gov/Laws/MCL"),
             ("Constitution of Michigan of 1963", "Michigan Legislature", "https://www.legislature.mi.gov/Laws/MCL"),
             ("Michigan Courts", "State of Michigan (court opinions)", "https://www.courts.michigan.gov/")],
   law_word="Michigan statutes and constitutional provisions",
   explain="There is no official count of Michigan laws. Michigan statutes are collected in the Michigan Compiled Laws (MCL), published by the Legislature's Legislative Service Bureau on legislature.mi.gov and organized by act and section (for example MCL 750, the Michigan Penal Code, and MCL 769, the Code of Criminal Procedure), alongside the Constitution of 1963. Repealed sections stay listed with a note describing what they covered, and some provisions carry constitutionality notes, such as the note under Article I, section 25 of the Constitution. Statutes are changed by numbered Public Acts every session. Michigan Supreme Court opinions were read on courts.michigan.gov where available and otherwise in the Caselaw Access Project archive. Federal cases about Michigan law go to the U.S. Court of Appeals for the Sixth Circuit.")),
  ("Illinois", dict(slug="illinois", code="ILCS", site="ilga.gov", kicker="Initial state investigation",
   h1="Illinois Laws: What's on the Books and What Courts Struck Down",
   official=[("Illinois Compiled Statutes (ILCS)", "Illinois General Assembly", "https://www.ilga.gov/legislation/ilcs/ilcs.asp"),
             ("Illinois Public Acts", "Illinois General Assembly", "https://www.ilga.gov/legislation/publicacts/default.asp"),
             ("Illinois Courts", "State of Illinois (court opinions)", "https://www.illinoiscourts.gov/")],
   law_word="Illinois statutes",
   explain="There is no official count of Illinois laws. Illinois statutes are collected in the Illinois Compiled Statutes (ILCS), published by the General Assembly on ilga.gov and organized by chapter, act and section (for example 720 ILCS 5, the Criminal Code of 2012, and 735 ILCS 5, the Code of Civil Procedure). When the Illinois Supreme Court voids a Public Act, the compiled statutes often keep printing the affected text with a note that the act has been held unconstitutional, as with section 2-1115.1 of the Code of Civil Procedure and sections of the Pension Code changed by Public Act 98-599. Statutes are changed by numbered Public Acts every session. Illinois Supreme Court opinions were read on illinoiscourts.gov, and ilga.gov pages were read through a general web reader because the site did not complete connections from the command-line tool. Federal cases about Illinois law go to the U.S. Court of Appeals for the Seventh Circuit.")),
  ("Wisconsin", dict(slug="wisconsin", code="Wis. Stat.", site="docs.legis.wisconsin.gov", kicker="Initial state investigation",
   h1="Wisconsin Laws: What's on the Books and What Courts Struck Down",
   official=[("Wisconsin Statutes", "Wisconsin Legislative Reference Bureau", "https://docs.legis.wisconsin.gov/statutes/prefaces/toc"),
             ("Wisconsin Constitution", "Wisconsin Legislative Reference Bureau", "https://docs.legis.wisconsin.gov/constitution/wi_unannotated"),
             ("Wisconsin Court System", "State of Wisconsin (court opinions)", "https://www.wicourts.gov/")],
   law_word="Wisconsin statutes and constitutional provisions",
   explain="There is no official count of Wisconsin laws. Wisconsin's statutes are published by the Legislative Reference Bureau on docs.legis.wisconsin.gov, organized by chapter and section (for example Chapter 227, Administrative Procedure, and Chapter 946, Crimes Against Government), alongside the Wisconsin Constitution. The official text adds editorial notes when a court holds a provision unconstitutional, such as the notes under sections 23.0917, 227.19 and 227.26 and under Article XIII, section 13 of the Constitution, and those provisions stay printed until the Legislature changes them. Statutes are added, amended and repealed every session. Wisconsin Supreme Court opinions were read on wicourts.gov and federal court records on govinfo.gov. Federal cases about Wisconsin law go to the U.S. Court of Appeals for the Seventh Circuit.")),
  ("Missouri", dict(slug="missouri", code="RSMo", site="revisor.mo.gov", kicker="Initial state investigation",
   h1="Missouri Laws: What's on the Books and What Courts Struck Down",
   official=[("Revised Statutes of Missouri (RSMo)", "Missouri Revisor of Statutes (Joint Committee on Legislative Research)", "https://revisor.mo.gov/main/Home.aspx"),
             ("Constitution of Missouri", "Missouri Revisor of Statutes", "https://revisor.mo.gov/main/Home.aspx"),
             ("Missouri Courts (Judicial Branch)", "State of Missouri (court opinions)", "https://www.courts.mo.gov/")],
   law_word="Missouri statutes and constitutional provisions",
   explain="There is no official count of Missouri laws. Missouri's statutes are collected in the Revised Statutes of Missouri (RSMo), published online by the Revisor of Statutes and organized by title, chapter and section (for example Chapter 451, Marriage, and Chapter 115, Elections), alongside the Constitution of Missouri. Many sections carry editorial notes that record court decisions affecting them, such as the notes under section 451.022 and Article VIII, section 17 of the Constitution, and each section shows a list of its earlier and current versions. Sections are added, amended and repealed every session. CourtListener answered automated requests with an HTTP 202 challenge page, and Justia answered with HTTP 403, so neither was used directly for Missouri. Missouri Supreme Court opinions were read on the Missouri courts site (courts.mo.gov) and in the Caselaw Access Project archive (static.case.law), except that no official-site copy of the 2020 Priorities USA opinion was found and it was read in Justia's published copy through a general web reader. Missouri Case.net (courts.mo.gov/casenet) returned HTTP 403 to the automated browser with a notice prohibiting automated access, so it was not used. U.S. Supreme Court opinions were read on Cornell LII, and Missouri statute and constitution text was checked on revisor.mo.gov. Federal cases about Missouri law go to the U.S. Court of Appeals for the Eighth Circuit.")),
  ("Iowa", dict(slug="iowa", code="Iowa Code", site="legis.iowa.gov", kicker="Initial state investigation",
   h1="Iowa Laws: What's on the Books and What Courts Struck Down",
   official=[("Iowa Code", "Iowa Legislature (Legislative Services Agency)", "https://www.legis.iowa.gov/law/iowaCode"),
             ("Constitution of the State of Iowa", "Iowa Legislature", "https://www.legis.iowa.gov/law/statutory/constitution"),
             ("Iowa Judicial Branch", "State of Iowa (court opinions)", "https://www.iowacourts.gov/")],
   law_word="Iowa statutes and constitutional provisions",
   explain="There is no official count of Iowa laws. Iowa's statutes are collected in the Iowa Code, published by the Legislative Services Agency of the Iowa Legislature and organized by numbered chapters and sections (for example Chapter 595, Marriage, and Chapter 478, Electric Transmission Lines), alongside the Constitution of the State of Iowa. The Code is reissued every year, and its editorial notes under some sections record court decisions that affect them, such as the note under section 478.16. Sections are added, amended and repealed every session, and section numbers are sometimes moved. CourtListener answered automated requests with an HTTP 202 challenge page, and Justia answered with HTTP 403, so neither was used for Iowa. Iowa Supreme Court opinions were read on the Iowa Judicial Branch site (iowacourts.gov) and in the Caselaw Access Project archive (static.case.law), and U.S. Supreme Court opinions were read on Cornell LII. Statute text was checked in the Iowa Code 2027 edition on legis.iowa.gov. Federal cases about Iowa law go to the U.S. Court of Appeals for the Eighth Circuit.")),
  ("Minnesota", dict(slug="minnesota", code="Minn. Stat.", site="revisor.mn.gov", kicker="Initial state investigation",
   h1="Minnesota Laws: What's on the Books and What Courts Struck Down",
   official=[("Minnesota Statutes and Constitution", "Office of the Revisor of Statutes", "https://www.revisor.mn.gov/statutes/"),
             ("Minnesota State Law Library", "State of Minnesota (court opinions and legal research)", "https://mn.gov/law-library/")],
   law_word="Minnesota statutes and constitutional provisions",
   explain="There is no official count of Minnesota laws. Minnesota's statutes are collected in Minnesota Statutes (Minn. Stat.), published by the Office of the Revisor of Statutes and organized by numbered chapters (for example Chapter 609, Criminal Code, and Chapter 211B, Fair Campaign Practices), alongside the Minnesota Constitution. The Revisor also keeps a table of sections that courts have declared unconstitutional or preempted, and prints a note under some sections. Sections are added, amended and repealed every session. The Minnesota Judicial Branch website (mncourts.gov) returned an access-denied response to automated requests, so court opinions in these records were read on CourtListener. Federal cases about Minnesota law go to the U.S. Court of Appeals for the Eighth Circuit.")),
  ('Alabama', dict(slug='alabama', code='Ala. Code', site='alison.legislature.state.al.us', kicker='Initial state investigation',
   h1="Alabama Laws: What's on the Books and What Courts Struck Down",
   official=[
             ('Code of Alabama', 'Alabama Legislature', 'https://alison.legislature.state.al.us/code-of-alabama'),
             ('Constitution of Alabama 2022', 'Alabama Legislature', 'https://alison.legislature.state.al.us/constitution'),
             ('2025 Code of Alabama (mirror)', 'Justia', 'https://law.justia.com/codes/alabama/'),
             ],
   law_word='Alabama statutes and constitutional provisions',
   explain="There is no official count of Alabama laws. Alabama's statutes are collected in the Code of Alabama, organized into titles, chapters and sections, alongside the Constitution of Alabama of 2022. Sections are added, amended, renumbered and repealed every session. Federal cases about Alabama law go to the U.S. Court of Appeals for the Eleventh Circuit.")),
  ('Arkansas', dict(slug='arkansas', code='Ark. Code', site='arkleg.state.ar.us', kicker='Initial state investigation',
   h1="Arkansas Laws: What's on the Books and What Courts Struck Down",
   official=[
             ('Arkansas Law (Arkansas Code and Constitution)', 'Arkansas General Assembly', 'https://www.arkleg.state.ar.us/ArkansasLaw'),
             ('Arkansas Code of 1987 (public mirror)', 'Justia', 'https://law.justia.com/codes/arkansas/'),
             ('Arkansas Constitution (public mirror)', 'Justia', 'https://law.justia.com/constitution/arkansas/'),
             ],
   law_word='Arkansas statutes and constitutional provisions',
   explain="There is no official count of Arkansas laws. Arkansas's statutes are collected in the Arkansas Code of 1987, organized by title, chapter and section (for example Ark. Code 16-55-208), alongside the Arkansas Constitution of 1874 and its amendments. The General Assembly's Arkansas Law page links the official code on a LexisNexis portal that blocks automated checks, so the code and constitution text in these records was read on Justia's free public mirror. Federal cases about Arkansas law go to the U.S. Court of Appeals for the Eighth Circuit.")),
  ('Colorado', dict(slug='colorado', code='C.R.S.', site='leg.colorado.gov', kicker='Initial state investigation',
   h1="Colorado Laws: What's on the Books and What Courts Struck Down",
   official=[
             ('Colorado Revised Statutes (2026 title PDFs)', 'Office of Legislative Legal Services, Colorado General Assembly', 'https://content.leg.colorado.gov/agencies/office-legislative-legal-services/2026-crs-titles-download'),
             ('Colorado Constitution (2026 CRS title 00 PDF)', 'Office of Legislative Legal Services, Colorado General Assembly', 'https://olls.info/crs/crs2026-title-00.pdf'),
             ('Colorado Revised Statutes', 'Colorado General Assembly', 'https://leg.colorado.gov/laws/colorado-revised-statutes'),
             ('Colorado Supreme Court opinions', 'Colorado Judicial Branch', 'https://www.coloradojudicial.gov/supreme-court/opinions'),
             ],
   law_word='Colorado statutes, initiatives and constitutional provisions',
   explain="There is no official count of Colorado laws. Colorado's statutes are collected in the Colorado Revised Statutes (C.R.S.), organized into titles, articles, parts and sections, alongside the Colorado Constitution and laws adopted by voter initiative. The General Assembly's online statutes are hosted by LexisNexis, so the official 2026 Colorado Revised Statutes PDFs published by the Office of Legislative Legal Services were used instead; title 00 of that set is the Colorado Constitution. The official text adds editor's notes when a court has declared a provision unconstitutional, such as the notes under Article II, section 30b and several sections of Article XXVIII. Federal cases about Colorado law go to the U.S. Court of Appeals for the Tenth Circuit.")),
  ('Connecticut', dict(slug='connecticut', code='Conn. Gen. Stat.', site='cga.ct.gov', kicker='Initial state investigation',
   h1="Connecticut Laws: What's on the Books and What Courts Struck Down",
   official=[
             ('Connecticut General Statutes', 'Connecticut General Assembly', 'https://www.cga.ct.gov/current/pub/titles.htm'),
             ('Constitution of the State of Connecticut', 'Connecticut General Assembly', 'https://www.cga.ct.gov/asp/content/constitutions/ctconstitution.htm'),
             ('Connecticut Supreme Court opinions', 'Connecticut Judicial Branch', 'https://www.jud.ct.gov/external/supapp/'),
             ],
   law_word='Connecticut statutes and constitutional provisions',
   explain='There is no official count of Connecticut laws. The Connecticut General Statutes are organized into titles, chapters and sections that are amended, transferred and repealed every session, and the official chapter pages carry history notes that record when wording was deleted. Federal cases about Connecticut law go to the U.S. Court of Appeals for the Second Circuit.')),
  ('Delaware', dict(slug='delaware', code='Del. C.', site='delcode.delaware.gov', kicker='Initial state investigation',
   h1="Delaware Laws: What's on the Books and What Courts Struck Down",
   official=[
             ('Delaware Code Online', 'Delaware General Assembly', 'https://delcode.delaware.gov/'),
             ('Constitution of the State of Delaware (PDF)', 'Delaware General Assembly', 'https://delcode.delaware.gov/constitution/constitution.pdf'),
             ('Delaware court opinions', 'Delaware Courts', 'https://courts.delaware.gov/opinions/'),
             ],
   law_word='Delaware statutes and constitutional provisions',
   explain="There is no official count of Delaware laws. Delaware's statutes are collected in the Delaware Code, published by the General Assembly on delcode.delaware.gov and organized by title, chapter and section (for example 29 Del. C. sec. 10003), alongside the Constitution of the State of Delaware. Some sections carry bracketed notes about court rulings, such as the notes under 10 Del. C. secs. 5401 to 5403 citing Evans v. State. Statutes are changed by numbered chapters of the Laws of Delaware every session. The Delaware courts website rejected some automated requests, so opinions were read in the Caselaw Access Project archive, on Justia, or on the federal court site. Federal cases about Delaware law go to the U.S. Court of Appeals for the Third Circuit.")),
  ('Georgia', dict(slug='georgia', code='O.C.G.A.', site='legis.ga.gov', kicker='Initial state investigation',
   h1="Georgia Laws: What's on the Books and What Courts Struck Down",
   official=[
             ('Official Code of Georgia Annotated', 'Georgia General Assembly (public access via LexisNexis)', 'https://www.legis.ga.gov/'),
             ('2025 Georgia Code (mirror)', 'Justia', 'https://law.justia.com/codes/georgia/'),
             ('Georgia Constitution', 'Justia', 'https://law.justia.com/constitution/georgia/'),
             ('Supreme Court of Georgia opinions', 'Supreme Court of Georgia', 'https://www.gasupreme.us/'),
             ],
   law_word='Georgia statutes and constitutional provisions',
   explain="There is no official count of Georgia laws. Georgia's statutes are collected in the Official Code of Georgia Annotated (O.C.G.A.), organized into titles, chapters and sections, alongside the Georgia Constitution and laws adopted by constitutional amendment. Sections are added, amended, renumbered and repealed every session. Federal cases about Georgia law go to the U.S. Court of Appeals for the Eleventh Circuit.")),
  ('Louisiana', dict(slug='louisiana', code='La. R.S.', site='legis.la.gov', kicker='Initial state investigation',
   h1="Louisiana Laws: What's on the Books and What Courts Struck Down",
   official=[
             ('Louisiana Laws (Revised Statutes, Civil Code and Constitution)', 'Louisiana State Legislature', 'https://www.legis.la.gov/legis/Laws_Toc.aspx'),
             ('Unconstitutional Statutes Biennial Report (2024)', 'Louisiana State Law Institute', 'https://lsli.org/files/reports/2024/2024%20Unconstitutional%20Statutes%20Biennial%20Report.pdf'),
             ('Louisiana Supreme Court opinions', 'Supreme Court of Louisiana', 'https://www.lasc.org/'),
             ],
   law_word='Louisiana statutes, Civil Code articles and constitutional provisions',
   explain="There is no official count of Louisiana laws. Louisiana's statutes are collected in the Louisiana Revised Statutes (La. R.S.), organized by title and section (for example R.S. 14:106.1), alongside the Louisiana Civil Code, the Codes of Civil and Criminal Procedure, and the Louisiana Constitution of 1974, all published by the Legislature on legis.la.gov. Some sections carry a note that the provision was held unconstitutional or was included in the Unconstitutional Statutes Biennial Report that the Louisiana State Law Institute prepares for the Legislature. Federal cases about Louisiana law go to the U.S. Court of Appeals for the Fifth Circuit.")),
  ('Maine', dict(slug='maine', code='M.R.S.', site='legislature.maine.gov', kicker='Initial state investigation',
   h1="Maine Laws: What's on the Books and What Courts Struck Down",
   official=[
             ('Maine Revised Statutes', 'Maine Legislature', 'https://legislature.maine.gov/statutes/'),
             ('Maine Statutes Ruled Unconstitutional', 'Maine Legislature, Revisor of Statutes', 'https://legislature.maine.gov/statutes/'),
             ('Maine Supreme Judicial Court opinions', 'Maine Judicial Branch', 'https://www.courts.maine.gov/courts/sjc/opinions.html'),
             ],
   law_word='Maine statutes and constitutional provisions',
   explain="There is no official count of Maine laws. The Maine Revised Statutes are organized into titles, chapters and sections, and each section carries a history showing when parts were amended or repealed. The Maine Legislature's Revisor of Statutes publishes a list of Maine statutes ruled unconstitutional. Federal cases about Maine law go to the U.S. Court of Appeals for the First Circuit.")),
  ('Maryland', dict(slug='maryland', code='Md. Code', site='mgaleg.maryland.gov', kicker='Initial state investigation',
   h1="Maryland Laws: What's on the Books and What Courts Struck Down",
   official=[
             ('Maryland Code and Constitution', 'Maryland General Assembly', 'https://mgaleg.maryland.gov/mgawebsite/Laws/Statutes'),
             ('Maryland Declaration of Rights, art. 37', 'Maryland General Assembly', 'https://mgaleg.maryland.gov/mgawebsite/Laws/StatuteText?article=c0&section=37&enactments=false'),
             ('Maryland appellate opinions', 'Maryland Courts', 'https://www.mdcourts.gov/opinions/opinions'),
             ],
   law_word='Maryland statutes and constitutional provisions',
   explain="There is no official count of Maryland laws. Maryland's statutes are collected in the Code of Maryland, published by the General Assembly on mgaleg.maryland.gov and organized into named articles, such as Tax-General, Health-General and Real Property, alongside the Maryland Constitution, which begins with the Declaration of Rights. Maryland's highest court was called the Court of Appeals of Maryland until 2022 and is now the Supreme Court of Maryland. The Maryland Courts website returned a bot-check page to automated requests, so state opinions in these records were read in the Caselaw Access Project archive. Federal cases about Maryland law go to the U.S. Court of Appeals for the Fourth Circuit.")),
  ('Massachusetts', dict(slug='massachusetts', code='G. L.', site='malegislature.gov', kicker='Initial state investigation',
   h1="Massachusetts Laws: What's on the Books and What Courts Struck Down",
   official=[
             ('Massachusetts General Laws', 'Massachusetts General Court', 'https://malegislature.gov/Laws/GeneralLaws'),
             ('Massachusetts Session Laws', 'Massachusetts General Court', 'https://malegislature.gov/Laws/SessionLaws/Acts'),
             ('Constitution of the Commonwealth of Massachusetts', 'Massachusetts General Court', 'https://malegislature.gov/Laws/Constitution'),
             ],
   law_word='Massachusetts statutes and constitutional provisions',
   explain='There is no official count of Massachusetts laws. The Massachusetts General Laws are organized into parts, titles, chapters and sections, and chapter listings note sections that were repealed. Federal cases about Massachusetts law go to the U.S. Court of Appeals for the First Circuit.')),
  ('Mississippi', dict(slug='mississippi', code='Miss. Code', site='legislature.ms.gov', kicker='Initial state investigation',
   h1="Mississippi Laws: What's on the Books and What Courts Struck Down",
   official=[
             ('Mississippi Legislature', 'State of Mississippi', 'https://www.legislature.ms.gov/'),
             ('Mississippi Code of 1972 (public mirror)', 'Justia', 'https://law.justia.com/codes/mississippi/'),
             ('Constitution of the State of Mississippi', 'Mississippi Secretary of State', 'https://www.sos.ms.gov/content/documents/ed_pubs/pubs/Mississippi_Constitution.pdf'),
             ],
   law_word='Mississippi statutes and constitutional provisions',
   explain="There is no official count of Mississippi laws. Mississippi's statutes are collected in the Mississippi Code of 1972, organized by title, chapter and section (for example Miss. Code 93-1-1), alongside the Mississippi Constitution of 1890, which the Secretary of State publishes as an annotated PDF. The Legislature's official code link goes to a LexisNexis portal, so the code text in these records was read on Justia's free public mirror. Federal cases about Mississippi law go to the U.S. Court of Appeals for the Fifth Circuit.")),
  ('New Hampshire', dict(slug='new-hampshire', code='RSA', site='gc.nh.gov', kicker='Initial state investigation',
   h1="New Hampshire Laws: What's on the Books and What Courts Struck Down",
   official=[
             ('New Hampshire Revised Statutes Annotated (RSA)', 'New Hampshire General Court', 'https://gc.nh.gov/rsa/html/nhtoc.htm'),
             ('New Hampshire Constitution', 'New Hampshire General Court', 'https://gc.nh.gov/constitution/constitution.aspx'),
             ('New Hampshire Supreme Court opinions', 'New Hampshire Judicial Branch', 'https://www.courts.nh.gov/our-courts/supreme-court/orders-and-opinions'),
             ],
   law_word='New Hampshire statutes and constitutional provisions',
   explain='There is no official count of New Hampshire laws. The New Hampshire Revised Statutes Annotated are organized into titles, chapters and sections, and chapter tables of contents note repealed sections. Federal cases about New Hampshire law go to the U.S. Court of Appeals for the First Circuit.')),
  ('New Jersey', dict(slug='new-jersey', code='N.J.S.A.', site='njleg.state.nj.us', kicker='Initial state investigation',
   h1="New Jersey Laws: What's on the Books and What Courts Struck Down",
   official=[
             ('New Jersey Statutes (official)', 'New Jersey Legislature', 'https://lis.njleg.state.nj.us/nxt/gateway.dll?f=templates&fn=default.htm'),
             ('New Jersey Revised Statutes (public mirror)', 'Justia', 'https://law.justia.com/codes/new-jersey/'),
             ('New Jersey Constitution', 'New Jersey Legislature', 'https://www.njleg.state.nj.us/constitution'),
             ('New Jersey Courts opinions', 'New Jersey Courts', 'https://www.njcourts.gov/courts/supreme-court'),
             ],
   law_word='New Jersey statutes and constitutional provisions',
   explain="There is no official count of New Jersey laws. New Jersey's statutes are collected in the New Jersey Statutes Annotated (N.J.S.A.), organized into titles, chapters and sections (for example N.J.S.A. 30:4D-6.1), alongside the New Jersey Constitution of 1947. The official statutes portal of the New Jersey Legislature is a JavaScript application, so the statute text in these records was read on Justia's free public mirror of the 2025 New Jersey Revised Statutes, and New Jersey Supreme Court opinions were read in the Caselaw Access Project archive. Federal cases about New Jersey law go to the U.S. Court of Appeals for the Third Circuit.")),
  ("New Mexico", dict(slug="new-mexico", code="NMSA 1978", site="nmonesource.com", kicker="Initial state investigation",
   h1="New Mexico Laws: What's on the Books and What Courts Struck Down",
   official=[("New Mexico Statutes Annotated 1978 (NMSA 1978)", "New Mexico Compilation Commission, NMOneSource.com", "https://nmonesource.com/nmos/nmsa/en/nav_date.do"),
             ("New Mexico Compilation Commission", "New Mexico Compilation Commission", "https://www.nmcompcomm.us/"),
             ("New Mexico Legislature", "New Mexico Legislature", "https://www.nmlegis.gov/"),
             ("New Mexico Supreme Court", "New Mexico Courts", "https://supremecourt.nmcourts.gov/")],
   law_word="New Mexico statutes and constitutional provisions",
   explain="There is no official count of New Mexico laws. New Mexico statutes are collected in the New Mexico Statutes Annotated 1978, organized into chapters, articles and sections (for example NMSA 1978, section 30-11-1), alongside the New Mexico Constitution. The Compilation Commission publishes the official compilation on NMOneSource.com. Federal cases about New Mexico law go to the U.S. Court of Appeals for the Tenth Circuit.")),
  ("New York", dict(slug="new-york", code="N.Y. Laws", site="nysenate.gov", kicker="Initial state investigation",
   h1="New York Laws: What's on the Books and What Courts Struck Down",
   official=[("Laws of New York (Consolidated Laws)", "New York State Senate, Open Legislation", "https://www.nysenate.gov/legislation/laws/CONSOLIDATED"),
             ("New York State Constitution", "New York State Senate, Open Legislation", "https://www.nysenate.gov/legislation/laws/CONSTITUTION"),
             ("Court of Appeals decisions", "New York State Unified Court System", "https://www.nycourts.gov/ctapps/Decisions/"),
             ("Second Circuit opinions (New York is in the Second Circuit)", "U.S. Court of Appeals for the Second Circuit", "https://www.ca2.uscourts.gov/decisions")],
   law_word="New York statutes and constitutional provisions",
   explain="There is no official count of New York laws. New York statutes are organized into the Consolidated Laws, such as the Penal Law and the Education Law, alongside the New York Constitution and unconsolidated laws. Sections are added, amended and repealed every session. Federal cases about New York law go to the U.S. Court of Appeals for the Second Circuit.")),
  ("North Carolina", dict(slug="north-carolina", code="G.S.", site="ncleg.gov", kicker="Initial state investigation",
   h1="North Carolina Laws: What's on the Books and What Courts Struck Down",
   official=[("North Carolina General Statutes", "North Carolina General Assembly", "https://www.ncleg.gov/Laws/GeneralStatutes"),
             ("North Carolina Constitution", "North Carolina General Assembly", "https://www.ncleg.gov/Laws/Constitution"),
             ("North Carolina appellate court opinions", "North Carolina Judicial Branch", "https://www.nccourts.gov/documents/appellate-court-opinions"),
             ("Fourth Circuit opinions (North Carolina is in the Fourth Circuit)", "U.S. Court of Appeals for the Fourth Circuit", "https://www.ca4.uscourts.gov/opinions")],
   law_word="North Carolina statutes and constitutional provisions",
   explain="There is no official count of North Carolina laws. North Carolina statutes are collected in the General Statutes, organized into chapters and sections (for example G.S. 14-177), alongside the North Carolina Constitution. Sections are added, amended and repealed every session. Federal cases about North Carolina law go to the U.S. Court of Appeals for the Fourth Circuit.")),
  ("Oregon", dict(slug="oregon", code="ORS", site="oregonlegislature.gov", kicker="Initial state investigation",
   h1="Oregon Laws: What's on the Books and What Courts Struck Down",
   official=[("Oregon Revised Statutes (ORS)", "Oregon State Legislature", "https://www.oregonlegislature.gov/bills_laws/Pages/ORS.aspx"),
             ("Oregon Constitution", "Oregon State Legislature", "https://www.oregonlegislature.gov/bills_laws/Pages/OrConst.aspx"),
             ("Oregon Supreme Court opinions", "Oregon Judicial Department", "https://www.courts.oregon.gov/publications/sc/Pages/default.aspx"),
             ("Ninth Circuit opinions (Oregon is in the Ninth Circuit)", "U.S. Court of Appeals for the Ninth Circuit", "https://www.ca9.uscourts.gov/opinions/")],
   law_word="Oregon statutes, initiatives and constitutional provisions",
   explain="There is no official count of Oregon laws. Oregon statutes are collected in the Oregon Revised Statutes (ORS), organized into chapters and sections and published by chapter on oregonlegislature.gov, alongside the Oregon Constitution and laws adopted by voter initiative. Sections are added, amended, renumbered and repealed every session. Federal cases about Oregon law go to the U.S. Court of Appeals for the Ninth Circuit.")),
  ("Pennsylvania", dict(slug="pennsylvania", code="Pa.C.S.", site="palegis.us", kicker="Initial state investigation",
   h1="Pennsylvania Laws: What's on the Books and What Courts Struck Down",
   official=[("Pennsylvania Consolidated Statutes", "Pennsylvania General Assembly", "https://www.palegis.us/statutes/consolidated"),
             ("Pennsylvania Unconsolidated Statutes (including the Public School Code of 1949)", "Pennsylvania General Assembly", "https://www.palegis.us/statutes/unconsolidated"),
             ("Supreme Court of Pennsylvania opinions", "Unified Judicial System of Pennsylvania", "https://www.pacourts.us/courts/supreme-court/court-opinions"),
             ("Third Circuit opinions (Pennsylvania is in the Third Circuit)", "U.S. Court of Appeals for the Third Circuit", "https://www.ca3.uscourts.gov/opinions-and-oral-arguments")],
   law_word="Pennsylvania statutes and constitutional provisions",
   explain="There is no official count of Pennsylvania laws. Pennsylvania statutes are split between the Consolidated Statutes, organized into numbered titles such as 18 Pa.C.S. and 23 Pa.C.S., and older unconsolidated acts such as the Public School Code of 1949, alongside the Pennsylvania Constitution. Sections are added, amended and repealed every session. Federal cases about Pennsylvania law go to the U.S. Court of Appeals for the Third Circuit.")),
  ("Rhode Island", dict(slug="rhode-island", code="R.I. Gen. Laws", site="webserver.rilegislature.gov", kicker="Initial state investigation",
   h1="Rhode Island Laws: What's on the Books and What Courts Struck Down",
   official=[("General Laws of Rhode Island", "Rhode Island General Assembly", "https://webserver.rilegislature.gov/Statutes/"),
             ("Constitution of the State of Rhode Island", "Rhode Island General Assembly", "https://rilegislature.gov/riconstitution/pages/default.aspx"),
             ("Rhode Island Judiciary (Supreme Court)", "Rhode Island Judiciary", "https://www.courts.ri.gov/Pages/default.aspx"),
             ("First Circuit opinions (Rhode Island is in the First Circuit)", "U.S. Court of Appeals for the First Circuit", "https://www.ca1.uscourts.gov/opinions")],
   law_word="Rhode Island statutes and constitutional provisions",
   explain="There is no official count of Rhode Island laws. Rhode Island statutes are collected in the General Laws of Rhode Island, organized into titles, chapters and sections (for example R.I. Gen. Laws section 3-8-7), alongside the Rhode Island Constitution. Sections are added, amended and repealed every session. Federal cases about Rhode Island law go to the U.S. Court of Appeals for the First Circuit.")),
  ("South Carolina", dict(slug="south-carolina", code="S.C. Code", site="scstatehouse.gov", kicker="Initial state investigation",
   h1="South Carolina Laws: What's on the Books and What Courts Struck Down",
   official=[("South Carolina Code of Laws", "South Carolina Legislature", "https://www.scstatehouse.gov/code/statmast.php"),
             ("South Carolina Constitution", "South Carolina Legislature", "https://www.scstatehouse.gov/scconstitution/scconst.php"),
             ("South Carolina appellate opinions", "South Carolina Judicial Branch", "https://www.sccourts.org/opinions-orders/opinions/"),
             ("Fourth Circuit opinions", "U.S. Court of Appeals for the Fourth Circuit", "https://www.ca4.uscourts.gov/")],
   law_word="South Carolina statutes and constitutional provisions",
   explain="There is no official count of South Carolina laws. South Carolina statutes are collected in the Code of Laws of South Carolina, published on scstatehouse.gov by title and chapter (for example Title 16, Crimes and Offenses, and Title 20, Domestic Relations), alongside the South Carolina Constitution. Some sections carry a 'Validity' note citing court decisions about the section. Federal cases about South Carolina law go to the U.S. Court of Appeals for the Fourth Circuit.")),
  ("Tennessee", dict(slug="tennessee", code="Tenn. Code Ann.", site="capitol.tn.gov", kicker="Initial state investigation",
   h1="Tennessee Laws: What's on the Books and What Courts Struck Down",
   official=[("Tennessee Code (official code, hosted by LexisNexis)", "Tennessee General Assembly Links page", "https://wapp.capitol.tn.gov/apps/Information/About/Links"),
             ("Tennessee Constitution (2026)", "Tennessee Secretary of State", "https://publications.tnsosfiles.com/pub/2026_Constitution.pdf"),
             ("Tennessee Secretary of State publications: Tennessee Constitution", "Tennessee Secretary of State", "https://sos.tn.gov/publications/services/tennessee-constitution"),
             ("Sixth Circuit opinions", "U.S. Court of Appeals for the Sixth Circuit", "https://www.opn.ca6.uscourts.gov/")],
   law_word="Tennessee statutes and constitutional provisions",
   explain="There is no official count of Tennessee laws. Tennessee statutes are collected in the Tennessee Code Annotated (Tenn. Code Ann.), organized by numbered titles and sections (for example Title 39, Criminal Offenses, and Title 57, Intoxicating Liquors). The General Assembly links to the official code on LexisNexis, which loads as a JavaScript application. The Tennessee Constitution is published by the Secretary of State. Federal cases about Tennessee law go to the U.S. Court of Appeals for the Sixth Circuit.")),
  ("Utah", dict(slug="utah", code="Utah Code", site="le.utah.gov", kicker="Initial state investigation",
   h1="Utah Laws: What's on the Books and What Courts Struck Down",
   official=[("Utah Code", "Utah State Legislature", "https://le.utah.gov/xcode/code.html"),
             ("Utah Constitution", "Utah State Legislature", "https://le.utah.gov/xcode/constitution.html"),
             ("Utah Supreme Court opinions", "Utah State Courts", "https://legacy.utcourts.gov/opinions/supopin/"),
             ("Tenth Circuit", "U.S. Court of Appeals for the Tenth Circuit", "https://www.ca10.uscourts.gov/")],
   law_word="Utah statutes and constitutional provisions",
   explain="There is no official count of Utah laws. Utah statutes are collected in the Utah Code, organized into titles, chapters, parts and sections (for example Title 76, the Utah Criminal Code, and Title 81, the Utah Domestic Relations Code), alongside the Utah Constitution. Sections are added, amended, renumbered and repealed every session, and the Legislature recodified marriage law into Title 81 in 2024. Federal cases about Utah law go to the U.S. Court of Appeals for the Tenth Circuit.")),
  ("Vermont", dict(slug="vermont", code="V.S.A.", site="legislature.vermont.gov", kicker="Initial state investigation",
   h1="Vermont Laws: What's on the Books and What Courts Struck Down",
   official=[("Vermont Statutes Online (V.S.A.)", "Vermont General Assembly", "https://legislature.vermont.gov/statutes/"),
             ("Constitution of the State of Vermont", "Vermont General Assembly", "https://legislature.vermont.gov/statutes/constitution-of-the-state-of-vermont"),
             ("Vermont Supreme Court", "Vermont Judiciary", "https://www.vermontjudiciary.org/supreme-court"),
             ("Second Circuit (Vermont is in the Second Circuit)", "U.S. Court of Appeals for the Second Circuit", "https://www.ca2.uscourts.gov/")],
   law_word="Vermont statutes and constitutional provisions",
   explain="There is no official count of Vermont laws. Vermont statutes are collected in the Vermont Statutes Annotated (V.S.A.), organized into titles, chapters and sections (for example 18 V.S.A. 4631), alongside the Vermont Constitution. Sections are added, amended, renumbered and repealed every session. The Vermont Statutes Online says it is an unofficial copy provided as a convenience. Federal cases about Vermont law go to the U.S. Court of Appeals for the Second Circuit.")),
  ("Virginia", dict(slug="virginia", code="Va. Code", site="law.lis.virginia.gov", kicker="Initial state investigation",
   h1="Virginia Laws: What's on the Books and What Courts Struck Down",
   official=[("Code of Virginia", "Virginia Division of Legislative Services", "https://law.lis.virginia.gov/vacode/"),
             ("Constitution of Virginia", "Virginia Division of Legislative Services", "https://law.lis.virginia.gov/constitution/"),
             ("Supreme Court of Virginia", "Virginia's Judicial System", "https://www.vacourts.gov/courts/scv/home"),
             ("Fourth Circuit opinions (Virginia is in the Fourth Circuit)", "U.S. Court of Appeals for the Fourth Circuit", "https://www.ca4.uscourts.gov/opinions")],
   law_word="Virginia statutes and constitutional provisions",
   explain="There is no official count of Virginia laws. Virginia statutes are collected in the Code of Virginia, organized into titles, chapters and sections (for example Va. Code section 18.2-423), alongside the Constitution of Virginia. Sections are added, amended, renumbered and repealed by acts of the General Assembly. Federal cases about Virginia law go to the U.S. Court of Appeals for the Fourth Circuit.")),
  ("West Virginia", dict(slug="west-virginia", code="W. Va. Code", site="code.wvlegislature.gov", kicker="Initial state investigation",
   h1="West Virginia Laws: What's on the Books and What Courts Struck Down",
   official=[("West Virginia Code", "West Virginia Legislature", "https://code.wvlegislature.gov/"),
             ("Constitution of West Virginia", "West Virginia Legislature", "https://www.wvlegislature.gov/WVCODE/WV_CON.cfm"),
             ("Supreme Court of Appeals of West Virginia opinions", "West Virginia Judiciary", "https://www.courtswv.gov/appellate-courts/supreme-court-of-appeals/opinions"),
             ("Fourth Circuit opinions (West Virginia is in the Fourth Circuit)", "U.S. Court of Appeals for the Fourth Circuit", "https://www.ca4.uscourts.gov/opinions")],
   law_word="West Virginia statutes and constitutional provisions",
   explain="There is no official count of West Virginia laws. West Virginia statutes are collected in the West Virginia Code, organized into chapters, articles and sections (for example W. Va. Code section 48-2-104), alongside the Constitution of West Virginia. Sections are added, amended, renumbered and repealed by acts of the Legislature. Federal cases about West Virginia law go to the U.S. Court of Appeals for the Fourth Circuit.")),
])
def official_list(st):
    return '<ul class="sources">' + "".join('<li><a href="%s">%s<small>%s</small></a></li>' % (e(u), e(t), e(s)) for t, s, u in STATE_INFO[st]["official"]) + "</ul>"

NAV = [("states", "states/index.html", "States"), ("graveyard", "graveyard/index.html", "Graveyard"),
       ("methodology", "methodology/index.html", "Methodology"), ("sources", "sources/index.html", "Sources"),
       ("about", "about/index.html", "About")]
STATE_KEYS = set(i["slug"] for i in STATE_INFO.values())

# Homepage JSON-LD (structured data), added 2026-12-21 for AEO
HOME_LD = '''<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "WebSite",
      "@id": "https://zombielaws.org/#website",
      "name": "ZombieLaws.org",
      "alternateName": "The National Legal Transparency Project",
      "url": "https://zombielaws.org/",
      "description": "Dead laws. Live consequences. Investigating the difference between written law and enforceable law across all 50 states.",
      "inLanguage": "en"
    },
    {
      "@type": "Dataset",
      "@id": "https://zombielaws.org/#dataset",
      "name": "ZombieLaws.org court-ruling records",
      "description": "Records of laws that courts struck down, partly struck down or blocked, checked against court opinions and orders, including laws whose invalidated wording is still published in official state text.",
      "url": "https://zombielaws.org/",
      "isPartOf": {
        "@id": "https://zombielaws.org/#website"
      },
      "spatialCoverage": "United States",
      "distribution": [
        {
          "@type": "DataDownload",
          "encodingFormat": "text/csv",
          "contentUrl": "https://zombielaws.org/data/cases.csv"
        },
        {
          "@type": "DataDownload",
          "encodingFormat": "application/json",
          "contentUrl": "https://zombielaws.org/data/cases.json"
        }
      ]
    }
  ]
}
</script>
'''

def page(path, key, title, desc, body, js=False):
    depth = path.count("/")
    page_url = SITE + (path[: -len("index.html")] if path.endswith("index.html") else path)
    root = "../" * depth
    cur = "states" if key in STATE_KEYS else key
    groups = '<ul>' + "".join('<li><a href="%s%s"%s>%s</a></li>' % (root, href, ' aria-current="page"' if k == cur else "", label) for k, href, label in NAV) + '</ul>'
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
{(HOME_LD if path == "index.html" else "")}<link rel="stylesheet" href="{root}assets/zombielaws.css">
</head>
<body id="top" tabindex="-1">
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
<p class="meta foot-credit">Built by <a href="https://azbotsmith.com">AZ Botsmith</a></p>
</div>
</footer>
<a href="#top" class="to-top"><span aria-hidden="true">↑</span><span class="sr">Back to top</span></a>
<script src="{root}assets/zl-top.js"></script>
{('<script src="' + root + 'assets/zl.js"></script>') if js else ''}
{('<script src="' + root + 'assets/zl-filter.js"></script>') if path in ("index.html", "states/index.html") else ''}
{('<script src="' + root + 'assets/zl-graveyard.js"></script>') if path == "graveyard/index.html" else ''}
</body>
</html>
'''
    full = os.path.join(HERE, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(doc)


def card(r, show_state=False):
    cls = CLS.get(r["outcome_category"], "other")
    dl = []
    def row(k, v, raw=False):
        if v: dl.append("<dt>%s</dt><dd>%s</dd>" % (k, v if raw else e(v)))
    link = lambda u: '<a href="%s">%s</a>' % (e(u), e(u))
    row("Record ID", r["record_id"])
    if show_state: row("State", r["state"])
    row("Enacted", r["law_year"]); row("Case", r["case_name"]); row("Court", r["court"]); row("Decided", r["decision_date"])
    row("Judicial outcome", r["judicial_outcome"]); row("Statutory status", r["statutory_status"]); row("Enforcement status", r["enforcement_status"])
    row("Legal topic", r["legal_topic"]); row("Scope of ruling", r["scope_of_ruling"])
    row("Graveyard class", r["_g"]); row("Last verified", r["last_verified"])
    if r["official_text_link"]: row("Official text", link(r["official_text_link"]), True)
    row("Source", link(r["source_url"]), True); row("Notes", r["notes"])
    permalink = '<p class="more"><a href="../../records/%s/index.html">Permanent record page<span class="sr"> for %s</span></a></p>' % (e(r["record_id"].lower()), e(r["record_id"]))
    text = " ".join(v for k, v in r.items() if not k.startswith("_")).lower()
    return ('<li class="card" id="%s" data-court="%s" data-outcome="%s" data-year="%s" data-text="%s">'
            '<span class="stamp %s">%s</span><h3>%s</h3><p>%s</p><dl>%s</li>') % (
        e(r["record_id"].lower()), e(r["court"]), e(r["outcome_category"]), e(r["decision_year"]), e(text),
        cls, e(r["outcome_category"]), e(r["law"]), e(r["summary"]), "".join(dl) + "</dl>" + permalink)

def cards(rs): return '<ul id="list" class="cards">' + "".join(card(r) for r in rs) + "</ul>"
AZ = "states/arizona/index.html"; NVP = "states/nevada/index.html"; FLP = "states/florida/index.html"; CAP = "states/california/index.html"; WAP = "states/washington/index.html"; IDP = "states/idaho/index.html"; MTP = "states/montana/index.html"; WYP = "states/wyoming/index.html"; AKP = "states/alaska/index.html"; HIP = "states/hawaii/index.html"; TXP = "states/texas/index.html"; OKP = "states/oklahoma/index.html"; KSP = "states/kansas/index.html"; SDP = "states/south-dakota/index.html"; NEP = "states/nebraska/index.html"; NDP = "states/north-dakota/index.html"; MNP = "states/minnesota/index.html"; IAP = "states/iowa/index.html"; MOP = "states/missouri/index.html"; WIP = "states/wisconsin/index.html"; ILP = "states/illinois/index.html"; MIP = "states/michigan/index.html"; INP = "states/indiana/index.html"; KYP = "states/kentucky/index.html"; OHP = "states/ohio/index.html"
n_live = len(STATE_INFO)


# ================= SUMMARY TABLE, FILTER, SAMPLES, LABELS (home and states directory)
COVER = "The counts below are the records the first-pass sweep found and verified. They are not the number of such laws in each state. Every state is preliminary until a second pass against the Congressional Research Service table of laws held unconstitutional."
def state_counts(st):
    rs = by_state[st]; gc = Counter(r["_g"] for r in rs)
    return len(rs), gc["Zombie"], gc["Partial zombie"]
def num(n):
    return str(n)
def summary_table(prefix, full):
    rows_h = ""; tot = [0, 0, 0]
    names = [x.replace("-", " ") for x in STATES] if full else list(STATE_INFO)
    for nm in names:
        if nm in STATE_INFO:
            c = state_counts(nm); tot = [a + b for a, b in zip(tot, c)]
            href = ("" if prefix == "states" else "states/") + STATE_INFO[nm]["slug"] + "/index.html"
            if prefix == "states": href = STATE_INFO[nm]["slug"] + "/index.html"
            rows_h += ('<tr data-name="%s"><th scope="row"><a href="%s">%s</a></th><td>%s</td><td>%s</td><td>%s</td></tr>'
                       % (e(nm.lower()), href, e(nm), c[0], num(c[1]), num(c[2])))
        else:
            note = "Not started" + ("<br>(proposed phase 2)" if nm.replace(" ", "-") in SW else "")
            rows_h += ('<tr class="todo" data-name="%s"><th scope="row">%s</th><td colspan="3">%s</td></tr>' % (e(nm.lower()), e(nm), note))
    cap = ("All 50 states: records, Zombies and Partial zombies for each state with an investigation" if full
           else "Records, Zombies and Partial zombies for each state investigated so far")
    foot = ('<tr class="total"><th scope="row">Total (%d states)</th><td>%d</td><td>%d</td><td>%d</td></tr>' % (len(STATE_INFO), tot[0], tot[1], tot[2]))
    return ('<div class="tscroll" role="region" aria-labelledby="%s-cap" tabindex="0"><table class="sumtab" id="%s-table"><caption id="%s-cap">%s</caption>'
            '<thead><tr><th scope="col">State</th><th scope="col">Records</th><th scope="col">Zombies</th><th scope="col">Partial zombies</th></tr></thead>'
            '<tbody>%s</tbody><tfoot>%s</tfoot></table></div>') % (prefix, prefix, prefix, cap, rows_h, foot)
def filter_box(prefix):
    return ('<div class="sfilter" id="%s-filter" hidden><label for="%s-q">Filter states by name</label>'
            '<input type="search" id="%s-q" autocomplete="off" aria-controls="%s-table" aria-describedby="%s-fcount">'
            '<p class="fcount" id="%s-fcount" role="status" aria-live="polite"></p></div>') % (prefix, prefix, prefix, prefix, prefix, prefix)
def printed_word(r):
    p = printed(r); return "Yes" if p == "yes" else "No" if p == "no" else "\u2014 (not confirmed)"
def sample_card(r, label):
    slug = STATE_INFO[r["state"]]["slug"]
    return ('<li class="sample"><p class="kicker">%s</p><h3>%s</h3><p>%s</p><dl>'
            '<dt>Statute</dt><dd>%s</dd>'
            '<dt>Still printed</dt><dd>%s</dd>'
            '<dt>Court ruling</dt><dd>%s: %s (%s)</dd>'
            '<dt>Decision date</dt><dd>%s</dd>'
            '<dt>Current status</dt><dd>%s</dd></dl>'
            '<p class="more"><a href="states/%s/index.html#%s">See this record on the %s page</a></p></li>') % (
        e(label), e(r["law"]), e(r["summary"]), e(r["law"]), e(printed_word(r)), e(r["court"]), e(r["case_name"]), e(r["outcome_category"]),
        e(r["decision_date"]), e(r["_g"] if r["_g"] == r["enforcement_status"] else r["_g"] + ". " + r["enforcement_status"]), slug, e(r["record_id"].lower()), e(r["state"]))
_az = [r for r in by_state["Arizona"] if r["_g"] == "Zombie"] or [r for r in by_state["Arizona"] if r["_g"] == "Partial zombie"] or by_state["Arizona"]
_recent = sorted(rows, key=lambda r: (r["decision_date"], r["record_id"]), reverse=True)
_recent = [r for r in _recent if r is not _az[0] and printed(r) in ("yes", "no") and r["_g"] != "Under review"]
assert _recent, "no recent ruling sample qualifies"
samples = sample_card(_az[0], "Arizona record: " + _az[0]["_g"]) + sample_card(_recent[0], "Most recent ruling in our records")
OUT_DEFS = [("Struck down", "a court held the law or provision invalid."),
            ("Partly struck down", "a court held part of the law invalid or unenforceable, or invalid in some uses, while other parts stood."),
            ("Blocked", "a court issued or upheld a preliminary injunction, or blocked the law for named plaintiffs. The final outcome may differ.")]
tax_out = "".join("<dt>%s</dt><dd>%s</dd>" % (e(a), e(b)) for a, b in OUT_DEFS)
tax_g = "".join("<dt>%s</dt><dd>%s</dd>" % (e(k), e(d)) for k, _, d in GCLASSES)

# ================= HOME
phases = '''<ul class="phases">
<li><b>Phase 1: Initial states</b><span class="tag live">Complete</span><br>Arizona (the pilot), Nevada, Florida, California, Washington, Idaho, Montana, Wyoming, Alaska, Hawaii, Texas, Oklahoma, Kansas, South Dakota, Nebraska, North Dakota, Minnesota, Iowa, Missouri, Wisconsin, Illinois, Michigan, Indiana, Kentucky, Ohio, Alabama, Arkansas, Colorado, Connecticut, Delaware, Georgia, Louisiana, Maine, Maryland, Massachusetts, Mississippi, New Hampshire, New Jersey, New Mexico, New York, North Carolina, Oregon, Pennsylvania, Rhode Island, South Carolina, Tennessee, Utah, Vermont, Virginia and West Virginia: set up the site, the research method, the outcome categories and the data structure.</li>
<li><b>Phase 2: Southwest</b><span class="tag live">Complete</span><br>New Mexico, Utah and Colorado are live. All 50 states now have investigations: 450 court rulings.</li>
<li><b>Phase 3: National</b><span class="tag live">Complete</span><br>The remaining states, using the same research framework. All 50 states are now live.</li>
<li><b>Phase 4: Continuous monitoring</b><span class="tag">Planned</span><br>Tracking amendments, repeals, court decisions and appeals that affect existing records.</li>
</ul>
<p class="meta">This rollout is a proposal, not a commitment. Source quality and research access may change the order.</p>
<h3>Coming</h3>
<ul>
<li><strong>Database</strong>: a searchable, nationwide record set. Not built yet; for now each state page has its own search and filters.</li>
<li><strong>Watch</strong>: pending appeals and legal changes. Not built yet.</li>
</ul>'''
nA, nN, nF, nC, nW, nI, nM, nY, nK, nH, nT, nO, nKS, nSD, nNE, nND, nMN, nIA, nMO, nWI, nIL, nMI, nIN, nKY, nOH, nNM_, nNY_, nNC_, nO_, nP_, nRI_, nSC_, nT_, nU_, nV_, nV_, nWV_ = len(by_state["Arizona"]), len(by_state["Nevada"]), len(by_state["Florida"]), len(by_state["California"]), len(by_state["Washington"]), len(by_state["Idaho"]), len(by_state["Montana"]), len(by_state["Wyoming"]), len(by_state["Alaska"]), len(by_state["Hawaii"]), len(by_state["Texas"]), len(by_state["Oklahoma"]), len(by_state["Kansas"]), len(by_state["South Dakota"]), len(by_state["Nebraska"]), len(by_state["North Dakota"]), len(by_state["Minnesota"]), len(by_state["Iowa"]), len(by_state["Missouri"]), len(by_state["Wisconsin"]), len(by_state["Illinois"]), len(by_state["Michigan"]), len(by_state["Indiana"]), len(by_state["Kentucky"]), len(by_state["Ohio"]), len(by_state["New Mexico"]), len(by_state["New York"]), len(by_state["North Carolina"]), len(by_state["Oregon"]), len(by_state["Pennsylvania"]), len(by_state["Rhode Island"]), len(by_state["South Carolina"]), len(by_state["Tennessee"]), len(by_state["Utah"]), len(by_state["Vermont"]), len(by_state["Virginia"]), len(by_state["West Virginia"])
home = f'''<div class="hero">
<div class="wrap">
<p class="brandline">ZombieLaws.org</p>
<p class="kicker">The National Legal Transparency Project</p>
<h1 class="big">Dead laws. Live consequences.</h1>
<p class="lede">Written law is not always enforceable law. Investigating the difference between written law and enforceable law across all 50 states.</p>
<div class="actions">
<a class="btn primary" href="states/index.html">Browse the states</a>
<a class="btn ghost" href="methodology/index.html">How we verify</a>
</div>
<ul class="counters" aria-label="Project coverage">
<li><span class="n">50</span><span class="l">Target states</span></li>
<li><span class="n">{n_live:02d}</span><span class="l">Initial states</span></li>
<li><span class="n">{50 - n_live}</span><span class="l">Future states</span></li>
</ul>
</div>
</div>
<section aria-labelledby="h-pilot">
<div class="wrap">
<h2 id="h-pilot">Summary by state</h2>
<p class="meta coverage">The counts below are the records the first-pass sweep found and verified. They are not the number of such laws in each state. Every state is preliminary until a second pass against the Congressional Research Service table of laws held unconstitutional.</p>
{filter_box("home")}
{summary_table("home", False)}
<p class="meta" style="margin-top:12px">Statutes are organized differently in every state, so raw totals will not be compared across states until differences in organization and research coverage can be accounted for. <a href="states/index.html">See the full state directory</a>.</p>
<p class="slogan2" style="margin-top:22px">50 states. One public record at a time.</p>
</div>
</section>
<section aria-labelledby="h-samples">
<div class="wrap">
<h2 id="h-samples">Sample records</h2>
<ul class="samples">{samples}</ul>
</div>
</section>
<section aria-labelledby="h-labels">
<div class="wrap">
<h2 id="h-labels">What our labels mean</h2>
<div class="taxo">
<div><h3>Court outcome</h3><dl class="taxl">{tax_out}</dl></div>
<div><h3>Graveyard class</h3><dl class="taxl">{tax_g}</dl></div>
</div>
<p class="meta">Full definitions are on the <a href="methodology/index.html">methodology page</a> and the <a href="graveyard/index.html">Graveyard</a>.</p>
</div>
</section>
<section aria-label="About the project">
<div class="wrap cols">
<div>
<p>A law can stay printed in the statutes after a court has struck it down or blocked it. This project records which laws courts have ruled on, what the court decided, whether the wording is still published, and whether the restriction applies today, using primary sources. The mission: making the difference between written law and enforceable law visible to every American.</p>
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
page("index.html", "home", "ZombieLaws.org | The National Legal Transparency Project", "Dead laws. Live consequences. Investigating the difference between written law and enforceable law across all 50 states.", home, js=True)

# ================= STATES
STATES = "Alabama Alaska Arizona Arkansas California Colorado Connecticut Delaware Florida Georgia Hawaii Idaho Illinois Indiana Iowa Kansas Kentucky Louisiana Maine Maryland Massachusetts Michigan Minnesota Mississippi Missouri Montana Nebraska Nevada New-Hampshire New-Jersey New-Mexico New-York North-Carolina North-Dakota Ohio Oklahoma Oregon Pennsylvania Rhode-Island South-Carolina South-Dakota Tennessee Texas Utah Vermont Virginia Washington West-Virginia Wisconsin Wyoming".split()
assert len(STATES) == 50
SW = {"New-Mexico", "Utah", "Colorado"}
LIVE_NOTE = {"Arizona": "Live. Pilot investigation. %d records." % nA, "Nevada": "Live. Initial state investigation. %d records." % nN, "Florida": "Live. Initial state investigation. %d records." % nF, "California": "Live. Initial state investigation. %d records." % nC, "Washington": "Live. Initial state investigation. %d records." % nW, "Idaho": "Live. Initial state investigation. %d records." % nI, "Montana": "Live. Initial state investigation. %d records." % nM, "Wyoming": "Live. Initial state investigation. %d records." % nY, "Alaska": "Live. Initial state investigation. %d records." % nK, "Hawaii": "Live. Initial state investigation. %d records." % nH, "Texas": "Live. Initial state investigation. %d records." % nT, "Oklahoma": "Live. Initial state investigation. %d records." % nO, "Kansas": "Live. Initial state investigation. %d records." % nKS, "South Dakota": "Live. Initial state investigation. %d records." % nSD, "Nebraska": "Live. Initial state investigation. %d records." % nNE, "North Dakota": "Live. Initial state investigation. %d records." % nND, "Minnesota": "Live. Initial state investigation. %d records." % nMN, "Iowa": "Live. Initial state investigation. %d records." % nIA, "Missouri": "Live. Initial state investigation. %d records." % nMO, "Wisconsin": "Live. Initial state investigation. %d records." % nWI, "Illinois": "Live. Initial state investigation. %d records." % nIL, "Michigan": "Live. Initial state investigation. %d records." % nMI, "Indiana": "Live. Initial state investigation. %d records." % nIN, "Kentucky": "Live. Initial state investigation. %d records." % nKY, "Ohio": "Live. Initial state investigation. %d records." % nOH, "New Mexico": "Live. Initial state investigation. %d records." % nNM_, "New York": "Live. Initial state investigation. %d records." % nNY_, "North Carolina": "Live. Initial state investigation. %d records." % nNC_, "Oregon": "Live. Initial state investigation. %d records." % nO_, "Pennsylvania": "Live. Initial state investigation. %d records." % nP_, "Rhode Island": "Live. Initial state investigation. %d records." % nRI_, "South Carolina": "Live. Initial state investigation. %d records." % nSC_, "Tennessee": "Live. Initial state investigation. %d records." % nT_, "Utah": "Live. Initial state investigation. %d records." % nU_, "Vermont": "Live. Initial state investigation. %d records." % nV_, "Virginia": "Live. Initial state investigation. %d records." % nV_, "West Virginia": "Live. Initial state investigation. %d records." % nWV_}
body = f'''<div class="hero"><div class="wrap">
<p class="kicker">State directory</p>
<h1>States</h1>
<p class="lede">One investigation per state, built the same way. Arizona (the pilot), Nevada, Florida, California, Washington, Idaho, Montana, Wyoming, Alaska, Hawaii, Texas, Oklahoma, Kansas, South Dakota, Nebraska, North Dakota, Minnesota, Iowa, Missouri, Wisconsin, Illinois, Michigan, Indiana, Kentucky, Ohio, Alabama, Arkansas, Colorado, Connecticut, Delaware, Georgia, Louisiana, Maine, Maryland, Massachusetts, Mississippi, New Hampshire, New Jersey, New Mexico, New York, North Carolina, Oregon, Pennsylvania, Rhode Island, South Carolina, Tennessee, Utah, Vermont, Virginia and West Virginia are live. All 50 states are covered.</p>
</div></div>
<section aria-labelledby="h-dir">
<div class="wrap">
<h2 id="h-dir">All 50 states</h2>
<p class="meta coverage">{COVER}</p>
{filter_box("states")}
{summary_table("states", True)}
<p class="meta" style="margin-top:16px">Statutes are organized differently in every state, so raw totals will not be compared across states until differences in organization and research coverage can be accounted for. Proposed phase 2 states are a suggestion only.</p>
</div></section>
<section><div class="wrap">{NOTE}</div></section>'''
page("states/index.html", "states", "States | ZombieLaws.org", "Directory of the 50 states. Arizona, Nevada, Florida, California, Washington, Idaho, Montana, Wyoming, Alaska, Hawaii, Texas, Oklahoma, Kansas, South Dakota, Nebraska, North Dakota, Minnesota, Iowa, Missouri, Wisconsin, Illinois, Michigan, Indiana, Kentucky, Ohio, Alabama, Arkansas, Colorado, Connecticut, Delaware, Georgia, Louisiana, Maine, Maryland, Massachusetts, Mississippi, New Hampshire, New Jersey, New Mexico, New York, North Carolina, Oregon, Pennsylvania, Rhode Island, South Carolina, Tennessee, Utah, Vermont, Virginia and West Virginia are live; all 50 states are covered.", body, js=True)

# ================= STATE PAGES
def stat(n, label, detail):
    nn = '<span class="n">%s</span>' % n if n != "\u2014" else '<span class="n none" aria-hidden="true">\u2014</span><span class="sr">No verified figure yet.</span>'
    return '<li class="stat">%s<span class="l">%s</span><span class="d">%s</span></li>' % (nn, label, detail)
for st, info in STATE_INFO.items():
    rs = by_state[st]; n = len(rs); c = Counter(r["outcome_category"] for r in rs)
    pr = Counter(printed(r) for r in rs); en = Counter(r["enforcement_status"] for r in rs); gc = Counter(r["_g"] for r in rs)
    n_rev = en["Revived (later overturned)"]
    n_oth = c["Later reversed"] + c["Held inapplicable"]
    assert c["Struck down"] + c["Partly struck down"] + c["Blocked"] + n_oth == n, (st, dict(c))
    z = lambda v: str(v) if v else "\u2014"
    cover = "Together the outcome cards cover all %d records. Struck down: %s. Partly struck down: %s. Blocked: %s (shown in the note on the active enforcement restrictions card). Later reversed or held inapplicable: %s. The invalidated wording removed or replaced card counts statute-text status (Removed from code: %s), not court outcome, so it is not added to these." % (n, z(c["Struck down"]), z(c["Partly struck down"]), z(c["Blocked"]), z(n_oth), z(en["Removed from code"]))
    dash = "".join([
     stat("\u2014", "Statutory sections reviewed", "Not measured. No section-by-section review of the statutes has been done."),
     stat(str(c["Struck down"]), "Documented invalidated provisions", "Records in this list classed Struck down."),
     stat("\u2014", "Active enforcement restrictions", "%d records are classed Blocked as of their decision date. Whether each block still applies is not confirmed." % c["Blocked"] if c["Blocked"] else "No records classed Blocked. Not measured beyond this list."),
     stat(str(c["Partly struck down"]), "Partially invalidated provisions", "Records in this list classed Partly struck down."),
     stat(str(n_oth) if n_oth else "\u2014", "Later reversed or held inapplicable", "Records where a later court reversed the ruling (%d) or held the law inapplicable instead of invalid (%d). They are still counted in this list." % (c["Later reversed"], c["Held inapplicable"])),
     stat("\u2014", "Pending legal challenges", "Appeal status is not yet tracked for every record."),
     stat(str(en["Removed from code"]), "Invalidated wording removed or replaced", "Records whose enforcement status is Removed from code, checked against the official text on %s." % info["site"]),
    ])
    legend = "".join('<li><span class="lg %s">%s</span><span class="n">%d</span></li>' % (CLS.get(k, "other"), e(k), v) for k, v in c.most_common())
    enf_list = "".join('<li><span class="lg other">%s</span><span class="n">%d</span></li>' % (e(k), en[k]) for k in ENF if en[k])
    gl = "".join('<li><span class="lg g-%s">%s</span><span class="n">%d</span></li>' % (css, e(k), gc[k]) for k, css, _ in GCLASSES)
    slug = info["slug"]; code = info["code"]
    body = f'''<div class="hero"><div class="wrap">
<p class="kicker">{info["kicker"]}</p>
<h1>{info["h1"]}</h1>
<p class="lede">A sourced list of {n} {info["law_word"]} that courts struck down, blocked or held unconstitutional, in whole or in part, with links to the court opinions and the official text.</p>
<p class="meta">Last updated: {UPDATED}</p>
{NOTE}
</div></div>
<section aria-labelledby="h-dash"><div class="wrap">
<p class="kicker">State dashboard</p>
<h2 id="h-dash">{st} research dashboard</h2>
<ul class="dash">{dash}</ul>
<p class="meta" id="dash-sum">{cover}</p>
<p><strong>Figures populated only after verification.</strong> A dash means there is no verified figure yet. The counts above are records in this list, not statutory sections: one record can cover several sections.</p>
<div class="box" style="max-width:720px"><h3>Other counts from the verified data</h3>
<ul class="legend" aria-label="Records by judicial outcome">{legend}</ul>
<p class="meta" style="margin:8px 0 0">Statutory status at the {UPDATED} check on {info["site"]}: {pr["yes"]} still published, {pr["no"]} not published or replaced, {pr["unconfirmed"]} unconfirmed.</p>
<h3 style="margin-top:14px">Enforcement status</h3>
<ul class="legend" aria-label="Records by enforcement status">{enf_list}</ul>
<h3 style="margin-top:14px">Graveyard class</h3>
<ul class="legend" aria-label="Records by graveyard class">{gl}</ul>
<p class="meta" style="margin:8px 0 0">See <a href="../../methodology/index.html#zombie">what counts as a zombie law</a>.</p></div>
</div></section>
<section id="sources" aria-labelledby="h-sources"><div class="wrap">
<p class="kicker">Start with the official text</p>
<h2 id="h-sources">Official sources</h2>
{official_list(st)}
</div></section>
<section id="explain" aria-labelledby="h-explain"><div class="wrap">
<p class="kicker">Explainer</p>
<h2 id="h-explain">How this works</h2>
<p>{info["explain"]}</p>
<p>When a court strikes down or blocks a law, the text usually stays printed until the Legislature or voters repeal or change it. A struck-down law can't be enforced against the people the ruling covers, even though it may still appear in the official text. Some rulings block only part of a law, or only as applied to certain people, and some are later reversed on appeal.</p>
<p>Each entry links to a court opinion or order that was opened and checked. Details that could not be confirmed are marked "Unconfirmed" or left blank. See the <a href="../../methodology/index.html">methodology</a>.</p>
</div></section>
<section id="cases" aria-labelledby="h-cases"><div class="wrap">
<p class="kicker">Case files</p>
<h2 id="h-cases">Laws courts struck down, blocked or held unconstitutional</h2>
<p>Each entry links to its court opinion or order. Download the data for all states: <a href="../../data/cases.csv">CSV</a> or <a href="../../data/cases.json">JSON</a>.</p>
<div id="filters" class="filters" role="search" hidden>
<div><label for="q">Search</label><input id="q" type="search" placeholder="Law, case, topic, {code} section"></div>
<div><label for="court">Court</label><select id="court"><option value="">All courts</option></select></div>
<div><label for="outcome">Outcome</label><select id="outcome"><option value="">All outcomes</option></select></div>
<div><label for="year">Decision year</label><select id="year"><option value="">All years</option></select></div>
<div><button id="reset" type="button">Clear</button></div>
</div>
<p id="count" aria-live="polite"></p>
{cards(rs)}
</div></section>'''
    page("states/%s/index.html" % slug, slug, "%s | ZombieLaws.org: %s" % (st, info["h1"]),
         "%s statutes and constitutional provisions that courts struck down, blocked or held unconstitutional, with court opinions and official sources." % st, body, js=True)

# ================= GRAVEYARD DIRECTORY (searchable, every record) AND PERMANENT RECORD PAGES
GRANK = {k: i for i, (k, _, _) in enumerate(GCLASSES)}
SORDER = {st: i for i, st in enumerate(STATE_INFO)}
DASH = "\u2014"
def host(u): return urlparse(u).netloc.lower()
def dd_text(v):
    return e(v) if v and v != DASH else '\u2014<span class="sr"> not recorded</span>'
def search_blob(r):
    return " ".join([r["record_id"], r["state"], r["law"], r["summary"], r["case_name"], r["court"], r["outcome_category"], r["judicial_outcome"],
                     r["_g"], r["legal_topic"], r["scope_of_ruling"], r["exact_invalidated_wording"], r["decision_year"]]).lower()
def rec_item(r):
    css = GCSS[r["_g"]]; ocls = CLS.get(r["outcome_category"], "other")
    facts = [("Court", r["court"]), ("Case", r["case_name"]), ("Decided", r["decision_date"]), ("Judicial outcome", r["judicial_outcome"]),
             ("Legal topic", r["legal_topic"]), ("Scope of ruling", r["scope_of_ruling"]), ("Statutory status", r["statutory_status"]),
             ("Enforcement status", r["enforcement_status"]), ("Verification", r["verification_status"].capitalize())]
    dl = "".join("<dt>%s</dt><dd>%s</dd>" % (e(k), e(v)) for k, v in facts)
    href = "../records/%s/index.html" % r["record_id"].lower()
    return ('<li class="rec" id="%s" data-state="%s" data-class="%s" data-outcome="%s" data-topic="%s" data-scope="%s" data-text="%s">'
            '<details><summary><span class="rt">%s</span><span class="rm"><span class="rid">%s</span><span class="lg g-%s">%s</span>'
            '<span class="lg %s">%s</span><span>%s, %s</span></span></summary>'
            '<div class="rb"><p>%s</p><dl>%s</dl><p class="more"><a href="%s">Open the permanent record page<span class="sr"> for %s</span></a></p></div></details></li>') % (
        e(r["record_id"].lower()), e(r["state"]), e(r["_g"]), e(r["outcome_category"]), e(r["legal_topic"]), e(r["scope_of_ruling"]), e(search_blob(r)),
        e(r["law"]), e(r["record_id"]), css, e(r["_g"]), ocls, e(r["outcome_category"]), e(r["state"]), e(r["decision_year"]),
        e(r["summary"]), dl, href, e(r["record_id"]))
dir_rows = sorted(rows, key=lambda r: (GRANK[r["_g"]], SORDER[r["state"]], r["record_id"]))
glist_html = '<ul id="glist" class="glist">' + "".join(rec_item(r) for r in dir_rows) + "</ul>"
def opts(pairs): return "".join('<option value="%s">%s (%d)</option>' % (e(v), e(v), n) for v, n in pairs)
c_state = Counter(r["state"] for r in rows); c_topic = Counter(r["legal_topic"] for r in rows); c_scope = Counter(r["scope_of_ruling"] for r in rows)
opt_state = opts([(st, c_state[st]) for st in STATE_INFO])
opt_class = opts([(k, gcount[k]) for k, _, _ in GCLASSES])
opt_outcome = opts(sorted(cat.items(), key=lambda kv: -kv[1]))
opt_topic = opts([(t, c_topic[t]) for t in TOPICS if c_topic[t]])
opt_scope = opts([(s, c_scope[s]) for s, _ in SCOPES])
SCOPE_DEFS = "".join("<dt>%s</dt><dd>%s</dd>" % (e(k), e(d)) for k, d in SCOPES)
gdefs = "".join('<dt><span class="lg g-%s">%s</span> <span class="meta">(%d)</span></dt><dd>%s</dd>' % (c, e(k), gcount[k], e(d)) for k, c, d in GCLASSES)
gbody = f'''<div class="hero"><div class="wrap">
<p class="kicker">{len(STATE_INFO)} states researched so far</p>
<h1>Graveyard</h1>
<p class="lede">A directory of all {N} records. Search by law, case, court or wording, or filter by state, Graveyard class, court outcome, legal topic and scope of the ruling.</p>
<p class="meta">Open a row to read the summary and key facts, or open its permanent record page for every field. Most records are Under review because their later history has not been fully confirmed. A record moves only after the sources are checked.</p>
</div></div>
<section aria-labelledby="h-gdef"><div class="wrap">
<h2 id="h-gdef">How the classes are defined</h2>
<dl class="taxl">{gdefs}</dl>
<p class="meta">Classes describe the printed text and enforcement today, not court outcome. See <a href="../methodology/index.html#zombie">what counts as a zombie law</a>.</p>
<h3 style="margin-top:18px">Scope of ruling</h3>
<dl class="taxl">{SCOPE_DEFS}</dl>
</div></section>
<section id="directory" aria-labelledby="h-dir"><div class="wrap">
<h2 id="h-dir">Directory</h2>
<noscript><p class="meta">Search and filters need JavaScript. All {N} records are listed below, collapsed.</p></noscript>
<form id="gfilters" class="filters gfilters" role="search" aria-label="Search and filter the Graveyard" hidden>
<div class="gf-q"><label for="gq">Search</label><input id="gq" type="search" autocomplete="off" placeholder="Law, case, court, wording, record ID" aria-controls="glist"></div>
<div><label for="gstate">State</label><select id="gstate" aria-controls="glist"><option value="">All states</option>{opt_state}</select></div>
<div><label for="gclass">Graveyard class</label><select id="gclass" aria-controls="glist"><option value="">All classes</option>{opt_class}</select></div>
<div><label for="goutcome">Court outcome</label><select id="goutcome" aria-controls="glist"><option value="">All outcomes</option>{opt_outcome}</select></div>
<div><label for="gtopic">Legal topic</label><select id="gtopic" aria-controls="glist"><option value="">All topics</option>{opt_topic}</select></div>
<div><label for="gscope">Scope of ruling</label><select id="gscope" aria-controls="glist"><option value="">All scopes</option>{opt_scope}</select></div>
<div class="gf-actions"><button type="button" id="greset" class="gbtn">Clear</button><button type="button" id="gtoggle" class="gbtn" aria-pressed="false">Expand all</button></div>
</form>
<p id="gcount" role="status" aria-live="polite">{N} records listed.</p>
{glist_html}
</div></section>
<section><div class="wrap">{NOTE}</div></section>'''
page("graveyard/index.html", "graveyard", "Graveyard | ZombieLaws.org",
     "Searchable directory of %d court rulings against state laws, sorted into Zombie, Partial zombie, Under review, Buried and Revived, with filters for state, outcome, legal topic and scope." % N, gbody)

# ---- permanent record pages
GDEF = {k: d for k, _, d in GCLASSES}
VERIF_DEF = {"full": "Full: the court opinion and the current statute status were both checked, and no open question is noted for the record.",
             "partial": "Partial: the current statute status is unconfirmed, or the record notes a point that was not confirmed."}
LABELS = [("Record ID", "record_id"), ("State", "state"), ("Law", "law"), ("Year enacted", "law_year"), ("Court", "court"), ("Case", "case_name"),
          ("Decision date", "decision_date"), ("Date invalidated", "date_invalidated"), ("Court outcome", "outcome_category"),
          ("Judicial outcome", "judicial_outcome"), ("Scope of ruling", "scope_of_ruling"), ("Exact invalidated wording", "exact_invalidated_wording"),
          ("Legal topic", "legal_topic"), ("Statutory status", "statutory_status"), ("Enforcement status", "enforcement_status"),
          ("Graveyard class", "_g"), ("Date corrected", "date_corrected"), ("Verification status", "verification_status"), ("Last verified", "last_verified")]
for r in rows:
    rid = r["record_id"].lower(); css = GCSS[r["_g"]]; ocls = CLS.get(r["outcome_category"], "other"); slug = STATE_INFO[r["state"]]["slug"]
    dl = []
    for lab, k in LABELS:
        v = r[k].capitalize() if k == "verification_status" else r[k]
        dl.append("<dt>%s</dt><dd>%s</dd>" % (e(lab), dd_text(v)))
    links = []
    links.append('<li><a href="%s">Court opinion or order<small>%s</small></a></li>' % (e(r["source_url"]), e(host(r["source_url"]))))
    if r["official_text_link"]: links.append('<li><a href="%s">Official text<small>%s</small></a></li>' % (e(r["official_text_link"]), e(host(r["official_text_link"]))))
    hist = "".join("<li>%s</li>" % e(h) for h in r["revision_history"].split(" | "))
    desc = r["summary"] if len(r["summary"]) <= 155 else r["summary"][:152].rsplit(" ", 1)[0] + "..."
    body = f'''<div class="hero"><div class="wrap">
<p class="kicker">Record {e(r["record_id"])} &middot; {e(r["state"])}</p>
<h1 class="rec-title">{e(r["law"])}</h1>
<p class="lede">{e(r["summary"])}</p>
<p class="badges"><span class="lg g-{css}">{e(r["_g"])}</span> <span class="lg {ocls}">{e(r["outcome_category"])}</span></p>
{NOTE}
</div></div>
<section aria-labelledby="h-rec"><div class="wrap">
<h2 id="h-rec">Record details</h2>
<dl class="recdl">{"".join(dl)}</dl>
<h2 id="h-notes" style="margin-top:26px">Notes</h2>
<p>{dd_text(r["notes"])}</p>
</div></section>
<section aria-labelledby="h-links"><div class="wrap">
<h2 id="h-links">Opinion and statute links</h2>
<ul class="sources">{"".join(links)}</ul>
</div></section>
<section aria-labelledby="h-hist"><div class="wrap">
<h2 id="h-hist">Revision history</h2>
<ul class="hist">{hist}</ul>
</div></section>
<section aria-labelledby="h-def"><div class="wrap">
<h2 id="h-def">What &ldquo;{e(r["_g"])}&rdquo; means</h2>
<p>{e(GDEF[r["_g"]])}</p>
<p class="meta">{e(VERIF_DEF[r["verification_status"]])} See the <a href="../../methodology/index.html">methodology</a> and <a href="../../methodology/index.html#zombie">what counts as a zombie law</a>.</p>
<p class="actions" style="margin-top:18px"><a class="btn ghost" href="../../graveyard/index.html#{rid}">Back to the Graveyard</a> <a class="btn ghost" href="../../states/{slug}/index.html#{rid}">All {e(r["state"])} records</a></p>
</div></section>'''
    page("records/%s/index.html" % rid, "graveyard", "%s | %s | ZombieLaws.org" % (r["law"], r["record_id"]), desc, body)

# ================= METHODOLOGY
def per_state(fn):
    return " ".join("%s: %s." % (st, fn(rs)) for st, rs in by_state.items())
fields = [
 ("Unique ID", "A permanent identifier for each record.", per_state(lambda rs: "%d records (%s to %s)" % (len(rs), rs[0]["record_id"], rs[-1]["record_id"]))),
 ("Jurisdiction", "The state whose law is recorded.", "Present for all %d records; the ID prefix also shows the state." % N),
 ("Statute text or citation", "What the law is, by citation or text.", "A citation or description is given for every record. The statute text itself is not reproduced; the official text is linked where found."),
 ("Official source", "A link to the official printed text.", per_state(lambda rs: "%d of %d records link to the official text" % (sum(1 for r in rs if r["official_text_link"]), len(rs)))),
 ("Court decisions", "The court, case name, decision date and a link to the opinion or order.", "Present for all %d records." % N),
 ("Judicial outcome", "What the court decided, in plain words, plus an outcome category.", "Present for all %d records." % N),
 ("Statutory status", "Whether the affected wording is still published in the official text. Where possible the invalidated wording is compared with the current wording, not just the section number.", per_state(lambda rs: "%d still published, %d not published or replaced, %d unconfirmed" % tuple(Counter(printed(r) for r in rs)[k] for k in ("yes", "no", "unconfirmed")))),
 ("Enforcement status", "Whether the restriction applies today: Unenforceable (verified), Partly unenforceable, Revived (later overturned), Removed from code, or Under review.", per_state(lambda rs: ", ".join("%s %d" % (k, v) for k, v in Counter(r["enforcement_status"] for r in rs).most_common()))),
 ("Last verified", "The ISO date the record's sources were last opened and checked.", per_state(lambda rs: ", ".join(sorted(set(r["last_verified"] for r in rs))))),
 ("Legal topic", "The subject area of the law, from a fixed list.", "Present for all %d records." % N),
 ("Scope of ruling", "Whether the ruling covers the entire provision, a subsection or clause, or a specific application or words.", "Present for all %d records." % N),
 ("Date invalidated", "The date of the court decision that invalidated or blocked the law.", "Present for all %d records; it equals the decision date." % N),
 ("Date corrected", "The date the legislature repealed or amended the provision, where the record's statute history states it.", "Recorded for %d of %d records; the others are left blank (a dash) because no date was confirmed." % (sum(1 for r in rows if r["date_corrected"] != "\u2014"), N)),
 ("Exact invalidated wording", "The words a court held invalid, quoted from the opinion or the statute text.", "Recorded for %d of %d records; the others are left blank (a dash) until the wording is checked against the opinion." % (sum(1 for r in rows if r["exact_invalidated_wording"] != "\u2014"), N)),
 ("Verification status", "Full when the court opinion and the current statute status were both checked and no open question is noted; partial otherwise.", "Full %d, partial %d." % (sum(1 for r in rows if r["verification_status"] == "full"), sum(1 for r in rows if r["verification_status"] == "partial"))),
 ("Revision history", "A dated log of changes to the record.", "Present for all %d records." % N),
]
fl = "".join('<li><h3>%s</h3>%s<span class="st">Data so far: %s</span></li>' % (e(a), e(b), e(c)) for a, b, c in fields)
glist = "".join("<li><strong>%s:</strong> %s</li>" % (e(k), e(d)) for k, _, d in GCLASSES)
meth = f'''<div class="hero"><div class="wrap">
<p class="kicker">Research standard</p>
<h1>Methodology</h1>
<p class="lede">How records are chosen, what each record contains, and what the categories mean.</p>
</div></div>
<section><div class="wrap">
<h2>What this site measures</h2>
<p>The difference between written law and enforceable law: laws that are printed in the statutes, and what courts have decided about whether they can be enforced. It is not a collection of odd or funny laws, and it takes no side on whether a law or ruling was good or bad. Every topic is treated the same way, with neutral wording.</p>
</div></section>
<section id="zombie" aria-labelledby="h-zombie"><div class="wrap">
<h2 id="h-zombie">What counts as a zombie law</h2>
<p>A <strong>zombie law</strong> is wording that is still published in the official statutes or constitution after a court has held it invalid or unenforceable, where that ruling is final and has been checked: no later reversal, no pending appeal that could revive it, and no reliance on precedent that has since been overruled. If only part of the law is affected, it is a <strong>partial zombie</strong>. A law is not called a zombie just because a court once ruled against it; until the later history and the current wording are both confirmed, it stays <strong>Under review</strong>.</p>
<ul>{glist}</ul>
</div></section>
<section><div class="wrap">
<h2>How records are chosen and checked</h2>
<ul>
<li>A record is a state statute, constitutional provision or ballot-measure law that a court struck down, blocked or held unconstitutional, in whole or in part. Cases where no law was held invalid are left out.</li>
<li>Each record is tied to a court opinion or order that was opened and read. Court opinions are preferred; official government pages are used for the printed text.</li>
<li>If a detail could not be confirmed from a source that was opened, it is left blank or marked "Unconfirmed". A record that could not be verified from an opened source is not published.</li>
<li>Plain-English summaries were drafted with AI assistance, then checked against the court opinions and corrected. No fact is taken from an AI tool without a source.</li>
<li>There is no official count of any state's laws, so these lists are not complete counts of invalidated laws. They are the records verified so far.</li>
<li>Missouri Case.net (courts.mo.gov/casenet) returned HTTP 403 to the automated browser with a notice prohibiting automated access, so it was not used; later history for the Missouri circuit-court records was checked in Case.net docket printouts published by the Civil Rights Litigation Clearinghouse.</li>
</ul>
</div></section>
<section><div class="wrap">
<h2>Record standard</h2>
<p>Every record is meant to carry the fields below. The data is built once and filled in gradually, so this list also shows what the data has so far.</p>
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
<h2 style="margin-top:28px">Enforcement status</h2>
<ul>
<li><strong>Unenforceable (verified):</strong> the ruling is final and the later history, appeals and precedent were checked.</li>
<li><strong>Partly unenforceable:</strong> as above, for part of the law.</li>
<li><strong>Revived (later overturned):</strong> the ruling against the law was reversed or vacated.</li>
<li><strong>Removed from code:</strong> the invalidated wording is no longer in the official text.</li>
<li><strong>Under review:</strong> the default until the later history, appeals and any overruled precedent are confirmed.</li>
</ul>
<h2 style="margin-top:28px">Printed is not the same as enforceable</h2>
<p>A struck-down law can stay printed in the official statutes until it is repealed or amended, even though it can't be enforced against the people the ruling covers. "Statutory status" records what was found on the official legislature site at the {UPDATED} check. "Enforcement status" records what is known about whether the restriction applies today.</p>
<p>Raw totals will not be compared across states until differences in how statutes are organized, and in research coverage, can be accounted for.</p>
</div></section>
<section id="classification" aria-labelledby="h-class"><div class="wrap">
<h2 id="h-class">Classification fields</h2>
<ul>
<li><strong>Legal topic:</strong> each record carries one topic from a fixed list ({", ".join(TOPICS)}). It reflects the subject of the law and of the ruling; when a record touches more than one topic, the one most central to the ruling is used.</li>
<li><strong>Scope of ruling:</strong> {" ".join("<em>%s</em>: %s" % (e(k), e(d)) for k, d in SCOPES)}</li>
<li><strong>Verification status:</strong> full or partial, as defined above. Partial does not mean the ruling is in doubt; it means a point in the record, such as the current printed wording or later history, was not confirmed.</li>
<li>Each record has its own permanent page at <code>/records/</code> followed by its lower-case ID, showing every public field and its revision history. Internal working notes are not published.</li>
</ul>
</div></section>
<section><div class="wrap">{NOTE}</div></section>'''
page("methodology/index.html", "methodology", "Methodology | ZombieLaws.org", "How ZombieLaws.org chooses, checks and classifies records, what counts as a zombie law, and the record standard each entry follows.", meth)

# ================= SOURCES
def host(u): return urlparse(u).netloc.lower()
KIND = {"azleg.gov": "Official government site", "supremecourt.gov": "Official government site", "cdn.ca9.uscourts.gov": "Official government site", "azcourts.gov": "Official government site",
        "govinfo.gov": "Official government site", "ag.nv.gov": "Court opinion hosted by a government office", "leg.state.nv.us": "Official government site",
        "supreme.justia.com": "Court-opinion publisher", "law.justia.com": "Court-opinion publisher", "docs.justia.com": "Court-opinion publisher", "cases.justia.com": "Court-opinion publisher",
        "openjurist.org": "Court-opinion publisher", "law.resource.org": "Court-opinion publisher", "courtlistener.com": "Court-opinion publisher", "iowacourts.gov": "Official government site", "revisor.mo.gov": "Official government site", "docs.legis.wisconsin.gov": "Official government site", "www.ilga.gov": "Official government site", "www.legislature.mi.gov": "Official government site", "legislature.mi.gov": "Official government site", "iga.in.gov": "Official government site", "archive.iga.in.gov": "Official government site", "media.ca7.uscourts.gov": "Official government site", "apps.legislature.ky.gov": "Official government site", "legislature.ky.gov": "Official government site", "opinions.kycourts.net": "Official government site", "www.ag.ky.gov": "Official government site", "codes.ohio.gov": "Official government site", "www.supremecourt.ohio.gov": "Official government site", "www.opn.ca6.uscourts.gov": "Official government site", "www.courts.michigan.gov": "Official government site", "ilga.gov": "Official government site", "www.illinoiscourts.gov": "Official government site", "illinoiscourts.gov": "Official government site", "wicourts.gov": "Official government site", "www.wicourts.gov": "Official government site", "courts.mo.gov": "Official government site", "govinfo.gov": "Official government site", "law.justia.com": "Court-opinion publisher", "s3-us-west-2.amazonaws.com": "Court-opinion publisher", "scotusblog.com": "Court-opinion publisher", "legis.iowa.gov": "Official government site", "static.case.law": "Court-opinion archive (Caselaw Access Project)", "law.cornell.edu": "Court-opinion publisher", "storage.courtlistener.com": "Court-opinion publisher", "district-cases.net": "Court-opinion publisher",
        "www.aclu.org": "Court document hosted by another organization", "media.azpm.org": "Court document hosted by another organization",
        "www.govinfo.gov": "Official government site", "www.supremecourt.gov": "Official government site", "www.ca4.uscourts.gov": "Official government site", "www.sccourts.org": "Official government site", "legacy.utcourts.gov": "Official government site",
        "case-law.vlex.com": "Court-opinion publisher", "www.leagle.com": "Court-opinion publisher", "lambdalegal.org": "Court document hosted by another organization"}
srcsec = ""
for st, rs in by_state.items():
    hc = Counter(host(r["source_url"]) for r in rs)
    hrows = "".join("<li><strong>%s</strong>: %d record%s. <span class=\"meta\">%s</span></li>" % (e(h), c, "" if c == 1 else "s", e(KIND.get(h) or KIND.get(h.replace("www.", "")) or "Other")) for h, c in sorted(hc.items(), key=lambda x: (-x[1], x[0])))
    info = STATE_INFO[st]; n_off = sum(1 for r in rs if r["official_text_link"])
    srcsec += f'''<section><div class="wrap">
<h2>{st}: official sources</h2>
{official_list(st)}
<h3 style="margin-top:18px">Where the {len(rs)} {st} court sources are hosted</h3>
<ul>{hrows}</ul>
<p>The official printed text is linked on {n_off} of the {len(rs)} {st} records, from {info["site"]}.</p>
</div></section>'''
src = f'''<div class="hero"><div class="wrap">
<p class="kicker">Primary source directory</p>
<h1>Sources</h1>
<p class="lede">Where the law is printed, and where the court decisions come from.</p>
</div></div>
<section><div class="wrap">
<p>Each record links to the court opinion or order that was opened. Some official court sites are hard to link to directly, so many links go to publishers of court opinions; a few court documents are hosted by other organizations or government offices, and the document itself is the court's. Links were opened on {UPDATED}. Mesa publishes its code through Municode, linked from mesaaz.gov.</p>
</div></section>
{srcsec}
<section><div class="wrap">
<h2>Data</h2>
<p>All records are in one file: <a href="../data/cases.csv">cases.csv</a> or <a href="../data/cases.json">cases.json</a>.</p>
{NOTE}
</div></section>'''
page("sources/index.html", "sources", "Sources | ZombieLaws.org", "Official sources for Arizona, Nevada, Florida, California, Washington, Idaho, Montana, Wyoming, Alaska, Hawaii, Texas, Oklahoma, Kansas, South Dakota, Nebraska, North Dakota, Minnesota, Iowa, Missouri, Wisconsin, Illinois, Michigan, Indiana, Kentucky, Ohio, Alabama, Arkansas, Colorado, Connecticut, Delaware, Georgia, Louisiana, Maine, Maryland, Massachusetts, Mississippi, New Hampshire, New Jersey, New Mexico, New York, North Carolina, Oregon, Pennsylvania, Rhode Island, South Carolina, Tennessee, Utah, Vermont, Virginia and West Virginia law and the court sources behind each ZombieLaws.org record.", src)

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
<li>the record ID (for example ZL-AZ-001 or ZL-NV-001),</li>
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
<li>Statute text is checked on the official legislature sites: azleg.gov for Arizona, leg.state.nv.us for Nevada, leg.state.fl.us for Florida and leginfo.legislature.ca.gov for California, app.leg.wa.gov for Washington legislature.idaho.gov for Idaho and mca.legmt.gov for Montana, wyoleg.gov for Wyoming, akleg.gov for Alaska and lrb.hawaii.gov for the Hawaii Constitution (the Hawaii Revised Statutes site refused automated requests, so a Justia copy of the statutes was used for Hawaii and is marked as such in the records), and statutes.capitol.texas.gov for Texas (the older Revised Civil Statutes are not on that site) and oscn.net for Oklahoma (some individual section pages could not be located by the checker, so those sections were read through the OSCN section lists or a labelled Justia copy), and ksrevisor.gov and kslegislature.gov for Kansas, and sdlegislature.gov for South Dakota, and nebraskalegislature.gov for Nebraska, and ndlegis.gov for North Dakota, and revisor.mn.gov for Minnesota (the Minnesota Judicial Branch website, mncourts.gov, answered automated requests with an access-denied status, HTTP 403, so it was not used and court opinions were read on CourtListener), and legis.iowa.gov for Iowa (CourtListener answered automated requests with an HTTP 202 challenge page and Justia answered with HTTP 403, so neither was used for Iowa; Iowa Supreme Court opinions were read on the Iowa Judicial Branch site, iowacourts.gov, and in the Caselaw Access Project archive at static.case.law, and U.S. Supreme Court opinions were read on Cornell LII), and revisor.mo.gov for Missouri (CourtListener answered automated requests with an HTTP 202 challenge page and Justia answered with HTTP 403, so neither was used directly for Missouri; the Missouri Supreme Court opinion in Watts was read on the Missouri courts site, courts.mo.gov, and the Weinschenk opinion in the Caselaw Access Project archive at static.case.law; one other courts.mo.gov page returned a bot-check page, so no official-site copy of the 2020 Priorities USA opinion was found, and that opinion was read in the copy published by Justia through a general web reader; the circuit-court judgments in Barrier and State v. Florida were read in copies published by third parties and the federal order in Lawson v. Kelly on govinfo.gov, and U.S. Supreme Court opinions were read on Cornell LII. Missouri Case.net (courts.mo.gov/casenet) returned HTTP 403 to the automated browser with a notice prohibiting automated access, so it was not used.), and docs.legis.wisconsin.gov for Wisconsin (Wisconsin Supreme Court opinions were read on the court system site, wicourts.gov, the federal Wolf v. Walker decision on govinfo.gov, and the U.S. Supreme Court order list on supremecourt.gov; a Seventh Circuit opinion link returned an empty file, so the appellate affirmance is taken from the editorial note in the official Wisconsin Constitution), and ilga.gov for Illinois (Illinois Supreme Court opinions were read on the Illinois courts site, illinoiscourts.gov, except Best v. Taylor Machine Works, read in the Caselaw Access Project archive at static.case.law because no official-site copy was found, and U.S. Supreme Court opinions were read on Cornell LII; ilga.gov did not complete connections from the command-line tool, so its statute and Public Act pages were read through a general web reader), and legislature.mi.gov for Michigan (the Mothering Justice opinion was read on the Michigan courts site, courts.michigan.gov; the Blank, Boomer and Lockridge opinions were read in the Caselaw Access Project archive at static.case.law because no official-site copies were located; Obergefell was read in the U.S. Reports on govinfo.gov and Butler on Cornell LII), and iga.in.gov for Indiana (the Baskin and Doe opinions were read on the Seventh Circuit site, ca7.uscourts.gov; Communist Party of Indiana v. Whitcomb was read on Cornell LII; the 2013 enrolled acts were read in the Indiana General Assembly archives at archive.iga.in.gov), and apps.legislature.ky.gov for Kentucky (the ARKK, Bluegrass Trust and Cameron v. Johnson opinions were read on the Kentucky courts opinion site, opinions.kycourts.net; Bevin was read in the copy posted by the Kentucky Attorney General; the Foley and Musselman opinions were read in the Caselaw Access Project archive at static.case.law; Obergefell was read in the U.S. Reports on govinfo.gov), and codes.ohio.gov for Ohio, and nmonesource.com for New Mexico (nmonesource.com answered automated requests with HTTP 403, so the official New Mexico chapter PDFs were read from Internet Archive copies), and nysenate.gov for New York (nysenate.gov answered automated requests with HTTP 403, so New York section text was read through a general web reader and Internet Archive copies; some New York opinions were read on OpenJurist), and ncleg.gov for North Carolina (the official nccourts.gov opinion PDFs returned HTTP 403, so some North Carolina opinions were read on vLex and OpenJurist), and oregonlegislature.gov for Oregon, and palegis.us for Pennsylvania, and webserver.rilegislature.gov for Rhode Island, and scstatehouse.gov for South Carolina (one South Carolina court source, a consent decree, is linked from the copy posted by plaintiffs' counsel), and publications.tnsosfiles.com for the Tennessee Constitution (the official Tennessee Code is hosted on LexisNexis, which blocked automated access, so Tennessee statutory status was not confirmed and those records are marked unconfirmed), and le.utah.gov for Utah, and legislature.vermont.gov for Vermont, and law.lis.virginia.gov for Virginia, and code.wvlegislature.gov for West Virginia (CourtListener answered automated requests with an HTTP 202 challenge page and Justia answered with HTTP 403, so court opinions for these states were read in the Caselaw Access Project archive at static.case.law, on govinfo.gov, or on supremecourt.gov) (Ohio Supreme Court opinions were read on supremecourt.ohio.gov, except Morris v. Savoy and Johnson v. BP Chemicals, which were read in the Caselaw Access Project archive at static.case.law; U.S. Supreme Court opinions were read in the U.S. Reports on govinfo.gov; the Sixth Circuit opinion was read on opn.ca6.uscourts.gov) (for California, the Legislature's official bulk code data was used where the website did not respond to automated checks).</li>
<li>Plain-English summaries were drafted with AI assistance and checked against the opinions.</li>
<li>Records are kept in one file per state (cases.csv for Arizona, nevada-cases.csv for Nevada, florida-cases.csv for Florida, california-cases.csv for California, washington-cases.csv for Washington, idaho-cases.csv for Idaho, montana-cases.csv for Montana, wyoming-cases.csv for Wyoming, alaska-cases.csv for Alaska, hawaii-cases.csv for Hawaii, texas-cases.csv for Texas, oklahoma-cases.csv for Oklahoma, kansas-cases.csv for Kansas, south-dakota-cases.csv for South Dakota, nebraska-cases.csv for Nebraska, north-dakota-cases.csv for North Dakota, minnesota-cases.csv for Minnesota, iowa-cases.csv for Iowa, missouri-cases.csv for Missouri, wisconsin-cases.csv for Wisconsin, illinois-cases.csv for Illinois, michigan-cases.csv for Michigan, indiana-cases.csv for Indiana, kentucky-cases.csv for Kentucky, ohio-cases.csv for Ohio, alabama-cases.csv for Alabama, arkansas-cases.csv for Arkansas, colorado-cases.csv for Colorado, connecticut-cases.csv for Connecticut, delaware-cases.csv for Delaware, georgia-cases.csv for Georgia, louisiana-cases.csv for Louisiana, maine-cases.csv for Maine, maryland-cases.csv for Maryland, massachusetts-cases.csv for Massachusetts, mississippi-cases.csv for Mississippi, new-hampshire-cases.csv for New Hampshire, new-jersey-cases.csv for New Jersey, new-mexico-cases.csv for New Mexico, new-york-cases.csv for New York, north-carolina-cases.csv for North Carolina, oregon-cases.csv for Oregon, pennsylvania-cases.csv for Pennsylvania, rhode-island-cases.csv for Rhode Island, south-carolina-cases.csv for South Carolina, tennessee-cases.csv for Tennessee, utah-cases.csv for Utah, vermont-cases.csv for Vermont, virginia-cases.csv for Virginia, west-virginia-cases.csv for West Virginia), and the site pages and the combined <a href="../data/cases.csv">data download</a> are generated from them.</li>
<li>Corrections are published on the <a href="../corrections/index.html">corrections page</a>.</li>
</ul>
<h2 style="margin-top:28px">Legal entity status</h2>
<p>ZombieLaws.org is published by D.A. Williams, who also runs <a href="https://azbotsmith.com">AZ Botsmith</a> (azbotsmith.com). It does not present itself as a company, nonprofit, law firm or government body, and no separate legal entity is stated. It is not legal advice and does not create an attorney-client relationship.</p>
{NOTE}
</div></section>'''
page("about/index.html", "about", "About | ZombieLaws.org", "Methodology, data provenance and legal entity status for ZombieLaws.org, published by D.A. Williams.", about)
print("built", N, "records;", dict(Counter(r["state"] for r in rows)), dict(cat), "graveyard:", dict(gcount), "enforcement:", dict(Counter(r["enforcement_status"] for r in rows)), "printed:", dict(Counter(printed(r) for r in rows)))

# ================= ROBOTS AND SITEMAP
PAGES = ["index.html", "states/index.html"] + ["states/%s/index.html" % i["slug"] for i in STATE_INFO.values()] + \
        ["graveyard/index.html", "methodology/index.html", "sources/index.html", "corrections/index.html", "about/index.html"] + \
        ["records/%s/index.html" % r["record_id"].lower() for r in rows]
for pg_ in PAGES: assert os.path.exists(os.path.join(HERE, pg_)), pg_
open(os.path.join(HERE, "robots.txt"), "w", encoding="utf-8").write("User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\n" % SITE)
open(os.path.join(HERE, "sitemap.xml"), "w", encoding="utf-8").write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join("  <url><loc>%s</loc></url>\n" % (SITE + p_[: -len("index.html")]) for p_ in PAGES) + "</urlset>\n")
