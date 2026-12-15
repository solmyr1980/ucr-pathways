# Postgraduate planning at UCR

15 December 2026 · [National admissions](../research/masters-admissions/database/production/README.md) covers 33 reviewed or excluded groups. The [N002 analysis](../research/masters-admissions/database/production/Consequence_Audit.md) preserves the matched review and distinguishes bachelor’s choices (A), pathway feasibility (B) and exceptional relief during preparation (C). Prioritise completeness of A and B. Preserve separate preparation starts, durations, intended master’s intakes and progression. Collect only academic criteria including selection, language and proof. Exclude routine assessment and administration. On explicit launch [Nash](../research/masters-admissions/database/Nash.md) may run N003 followed by N004 with Ultra for collection and fresh independent Ultra review in each batch. Require four verified checkpoints and stop after N004 or on a failed gate. Keep private data and UCR classification separate.

The [original preparation brief](../research/masters-admissions/Collection_Preparation_Assignment.md) records Phase 1 scope. The [live checkpoint](../research/masters-admissions/database/handover.json) governs continuation. Keep structured facts and dated versions. Discard temporary copies of source documents after checking them. Follow [Master Specification §9](../docs/UCR_Pathways_Master_Specification.md#9-public-curation-and-privacy).

The central question is how much freedom students can exercise in designing their degree while keeping postgraduate options open. The project would help students choose courses, give advisers evidence for moderation meetings and help cluster teams decide where curriculum development would make the greatest difference.

## Agreed sequence for expansion

1. **Prepare collection.** Audit the schema and research protocol, reconcile the existing DUO/RIO population and build a reproducible register of investigations. Test the method on the existing evidence.
2. **Collect admission requirements.** Cover the full agreed population in resumable batches. Record what each university requires academically for every relevant route, preserving its own terminology, qualifications and sources. Maintain explicit records of unresolved cases.
3. **Classify and interpret.** Only after collection is complete across the population, use the full evidence to develop reusable academic categories and propose UCR course equivalences. Bring recurring decisions to Alexei with their frequency, consequences and university-specific exceptions. Keep these decisions separate from the published rules.
4. **Develop applications.** Rebuild the planner, advising tools and institutional simulations from versioned inputs. A change to a UCR mapping should trigger recalculation without repeating source research unless the evidence has changed or is incomplete.

For this exercise assume continuity of UCR psychology courses across curriculum renewal, including title and code changes. Preserve historical course names in the university evidence. This UCR working assumption does not establish a university's recognition of a major, thesis or individual course. Questions about Utrecht equivalents, Maastricht writing credits and Amsterdam course classifications can wait until interpretation. Collect the universities' actual rules and uncertainties now.

## Three uses

**Assess an existing curriculum.** In Degree Lab, a student opens a master's programme and sees which published conditions their 24 courses appear to cover. For each condition show the required and supported credits where applicable, the courses counted, any shortfall, the evidence still needed and a link to the university's rules. Keep historical alumni destinations in a separate section. An alumnus entering a programme establishes a precedent for further investigation. It cannot establish current eligibility.

**Plan backwards from a destination.** A student selects a master's programme, identifies completed semesters and indicates subjects they want to retain. Offer a feasible six-semester plan where possible. Show the smallest changes needed to an existing plan, explain the trade-offs and identify which choices remain open. Later, allow students to explore several destinations together and identify choices that preserve multiple routes.

**Evaluate the curriculum.** Compare feasible routes before and after adding, removing or rescheduling a course. Identify bottlenecks, essential courses, alternatives and the latest semester in which a student can change direction. Assess how these results vary by starting plan. Compare gains with demand and staff hours. A small, deliberately selected pilot cannot establish the proportion of all Dutch master's programmes accessible from UCR.

## Starting evidence

- The [Degree Lab planner](../pilot/degree-lab/model.md) constructs schedules from academic interests. Its existing rules for field credit serve a different purpose from external admissions rules.
- The [alumni matching brief](../docs/Degree_Lab_Alumni_Matching_Assignment.md) describes the historical evidence. Preserve the principle that identical course sets produce the same academic assessment under the same admissions rules. Timing matters when proposing changes to an unfinished plan.
- The [exploratory review](../research/masters-admissions/EXPANSION_REVIEW.md) examined 40 programmes. The [structured database](../research/masters-admissions/database/master_admission_requirements.xlsx) contains 298 condition rows for 11 programme identifiers at the date of this plan. Keep published requirements separate from UCR's interpretation, following the [database instructions](../research/masters-admissions/database/AGENTS.md).
- Use the [enriched course workbook](../data/reference/ucr_courses_enriched.xlsx) from current main as the sole UCR course reference. Verify it opens and record its version. Apply the [Master Specification](../docs/UCR_Pathways_Master_Specification.md) and [Production Instructions](../docs/UCR_Pathways_Production_Instructions.md) where applicable.

## Private end-to-end pilot · reference design

The pilot tested these 11 programmes. The following design records the original test scope. Its provisional mappings do not govern population-wide collection. Preserve programme identifiers when names or requirements change.

| ID | University | Programme |
| --- | --- | --- |
| MA-04 | Erasmus University Rotterdam | Sociology |
| MA-07 | Radboud University | Cognitive Neuroscience (research) |
| MA-08 | Tilburg University | Psychology |
| MA-22 | University of Amsterdam | Media Studies (60 EC) |
| MA-28 | Utrecht University | Social, Health and Organisational Psychology |
| MA-32 | Tilburg University | International Business |
| MA-41 | Erasmus University Rotterdam | Health Economics, Policy & Law |
| MA-42 | Utrecht University | Human Geography |
| MA-43 | Radboud University | Mathematics |
| MA-44 | Leiden University | Philosophy (60 EC) |
| MA-45 | Tilburg University | Communication and Information Sciences |

### 1. Verify the applicable admissions route

Start with a UCR graduate seeking direct entry with a Dutch research-university bachelor's degree. Check for UCR-specific provisions, specialisations and alternative routes. Report pre-master's routes separately. Verify university sources for September 2027 where available. Record source, intake, verification date and exact scope. Flag undated or conflicting evidence. A published cycle can illustrate preparation for a later cohort without predicting that cohort's requirements.

Distinguish course requirements from degree designation, grades, thesis content, language, selection, academic evidence and completion milestones. For MA-28 retain the named UCR route separately from general assessment. Apply the psychology continuity assumption only in the interpretation layer.

### 2. Establish what counts

For each academic condition, record which courses qualify and why. Use three judgments. Supported contributions count in the main calculation. Plausible contributions enter a separate sensitivity calculation. Unsupported contributions receive no credit. Record missing evidence separately from evidence of a shortfall.

Respect alternative conditions, shared credit pools, level restrictions and limits on reuse. Never assign arbitrary fractions of a mixed course or count the same credits twice where overlap is unclear. Show which disputed judgments could change the result. For example, test whether the interpretation of methods credits changes the conclusion for MA-08.

### 3. Assess and redesign curricula

Run forward checks on the 25 Degree Lab starting plans and selected mixed plans. Assess all applicable routes separately. For each destination, construct a plan from scratch and test changes to an existing plan with completed semesters locked. Search the full relevant course catalogue, including admissions prerequisites outside the student's initial interests.

Enforce UCR constraints first. Seek a plan meeting the supported academic conditions, then preserve student preferences and minimize disruption. When no supported plan emerges, distinguish a demonstrated gap, a timing constraint, uncertain recognition and an incomplete search. A solver timeout cannot establish infeasibility. Recheck each schedule independently against UCR rules and recompute admissions credits from the selected courses.

### 4. Review the results privately

Produce a flat evidence workbook, a reproducible assessment and optimization workflow, and a private demonstration of both directions. Use illustrative curricula only. Keep the public site unchanged. For each of the 11 programmes provide five outputs.

1. Verified requirements and outstanding source questions.
2. Course mappings with evidence and uncertainty.
3. Results for existing curricula, including a breakdown by condition.
4. A validated optimized plan where feasible, with changes and remaining choices.
5. The limiting conditions and any practical remedy, including questions for the admitting university.

Test credit thresholds, alternative routes, duplicate counting, changes in course order and frozen semesters. Compare supported and plausible results. Review at least one case where a small course change matters and one unresolved case if the evidence supports them. Report how many programmes can be assessed credibly and how often uncertainty affects advice. A defensible unresolved finding counts as a completed assessment. Only the admitting institution can decide admission.

## Expansion and maintenance

Use the 21 August 2026 DUO/RIO higher education export as the frozen population baseline for publicly funded current and planned Dutch research-university master’s programmes. Reconcile registered programmes and variants with university offerings. Priorities may determine batch order. Coverage extends to the full agreed population. Add multi-destination planning, then compare curriculum interventions. Test whether apparent gains survive conservative credit assumptions.

Keep the student interface deterministic. Record dependencies between rules, course evidence and results. Recheck official sources annually and reassess affected plans whenever requirements or the course workbook change. Withhold outdated conclusions pending review. Public Phase 2 research records follow the approved repository boundary. Seek separate approval for application releases, internal analyses or external correspondence.
