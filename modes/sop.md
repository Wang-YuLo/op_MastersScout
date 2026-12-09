# Mode: sop

Draft a statement of purpose, motivation letter, personal statement or set of essays for one programme. Input: programme or
tracker id, plus any length or format limit.

The statement is where admissions committees decide between candidates with
similar grades. It has to come from the candidate's own material and from
reading the programme, so this mode is slower than the others by design.

1. **Brief.** From the programme pages and report: the document's exact name
   and prompt, the word or page limit, required content (some list questions to
   answer), whether a separate personal history or diversity statement is
   asked for, and who reads it (`reference/documents.md` for what each kind
   expects).
2. **Read before writing.** The curriculum, the tracks, two or three faculty
   pages and one recent paper or project from a group the candidate would
   actually work with (`python3 scripts/prospect.py author "<name>"`). Keep a
   list of links. A course, lab or person goes in only if its page was opened
   this session. Never name things from memory.
3. **Agree the thread in chat first.** Offer two or three candidate threads in
   a few lines each: the question that drives them, the two experiences from
   `profile/cv.md` that show it, what in this programme serves it, and the goal
   after. Let them choose or redirect. A thread they can defend in an
   interview beats a polished one they cannot.
4. **Write** → `output/<tid>-<slug>/statement.md` (or `motivation-letter.md`,
   `personal-statement.md`, `essay-<n>.md` to match the programme's name), in
   the voice of `profile/voice.md`, within the limit:
   - **Opening**: the question or moment that drives the application; no quotes, no dictionary definitions
   - **Preparation**: what they did that shows ability and direction (courses, projects, work), with specifics from the CV
   - **The gap**: if their background differs from the usual intake, one honest paragraph on the move and what they did to prepare (`prereq` results)
   - **Why this programme**: named courses, track, faculty or labs, thesis options, and why each matters for the thread
   - **Goals**: the next step after the degree, concrete and consistent with the programme's outcomes
   - **Fit and contribution**: what they bring to the cohort, briefly
   Answer the programme's own prompt in its own terms if it gives one; it overrides this shape.
5. **Adapt, do not clone.** When a statement exists for another programme,
   reuse the true material but rewrite the "why this programme" and goals
   paragraphs from this programme's pages. Check no other university's name,
   course or professor is left in the text.
6. **Check.** `python3 scripts/verify.py <file> --also <report> data/pages/<id>.txt`.
   Every claim about the candidate is in `profile/cv.md`; every course and
   person is in the report's sources; the word count is inside the limit.
   List the three weakest points a reader would notice, with a line on each.
7. `python3 scripts/make_docx.py <file>` to convert.

Tell the candidate plainly that the statement must be theirs: they should
rewrite any sentence that does not sound like them, and be ready to talk about
everything in it.
