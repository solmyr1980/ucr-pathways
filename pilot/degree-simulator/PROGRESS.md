# Release log

## 12 December 2026 · Academic model

Froze the original after checking feasibility and before optimization. Two independent builds reproduced all 90 choices and 45 distinct schedules including the original. The shared validator accepted 91 fixtures and rejected all 91 individually labelled credit mutations. Tests also rejected a missing prerequisite, an off-term course and a change to the completed order. The independent audit matched every public count, level, retained course total, move and preference result.

Next steps are to finish the interface and review notes, test in a browser and publish the verified files. No blocker.

## 12 December 2026 · Tested interface

[Academic checkpoint](https://github.com/solmyr1980/ucr-pathways/commit/df0420969878b63aa7ca78cc9256b8889074da29). Reviewed all 45 schedules, all 78 course allocations and the 90 explanations. The public data SHA-256 was `1eead3b9c33a3a43c1883ff7babdd6fb424699a9096673bf9ed31e3a5896b407` in both builds.

Chromium 138.0.7204.0 with Playwright 1.62.0 passed all 90 settings and 75 course dialogs. Checked completed and moved courses, keyboard and touch, rapid changes, hold, toggle, reset, year switching, reduced motion, fonts, asset requests and console errors. Inspected phone, tablet and desktop layouts and refined the narrow table, status text, card heights, comparison and movement marker. The suite covers 320 to 1440 CSS pixels, a 200% desktop zoom equivalent and text at 200%. The 17 axe-core 4.10.3 audits reported no automated WCAG A/AA violations. This does not constitute a manual screen reader audit.

The interface is ready for direct-link review. The live Pages checks remain. No blocker.
