# Investigate a question

**How can Zeeland’s towns and cities adapt to rising seas?**

The [guided presentation](../../degree-lab/) and the selection with all perspectives enabled use the same 24 courses in the same slots. The student can switch off any of seven optional perspectives independently. Choosing fewer perspectives creates room for more work within the remaining ones. Choices stay in the browser.

## Reconcile the slides with the workbook

The [slide curriculum](../curriculum-video/degree-choice/schedules.json), programme `ucr-4`, matches the Fall 2026 to Spring 2029 workbook on main, blob `22783315e6d5510522d16a72281859dd62a05294`. All 24 names, codes, levels, terms and formal prerequisites check out. Each course contributes 7.5 EC. No replacements or moves were necessary. The [live presentation sequence](../curriculum-video/degree-choice/presentation/stories.py) groups the [original blocks](../curriculum-video/degree-choice/student_stories.py) into six clicks. The grid begins empty and reveals 6, 11, 15, 18, 21 and finally 24 courses. Law and Political Science appear together, as do Sociology and Communication. Each discipline retains its own label, number, colour and switch. The compulsory first-year course appears separately at the last click.

The six fixed environmental courses cover the physical problem, observation and responses. Sustainability Essentials I opens the way to Earth Observation. Climate Change and Natural Hazards, Risks & Adaptations connect rising seas to risk. Building with Nature and Living with Water bring in actual coastal interventions and Zeeland. All other perspectives apply a disciplinary question or method. A course can teach an approach the student might use in Zeeland without teaching a Zeeland case. For instance, Public Policy Analysis uses a sugar case. Its transferable contribution is the analysis of policymaking.

Three editorial decisions merit review.

- The slide places Behavioral Economics in semester 3, after its formal prerequisite Research Methods & Statistics. The pilot also recommends Microeconomics & Behavior first. That course is absent from the slide. Introduction to Economics supplies some background. The presentation keeps the slide intact. Every generated alternative that uses Behavioral Economics places Microeconomics & Behavior first.
- International Macroeconomics provides fiscal and inflation context. Free Will, Time & the Self supplies concepts of agency and responsibility. Both links are indirect. Public Economics and Ethics carry the respective questions about cost allocation and duties to future generations. The two broader context courses remain in the presentation only. They are too indirect to fill a gap created by dropping another perspective.
- Students can skip Mathematics and Statistics while retaining Economics. In that case Research Methods & Statistics remains mandatory for Public Economics and appears as preparation. Econometrics drops out. Skipping Philosophy also removes Introduction to Political Philosophy, leaving Foundations of Comparative Politics to prepare students for Public Policy Analysis. Governance of Sustainability appears only with Political Science. Some concepts inevitably cross subjects, for instance the governance questions in Living with Water. The switches remove separate academic aims.

## Selection and evidence

The [reviewed pool](zeeland_pool.py) records the role and specific potential use of each of 51 candidates, including the two presentation-only courses and Personal & Professional Development. The review drew on the enriched workbook’s profiles, disciplines, topics and methods, falling back to the official description where needed. Each code has one primary role for this question. The pool excludes general adjacency. For example, renewable-energy design concerns decarbonisation, and the semester-one Research in a Sustainable Delta project depends on a partner’s question. Neither establishes this adaptation focus. Public International Law was eligible through environmental obligations across a shared estuary, but no optimum used it. Fifty courses occur across the 112 degrees.

Each optional perspective has a minimum academic contribution. The [generator](zeeland.py) gives each a distinct bit so all 128 subsets can be checked, including the selection with no optional perspectives.

| Bit | Perspective | Required contribution when selected |
| ---: | --- | --- |
| 1 | Economics | Introduction to Economics and Public Economics |
| 2 | Mathematics and Statistics | Mathematical Methods and Probability & Statistics |
| 4 | Philosophy | Introduction to Western Philosophy and Ethics |
| 8 | Law | Law, Society & Justice |
| 16 | Political Science | Public Policy Analysis with an earlier politics introduction |
| 32 | Sociology | Social Movements & Environmental Justice |
| 64 | Communication | Communicating the Climate Crisis |

