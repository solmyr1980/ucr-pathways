# Academic validation · 12 December 2026

All 90 settings and the fictional original pass. They produce **45 distinct schedules**. The original itself occurs in six settings. All schedules fit the six planned terms, with 24 different courses, 180 EC, one first-year PPD and 6–10 advanced courses. The simulation tests academic sequencing and planned offerings. It cannot confirm timetables, places or graduation.

## Independent checks

Run `python pilot/degree-simulator/verify.py --review` from the repository root for each score and each distinct six-term schedule. Omit `--review` for the summary, or use `--model-only` before compiling the site. The verifier imports neither the solver nor the compiler.

- The verifier checks the frozen original and workbook hashes, six term columns, every planned offering, formal prerequisites, course order in completed terms and unchanged card positions. It checks every course against the relevant interests, including support and overlap. The [academic review](review.md) addresses substantive coherence and advisory sequencing.
- It writes one temporary, single-programme UCR fixture per setting plus the original. The [shared validator](../../scripts/validate-course-feasibility.py) passed all 91. A second run changed one credit value per fixture. The validator identified all 91 files by name.
- Both validators rejected Psychology of Leading Under Pressure in semester 2 without Research Methods & Statistics and Histories of Gender in an unplanned fall term. Reversing the original first semester preserves its academic validity but fails the pilot's completed-term check.
- The verifier independently recalculates both subjects' direct and advanced counts, progression, depth, preference outcome, retained courses and moves. It checks all public schedule references, baseline figures and 75 course entries against the mapping and workbook. It also compares each choice with every published alternative for that subject compatible with the same completed terms. None improves on the chosen academic objective or retention at equal academic scores. This cross-check does not replace the [solver's optimality checks](solver.md).

## What the choices show

The table gives direct courses in the new subject when that subject takes priority. Each column identifies how many semesters the student has completed. Counts include earlier direct study.

| Subject | 1 | 2 | 3 | 4 | 5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Neuroscience | 4 | 3 | 3 | 3 | 2 |
| Sociology | 4 | 4 | 4 | 4 | 1 |
| Economics | 7 | 6 | 6 | 2 | 0 |
| Artificial intelligence | 7 | 7 | 6 | 5 | 2 |
| Environmental science | 17 | 14 | 9 | 6 | 4 |
| Film and media | 7 | 7 | 7 | 7 | 3 |

Of 30 subject and timing pairs, 17 yield one schedule across the three preferences, nine yield two and four yield three. Across settings, 21 schedules appear once, nine twice, 13 three times and two six times. The two most frequent are the unchanged original and the neuroscience plan shared after semesters 2 and 3. The latter already keeps the third term intact. After semester 5, the two original neuroscience courses remain and no further direct course fits. No economics course fits then either.

A subject leads on screen when it has more direct courses and at least the same depth. A balance requires equal positive counts and equal depth. Psychology leads in 28 of 30 psychology-first settings. Five of 30 equal-weight settings reach a balance and five of 30 new-interest-first settings give the new subject the lead. **Priority governs selection. A shortfall describes the displayed result.** It does not generally prove that every possible alternative would fall short. For example, after semester 2 the best six-course economics result can coexist with nine psychology courses. Cutting useful psychology solely to make economics look larger would misrepresent that opportunity.

## Timing and trade-offs

- **Economics.** After semester 2, the statistics gateway fits in semester 4. It opens International Macroeconomics and Behavioral Economics in semester 5, followed by Microeconomics & Behavior and Econometrics in semester 6. Public Economics runs only in semester 4, too early for this route. After semester 4 the gateway next runs in semester 6. Only Business & Economy in the Age of AI and Money, Banking & Finance remain reachable. The latter needs Entrepreneurship & Business Foundations in semester 5. All preferences give the same result at both starting points. After semester 3, by contrast, equal weight yields six courses in each subject.
- **Environmental science.** After semester 2, the student can take 14 direct environmental courses, five advanced, and keep four direct psychology courses. One of the 16 remaining slots goes to Sustainability Essentials II, which supports the advanced sequence. Another goes to Psychodiagnostics & Psychotherapies, supplying the sixth advanced course. With one semester completed, equal weighting yields nine psychology and ten environmental courses with five advanced in each. Psychology first also reaches nine psychology courses but adds an eleventh environmental course at the expense of two advanced environmental courses.
- **Film and media.** After semester 4, the three preferences give psychology and film counts of 7 and 5, 6 and 6, or 5 and 7. A film-first choice uses all four fall places for film and media. The next spring includes The Documentary after Introduction to Film & Media. Waiting one more term leaves only three spring offerings.
- **Apparent gains.** Under psychology first, moving the decision from semester 3 to 4 raises sociology from two to three or film from four to five. Locking semester 4 prevents taking the statistics gateway early enough for two psychology courses in leadership. Psychology drops from nine to seven, releasing later places. In the reverse direction, a later decision can preserve more psychology when fewer new courses fit. No new-interest-first result gains direct courses by waiting. Every later plan was already feasible with the shorter frozen prefix.
