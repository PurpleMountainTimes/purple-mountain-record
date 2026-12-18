"""Build the open record from the public SBIR.gov award file.

Usage:
    python pipeline/build_record.py award_data.csv --out data/output
    python pipeline/build_record.py award_data.csv --out data/output --state CO

Input: the award data CSV published at https://www.sbir.gov/data-resources
Output, in the --out folder:
    companies.csv  one row per company with at least one matched award
    awards.csv     one row per matched award
    summary.csv    companies, dollars and people employed for each field

Only public award fields are read. Contact names, emails and phone numbers
in the source file are never read or written.

Needs Python 3.9 or later. No other packages.
"""

import argparse
import csv
import os
import re
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fields import FIELDS, fields_for  # noqa: E402

# Column names in the SBIR.gov file, with the spellings we accept for each.
COLUMNS = {
    "company": ["Company", "Firm"],
    "title": ["Award Title", "Title"],
    "agency": ["Agency"],
    "phase": ["Phase"],
    "program": ["Program"],
    "year": ["Award Year", "Fiscal Year"],
    "amount": ["Award Amount", "Amount"],
    "uei": ["UEI"],
    "employees": ["Number Employees", "Number of Employees"],
    "website": ["Company Website", "Website"],
    "city": ["City"],
    "state": ["State"],
    "zip": ["Zip", "ZIP", "Zip Code"],
}

FIRST_YEAR = 2016
LAST_YEAR = 2025
# One company counts for at most this many people, so a few large
# firms do not swamp the total.
HEAD_CAP = 500


def resolve_columns(header):
    lookup = {h.strip().lower(): h for h in header}
    found, missing = {}, []
    for key, names in COLUMNS.items():
        match = next((lookup[n.lower()] for n in names if n.lower() in lookup), None)
        if match is None:
            missing.append(names[0])
        found[key] = match
    required = {"company", "title", "year", "amount", "state"}
    lost = [COLUMNS[k][0] for k in required if found[k] is None]
    if lost:
        sys.exit(
            "The input file is missing required columns: "
            + ", ".join(sorted(lost))
            + "\nColumns found: "
            + ", ".join(header)
        )
    return found


DASH_SPACED = re.compile(r"\s+[\u2013\u2014\u2212]\s+")
DASH_ANY = re.compile(r"[\u2010-\u2015\u2212]")


def plain(text):
    """Federal text uses typographic dashes. Swap them for plain punctuation."""
    text = DASH_SPACED.sub(", ", text or "")
    return DASH_ANY.sub("-", text)


STATES = {
    "ALABAMA": "AL", "ALASKA": "AK", "ARIZONA": "AZ", "ARKANSAS": "AR", "CALIFORNIA": "CA",
    "COLORADO": "CO", "CONNECTICUT": "CT", "DELAWARE": "DE", "DISTRICT OF COLUMBIA": "DC",
    "FLORIDA": "FL", "GEORGIA": "GA", "HAWAII": "HI", "IDAHO": "ID", "ILLINOIS": "IL",
    "INDIANA": "IN", "IOWA": "IA", "KANSAS": "KS", "KENTUCKY": "KY", "LOUISIANA": "LA",
    "MAINE": "ME", "MARYLAND": "MD", "MASSACHUSETTS": "MA", "MICHIGAN": "MI", "MINNESOTA": "MN",
    "MISSISSIPPI": "MS", "MISSOURI": "MO", "MONTANA": "MT", "NEBRASKA": "NE", "NEVADA": "NV",
    "NEW HAMPSHIRE": "NH", "NEW JERSEY": "NJ", "NEW MEXICO": "NM", "NEW YORK": "NY",
    "NORTH CAROLINA": "NC", "NORTH DAKOTA": "ND", "OHIO": "OH", "OKLAHOMA": "OK", "OREGON": "OR",
    "PENNSYLVANIA": "PA", "RHODE ISLAND": "RI", "SOUTH CAROLINA": "SC", "SOUTH DAKOTA": "SD",
    "TENNESSEE": "TN", "TEXAS": "TX", "UTAH": "UT", "VERMONT": "VT", "VIRGINIA": "VA",
    "WASHINGTON": "WA", "WEST VIRGINIA": "WV", "WISCONSIN": "WI", "WYOMING": "WY",
    "PUERTO RICO": "PR", "GUAM": "GU", "VIRGIN ISLANDS": "VI", "U.S. VIRGIN ISLANDS": "VI",
    "AMERICAN SAMOA": "AS", "NORTHERN MARIANA ISLANDS": "MP",
}


def state_code(text):
    """SBIR.gov files have used both full names and two-letter codes."""
    t = (text or "").strip().upper()
    return STATES.get(t, t)