The usual four-interest solver would award credit for general subject coverage beyond this question. Instead, the generator uses the pilot’s native SciPy/HiGHS approach to optimise within the reviewed list. One binary decision assigns a course to an explicitly offered term. The model enforces six terms of four, uniqueness, at least six 300-level courses, first-year Personal & Professional Development, strictly earlier prerequisites, the environmental foundation and the selected contributions above. For these authored alternatives, it also screens for the pilot’s [recommended preparation](../../degree-lab/preparation.json). Building with Nature precedes Living with Water, Introduction to Western Philosophy precedes Ethics, and Research Methods & Statistics precedes Statistics & Experimental Methods. These are editorial decisions for this example.

The selection gives 20 points per unit of the reviewed relevance weight, 35 for keeping a slide course and 10 for retaining its term. It subtracts one point per semester a slide course moves, adds the pilot’s progression score, and discourages first-year 300s and first-semester 200s with penalties of 400 and 80 points respectively. These weights describe a preference for continuity and strong applications. They have no academic standing. None of the accepted schedules places a 300 in year one or a 200 in the first semester. A shared course staying in its original term keeps its slot. A zero solver gap is required. The static page looks up the resulting [local table](../../degree-lab/zeeland.json) immediately, with no server call.

## Read the alternatives

| Selection | What the degree emphasises |
| --- | --- |
| Full presentation (127) | Six environmental foundations and seven other perspectives connect flood risk to distribution, uncertainty, responsibility, authority, communities and public debate. The degree includes six advanced courses. |
| Economics + Mathematics and Statistics (3) | Twelve environmental courses, five in economics and six in quantitative study, plus the compulsory course. Soils & Aquifers and Marine Biology make salinity and coastal ecosystems concrete. Numerical methods and econometrics help students test estimates of risk and cost. This route gives up explicit work on legal authority and civic voice. |
| Law and Sociology (40) | Fifteen environmental courses, four in law, four in sociology and the compulsory course. Spatial Planning and Earth Observation help students identify affected places. Property rights, public participation, environmental justice and interviewing give them ways to examine who is affected and who can challenge a plan. The route lacks a dedicated probability course. |
| Political Science and Communication (80) | Fifteen environmental courses, four in politics, four in communication and the compulsory course. Students connect governance and policy implementation with climate messages and public persuasion. Here, technical evidence must inform a public decision. There is less attention to legal remedies than in the law route. |

A useful comparison is to skip Mathematics and Statistics alone (125). Research Methods & Statistics stays as a prerequisite. The three other quantitative courses and Econometrics leave. More space goes to comparative politics, private law, communication and governance. Restoring all perspectives recovers the original presentation, including its qualified supporting roles.

## Reproduce the checks

Use the [benchmark dependencies](benchmark.md#reproduce-the-checks) from the repository root. The build reopens the workbook and checks the slide grouping. It runs the shared feasibility validator before writing the browser file. The second command compares a clean rebuild byte for byte. The third audits the shipped data directly.

```sh
python pilot/degree-lab/zeeland.py
python pilot/degree-lab/zeeland.py --check
python pilot/degree-lab/zeeland_test.py
```

On 13 December 2026 the [audit](zeeland_test.py) found 112 distinct valid degrees. All 112 passed the independent workbook checks and the repository validator, including 180 EC and exact semester offerings. All 359 single removals between valid choices changed the course set and removed a course in the omitted perspective. The default had the one advisory exception described above.

For the other 16 choices, the audit established independent upper bounds even before imposing prerequisites. Eight selections offered fewer than 24 courses, six had fewer than six advanced courses, and two (Economics with Philosophy, Law with Philosophy) had only 11 possible autumn courses for 12 autumn places. These are limits of the reviewed pool for this cohort. The pilot leaves the last valid degree visible with its own subjects and offers up to three ways to add the fewest possible perspectives. All 46 suggestions retained the selected subjects and led to a verified degree. Restoring the full example remains available.

Human review should focus on whether the two broader slide courses earn their place and whether the alternatives still answer the Zeeland question. Feasibility tests cannot establish either judgement.
