#!/usr/bin/env python3
"""Pipeline bookkeeping: scanned programmes, the application tracker, contacts, recommenders.

  programs [--all] [--min N] [--country C]        list scanned programmes by prefilter score
  show ID                                         full record for one programme
  program --url U --title T [--org O --country C --deadline D --degree G --note N]
                                                  add a programme found by hand or web search to the store
  watch --url U [--title T --org O --country C]   add a programme page to config/search.json "watchlist"
  score ID FIT [--report PATH] [--verdict V]      store an evaluated fit score (1.0-5.0)
  dismiss ID [reason]                             hide a programme from future lists
  track ID [--status S]                           copy a programme into the tracker
  add --inst I --program P [--kind scholarship ...]  add a tracker row by hand (a programme or a scholarship)
  set TID field=value [field=value ...]           update a tracker row
  list [--status S] [--kind K]                    show the tracker
  due [--days N]                                  deadlines, next actions, recommenders and follow-ups coming up
  contact --name N --inst I [--role R --email E --tid T --status S --notes X]
  contacts                                        list contacts (admissions offices, faculty, students)
  ref add --name N --inst I [--role R --email E --for A001,A002 --due D --status S --notes X]
  ref set NAME field=value [...]                  update a recommender
  refs                                            list recommenders and which applications they cover
  stats                                           funnel, outcomes, patterns by country and fit
  ics [--min-fit 3.8]                             write data/deadlines.ics for your calendar app

Standard library only. Nothing here sends or submits anything.
"""
import argparse
import csv
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STORE = ROOT / "data" / "programs.json"
CONFIG = ROOT / "config" / "search.json"
TRACKER = ROOT / "data" / "tracker.csv"
CONTACTS = ROOT / "data" / "contacts.csv"
RECOMMENDERS = ROOT / "data" / "recommenders.csv"
TODAY = dt.date.today()

T_FIELDS = ["tid", "added", "kind", "institution", "country", "program", "degree", "url", "intake", "round", "deadline",
            "status", "fit", "cost", "funding", "portal", "report", "next_action", "next_date", "notes"]
C_FIELDS = ["name", "role", "institution", "email", "tid", "channel", "status", "date", "notes"]
R_FIELDS = ["name", "role", "institution", "email", "for_tids", "status", "asked", "due", "notes"]
STATUSES = ["discovered", "evaluated", "shortlisted", "contacted", "drafting", "submitted", "interview", "admitted",
            "waitlisted", "accepted", "declined", "rejected", "withdrawn", "expired", "skipped", "unverified"]
OPEN_STATES = {"discovered", "evaluated", "shortlisted", "contacted", "drafting"}
SENT_STATES = ("submitted", "interview", "admitted", "waitlisted", "accepted", "declined", "rejected")
REF_STATUSES = ["to-ask", "asked", "agreed", "invited", "submitted", "declined"]


def load_store():
    return json.loads(STORE.read_text()) if STORE.exists() else {}


def save_store(store):
    STORE.parent.mkdir(parents=True, exist_ok=True)
    STORE.write_text(json.dumps(store, indent=1, ensure_ascii=False))


