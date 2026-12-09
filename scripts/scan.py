#!/usr/bin/env python3
"""masters-scout scanner: find master's programmes and prefilter them against your search settings.

    python3 scripts/scan.py                 # every enabled source, every query
    python3 scripts/scan.py --source daad --query "cyber security"
    python3 scripts/scan.py --source watchlist   # only re-read the programme pages you watch
    python3 scripts/scan.py --rescore       # reapply config/search.json weights, no network

Sources (config/search.json -> "sources"):
    daad            DAAD International Programmes database: master's programmes in Germany (public JSON API)
    erasmus_mundus  Erasmus Mundus Joint Master catalogue: joint degrees across Europe, with EU scholarships
    watchlist       programme pages you list yourself in "watchlist": any country, including the UK and US

Countries without a scriptable database (UK, US, the Netherlands, the Nordics ...) are
covered by the watchlist and by web search in /scan; see modes/scan.md.

Standard library only. Pages are fetched with curl, read-only. Results are
merged into data/programs.json; nothing is ever applied to or sent.
The prefilter score (0-100) is a keyword heuristic that decides what is worth
a proper evaluation. It is not the fit score: /evaluate and /rank produce that.
"""
import argparse
import concurrent.futures
import datetime as dt
import hashlib
import html
import json
import re
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "search.json"
STORE = ROOT / "data" / "programs.json"
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")
TODAY = dt.date.today()
MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
DEFAULT_DEGREE_INCLUDE = [r"\bmaster", r"\bm\.?sc\b", r"\bm\.?s\.?\b", r"\bm\.?eng\b", r"\bm\.?a\.?\b", r"\bmphil\b",
                          r"\bmres\b", r"\bll\.?m\b", r"\bm\.?ed\b", r"\bmba\b", r"\bmaîtrise\b", r"\bmasterstudiengang\b"]
DEFAULT_DEGREE_EXCLUDE = [r"\bbachelor", r"\bb\.?sc\b", r"\bph\.?d\b", r"\bdoctora", r"\bpostdoc", r"\bcertificate\b",
                          r"\bsummer school\b", r"\bshort course\b", r"\bpreparatory\b", r"\bstudienkolleg\b"]


# ---------- helpers ----------

def fetch(url, timeout=30, retries=1):
    """GET a page with curl. Retries once after a pause when the body comes back empty."""
    for attempt in range(retries + 1):
        try:
            out = subprocess.run(
                ["curl", "-sL", "--compressed", "-m", str(timeout), "-A", UA, url],
                capture_output=True, timeout=timeout + 5)
            body = out.stdout.decode("utf-8", "ignore")
        except Exception as exc:  # network trouble must not kill the whole scan
            print(f"  ! fetch failed: {url[:80]} ({exc})", file=sys.stderr)
            body = ""
        if len(body) > 500 or attempt == retries:
            time.sleep(0.5)  # stay polite between requests
            return body
        time.sleep(3)
    return ""


def text(fragment):
    fragment = re.sub(r"<(script|style|svg)\b.*?</\1>", " ", fragment or "", flags=re.S)
    fragment = re.sub(r"<[^>]+>", " ", fragment)
    return re.sub(r"\s+", " ", html.unescape(fragment)).strip()


