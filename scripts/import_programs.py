#!/usr/bin/env python3
"""Import programmes collected by hand or in a browser into data/programs.json.

    python3 scripts/import_programs.py data/inbox/programs.csv
    python3 scripts/import_programs.py data/inbox/list.txt --source mastersportal

For lists that no script can fetch: a portal that blocks scripts, a fair's
brochure, a spreadsheet you keep, a page read in the browser pane. Accepted:

  CSV with a header row using any of these columns:
      url,title,org,country,city,deadline,degree,languages,tuition,duration,field,summary
  Pipe-separated text, one programme per line:
      url|title|institution|city|country|deadline|summary
  JSON: a list of objects with the CSV field names, or {"programs": [...]}

url and title are required. Imported entries get the same prefilter score and
duplicate check as scanned ones. Nothing is fetched here: run
`python3 scripts/enrich.py` afterwards to read each programme page.
"""
import argparse
import csv
import io
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scan  # noqa: E402

COUNTRY_FIX = {"The Netherlands": "Netherlands", "UK": "United Kingdom", "USA": "United States", "US": "United States",
               "U.S.": "United States", "Deutschland": "Germany"}
FIELDS = ("url", "title", "org", "country", "city", "deadline", "degree", "languages", "tuition", "duration", "field", "summary")


def read(path):
    raw = Path(path).read_text(encoding="utf-8-sig").strip()
    if raw.startswith("{") or raw.startswith("["):
        data = json.loads(raw)
        return data.get("programs", []) if isinstance(data, dict) else data
    first = raw.splitlines()[0].lower() if raw else ""
    if "," in first and "url" in first and "title" in first:
        return list(csv.DictReader(io.StringIO(raw)))
    rows = []
    for line in raw.splitlines():
        parts = [p.strip() for p in line.strip().strip('"').split("|")]
        if len(parts) < 2 or not parts[0].startswith("http"):
            continue
        parts += [""] * (7 - len(parts))
        rows.append({"url": parts[0], "title": parts[1], "org": parts[2], "city": parts[3], "country": parts[4],
                     "deadline": parts[5], "summary": "|".join(parts[6:]).strip("|")})
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--source", default="import", help="label for where the list came from (default: import)")
    a = ap.parse_args()
    cfg = scan.load_config()
    store = scan.load_store()
    found, skipped = [], 0
    for row in read(a.file):
        row = {k: (row.get(k) or "").strip() for k in FIELDS}
        if not (row["url"].startswith("http") and row["title"]):
            skipped += 1
            continue
        found.append(scan.program(a.source, row["url"], row["title"], org=row["org"],
                                  country=COUNTRY_FIX.get(row["country"], row["country"]), city=row["city"],
                                  deadline=scan.parse_date(row["deadline"]), degree=row["degree"], languages=row["languages"],
                                  tuition=row["tuition"], duration=row["duration"], field=row["field"], summary=row["summary"]))
    new_ids = scan.merge(store, found, cfg)
    for p in store.values():
        scan.prefilter(p, cfg)
    scan.save_store(store)
    print(f"{len(new_ids)} new, {len(found) - len(new_ids)} already known or filtered out, {skipped} lines without url/title. "
          f"Store holds {len(store)} programmes.")
    for p in sorted((store[i] for i in new_ids), key=lambda p: -p["prefilter"])[:25]:
        print(f"{p['prefilter']:3d}  {p['id']}  {p['title'][:74]}")
        print(f"     {p['org'][:44]} | {p['country']} | deadline {p['deadline'] or '?'} {' '.join(p['flags'])}")
    if new_ids:
        print("\nNext: python3 scripts/enrich.py to read each programme page.")


if __name__ == "__main__":
    main()
