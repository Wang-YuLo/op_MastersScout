# Mode: status

Tracker overview, deadlines, letters, follow-ups and decisions. Input: an optional
update in plain words ("A003 admitted", "Prof X agreed to write", "paid the fee for A005").

1. Apply any update with `python3 scripts/ops.py set <tid> ...` (statuses:
   discovered, evaluated, shortlisted, contacted, drafting, submitted,
   interview, admitted, waitlisted, accepted, declined, rejected, withdrawn,
   expired, skipped, unverified; for a scholarship row, `admitted` means
   awarded), `ops.py ref set <name> status=...` or
   `ops.py contact ... --status sent|replied`. Confirm what changed.
2. Run `python3 scripts/ops.py list`, `python3 scripts/ops.py due --days 21`,
   `python3 scripts/ops.py refs`, `python3 scripts/ops.py contacts`,
   `python3 scripts/ops.py stats` and `python3 scripts/alive.py` (flags rounds
   that closed, have not opened, or changed their deadline).
3. Rows marked `unverified` were inferred, not confirmed. Ask once what
   actually happened and update them.
4. Report briefly:
   - **This week:** deadlines (programmes and scholarships), letters due, and next actions in date order
   - **Submitted, waiting:** with days elapsed and the decision date the
     programme states; suggest a polite enquiry only after that date
   - **Missing items:** portals often ask for documents after submission;
     remind the candidate to check each portal a week after submitting
   - **Decisions:** admissions with their acceptance and deposit deadlines,
     waiting lists, rejections
   - **Funnel:** counts by status
5. With two or more admissions, offer `compare` on the offers. With an
   admission, list what follows: accept by date, deposit, visa documents,
   housing, scholarship confirmations. Accepting is the candidate's decision.
6. After three or more rejections, look for a pattern across the reports
   (selectivity, prerequisites, field, country, statement angle) and say what to
   change: targeting, the statement's thread, a gap to close. If the pattern
   points at the search itself, propose edits to `config/search.json`.
7. If saved mail is waiting in `data/inbox/mail/`, run the `inbox` mode first.
8. Run `python3 scripts/dashboard.py` and `python3 scripts/ops.py ics`; point
   to `dashboard.html`, `data/deadlines.ics`, and `python3 scripts/tui.py` for
   the terminal view.
