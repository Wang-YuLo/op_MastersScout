# Mode: refs

Plan, request and track recommendation letters across all applications. Input: optional
tracker ids or a referee's name; with none, every open application.

1. **What is needed.** For each open application in the tracker: number and
   type of letters (academic, professional), how they are submitted (portal
   invitation, email, upload by the candidate), and the deadline; take it from
   the programme pages (`needs-letters:*` signals are pointers only).
2. **Who.** From `data/recommenders.csv` (`python3 scripts/ops.py refs`) and
   the references in `profile/cv.md`: match referees to applications. Prefer
   people who know the candidate's work in the target field; a professional
   referee for programmes that value work experience. Flag applications that
   still lack enough referees.
3. **Ask.** For each referee not yet asked, draft a short request →
   `output/refs/ask-<name-slug>.md`: what the candidate is applying for, how
   many programmes and by when, how letters are submitted, and an offer of a
   packet. 4-6 weeks before the earliest deadline is the norm; say so if it is
   later than that.
   Log: `python3 scripts/ops.py ref add --name ... --inst ... --role ... --for A003,A005 --due YYYY-MM-DD --status to-ask`.
4. **Packet** → `output/refs/packet-<name-slug>.md`: the programme list with
   deadlines, submission method and links; the candidate's CV and statement
   draft; and three to five concrete things this referee saw the candidate do,
   taken from `profile/cv.md` only. Never draft the letter itself in the
   referee's name; if a referee explicitly asks for a draft, say that this is
   their call and offer a factual bullet list they can confirm.
5. **Track.** When the candidate says a request went out: `ops.py ref set <name> status=asked`;
   agreed: `status=agreed`; portal invitation sent: `status=invited`;
   letter submitted: `status=submitted`. `python3 scripts/ops.py due` lists
   letters still missing near a deadline and requests unanswered after a week.
6. **Reminders.** A week before each deadline, for every letter not
   submitted, draft one short, polite reminder. One reminder per deadline; then
   the candidate decides whether to ask someone else.
7. **Thank-you.** After decisions, offer a short thank-you with the outcome.

Never send anything; drafts go out through `mail.py draft` or the candidate's own mail app.
