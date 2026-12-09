# Application documents: what committees expect

Used by `apply`, `sop` and `refs`. Always follow the programme's own list,
limits and names first; these are defaults for when it is silent.

## The statement (name it what the programme calls it)

| Called | Common in | What it is | Typical length |
|---|---|---|---|
| Statement of purpose (SoP) | United States, Canada, many English-taught programmes | Academic and professional goals, preparation, why this programme, what you will do in it and after | 500-1,000 words, or 1-2 pages |
| Personal statement / personal history statement | UK (one document), US (a second document at some universities) | UK: the same job as an SoP. US personal history: background, obstacles, contribution to the community | UK 500-1,000 words; US 1-2 pages |
| Motivation letter / letter of motivation | Germany, Netherlands, Nordics, Switzerland, Erasmus Mundus | Why this programme, how your studies prepare you, what you want to do with it; more factual and course-specific than a US SoP | 1-2 pages, often a word limit |
| Essays / short answers | US, UK business and policy schools, some EMJMs | Answers to set questions | Each question's limit |

What makes any of them work:

- **A specific thread.** One question or problem the candidate cares about,
  shown through what they actually did (from `profile/cv.md`), leading to what
  they want to learn here and do next.
- **This programme, not any programme.** Named courses, tracks, labs or faculty
  whose pages were read this session, and why they matter for the thread.
- **The gap, faced.** A different bachelor's, a weak semester, a missing
  prerequisite: one honest paragraph on what it is and what was done about it.
- **Goals that fit the programme's outcomes.** Industry, PhD, public sector:
  say which, and be concrete about the next step.
- No flattery, no ranking talk, no life story the committee did not ask for,
  nothing the CV cannot back.

## CV for a master's application

- Academic CV, usually 1-2 pages: education first (with grades and relevant
  coursework), then projects, research, work, skills, tests, languages.
- Europe: a CV in reverse chronological order; Europass only if the programme
  asks for it. US: a résumé style is fine, one page if you have little experience.
- Mirror the programme's own terms where the experience honestly matches.

## Recommendation letters

- Count and type from the programme page: academic versus professional; some
  accept only university staff; many portals email the referee a link.
- Ask 4-6 weeks before the earliest deadline. Give each referee one packet:
  CV, transcript, the statement draft, the list of programmes with deadlines
  and links, and two or three concrete things they saw the candidate do.
- Track every referee in `data/recommenders.csv` (`ops.py ref`); remind them
  a week before each deadline. Never write a letter in the referee's name; a
  bullet list of facts they can confirm is the most to offer if they ask.

## Prerequisites and course descriptions

- Programmes that state minimum credits per subject (common in Germany,
  Sweden, Denmark, Switzerland, the Netherlands) check the transcript course by
  course. `modes/prereq.md` builds the mapping table from `profile/courses.md`.
- If the programme asks for module descriptions, collect the official ones
  from the home university (syllabus pages, course catalogue), translated if
  needed, in one PDF in transcript order.
- Credits convert roughly: 1 ECTS ≈ 25-30 hours of work; a US semester credit
  hour ≈ 2 ECTS. Taiwanese and many Asian credits are close to US semester
  hours. State the conversion used and its source.

## Transcripts, degrees and recognition

- Certified copies and official translations, as the programme specifies.
- Germany: uni-assist or a VPD for many universities; APS certificate for
  degrees from China, India and Vietnam.
- Italy: declaration of value or a CIMEA statement.
- US: some universities ask for a credential evaluation (WES, ECE) before or
  after admission.
- Grading scale explanation from the home university if the scale is unusual.

## Tests

- English: IELTS Academic or TOEFL iBT for most; some accept Duolingo or
  Cambridge; some waive the test for degrees taught in English (bring proof).
  Scores are usually valid two years; book early enough to retake once.
- GRE or GMAT: check each programme; "recommended" often means "expected".
- Language of instruction other than English: DSH, TestDaF or Goethe for
  German, DELF/DALF for French, and so on.

## Portfolio, writing sample, interviews

- Portfolio for design, architecture and some data or HCI programmes: follow
  the format exactly.
- Writing sample: an existing piece the candidate wrote, never one drafted for
  them here; `sop` can help choose and trim.
- Interviews: some EMJMs, Finnish and Dutch programmes, and many business
  schools; `modes/interview.md`.
