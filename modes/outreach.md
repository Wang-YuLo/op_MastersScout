# Mode: outreach

Find the right person and draft a short message: admissions questions, faculty enquiries, or a student's view of the programme. Input: a
programme or tracker id, a professor or group name, or a question to ask.

For most master's programmes, nobody needs to be contacted before applying.
Write only when the answer changes the decision or the application. Work out
which case applies:

**A. A question only the programme can answer.** A prerequisite near miss
(attach the `prereq` table), whether a degree or test counts, conditional
admission, a deadline or fee detail the pages leave unclear. Write to the
admissions office or programme coordinator named on the programme's pages,
through the channel they ask for (some require a contact form; respect that).
Check the FAQ first: asking what the page already answers costs goodwill.

**B. A research-track or thesis master's, or a lab the candidate wants to
join.** A short enquiry to a professor whose recent work matches, only where
the programme says students choose or approach supervisors, or for
assistantship (TA/RA) questions in North America. Run `faculty` first if no
name is known.

**C. What it is really like.** A current student or recent graduate listed by
the programme (student ambassadors, alumni pages): a short note about
workload, teaching and outcomes.

For every person:

1. **Verify.** Read their page on the institution's site; for faculty, at
   least one recent paper (abstract plus enough to say something specific).
   Record the links. Take an email address only from an institutional page.
   Anything unverified stays as `[CHECK: ...]` in the draft.
2. **Brief** (faculty only) → `reports/people-<name-slug>.md`: role, group,
   current projects, three recent papers with one-line takeaways, the overlap
   with the candidate's work, and what not to claim.
3. **Draft** → `output/<tid-or-topic>/outreach-<name-slug>.md`, following the
   email rules in `profile/voice.md`. Without such rules: under 150 words; who
   they are in one line; for faculty, one specific point about the person's
   work; one question that is easy to answer; no flattery; no request for a
   call in the first message; CV attached only for faculty. Include a subject
   line, and for faculty a shorter follow-up for 7-10 working days later.
4. **Log:** `python3 scripts/ops.py contact --name "..." --inst "..." --role "..." --email "..." --tid <tid> --status drafted`.

Show the drafts in chat. Never send. For a draft the candidate approves,
`python3 scripts/mail.py draft <file>` writes an unsent `.eml` they can open in
their mail app (see `modes/inbox.md`). When the candidate says a message went
out, set the contact to `sent`. When they paste a reply, summarise it, update
the status and the report, and propose the next step.

Etiquette: one message and, for faculty, one follow-up, then stop. Do not
write to several professors in one department with the same message. Match the
country's formality (`reference/countries.md`).
