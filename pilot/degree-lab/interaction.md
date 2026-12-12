# Interaction checks

12 December 2026 · Chromium 138.0.7204.0 on Linux · Playwright 1.62.0

The [browser test](ui_test.py) serves the static files locally under `/ucr-pathways/degree-lab/`. It records the actual worker messages and checks what students see against the returned schedules. The [benchmark](benchmark.md) tests the optimizer separately.

- All 24 additional subjects were selected individually. Further cases covered two and three additions, shared courses, equal and unequal priorities, all five decision points, both objectives and a late change to economics. Checks covered the original and revised totals, completed and advanced courses, targets, retention, semester order, fixed slots and formal prerequisites. The test opened 79 distinct course descriptions across the single-subject cases.
- Keyboard, mouse and emulated touch exercises covered priority changes, momentary and persistent comparison, modal focus, Escape, reduced motion, rapid changes and reset. The last of eight rapid semester changes determined the final schedule. The device test matched all six scores in each of 12 cases and left the displayed plan intact.
- Normal use continued with the network disabled after loading. The test saw no unexpected requests, missing assets or browser errors in the normal flow. A separate run delayed the solver download, returned HTTP 503 once, then sent an invalid semester to the worker. Both failures hid the schedule and offered a working retry.

The review covered widths from 320 to 1,440 CSS pixels, a 720 × 480 viewport at twice the pixel density to simulate 200% page zoom, and doubled text at 390 and 1,440 pixels. The selected year and schedule survived changes between phone, tablet and desktop layouts. Automated checks covered page overflow, clipping, focus and control size. Axe-core 4.10.3 reported no violations of its selected WCAG A and AA rules across 28 audited views of the chooser and psychology route and 16 views of the new multi-step journey. These checks leave physical devices, other browser engines and assistive-technology use for human review.

The [journey test](journey_test.py) selects all 25 starting subjects individually and exercises a combined start, two successive decisions, replacement of the final field, comparison, undo and reset at 320, 390, 820 and 1,366 CSS pixels. Both interface suites passed with and without the accessibility audit. Repeat the commands below with `journey_test.py` in place of `ui_test.py` for the extra checks.

## Reproduce

Run from the repository root in a fresh Python environment. The first run tests offline interaction. The second runs the accessibility checks and writes screenshots outside the repository. Add `--chromium /path/to/chromium` to use a specific executable.

```sh
python -m pip install playwright==1.62.0
python -m playwright install chromium
python pilot/degree-lab/ui_test.py
review=$(mktemp -d)
npm install --prefix "$review" --no-save --ignore-scripts axe-core@4.10.3
python pilot/degree-lab/ui_test.py --screenshots "$review/screenshots" \
  --axe "$review/node_modules/axe-core/axe.min.js"
```