def read_csv(path):
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def write_csv(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({f: r.get(f, "") for f in fields})


def next_tid(rows):
    nums = [int(r["tid"][1:]) for r in rows if r.get("tid", "").startswith("A") and r["tid"][1:].isdigit()]
    return f"A{max(nums, default=0) + 1:03d}"


def days_left(iso):
    try:
        return (dt.date.fromisoformat(iso) - TODAY).days
    except (ValueError, TypeError):
        return None


def upcoming(iso):
    """True for today or later (a deadline today still counts)."""
    d = days_left(iso)
    return d is not None and d >= 0


def find(store, pid):
    if pid in store:
        return store[pid]
    matches = [p for k, p in store.items() if k.endswith(pid) or pid in k]
    if len(matches) == 1:
        return matches[0]
    sys.exit(f"No unique programme for '{pid}' ({len(matches)} matches).")


def cmd_programs(a):
    store = load_store()
    rows = [p for p in store.values()
            if (a.all or p.get("status") in ("new", "seen", "evaluated"))
            and p.get("prefilter", 0) >= a.min
            and (not a.country or a.country.lower() in p.get("country", "").lower())]
    rows.sort(key=lambda p: (-(p.get("fit") or 0), -p.get("prefilter", 0)))
    for p in rows[:a.limit]:
        fit = f"fit {p['fit']:.1f}" if p.get("fit") else "      "
        d = days_left(p.get("deadline"))
        dl = f"{p['deadline']} ({d}d)" if d is not None else "no deadline"
        print(f"{p.get('prefilter', 0):3d} {fit:8s} {p['id']:26s} {p['title'][:70]}")
        print(f"     {p.get('org', '')[:44]} | {p.get('country', '')} | {dl} | {p.get('status')} {' '.join(p.get('flags', []))}")
        extra = [x for x in p.get("signals", []) if not x.startswith(("lang-required", "portal:"))]
        if p.get("tuition"):
            extra.append("fee: " + p["tuition"][:50])
        if extra:
            print(f"     {'; '.join(extra)}")
    print(f"\n{len(rows)} programmes match ({len(store)} stored).")


def cmd_show(a):
    print(json.dumps(find(load_store(), a.id), indent=2, ensure_ascii=False))


def cmd_program(a):
    sys.path.insert(0, str(ROOT / "scripts"))
    import scan
    store = load_store()
    p = scan.program("manual", a.url, a.title, org=a.org, country=a.country, deadline=scan.parse_date(a.deadline) if a.deadline else "",
                     degree=a.degree, summary=a.note, field=a.field)
    cfg = scan.load_config()
    if scan.merge(store, [p], cfg):
        q = store[p["id"]]
        print(f"Added {q['id']} (prefilter {q['prefilter']}{', flags ' + ' '.join(q['flags']) if q['flags'] else ''}). "
              f"Next: python3 scripts/enrich.py --id {q['id']}")
    else:
        print("Already in the store: missing details were merged into the existing entry.")
    save_store(store)


def cmd_watch(a):
    if not CONFIG.exists():
        sys.exit("config/search.json is missing. Run setup first.")
    cfg = json.loads(CONFIG.read_text())
    items = cfg.setdefault("watchlist", [])
    if any(i.get("url") == a.url for i in items):
        sys.exit("Already on the watchlist.")
    entry = {k: v for k, v in (("url", a.url), ("title", a.title), ("org", a.org), ("country", a.country),
                                 ("degree", a.degree), ("category", a.category), ("note", a.note)) if v}
    items.append(entry)
    CONFIG.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n")
    print(f"Watching {a.url} ({len(items)} on the watchlist). It is read on every scan: python3 scripts/scan.py --source watchlist")


def cmd_score(a):
    store = load_store()
    p = find(store, a.id)
    if not 1.0 <= a.fit <= 5.0:
        sys.exit("Fit must be between 1.0 and 5.0.")
    p["fit"], p["status"] = round(a.fit, 1), "evaluated"
    if a.report:
        p["report"] = a.report
    if a.verdict:
        p["verdict"] = a.verdict
    save_store(store)
    print(f"{p['id']}: fit {p['fit']} recorded.")


def cmd_dismiss(a):
    store = load_store()
    p = find(store, a.id)
    p["status"], p["dismiss_reason"] = "dismissed", " ".join(a.reason)
    save_store(store)
    print(f"{p['id']} dismissed.")


def cmd_track(a):
    store = load_store()
    p = find(store, a.id)
    rows = read_csv(TRACKER)
    if any(r["url"] == p["url"] for r in rows):
        sys.exit("Already in the tracker.")
    tid = next_tid(rows)
    portal = ",".join(s.split(":", 1)[1] for s in p.get("signals", []) if s.startswith("portal:"))
    rows.append({"tid": tid, "added": TODAY.isoformat(), "kind": "program", "institution": p.get("org", ""),
                 "country": p.get("country", ""), "program": p["title"], "degree": p.get("degree", ""), "url": p["url"],
                 "intake": p.get("intake", ""), "deadline": p.get("deadline", ""), "status": a.status,
                 "fit": p.get("fit", ""), "cost": p.get("tuition", ""), "portal": portal, "report": p.get("report", "")})
    write_csv(TRACKER, T_FIELDS, rows)
    p["status"], p["tid"] = "tracked", tid
    save_store(store)
    print(f"Tracked as {tid}.")


def cmd_add(a):
    rows = read_csv(TRACKER)
    tid = next_tid(rows)
    rows.append({"tid": tid, "added": TODAY.isoformat(), "kind": a.kind, "institution": a.inst, "country": a.country,
                 "program": a.program, "degree": a.degree, "url": a.url, "intake": a.intake, "round": a.round,
                 "deadline": a.deadline, "status": a.status, "cost": a.cost, "funding": a.funding, "portal": a.portal,
                 "notes": a.notes})
    write_csv(TRACKER, T_FIELDS, rows)
    print(f"Added {tid} ({a.kind}).")


def set_fields(row, pairs, fields, statuses=None, key="tid"):
    for pair in pairs:
        name, _, value = pair.partition("=")
        if name not in fields or name == key:
            sys.exit(f"Unknown field '{name}'. Fields: {', '.join(f for f in fields if f != key)}")
        if name == "status" and statuses and value not in statuses:
            sys.exit(f"Unknown status '{value}'. Use one of: {', '.join(statuses)}")
        row[name] = value


def cmd_set(a):
    rows = read_csv(TRACKER)
    row = next((r for r in rows if r["tid"].lower() == a.tid.lower()), None)
    if not row:
        sys.exit(f"No tracker row {a.tid}.")
    set_fields(row, a.pairs, T_FIELDS, STATUSES)
    write_csv(TRACKER, T_FIELDS, rows)
    print(f"{row['tid']} updated.")


def cmd_list(a):
    rows = [r for r in read_csv(TRACKER) if (not a.status or r["status"] == a.status) and (not a.kind or r.get("kind") == a.kind)]
    for r in rows:
        d = days_left(r.get("deadline"))
        dl = f"{r['deadline']} ({d}d)" if d is not None else "-"
        kind = "S" if r.get("kind") == "scholarship" else " "
        print(f"{r['tid']}{kind} {r['status']:11s} fit {r.get('fit') or '-':4s} {r['institution'][:28]:28s} {r['program'][:44]:44s} {dl}")
        if r.get("next_action"):
            print(f"      next: {r['next_action']} {r.get('next_date', '')}")
    print(f"\n{len(rows)} rows (S = scholarship).")


def cmd_due(a):
    items = []
    rows = read_csv(TRACKER)
    for r in rows:
        d = days_left(r.get("deadline"))
        if r["status"] in OPEN_STATES and d is not None and -1 <= d <= a.days:
            what = "SCHOLAR." if r.get("kind") == "scholarship" else "DEADLINE"
            items.append((d, f"{what}  {r['tid']} {r['institution'][:28]} - {r['program'][:44]} ({r['status']})"))
        n = days_left(r.get("next_date"))
        if r.get("next_action") and n is not None and n <= a.days:
            items.append((n, f"ACTION    {r['tid']} {r['next_action']} ({r['institution'][:28]})"))
    by_tid = {r["tid"]: r for r in rows}
    for ref in read_csv(RECOMMENDERS):
        if ref["status"] in ("submitted", "declined"):
            continue
        tids = [t.strip() for t in ref.get("for_tids", "").split(",") if t.strip()]
        dates = [ref.get("due")] + [by_tid[t].get("deadline") for t in tids if t in by_tid]
        dates = sorted(x for x in dates if days_left(x) is not None)
        if dates and days_left(dates[0]) <= a.days:
            items.append((days_left(dates[0]), f"LETTER    {ref['name']} ({ref['status']}) for {', '.join(tids) or '?'}"))
        asked = days_left(ref.get("asked"))
        if ref["status"] == "asked" and asked is not None and asked <= -7:
            items.append((0, f"REF-ASK   {ref['name']}: asked {-asked} days ago, no answer logged"))
    for c in read_csv(CONTACTS):
        sent = days_left(c.get("date"))
        if c.get("status") == "sent" and sent is not None and sent <= -10:
            items.append((0, f"FOLLOW-UP {c['name']} ({c['institution']}), sent {-sent} days ago, no reply logged"))
    for d, line in sorted(items):
        print(f"{d:4d}d  {line}")
    if not items:
        print(f"Nothing due in the next {a.days} days.")


def cmd_ics(a):
    """Write data/deadlines.ics: import it into any calendar app, or subscribe to the file."""
    def event(uid, day, title, note, alarm_days):
        d = dt.date.fromisoformat(day)
        return ["BEGIN:VEVENT", f"UID:{uid}@masters-scout", f"DTSTAMP:{TODAY.strftime('%Y%m%d')}T000000Z",
                f"DTSTART;VALUE=DATE:{d.strftime('%Y%m%d')}", f"DTEND;VALUE=DATE:{(d + dt.timedelta(days=1)).strftime('%Y%m%d')}",
                "SUMMARY:" + title.replace(",", "\\,")[:120], "DESCRIPTION:" + note.replace(",", "\\,").replace("\n", " ")[:400],
                "BEGIN:VALARM", "ACTION:DISPLAY", f"TRIGGER:-P{alarm_days}D", "DESCRIPTION:" + title[:80], "END:VALARM", "END:VEVENT"]
    lines, n = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//masters-scout//EN", "X-WR-CALNAME:Master's applications"], 0
    tracked_urls = set()
    for r in read_csv(TRACKER):
        tracked_urls.add(r.get("url"))
        if r["status"] in OPEN_STATES and upcoming(r.get("deadline")):
            what = "Scholarship deadline" if r.get("kind") == "scholarship" else "Application deadline"
            lines += event(r["tid"], r["deadline"], f"{what}: {r['institution']} ({r['tid']})",
                           f"{r['program']} | fit {r.get('fit') or '-'} | {r.get('portal', '')} | {r.get('url', '')}", 7)
            n += 1
        if r.get("next_action") and upcoming(r.get("next_date")):
            lines += event(r["tid"] + "-next", r["next_date"], f"{r['tid']}: {r['next_action']}", r["institution"], 1)
            n += 1
    for ref in read_csv(RECOMMENDERS):
        if ref["status"] not in ("submitted", "declined") and upcoming(ref.get("due")):
            lines += event("ref-" + ref["name"].replace(" ", "-"), ref["due"], f"Letter due: {ref['name']}",
                           f"for {ref.get('for_tids', '')}", 5)
            n += 1
    for pid, p in load_store().items():
        if (p.get("fit") or 0) >= a.min_fit and p["url"] not in tracked_urls and upcoming(p.get("deadline")):
            lines += event(pid, p["deadline"], f"Master's deadline (not tracked, fit {p['fit']}): {p.get('org', '')}",
                           f"{p['title']} | {p['url']}", 10)
            n += 1
    lines.append("END:VCALENDAR")
    out = ROOT / "data" / "deadlines.ics"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\r\n".join(lines) + "\r\n", encoding="utf-8")
    print(f"Wrote {out.relative_to(ROOT)} with {n} events.")


def cmd_stats(a):
    """Funnel and patterns: where applications stop, and what the outcomes have in common."""
    rows = [r for r in read_csv(TRACKER) if r.get("kind", "program") != "scholarship"]
    schol = [r for r in read_csv(TRACKER) if r.get("kind") == "scholarship"]
    if not rows and not schol:
        sys.exit("The tracker is empty.")
    by = {s: [r for r in rows if r["status"] == s] for s in STATUSES}
    print("Funnel (programmes)")
    for s in STATUSES:
        if by[s]:
            print(f"  {s:11s} {len(by[s]):3d}  {'#' * len(by[s])}")
    sent = sum(len(by[s]) for s in SENT_STATES)
    heard = sum(len(by[s]) for s in ("interview", "admitted", "waitlisted", "accepted", "declined", "rejected"))
    admitted = sum(len(by[s]) for s in ("admitted", "accepted", "declined"))
    if sent:
        print(f"\nSubmitted {sent}; decided {heard} ({100 * heard // sent}%); admitted {admitted} ({100 * admitted // sent}%).")
        funded = sum(1 for r in rows if r["status"] in ("admitted", "accepted", "declined") and r.get("funding"))
        if admitted:
            print(f"Admissions with funding recorded: {funded} of {admitted}.")

    def fits(group):
        vals = [float(r["fit"]) for r in group if r.get("fit")]
        return f"{sum(vals) / len(vals):.1f} (n={len(vals)})" if vals else "-"
    good, bad = by["admitted"] + by["accepted"] + by["declined"], by["rejected"]
    if good or bad:
        print(f"Average fit score: admitted {fits(good)}; rejected {fits(bad)}.")
    print("\nBy country (submitted / admitted / rejected)")
    for c in sorted({r["country"] or "?" for r in rows}):
        rs = [r for r in rows if (r["country"] or "?") == c]
        sub = sum(r["status"] in SENT_STATES for r in rs)
        adv = sum(r["status"] in ("admitted", "accepted", "declined") for r in rs)
        rej = sum(r["status"] == "rejected" for r in rs)
        if sub:
            print(f"  {c:16s} {sub} / {adv} / {rej}")
    if schol:
        won = sum(r["status"] in ("admitted", "accepted") for r in schol)
        print(f"\nScholarships: {len(schol)} tracked, {sum(r['status'] in SENT_STATES for r in schol)} submitted, {won} awarded.")
    refs = read_csv(RECOMMENDERS)
    if refs:
        print(f"Recommenders: {len(refs)}; letters submitted {sum(r['status'] == 'submitted' for r in refs)}.")
    if sent < 4:
        print("\nFewer than 4 submitted applications: too few to read a pattern from.")


def cmd_contact(a):
    rows = read_csv(CONTACTS)
    rows.append({"name": a.name, "role": a.role, "institution": a.inst, "email": a.email, "tid": a.tid,
                 "channel": a.channel, "status": a.status, "date": TODAY.isoformat(), "notes": a.notes})
    write_csv(CONTACTS, C_FIELDS, rows)
    print(f"Contact saved: {a.name} ({a.status}).")


def cmd_contacts(a):
    for c in read_csv(CONTACTS):
        print(f"{c['date']}  {c['status']:8s} {c['name'][:28]:28s} {c['role'][:22]:22s} {c['institution'][:28]:28s} {c['tid']}")


def cmd_ref(a):
    rows = read_csv(RECOMMENDERS)
    if a.action == "add":
        if any(r["name"].lower() == a.name.lower() for r in rows):
            sys.exit(f"{a.name} is already listed: use `ref set`.")
        rows.append({"name": a.name, "role": a.role, "institution": a.inst, "email": a.email, "for_tids": a.for_tids,
                     "status": a.status, "asked": TODAY.isoformat() if a.status != "to-ask" else "", "due": a.due, "notes": a.notes})
        write_csv(RECOMMENDERS, R_FIELDS, rows)
        print(f"Recommender saved: {a.name} ({a.status}).")
    else:
        row = next((r for r in rows if r["name"].lower() == (a.name or "").lower()), None)
        if not row:
            sys.exit(f"No recommender named '{a.name}'.")
        before = row["status"]
        set_fields(row, a.pairs, R_FIELDS, REF_STATUSES, key="name")
        if before == "to-ask" and row["status"] != "to-ask" and not row.get("asked"):
            row["asked"] = TODAY.isoformat()
        write_csv(RECOMMENDERS, R_FIELDS, rows)
        print(f"{row['name']} updated.")


def cmd_refs(a):
    rows = read_csv(RECOMMENDERS)
    tracker = {r["tid"]: r for r in read_csv(TRACKER)}
    for r in rows:
        tids = [t.strip() for t in r.get("for_tids", "").split(",") if t.strip()]
        print(f"{r['status']:9s} {r['name'][:26]:26s} {r['role'][:24]:24s} {r['institution'][:26]:26s} due {r.get('due') or '-'}")
        for t in tids:
            row = tracker.get(t)
            print(f"          {t} {row['institution'][:30] + ' - ' + row['program'][:40] if row else '(not in tracker)'}")
    need = sorted({t for r in tracker.values() if r["status"] in OPEN_STATES for t in [r["tid"]]}
                  - {t.strip() for r in rows for t in r.get("for_tids", "").split(",")})
    if need:
        print(f"\nOpen applications with no recommender assigned: {', '.join(need)} (assign only where letters are required).")
    if not rows:
        print("No recommenders yet: python3 scripts/ops.py ref add --name ... --inst ...")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("programs"); s.add_argument("--all", action="store_true"); s.add_argument("--min", type=int, default=15)
    s.add_argument("--country", default=""); s.add_argument("--limit", type=int, default=40); s.set_defaults(fn=cmd_programs)
    s = sub.add_parser("show"); s.add_argument("id"); s.set_defaults(fn=cmd_show)
    s = sub.add_parser("program"); s.add_argument("--url", required=True); s.add_argument("--title", required=True)
    for opt in ("org", "country", "deadline", "degree", "note", "field"):
        s.add_argument(f"--{opt}", default="")
    s.set_defaults(fn=cmd_program)
    s = sub.add_parser("watch"); s.add_argument("--url", required=True)
    for opt in ("title", "org", "country", "degree", "note"):
        s.add_argument(f"--{opt}", default="")
    s.add_argument("--category", default="", help="non-eu or eu: which deadline on the page applies to you")
    s.set_defaults(fn=cmd_watch)
    s = sub.add_parser("score"); s.add_argument("id"); s.add_argument("fit", type=float)
    s.add_argument("--report", default=""); s.add_argument("--verdict", default=""); s.set_defaults(fn=cmd_score)
    s = sub.add_parser("dismiss"); s.add_argument("id"); s.add_argument("reason", nargs="*"); s.set_defaults(fn=cmd_dismiss)
    s = sub.add_parser("track"); s.add_argument("id"); s.add_argument("--status", default="shortlisted", choices=STATUSES); s.set_defaults(fn=cmd_track)
    s = sub.add_parser("add"); s.add_argument("--inst", required=True); s.add_argument("--program", required=True)
    for opt in ("country", "url", "deadline", "degree", "intake", "round", "cost", "funding", "portal", "notes"):
        s.add_argument(f"--{opt}", default="")
    s.add_argument("--kind", default="program", choices=["program", "scholarship"])
    s.add_argument("--status", default="discovered", choices=STATUSES); s.set_defaults(fn=cmd_add)
    s = sub.add_parser("set"); s.add_argument("tid"); s.add_argument("pairs", nargs="+"); s.set_defaults(fn=cmd_set)
    s = sub.add_parser("list"); s.add_argument("--status", default=""); s.add_argument("--kind", default=""); s.set_defaults(fn=cmd_list)
    s = sub.add_parser("due"); s.add_argument("--days", type=int, default=21); s.set_defaults(fn=cmd_due)
    s = sub.add_parser("contact"); s.add_argument("--name", required=True); s.add_argument("--inst", required=True)
    for opt in ("role", "email", "tid", "notes"):
        s.add_argument(f"--{opt}", default="")
    s.add_argument("--channel", default="email"); s.add_argument("--status", default="drafted", choices=["drafted", "sent", "replied", "closed"])
    s.set_defaults(fn=cmd_contact)
    s = sub.add_parser("contacts"); s.set_defaults(fn=cmd_contacts)
    s = sub.add_parser("ref"); s.add_argument("action", choices=["add", "set"]); s.add_argument("name_or_pairs", nargs="*")
    s.add_argument("--name", default=""); s.add_argument("--inst", default="")
    for opt in ("role", "email", "due", "notes"):
        s.add_argument(f"--{opt}", default="")
    s.add_argument("--for", dest="for_tids", default="")
    s.add_argument("--status", default="to-ask", choices=REF_STATUSES); s.set_defaults(fn=cmd_ref)
    s = sub.add_parser("refs"); s.set_defaults(fn=cmd_refs)
    s = sub.add_parser("stats"); s.set_defaults(fn=cmd_stats)
    s = sub.add_parser("ics"); s.add_argument("--min-fit", type=float, default=3.8); s.set_defaults(fn=cmd_ics)

    a = ap.parse_args()
    if a.cmd == "ref":
        if a.action == "set":
            if not a.name_or_pairs:
                sys.exit("Usage: ops.py ref set NAME field=value [...]")
            a.name, a.pairs = a.name_or_pairs[0], a.name_or_pairs[1:]
            if not a.pairs:
                sys.exit("Give at least one field=value.")
        elif not (a.name and a.inst):
            sys.exit("Usage: ops.py ref add --name N --inst I [...]")
    a.fn(a)


if __name__ == "__main__":
    main()
