# Mode: compare

Compare 2-6 programmes or admission offers side by side. Input: programme or tracker ids.

For each, load its report in `reports/` (run the `evaluate` steps first for any
without one) and the country row in `reference/countries.md`.

One table, programmes as columns:

- Fit score, verdict, reach/match/safety (or "admitted" for offers)
- Degree, length, language, thesis option, intake
- Curriculum: the courses and tracks that matter for the candidate's themes
- Faculty and labs in the area; industry links and internships
- Outcomes: where graduates go (source), PhD placement if the candidate may want one
- Total cost for the whole degree: tuition for their fee status, living, fees;
  funding awarded or likely. Label estimates; give the source of each figure
- Requirements not yet met, conditions on an offer
- Effort to apply: documents to write, letters, fee, deadline, days left
- Post-study work route and its length
- Life: language outside class, visa, housing, distance from home, anything
  in `targets.deal_breakers`

Then:

1. **If only some applications fit:** which, and why.
2. **If these are offers:** which to accept, what would flip the choice, and
   the acceptance and deposit deadlines in date order.
3. The trade-offs stated plainly, including what each option costs.

Save as `reports/compare-<YYYY-MM-DD>-<slugs>.md`. Accepting or declining is
the candidate's decision; never pay a deposit or confirm a place.
