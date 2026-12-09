# Fit rubric

Used by `evaluate` (full report) and `rank` (short form). Everything is judged
against `profile/profile.yml`, `profile/cv.md` and `profile/courses.md`. Score
each dimension 1-5 with one line of evidence, then compute the weighted total.

## Step 0: gates (run first; any failure caps the total at 2.0)

| Gate | Fail when |
|---|---|
| Round | The deadline that applies to the candidate's applicant category (`eligibility.applicant_category`) has passed for their target intake, the programme takes no students that year, or it is discontinued |
| Degree level | Not a master's degree (bachelor's, PhD, certificate, short course), or a type the profile lists under `targets.not_wanted` (for example online-only, part-time, executive) |
| Prior degree | The bachelor's field cannot satisfy the stated requirement ("a bachelor's in computer science or a closely related field") and the programme names no route for other backgrounds |
| Prerequisites | Minimum credits in named subjects (ECTS, credit points, US semester hours) that `profile/courses.md` cannot reach, even counting courses that could be finished before the deadline the programme sets |
| Grades | A stated minimum (GPA, class, German grade, percentile) the candidate does not meet, where the page says it is a hard cut-off |
| Language | Teaching or admission language the candidate does not have at the level required; or an English test minimum above their score with no time to retake before the deadline |
| Tests | GRE, GMAT or an entrance exam is required and cannot be taken in time |
| Timing | The bachelor's will not be finished by the date the programme requires (some need the degree at application, others by enrolment) |
| Budget | Tuition plus living costs exceed `targets.budget` and the programme offers no funding the candidate is eligible for. Mark `CHECK` rather than fail when a scholarship decision is still open |
| Deal-breaker | Anything in `targets.deal_breakers` |

Unknown is not a pass. Mark it `CHECK`, say who can answer it (the candidate,
or the admissions office named on the page), and do not cap the score for it.

Career changers fail the Prerequisites gate more than any other. Do the
mapping course by course (`modes/prereq.md`); a near miss (a few credits
short) is `CHECK` with the gap named, not a fail, when the programme allows
conditional admission, bridging courses or a pre-master.

## Dimensions

| # | Dimension | Default weight | 5 looks like | 1 looks like |
|---|---|---|---|---|
| 1 | Curriculum fit | 25% | Core and elective courses cover the candidate's `interests.themes`; a track or specialisation matches their goal; thesis or project options in their area | Generic or off-target curriculum; the topics they care about are one elective |
| 2 | Admission requirements | 15% | Every stated requirement met from the CV, transcript and tests; documents on hand | Several requirements unmet, conditional at best, or a document cannot be produced in time |
| 3 | Admission odds | 15% | Profile at or above typical admits (stated GPA ranges, class profile, cohort size versus applicants); background matches who they admit | Very selective and the profile sits below the stated range, or the programme reads as built for another background |
| 4 | Net cost and funding | 15% | Total cost (tuition for the candidate's fee status + living − realistic funding) within budget; scholarships or assistantships they qualify for | Well over budget with no funding route they are eligible for |
| 5 | Outcomes | 15% | Published graduate outcomes in the candidate's target (industry roles, PhD placements); internships or industry thesis; strong post-study work route in that country | No outcome data, weak links to the target career, short or no post-study work right |
| 6 | Programme quality and structure | 10% | Active faculty publishing in the area; labs or centres; duration and format suit the candidate; thesis or research option if they want a PhD later | Thin faculty in the area, unclear structure, accreditation or recognition doubts |
| 7 | Place and life | 5% | Preferred country, workable language outside class, clear visa route, affordable housing | High living cost against budget, language barrier, visa obstacles, housing shortage |

Total = sum(weight × score), one decimal. If `rubric_weights` is set in the
profile, use those weights and say so in the report.

In short-form ranking, dimension 5 is a neutral 3 unless outcome evidence was
read, and dimension 3 is a neutral 3 unless the programme publishes admission
statistics.

## Verdict bands

- **4.3 - 5.0 Apply, priority.** Prepare early; write to the admissions office about any `CHECK`.
- **3.8 - 4.2 Apply.** Tailor the statement; address the main gap.
- **3.5 - 3.7 Maybe.** Apply as a safety or only if the application is cheap (fee, documents).
- **Below 3.5 Skip.** Say which dimension sank it.

## Building the list

A master's application list is a portfolio, not a ranking. After scoring,
label each programme **reach** (odds score 1-2), **match** (3) or **safety**
(4-5) and check the list has some of each, that the cheapest realistic option
is on it, and that application fees and document work fit the candidate's time
and money (`targets.max_applications`).

## What an honest evaluation names

- The single strongest reason the candidate would be admitted.
- The single most likely reason they would not be.
- What would change the score (a prerequisite answer from admissions, a test result, a scholarship decision).
- What was not read or could not be verified.
