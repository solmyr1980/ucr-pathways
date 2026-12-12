# Starting subjects and successive decisions

## What the student controls

Choose one to four subjects from any of the six groups. Each begins as primary. In **Starting plan**, change the priorities, add a subject, remove one or replace the last one. Every semester can still change. With only one subject the example stays the same when its priority changes. The target changes.

**Explore a change** uses the displayed plan as the comparison point. Select how many semesters are complete, then experiment with up to four active subjects. Remove any starting subject to free a place. A completed course always stays on the transcript, even if it no longer counts towards an active subject.

**Continue with this plan** adopts the current revision, advances the decision by one semester and sets the earliest point for the next change. The comparison now uses that adopted plan. **Undo this step** returns to the preceding decision with its exact choices. Use **Reset** to clear the session. No plan is stored after reload.

## Single subjects

[The generator](starts.py) defines an academic question and a ranked set of complementary courses per field. For economics the question connects markets, public policy and individual decisions. Statistics, data analysis and political institutions complement economics. For ecology it links organisms and ecosystems to environmental change. Evolution, environmental processes and biological techniques support that question. The [course evidence](mapping.json) supplies direct eligibility and a short explanation for each course. The original psychology plan remains available unchanged.

For the other 24 examples a native SciPy integer programme selects from direct courses, ranked complements, their prerequisite chains and first-year Personal & Professional Development. It favours direct study and earlier foundations. The examples require the preparation listed in the [advisory file](../../degree-lab/preparation.json) where the course is used. When available in the pool, logic precedes algorithms, modern sociology precedes advanced social theory and cell biology precedes molecular pathology. These are editorial choices for the examples. They do not change the workbook's formal prerequisites or restrict subsequent student revisions.

The builder excludes the semester-one research project from the preferred route by penalising it in the objective. The example for Delta challenges therefore contains four direct courses. It explains the shortfall even though a fifth is listed in the catalogue. Cognitive science also has four direct courses. Psycholinguistics is planned only in semester 2 and follows Introduction to Brain & Behavior in semester 1. Sociology has four direct courses. A five-course target in these examples would overstate the available depth.

## Several starting subjects

The browser uses the union of the selected [starting curricula](../../degree-lab/starts.json). This guarantees at least one feasible starting schedule and gives each candidate a route into the plan through a selected example. The solver first maximises the [joint priority score](model.md#what-the-priorities-reward). Each course counts towards at most one subject. The second solve fixes that score and maximises the following weighted preferences.

| Preference | Points |
| --- | ---: |
| Missing an advisory preparation | −2,000 |
| First-year exposure to a selected subject | +250 per subject |
| Each source example that contains a course | +4 |
| Course scheduled in a term used by any source example | +3 |
| Course eligible for any primary subject | +6 |
| Course eligible for any secondary subject | +2 |
| First-year 300-level course | −70 |
| First-semester 200-level course | −8 |
| Progression | Twice the progression score in the model notes |

Exposure describes course content. A shared course can introduce two subjects, although the totals credit just one. The second objective encourages progression and common foundations. It offers no guarantee that every cross-disciplinary combination forms a compelling academic programme. **About this plan** gives the academic questions, course allocations and any suggested preparation for review.

## Revisions

After a decision point the previous plan supplies the baseline. The planner holds all completed courses and their positions fixed. If the student retains the same priorities under **Keep courses**, the interface reuses that verified plan and its credit map. An explicit change runs the [revision model](model.md) against the new baseline. It considers the remaining baseline courses and the entire catalogue of direct courses and formal prerequisites for the selected fields. A screening rule used to select an initial example is never imposed as a new formal prerequisite.

For a comparison the original column uses the previous allocation where it still applies. Newly selected fields can claim previously unassigned work. The revised allocation can differ when a course serves several interests. The course itself always contributes 7.5 EC once.

## Verification on 12 December 2026

- Two builds matched. The shared validator accepted all 25 starting programmes. The subject questions, mappings and sequences were checked against the unchanged 151-course reference on main.
- [Browser worker tests](test_starts.py) checked all 25 singles, all 300 pairs, 25 triples and 25 four-subject sets. Each set included first-year exposure to every chosen subject. One of these 375 initial sets had a preparation warning. Combining entrepreneurship, literature, sustainability and data science placed computer vision without earlier programming. All formal prerequisites were met.
- Including reordered choices, unequal priorities and subsequent decisions, 778 schedules passed the shared workbook validator. The [independent formulation](reference.py) agreed on both objectives for all 435 joint-start calculations and the full objective sequence for 315 revisions. The remaining 28 calculations reproduced fixed single-subject schedules. Desktop worker time across this run was 14.2 ms median and 113.6 ms maximum. This test excludes download and rendering.
- The previous 876-case outcome digest was unchanged. Those results cover the psychology example. The broader run tests all pairs and a sample of larger combinations and priority settings. Both solver implementations use HiGHS and the same underlying evidence.
- [Journey tests](journey_test.py) covered every single-subject choice and a path from economics and data science to psychology, then ecology. They checked comparison, adoption, undo, reset and the four-subject limit on desktop and emulated touch screens. These checks do not replace review by a human advisor or testing on physical phones.

Use the [benchmark dependencies](benchmark.md#reproduce-the-checks). Run from the repository root.

```sh
python pilot/degree-lab/build.py
python pilot/degree-lab/starts.py
python pilot/degree-lab/test_starts.py
python pilot/degree-lab/journey_test.py
python pilot/degree-lab/ui_test.py
```

The two interface scripts support the same screenshot and accessibility arguments listed in [interaction checks](interaction.md). The on-device speed test continues to use the 12 original reference cases so scores remain comparable across releases.
