"""Download Duolingo's earnings 8-K exhibits (shareholder letters) from SEC EDGAR and convert them to text."""
import json, os, re, time, urllib.request
from bs4 import BeautifulSoup
CIK = 1562088
UA = os.environ.get("SEC_USER_AGENT", "Portfolio research contact@example.com")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        time.sleep(0.2)
        return r.read()


os.makedirs("raw/pr", exist_ok=True)
sub = json.loads(get(f"https://data.sec.gov/submissions/CIK{CIK:010d}.json"))["filings"]["recent"]
for i, form in enumerate(sub["form"]):
    if form != "8-K" or "2.02" not in sub["items"][i] or sub["filingDate"][i] < "2022-01-01":
        continue
    date, acc = sub["filingDate"][i], sub["accessionNumber"][i].replace("-", "")
    base = f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc}"
    for it in json.loads(get(f"{base}/index.json"))["directory"]["item"]:
        name = it["name"]
        if name.endswith(".htm") and not name.startswith(("duol-", "R")):
            html = get(f"{base}/{name}")
            text = re.sub(r"\s+", " ", BeautifulSoup(html, "lxml").get_text(" "))
            open(f"raw/pr/{date}__{name.replace('.htm', '.txt')}", "w").write(text)
print("done")
