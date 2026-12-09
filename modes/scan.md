# Mode: scan

Find master's programmes worth evaluating. Input: optional extra keywords or a country to focus on.

1. Run `python3 scripts/scan.py` in the background (add `--query "<kw>"` for
   each extra keyword). It searches the DAAD database (Germany), walks the
   Erasmus Mundus catalogue, and re-reads every page on the watchlist.
2. While it runs, cover what no script reaches, read-only, by web search (and
   the browser if one is available): for each preferred country without a
   database source (Netherlands, Nordics, Switzerland, UK, US, Canada ...),
   search the themes in `profile/profile.yml` with patterns such as
   `"MSc" "<theme>" site:<country domain>`, `master's <theme> <country> English-taught`,
   national portals (Study in NL, Study in Sweden, Studyinfo.fi, Study in
   Denmark), and the field's own society or department lists. Open each hit
   on the university's own site (aggregators copy details imperfectly).
   For every real, English-taught (or candidate-language) master's that fits:
   - recurring interest: `python3 scripts/ops.py watch --url ... --title ... --org ... --country ...`
     (read on every scan; deadlines picked up when published)
   - one-off: `python3 scripts/ops.py program --url ... --title ... --org ... --country ... [--deadline YYYY-MM-DD]`
   A list collected in a browser or a spreadsheet goes in with
   `python3 scripts/import_programs.py <file>`.
3. If a portal shows a verification check or a login wall, ask the candidate
   to pass it themselves or skip it; never work around it.
4. When the scan finishes, read its output. If it warns that a source returned
   0 results, report it: that parser needs fixing (`docs/ADDING_A_SOURCE.md`).
   Then run `python3 scripts/enrich.py`: it reads every promising programme
   page and flags teaching language, English test minimums, GRE, prerequisite
   credits, letters, tuition, portals and deadlines, and rescores. Say which
   pages it could not read. Then `python3 scripts/ops.py programs --min 20`.
5. Triage the new ones by title, summary and signals only:
   - dismiss obvious misses: `python3 scripts/ops.py dismiss <id> <reason>`
   - skip anything already in `data/tracker.csv`
   - note gates visible at a glance (round closed, not a master's,
     `gate-language-*`, `gate-ielts-*`, `over-budget?`, `check-prerequisites`).
     These are pattern matches: list them under "blocked or to check" with
     their topic instead of dropping them silently.
6. Report a table of at most 15: prefilter, programme, institution, country,
   deadline that applies to the candidate, days left, tuition if known, one
   line on why it might fit, flags. Nearest deadlines first among similar
   scores. Then name the 3-5 that deserve `evaluate` first.

Do not evaluate in depth here and do not draft anything.
