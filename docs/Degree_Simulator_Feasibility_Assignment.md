# Can several interests fit into one degree?

**Technical feasibility assignment · 12 December 2026**

Build a second, unlinked prototype in [degree-lab](../degree-lab/) on the existing GitHub Pages site. Preserve the [first simulator](../degree-simulator/), its academic record, the rest of the site and the Pages configuration. Follow [AGENTS.md](../AGENTS.md), the current [Master Specification](UCR_Pathways_Master_Specification.md), [Production Instructions](UCR_Pathways_Production_Instructions.md) and [Web and LinkedIn Workflow](UCR_Pathways_Web_LinkedIn_Workflow.md). This is a fictional example for direct review. Keep personal data, private files and tracking out of the prototype.

## Approved extension · 12 December 2026

The [open-start extension](../pilot/degree-lab/starting-plans.md) supersedes the fixed start and single-decision limits below. Allow any one to four fields at the start, permit changes to every subject including psychology, and support further decisions based on the last adopted plan. Retain the original psychology route for comparison and regression tests. The four-subject limit applies to active choices, independently of subjects already completed. All other validation, privacy and publication rules continue to apply.

## Original experiment

Start with the same [psychology plan](../pilot/degree-simulator/original.json). Offer all 24 other fields in the current workbook. Let students choose up to three additional interests at one decision point after semester 1, 2, 3, 4 or 5. Each field, including psychology, can be primary, secondary or exploratory. Permit equal priorities. Reset and every change must use the original as the starting point. Multiple successive decision points and arbitrary starting subjects remain separate questions.

Use a deterministic optimizer that runs locally in the browser, with no external service. Calculate new schedules on demand. Compare two objectives after addressing the selected priorities. One should keep as much of the original curriculum as possible. The other should allow additional depth in primary subjects. Explain what happens when the student asks for more than fits. Do not equate missing a target in the chosen plan with proof that no other plan could reach it.

Use the [enriched reference](../data/reference/ucr_courses_enriched.xlsx) on current main as the sole course source. Verify the workbook and all six semester columns. Keep the immutable original prefix and its course order, six consecutive terms of four distinct 7.5 EC courses, 180 EC overall, at least six 300-level courses, first-year Personal & Professional Development, explicit planned offerings and all formal prerequisites completed earlier. Review the content of each field, its preparation and overlaps. Allocate each course only once. Support the student's ability to inspect these decisions and compare the revised plan with the original.

## How to decide whether it works

- Require full academic feasibility for every displayed solution and exact objective agreement with independently formulated offline optima on a substantial reproducible sample. Include all fields, all decision points, shared courses, combinations of two and three additional fields, unequal priorities, both objectives and late changes. Document tested coverage and residual uncertainty.
- Target less than 500 ms per desktop response and less than 2 seconds per mobile response. Separate initial download and setup from calculation. Report the distribution and exceptions. Distinguish a throttled browser from physical hardware. Include a way to run comparable checks on Alexei’s devices without transmitting any results.
- Check keyboard and touch, rapid changes, course details, mobile layout, accessibility, reset, comparison and failure states. Inspect the deployed app and verify the original remains intact. Publish the evidence, code, rebuild instructions and limitations in [the pilot directory](../pilot/degree-lab/).
- Report the result with a short human test sequence that identifies what to try and what observations would change the design decision.
