# Combines the data with the page in src/ and writes index.html
import json
from collections import Counter

from project import ROOT, read_csv


def get_clients():
    clients = {}
    for row in read_csv("client_results.csv"):
        client = clients.setdefault(row["client"], {"name": row["client"], "url": row["source_url"], "years": []})
        client["years"].append({
            "year": int(row["year"]),
            "revenue": int(row["revenue_usd"]),
            "profit": int(row["profit_usd"]),
            "projected": row["status"] == "projected",
        })
    return list(clients.values())


def get_tools():
    counts = Counter((row["tool"], row["team"]) for row in read_csv("job_tools.csv"))
    return [{"name": tool, "team": team, "roles": roles} for (tool, team), roles in counts.items()]


def read_source(name):
    return (ROOT / "src" / name).read_text(encoding="utf-8").strip()


script = read_source("charts.js")
script = script.replace("/* CLIENTS */", json.dumps(get_clients()))
script = script.replace("/* TOOLS */", json.dumps(get_tools()))

page = read_source("template.html")
page = page.replace("/* STYLES */", read_source("style.css"))
page = page.replace("/* SCRIPT */", script)

# newline="\n" keeps the file identical on Windows, Mac and Linux
with open(ROOT / "index.html", "w", newline="\n", encoding="utf-8") as f:
    f.write(page + "\n")
print("Wrote index.html")
