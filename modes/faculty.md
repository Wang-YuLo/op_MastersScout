# Mode: faculty

Find the faculty and research groups behind a programme or a topic, to judge a department's real strength or to pick thesis supervisors. Input: a
programme or tracker id, or a topic and optionally countries.

1. **For a programme:** list the people who teach the courses and tracks that
   matter to the candidate (curriculum and staff pages), then check each one's
   recent record: `python3 scripts/prospect.py author "<name>" --inst "<university>"`.
2. **For a topic:** `python3 scripts/prospect.py scholars "<topic>" --save`
   (`--countries NL,DE,US,...` to narrow). Try two phrasings; the ranking
   depends on the wording. Map the people found back to master's programmes
   at their universities, and add promising ones to the store
   (`ops.py program` or `ops.py watch`).
3. **Shortlist 5-8 people.** Drop industry authors and anyone whose papers
   match the words but not the theme. For each: role, group page, whether they
   supervise master's theses or take master's students in the lab, current
   projects, any "prospective students" note.
4. **Write** `reports/faculty-<programme-or-topic-slug>.md`:

   | Person | Institution, country | Why relevant (two papers or a project) | Teaches in which programme | Takes master's students? | Contact route | Sources |

   Mark every cell not read on the person's or group's own page as unverified.
5. Say what this means for the programme's score (dimension 6) and whether
   anyone is worth an `outreach` enquiry (case B), and why.

Leads from OpenAlex are starting points. Author records can be merged or split
wrongly, and a matching title is not proof of fit.
