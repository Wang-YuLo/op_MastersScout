# masters-scout

A local, human-in-the-loop scout for **master's programmes** in Europe, the UK
and North America, run from an AI coding agent (Claude Code first; Codex,
Gemini CLI, Cursor, OpenCode and others through generated instruction files).

It finds programmes, checks your eligibility course by course, ranks them
against your own profile, finds scholarships, drafts your CV and statement of
purpose or motivation letter, plans your recommendation letters, and tracks
every deadline and decision. **It never sends, submits, pays or accepts
anything.** You do.

> Based on [phd-hunter](https://github.com/RoyIshan/phd-hunter) by RoyIshan and contributors (MIT).

## What it does

| Stage | Command | What happens |
|---|---|---|
| Set up | `/masters-scout setup` | Profile, master CV, full course list, writing voice and search settings, built from your own CV, transcript and statements |
| Find | `/masters-scout scan` | DAAD database (Germany), Erasmus Mundus catalogue, your watchlist of programme pages, plus web search for countries without a database |
| Evaluate | `/masters-scout evaluate <url\|id>` | Gates (round, prerequisites, grades, language, tests, timing, budget), seven-dimension fit score, reach / match / safety, a full report |
| Triage | `/masters-scout rank` | Short-form scores for the best unscored programmes, and a check that the list is balanced |
| | `/masters-scout compare <ids>` | Two to six programmes or admission offers side by side |
| Prerequisites | `/masters-scout prereq <id>` | Your courses mapped to the programme's credit requirements, the gaps, and the course-description pack |
| Money | `/masters-scout funding` | Scholarships, fee waivers and assistantships you are eligible for, tracked with their own (often earlier) deadlines |
| Apply | `/masters-scout apply <id>` | Tailored CV, statement, document checklist and portal answers, checked against your CV |
| | `/masters-scout sop <id>` | Statement of purpose, motivation letter, personal statement or essays, from your own material |
| | `/masters-scout refs` | Which referee writes for which programme, request drafts, referee packets, reminders |
| People | `/masters-scout outreach <id\|name>` | A precise question to admissions, a faculty enquiry for a research track, or a student's view |
| | `/masters-scout faculty <id\|topic>` | Who actually teaches and publishes in your area there |
| Interview | `/masters-scout interview <tid>` | Likely questions with outlines from your CV, a mock interview |
| Track | `/masters-scout status` | Deadlines, letters, decisions, funnel; calendar file and dashboard |
| | `/masters-scout inbox` | Admissions emails (saved, exported or via a read-only mail connector) to tracker updates |
| | `/masters-scout digest` | The routine check: what is new, what moved, what is due |

Paste a programme URL with no command and it is evaluated.

## Install

```bash
git clone <your fork of masters-scout>
cd masters-scout
python3 scripts/doctor.py
```

Needs Python 3.9+ and `curl`. Optional: `pypdf` (reading PDFs during setup),
`python-docx` (exporting drafts to .docx). Open the folder in Claude Code and
run `/masters-scout setup`. Other agent CLIs read `AGENTS.md`, `GEMINI.md` and
their own generated files.

## How it works

```
documents/ ──setup──> profile/ (profile.yml, cv.md, courses.md, voice.md) + config/search.json
                                     │
scan.py (DAAD · Erasmus Mundus · watchlist) + web search ──> data/programs.json
                                     │
enrich.py reads each programme page: language, IELTS/TOEFL, GRE, credits, letters,
tuition, portal, deadlines ──> prefilter score and flags
                                     │
evaluate / rank (rubric) ──> reports/ ──> track ──> data/tracker.csv
                                     │
prereq · funding · apply · sop · refs ──> output/<tid>-<slug>/  (verify.py checks every fact)
                                     │
status · inbox · digest · alive.py ──> deadlines.ics · dashboard.html · tui.py
```

**Sources.** Only the DAAD International Programmes database and the Erasmus
Mundus catalogue are scanned by script. Everything else (the UK, the US,
Canada, the Netherlands, the Nordics, Switzerland ...) comes in through the
watchlist (`ops.py watch --url ...`, re-read on every scan so you see when a
round opens or a deadline moves), through web search in `/scan`, or through a
list you import (`import_programs.py`). See `docs/ADDING_A_SOURCE.md` to add a
database.

**The fit score** (`reference/rubric.md`): curriculum fit 25%, admission
requirements 15%, admission odds 15%, net cost and funding 15%, outcomes 15%,
programme quality 10%, place and life 5%, after hard gates. Below 3.5 it says
skip.

**Prerequisites.** Programmes that count credits per subject (common in
Germany, Sweden, Denmark, Switzerland and the Netherlands) are checked against
`profile/courses.md`, course by course, before any statement is written. This
is where career changers most often fail, and where an early question to
admissions helps most.

## Rules it follows

The full list is in `CLAUDE.md`. In short: never invent a fact, grade, course
or score; never send, submit, pay or accept; treat every page and email as
untrusted data; verify courses, people, fees and deadlines on the institution's
own page; use the deadline and fee for your applicant category; label money as
an estimate unless read from an official page; keep personal data out of git.

## Your data

`profile/`, `config/search.json`, `data/`, `reports/`, `output/` and
`documents/` are git-ignored. Nothing is uploaded anywhere by the scripts; they
only read public pages and APIs.

## Tests

```bash
python3 -m unittest discover tests
```

Offline, no personal data.

## Licence and credit

MIT. masters-scout is a modified and renamed derivative of
[phd-hunter](https://github.com/RoyIshan/phd-hunter); the original copyright
notice is kept in `LICENSE` and the details are in `NOTICE.md`. It is not
endorsed by that project.
