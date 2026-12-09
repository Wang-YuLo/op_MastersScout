#!/usr/bin/env python3
"""Is the application round for the programmes you care about open, closed, or not open yet?

    python3 scripts/alive.py              # tracked applications in progress + scored programmes (fit >= 3.5)
    python3 scripts/alive.py --min-fit 3.0

Re-reads each programme page and reports: open (with days left), not open yet,
closed, deadline passed, or unreadable (the site needs a browser). Deadlines
found on the page are listed so a changed date is noticed. Read-only for the
tracker; in data/programs.json it only marks clearly closed entries as expired.
"""
import argparse
import csv
import datetime as dt
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import enrich  # noqa: E402
import scan  # noqa: E402

CLOSED = (r"applications? (?:are|is) (?:now )?closed|application (?:period|round|window) (?:has )?(?:ended|closed|is closed)|"
          r"no longer (?:accepting|open)|not (?:accepting|admitting) (?:new )?(?:students|applications)|"
          r"(?:programme|program|course) (?:has been |is )?(?:discontinued|suspended|closed)|no intake|"
          r"page not found|404 not found")
NOT_YET = r"applications? (?:will )?open(?:s)? (?:on|in|from)|application (?:period|round|portal) (?:will )?opens?|opens? for applications"


def judge(raw, known_deadline, category=None):
    txt = enrich.page_text(raw)
    if len(txt) < 600 or re.search(r"just a moment|security verification|enable javascript", txt[:400], flags=re.I):
        return "unreadable", "open it in a browser", []
    found = enrich.find_deadlines(txt)
    m = re.search(CLOSED, txt[:8000], flags=re.I)
    upcoming = enrich.pick_deadline(found, category)
    if m and not upcoming:
        return "CLOSED", m.group(0), found
    deadline = upcoming or known_deadline
    opens = [d for d in found if d["kind"] == "opens" and d["date"] > scan.TODAY.isoformat()]
    if opens and re.search(NOT_YET, txt, flags=re.I):
        return "NOT OPEN YET", f"opens {opens[0]['date']}" + (f", deadline {deadline}" if deadline else ""), found
    if deadline and deadline < scan.TODAY.isoformat():
        return "DEADLINE PASSED", deadline, found
    days = (dt.date.fromisoformat(deadline) - scan.TODAY).days if deadline else None
    note = f"{days} days left (deadline {deadline})" if days is not None else "no deadline found"
    if known_deadline and upcoming and upcoming != known_deadline:
        note += f"; page now says {upcoming}, record says {known_deadline}"
    return "open", note, found


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--min-fit", type=float, default=3.5)
    a = ap.parse_args()

    cfg = scan.load_config() if scan.CONFIG.exists() else {}
    store = scan.load_store()
    items = {}
    tracker = scan.ROOT / "data" / "tracker.csv"
    if tracker.exists():
        with tracker.open(newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["status"] in ("discovered", "evaluated", "shortlisted", "contacted", "drafting") and r.get("url"):
                    items[r["url"]] = (r["tid"], f"{r['institution']}: {r['program']}", r.get("deadline", ""), None)
    for pid, p in store.items():
        if (p.get("fit") or 0) >= a.min_fit and p.get("status") in ("evaluated", "tracked") and p["url"] not in items:
            items[p["url"]] = (pid, f"{p.get('org', '')}: {p['title']}", p.get("deadline", ""), pid)
    if not items:
        sys.exit("Nothing to check yet: track or score some programmes first.")

    changed = False
    for url, (label, name, deadline, pid) in items.items():
        verdict, detail, found = judge(scan.fetch(url, timeout=35), deadline, cfg.get("applicant_category"))
        print(f"{verdict:16s} {label:28s} {name[:60]}\n{'':16s} {detail}")
        for d in found[:4]:
            print(f"{'':16s}   {d['date']} {d['kind']:8s} {d['who']:6s} {d['line'][:80]}")
        if verdict == "CLOSED" and pid:
            store[pid]["status"], changed = "expired", True
    if changed:
        scan.save_store(store)


if __name__ == "__main__":
    main()
