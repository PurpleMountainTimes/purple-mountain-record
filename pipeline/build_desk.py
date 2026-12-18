"""Build Funding Desk files: a sourced story lead for every company,
plus a plain-language summary where one has been drafted.

Usage:
    python pipeline/build_desk.py --site data/site --summaries data/desk/summaries --out data/site/desk

Leads are written from the record by fixed rules, so every number in them
comes straight from SBIR.gov. Summaries are drafted by an AI model from award
titles and are labeled that way until an editor checks them.
"""

import argparse
import glob
import json
import os
import re
from collections import Counter, defaultdict

KEEP_UPPER = {"LLC", "USA", "US", "AI", "RF", "UAV", "UAS", "II", "III", "IV", "LP", "LLP",
              "PLLC", "NASA", "GPS", "3D", "IQ", "SBIR"}


def nice_name(name):
    if not name.isupper():
        return name
    out = []
    for w in name.split():
        core = re.sub(r"[^A-Z0-9]", "", w)
        keep = (core in KEEP_UPPER or any(ch.isdigit() for ch in core) or (len(core) <= 2 and len(w) <= 3)
                or re.fullmatch(r"([A-Z]\.)+,?", w) is not None)
        out.append(w if keep else w.capitalize())
    return " ".join(out)


AGENCY_PHRASE = {
    "Defense": "the Defense Department", "Energy": "the Energy Department",
    "Commerce": "the Commerce Department", "Agriculture": "the Agriculture Department",
    "Transportation": "the Transportation Department", "Education": "the Education Department",
    "National Science Foundation": "the National Science Foundation", "EPA": "the EPA",
}


def agency(a, start=False):
    t = AGENCY_PHRASE.get(a, a)
    return t[0].upper() + t[1:] if start else t


def money(x):
    if x >= 1e9:
        return f"${x / 1e9:.1f}B"
    if x >= 1e6:
        return f"${x / 1e6:.1f}M"
    return f"${round(x / 1e3)}K"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--site", required=True)
    p.add_argument("--summaries", required=True)
    p.add_argument("--out", required=True)
    a = p.parse_args()

    idx = json.load(open(os.path.join(a.site, "index.json"), encoding="utf-8"))
    cols = idx["cols"]
    companies = {r[0]: dict(zip(cols, r)) for r in idx["rows"]}

    summaries, methods = {}, {}
    for f in glob.glob(os.path.join(a.summaries, "*.json")):
        s = json.load(open(f, encoding="utf-8"))
        methods[s["state"]] = {"method": s["method"], "drafted": s.get("drafted"), "checked": s.get("checked")}
        summaries.update(s["summaries"])

    os.makedirs(a.out, exist_ok=True)
    count = 0
    for f in glob.glob(os.path.join(a.site, "states", "*.json")):
        st = json.load(open(f, encoding="utf-8"))
        acols = st["cols"]
        by_co = defaultdict(list)
        for r in st["rows"]:
            by_co[r[0]].append(dict(zip(acols, r)))
        rows = {}
        for slug, aw in by_co.items():
            c = companies.get(slug)
            if not c:
                continue
            aw.sort(key=lambda x: (-x["year"], -x["amount"]))
            latest = aw[0]
            paid = Counter()
            for x in aw:
                paid[x["agency"]] += x["amount"]
            top, top_amt = paid.most_common(1)[0]
            share = round(100 * top_amt / max(c["dollars"], 1))
            n = c["awards"]
            name = nice_name(c["name"])
            place = f" in {c['city']}" if c["city"] else ""
            lead = (f"{name}{place} has won {n} federal research award{'s' if n != 1 else ''} "
                    f"since fiscal {c['first']}, worth {money(c['dollars'])}. ")
            lead += (f"{agency(top, True)} paid {share}% of it. " if len(paid) > 1
                     else f"All of it came from {agency(top)}. ")
            lead += f"The latest, in fiscal {latest['year']}, is titled \"{latest['title']}\"."
            if c["people"]:
                lead += f" The company reported {c['people']:,} people at work."
            row = {"lead": lead}
            if slug in summaries:
                row["summary"] = summaries[slug]
            rows[slug] = row
            count += 1
        code = st["state"]
        meta = {"source": idx["meta"]["source"], "window": idx["meta"]["window"],
                "lead_method": "Written from the federal record by fixed rules. Every number is from SBIR.gov.",
                "summary": methods.get(code)}
        with open(os.path.join(a.out, f"{code}.json"), "w", encoding="utf-8") as fh:
            json.dump({"meta": meta, "state": code, "rows": rows}, fh, ensure_ascii=False, separators=(",", ":"))
    print(count, "leads,", sum(1 for s in summaries if s in companies), "summaries")


if __name__ == "__main__":
    main()
