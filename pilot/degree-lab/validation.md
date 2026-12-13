# Independent checks for the five Degree Lab stories

13 December 2026 · [Pilot](README.md) · [Assignment](../../docs/Degree_Simulator_Six_Decisions_Assignment.md) · [Test code](validation.py)

## What the tests establish

The [course reference](../../data/reference/ucr_courses_enriched.xlsx) on GitHub main opened with all 151 course codes and the six required planning columns. Its Git blob is `22783315e6d5510522d16a72281859dd62a05294`. The checks use Fall 2026 through Spring 2029 only. The workbook is the sole source of course descriptions, formal prerequisites and offerings. The [subject mapping](mapping.json) and [suggested preparation](../../degree-lab/preparation.json) record academic judgments.

The tests run the shipped worker in Chromium, put the browser offline after loading and independently check each response against the workbook. They also check all complete Zeeland plans. A second check passes temporary canonical records through [the shared validator](../../scripts/validate-course-feasibility.py). Each semester must contain four courses. All 24 courses must be distinct, with six or more at 300 level and ACCPPDE101 exactly once in year one. Each course needs an explicit X for the scheduled term. A formal prerequisite must be complete before the term begins. The assignment and the repository record format specify 7.5 EC per course, totalling 180 EC. The workbook does not have a separate credits column.

When a student changes direction, the test compares the completed semesters slot by slot. A course retained in the same future semester must also retain its slot. Each direct course receives one allocation from among the eligible active subjects. Supporting courses and overlap cannot inflate the count.

## An independent test of depth

For a single field, a validated plan containing every eligible direct course reaches the catalogue ceiling. Otherwise, a separate SciPy integer programme maximises direct courses over **the full 151-course catalogue** with the same completed semesters. It omits the browser solver’s preferences for particular complements, continuity and sequencing. The test requires a certified optimum and checks the resulting schedule against the workbook before comparing the count. Both implementations use HiGHS with different models. An upper bound establishes what fits formally. It cannot establish the educational value of the alternatives.

The distinction matters for DELT and SUST. ENSSUST313 is formally available in semester one only. The two starting programmes reserve that place for preparation. The tests allow this specified one-course difference and check the identity of the omitted course. Once an Explore semester is fixed, the comparison uses both the new formal ceiling and the recommended immediate start. Each warning must correspond to an actual loss relative to starting immediately.

The first independent run found 11 exploration choices without a result and six completions one course below their formal ceiling. The reviewed lists of complementary study were too narrow for the remaining offerings. Testing every ordered pair of different single-subject starts uncovered nine further one-course shortfalls, after three or four semesters. The revised model lets a student complete suitable advanced work in a subject they have already studied. The test checks the required previous exposure and formal preparation for each such continuation.

## Desktop validation results

All 3,716 positive cases passed both academic checks. Ignoring the order of courses within each semester, these produced 3,602 distinct semester assignments. All 3,603 worker replies in this run were below 500 ms. The 112 Zeeland schedules and the historical starting fixture were checked directly.

| Scenario | Plans | With a preparation advisory | Median worker ms | 95th percentile ms | Maximum ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Single-subject starts | 25 | 0 | 7.0 | 27.3 | 91.1 |
| Computer science and Film and media | 1 | 0 | 201.5 | 201.5 | 201.5 |
| All ordered changes of focus | 3,000 | 578 | 43.7 | 137.3 | 484.6 |
| Second decision after adoption | 24 | 0 | 44.3 | 110.3 | 139.3 |
| Choose a field after one Explore semester | 250 | 6 | 30.3 | 68.9 | 498.8 |
| Choose a field after two Explore semesters | 250 | 6 | 29.1 | 68.5 | 139.9 |
| Four-field follow-ups in both modes | 40 | 12 | 30.9 | 59.4 | 146.6 |
| Recovery after a malformed prefix | 1 | 0 | 33.1 | 33.1 | 33.1 |
| Valid Zeeland choices | 112 | 1 | — | — | — |
| Original Psychology fixture | 1 | 0 | — | — | — |
| Original on-device speed cases | 12 | 4 | 39.5 | 81.2 | 81.2 |

