"""Build a factual profile for every company, by fixed rules, from the record.

Usage: python pipeline/build_profiles.py --site data/site --out data/site/profiles

No sentence here is written by an AI model. Each one comes from the award rows.
Everything covers only awards in the four fields inside the record's window.
"""
import argparse, json, os, re, sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_desk import agency, money

# Broad plain-word subjects found in award titles. A label means the word is in a title.
TOPICS = [
    ("Satellites and spacecraft", r"satellite|cubesat|smallsat|spacecraft|space vehicle"),
    ("Moon and planets", r"lunar|\bmoon\b|\bmars\b|planetary|cislunar"),
    ("Machine learning", r"machine learning|deep learning|neural net|reinforcement learning|\bai/ml\b"),
    ("Computer vision", r"computer vision|machine vision|image recognition|object detection"),
    ("Language and speech", r"natural language|language model|speech|generative"),
    ("Health and medicine", r"medical|clinical|patient|surg|cancer|disease|diagnos|health|therap|biops"),
    ("Farming and food", r"agricultur|farm|crop|livestock|harvest|\bfood\b"),
    ("Energy and grid", r"energy|solar|batter|\bgrid\b|geotherm|wind turbine|power line"),
    ("Weather and environment", r"weather|climate|environment|wildfire|water quality|methane|emission"),
    ("Drones", r"\buas\b|\buav\b|\bsuas\b|unmanned a|drone"),
    ("Driverless vehicles", r"autonomous vehicle|self-driving|unmanned ground|autonomous driving"),
    ("Manufacturing", r"manufactur|3d print|additive|assembly"),
    ("Communications", r"communicat|antenna|wireless|\b5g\b|network"),
    ("Quantum computing", r"quantum comput|qubit|quantum processor"),
    ("Quantum sensing and timing", r"quantum sens|atomic clock|rydberg|magnetomet|atom interfer"),
    ("Chips and electronics", r"semiconductor|\bchip|microelectronic|integrated circuit|processor|photonic"),
    ("Education and training", r"education|training|learning tool|student|classroom"),
    ("Inspection and repair", r"inspect|maintenance|repair|non-?destructive"),
]
TOPICS = [(n, re.compile(p, re.I)) for n, p in TOPICS]


def plural(n, one, many=None):
    return f"{n:,} {one if n == 1 else many or one + 's'}"


def join(x):
    return x[0] if len(x) == 1 else ", ".join(x[:-1]) + " and " + x[-1]


