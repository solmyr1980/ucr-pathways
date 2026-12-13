# Degree Lab interaction checks

13 December 2026 · [Pilot guide](README.md) · [Academic checks](validation.md)

## What a student sees

All three browser suites passed offline. The accessibility runs covered 132 views in the standard palette without a violation of the selected automated rules. A separate forced-colour check passed on the completed Zeeland degree.

The [scenario tests](scenarios_test.py) open the real static page and worker under the GitHub Pages path. They exercise keyboard, mouse and emulated touch controls. The observations below concern what the interface displays. Separate tests check the academic model and alumni selection.

| Journey | What the browser checks |
| --- | --- |
| Focus and change of focus | The ordinary Psychology start shows nine direct courses and includes Philosophy of Mind in year one. At each of the five decision points, every field’s direct and related course citations match the completed slots. Switching to Philosophy, comparing, adopting, switching again to Biomedical science and undoing preserve the expected courses. A late switch to Computer science preserves 20 slots and can be adopted and undone. |
| Combine | Computer science and Film and media receive seven distinct courses each. Ten others remain. Both the counts and the explanation of complementary study appear in the interface. |
| Explore | The ten opening offers cycle back to the four slide courses. The first semester leads to nine Psychology courses and a subsequent change of focus. Another route keeps eight completed courses while combining Data science with Film and media. |
| Investigate | The grid starts empty. Every reveal keeps the actual semester and slot, shows the contribution and retains the earlier legend entries. The Economics step identifies the correct earlier semester for Research Methods & Statistics before its own reveal. Replay, immediate completion and restoring the original degree reproduce the slide schedule. All eight legend buttons open the corresponding course titles and contributions. Escape returns focus to the button. |
| Choose perspectives | The desktop run submits all 128 combinations through the buttons. It checks each result against the validated selection, including the last valid schedule, exact feedback and available repairs on an unsupported choice. An additional test applies a repair. Law, Political Science, Sociology and Communication can each be removed individually. |
| Alumni examples | The test checks the actual programme and institution names, employer names and headings against the matching function for the 24 courses in the displayed degree, including the other years on phones. It covers comparison, adoption, undo, failed choices, reset and the absence of lists during partial exploration and incomplete reveals. Economics with Data science shows two programmes and no employers. |

## Interaction and accessibility

The [journey tests](journey_test.py) check all 25 individual starts, the four-interest cap, an addition after two semesters, priorities, repeated decisions, undo and reset. The [historical tests](ui_test.py) reach the seven-course Psychology fixture through **Test speed**. They exercise each of 24 additions, 79 distinct course dialogs, all five timings, overlapping subjects, the last of eight rapid slider changes, held and persistent comparisons, keyboard focus, Escape and the on-device speed check. Failure tests interrupt the solver download, then submit an invalid decision and retry each time.

The review uses Chromium 138.0.7204.0 with Playwright 1.62.0 on Linux. It covers viewport widths from 320 to 1,440 CSS pixels, phone touch emulation, a 720 × 480 high-density viewport, double text size, reduced motion and a 1,280 × 720 projector layout. On the projector, the full grid fits without scrolling during the presentation. Its 24 positions remain fixed from the empty grid to the final reveal.

The normal palette uses axe-core 4.10.3 with WCAG A and AA rules through WCAG 2.2. Chromium’s forced-colour mode also has a separate visual check. In this mode axe combined the authored foreground colour with the browser’s forced white background. The captured image shows black text on white. The test samples actual rendered pixels for the panel heading and checks the numbered keys on the 23 discipline cards. Numbers tie the colours to the legend even without colour.

Physical phone usability, readability at real projection distances, assistive-technology use and browsers other than Chromium still need human review.

## Reproduce

Run from the repository root with Python 3.12. To use an installed Chromium, add `--chromium /path/to/chromium` to each Python test command. The first run disables the network after startup. The second saves review images outside the repository and runs the accessibility audit.

```sh
python -m pip install playwright==1.62.0
python -m playwright install chromium
review=$(mktemp -d)
npm install --prefix "$review" --no-save --ignore-scripts axe-core@4.10.3
for suite in ui journey scenarios
do
  python "pilot/degree-lab/${suite}_test.py"
  python "pilot/degree-lab/${suite}_test.py" \
    --screenshots "$review/$suite" --axe "$review/node_modules/axe-core/axe.min.js"
done
```
