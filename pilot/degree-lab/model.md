# How the planner chooses a schedule

The [starting plans](starting-plans.md) establish the single-field and combined examples. The [historical psychology example](../degree-simulator/original.json) remains fixed for regression testing. Each ordinary decision can use up to four active subjects. The priorities express preferences and do not create academic requirements. The [Zeeland question](zeeland.md) has its own reviewed pool and perspective rules.

## Course selection and credit

[The builder](build.py) checks the source workbook, all six planned terms and the checksum of the starting programme. It combines the workbook with the [reviewed field assignments](mapping.json) to create the [browser catalogue](../../degree-lab/catalog.json). When a student adds an interest, the planner considers the original courses, all courses with direct credit in any selected field and their formal prerequisites, recursively. A new course that earns no direct credit must be a prerequisite of a course actually selected.

Each selected course that qualifies for direct study in a chosen field counts once, including completed work. For a shared course the solver chooses one eligible field. For example, when a student selects both data science and artificial intelligence, DISDATA211 can count towards either field. The course still contributes just 7.5 EC. Supporting study earns no direct credit. A change of interests can therefore change which field receives credit for completed work while leaving the course itself in place.

## Hard constraints

The [engine](../../degree-lab/engine.js) creates one binary variable per permissible course and term. Only an explicit planned offering qualifies. Completed courses have only their original term available and must be taken. All other courses can appear at most once in the remaining terms. Four courses per term give 24 distinct courses and 180 EC from Fall 2026 through Spring 2029. Each schedule includes ACCPPDE101 in the first year and at least six 300-level courses overall.

For every required prerequisite and every possible semester of its dependent course, taking the dependent by that semester requires completing the prerequisite strictly earlier. For example, an offering of a gateway in the final semester cannot unlock a course in that same semester.

## What the priorities reward

When interests compete, the planner first maximizes total points across all chosen fields. Each direct course earns the indicated marginal points up to the field's target. A field earns its bonus once if it reaches the target with the indicated level of study.

| Priority | First | Second | Third | Fourth | Fifth | Bonus | Maximum |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| Primary | 110 | 76 | 70 | 50 | 45 | 16 with five or more courses including a 300 | 367 |
| Secondary | 96 | 65 | 58 | — | — | 12 with three or more including a 200 or 300 | 231 |
| Explore | 85 | — | — | — | — | — | 85 |

These illustrative weights give students a reason to try each field before adding depth. For example, a first course in an exploratory field earns 85 points. Going from four to five in a primary field earns at most 61, including the bonus. Several fields may have the same priority. Equal priorities do not require equal counts, since completed work, offerings and prerequisites vary. The weights express a design judgment and have no standing as UCR degree rules or measures of learning.

## Adding an interest

For an additive revision the planner maximizes each criterion in order. A later gain can never offset a loss on an earlier criterion.

