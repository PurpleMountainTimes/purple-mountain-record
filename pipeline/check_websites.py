"""Visit every company website in the record and note where it now leads.

Usage:
    python pipeline/check_websites.py data/site/index.json --out data/site/website_checks.json

A website that now redirects to another company's domain often means the
company was bought, merged or renamed. A site that no longer answers can
mean it closed. These are flags for a person to check, not conclusions.
Standard library only.
"""

import argparse
import concurrent.futures as cf
import datetime
import json
import ssl
import urllib.error
import urllib.request
from urllib.parse import urlparse

UA = "PurpleMountainTimesBot/1.0 (+https://summitpurple.com; dispatch@themillikelvin.com)"
TWO_PART = {"co.uk", "com.au", "co.in", "co.jp", "com.br", "co.il"}


def base(host):
    host = (host or "").lower().split(":")[0]
    if host.startswith("www."):
        host = host[4:]
    parts = host.split(".")
    if len(parts) >= 3 and ".".join(parts[-2:]) in TWO_PART:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


def check(site):
    url = "https://" + site
    ctx = ssl.create_default_context()
    for attempt in (url, "http://" + site):
        try:
            req = urllib.request.Request(attempt, headers={"User-Agent": UA, "Accept": "text/html"})
            with urllib.request.urlopen(req, timeout=20, context=ctx) as r:
                final = r.geturl()
                return {"status": r.status, "final": final}
        except urllib.error.HTTPError as e:
            return {"status": e.code, "final": e.geturl() or attempt}
        except Exception as e:  # DNS, TLS, timeout
            err = type(e).__name__
            continue
    return {"status": 0, "final": "", "error": err}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("index")
    p.add_argument("--out", required=True)
    a = p.parse_args()
    idx = json.load(open(a.index, encoding="utf-8"))
    cols = idx["cols"]
    rows = [dict(zip(cols, r)) for r in idx["rows"] if dict(zip(cols, r)).get("website")]
    results = {}
    with cf.ThreadPoolExecutor(max_workers=32) as ex:
        futs = {ex.submit(check, r["website"]): r for r in rows}
        for f in cf.as_completed(futs):
            r = futs[f]
            res = f.result()
            listed, final = base(r["website"].split("/")[0]), base(urlparse(res["final"]).netloc)
            if res["status"] == 0:
                flag = "no answer"
            elif res["status"] in (401, 403, 429):
                flag = "blocked our check"
            elif res["status"] >= 400:
                flag = f"error {res['status']}"
            elif final and final != listed:
                flag = "redirects"
            else:
                flag = "ok"
            results[r["slug"]] = {"listed": r["website"], "final_domain": final or None,
                                  "status": res["status"], "flag": flag}
    today = datetime.date.today().isoformat()
    counts = {}
    for v in results.values():
        counts[v["flag"]] = counts.get(v["flag"], 0) + 1
    out = {"checked": today, "counts": counts, "sites": dict(sorted(results.items()))}
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=0)
    print(json.dumps(counts))
    red = [(k, v["listed"], v["final_domain"]) for k, v in results.items() if v["flag"] == "redirects"]
    print(f"{len(red)} websites now lead to another domain:")
    for k, l, fd in sorted(red):
        print(f"- {k}: {l} now goes to {fd}")


if __name__ == "__main__":
    main()
