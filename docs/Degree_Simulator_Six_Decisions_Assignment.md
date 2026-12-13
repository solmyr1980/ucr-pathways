# Degree Lab — five ways to shape a degree and where it can lead

**Implementation assignment · 13 December 2026 · Awaiting a separate instruction to implement**

This document records six decisions. Committing it does not start implementation or authorize new public use of alumni data.

## Purpose and scope

Extend the existing [Degree Lab](../degree-lab/) so a prospective student can use it independently and a presenter can tell the five stories in the [live recruitment deck](../pilot/curriculum-video/degree-choice/UCR-Choosing-a-Bachelors-Degree-Live.pptx). Every complete curriculum should also help answer “Where could this degree take me?”

When commissioned, work through academic design, implementation, visual refinement and verification. Use the [current implementation notes](../pilot/degree-lab/README.md), [starting plans](../pilot/degree-lab/starting-plans.md) and [previous assignment](Degree_Simulator_Feasibility_Assignment.md) as the baseline. This brief supersedes conflicting pilot defaults. Preserve the [original simulator](../degree-simulator/), the study-options pilot, the homepage and existing site configuration. Keep Degree Lab unlinked.

### One opening screen

Keep the subject catalogue and the existing “Where would you like to start?” panel. Offer three clear actions without adding an introductory wizard.

- **Build my plan** uses one selected subject for Focus or two to four for Combine. Keep the existing priority controls.
- **Explore different subjects** replaces the prominent Psychology shortcut. It works without a selection.
- **Investigate a question** opens the Zeeland example directly while there is only one question.

Offer **Change of focus** when a student has a plan and chooses how many semesters have passed. Make the distinction between adding an interest and changing direction visible before recalculating. Keep the familiar six-semester layout, course details, comparison, undo and reset. Let presenters advance at their own pace and return quickly to the beginning. Keep the original Psychology fixture available for regression tests.

## Decision 1 — Focus

Give students the greatest academically defensible depth in their sole chosen field as soon as they build the plan. Fill remaining places with appropriate methods, complementary disciplines and meaningful opportunities for discovery in year one.

- Replace the seven-course Psychology default with nine directly relevant courses under the current reference. Avoid an extra “Go deeper” step to obtain them. Keep that control where it can change a result, particularly with competing interests or a later decision.
- Check every field against its own feasible maximum. Distinguish direct courses from supporting courses and explain the count. A single uniform target can misrepresent smaller fields.
- Preserve sensible preparation. Review the first-semester-only research course affecting Sustainability and Delta challenges explicitly. Document any justified difference between a mathematical maximum and the recommended plan.

**Check:** Test all 25 single starts. Record available, feasible and selected direct counts and reasons for gaps. Verify Psychology from the ordinary chooser, including the early discovery opportunity used in Decision 2.

## Decision 2 — Change of focus

Show how taking a course can lead a student in a new direction. After one to five completed semesters, highlight the disciplines encountered, naming the completed courses behind each suggestion. Keep every other field available. Use actual course mappings and distinguish direct exposure from related study.

Freeze completed courses in their original semesters and slots. Rebuild the rest around the new direction, including its methods, prerequisites and complementary subjects. Give the new academic direction priority over retaining the old plan. Preserve useful overlap and minimize disruption among equally good results. Never replace courses merely to produce a bigger visual effect.

Show what stays, what moves and what changes. Let students compare before accepting, continue from the adopted plan and undo a step. Explain constraints when a late decision limits depth.

**Check:** Start with the revised Psychology plan. After year one, demonstrate a discovery such as Philosophy of Mind leading to Philosophy. Ensure the cited course was actually taken. Assess how supporting courses change alongside the main field. The former example retained 21 courses and added just three. Judge the new result by academic coherence, without a replacement quota. Repeat with an unrelated field, a late switch and a second decision.

## Decision 3 — Combine

Retain the current multi-interest approach, including equal primary interests, different priorities and complementary coursework. Adding an interest should respect the original direction. Keep the four-active-interest limit for ordinary plans and count a shared course only once towards direct totals.

