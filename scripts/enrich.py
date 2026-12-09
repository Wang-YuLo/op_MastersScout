#!/usr/bin/env python3
"""Read the programme page behind promising entries and extract what decides an application.

    python3 scripts/enrich.py                # every open programme with prefilter >= 18, not yet read
    python3 scripts/enrich.py --min 25 --limit 40
    python3 scripts/enrich.py --id daad-f62e72f3 --force

For each page it saves the text to data/pages/<id>.txt and records signals:

    lang-required:<Language>   teaching or admission language other than English is demanded (a gate)
    lang-plus:<Language>       that language is an advantage only
    ielts-min:<score>          minimum IELTS overall found on the page
    toefl-min:<score>          minimum TOEFL iBT found on the page
    needs-english-test         IELTS / TOEFL / Cambridge / Duolingo asked for
    needs-gre / gre-optional   GRE required, or mentioned as optional or waived
    needs-gmat                 GMAT asked for
    prereq-credits             minimum credits (ECTS, credit points) in named subjects
    gpa-min:<value>            minimum GPA found (scale as written on the page)
    needs-letters:<n>          number of recommendation letters or referees
    needs-sop                  statement of purpose, motivation letter or personal statement
    needs-course-descriptions  module or course descriptions, syllabi
    needs-portfolio / needs-writing-sample / needs-interview
    portal:<name>              uni-assist, vpd, aps, studielink, universityadmissions, studyinfo, campusfrance, ucas
    application-fee            an application fee is mentioned
    tuition-eur-per-year:<n>   tuition converted with config "fx_to_eur" (approximate)
    no-tuition                 no tuition fees
    scholarship-mentioned      scholarship, fee waiver or assistantship mentioned
    suspicious-text            wording aimed at an AI reader; read the page yourself before trusting it

plus the deadline lines, tuition line, admission-requirement lines and contact emails.
Scores are then recomputed with the page text included. Signals are regex
heuristics over untrusted page text: they point at what to verify in /evaluate,
they are not verdicts.
"""
import argparse
import concurrent.futures
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scan  # noqa: E402

PAGES = scan.ROOT / "data" / "pages"
LANGS = ["Dutch", "German", "French", "Swedish", "Norwegian", "Danish", "Finnish", "Italian", "Spanish",
         "Portuguese", "Scandinavian", "Czech", "Polish", "Estonian", "Japanese", "Korean", "Chinese"]
PRE = r"fluen\w*|proficien\w*|command (?:of|in)|knowledge of|mastery of|taught in|instruction in|lectures in|\b[ABC][12]\b|\bDSH\b|TestDaF|skills in|competen\w+ in"
POST = r"(?:language )?(?:skills|proficiency|is required|is a must|is essential|is necessary|required|fluen\w*|\(?[ABC][12]\b|certificate)"
SOFT = r"\bplus\b|advantage|asset|not required|not necessary|no .{0,15}(?:required|needed)|strength|preferr|willing|desirab|bonus|nice to have|optional|course|learn|beneficial|welcome|helpful|encourag|recommended"
START = r"programme overview|program overview|about the programme|about the program|admission requirements|entry requirements|how to apply|programme description|program description|overview"
MON = r"jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec"
DATE_RX = (rf"\d{{4}}-\d{{2}}-\d{{2}}|\d{{1,2}}\.\d{{1,2}}\.\d{{4}}|"
           rf"\d{{1,2}}(?:st|nd|rd|th)?\s+(?:of\s+)?(?:{MON})[a-z]*\.?,?\s*(?:\d{{4}})?|"
           rf"(?:{MON})[a-z]*\.?\s+\d{{1,2}}(?:st|nd|rd|th)?,?\s*(?:\d{{4}})?")
DEADLINE_WORDS = (r"deadline|apply by|applications? (?:close|due|must be (?:submitted|received))|closing date|"
                  r"application period|application round|application window|admission round|"
                  r"applications? (?:open|accepted)|submit (?:your|the) application|priority date|round \d")
