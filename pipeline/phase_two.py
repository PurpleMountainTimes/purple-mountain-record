"""How often does a company's first federal research award lead to a Phase II?

Usage: python pipeline/phase_two.py award_data.csv --out data/findings/phase_two.json

Definition
- A newcomer is a company whose first award of any kind in the whole SBIR.gov
  file (every topic, every year) was a Phase I.
- The newcomer's first year is that award's fiscal year, 2016 to 2022.
- It moved up if it won any Phase II, on any topic, in the first year or the
  three years after it. Every group gets the same amount of time.
- A newcomer is in a field if a first-year Phase I title matches that field.
- Companies are joined across years by UEI, by DUNS, and by name plus state.
"""
import argparse, csv, json, os, re, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_record import resolve_columns, state_code, to_int, to_number, plain
from fields import fields_for

FIRST, LAST, WINDOW = 2016, 2022, 3
SUFFIX = re.compile(r"\b(incorporated|inc|llc|corporation|corp|limited|ltd|company|co|lp|llp|pllc)\b")


def norm(s):
    return re.sub(r"[^a-z0-9]", "", SUFFIX.sub("", s.lower().replace(".", "")))


def main():
    p = argparse.ArgumentParser(); p.add_argument("src"); p.add_argument("--out", required=True)
    a = p.parse_args(); csv.field_size_limit(sys.maxsize)
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x

    rows = []
    with open(a.src, newline="", encoding="utf-8-sig", errors="replace") as f:
        r = csv.DictReader(f); col = resolve_columns(r.fieldnames or [])
        duns = next((c for c in r.fieldnames if c.strip().lower() == "duns"), None)
        for row in r:
            get = lambda k: (row.get(col[k]) or "").strip() if col.get(k) else ""
            year = to_int(get("year"))
            if not year or not get("company"):
                continue
            ids = ["n:" + norm(get("company")) + "|" + state_code(get("state"))]
            u = get("uei").upper()
            if len(u) == 12: ids.append("u:" + u)
            d = re.sub(r"\D", "", row.get(duns) or "") if duns else ""
            if len(d) == 9 and len(set(d)) > 1: ids.append("d:" + d)
            for i in ids[1:]: parent[find(i)] = find(ids[0])
            rows.append((ids[0], year, get("phase"), state_code(get("state")), to_number(get("amount")), plain(get("title"))))
    firms = defaultdict(list)
    for i, *rest in rows: firms[find(i)].append(rest)

    groups = defaultdict(lambda: [0, 0]); skipped = 0; dollars = [0.0, 0.0]
    for aw in firms.values():
        first = min(x[0] for x in aw)
        if not FIRST <= first <= LAST: continue
        start = [x for x in aw if x[0] == first and x[1].strip().lower() == "phase i"]
        if not start: skipped += 1; continue
        up = [x for x in aw if x[1].strip().lower().startswith("phase ii") and x[0] <= first + WINDOW]
        fields = set().union(*(fields_for(x[4]) for x in start))
        keys = [("all_topics", "all"), ("group", "our fields" if fields else "every other topic")]
        keys += [("field", f) for f in fields]
        if fields: keys += [("year", str(first)), ("state", start[0][2])]
        else: keys += [("other_year", str(first))]
        for k in keys:
            groups[k][0] += 1; groups[k][1] += bool(up)
    out = defaultdict(dict)
    for (g, k), (n, w) in sorted(groups.items()):
        out[g][k] = {"newcomers": n, "moved_up": w, "percent": round(100 * w / n, 1)}
    result = {"definition": __doc__.split("Definition\n")[1].strip(), "first_years": [FIRST, LAST], "window_years": WINDOW,
              "source": "SBIR.gov award file", "file_years": [min(x[1] for x in rows), max(x[1] for x in rows)],
              "file_awards": len(rows), "companies": len(firms), "started_above_phase_one": skipped, "results": out}
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    json.dump(result, open(a.out, "w"), indent=1); print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