The nine direct Psychology courses include the two leadership courses reviewed in the [academic notes](academics.md). Philosophy of Mind is in semester two. The [combined example](focus.md#computing-and-film-together) contains seven direct courses in each selected subject and ten others. All 3,000 changes from one starting subject to a different subject reached the unrestricted formal maximum given the completed prefix. In 19 of these, the solver used an additional advanced course in a previously studied subject. All 500 [Explore](explore.md) specialisations reached the formal maximum for their respective prefixes. The 16 [Zeeland](zeeland.md) combinations without sufficient course evidence offered valid adjustments that retain the selected perspectives.

### Throttled browser cross-check

At 3.61× measured CPU slowdown the shorter cross-check passed all 836 canonical cases, including all 120 switches from Psychology and all 500 single-subject completions after exploration. Its 723 worker requests each took less than two seconds. The slowest took 530.5 ms for Computer science with Film and media. Switching from Psychology took 97.95 ms at the median and 342.0 ms at most. The median for choosing a field after one Explore semester was 83.1 ms, and after two it was 68.7 ms. We excluded an earlier timing attempt because its 2.30× slowdown fell outside the calibrated range.

### What calls for academic review

A preparation advisory means that the plan lacks a recommended earlier course. The most frequent examples after a switch were Film & Text without earlier introductory film study and Sustainable Farming & Innovation without the recommended ecosystems course, each in 80 of 3,000 test cases. The single-field Explore warnings all concerned Advanced Algorithms. The one Zeeland warning concerned Behavioral Economics in the slide curriculum. The examples satisfy the published prerequisites. Advisors should judge whether maximising direct study is worth those sequencing trade-offs. These counts describe the tests and say nothing about how many real students would encounter them.

### Regression coverage

The [ordinary-start suite](test_starts.py) checked 778 plans, including all 25 singles, all 300 pairs, 25 triples, 25 four-field sets, priority and ordering changes, and subsequent decisions. The independent model matched 435 joint-start objectives and 315 revision objectives. The other 28 requests reproduced a single-subject start. The 375 initial sets all introduced every chosen subject in year one. One set produced a preparation advisory.

The historical Psychology experiment retained its original seven direct courses. The SHA-256 digest of all 876 ordered inputs and results remained `eb13eb7f8afe4b659f9d8ea7e231e93aa7943b131d30db31d32db7d40ad8c484`. All 876 browser results matched the six independent optimum components and progression tie-break. All 877 invalid credit mutations, including the original plan, were rejected. The worker rejected seven malformed settings and reproduced 272 replay results. All 136 throttled cases matched their desktop counterparts exactly. The 30 historical interface changes in each profile also matched the independent objectives. Both device tests matched all 12 sets of scores. Suites overlap and should not be added as independent degrees.

### Historical comparison on the current site

Each pass began in a fresh browser on loopback. Setup ends at worker readiness in the first two rows and at the initial historical plan in the last two. The latter includes opening **Test speed** and selecting the original Psychology example. Response time excludes setup. A rendered change includes a frame after the updated grid is ready.

| Timing pass | Responses | Setup ms | Median ms | 95th percentile ms | Maximum ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Desktop worker | 876 | 312.1 | 25.4 | 62.4 | 255.3 |
| Phone viewport, worker at 3.99× slowdown | 136 | 309.6 | 85.1 | 232.9 | 862.8 |
| Desktop rendered changes | 30 | 432.5 | 82.85 | 362.3 | 437.2 |
| Phone viewport, rendered changes at 4.20× slowdown | 30 | 2,389.2 | 247.3 | 667.7 | 1,003.6 |

All responses in this pass met the 500 ms desktop and 2,000 ms throttled targets. A run alongside several other intensive tests produced the same answers but exceeded 500 ms on the first desktop worker call (660.1 ms) and three desktop interface changes (maximum 752.3 ms). An earlier interface test during development had four desktop changes above 500 ms (maximum 1,193.7 ms). Local load matters. The 778-case ordinary-start test had a median of 25.5 ms and maximum of 258.8 ms.

## Reproduce the checks

Use the [benchmark dependencies and browser setup](benchmark.md#reproduce-the-checks). Run from the repository root. Add `--chromium /path/to/chromium` to the browser commands when using a separate Chromium installation. The throttled tests require a dedicated Linux renderer. The runs here used Chromium 138.0.7204.0, Python 3.12.16, Playwright 1.62.0, SciPy 1.17.0, NumPy 2.3.5 and openpyxl 3.1.5.

```sh
python pilot/degree-lab/validation.py --all-switches
python pilot/degree-lab/validation.py --phone
python pilot/degree-lab/test_starts.py
out="$(mktemp -d)"
python pilot/degree-lab/benchmark.py --out "$out"
python pilot/degree-lab/reference.py "$out/desktop.json"
python pilot/degree-lab/reference.py "$out/phone.json" --subset
python pilot/degree-lab/reference.py "$out/desktop-ui.json" --subset
python pilot/degree-lab/reference.py "$out/phone-ui.json" --subset
```

Without `--all-switches`, the cross-check tests switching from Psychology to each of the other 24 subjects at all five decision points. The longer run repeats that test from all 25 starting fields. The [benchmark notes](benchmark.md) describe the historical test design, clock boundaries and CPU calibration. Speed is local to the test machine. These figures cannot predict physical phone performance or public network loading time.