1. Total points across fields.
2. In `deepen` mode, the total direct count in all primary fields, including study beyond five. In `keep` mode this criterion is zero.
3. Number of original courses retained, including those moved to other terms.
4. Fewest gaps in [advisory preparation](../../degree-lab/preparation.json). Each selected target without at least one listed course in an earlier term adds one gap. For instance, the engine prefers DISDATA211 before DISDATA311. These preferences extend the [first pilot's progression review](../degree-simulator/solve.py) and never exclude a formally feasible sequence.
5. Number of original courses retained in their original terms.
6. Smallest total absolute change in semester number across retained courses.
7. For remaining ties, favor introductory study early and advanced study late. Sum `(term − 4) × (level − 2)` over all selected courses, with levels 1, 2 and 3.

The worker reports the first six criteria as integers, with gaps and distance negated. It applies the seventh internally. Sorted field keys, sorted course codes, increasing semester numbers, a single solver thread and a fixed seed make the result reproducible with the shipped build. Several schedules may attain exactly the same objectives. Another solver version may select a different tie. Each retained course in its original term keeps its original slot, preserving the completed semesters in full. Other courses fill open slots by level and then code.

## Changing focus and finishing an exploration

Both decisions keep the completed prefix fixed and use the selected subjects’ [starting courses](../../degree-lab/starts.json), further reviewed complements in the [builder](starts.py) and formal prerequisites. A change of focus also keeps the previous plan available. Any candidate that enters solely through a prerequisite chain must unlock a course actually taken.

The first objective gives a single focus the greatest direct count. The coefficient 400 exceeds the maximum single-field priority score of 367, so a bonus can only decide a tie in depth. With several interests, the first objective follows the joint priority score, then maximises primary count if **Go deeper** is chosen.

The second objective evaluates academic fit. It uses the weights in the [joint starts table](starting-plans.md#several-starting-subjects) with the following changes.

- Replace the course and timing preferences for the source examples with six points plus four per source example containing the course. An additional reviewed alternative outside the examples gets five instead. Direct contributions retain their priority points. Explicit support for any active field adds two.
- If a Computer science student missed first-semester programming, reward Logic & Discrete Mathematics and Linear Algebra before semester four by 12 points each. Both help prepare for the only offering of Advanced Algorithms. Programming must precede that course. Earlier Algorithms & Data Structures remains advisory and a gap is still shown.
- For a change after at least three semesters, a 300-level continuation can also enter from another field. The student must have completed at least two direct encounters with that field and any prerequisite of the proposed course. These are pilot selection criteria. They confer no formal status. A penalty of 1,000 per such addition makes this a fallback for depth and preparation. The worker identifies every use. The earlier encounters are checked for content even if the course received its single credit elsewhere.
- After exploration the second objective includes twice the progression score. For an explicit switch, progression serves as the final tie-break in a separate third objective.

The third objective, used only for a change of focus, holds both prior optima fixed. It favours more original courses, more unchanged placements, less movement and then stronger progression. Its integer score is `((retained × 25 + unchanged) × 121 − distance) × 73 + progression`. A higher number of replacements never earns a reward.

The [independent objective tests](focus_test.py) check all three stages. The returned score vector keeps the six diagnostics described above, in the same order. For a single focus after exploration or a switch, its second entry reports the direct count even in balance mode. Total retention after exploration simply counts the completed courses.

## Why extend the pool?

A first pass found 17 exploration cases with too few appropriate options to reach the formal ceiling or complete the degree. Nine later switches fell one course short. The following additions in [the builder](starts.py) expand follow-up choices without changing ordinary starts.

| Field | Relevant work in the expanded pool |
| --- | --- |
| Business | Governance of Sustainability examines markets and collective decisions. Public Policy Analysis uses a commodity case to study policy across jurisdictions. Both complement international business and governance. |
| Sociology | Comparative Constitutional Law examines participation and rights. AI Ethics addresses fairness and responsibility. Media & the Environment examines public interpretations of environmental problems. |
| Life science | Research Methods & Statistics supports empirical design. Sustainable Farming & Innovation links biological production to biodiversity, aquaculture and alternative proteins. |
| Ecology | Earth’s Resources studies interventions such as waste storage and carbon capture. Mathematical Methods and Probability & Statistics support uncertainty estimates and empirical analysis of ecological systems. |
| Environmental studies | Mathematical Methods and Probability & Statistics prepare students to quantify uncertainty in observations and risk estimates. |

For example, after four semesters of History a student may need all six advanced courses in the last eight places. European Union Politics can continue completed political study and free the two other places for direct Mathematics. Without that option the earlier pool could supply only one mathematics course in a complete degree. This mechanism continues actual prior study. It creates no direct credit in the new field.

## Solving and checking

The [module worker](../../degree-lab/worker.js) loads the catalogue, advisory list, local solver and starting examples in parallel. It signals readiness once all four resources are available. Each request creates a fresh binary model. For additive changes the first solve maximizes `(points × 25 + extra) × 25 + retained`. Both lower criteria range from zero to 24. The engine then fixes the three results individually and maximizes `((−gaps × 25 + unchanged) × 121 − distance) × 73 + progression`. At most 24 courses can remain unchanged, 24 moves can span at most 120 semesters in total and progression lies between −36 and 36. Each multiplier therefore exceeds the full span of the next component. Both objectives use exact integers well within JavaScript's safe range.

Each solve requires optimal status, a feasible primal solution and a zero reported gap. The engine checks each binary value within 0.000001, then verifies every constraint on the rounded values and compares the objective with the solver's result within 0.01 points. It checks the fixed criteria, reconstructs the schedule and independently recomputes its six reported scores, allocations, progression gaps and hard requirements. A failed check or a ten-second solver timeout at any stage returns an error. It establishes no academic limit.

Optimality applies only to the selected starting plan, cohort, evidence, course pool, field mapping and preference model. A shortfall in one field can follow from a better combined result. Establishing that no more study is possible in that field alone would require a separate calculation.

## Local solver assets

The static site uses the MIT-licensed npm package `highs@1.16.0` ([license](../../degree-lab/LICENSE.txt)). From the package's `build` directory, copy `highs.mjs` as `degree-lab/highs.js` and compress `highs.wasm` with `gzip -9n -c` to produce `degree-lab/solver.bin`. The uncompressed WebAssembly SHA-256 is `69a85477acde13876c8fe83357959724e795abdfd144af0531f920d41b5f813e`. The worker decompresses and instantiates these local bytes directly. It needs a browser supporting module workers, WebAssembly and gzip decompression through DecompressionStream. The planner makes no request to a remote calculation service.
