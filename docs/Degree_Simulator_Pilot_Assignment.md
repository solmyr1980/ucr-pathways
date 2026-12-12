# Degree simulator pilot — What if you change your mind?

**Implementation brief · 12 December 2026 · University College Roosevelt**

When asked to execute this assignment, build, test and deploy an interactive pilot in `solmyr1980/ucr-pathways`. A prospective student should be able to answer three questions within a minute. How far can I take a new interest? How much psychology can I keep? Can I do both within six semesters?

Deliver a working, unlinked site at [the pilot address](https://solmyr1980.github.io/ucr-pathways/degree-simulator/). Leave the homepage, existing applications, navigation, Pages configuration and production records intact. An unlinked URL is public. Use only public academic material and a fictional starting student. Never use private records, access mappings or personal data.

## The first minute

Open directly on **What if you change your mind?** Introduce the situation in one sentence, for example “You started out studying psychology. Now you’ve discovered another interest. See what you can still fit into your degree.”

Show a complete, credible psychology curriculum immediately. Offer six tappable subjects, a five-stop semester slider and a three-position preference control. Suggest the following first interaction without requiring a tutorial.

1. Choose Economics after semester 2. The first year locks. Watch the remaining courses rearrange.
2. Move to semester 4. See which opportunities remain and what limits further study. Explain the actual constraint if the result changes.
3. Switch from an economics focus to a balance with psychology. See the trade-off in courses and depth. Hold to see the original, then release to return. Provide a persistent comparison toggle for touch and keyboard users.
4. Try another subject or reset. Every choice starts from the same original plan. Moving backwards unlocks the appropriate semesters. Experiments never accumulate.

Use concise English and UCR branding. Keep the internal project name out of the interface. No sign-in, contact form, typing, chat, tracking or live AI. Defer custom starting interests, individual course editing, PDF export, master's advice and other extensions.

## Inputs and outputs

| Control | Values |
| --- | --- |
| New interest | Neuroscience, Sociology, Economics, Artificial intelligence, Environmental science, Film and media |
| Completed semesters | 1, 2, 3, 4 or 5 |
| Preferred balance | Keep psychology primary, give both equal weight, make the new interest primary |

Precompute all 90 combinations plus the original. The 30 new-interest-primary cases are the core transition experiment. The other 60 test the proposed balance control. Treat preferences as goals. A student may ask for an equal balance after completing 20 courses. Show the closest supported result and explain any shortfall. Never invent differences between settings that yield the same plan.

Show the original and revised counts for each interest, advanced courses, achieved depth and how many original courses remain. Distinguish work already completed from future choices. Explain one consequential change in plain language. Tie every number and explanation to the displayed schedule. Say separately whether the plan fits six semesters and whether the requested focus is achievable. If no qualifying sequence fits, show what remains possible, including zero new courses if necessary.

## Academic basis

Read [repository instructions](../AGENTS.md), the [Master Specification](UCR_Pathways_Master_Specification.md), [Production Instructions](UCR_Pathways_Production_Instructions.md) and [Web and LinkedIn Workflow](UCR_Pathways_Web_LinkedIn_Workflow.md) for the applicable academic, branding and publication rules. This pilot creates no external comparison or student record. Keep pilot-specific decisions in its documentation. Reflect any durable project-wide change in the governing document.

Retrieve [the enriched workbook](../data/reference/ucr_courses_enriched.xlsx) from current GitHub main, verify it opens and record its Git blob SHA. It is the sole source for course content, prerequisites and availability. Stop course-dependent work and report the blocker if it cannot be read. Use the illustrative Fall 2026 to Spring 2029 cohort. Confirm all six term columns exist. Never infer availability from a missing column. Explain the cohort and planned status briefly in the interface. Avoid promises about graduation, places, timetable compatibility, future offerings or admissions.

Construct and validate one strong psychology programme with appropriate methods and related neuroscience. Freeze it before optimizing transitions. Document the rationale and avoid seeding it with gateways selected to improve subsequent results. For every schedule require the following.

- Six consecutive semesters with four unique 7.5 EC courses each, 24 distinct courses and 180 EC overall.
- At least six 300-level courses overall and ACCPPDE101 exactly once in year one.
- Every formal prerequisite completed earlier and every course explicitly planned for its semester. Apply the remaining applicable repository rules and check sensible progression.
- Identical completed semesters, including course order. Retain the academic contribution of earlier work even when the student changes direction.

Build a reviewable mapping from course evidence to each interest. Distinguish direct study from supporting preparation. Give each non-PPD course a specific academic rationale. Count direct study only for depth. Where a course serves both interests, document its primary allocation and show the overlap without counting its credits twice. Verify that subject labels match the content, especially AI versus general computing and neuroscience versus psychology.

## Depth and optimization

Use these provisional thresholds for the highest supported level. Test them against all seven subjects and document any evidence-based calibration. They are illustrative descriptions, outside UCR's formal qualifications.

| Level | Minimum direct study |
| --- | --- |
| Explore | One relevant course |
| Develop | Three, including at least one 200-level course |
| Focus | Five, including at least one 300-level course |
| Specialize | Seven, including at least two 300-level courses |

Require an academically coherent progression for the higher levels. If counts alone would mislead, report the lower supported level and explain why. Show zero explicitly. Keep labels subordinate to actual courses and counts.

Use a deterministic offline solver. First enforce all hard constraints. Then compare achievable combinations of depth, direct course counts and advanced work in both interests. Prefer stronger outcomes in the primary subject, then the other. For equal weight, maximize the weaker outcome first, then total relevant study, then minimize imbalance. Avoid equalizing by discarding useful study. Among academically equivalent plans preserve original courses, minimize moves and use stable tie-breaking. Document the exact objective and solver status. Distinguish a proven limit from the best plan found. Never label a search timeout as academic infeasibility.

Publish compact static data and local assets. A change of controls should require no server computation or external service. Keep the generator, mappings, rebuild instructions and test evidence reproducible in the repository.

## Visual direction

Give the six-semester curriculum most of the screen. Draw on the [degree-choice presentation](../pilot/curriculum-video/degree-choice/README.md) and existing UCR visual conventions. Use the butterfly only if it clarifies a choice. Leave visual execution open to experimentation.

- Group semesters by year. Show real course names, with codes, descriptions and prerequisites available on tap or keyboard focus. Use colour consistently and pair it with text or symbols.
- Keep unchanged cards still. Lock completed terms visibly, move retained courses between terms, fade departures and introduce additions. Make rapid slider changes interruptible. Respect reduced motion.
- On phones keep the controls and outcome easy to reach. Offer a compact overview and legible year or semester detail. Avoid shrinking six columns to unreadable text. Preserve the selected state across layout changes.
- Make the first action obvious. Check contrast, focus order, touch targets, accessible labels and screen-reader announcements. Avoid colour-only explanations and hover-only interactions.

## Verification and release

1. Rebuild twice and compare outputs. Confirm all 90 keys, the original and all frozen prefixes. Report the number of distinct schedules separately. Run [the independent feasibility validator](../scripts/validate-course-feasibility.py) on compatible schedule fixtures and verify it actually examines every schedule. Test rejection of a broken prerequisite, an unavailable course and a changed completed term.
2. Independently recompute counts, labels, differences and completion claims. Review all distinct plans for academic coherence. Investigate identical results, surprising trade-offs and apparent gains from switching later. Document real constraints with examples.
3. Exercise every combination in a browser. Check reset, comparison, rapid changes, course details, keyboard and reduced motion. Inspect rendered screenshots at phone, tablet and desktop sizes. Refine the interface until it is legible, stable and free of clipping, broken assets and console errors.
4. Follow repository publication rules on main. Save verified milestones for the academic model, tested interface and release. Keep a short dated progress record with the last passing checks, remaining work and any blocker. Keep unfinished builds outside the public pilot path. Resume from the latest verified checkpoint if interrupted.
5. Publish the tested site under `degree-simulator/`. Verify the live URL, asset paths, deployed data and representative interactions. Check that the existing homepage and study-options pilot still work and do not link to the new site. If deployment is delayed or blocked, distinguish committed work from verified live behaviour.

Finish with the live link, commit links, validation results, limitations and two short demonstrations selected from actual outcomes. Include one substantial change of direction and one case where timing limits the student's options. Stop when these checks pass. Do not expand the pilot or promote it publicly.