def site(text):
    """Keep websites in one plain form: example.com/path."""
    t = (text or "").strip()
    t = re.sub(r"^[a-z]+://", "", t, flags=re.I)
    t = re.sub(r"^www\.", "", t, flags=re.I)
    return t.rstrip("/")


def to_number(text):
    text = (text or "").replace("$", "").replace(",", "").strip()
    try:
        return float(text)
    except ValueError:
        return 0.0


def to_int(text):
    return int(to_number(text))


def company_key(uei, name, state):
    """Use the federal UEI when present, otherwise name plus state."""
    if uei:
        return "uei:" + uei.strip().upper()
    return "name:" + " ".join(name.lower().split()) + "|" + state.upper()


def build(src, out_dir, state_filter=None, first_year=FIRST_YEAR, last_year=LAST_YEAR):
    companies = {}
    awards = []
    with open(src, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        col = resolve_columns(reader.fieldnames or [])

        def get(row, key):
            name = col.get(key)
            return plain((row.get(name) or "").strip()) if name else ""

        for row in reader:
            year = to_int(get(row, "year"))
            if year < first_year or (last_year and year > last_year):
                continue
            state = state_code(get(row, "state"))
            if state_filter and state != state_code(state_filter):
                continue
            hits = fields_for(get(row, "title"))
            if not hits:
                continue
            name = get(row, "company")
            uei = get(row, "uei")
            amount = to_number(get(row, "amount"))
            key = company_key(uei, name, state)
            c = companies.get(key)
            if c is None:
                c = companies[key] = {
                    "company": name,
                    "uei": uei,
                    "city": get(row, "city"),
                    "state": state,
                    "zip": get(row, "zip")[:5],
                    "website": site(get(row, "website")),
                    "employees": 0,
                    "awards": 0,
                    "dollars": 0.0,
                    "first_year": year,
                    "last_year": year,
                    "fields": set(),
                }
            c["awards"] += 1
            c["dollars"] += amount
            c["first_year"] = min(c["first_year"], year)
            c["last_year"] = max(c["last_year"], year)
            c["fields"].update(hits)
            # Employee counts are company-reported at award time. Keep the latest.
            emp = to_int(get(row, "employees"))
            if emp and year >= c.get("emp_year", 0):
                c["employees"], c["emp_year"] = min(emp, HEAD_CAP), year
            awards.append({
                "company": name,
                "uei": uei,
                "state": state,
                "year": year,
                "agency": get(row, "agency"),
                "program": get(row, "program"),
                "phase": get(row, "phase"),
                "amount": round(amount),
                "title": get(row, "title"),
                "fields": ";".join(hits),
            })

    os.makedirs(out_dir, exist_ok=True)

    rows = sorted(companies.values(), key=lambda c: (-c["dollars"], c["company"]))
    with open(os.path.join(out_dir, "companies.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["company", "uei", "city", "state", "website", "employees_reported",
                    "matched_awards", "matched_dollars", "first_year", "last_year", "fields", "zip"])
        for c in rows:
            w.writerow([c["company"], c["uei"], c["city"], c["state"], c["website"], c["employees"],
                        c["awards"], round(c["dollars"]), c["first_year"], c["last_year"],
                        ";".join(f for f in FIELDS if f in c["fields"]), c["zip"]])

    awards.sort(key=lambda a: (a["state"], a["company"], a["year"]))
    with open(os.path.join(out_dir, "awards.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(awards[0].keys()) if awards else ["company"])
        w.writeheader()
        w.writerows(awards)

    field_co = defaultdict(set)
    field_dollars = defaultdict(float)
    for a in awards:
        key = company_key(a["uei"], a["company"], a["state"])
        for fld in a["fields"].split(";"):
            field_co[fld].add(key)
            field_dollars[fld] += a["amount"]
    with open(os.path.join(out_dir, "summary.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["field", "companies", "matched_dollars", "employees_reported"])
        for fld in FIELDS:
            keys = field_co.get(fld, set())
            w.writerow([fld, len(keys), round(field_dollars.get(fld, 0)),
                        sum(companies[k]["employees"] for k in keys)])
        w.writerow(["All fields", len(companies), round(sum(c["dollars"] for c in companies.values())),
                    sum(c["employees"] for c in companies.values())])

    return len(companies), len(awards)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("source", help="SBIR.gov award data CSV")
    p.add_argument("--out", default="data/output", help="output folder")
    p.add_argument("--state", help="two-letter state code, for example CO")
    p.add_argument("--first-year", type=int, default=FIRST_YEAR)
    p.add_argument("--last-year", type=int, default=LAST_YEAR)
    args = p.parse_args()
    n_co, n_aw = build(args.source, args.out, args.state.upper() if args.state else None,
                       args.first_year, args.last_year)
    print(f"{n_co} companies and {n_aw} matched awards written to {args.out}")


if __name__ == "__main__":
    main()
