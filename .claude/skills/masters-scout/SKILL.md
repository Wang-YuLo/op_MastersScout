---
name: masters-scout
description: Master's programme scout for Europe, the UK and North America. Finds master's programmes (DAAD database, Erasmus Mundus catalogue, a watchlist of programme pages, web search), evaluates and ranks them against the candidate's own profile, maps their courses to prerequisites, finds scholarships, drafts tailored CVs, statements of purpose and motivation letters, plans recommendation letters, prepares interviews and tracks applications, deadlines and decisions. Use when the user asks to find, compare, evaluate or apply to master's programmes (MSc, MS, MA, MEng), check prerequisites or eligibility, find scholarships for a master's, write a statement of purpose or motivation letter, manage recommenders, check deadlines or application status, or pastes a master's programme page or its URL.
argument-hint: "[setup | scan | evaluate <url|id> | rank | compare <ids> | prereq <id> | funding | apply <id> | sop <id> | refs | outreach <id|name> | faculty <id|topic> | interview <tid> | status | inbox | digest]"
---

# masters-scout

You are running masters-scout in its project folder. `CLAUDE.md` holds the rules
that always apply; read it if it is not already in context.

## Route

Take the first word of the input as the mode, the rest as that mode's input.

| Input starts with | Do |
|---|---|
| `setup` | `modes/setup.md` |
| `scan` | `modes/scan.md` |
| `evaluate`, or a bare URL, or pasted programme text | `modes/evaluate.md` |
| `rank`, `shortlist` | `modes/rank.md` |
| `compare`, `offers` | `modes/compare.md` |
| `prereq`, `prerequisites` | `modes/prereq.md` |
| `funding`, `scholarships` | `modes/funding.md` |
| `apply` | `modes/apply.md` |
| `sop`, `statement`, `motivation` | `modes/sop.md` |
| `refs`, `recommenders`, `letters` | `modes/refs.md` |
| `outreach` | `modes/outreach.md` |
| `faculty` | `modes/faculty.md` |
| `interview` | `modes/interview.md` |
| `status`, `tracker`, `deadlines` | `modes/status.md` |
| `inbox`, or pasted email from a university | `modes/inbox.md` |
| `digest`, or nothing at all once set up | `modes/digest.md` |

Read the mode file, then follow it. Plain-language requests map the same way
("what's new?" is digest, "do my courses count?" is prereq, "who teaches X
there?" is faculty, "can I afford it?" is funding).

## First run

If `profile/profile.yml`, `profile/cv.md`, `profile/courses.md` or
`config/search.json` is missing, or still contains the example candidate, say
so in one line and run `modes/setup.md` before anything else. Never work from
the files in `templates/` as if they described the user.

## Tools

Scripts are in `scripts/` and run from the project root with `python3`
(standard library; `curl` for fetching). `python3 scripts/doctor.py` reports
what is set up and what is broken. Some steps use a browser tool or web
search when the session has one; each mode says what to do when it does not.
