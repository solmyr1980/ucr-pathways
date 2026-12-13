# Degree Lab alumni destinations from the curriculum

13 December 2026. Assignment for a separate session. Begin only when Alexei asks you to execute it.

Use [the existing Degree Lab](https://solmyr1980.github.io/ucr-pathways/degree-lab/) as the reference for the interface, plan generation and current destination lists. Its source is [degree-lab/](../degree-lab/). Build and evaluate the proposed replacement privately. Stop after presenting the results and proposed public material for approval. Leave the live site, repository, Pages settings, other pilots and public data unchanged throughout this assignment.

## The decision to implement privately

**Identical sets of 24 courses must produce identical destinations in identical order.** Interests help students build a degree. Once the degree exists, only its courses may affect the comparison with alumni, given the same evidence and rules.

Use the sorted set of distinct course codes as the input. Ignore title, selected interests, priorities, route, sequence, timing, completed semesters and previous choices. Apply the same rule to the Zeeland example. Never use a named scenario, an opening choice or a hand-written classification of a particular plan as a proxy for academic depth. Do not change the curriculum to improve its destination list.

Show one expandable list of programme–institution pairs and one of employers under “Where could this degree take you?” Keep a maximum of 20 each, with no minimum. Do not subdivide by main and complementary interests. Use “Master’s programmes” when accurate and “Postgraduate programmes” for broader awards. Omit empty groups. If neither list has sufficient evidence, explain the gap without implying ineligibility. Describe historical examples from alumni who studied related subjects. Avoid claims about admission, identical curricula, employment prospects or likelihoods. This work does not assess admissions requirements.

## Start from the evidence

1. Read [AGENTS.md](../AGENTS.md), the relevant sections of the [Master Specification](UCR_Pathways_Master_Specification.md), [Production Instructions](UCR_Pathways_Production_Instructions.md) and [Web and LinkedIn Workflow](UCR_Pathways_Web_LinkedIn_Workflow.md) on GitHub main. Inspect [Decision 6](Degree_Simulator_Six_Decisions_Assignment.md), the [presenter guide](../pilot/degree-lab/README.md), [previous matching review](../pilot/degree-lab/destinations.md), [validation](../pilot/degree-lab/validation.md), runtime, generator, tests and [earlier selection workflow](../_study-options-pilot/README.md). Record the baseline commit. Check the linked live pilot against it and explain discrepancies.
2. Retrieve [ucr_courses_enriched.xlsx](../data/reference/ucr_courses_enriched.xlsx) from current GitHub main, verify it opens and record its blob SHA. Use it as the sole course authority. Report missing or unreadable evidence before course-dependent work.
3. Open the private UCR Pathways Space overview and follow its latest links to **UCR Alumni Destination Review**, **UCR Alumni Curriculum Coverage** and **Degree-Lab-Alumni-Pilot**. Use **alumni_destinations.xlsx** from private Project Sources. Verify versions, fingerprints, source coverage and the historical course crosswalk. Inspect the workbooks themselves. Preserve the previous pilot as a comparison. Do not depend on temporary files from prior sessions.
4. Distinguish the seven published study-options examples from the seven Degree Lab test plans below. Reconcile the earlier published selections using the existing offline checks. The public shortlists provide regression evidence only. Search the entire reviewed source for the new analysis.

## Develop the matching rules

- Derive a profile of historical tracks and academic content from all courses. Resolve renamed tracks, overlapping fields and incomplete historical equivalents. Distinguish introductions from coherent study at higher levels. Do not count aliases as distinct tracks. Explain how courses with several links contribute.
- Reproduce the prior pilot baseline before refining it. A primary link contributed one unit and a secondary link half a unit, with gateway weights halved. A represented field needed 1.5 units and a primary non-gateway course at level 200 or 300. Substantial study needed three units with the same advanced evidence. Treat these as testable starting values. Check coherence, concentration, borderline cases and sensitivity to stricter thresholds.
- **A, comparison rule.** Require the same alumni record to contain at least two distinct represented historical tracks. Independently require a defensible link between the destination and actual coursework.
- **B, proposed rule.** Retain A and allow a single shared track when the degree shows substantial, coherent study in that track and the programme or recorded professional role directly relates to that same track. Indirect connections still need A. Any field can qualify on course evidence. The previous restriction to the student's main interest is superseded. Test whether requiring alignment to at least one of the shared fields under A improves quality, especially for quantitative subjects. Report this separately.
- Screen all six historical track columns. Use only eligible postgraduate study in the first recorded degree, with no fallback to later degrees. Check all five job columns. Retain the reviewed exclusions, including placements, internships, summer jobs and doctoral appointments. Respect exclusions and unresolved records. Reconcile source rows, eligible entries and unique destinations separately. Do not assume identical rows represent independent people.
- Assess the programme or role separately from track similarity. Build reusable academic rules for each relevant destination and cite the supporting courses privately. Specialist examples need specialist evidence. For employers require evidence from the actual role. An organisation’s name or reputation alone never establishes a match. Check alternative eligible roles at the same employer. Publishable labels exclude job titles.
- Reuse verified identities. Separate unresolved identities from weak academic fit and ineligible evidence. Where verification could materially affect the results, check institutional sources without disclosing private records, personal details or rare combinations. Withhold unresolved cases. Record the impact of uneven prior verification across fields.
- Deduplicate programmes by canonical programme and institution, preserving genuinely distinct awards, and employers by canonical identity. Rank by academic relevance first. Among comparable matches consider institutional recognition, strength and independence of historical evidence, and diversity of subjects, institutions and programme titles. Document deterministic tie-breaks. Do not use prestige to rescue weak matches or add filler.

## Evaluate and refine

First regenerate Psychology, Philosophy, Economics, Data Science, Psychology with Business, Computer Science with Film and Media, and the complete guided Zeeland degree. Use equal primary priorities for both pairs. Check their course sets against the saved pilot before comparing results. Separate changes caused by schedules, evidence, rules and ranking.

Compare the live lists, previous private A and B results, reconstructed A and proposed curriculum-only B. Identify any earlier judgement that cannot be reproduced from the saved evidence. For each plan report records screened and retained, unique eligible and verified matches, additions, exclusions and the actual ranked lists. Distinguish new programme titles from additional institutions and newly eligible examples from reserve entries promoted by reranking. Show which changes students would see within 20 places. Explain consequential losses as well as gains.

Then test the full supported range of Degree Lab using the repository's generators and independent validators.

| Scenario | Minimum coverage |
| --- | --- |
| Focus and Combine | All 25 starts and 300 equal-primary pairs. Sample unequal priorities, shared courses and three- and four-subject combinations. |
| Change of focus | All 3,000 ordered switches after one through five semesters. Include adding an interest, subsequent decisions, comparison and undo. |
| Explore | All ten openings followed by each of 25 subjects after one and two semesters. Sample multi-interest continuations. |
| Investigate | All 128 perspective selections. Validate every feasible alternative, restoration, replay and recovery from unsupported choices. |

Report coverage of each list, both and neither, list sizes, concentration and sparse fields by scenario. Separate test cases from unique course sets. Compare false positives and plausible exclusions across large, small, newer and interdisciplinary fields. Examine specifically whether methods courses inflate matches, whether historical computing and mathematics support data science examples, and whether the role requirement removes credible water-sector examples. Investigate threshold effects in Psychology with Business. Keep an independent academic review sample outside calibration and report how it was selected, disagreements and corrections. Rerun affected checks after refinement. High coverage alone is insufficient.

## Private prototype and privacy checks

Prepare a reproducible offline workflow and a local browser prototype using an isolated copy of Degree Lab. Preserve its layout, accessibility, responsiveness and existing planning behaviour. Measure load size and response time on desktop and a mobile profile. Compare the browser's complete ordered output with the offline reference for every tested valid set. Test permutations, alternative titles and priorities, repeated routes to the same set, rapid changes, reset and recovery. Require zero unexplained differences. Partial plans and incomplete reveals have no lists. During comparison or recovery the lists must follow the complete plan actually displayed.

Keep private processing outside the public checkout. Do not upload unpublished assets to GitHub, a preview service or any public host. Keep individual records, identifiers, private workbooks, track combinations tied to people, job histories, source references and person-level links out of browser assets, logs and fixtures. Inspect the complete proposed client payload, including material hidden by the display limit. Test whether varying plans or interrogating static assets could disclose rare combinations or link employers to qualifications. Withhold unsafe examples. If the private ranking cannot be reproduced safely, document the discrepancy and propose a safe alternative for review.

## Deliver before any release

Work autonomously when commissioned. Use parallel agents for independent tasks and academic review where useful. Save private checkpoints at the evidence, seven-plan, full validation and prototype stages. Record dates, checks, remaining work and any blockers in the UCR Pathways Space. If an input is unavailable, isolate the dependency, continue independent work and report what cannot be validated. Never substitute invented examples.

Deliver a flat, unformatted internal Excel workbook with comparisons, ranked examples, exclusions, evidence, sensitivity tests and coverage. Save the reproducible private workflow, test results and locally testable prototype separately from public assets. Link the deliverables from the Space overview. Keep source records separate from review outputs. Provide concise testing instructions, a recommendation, remaining academic decisions and the exact proposed public labels and matching information, distinguishing existing approvals from additions.

**Stop for Alexei’s explicit approval.** The current public two-track and approved-material rules remain in force. Provide proposed wording for any necessary changes to the governing documents, including Decision 6 and the Web and LinkedIn Workflow. A later authorised release must update applicable documentation, integrate the approved assets and verify deployment separately.