def parse_date(raw):
    """Best-effort date parser. Returns ISO or ''."""
    if not raw:
        return ""
    raw = raw.strip()
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})", raw)
    if m:
        return m.group(0)
    m = re.search(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", raw)
    if m:
        return f"{int(m.group(3)):04d}-{int(m.group(2)):02d}-{int(m.group(1)):02d}"
    day = month = year = None
    m = re.search(r"(\d{1,2})(?:st|nd|rd|th)?\s+(?:of\s+)?([A-Za-z]{3})[a-z]*\.?,?\s*[’']?(\d{4}|\d{2}(?!\d))?", raw)
    if m and m.group(2).lower() in MONTHS:
        day, month, year = int(m.group(1)), MONTHS[m.group(2).lower()], m.group(3)
    else:  # US style: "January 15, 2027"
        m = re.search(r"([A-Za-z]{3})[a-z]*\.?\s+(\d{1,2})(?:st|nd|rd|th)?,?\s*(\d{4})?", raw)
        if m and m.group(1).lower() in MONTHS:
            day, month, year = int(m.group(2)), MONTHS[m.group(1).lower()], m.group(3)
    if not month:
        return ""
    if year:
        year = int(year) + (2000 if len(year) == 2 else 0)
    else:  # no year given: assume the next occurrence of that date
        year = TODAY.year
        if dt.date(year, month, min(day, 28)) < TODAY - dt.timedelta(days=60):
            year += 1
    try:
        return dt.date(year, month, day).isoformat()
    except ValueError:
        return ""


def make_id(source, url):
    return f"{source}-{hashlib.sha1(url.encode()).hexdigest()[:8]}"


def program(source, url, title, org="", country="", city="", deadline="", degree="", languages="",
            duration="", tuition="", intake="", summary="", field="", funding=""):
    return {
        "id": make_id(source, url), "source": source, "url": url,
        "title": title.strip(), "degree": degree.strip(), "org": org.strip(), "country": country.strip(),
        "city": city.strip(), "deadline": deadline, "languages": languages.strip(),
        "duration": duration.strip(), "tuition": tuition.strip(), "intake": intake.strip(),
        "summary": summary.strip()[:600], "field": field.strip(), "funding": funding.strip(),
    }


# ---------- sources ----------

DAAD_API = "https://www2.daad.de/deutschland/studienangebote/international-programmes/api/solr/en/search.json"


def src_daad(query, pages):
    """DAAD International Programmes database. degree[]=2 is master's; 50 results a page."""
    out = []
    for page in range(pages):
        params = [("q", query), ("degree[]", "2"), ("limit", "50"), ("offset", str(page * 50)), ("sort", "4")]
        raw = fetch(DAAD_API + "?" + urllib.parse.urlencode(params))
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            break
        courses = data.get("courses") or []
        for c in courses:
            link = c.get("link") or ""
            if not link:
                continue
            langs = c.get("languages") or []
            out.append(program(
                "daad", "https://www2.daad.de" + link, text(c.get("courseName") or ""),
                org=text(c.get("academy") or ""), country="Germany", city=text(c.get("city") or ""),
                deadline=parse_date(c.get("applicationDeadline") or ""), degree="Master",
                languages=", ".join(langs) if isinstance(langs, list) else str(langs),
                duration=text(c.get("programmeDuration") or ""), tuition=text(c.get("tuitionFees") or c.get("costString") or ""),
                intake=text(c.get("beginning") or ""), field=text(c.get("subject") or ""),
                summary=text(c.get("applicationDeadline") or "")))
        if len(courses) < 50 or (page + 1) * 50 >= int(data.get("numResults") or 0):
            break
    return out


_emjm_cache = None


def src_erasmus_mundus(query, pages):
    """The EACEA catalogue lists every running Erasmus Mundus Joint Master: title linked to the
    programme's own site, then a link to its Erasmus+ project page. 20 a page, ?page= is 0-based."""
    global _emjm_cache
    if query != "__all__":
        return []
    if _emjm_cache is not None:
        return _emjm_cache
    out = []
    for page in range(pages):
        url = "https://www.eacea.ec.europa.eu/scholarships/erasmus-mundus-catalogue_en" + (f"?page={page}" if page else "")
        raw = fetch(url)
        anchors = list(re.finditer(r'<a\b[^>]*href="(https?://[^"]+)"[^>]*>(.*?)</a>', raw, flags=re.S))
        found = 0
        for i, m in enumerate(anchors):
            href, label = m.group(1), text(m.group(2))
            if "erasmus-plus.ec.europa.eu/projects" in href or "europa.eu" in urllib.parse.urlparse(href).netloc:
                continue
            nxt = anchors[i + 1] if i + 1 < len(anchors) else None
            if not (nxt and "erasmus-plus.ec.europa.eu/projects" in nxt.group(1) and nxt.start() - m.end() < 1500):
                continue
            acronym = re.sub(r"\s*-\s*Project overview.*", "", text(raw[m.end():nxt.end()]), flags=re.I).strip()
            out.append(program(
                "erasmus_mundus", href, label, org="Erasmus Mundus consortium", country="Europe (joint degree)",
                degree="Joint Master", summary=f"{acronym} - Erasmus Mundus Joint Master; project page {nxt.group(1)}",
                funding="Erasmus Mundus scholarships for some students"))
            found += 1
        if found == 0:
            break
    _emjm_cache = out
    return out


_watch_cache = None


def src_watchlist(query, pages, items=None):
    """Programme pages listed in config/search.json "watchlist". Each page is read and the
    deadline guessed from its text (scripts/enrich.py reads it fully later)."""
    global _watch_cache
    if query != "__all__":
        return []
    if _watch_cache is not None:
        return _watch_cache
    import enrich  # local import: enrich imports this module
    out = []
    for item in items or []:
        url = item.get("url", "")
        if not url:
            continue
        raw = fetch(url)
        page_title = re.search(r"<title[^>]*>(.*?)</title>", raw, flags=re.S | re.I)
        title = item.get("title") or (text(page_title.group(1)) if page_title else url)
        txt = enrich.page_text(raw) if raw else ""
        deadlines = enrich.find_deadlines(txt) if txt else []
        p = program("watchlist", url, title, org=item.get("org", ""), country=item.get("country", ""),
                    city=item.get("city", ""), degree=item.get("degree", ""), field=item.get("field", ""),
                    deadline=item.get("deadline", "") or enrich.pick_deadline(deadlines, item.get("category")),
                    summary=item.get("note", ""))
        if deadlines:
            p["deadlines"] = deadlines
        if not raw:
            p["unreadable"] = True
        out.append(p)
    _watch_cache = out
    return out


SOURCES = {
    "daad": src_daad,
    "erasmus_mundus": src_erasmus_mundus,
    "watchlist": src_watchlist,
}
# Sources that are walked once as a whole feed instead of once per query.
FEEDS = {"erasmus_mundus", "watchlist"}


# ---------- scoring ----------

def to_eur(amount, currency, cfg):
    rate = cfg.get("fx_to_eur", {}).get(currency.upper())
    return round(amount * rate) if rate else None


def prefilter(p, cfg):
    """Keyword score 0-100 plus flags. Cheap triage only."""
    title = p["title"].lower()
    blob = " ".join([p["title"], p.get("summary", ""), p.get("field", "")]).lower()
    page = p.get("ad_digest", "").lower()  # programme page text, read by scripts/enrich.py
    flags, hits = [], []

    degree_text = (p.get("degree", "") + " " + p["title"]).lower()
    include = cfg.get("degree_include") or DEFAULT_DEGREE_INCLUDE
    exclude = cfg.get("degree_exclude") or DEFAULT_DEGREE_EXCLUDE
    is_masters = any(re.search(rx, degree_text, flags=re.I) for rx in include) or p["source"] in ("daad", "erasmus_mundus")
    if any(re.search(rx, degree_text, flags=re.I) for rx in exclude) and not re.search(r"master|\bm\.?sc\b", degree_text):
        flags.append("not-masters")
    elif not is_masters:
        flags.append("degree-unclear")

    score = 0
    for tier, spec in cfg["weights"].items():
        seen = 0
        for term in spec["terms"]:
            if term in blob:
                bonus = spec["points"] * (1.5 if term in title and spec["points"] > 0 else 1)
            elif term in page:
                bonus = spec["points"] * 0.5  # found only on the programme page: counts half
            else:
                continue
            seen += 1
            if seen <= 4:  # diminishing returns per tier
                score += bonus
                hits.append(term.strip())
    score += cfg.get("country_bonus", {}).get(p.get("country", ""), 0)
    if p.get("country") in cfg.get("excluded_countries", []):
        flags.append("excluded-country")

    if p.get("deadline"):
        days = (dt.date.fromisoformat(p["deadline"]) - TODAY).days
        if days < 0:
            flags.append("expired")
        elif days <= cfg.get("urgent_days", 21):
            flags.append(f"urgent-{days}d")
    else:
        flags.append("no-deadline-listed")
    if p.get("deadline_page") and p["deadline_page"] != p.get("deadline"):
        flags.append("check-deadline")

    spoken = {l.lower() for l in cfg.get("candidate_languages", ["English"])}
    listed = [l.strip().lower() for l in re.split(r"[,/;]| and ", p.get("languages", "")) if l.strip()]
    if listed and not any(l in spoken for l in listed):
        flags.append("gate-language-" + listed[0].replace(" ", "-"))
        score -= 30

    # Signals read from the programme page by scripts/enrich.py
    scores = {k.upper(): v for k, v in cfg.get("english_scores", {}).items()}
    for sig in p.get("signals", []):
        kind, _, value = sig.partition(":")
        if kind == "lang-required":
            if value.lower() not in spoken and "gate-language-" + value.lower() not in flags:
                flags.append("gate-language-" + value.lower())
                score -= 30
        elif kind in ("ielts-min", "toefl-min"):
            test = kind.split("-")[0].upper()
            have = scores.get(test)
            try:
                need = float(value)
            except ValueError:
                continue
            if have and float(have) < need:
                flags.append(f"gate-{test.lower()}-{value}")
                score -= 20
            elif not have and not any(scores.values()):
                if "needs-english-test" not in flags:
                    flags.append("needs-english-test")
        elif kind == "needs-gre" and not cfg.get("has_gre"):
            flags.append("check-gre")
            score -= 5
        elif kind == "prereq-credits":
            if "check-prerequisites" not in flags:
                flags.append("check-prerequisites")
        elif kind == "tuition-eur-per-year":
            cap = cfg.get("budget", {}).get("max_tuition_eur_per_year")
            try:
                if cap and float(value) > float(cap):
                    flags.append("over-budget?")
                    score -= 15
            except ValueError:
                pass
        elif kind == "no-tuition":
            score += cfg.get("budget", {}).get("no_tuition_bonus", 6)
        elif kind == "scholarship-mentioned":
            flags.append("scholarship")
        elif kind == "suspicious-text":
            flags.append("suspicious-text")
    if p["source"] == "erasmus_mundus" and "scholarship" not in flags:
        flags.append("scholarship")
    if "no tuition" in p.get("tuition", "").lower() and "no-tuition" not in p.get("signals", []):
        score += cfg.get("budget", {}).get("no_tuition_bonus", 6)

    if "not-masters" in flags:
        score = min(score, 5)
    if "excluded-country" in flags:
        score = min(score, 5)
    p["prefilter"] = max(0, min(100, round(score)))
    p["flags"] = flags
    p["hits"] = hits[:10]
    return p


def dedup_key(p):
    """Same programme from two sources -> same key. Programme names repeat across
    universities ("MSc Computer Science"), so the institution is always part of the key."""
    t = re.sub(r"^(?:m\.?sc\.?|m\.?s\.?|master(?:'s)?(?: of science| of arts)?(?: programme| program)?(?: in)?)\s+", "",
               p["title"].lower())
    key = re.sub(r"[^a-z0-9]+", "", t)[:80]
    org = re.sub(r"[^a-z0-9]+", "", re.sub(r"\b(university|universit\w*|of|the|technische|technical)\b", "", p.get("org", "").lower()))
    return key + "|" + org[:24]


# ---------- main ----------

def health_check(counts):
    """Warn when a source that used to return results returns none: its page layout probably changed."""
    log_path = ROOT / "data" / "scan_log.json"
    log = json.loads(log_path.read_text()) if log_path.exists() else []
    previous = log[-1]["counts"] if log else {}
    for name, n in counts.items():
        if n == 0:
            was = previous.get(name)
            note = f"returned {was} last time; its parser in scripts/scan.py likely needs fixing" if was else "returned nothing"
            print(f"  ! WARNING {name}: 0 results ({note})", file=sys.stderr)
    log.append({"date": TODAY.isoformat(), "counts": counts})
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text(json.dumps(log[-60:], indent=1))


def prune(store, keep_days=45):
    """Drop what will never be looked at again: untouched entries that are not master's
    programmes, or whose deadline passed more than keep_days ago. Anything scored,
    tracked, dismissed or on the watchlist is kept: programmes reopen every year."""
    cutoff = (TODAY - dt.timedelta(days=keep_days)).isoformat()
    gone = [pid for pid, p in store.items()
            if p.get("status") in ("new", "seen", "expired") and not p.get("fit") and p.get("source") not in ("watchlist", "manual")
            and ("not-masters" in p.get("flags", []) or (p.get("deadline") and p["deadline"] < cutoff))]
    for pid in gone:
        del store[pid]
    return len(gone)


def load_config():
    """Read config/search.json, or stop with a plain instruction when it is not set up yet."""
    if not CONFIG.exists():
        sys.exit("config/search.json is missing. Run /masters-scout setup, or copy "
                 "templates/search.example.json to config/search.json and edit it.")
    try:
        return json.loads(CONFIG.read_text())
    except json.JSONDecodeError as exc:
        sys.exit(f"config/search.json is not valid JSON ({exc}). Fix it or copy templates/search.example.json again.")


def load_store():
    if STORE.exists():
        return json.loads(STORE.read_text())
    return {}


def save_store(store):
    STORE.parent.mkdir(parents=True, exist_ok=True)
    STORE.write_text(json.dumps(store, indent=1, ensure_ascii=False))


def merge(store, found, cfg):
    """Add new programmes to the store, fill gaps in known ones. Returns the new ids."""
    seen_keys = {dedup_key(p): pid for pid, p in store.items()}
    new_ids = []
    for p in found:
        key = dedup_key(p)
        if p["id"] in store or key in seen_keys:
            old = store.get(p["id"]) or store[seen_keys[key]]
            for k in ("deadline", "summary", "field", "funding", "org", "country", "city", "languages", "tuition",
                      "duration", "intake", "degree"):
                if p.get(k) and (not old.get(k) or (k == "deadline" and old.get("source") == "watchlist" == p["source"])):
                    old[k] = p[k]
            if p.get("deadlines"):
                old["deadlines"] = p["deadlines"]
            if p["url"] != old["url"] and p["url"] not in old.setdefault("also_on", []):
                old["also_on"].append(p["url"])
            continue
        prefilter(p, cfg)
        if ("not-masters" in p["flags"] or "expired" in p["flags"]) and p["source"] not in ("watchlist", "manual"):
            continue  # never worth keeping: bachelor's, PhDs, closed rounds
        p["first_seen"] = TODAY.isoformat()
        p["status"] = "new"
        store[p["id"]] = p
        seen_keys[key] = p["id"]
        new_ids.append(p["id"])
    return new_ids


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source", action="append", help="limit to a source (repeatable)")
    ap.add_argument("--query", action="append", help="override the config queries (repeatable)")
    ap.add_argument("--rescore", action="store_true", help="rescore stored programmes, no network")
    ap.add_argument("--top", type=int, default=25, help="how many new programmes to print")
    args = ap.parse_args()

    cfg = load_config()
    store = load_store()
    found = []

    counts = {}
    if not args.rescore:
        queries = args.query or cfg["queries"]

        def run_source(name):
            spec = cfg["sources"].get(name, {})
            got_all = []
            for q in (["__all__"] if name in FEEDS else queries):
                try:
                    extra = {"items": cfg.get("watchlist", [])} if name == "watchlist" else {}
                    got = SOURCES[name](q, spec.get("pages", 1), **extra)
                except Exception as exc:  # a broken parser must not stop other sources
                    print(f"  ! {name} / {q}: {exc}", file=sys.stderr)
                    got = []
                for p in got:
                    p["query"] = q
                got_all.extend(got)
            return name, got_all

        wanted = [n for n in SOURCES
                  if (n in args.source if args.source else cfg["sources"].get(n, {}).get("enabled", True))]
        if "watchlist" in wanted and not cfg.get("watchlist"):
            wanted.remove("watchlist")
        # One thread per source: requests to the same site stay sequential and paced.
        with concurrent.futures.ThreadPoolExecutor(max_workers=len(wanted) or 1) as pool:
            for name, got in pool.map(run_source, wanted):
                counts[name] = len(got)
                found.extend(got)
                print(f"{name:18s} {len(got):4d} raw results", file=sys.stderr)
        health_check(counts)

    new_ids = merge(store, found, cfg)
    for p in store.values():
        prefilter(p, cfg)
        if "expired" in p["flags"] and p.get("status") in ("new", "seen"):
            p["status"] = "expired"
        elif p.get("status") == "expired" and "expired" not in p["flags"]:
            p["status"] = "seen"  # a watched programme published next year's deadline
    removed = prune(store)
    save_store(store)

    floor = cfg.get("min_score_to_keep", 15)
    fresh = sorted((store[i] for i in new_ids if i in store), key=lambda p: -p["prefilter"])
    keep = [p for p in fresh if p["prefilter"] >= floor and p["status"] == "new"]
    print(f"\n{len(found)} results, {len(new_ids)} new, {len(keep)} above prefilter {floor}. "
          f"Store now holds {len(store)} programmes" + (f" ({removed} stale ones removed)" if removed else "") + ".\n")
    pool = keep if not args.rescore else sorted(
        (p for p in store.values() if p["status"] == "new" and p["prefilter"] >= floor), key=lambda p: -p["prefilter"])
    for p in pool[:args.top]:
        flags = " ".join(f"[{f}]" for f in p["flags"])
        print(f"{p['prefilter']:3d}  {p['id']}  {p['title'][:78]}")
        print(f"     {p['org'][:50]} | {p['country']} | deadline {p['deadline'] or '?'} {flags}")
        print(f"     {p['url']}")
    if len(pool) > args.top:
        print(f"\n... {len(pool) - args.top} more: python3 scripts/ops.py programs")


if __name__ == "__main__":
    main()