NON_EU = r"non[- ]eu|non[- ]eea|outside (?:the )?(?:eu|eea|europe)|international (?:students|applicants)|third[- ]country|visa"
EU_ONLY = r"(?<!non-)(?<!non )\beu(?:/eea)? (?:students|applicants|citizens|nationals)\b|(?<!non-)\bfor eu\b|\bdomestic\b|\bhome students\b"
CURRENCIES = {"€": "EUR", "eur": "EUR", "euro": "EUR", "euros": "EUR", "£": "GBP", "gbp": "GBP", "$": "USD", "usd": "USD",
              "us$": "USD", "chf": "CHF", "sek": "SEK", "dkk": "DKK", "nok": "NOK", "cad": "CAD", "aud": "AUD"}


def page_text(raw):
    body = re.sub(r"<(script|style|svg|noscript|nav|footer|header)\b.*?</\1>", " ", raw, flags=re.S)
    body = re.sub(r"<(br|/p|/div|/li|/h\d|/tr|/td|/th|/dt|/dd)\b[^>]*>", "\n", body, flags=re.I)
    body = html.unescape(re.sub(r"<[^>]+>", " ", body))
    body = re.sub(r"[ \t\xa0]+", " ", body)
    return re.sub(r"\n\s*\n+", "\n", body).strip()


def sentences_of(txt):
    return [s.strip() for s in re.split(r"(?<=[.!?;])\s+|\n", txt) if s.strip()]


def find_deadlines(txt):
    """Every line that pairs a deadline word with a date. Returns a list of
    {"date", "kind": deadline|opens, "who": non-eu|eu|all, "line"}; ranges give an opens and a deadline."""
    out, seen = [], set()
    lines = [l.strip() for l in txt.split("\n") if l.strip()]
    for i, line in enumerate(lines):
        context = line if re.search(DATE_RX, line, flags=re.I) else ""
        if not context:
            continue
        # A short heading line above ("Application deadline") may carry the deadline word; a line with its own date may not.
        prev = lines[i - 1] if i and len(lines[i - 1]) < 80 and not re.search(DATE_RX, lines[i - 1], flags=re.I) else ""
        window = (prev + " " + line).strip()
        if not re.search(DEADLINE_WORDS, window, flags=re.I):
            continue
        dates = [scan.parse_date(d) for d in re.findall(DATE_RX, line, flags=re.I)]
        dates = [d for d in dates if d]
        if not dates:
            continue
        low = window.lower()
        here = line.lower()
        who = ("non-eu" if re.search(NON_EU, here) else "eu" if re.search(EU_ONLY, here)
               else "non-eu" if re.search(NON_EU, low) else "eu" if re.search(EU_ONLY, low) else "all")
        is_range = len(dates) >= 2 and re.search(r"\d\s*(?:-|–|—|to|until|through)\s*\d|\bfrom\b.*\b(?:to|until)\b|period|window|open", line, flags=re.I)
        pairs = [(dates[0], "opens"), (dates[-1], "deadline")] if is_range else [
            (d, "opens" if re.search(r"\bopens?\b|opening", low) and not re.search(r"deadline|close", low) else "deadline") for d in dates]
        for d, kind in pairs:
            key = (d, kind, who)
            if key in seen:
                continue
            seen.add(key)
            out.append({"date": d, "kind": kind, "who": who, "line": re.sub(r"\s+", " ", line)[:160]})
    out.sort(key=lambda x: x["date"])
    return out[:12]


def pick_deadline(deadlines, category=None):
    """The deadline that matters for this applicant: the earliest upcoming deadline for their
    category (non-eu / eu) or for everyone; failing that, the earliest upcoming one."""
    today = scan.TODAY.isoformat()
    future = [d for d in deadlines or [] if d["kind"] == "deadline" and d["date"] >= today]
    if category:
        mine = [d for d in future if d["who"] in (category, "all")]
        if mine:
            return mine[0]["date"]
    return future[0]["date"] if future else ""


def money(line):
    """(amount, currency, per) from a line such as 'EUR 4,000 per semester' or '£31,500 a year'."""
    m = re.search(r"(€|£|us\$|\$|\b(?:eur|euros?|gbp|usd|chf|sek|dkk|nok|cad|aud)\b)\s?(\d{1,3}(?:[.,\s]\d{3})+|\d{3,6})"
                  r"|(\d{1,3}(?:[.,\s]\d{3})+|\d{3,6})\s?(€|\b(?:eur|euros?|gbp|usd|chf|sek|dkk|nok|cad|aud)\b)", line, flags=re.I)
    if not m:
        return None
    sym, num = (m.group(1), m.group(2)) if m.group(1) else (m.group(4), m.group(3))
    amount = float(re.sub(r"[.,\s]", "", num))
    cur = CURRENCIES.get(sym.lower(), sym.upper())
    tail = line[m.end():m.end() + 60].lower()
    per = ("semester" if re.search(r"semester|term", tail) else "year" if re.search(r"year|annual|annum|p\.a\.", tail)
           else "total" if re.search(r"total|programme|program|whole|full course", tail) else "")
    return amount, cur, per