**Check:** Select Computer science and Film and media as two primary interests from the start. Reproduce seven direct courses in each and ten other courses under the current reference. Show how mathematics and AI support computing and how literature, art and creative work complement media. Make each contribution easy to see. Preserve the existing behaviour for other combinations and explain genuine trade-offs.

## Decision 4 — Explore

Curate approximately ten accessible first semesters across all six clusters. Select contrasting introductions that keep later pathways open. Use the [presentation schedules](../pilot/curriculum-video/degree-choice/story-schedules.json) for the default example. Show only the first four courses, with the remaining five semesters visibly open.

| Opening course | What students encounter |
|---|---|
| Introduction to Data Science | Data science |
| The Art of Rhetorical Communication | Communication |
| Introduction to Brain & Behavior | Psychology |
| Personal & Professional Development | Compulsory first-year course |

Before adoption, offer “Show me another combination”. Once students adopt a semester, ask which subjects they would like to pursue. They may choose one or several encountered subjects, select others, or continue exploring for another semester. In that case, retain the first four courses, offer a complementary second semester, then invite a decision again. Never present an empty slot as a scheduled course.

Generate the rest dynamically through Focus or Combine with the completed prefix fixed. Support subsequent changes of direction. Avoid prewriting a separate degree for every combination.

**Check:** Reproduce the slide sequence from three introductions to Psychology. Test every opening against each of the 25 specializations, about 250 cases. Compare attainable depth with starting in that field immediately. Report losses, blocked prerequisites and missed offerings, then refine weak openings. Test continued exploration, choices outside the opening and multi-interest follow-ups. Explain when exploration costs depth.

## Decision 5 — Investigate

Pilot a single question from the [slide curriculum](../pilot/curriculum-video/degree-choice/schedules.json).

> How can Zeeland’s towns and cities adapt to rising seas?

Keep the question visible. Provide two ways to experience the same curriculum.

**Guided presentation.** Start with an empty grid. Reveal the curated, validated degree in its actual semester positions. Each click explains the next perspective in one short sentence and keeps earlier contributions visible. Include “Show complete degree” and a way to replay. Follow the [live slide sequence](../pilot/curriculum-video/degree-choice/presentation/stories.py).

| Reveal | Perspective | Contribution |
|---|---|---|
| 1 | Environmental Science and Sustainability | Explain flood risk and assess adaptation options. |
| 2 | Economics | Examine costs and who bears them. |
| 3 | Mathematics and Statistics | Quantify risk and uncertainty. |
| 4 | Philosophy | Examine obligations to future generations. |
| 5 | Law and Political Science | Examine authority, rules and collective decisions. |
| 6 | Sociology and Communication | Ask whose voices are heard and how communities respond. |

Keep separate colours and legend entries for each discipline in the final two pairs. Explain compulsory and supporting courses honestly. Reconcile the slide plan with the current workbook and document any necessary corrections.

**Choose perspectives.** Let students skip or restore optional disciplines independently, including those revealed together. Distinguish essential foundations from optional perspectives and explain any fixed choices. Assess each candidate course against the question and record its contribution, supporting role or prerequisite function. Let relevance determine the size of the pool. Do not impose a target of 40 courses or apply the ordinary four-interest cap to perspectives.

Use the existing solver where possible. Generate a complete degree that reflects the chosen perspectives. Exclude omitted perspectives as aims and explain any required supporting overlap. If the selection cannot sustain a credible degree, explain why and offer specific feasible adjustments. Keep the last valid result clearly identified and offer a return to the curated default. Exclude free-text questions, AI interpretation and manual course selection from this pilot.

**Check:** Test every permitted perspective subset for feasibility and accurate feedback. Review the content of at least two substantively different valid alternatives alongside the default. Check that removing a perspective changes the academic emphasis, that unsupported combinations never silently receive filler courses and that restoring the default reproduces the presentation.

## Decision 6 — Postgraduate programmes and employers

