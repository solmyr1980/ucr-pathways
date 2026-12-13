# Depth, discovery and a change of focus

13 December 2026 · [Assignment](../../docs/Degree_Simulator_Six_Decisions_Assignment.md) · [Model](model.md) · [Starting plans](starting-plans.md)

## Which courses count?

Direct study requires a substantial contribution to the field. The [mapping](mapping.json) and [academic review](academics.md) distinguish those courses from preparation and other relevant work. A shared course can introduce two disciplines. In a combined programme, the solver allocates its direct credit to one of them. Every course contributes 7.5 EC once.

For Fall 2026 through Spring 2029, **available** counts direct courses with an explicit offering during the six semesters. **Feasible** asks how many can appear together in an otherwise valid degree. **Selected** counts direct courses in the recommended single-subject start. Each maximum applies to that field alone. Adding the maxima across fields would count some courses twice.

| Subject | Available | Feasible | Selected |
|---|---:|---:|---:|
| Business | 9 | 9 | 9 |
| Economics | 8 | 8 | 8 |
| Entrepreneurship | 5 | 5 | 5 |
| Leadership | 5 | 5 | 5 |
| Artificial intelligence | 7 | 7 | 7 |
| Computer science | 7 | 7 | 7 |
| Data science | 5 | 5 | 5 |
| Mathematics | 7 | 7 | 7 |
| Delta challenges | 5 | 5 | 4 |
| Ecology | 7 | 7 | 7 |
| Environmental studies | 11 | 11 | 11 |
| Sustainability | 10 | 10 | 9 |
| History | 7 | 7 | 7 |
| Law | 8 | 8 | 8 |
| Philosophy | 7 | 7 | 7 |
| Political science | 7 | 7 | 7 |
| Sociology | 4 | 4 | 4 |
| Biomedical science | 7 | 7 | 7 |
| Life science | 6 | 6 | 6 |
| Cognitive science | 4 | 4 | 4 |
| Psychology | 9 | 9 | 9 |
| Communication | 8 | 8 | 8 |
| Cultural heritage | 8 | 8 | 8 |
| Literature | 7 | 7 | 7 |
| Film and media | 7 | 7 | 7 |

The [builder](starts.py) checks each schedule against the workbook. In 23 fields the recommended plan includes every direct course, which proves that no feasible plan can offer more. For Delta challenges and Sustainability it also checks a second schedule that replaces Introduction to Data Science in semester one with Research in a Sustainable Delta (ENSSUST313). Both alternatives attain the catalogue bound.

ENSSUST313 has no formal prerequisite. The only planned offering falls in the first semester. A team must review literature, frame a partner’s question, design and execute an investigation and deliver a product or report. The choice to introduce methods and environmental study first reflects that specific demand. The recommended plans keep Introduction to Data Science and omit the project. Its level alone would be insufficient reason to exclude it. A student ready for independent research could discuss the alternative with an advisor.

The workbook at Git blob `22783315e6d5510522d16a72281859dd62a05294` opened on 13 December 2026 with all 151 course records and all six semester columns. The checks use explicit availability, earlier formal prerequisites and the 24-course degree rules. They verify the compulsory first-year course, four distinct courses per semester, 180 EC and at least six 300-level courses. All 25 starts satisfy the [advisory sequence checks](../../degree-lab/preparation.json). Actual timetable compatibility, enrolment capacity and the merits of an individual student's choices remain outside these tests.

## Psychology in the ordinary chooser

The new example asks how the brain, behaviour and social experience shape mental health across the lifespan. The gateway, Social Psychology, Psychopathology, Medical & Health Psychology, Psychodiagnostics & Psychotherapies, Lifespan Developmental Psychology and Youth Resilience to Extremism provide seven direct courses. Two further courses apply psychology to work.

- Psychology of Leading Under Pressure examines emotion regulation, identity and psychological safety. Students design a survey using psychological measures.
- Psychology of Organizations & Leadership applies evidence on personality, perception, motivation and teams to organisational problems.

Both courses can count for Leadership in a combined plan. Research Methods & Statistics in semester two unlocks both. Statistics & Experimental Methods in semester three prepares students for the later synthesis of research evidence. These methods courses do not inflate the psychology count. The other subjects introduce data analysis, physiology, qualitative research and competing accounts of mind and agency.

The [historical seven-course fixture](../degree-simulator/original.json) remains unchanged for the benchmark and device test. The new start retains 21 of its courses. Research Methods & Statistics and the two applied psychology courses take the places of Ethics, Mechanisms of Disease and Persuasive Communication. Psychopathology moves to semester four before Psychodiagnostics & Psychotherapies. Philosophy of Mind remains in semester two.