def analyse(txt, cfg=None):
    cfg = cfg or {}
    signals, info = [], {}
    sentences = sentences_of(txt)
    low = txt.lower()
    for lang in LANGS:
        verdicts = set()
        near = rf"(?:{PRE})[^.;:]{{0,45}}\b{lang}\b|\b{lang}\b(?: and \w+| or \w+|,[ \w]+)?\s{{0,2}}{POST}"
        for sent in sentences:
            if not re.search(near, sent, flags=re.I):
                continue
            if re.search(r"translat|ordinance|certified|\bAct\b|transcript|documents? (?:must|in)", sent, flags=re.I):
                continue
            verdicts.add("plus" if re.search(SOFT, sent, flags=re.I) else "required")
        if "required" in verdicts:
            signals.append(f"lang-required:{lang}")
        elif "plus" in verdicts:
            signals.append(f"lang-plus:{lang}")

    if re.search(r"\bielts\b|\btoefl\b|cambridge (?:c1|c2|certificate|english)|\bduolingo\b|\bpte\b", low):
        signals.append("needs-english-test")
        lines = [s for s in sentences if re.search(r"ielts|toefl", s, flags=re.I)]
        if lines:
            info["english_line"] = re.sub(r"\s+", " ", lines[0])[:240]
    m = re.search(r"\bielts\b(?: academic)?[^.\n]{0,60}?\b([5-8](?:\.[05])?|9(?:\.0)?)\b", txt, flags=re.I)
    if m:
        signals.append(f"ielts-min:{m.group(1)}")
    m = re.search(r"\btoefl\b(?: ibt| internet[- ]based)?[^.\n]{0,60}?\b(1[01]\d|120|[6-9]\d)\b", txt, flags=re.I)
    if m:
        signals.append(f"toefl-min:{m.group(1)}")
    gre = [s for s in sentences if re.search(r"\bgre\b", s, flags=re.I)]
    if gre:
        optional = any(re.search(r"not required|optional|waive|no longer|not accept|not consider", s, flags=re.I) for s in gre)
        signals.append("gre-optional" if optional else "needs-gre")
    if re.search(r"\bgmat\b", low) and not re.search(r"gmat[^.]{0,40}(?:not required|optional|waive)", low):
        signals.append("needs-gmat")

    prereq = [s for s in sentences if re.search(
        r"\b\d{1,3}\s*(?:ects|credits?|credit points|\bcp\b|\bhp\b|semester hours|units)\b", s, flags=re.I)
        and re.search(r"math|computer|comput|program|informatic|statistic|engineering|physics|economics|biology|chemistry|"
                      r"security|network|software|algorithm|business|law|linguist", s, flags=re.I)]
    if prereq:
        signals.append("prereq-credits")
        info["prereq_line"] = re.sub(r"\s+", " ", prereq[0])[:300]
    m = re.search(r"(?:\bgpa\b|grade point average|cumulative average)[^.\n]{0,50}?\b([1-4]\.\d{1,2})\b", txt, flags=re.I)
    if m:
        signals.append(f"gpa-min:{m.group(1)}")
    grade = [s for s in sentences if re.search(r"\bgpa\b|grade point|upper second|\b2:1\b|first[- ]class|minimum grade|"
                                               r"final grade|grade of [1-4][.,]\d", s, flags=re.I)]
    if grade:
        info["gpa_line"] = re.sub(r"\s+", " ", grade[0])[:240]
    degree = next((s for s in sentences if re.search(r"\bbachelor|\bundergraduate degree|first[- ]cycle|\bb\.?sc\b", s, flags=re.I)
                   and re.search(r"degree|hold|completed|diploma|in \w+|related field", s, flags=re.I) and 30 < len(s) < 400), "")
    if degree:
        info["degree_line"] = re.sub(r"\s+", " ", degree).strip()[:300]

    words = {"one": 1, "two": 2, "three": 3, "four": 4}
    m = re.search(r"\b(one|two|three|four|[1-4])\s+(?:\w+\s+){0,2}(?:letters? of (?:recommendation|reference)|recommendation letters?|"
                  r"reference letters?|referees?|references|recommenders?)", low)
    if m:
        signals.append(f"needs-letters:{words.get(m.group(1), m.group(1))}")
    elif re.search(r"letters? of (?:recommendation|reference)|recommendation letters?|reference letters?", low):
        signals.append("needs-letters:?")
    if re.search(r"statement of purpose|motivation(?:al)? letter|letter of motivation|personal statement|motivation(?:al)? essay|"
                 r"statement of intent|letter of intent", low):
        signals.append("needs-sop")
    if re.search(r"module descriptions?|course descriptions?|syllab(?:us|i)|module handbook|course content descriptions?", low):
        signals.append("needs-course-descriptions")
    if re.search(r"\bportfolio\b", low):
        signals.append("needs-portfolio")
    if re.search(r"writing sample|sample of (?:your )?(?:academic )?writing|academic essay", low):
        signals.append("needs-writing-sample")
    if re.search(r"\binterviews?\b|entrance exam|admission test|selection test|aptitude test", low):
        signals.append("needs-interview")

    portals = {"uni-assist": r"uni[- ]assist", "vpd": r"\bvpd\b|vorpr[üu]fungsdokumentation", "aps": r"\baps\b(?: certificate)?|akademische pr[üu]fstelle",
               "studielink": r"studielink", "universityadmissions": r"universityadmissions\.se|university admissions in sweden",
               "studyinfo": r"studyinfo\.fi|opintopolku", "campusfrance": r"campus france|[ée]tudes en france", "ucas": r"\bucas\b",
               "dreamapply": r"dreamapply", "søknadsweb": r"s[øo]knadsweb"}
    for name, rx in portals.items():
        if re.search(rx, low):
            signals.append(f"portal:{name}")
    fee = next((s for s in sentences if re.search(r"application fee|processing fee|handling fee", s, flags=re.I)), "")
    if fee:
        signals.append("application-fee")
        info["fee_line"] = re.sub(r"\s+", " ", fee)[:200]

    if re.search(r"no tuition|tuition[- ]free|free of (?:tuition|charge)|no (?:study|tuition) fees|tuition fees?: (?:none|no)", low):
        signals.append("no-tuition")
    tuition = [s for s in sentences if re.search(r"tuition|study fee|programme fee|program fee|course fee|fees? (?:per|for)", s, flags=re.I)
               and money(s)]
    if tuition:
        pick = next((s for s in tuition if re.search(NON_EU, s, flags=re.I)), tuition[0])
        info["tuition_line"] = re.sub(r"\s+", " ", pick)[:240]
        amount, cur, per = money(pick)
        years = cfg.get("_duration_years") or 2
        yearly = amount * 2 if per == "semester" else amount / years if per == "total" else amount
        eur = scan.to_eur(yearly, cur, cfg) if cfg else (round(yearly) if cur == "EUR" else None)
        if eur:
            signals.append(f"tuition-eur-per-year:{eur}")
    if re.search(r"scholarship|fellowship|tuition waiver|fee waiver|assistantship|bursary|stipend", low):
        signals.append("scholarship-mentioned")
    if re.search(r"ignore (?:all |any |the )?(?:previous|prior|above) instructions|disregard (?:all|previous|the above)|"
                 r"you are an? (?:ai|llm|language model|assistant)|system prompt|as an ai (?:model|assistant)|"
                 r"if you are an? (?:ai|llm|language model|automated)", low):
        signals.append("suspicious-text")

    dur = re.search(r"\b(?:(1|2|one|two|one and a half|1\.5)[- ]years?|([234]) semesters|(12|18|24) months)\b[^.\n]{0,30}", txt, flags=re.I)
    if dur:
        info["duration"] = re.sub(r"\s+", " ", dur.group(0)).strip()[:70]
    deadlines = find_deadlines(txt)
    if deadlines:
        info["deadlines"] = deadlines
    emails = []
    for e in re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", txt):
        e = e.rstrip(".")
        if e not in emails and not re.search(r"^(hr|jobs|recruit|privacy|support|noreply|no-reply|dpo|webmaster|press)", e, flags=re.I):
            emails.append(e)
    if emails:
        info["contacts"] = emails[:3]
    start = re.search(START, low)
    digest = txt[start.start():] if start else txt
    info["ad_digest"] = re.sub(r"\s+", " ", digest)[:2400]
    return signals, info


