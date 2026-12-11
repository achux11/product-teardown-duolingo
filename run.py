"""Rebuild the case study: download filings (first run), extract KPIs, run the analysis, charts and Excel model.
Set SEC_USER_AGENT="Your Name your@email" before downloading."""
import os, subprocess, sys
sys.path.insert(0, "case")
if not os.path.exists("raw/pr"):
    print("Download the 8-K shareholder letters first: python case/fetch.py")
from extract import extract
extract().drop(columns=["source", "current"]).to_csv("data/duolingo_kpis.csv", index=False)
import analysis, charts, excel  # noqa: E402,F401  (each module writes its outputs on import)
print("Wrote data/duolingo_kpis.csv, docs/img/*.png, outputs/Duolingo_Teardown_Model.xlsx")
