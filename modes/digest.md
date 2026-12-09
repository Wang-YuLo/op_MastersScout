# Mode: digest

The routine check, short enough to run every few days or on a schedule.
No input.

1. `python3 scripts/scan.py` then `python3 scripts/enrich.py`.
2. `python3 scripts/ops.py due --days 21` and `python3 scripts/alive.py`.
3. Report in under 25 lines:
   - **New and promising:** up to 8 programmes first seen in this run,
     prefilter 20 or more and no gate flag: programme, institution, country,
     deadline, tuition if known, one line on why. Deadlines inside 21 days first.
   - **Watchlist changes:** rounds that opened, closed or changed their deadline.
   - **Blocked but on-topic:** up to 3 new programmes stopped by a gate flag.
   - **Due:** deadlines (programmes and scholarships), letters and actions from the tracker.
   - **Source health:** any source that returned nothing.
4. Recommend at most two things to do next (usually `evaluate <id>` on the
   best new programme, or the nearest deadline or missing letter).
5. `python3 scripts/dashboard.py`.

If nothing new clears the bar, say so in one line. Do not pad.