## Add Philosophy or change direction?

After the first eight Psychology courses, a student has actually studied Philosophy of Mind. Both pathways freeze those eight slots. With **two primary interests** and the default retention setting, the plan keeps 22 courses overall, with nine direct in Psychology and five in Philosophy. With **Philosophy as the new focus**, the plan keeps 11 courses overall. All seven direct philosophy courses fit. Those 11 retained courses include eight completed courses and three still to come.

The student's work on identity and consciousness continues through Free Will, Time & the Self, Philosophy of Emotion and neuropsychological perspectives on attention and perception. The new plan also asks how people justify moral and political authority. It brings in Ethics, political philosophy and the philosophical foundations of human rights. Law, Society & Justice in semester three opens Comparative Constitutional Law and Foundations of European Union Law. AI Ethics provides a case for reasoning about responsibility. Applied leadership and clinical training no longer occupy those places. The replacement count follows these choices. It is absent from the objective as a target.

A second change to Law after semester three keeps the newly adopted gateway and reaches seven direct courses. A switch to Economics after semester five can add Microeconomics & Behavior and Econometrics because this cohort took Research Methods & Statistics early. Several other economics courses have no remaining offering. Money, Banking & Finance needs a different gateway that cannot now be completed beforehand.

Changing from Psychology to Computer science after year one reaches six of seven direct courses. Robotics runs only in semester four and requires Mathematical Methods in semester two or earlier. Introduction to Programming in semester three still allows Advanced Algorithms in semester four. Algorithms & Data Structures would normally help, but its earliest available place after that programming course is semester five. The planner flags this sequence. Academic advice is especially important when the formal sequence allows a more demanding route than the recommended one.

## Computing and film together

With both subjects primary, the plan contains seven direct courses in each field. Mathematical Methods supplies preparation for Robotics. Probability & Statistics supports work with uncertainty, while Optimization Methods in AI extends algorithmic search. Introduction to Literary Studies and Perspectives on Literary Meaning support interpretation of narratives. Introduction to Western Art History and Modern Art & Modern Museums develop visual analysis. Creative Communication Laboratory gives students practice with voice and performance. Introduction to Sociology offers tools for studying institutions and representation. Personal & Professional Development completes the ten other courses.

This is one coherent pairing, and a useful check on the model. The two subjects share no direct course. By contrast, Data science and Artificial intelligence share three. Their nine distinct courses cannot supply two direct totals of five each. The model preserves that limit even when both subjects have primary priority.

## Review and reproduction

Run from the repository root with the [benchmark dependencies](benchmark.md#reproduce-the-checks). The browser tests accept `--chromium /path/to/chromium`.

```sh
python pilot/degree-lab/starts.py
python pilot/degree-lab/focus_test.py
python pilot/degree-lab/test_starts.py
python pilot/degree-lab/validation.py
```

[The objective audit](focus_test.py) compares a local Chromium worker with an [independent SciPy formulation](reference.py). The two implementations use HiGHS and share the workbook, the reviewed fields and the editorial weights. The Python formulation assigns credit with separate course, term and subject combinations and optimises the switch criteria one stage at a time. It checks equivalent objective values, allowing equally good schedules to differ.

All 125 tested schedules passed the workbook validator and matched the independent objectives. They include 25 unchanged starts after a simulated same-field decision, the two Philosophy choices, the subsequent switch to Law, all five timings for Computer science, a late Economics decision, nine formerly constrained late switches, both settings for computing and media, and 80 tests following exploration. Those 80 include 20 computing choices, 40 four-subject combinations and 20 further four-subject changes. Across the 12 computing follow-ups where students missed programming in the first semester, Mathematical Methods, Linear Algebra, Logic & Discrete Mathematics and Introduction to Programming all precede Advanced Algorithms. The warning about Algorithms & Data Structures remains.

A separate worker timing pass in Chromium 138 took 44.7 ms at the median, 99.8 ms at the 95th percentile and 338.3 ms at the maximum. All 125 responses were under 500 ms in that run. Earlier runs alongside other automated tests recorded up to three responses over 500 ms per run and a maximum of 896 ms. These measurements exclude page loading and rendering. The native objective comparisons now run after browser timing.

The broader [validation](validation.md) independently checks formal ceilings and the original regression cases. A human reviewer should assess whether the two leadership courses warrant direct credit, whether the change to Philosophy balances questions of mind and political authority convincingly and when a student would benefit from trading an advanced direct course for stronger preparation.
