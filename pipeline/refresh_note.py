"""Compare the new national totals with the last published ones.

Writes refresh_note.md (the pull request text) and adds a dated entry to
data/REFRESH_LOG.md. Run after build_record.py, before committing.
"""

import csv
import datetime
import io
import subprocess

NEW = "data/national/summary.csv"
LOG = "data/REFRESH_LOG.md"


def read(text):
    return {r["field"]: r for r in csv.DictReader(io.StringIO(text))}


def money(x):
    x = float(x)
    return f"${x / 1e9:.2f}B" if x >= 1e9 else f"${x / 1e6:.1f}M"


def main():
    try:
        old_text = subprocess.run(["git", "show", "HEAD:" + NEW], capture_output=True,
                                  text=True, check=True).stdout
    except subprocess.CalledProcessError:
        old_text = "field,companies,matched_dollars,employees_reported\n"
    old, new = read(old_text), read(open(NEW, encoding="utf-8").read())
    today = datetime.date.today().isoformat()
    lines = [f"## {today}", "", "| Field | Companies | Award dollars | People |", "|---|---|---|---|"]
    changed = False
    for field, r in new.items():
        o = old.get(field, {})
        cells = []
        for key, fmt in (("companies", lambda v: f"{int(v):,}"),
                         ("matched_dollars", money),
                         ("employees_reported", lambda v: f"{int(v):,}")):
            now = fmt(r[key])
            was = fmt(o[key]) if o.get(key) else None
            if was and was != now:
                changed = True
                cells.append(f"{now} (was {was})")
            else:
                cells.append(now)
        lines.append(f"| {field} | " + " | ".join(cells) + " |")
    # Awards by fiscal year, old and new, so a short or stale source file shows up at once.
    def by_year(text):
        out = {}
        for r in csv.DictReader(io.StringIO(text)):
            out[r["year"]] = out.get(r["year"], 0) + 1
        return out
    try:
        old_aw = subprocess.run(["git", "show", "HEAD:data/national/awards.csv"], capture_output=True,
                                text=True, check=True).stdout
    except subprocess.CalledProcessError:
        old_aw = "year\n"
    oy, ny = by_year(old_aw), by_year(open("data/national/awards.csv", encoding="utf-8").read())
    lines += ["", "| Fiscal year | Matched awards |", "|---|---|"]
    for y in sorted(set(oy) | set(ny)):
        a, b = oy.get(y, 0), ny.get(y, 0)
        lines.append(f"| {y} | {b:,}" + (f" (was {a:,})" if a != b else "") + " |")
    lines += ["", "Totals changed." if changed else "Totals unchanged. Award details may have changed.",
              "Source: SBIR.gov award file. SBIR.gov updates it monthly; we check it every week.", ""]
    entry = "\n".join(lines)
    with open("refresh_note.md", "w", encoding="utf-8") as f:
        f.write("Weekly refresh from the SBIR.gov award file. A person checks the figures before merging.\n\n" + entry)
    try:
        log = open(LOG, encoding="utf-8").read()
    except FileNotFoundError:
        log = "# Refresh log\n\nEvery weekly refresh that changed the record, newest first.\n\n"
    head, _, rest = log.partition("\n## ")
    log = head.rstrip() + "\n\n" + entry + ("\n## " + rest if rest else "")
    with open(LOG, "w", encoding="utf-8") as f:
        f.write(log)
    print(entry)


if __name__ == "__main__":
    main()
