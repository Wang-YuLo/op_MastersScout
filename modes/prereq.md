# Mode: prereq

Map the candidate's courses to one programme's prerequisites and prepare the evidence the committee will check. Input:
programme or tracker id.

Career changers are rejected on prerequisites more than on anything else, and
many European programmes check them credit by credit. This mode makes the
mapping explicit before any statement is written.

1. **Read the rules.** The programme's admission requirements page (and the
   examination or admission regulations it links to): required bachelor's
   field, minimum credits per subject area and how the area is defined, grade
   minimums, whether conditional admission, bridging courses or a pre-master
   exist, whether module descriptions are required, and the credit unit they
   use. Quote each rule with its link.
2. **Map course by course** from `profile/courses.md`:

   | Requirement (as written) | Needed | Course(s) counted | Credits (theirs → programme unit) | Met / short by | Evidence on hand |

   Count a course under one area only, unless the rules allow double counting.
   Use the conversion recorded in `profile/courses.md`; if none, state the one
   used and mark it `CHECK`. Courses in progress count only if they end before
   the programme's cut-off date.
3. **Close the gaps.** For each shortfall: a course the candidate could finish
   before the cut-off (and whether the programme accepts it: some accept only
   university courses with credits), a bridging route the programme offers, or
   a question for admissions. Never suggest describing a course as something it
   was not.
4. **Course descriptions.** If required: list which official descriptions are
   on hand and which must be requested from the home university, in
   transcript order, and draft the request email to the department
   (`output/<tid>-<slug>/request-course-descriptions.md`).
5. **Save** `output/<tid>-<slug>/prerequisites.md` with the table, the gaps,
   the plan and the sources. Update the report's gate verdict if it changed,
   and `python3 scripts/ops.py set <tid> notes="prereq: ..."`.
6. If a gap is decisive and unclear, offer an `outreach` email to the
   admissions office asking one precise question, with the table attached.

Tell the candidate plainly where they stand: met, short by N credits in X, or unclear.
