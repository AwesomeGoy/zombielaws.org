#!/usr/bin/env python3
"""Build site data from ../cases.csv (single source of truth)."""
import csv, json, os, shutil
here = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(here, "..", "cases.csv")
with open(src, newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
os.makedirs(os.path.join(here, "data"), exist_ok=True)
js = json.dumps(rows, ensure_ascii=False, indent=1)
open(os.path.join(here, "data", "cases.json"), "w", encoding="utf-8").write(js + "\n")
open(os.path.join(here, "data", "cases.js"), "w", encoding="utf-8").write("window.CASES = " + js + ";\n")
shutil.copyfile(src, os.path.join(here, "data", "cases.csv"))
print(len(rows), "rows")