def main():
    p = argparse.ArgumentParser(); p.add_argument("--site", required=True); p.add_argument("--out", required=True)
    a = p.parse_args(); os.makedirs(a.out, exist_ok=True)
    idx = json.load(open(os.path.join(a.site, "index.json"), encoding="utf-8"))
    co = {r[0]: dict(zip(idx["cols"], r)) for r in idx["rows"]}
    aw = defaultdict(list)
    for f in os.listdir(os.path.join(a.site, "states")):
        s = json.load(open(os.path.join(a.site, "states", f), encoding="utf-8"))
        for r in s["rows"]:
            d = dict(zip(s["cols"], r)); aw[d["slug"]].append(d)
    by_state, by_city = defaultdict(list), defaultdict(list)
    for c in co.values():
        by_state[c["state"]].append(c); by_city[(c["city"].lower(), c["state"])].append(c)
    rank = {}
    for st, L in by_state.items():
        for c in L: rank[c["slug"]] = 1 + sum(x["dollars"] > c["dollars"] for x in L)
    out = defaultdict(dict)
    for slug, c in co.items():
        rows = sorted(aw[slug], key=lambda r: (r["year"], -r["amount"])); 
        assert len(rows) == c["awards"], slug
        total = sum(r["amount"] for r in rows); is2 = lambda r: r["phase"].startswith("Phase II")
        years = sorted({r["year"] for r in rows}); p1 = [r for r in rows if not is2(r)]; p2 = [r for r in rows if is2(r)]
        ag = defaultdict(lambda: [0, 0.0])
        for r in rows: ag[r["agency"]][0] += 1; ag[r["agency"]][1] += r["amount"]
        ags = sorted(ag.items(), key=lambda x: -x[1][1]); big = max(rows, key=lambda r: r["amount"])
        fields = c["fields"].split(";"); text = []
        # {name} is filled in by the site, so masked records stay masked.
        s = f"The federal award file lists {{name}} in {c['city'].title() if c['city'].isupper() else c['city']}{', ' + c['state'] if c['state'] else ''}." if c["city"] else "{name} is in the federal award file."
        s += f" It has won {plural(c['awards'], 'federal research award')} in {join(fields)}, worth {money(total)}, "
        s += f"in fiscal {years[0]}." if len(years) == 1 else f"between fiscal {years[0]} and {years[-1]}."
        text.append(s)
        if p1 and p2:
            f1, f2 = p1[0]["year"], p2[0]["year"]
            t = f"That includes {plural(len(p1), 'Phase I award')} to test ideas and {plural(len(p2), 'larger Phase II award')} to build them."
            if f2 > f1: t += f" Its first Phase II came {plural(f2 - f1, 'year')} after its first Phase I in this record."
        elif p2: t = f"{'Its award is' if len(p2) == 1 else ('Both' if len(p2) == 2 else 'All ' + str(len(p2))) + ' awards are'} Phase II, the larger kind that pays to build an idea."
        else: t = f"{'Its award is' if len(p1) == 1 else ('Both' if len(p1) == 2 else 'All ' + str(len(p1))) + ' awards are'} Phase I, the first step, which pays to test an idea."
        text.append(t)
        if len(ags) == 1: t = f"All of the money came from {agency(ags[0][0])}."
        else: t = f"{agency(ags[0][0], True)} paid the most, {money(ags[0][1][1])} of {money(total)}. In all, {len(ags)} agencies funded its work."
        if len(rows) > 1: t += f" Its largest single award was {money(big['amount'])} in fiscal {big['year']}."
        text.append(t)
        n = len(by_state[c["state"]]); peers = [x for x in by_city[(c["city"].lower(), c["state"])] if x["slug"] != slug]
        t = ""
        if c["people"]: t = "It reported at least 500 people at work, the most the record counts for one company." if c["people"] >= 500 else f"It reported {plural(c['people'], 'person', 'people')} at work."
        if c["state"] and n > 1: t += f" By award money it is number {rank[slug]:,} of {n:,} companies the record lists in its state."
        if t: text.append(t.strip())
        fs = set(fields)
        sim = sorted((x for x in by_state[c["state"]] if x["slug"] != slug),
                     key=lambda x: (-(x["city"].lower() == c["city"].lower()), -len(fs & set(x["fields"].split(";"))) / len(fs | set(x["fields"].split(";"))), -x["dollars"]))[:6]
        yr = defaultdict(lambda: [0, 0.0])
        for r in rows: yr[r["year"]][0] += 1; yr[r["year"]][1] += r["amount"]
        out[c["state"] or "XX"][slug] = {
            "text": text, "topics": [k for k, rx in TOPICS if any(rx.search(r["title"]) for r in rows)][:5],
            "phase": [len(p1), len(p2)], "agencies": [[k, v[0], round(v[1])] for k, v in ags],
            "years": [[y, v[0], round(v[1])] for y, v in sorted(yr.items())],
            "rank": [rank[slug], n] if c["state"] else None, "city_peers": len(peers), "nearby": [x["slug"] for x in sim]}
    for st, d in out.items():
        json.dump({"meta": {"source": idx["meta"]["source"], "window": idx["meta"]["window"], "built": idx["meta"]["built"],
                   "method": "Written from the federal award file by fixed rules. Covers awards in AI, space, quantum and robotics only."},
                   "state": st, "profiles": d}, open(os.path.join(a.out, f"{st}.json"), "w", encoding="utf-8"), separators=(",", ":"), ensure_ascii=False)
    P = [x for d in out.values() for x in d.values()]
    print(len(P), "profiles;", sum(bool(x["topics"]) for x in P), "with a subject;", Counter(t for x in P for t in x["topics"]).most_common(20))


if __name__ == "__main__":
    main()
