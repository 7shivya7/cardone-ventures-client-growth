# Recalculates the headline numbers and the figures in the text from the CSVs in data/.
# Stops with an error if one doesn't match. Run it with: python3 scripts/check_results.py
import csv
from pathlib import Path
from statistics import median

DATA = Path(__file__).resolve().parent.parent / "data"
MARKETING = {"HubSpot", "Google Analytics", "Databox"}


def rows(name):
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def check(claim, actual, expected):
    print(f"{'ok ' if actual == expected else 'BAD'} {claim}: {actual}")
    if actual != expected:
        raise SystemExit(f"Expected {expected}")


reported, projected = {}, {}
for r in rows("client_results.csv"):
    value = (int(r["year"]), int(r["revenue_usd"]), int(r["profit_usd"]))
    if r["status"] == "projected":
        projected[r["client"]] = value
    else:
        reported.setdefault(r["client"], []).append(value)

first = {c: min(v) for c, v in reported.items()}
last = {c: max(v) for c, v in reported.items()}
margin = lambda v: v[2] / v[1] * 100
change = {c: margin(last[c]) - margin(first[c]) for c in reported}
growth = [(last[c][1] / first[c][1]) ** (1 / (last[c][0] - first[c][0])) - 1 for c in reported]
total = lambda values, i: sum(v[i] for v in values)

check("clients with published figures", len(reported), 12)
check("clients that grew revenue", sum(last[c][1] > first[c][1] for c in reported), 12)
check("clients with a higher margin", sum(d > 0 for d in change.values()), 6)
check("combined revenue, first year ($M)", round(total(first.values(), 1) / 1e6, 1), 47.5)
check("combined revenue, latest year ($M)", round(total(last.values(), 1) / 1e6, 1), 122.5)
check("combined revenue multiple", round(total(last.values(), 1) / total(first.values(), 1), 1), 2.6)
check("median revenue growth a year (%)", round(median(growth) * 100), 42)
check("median change in margin (points)", round(median(change.values()), 1), 0.1)
check("margin slipped, ending at a loss or under 3%", sum(change[c] < 0 and margin(last[c]) < 3 for c in reported), 3)

base = [last[c] for c in projected]
check("clients with a 2023 projection", len(projected), 11)
check("projected revenue rise (%)", round((total(projected.values(), 1) / total(base, 1) - 1) * 100), 27)
check("projected profit multiple", round(total(projected.values(), 2) / total(base, 2), 1), 2.6)
check("combined margin 2022 (%)", round(total(base, 2) / total(base, 1) * 100, 1), 7.6)
check("combined margin 2023 projected (%)", round(total(projected.values(), 2) / total(projected.values(), 1) * 100, 1), 15.7)
check("clients projected to raise margin", sum(margin(v) > margin(last[c]) for c, v in projected.items()), 10)

pages = rows("case_study_pages.csv")
check("case study pages", len(pages), 90)
check("pages with no client details", sum(p["has_client_figures"] == "no" for p in pages), 78)
check("different growth windows", len({r["published_growth_window"] for r in rows("growth_windows.csv")}), 5)

by_role = {}
for r in rows("job_tools.csv"):
    by_role.setdefault(r["role"], set()).add(r["tool"])
check("open roles", len(rows("open_roles.csv")), 16)
check("roles naming tools from both groups", sum(bool(t & MARKETING) and bool(t - MARKETING) for t in by_role.values()), 0)
print("Everything matches.")
