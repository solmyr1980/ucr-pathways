# Combining interests in a UCR degree

[Open the unlinked pilot](https://solmyr1980.github.io/ucr-pathways/degree-lab/) · [Assignment](../../docs/Degree_Simulator_Feasibility_Assignment.md) · [First simulator](https://solmyr1980.github.io/ucr-pathways/degree-simulator/) · [Progress](PROGRESS.md)

The pilot asks whether students can explore several new interests at once and get an academically feasible answer quickly. It calculates a fresh plan in the browser, including on a static GitHub Pages site. It collects no choices or test results. The unlinked address is public.

Students can start with one to four of the 25 subjects. Choose **Build my plan** and edit the subjects and priorities while all six semesters are open. Select **Explore a change** to keep this plan for comparison. Move the semester slider and change subjects. **Continue with this plan** advances to a later decision, while **Undo this step** returns to the preceding one.

## Test an open start

Try **Economics** and **Data science** together. With both primary, the starting plan has eight economics courses and five data science courses. Select **Explore a change**, leave the first two semesters fixed and add **Psychology**. Check **Show original**. The first eight courses should be identical. Continue with the revised plan. The first twelve courses are now fixed, including any semester-three changes. Undo should bring back the previous eight-course lock.

See [starting plans and validation](starting-plans.md) for all 25 example curricula, how the planner combines subjects, the limits of the evidence and the new tests.

## Reproduce the psychology example

Select **Reset** and **Try the psychology example**. This optional route opens the previous experiment directly.

1. Select **Try Economics + AI**. Read the totals and try **Show original**. The first eight courses should stay fixed. Select a coloured course to check why it counts.
2. Select **Go deeper**. Decide whether the extra psychology study is worth giving up two more original courses. Inspect the two leadership courses that contribute to psychology. Do their descriptions justify counting them?
3. Return to **Keep courses**. Move **Completed semesters** to 4, then 5. Open **See trade-offs** and expand the timing explanation for Economics. Check whether a student could explain why the plan still fits six semesters while the Economics target becomes unreachable.
4. Return to semester 2. Add **Data science** and make both it and **Artificial intelligence** primary. Machine learning, computer vision and deep learning can each contribute to either field. The fields share three of nine distinct courses. A five-course target for each would need ten. Check whether the display makes that limit clear.
5. On a computer and a physical phone, choose **Test speed** and **Run test**. Keep the tab active. All 12 sets of scores should match. Look for 12 under 500 ms on the computer and 12 under 2,000 ms on the phone. For any failure record the device, browser and results, or take a screenshot. Also note a slow initial load or an awkward control. Initial loading is separate from the speed test.

### Expected results for the example

| Completed semesters | Choice | Psychology | Economics | AI | Original courses retained |
| ---: | --- | ---: | ---: | ---: | ---: |
| 2 | Keep courses | 5 | 5 | 3 | 15 |
| 2 | Go deeper | 9 | 5 | 3 | 13 |
| 4 | Keep courses | 5 | 2 | 3 | 17 |
| 5 | Keep courses | 7 | 0 | 2 | 22 |

These totals include completed work. Psychology and economics are primary, AI is secondary. With two semesters left, Research Methods & Statistics comes too late to unlock further economics courses. The remaining options are Business & Economy in the Age of AI and Money, Banking & Finance. The latter requires Entrepreneurship & Business Foundations in semester 5. With only semester 6 left, every economics offering has an unmet prerequisite.

### Academic decisions to review

The workbook defines formal prerequisites. The pilot also identifies useful earlier study. It prefers to keep an original course before satisfying an advisory recommendation. In the first example, Image Processing & Computer Vision assumes practical work in Python, but the plan omits Introduction to Programming. Behavioral Economics precedes Microeconomics & Behavior. Use **See trade-offs** or the information symbol on a course to find these cases. Assess whether the planner should give preparation more weight, even if students must give up more of their original curriculum.

The model rewards breadth before further depth. Primary, secondary and exploratory targets are design choices for this pilot. They carry no official academic standing. The workbook describes planned offerings for the illustrative Fall 2026 cohort. It cannot establish timetable compatibility, availability of places, graduation or admission to further study.

## Original psychology benchmark

- The [academic review](academics.md) covers 151 course records and all 25 fields. The [model](model.md) describes the two objectives, field allocations, advisory judgements, hard checks, tie-breaks and solver build.
- The [browser benchmark](benchmark.md) includes 360 cases with one added field, all 276 pairs and 240 cases from 24 triples. The 876 desktop calculations produced 669 distinct semester assignments. All passed the independent feasibility checks. The repository validator examined the original plus all 876 fixtures and rejected all 877 corresponding credit mutations.
- A [separate Python formulation](reference.py) agreed on all six scored objectives and the progression tie-break in every case. The implementations use different interfaces to HiGHS and share the course evidence and academic assumptions. Exact course and semester choices agreed in 413 cases. The remainder reached the same optimum with other schedules. This verifies the objective calculations within the model. It does not validate the academic judgement behind every allocation.
- In 120 direct comparisons, **Go deeper** increased primary course counts 45 times and retained fewer originals 33 times. Sixty schedules stayed the same, and 15 changed without a gain in primary counts. None of the 480 matched timing comparisons improved the objective when more semesters were frozen.
- In 94 cases at least one course was eligible in multiple selected fields. In 191 cases a newly added prerequisite earned no direct count. In 154 cases the student lacked at least one suggested preparation course. All formal prerequisites were satisfied.
- The [interaction checks](interaction.md) cover desktop and touch controls, accessibility, resizing, speed checks and failure recovery. The [timings](benchmark.md) separate local loading, calculation and interface response. Throttling approximates a slower processor. Physical phone results and academic review remain important before extending this beyond the pilot.

## Rebuild and run

Use the repository root with Python 3.12 and the packages in the [benchmark instructions](benchmark.md#reproduce-the-checks). The catalogue compiler checks the Git blob of the source workbook and the frozen starting plan before building. The device script independently calculates the 12 expected score sets. The three outputs are deterministic in the tested environment.

```sh
python pilot/degree-lab/build.py
python pilot/degree-lab/starts.py
python pilot/degree-lab/device.py
git diff --exit-code -- degree-lab/catalog.json degree-lab/starts.json degree-lab/device.json
python -m http.server 8000 --bind 127.0.0.1
```

Open [the local page](http://127.0.0.1:8000/degree-lab/). The [site files](../../degree-lab/) include the solver and [license](../../degree-lab/LICENSE.txt). Serving over HTTP is needed for module workers. Changes to the reference, starting plan, priorities or field definitions require a fresh academic review and a rerun of both test suites.