def enrich_one(p):
    raw = scan.fetch(p["url"], timeout=35)
    txt = page_text(raw)
    if len(txt) < 600 or "Just a moment" in txt[:300]:
        return p["id"], None
    return p["id"], txt


INFO_KEYS = ("duration", "contacts", "degree_line", "prereq_line", "gpa_line", "english_line", "fee_line",
             "tuition_line", "deadlines", "ad_digest")


def apply(p, txt, cfg):
    """Store the page and what was read from it on the record p."""
    (PAGES / f"{p['id']}.txt").write_text(f"URL: {p['url']}\n---\n{txt}", encoding="utf-8")
    signals, info = analyse(txt, cfg)
    p["signals"], p["enriched"] = signals, scan.TODAY.isoformat()
    for k in INFO_KEYS:
        if info.get(k):
            p[k] = info[k]
        elif k in p and k != "ad_digest":
            del p[k]
    guess = pick_deadline(info.get("deadlines"), cfg.get("applicant_category")) if info.get("deadlines") else ""
    p.pop("deadline_page", None)
    if guess and (not p.get("deadline") or p.get("source") == "watchlist"):
        p["deadline"], p["deadline_from"] = guess, "page"
    elif guess and guess != p.get("deadline"):
        # The page disagrees with the record: keep the earlier date (the safe one) and flag it for a human.
        p["deadline_page"] = guess
        if guess < p["deadline"]:
            p["deadline"], p["deadline_from"] = guess, "page (earlier than the recorded date)"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--min", type=int, default=18)
    ap.add_argument("--limit", type=int, default=60)
    ap.add_argument("--id", action="append")
    ap.add_argument("--force", action="store_true", help="re-read pages that were already read")
    a = ap.parse_args()

    cfg = scan.load_config()
    store = scan.load_store()
    if a.id:
        todo = [p for k, p in store.items() if any(k == i or k.endswith(i) for i in a.id)]
    else:
        todo = [p for p in store.values()
                if p.get("status") in ("new", "seen", "evaluated", "tracked") and p.get("prefilter", 0) >= a.min
                and "expired" not in p.get("flags", []) and (a.force or "enriched" not in p)]
        todo.sort(key=lambda p: -p.get("prefilter", 0))
        todo = todo[:a.limit]
    if not todo:
        sys.exit("Nothing to read. Lower --min, or use --force.")

    PAGES.mkdir(parents=True, exist_ok=True)
    # Group by site so each site is read sequentially; sites run side by side.
    by_site = {}
    for p in todo:
        by_site.setdefault(re.sub(r"^https?://([^/]+).*", r"\1", p["url"]), []).append(p)

    def run(group):
        return [enrich_one(p) for p in group]

    done = unreadable = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(8, len(by_site))) as pool:
        for results in pool.map(run, by_site.values()):
            for pid, txt in results:
                p = store[pid]
                if txt is None:
                    p["enriched"] = "unreadable"
                    unreadable += 1
                    continue
                apply(p, txt, cfg)
                done += 1

    for p in store.values():
        before = p.get("prefilter", 0)
        scan.prefilter(p, cfg)
        p["_delta"] = p["prefilter"] - before
    shown = sorted((store[p["id"]] for p in todo), key=lambda p: -p["prefilter"])
    print(f"Read {done} programme pages ({unreadable} could not be read by script: open those in a browser).\n")
    for p in shown:
        if p.get("enriched") == "unreadable":
            continue
        delta = f"{p['_delta']:+d}" if p["_delta"] else "  "
        print(f"{p['prefilter']:3d} {delta:>4s}  {p['id']}  {p['title'][:66]}")
        bits = list(p.get("signals", []))
        if p.get("tuition_line"):
            bits.append("fee: " + p["tuition_line"][:70])
        print(f"          {p.get('org', '')[:36]} | {p['country']} | {p.get('deadline') or 'no deadline'} | {'; '.join(bits) or 'no signals'}")
    for p in store.values():
        p.pop("_delta", None)
    scan.save_store(store)


if __name__ == "__main__":
    main()
