# Mode: apply

Build a tailored application pack for one programme. Input: programme id,
tracker id or URL.

Needs an evaluation report; run the `evaluate` steps first if there is none.
If the fit is below 3.5, say so and ask whether to continue. If the report
shows a prerequisite `CHECK`, run `prereq` first.

Read `profile/cv.md`, `profile/courses.md`, `profile/voice.md`, the report,
`reference/documents.md`, and the programme's pages again: confirm the round is
still open for the candidate's category (`python3 scripts/alive.py`, or open
the page), the deadline and its time zone, the portal, the application fee,
and the exact list of documents, formats, word limits and file names.

1. **Track it.** `python3 scripts/ops.py track <id> --status drafting` (or
   `ops.py set <tid> status=drafting`), and set `portal`, `round`, `intake`.
   Create `output/<tid>-<slug>/`.
2. **Angle.** State in three lines: the thread from the candidate's work to
   this programme, which summary variant and headline to use, the two pieces
   of work to lead with. Ask only what the report and profile leave open: why
   this programme over similar ones, which track or courses, the career goal.
3. **CV** → `cv.md`. Select and reorder from `profile/cv.md`. Relevant
   coursework drawn from `profile/courses.md`. Mirror the programme's own terms
   where the experience honestly matches. Length and conventions per
   `reference/documents.md` and `profile/voice.md`.
4. **Statement** → follow `modes/sop.md` (statement of purpose, motivation
   letter, personal statement or essays, under the name the programme uses).
5. **Recommendation letters** → follow `modes/refs.md`: who, how many, which
   portal invitations to trigger and when, and the referee packet.
6. **Other documents** → `checklist.md`: every required item, status (have /
   adapt / request / book), where it is, who must act, by when: transcripts and
   certified translations, degree certificate or enrolment proof, grading-scale
   explanation, course descriptions (`prereq`), test reports (send official
   scores early: they take days to weeks), credential evaluation or uni-assist
   / VPD / APS if required, passport copy, portfolio or writing sample,
   application fee and how it is paid.
7. **Form answers.** Free-text portal questions → `form-answers.md`.
8. **Review as a sceptical committee member:**
   - `python3 scripts/verify.py output/<dir>/ --also <report> data/pages/<id>.txt`
     and resolve every flag: fix the draft, or confirm the item is about the
     programme and comes from the report or page. Never silence a flag by
     adding an unconfirmed fact to `profile/cv.md`; ask the candidate.
   - every remaining fact against `profile/cv.md` and `profile/courses.md`;
     remove anything not found there and list it
   - every course, professor and link against the report's sources
   - each stated requirement addressed somewhere
   - voice: apply `profile/voice.md`; run a humanizer skill if one is installed
   - word limits, language and file naming as the programme asks
   Fix what the review finds and say what changed.
9. **Convert:** `python3 scripts/make_docx.py output/<dir>/cv.md` (and the
   statement) for final layout in a word processor; export PDF there if the
   portal wants PDF.
10. `python3 scripts/ops.py set <tid> next_action="review pack and submit" next_date=<deadline minus 3 days>`.

Finish with: the files produced, the three passages to read most carefully,
open `CHECK` items, letters still outstanding, the fee, and the portal link.
The candidate submits and pays. Never fill in or submit a portal, and never
enter payment details.

When they say it is submitted: `python3 scripts/ops.py set <tid> status=submitted next_action="check portal for missing items" next_date=<in 7 days>`.
