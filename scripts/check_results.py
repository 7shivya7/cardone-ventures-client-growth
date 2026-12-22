# Recalculates the headline numbers and the figures in the text from the CSVs in data/
from statistics import median

from project import read_csv


def check(claim, actual, expected):
    if actual != expected:
        raise SystemExit(f"{claim}: got {actual}, but the dashboard says {expected}")
    print(f"ok  {claim}: {actual}")


def margin(year):
    return year["profit"] / year["revenue"] * 100


def total(years):
    years = list(years)
    return {key: sum(y[key] for y in years) for key in ("revenue", "profit")}


def yearly_growth(first, latest):
    return ((latest["revenue"] / first["revenue"]) ** (1 / (latest["year"] - first["year"])) - 1) * 100


# Rows are in year order, so the first and last reported rows are the first and latest years
reported, projected = {}, {}
for row in read_csv("client_results.csv"):
    year = {"year": int(row["year"]), "revenue": int(row["revenue_usd"]), "profit": int(row["profit_usd"])}
    if row["status"] == "projected":
        projected[row["client"]] = year
    else:
        reported.setdefault(row["client"], []).append(year)

pairs = [(years[0], years[-1]) for years in reported.values()]
changes = [margin(latest) - margin(first) for first, latest in pairs]
before = sum(first["revenue"] for first, _ in pairs)
after = sum(latest["revenue"] for _, latest in pairs)

check("Clients with published figures", len(pairs), 12)
check("Clients that grew revenue", sum(latest["revenue"] > first["revenue"] for first, latest in pairs), 12)
check("Clients with a higher margin", sum(change > 0 for change in changes), 6)
check("Margin up by half a point or more", sum(change >= 0.5 for change in changes), 5)
check("Margin down by half a point or more", sum(change <= -0.5 for change in changes), 4)
check("Lower margin, ending under 3% or at a loss",
      sum(margin(latest) < margin(first) and margin(latest) < 3 for first, latest in pairs), 3)
check("Combined revenue in the first year, $M", round(before / 1e6, 1), 47.5)
check("Combined revenue in the latest year, $M", round(after / 1e6, 1), 122.5)
check("Combined revenue multiple", round(after / before, 1), 2.6)
check("Median revenue growth a year, %", round(median(yearly_growth(*pair) for pair in pairs)), 42)
check("Median change in margin, points", round(median(changes), 1), 0.1)

actual_2022 = total(reported[client][-1] for client in projected)
planned_2023 = total(projected.values())
check("Clients with a 2023 projection", len(projected), 11)
check("Projected revenue increase, %", round((planned_2023["revenue"] / actual_2022["revenue"] - 1) * 100), 27)
check("Projected profit multiple", round(planned_2023["profit"] / actual_2022["profit"], 1), 2.6)
check("Combined margin in 2022, %", round(margin(actual_2022), 1), 7.6)
check("Combined margin projected for 2023, %", round(margin(planned_2023), 1), 15.7)
check("Clients projected to raise margin",
      sum(margin(plan) > margin(reported[client][-1]) for client, plan in projected.items()), 10)

pages = read_csv("case_study_pages.csv")
check("Case study pages", len(pages), 90)
check("Pages with no client details", sum(page["has_client_figures"] == "no" for page in pages), 78)
check("Different growth windows", len({row["published_growth_window"] for row in read_csv("growth_windows.csv")}), 5)

teams_by_role = {}
for row in read_csv("job_tools.csv"):
    teams_by_role.setdefault(row["role"], set()).add(row["team"])
check("Open roles", len(read_csv("open_roles.csv")), 16)
check("Roles naming tools from both teams", sum(len(teams) > 1 for teams in teams_by_role.values()), 0)
print("Everything matches.")
