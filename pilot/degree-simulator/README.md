# Degree simulator pilot

This [unlinked public pilot](https://solmyr1980.github.io/ucr-pathways/degree-simulator/) starts from one fictional psychology programme. The [assignment](../../docs/Degree_Simulator_Pilot_Assignment.md) authorizes this example for direct review only. The site reads one local JSON file on load. The controls select precomputed plans in memory. There is no visitor record, telemetry, form, account or external service.

## Rebuild and verify

Start in the repository root with Python 3.12 and a clean working directory. Install the tested dependencies in a virtual environment. The browser test serves the local tree at a project-prefixed address for the duration of the test.

```sh
python -m pip install openpyxl==3.1.5 numpy==2.3.5 scipy==1.17.0 playwright==1.62.0
python -m playwright install chromium
python pilot/degree-simulator/solve.py
python pilot/degree-simulator/build.py
python pilot/degree-simulator/verify.py --review
python pilot/degree-simulator/browser_test.py
```

Use `--chromium /path/to/chrome` for an installed browser, `--screenshots /path/outside/repo` for inspection and `--axe /path/to/axe.min.js` for the optional accessibility checks. The audit uses axe-core 4.10.3 as a test dependency only. Run the tests without axe as well to check for unexpected requests after page load. To explore locally, run `python -m http.server 8000 --bind 127.0.0.1` from the root and open [the local pilot](http://127.0.0.1:8000/degree-simulator/).

- [Academic basis](academics.md) explains the frozen original, workbook Git blob, [mapping](mapping.json), direct study, overlaps and depth labels.
- [Solver](solver.md) gives the candidate pool, constraints, ordered objectives, tie-breaking and proof status. [Solutions](solutions.json) preserve the full 90 inputs for inspection. Each key joins the subject, number of completed semesters and preference.
- [Review](review.md) examines the distinct schedules. [Validation](validation.md) reports independent checks, identical outcomes, timing effects and the distinction between maximizing a subject and giving it a numerical lead.
- [Progress](PROGRESS.md) records the verified checkpoints.

## Public files and updates

The [interface](../../degree-simulator/) uses the existing UCR logo, IvyMode and Inter through the relative paths in the HTML and shared brand CSS. The compiler writes only `degree-simulator/plans.json`. It includes 75 selected course entries and 45 unique plans. Index zero is the original. Each choice points to a plan and includes the original courses retained, moves, direct study, advanced study, depth and whether the displayed result meets the preference. The two subjects share no credits. The browser shows a second academic contribution in course details where applicable.

Keep the six planned terms explicit. Recheck the workbook on main before rebuilding. A changed reference or starting plan stops the build. Review the content, allocation, progression, frozen plan and cohort before updating any expected hashes. Re-run the solver and compiler twice and compare the two files byte for byte. Review all distinct plans and the explanations in [insights.js](../../degree-simulator/insights.js) for all 90 choices. The commentary depends on these offerings and allocations. Recheck the identical-plan notes in [app.js](../../degree-simulator/app.js) as well.

Only release the complete tested static directory. The regular repository publication procedure applies. Check the Pages run for that commit, load the direct URL, compare the deployed data with the build and try the controls. Confirm that the homepage and study-options pilot still work and contain no link to this page. No change to navigation, Pages configuration or production records is needed.
