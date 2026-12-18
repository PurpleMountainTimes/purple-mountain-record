"""Turn the record into small JSON files a web page can load.

Usage:
    python pipeline/build_site_data.py data/national --out data/site

Reads companies.csv and awards.csv written by build_record.py and writes:
    index.json         one row per company, for search
    states/XX.json     every award for companies in that state, for company
                       and state pages
"""

import argparse
import datetime
import csv
import json
import os
import re
from collections import defaultdict

AGENCY_SHORT = {
    "Department of Defense": "Defense",
    "Department of Health and Human Services": "Health and Human Services",
    "National Aeronautics and Space Administration": "NASA",
    "National Science Foundation": "National Science Foundation",
    "Department of Energy": "Energy",
    "Department of Agriculture": "Agriculture",
    "Department of Commerce": "Commerce",
    "Department of Homeland Security": "Homeland Security",
    "Department of Transportation": "Transportation",
    "Department of Education": "Education",
    "Environmental Protection Agency": "EPA",
}


def slugify(text):
    text = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return text or "company"


def nice_city(city):
    city = (city or "").strip()
    return city.title() if city.isupper() or city.islower() else city


def company_key(uei, name, state):
    if uei:
        return "uei:" + uei.strip().upper()
    return "name:" + (name or "").strip().upper() + "|" + (state or "").strip().upper()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("src")
    p.add_argument("--out", required=True)
    a = p.parse_args()

    companies = list(csv.DictReader(open(os.path.join(a.src, "companies.csv"), encoding="utf-8")))
    awards = list(csv.DictReader(open(os.path.join(a.src, "awards.csv"), encoding="utf-8")))

    slugs, used = {}, set()
    for c in companies:
        base = slugify(c["company"]) + ("-" + c["state"].lower() if c["state"] else "")
        s, n = base, 2
        while s in used:
            s, n = f"{base}-{n}", n + 1
        used.add(s)
        slugs[company_key(c["uei"], c["company"], c["state"])] = s

    by_state = defaultdict(list)
    agencies = defaultdict(lambda: defaultdict(float))
    by_field = defaultdict(lambda: defaultdict(float))
    for w in awards:
        key = company_key(w["uei"], w["company"], w["state"])
        s = slugs.get(key)
        if not s:
            continue
        ag = AGENCY_SHORT.get(w["agency"], w["agency"])
        amt = round(float(w["amount"] or 0))
        agencies[s][ag] += amt
        for fld in (w["fields"] or "").split(";"):
            if fld:
                by_field[s][fld] += amt
        by_state[w["state"] or "XX"].append(
            [s, int(w["year"]), ag, w["program"], w["phase"], amt, w["title"], w["fields"]])

    cols = ["slug", "name", "city", "state", "fields", "awards", "dollars",
            "people", "first", "last", "website", "agency", "zip",
            "dollars_ai", "dollars_space", "dollars_quantum", "dollars_robotics"]
    rows = []
    for c in companies:
        s = slugs[company_key(c["uei"], c["company"], c["state"])]
        top = max(agencies[s].items(), key=lambda x: x[1])[0] if agencies[s] else ""
        rows.append([s, c["company"], nice_city(c["city"]), c["state"], c["fields"],
                     int(c["matched_awards"]), int(c["matched_dollars"]),
                     int(c["employees_reported"] or 0), int(c["first_year"]),
                     int(c["last_year"]), c["website"], top, c.get("zip", ""),
                     round(by_field[s]["AI"]), round(by_field[s]["Space"]),
                     round(by_field[s]["Quantum"]), round(by_field[s]["Robotics"])])
    rows.sort(key=lambda r: -r[6])

    os.makedirs(os.path.join(a.out, "states"), exist_ok=True)
    meta = {"source": "SBIR.gov award file, downloaded December 2026",
            "window": "fiscal 2016 to 2025", "companies": len(rows),
            "built": datetime.date.today().isoformat()}
    with open(os.path.join(a.out, "index.json"), "w", encoding="utf-8") as f:
        json.dump({"meta": meta, "cols": cols, "rows": rows}, f, ensure_ascii=False, separators=(",", ":"))
    acols = ["slug", "year", "agency", "program", "phase", "amount", "title", "fields"]
    for st, aw in by_state.items():
        aw.sort(key=lambda r: (r[0], -r[1]))
        with open(os.path.join(a.out, "states", st + ".json"), "w", encoding="utf-8") as f:
            json.dump({"meta": meta, "state": st, "cols": acols, "rows": aw}, f,
                      ensure_ascii=False, separators=(",", ":"))
    print(len(rows), "companies,", sum(len(v) for v in by_state.values()), "awards,",
          len(by_state), "state files")


if __name__ == "__main__":
    main()
