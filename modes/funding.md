# Mode: funding

Find and track scholarships, fee waivers and assistantships for the shortlisted programmes and for the candidate's nationality. Input:
optional tracker ids or a country; with none, everything tracked and open.

Read `profile/profile.yml` (nationality, applicant category, budget,
`needs_scholarship`) and `reference/scholarships.md`.

1. **Per programme** (tracked or evaluated): the programme's and university's
   own funding pages. For each award: who is eligible, what it covers, how to
   apply (with the admission application or separately), the deadline, and
   whether it needs extra documents (an essay, a separate letter).
2. **Per country** in the candidate's targets: the national schemes in
   `reference/scholarships.md`, read on their own pages this session.
3. **Home country and field:** search for government, foundation and
   professional-society awards open to the candidate's nationality and field,
   in their language as well as English.
4. **Eligibility first.** Drop what they cannot get (nationality, prior
   degree, work-experience minimum, age); list each with the rule that excludes it.
5. **Track** every award worth applying for:
   `python3 scripts/ops.py add --kind scholarship --inst "<funder>" --program "<award name>" --url ... --deadline YYYY-MM-DD --notes "for A003, A005"`.
   Scholarship deadlines often fall weeks before the programme's: put them first.
6. **Budget picture.** For each tracked programme: total cost for the whole
   degree, funds the candidate has (`targets.budget.living_funds_eur_total`),
   funding awarded, and funding applied for. Show the plan with and without
   the pending awards. Label every figure with its source or as an estimate.
7. Save `reports/funding-<YYYY-MM-DD>.md`:

   | Award | Funder | Covers | For programmes | Eligible? (rule) | Deadline | Extra documents | Tracker id |

Recommend the two or three awards with the best ratio of value to effort and
the nearest deadlines. Never apply for anything; the candidate submits.
