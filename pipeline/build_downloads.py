"""One spreadsheet-ready CSV per state, for reporters.

Usage: python pipeline/build_downloads.py --site data/site --out data/site/downloads
Writes <STATE>-companies.csv, <STATE>-awards.csv and manifest.json.
"""
import argparse, csv, json, os


def safe(v):
    """Stop a spreadsheet from reading a cell as a formula."""
    return "'" + v if isinstance(v, str) and v[:1] in "=+-@\t\r" else v


def main():
    p = argparse.ArgumentParser(); p.add_argument("--site", required=True); p.add_argument("--out", required=True)
    a = p.parse_args(); os.makedirs(a.out, exist_ok=True)
    idx = json.load(open(os.path.join(a.site, "index.json"), encoding="utf-8"))
    co = [dict(zip(idx["cols"], r)) for r in idx["rows"]]; name = {c["slug"]: c["name"] for c in co}
    src = f"{idx['meta']['source']}, {idx['meta']['window']}"
    man = {"source": src, "built": idx["meta"]["built"], "states": {}}
    for st in sorted({c["state"] for c in co if c["state"]}):
        mine = sorted((c for c in co if c["state"] == st), key=lambda c: -c["dollars"])
        with open(os.path.join(a.out, f"{st}-companies.csv"), "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["company", "city", "state", "zip", "fields", "awards", "award_dollars", "people_company_reported", "first_award_year", "latest_award_year", "website_in_federal_file", "page", "source"])
            for c in mine:
                w.writerow([safe(x) for x in (c["name"], c["city"], st, c["zip"], c["fields"], c["awards"], round(c["dollars"]), c["people"] or "", c["first"], c["last"], c["website"], f"https://summitpurple.com/record/{c['slug']}/", src)])
        s = json.load(open(os.path.join(a.site, "states", f"{st}.json"), encoding="utf-8")); n = 0
        with open(os.path.join(a.out, f"{st}-awards.csv"), "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f); w.writerow(["company", "fiscal_year", "agency", "program", "phase", "amount", "title", "fields", "source"])
            for r in s["rows"]:
                d = dict(zip(s["cols"], r)); n += 1
                w.writerow([safe(x) for x in (name[d["slug"]], d["year"], d["agency"], d["program"], d["phase"], round(d["amount"]), d["title"], d["fields"], src)])
        assert n == sum(c["awards"] for c in mine), st
        man["states"][st] = {"companies": len(mine), "awards": n, "dollars": round(sum(c["dollars"] for c in mine))}
    json.dump(man, open(os.path.join(a.out, "manifest.json"), "w"), indent=1)
    print(len(man["states"]), sum(v["companies"] for v in man["states"].values()), sum(v["awards"] for v in man["states"].values()))


if __name__ == "__main__":
    main()
