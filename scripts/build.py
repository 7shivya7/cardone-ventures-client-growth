# Reads the CSVs in data/, drops them into the template and writes index.html.
# Run it with: python3 scripts/build.py
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FINANCE_TOOLS = {"Excel", "SQL", "Python", "Power BI, Tableau or Looker", "NetSuite"}


def rows(name):
    with open(ROOT / "data" / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def clients():
    # group the rows by client; each year becomes [year, revenue, profit, is_projected]
    out = {}
    for r in rows("client_results.csv"):
        c = out.setdefault(r["client"], {"n": r["client"], "s": r["source_url"].rstrip("/").split("/")[-1], "y": []})
        c["y"].append([int(r["year"]), int(r["revenue_usd"]), int(r["profit_usd"]), int(r["status"] == "projected")])
    return list(out.values())


def tools():
    # count how many roles mention each tool; the last value picks the bar color
    count = {}
    for r in rows("job_tools.csv"):
        count[r["tool"]] = count.get(r["tool"], 0) + 1
    return [[t, n, int(t in FINANCE_TOOLS)] for t, n in count.items()]


html = (ROOT / "src" / "template.html").read_text(encoding="utf-8")
html = html.replace("/*DATA*/", json.dumps(clients())).replace("/*TOOLS*/", json.dumps(tools()))
# newline="\n" keeps the file identical on Windows, Mac and Linux
with open(ROOT / "index.html", "w", newline="\n", encoding="utf-8") as f:
    f.write(html)
print("Wrote index.html")
