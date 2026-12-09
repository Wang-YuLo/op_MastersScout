# Mode: interview

Prepare for an admission interview, a selection test or a scholarship interview. Input: tracker id, and the date,
format and panel if known.

Load the tracker row, the evaluation report, the submitted pack in `output/`
(the committee read exactly that) and any people briefs.

1. **Format.** What the invitation says: length, panel, technical questions,
   a test, a presentation, a group exercise. If unclear, draft one polite
   question to the sender.
2. **The candidate's story in two minutes:** who they are, what drives the
   application, why this programme, what they will do after. Built only from
   `profile/cv.md` and the submitted statement.
3. **Likely questions with answer outlines from `profile/cv.md` only:**
   - Why this programme, why now, why this country
   - Walk us through your final project or most relevant work: problem, method, what you would change
   - Background questions for career changers: how you prepared, which gaps remain, how you will close them
   - Subject basics the programme expects (from the prerequisites): a short list to revise, with the courses that covered them
   - Which courses or track you will choose, and which faculty or lab interests you
   - Career goal and how this degree leads there
   - Teamwork, setbacks, handling workload
   - Funding and practicalities: how you will pay, visa, start date
   - For scholarships: leadership, contribution, plans to return or stay, as the scheme asks
4. **Stories.** Five or six STAR outlines from the proof points in
   `profile/cv.md`. Nothing invented, nothing embellished.
5. **If a presentation or test is requested:** outline within the time given,
   or a revision plan for the test topics with sources.
6. **Their questions for the panel:** cohort size and background, thesis and
   internship options, career support, workload, what successful students do in year one.
7. **Weak spots** from the report, with an honest line for each.

Save as `output/<tid>-<slug>/interview-prep.md`. Offer a mock interview: one
question at a time, wait for the answer, brief feedback on content and length,
then the next.

Afterwards, record what was asked and how it went in the same file, and
`python3 scripts/ops.py set <tid> status=interview notes="..."`.
