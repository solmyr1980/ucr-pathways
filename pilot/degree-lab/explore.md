# Explore different subjects

The first four cards reproduce the [presentation’s “find” semester](../curriculum-video/degree-choice/story-schedules.json) in the same slots. The student takes Personal & Professional Development, Introduction to Data Science, Introduction to Brain & Behavior and The Art of Rhetorical Communication. Choosing Psychology then yields nine direct courses, including the completed introduction. The rest of the degree comes from the live planner. The second semester in the presentation is an example of a student already pursuing psychology.

Each [opening](../../degree-lab/explore.json) includes the compulsory course and three 100-level introductions from three different clusters. Together the ten openings cover all six clusters. The two-semester options collectively introduce all 25 fields, including shared courses. The cards feature one direct subject per introduction. Details distinguish further direct matches from supporting study. Research Methods & Statistics and Sustainability Essentials II provide support without a direct count.

## How much depth can a student retain?

In **229 of 250** opening–subject pairs the student can take as many direct courses as in the corresponding recommended Focus plan. Each of the remaining 21 loses one course. The same results hold if students take the suggested second semester before deciding. Each comparison concerns one primary subject. Combining several can introduce additional trade-offs.

| Opening | Subjects where timing costs one direct course at either decision | Fields matching Focus |
| --- | --- | ---: |
| 1 · Data, behaviour and persuasion | Economics, Environmental studies, Sustainability | 22 |
| 2 · Markets, sustainability and the mind | None | 25 |
| 3 · Programming, law and the environment | Economics, Cognitive science | 23 |
| 4 · Economics, life science and film | Environmental studies, Sustainability, Cognitive science | 22 |
| 5 · Enterprise, politics and sustainability | Economics, Cognitive science | 23 |
| 6 · Code, behaviour and literature | Economics, Environmental studies, Sustainability | 22 |
| 7 · Markets, programming and history | Environmental studies, Sustainability, Cognitive science | 22 |
| 8 · Economics, society and the environment | Cognitive science | 24 |
| 9 · Coasts, art and the brain | Economics, Environmental studies, Sustainability | 22 |
| 10 · Programming, sustainability and behaviour | Economics | 24 |

Three deadlines explain the differences for the Fall 2026 cohort.

- **Economics falls from eight to seven** in six openings. Introduction to Economics runs only in semester 1.
- **Cognitive science falls from four to three** in five openings. Psycholinguistics runs only in semester 2 and requires Introduction to Brain & Behavior in semester 1.
- **Environmental studies falls from eleven to ten and Sustainability from nine to eight** in five openings. Spatial Planning runs only in semester 4. Students must complete Sustainability Essentials I before II, then II before Spatial Planning. Missing the first course in semester 1 delays the second until at least semester 4.

Research in a Sustainable Delta also runs only in semester 1. Its advanced partner project was intentionally omitted from the recommended Focus starts in Delta challenges and Sustainability. Missing it therefore causes no further loss against that comparison. Relative to the purely formal maximum, every opening foregoes this one additional direct opportunity in each of those two fields.

## Why these second semesters?

Students who continue exploring take a course in empirical research and another in mathematical modelling. Both have an immediate effect on their later choices. In opening 2, substituting Great Literary Works for Research Methods & Statistics closes Public Economics and Negotiation & Strategic Thinking. Replacing Mathematical Methods closes Robotics and Linear Systems. In each case the affected course runs only in semester 4 and its required introduction would come too late. The [test](explore_test.py) checks these substitutions and the timing effects of replacing either remaining course.

Where possible, the other two places protect Spatial Planning and Psycholinguistics. Otherwise they introduce subjects such as archaeology, social psychology and AI ethics. This is a deliberate compromise. The second semester leans towards quantitative study. Psycholinguistics is a 300-level course in five of the ten second semesters. Its earlier neuroscience introduction satisfies the prerequisite, and the original slide also uses this sequence. A human reviewer should judge whether the simultaneous methods load and experimental work on language are appropriate for a student still exploring.

## Progression and refinement

The first test exposed limits in the shortlists of complements. Eleven requests lacked a full schedule and six Ecology or Environmental studies plans fell below attainable depth. Extending the reviewed lists with relevant choices for scarce spring slots and advanced study resolved all 17 cases. Examples include Earth’s Resources for Ecology and Probability & Statistics for environmental risk. All ten contrasts could then be retained.

The 500 single-subject completions produced twelve advisory warnings. In six openings at each decision, students have missed first-semester programming. They can still take all seven Computer science courses, but Advanced Algorithms in semester 4 must precede Algorithms & Data Structures in semester 5. All twelve include Introduction to Programming, Linear Algebra and Logic & Discrete Mathematics before Advanced Algorithms. Programming is the formal prerequisite. The other preparation helps students work with matrices and proofs. A student who wants the usual order can start with programming in opening 3, 6, 7 or 10.

After a one-semester start, 24 advanced course placements occurred in semester 2 across the 250 single-subject plans. Fourteen were Governance of Sustainability, nine Psycholinguistics and one Money, Banking & Finance. The first course has no formal prerequisite, though applying governance frameworks and writing policy advice may be demanding. The banking course follows Entrepreneurship & Business Foundations and requires quantitative and financial reasoning. Early advanced work warrants discussion even when the rules permit it.

One four-subject test also scheduled Behavioral Economics before Microeconomics & Behavior. The student combined Economics, Life science and Film and media with Computer science after opening 4, with both Economics and Computer science primary. The Advanced Algorithms warning remained after a further switch to Computer science. All formal prerequisites held.

## Verification on 13 December 2026

Run from the repository root with the [benchmark dependencies](benchmark.md#reproduce-the-checks). Supply `--chromium /path/to/chromium` to use a local browser executable.

```sh
python pilot/degree-lab/explore.py
git diff --exit-code -- degree-lab/explore.json
python pilot/degree-lab/explore_test.py
python pilot/degree-lab/validation.py
```

The [generator](explore.py) reads the [workbook](../../data/reference/ucr_courses_enriched.xlsx) at blob `22783315e6d5510522d16a72281859dd62a05294` through the independent loader. It checks which courses can be reached from each completed prefix by following formal prerequisites and explicit offerings, ignoring competition for the same place. This gives an upper bound. In all 500 single-subject cases the browser reached that bound in an independently validated degree, certifying maximum direct depth. The [separate formal optimisation](validation.py) checks the same conclusion against the entire catalogue.

The Explore test accepted 585 schedules through both the workbook checks and the repository validator. These included 25 immediate starts, 500 single-subject follow-ups, 20 combinations of the three opening subjects, 20 four-subject plans with an outside interest and unequal priorities, and 20 further changes of focus. It checked the fixed slots, allocations and displayed loss keys. The worker also rejected a repeated prefix.

In one local Chromium 138 run, median worker times were 24.6 ms after one semester and 34.2 ms after two. The slowest of the 585 calls took 368.2 ms. These timings exclude page loading and rendering. They cannot establish speed on a physical phone, timetable compatibility or individual readiness.
