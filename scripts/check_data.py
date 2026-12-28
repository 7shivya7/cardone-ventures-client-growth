# Checks that the CSVs in data/ are complete and agree with each other
from project import read_csv

problems = []


def expect(ok, message):
    if not ok:
        problems.append(message)


results = read_csv("client_results.csv")
pages = {row["url"]: row["has_client_figures"] for row in read_csv("case_study_pages.csv")}
windows = read_csv("growth_windows.csv")
roles = read_csv("open_roles.csv")
tools = read_csv("job_tools.csv")

# The growth and margin sums use each client's first and last rows, so the order matters
years = {}
for row in results:
    years.setdefault(row["client"], []).append((int(row["year"]), row["status"]))
    expect(row["status"] in ("reported", "projected"), f"{row['client']}: unknown status {row['status']}")
    expect(int(row["revenue_usd"]) > 0, f"{row['client']} {row['year']}: revenue is not positive")
    expect(pages.get(row["source_url"]) == "yes", f"{row['client']}: source page is not listed as having figures")

for client, rows in years.items():
    order = [year for year, _ in rows]
    expect(order == sorted(set(order)), f"{client}: years are repeated or out of order")
    statuses = [status for _, status in rows]
    expect(statuses == sorted(statuses, reverse=True), f"{client}: a projection comes before a reported year")
    expect(statuses.count("reported") >= 2, f"{client}: needs two reported years to measure growth")

used = {row["source_url"] for row in results}
for url, has_figures in pages.items():
    expect(has_figures == "no" or url in used, f"{url}: has figures, but none are saved")

for row in windows:
    expect(row["client"] in years, f"{row['client']}: has a growth window but no results")

titles = {row["title"] for row in roles}
for row in roles:
    if row["pay_min_usd"] and row["pay_max_usd"]:
        expect(float(row["pay_min_usd"]) <= float(row["pay_max_usd"]), f"{row['title']}: pay range is backwards")
for row in tools:
    expect(row["role"] in titles, f"{row['role']}: names a tool but is not an open role")

if problems:
    raise SystemExit("\n".join(problems))
print(f"Data is consistent: {len(years)} clients, {len(pages)} pages, {len(roles)} roles.")