Add “Where could this degree take you?” below each complete plan across all five scenarios. Use two expandable lists for programme–institution pairs and employer names. Use “Master’s programmes” when accurate and “Postgraduate programmes” for broader selections. Omit individual job titles. Explain that these are historical examples from UCR alumni who studied related subjects. Avoid claims about admissions, job prospects, likelihoods or identical curricula.

1. Review the [existing HTML example](../study-options-pilot/ai-language-brain/index.html), [selection method](../_study-options-pilot/README.md) and [export process](../_study-options-pilot/alumni.py). Check the UCR Pathways Space overview and latest linked, reviewed curriculum coverage workbook before working with private evidence.
2. Preserve the existing evidence rules. Consider the first recorded degree only if it qualifies as postgraduate study. Assess eligible employment across all five job columns. Retain the reviewed requirement of at least two relevant historical tracks and check how the programme or role relates to actual coursework.
3. Derive a reproducible mapping from the courses in a generated plan to historical tracks. Document how depth, overlapping subjects, renamed fields and uncertain matches are handled. Review the quality of matches before setting inclusion rules. The seven existing shortlists are reference cases. Do not attach a whole shortlist to a new curriculum merely because its title or one subject matches.
4. Process private evidence offline. Publish only approved, non-identifying examples and the minimum safe matching information needed by the static app. Keep individual records, private workbooks, identifiers, job histories and person-level links out of GitHub, client assets, logs and test fixtures. Check for indirect identification through rare combinations. Obtain explicit approval before public use of additional alumni material.
5. Refresh results whenever the displayed complete plan changes, including undo and reset. Hide results during partial exploration and incomplete reveals. Keep sparse lists short, omit empty groups and explain when there are no sufficiently supported examples. A gap in evidence says nothing about a student’s eligibility.

**Check:** Reproduce the seven reviewed source selections before evaluating the generalized method. Investigate discrepancies, including the sparse Economics, Business and Data example with two programmes and no employers. Review representative matches and exclusions across all five scenarios. Test missing evidence, stale results and public asset privacy. If evidence or approval is unavailable, isolate the affected feature, continue independent work and report what remains blocked. Comparing destinations gained or lost between plans is a possible later extension.

## Academic and release checks

Follow [AGENTS.md](../AGENTS.md) and the applicable [Master Specification](UCR_Pathways_Master_Specification.md), [Production Instructions](UCR_Pathways_Production_Instructions.md) and [Web and LinkedIn Workflow](UCR_Pathways_Web_LinkedIn_Workflow.md). Retrieve the [enriched workbook](../data/reference/ucr_courses_enriched.xlsx) from current GitHub main, verify it opens and record its blob SHA. It is the sole course authority. Report unreadable evidence before proceeding with course-dependent work.

- Validate every complete plan independently for Fall 2026 through Spring 2029. Require six semesters of four distinct courses, 24 unique courses of 7.5 EC each, 180 EC overall, at least six 300-level courses and ACCPPDE101 exactly once in year one. Require explicit semester availability and strictly earlier formal prerequisites. Review progression and recommended preparation separately. Confirm any offered partial path has a valid completion.
- Preserve the static browser-based design and local computation. Retain existing regression and performance checks, distinguishing the historical Psychology fixture from the new default. Add automated tests for each decision. Inspect desktop, projector and mobile layouts, keyboard operation, focus, contrast, reduced motion and legibility without colour. Verify course details, stable grid positions, quick successive changes and recovery from infeasible choices.
- Save progress at meaningful milestones. Record academic judgments, exceptions, reproducible tests and remaining limitations in the pilot documentation. Keep unrelated work and private inputs out of commits. When deployment is authorized, verify the unlinked Pages build and live behaviour, including the unchanged original simulator and homepage.
- Deliver commit links, validation results, a short presenter walkthrough for each scenario and a concise human test checklist. Separate automated results from questions that require human judgment, especially whether the revised degrees tell convincing academic stories and whether the alumni examples are defensible.
