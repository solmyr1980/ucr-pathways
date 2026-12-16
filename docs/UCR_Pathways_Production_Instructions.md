# UCR Pathways — Production Instructions

**Status:** Authoritative academic production procedure

## Purpose and boundary

This document is the **single authoritative procedure** for generating, validating and recording UCR Pathways academic comparisons.

It governs:

1. **student workflow** — personalized generation from an actual prospective student's submitted interests;
2. **counselor workflow** — deterministic generation of one comparison per normalized counselor programme target in the current production scope.

Use the Master Specification for durable product meaning, branding and architecture. Use the Web and LinkedIn Workflow only for downstream public curation/publication. Use `UCR_Pathways_Supporting_Research_Workflows.md` only when the task concerns programme-interest enrichment or synthetic interests; it is not part of routine comparison-production context.

Academic production uses:

- current official university sources for the external programme;
- the enriched UCR course database for UCR course evidence and feasibility;
- `data/registry/` for normalized counselor identity, order, provenance and programme-interest evidence;
- repository schemas/validators for executable record contracts.

Do not duplicate this procedure in batch assignments or other workflow documents.

---

# 1. Shared academic principles

Every comparison contains exactly one external `comparator` and between **one and three ordered UCR alternatives**.

For student records, construct the UCR programmes directly from the student's submitted interests and academic interpretation. Freeze their concepts before selecting the external bachelor used for comparison; neither their generation nor their visible labels may be defined relative to that comparator. For counselor records, the external bachelor is the explicit target and the first UCR alternative is the closest feasible response to it.

Additional alternatives are optional and are generated sequentially only when they are evidence-backed, coherent, substantively distinct and mechanically feasible. They do not need to become progressively broader; a later alternative may instead be narrower, thematic, question-led, application-led or otherwise differently organised when the evidence genuinely supports that choice.

Concept labels such as `closest-match`, `related-direction` and `question-led` may be stored as internal metadata, but they are not mandatory slots. Do not create an alternative merely to instantiate a category.

For both workflows:

- construct the comparator and all included UCR programmes before designing the comparison;
- use course/component content rather than titles alone;
- represent genuine gaps and limitations honestly;
- do not manufacture weak UCR matches;
- do not weaken the external programme to make UCR look better;
- preserve actual EC weights;
- account for the complete 180 EC of every included programme exactly once, subject only to the explicit counselor external-boundary exception in §2.1A;
- do not force row-by-row, credit-by-credit or aesthetic symmetry;
- use reusable explanatory notes only when they prevent a material misunderstanding.

Visible labels follow the Master Specification rather than exposing internal role names.

---

# 2. Shared evidence and feasibility rules

## 2.1 External programme reconstruction

Use current official university evidence and choose sources according to the claim being established.

Before broad source discovery, identify the material facts still needed to reconstruct the comparator: curriculum components and their EC, compulsory/restricted/elective status, any material route or specialization structure, genuine open elective or profiling space, relevant mathematics/statistics/methods/research training, thesis or capstone requirements, and the applicable academic or curriculum year. Year-by-year placement is required only where the official curriculum defines it materially. Search against these unresolved facts rather than browsing open-endedly.

Use current official programme and curriculum webpages as the normal starting point. Use official route, track or specialization pages and official course-catalogue entries where they provide the necessary detail. General official prospective-student pages may provide orientation or substantive context, but do not use them alone for formal claims they do not establish.

Consult the current OER or another formal programme document when needed to establish or verify formal matters such as exact EC weights, compulsory versus elective status, graduation requirements, formal routes or an ambiguity that the webpages do not resolve. Do not require or search for an OER merely because it is formally more authoritative when current official webpages already provide sufficient evidence for an accurate reconstruction.

If an official catalogue or portal is inaccessible to the available tools, do not repeatedly retry it. Use another current official university source where that source adequately establishes the required fact. If a material requirement remains unresolved after reasonable source search, treat the target as an exception rather than guessing or publishing an uncertain reconstruction.

Official webpages are sufficient when, taken together, they establish a coherent 180-EC pathway and adequately identify the EC and status of its components, any selected formal route, genuine open elective or profiling space, and the thesis or capstone requirement. Once this threshold is met, stop external source discovery unless another material claim remains unsupported. Do not seek redundant corroboration merely to obtain multiple sources when one appropriate current official source adequately establishes the claim.

When current official sources conflict or leave a formal requirement ambiguous, verify the applicable academic or curriculum year and consult the current OER or another formally adopted programme document. For formal requirements, prefer the current formally adopted source after confirming that it applies to the relevant year.

For the comparator distinguish:

- compulsory components;
- restricted choices;
- routes/tracks/specializations;
- genuinely free elective/profiling space;
- mathematics, statistics, methods and research training where relevant;
- thesis/capstone requirements;
- EC weights.

Reconstruct one coherent **180-EC pathway**. Where choices must be instantiated, select one coherent valid pathway. Where the programme contains genuine open elective or profiling space, preserve that space explicitly as a curriculum component rather than inventing content for it or dropping it from the comparison.

Apply the following route-selection rule whenever formal routes/tracks/specializations exist:

1. if the normalized target itself names a specific route/track/specialization, reconstruct that exact route;
2. if the normalized target is the generic bachelor and one route must be instantiated, choose the route that best represents the programme's broad academic identity according to current official evidence;
3. if no route is clearly more representative, choose the least specialized or most general route available under the official curriculum;
4. if several routes remain equally general with no substantive basis for preferring one, use their order in the current official curriculum as a neutral tie-break.

Name and store a formal route, track or specialization only when current official evidence confirms both its exact name and its availability in the applicable academic year. If the official evidence confirms only a generic major, elective or profiling structure, preserve that structure generically and leave the route unspecified. Do not carry forward a historical route name, infer one from course titles or use an unverified route merely because it produces a more concrete comparison.

Never select a comparator route because it creates an easier or stronger apparent match to UCR. Record the selected route/track and a concise basis for the selection whenever the choice materially shapes the 180-EC pathway. That route information must remain available to downstream counselor presentation.

Never combine mutually exclusive choices, present optional material as compulsory, invent components to fill open space, violate programme rules, deliberately choose weak options, or make the programme artificially narrow.

Preserve relevant source metadata, including primary/additional official URLs, academic/curriculum year, date checked, selected route/track and exception notes.

## 2.1A Counselor bounded materiality acceptance (approved 15 November 2026)

The ordinary default remains a fully verified coherent 180-EC external pathway. Counselor records alone may use the following bounded alternatives; student production is unchanged. Separate the academic conclusion from the completeness of external verification. No credit allowance, percentage threshold, match quota or presentation `caution` flag grants acceptance.

A **qualified comparison** requires the exact target, applicable cohort and neutral route; verified defining subjects and methods; the strongest meaningful UCR response under unchanged course-content and full 24-course/180-EC feasibility requirements; and a claim that survives every credible adverse resolution of each remaining unknown. Record the uncertain fact, applicable sources, credible resolutions, effect on the claim and presentation consequence. Assess content, allocation and access separately. Withhold any relationship that depends on an unresolved fact. If the unknown could reverse the stated academic judgment or cannot be bounded, retain `external-programme-unresolved`.

A deliberately narrower **academic-core comparison** may assess a confirmed core while excluding unpublished required later study, even when that later study could materially affect a full-degree comparison. Identify the restricted scope before the table and link directly to the full reviewed assessed and excluded scope below it (Master Specification §4.4). CP317 may compare its confirmed 120-EC legal core and identify its genuine 30-EC open space; the unknown required final 30 EC and culminating training are excluded. Neither a fictitious thesis nor assumed clinical/procedural training may fill that boundary.

A **robust no-match** may rest on verified defining substance despite incomplete external detail. Challenge it against the strongest plausible feasible UCR response using current course content. Show why each credible resolution cannot remove the substantive UCR shortfall. A missing title, language sequence, license or exact institutional format alone is insufficient. Generic methods, context and hypothetical research cannot replace missing taught subject matter.

Store explicit internal `acceptance` evidence under `bounded-materiality-2026-11-15`: basis (`qualified-comparison` or `robust-no-match`), scope, exact claim/target context, verified component IDs, versioned external/UCR/challenge evidence refs, challenge method/date, and uncertainties with adverse-resolution tests. Keep top-level `comparison`/`exception` semantics. Absence retains ordinary verified rules. The v2 production compiler carries this object losslessly; v1 and the raw v2 CLI reject it. Use `build-counselor-production.mjs` so optional research cannot be skipped. The shared acceptance validator and full schemas enforce its structure; an object is evidence of a recorded judgment, never automated academic approval.

For these branches only, canonical components and blocks preserve all independently verified displayed components once, at their supported weights. Omit disputed-weight components from the summed boundary and preserve both values in internal evidence. Unknown requirements are neither electives, balancing credits nor unmatched rows. All UCR columns remain complete 180 EC. Use reviewed `audience.curriculum.status: partial` even when documented credits total 180 but access remains unverified. Require `audience.comparisonScope` with nominal 180 EC, a clear label, assessed scope and excluded scope, plus programme description, comparison explanation and curriculum limitation. Never infer verified completion from arithmetic. Unknown culminating training requires `researchComponentId: null`; optional UCR research stays outside its scheduled 180 EC and establishes no external equivalence.

All normal interest, alternative/stopping, traceability, alignment, feasibility, schema and content gates remain. A separately identified source-first final challenge must read underlying evidence and exact finished inputs; label a same-AI second pass accurately. Academic, mechanical and content checks must each pass before case approval. Reconsider acceptance when relevant evidence changes. Case approval grants no runtime, deployment or public release authority.

## 2.2 UCR course evidence, progression and mechanical feasibility

Use the current GitHub `main` version of `data/reference/ucr_courses_enriched.xlsx` as the single authoritative source for UCR selection and scheduling in both workflows. Retrieve it directly from the repository; do not require a separately uploaded or human-supplied copy. The source ownership and merge rule are documented in `data/reference/README.md`.

For academic course selection and claims, use outline-derived `profile`, `discipline`, `topics` and `methods` where available, alongside the official course attributes. Where no outline is available, use the official `description2`; leave absent enrichment absent rather than reconstructing it from that description. Use `outline_source` and `outline_semester` to identify the selected outline; no separate evidence-classification column is required. A description can substantiate what it actually states, but its silence does not establish detailed topics, methods, assessment activities or their relative weight. Neither evidence source justifies promoting an incidental topic into a defining course or programme theme.

When a substantive claim depends on an ambiguity or apparent conflict in outline-derived evidence, inspect the selected row's `source_discrepancy_note` and `extraction_notes` in `course-outline-database/UCR_Course_Outline_Database.xlsx`, identified by `osiris`, `outline_semester` and `outline_source`. Keep material limitations in the internal review and narrow or omit unsupported claims. An outline describes its historical offering and does not independently establish future content, formal prerequisites or availability. Missing `description2` alone does not exclude a course when its outline evidence is sufficient. The Master Specification governs the customer-facing boundary; evidence-source distinctions remain internal.

Before constructing a schedule, check that the workbook contains every term needed for the intended six-semester programme. A blank offering cell in a covered term means the course is not planned for that term; a missing term column means the planning evidence does not cover it. Do not extrapolate offerings, restore superseded values or silently shift an intended starting cohort. If the required horizon is missing, report that dependency internally rather than infer academic infeasibility or a no-match judgment. The fixed counselor terms in Section 4.3 remain the applicable cohort for that corpus.

Each included UCR programme must have:

- exactly **24 unique courses**;
- exactly **4 courses in each of six semesters**;
- at least **6 courses at 300 level**;
- **Personal & Professional Development** during Year 1;
- every prerequisite completed in an earlier semester;
- every course available in its assigned semester.

For course sequencing, formal prerequisites and planned semester availability are hard constraints. Complete every formal prerequisite in an earlier semester and assign each course only to a semester in which it is available.

Also inspect the actual course evidence for advisory progression signals such as `builds on`, `assumes`, `advanced continuation`, explicit reference to prior disciplinary study, or a clearly advanced methodological or subject role. Prefer to place relevant foundational or introductory study before advanced work that clearly builds on it when this is feasible within the formal constraints and programme concept. These signals do not create additional prerequisites or an independent pass/fail test. Where no formal prerequisite exists, UCR's open curriculum permits alternative sequencing; do not reject or rebuild an otherwise valid programme merely because another academically reasonable sequence might be preferable. A 300-level designation by itself does not prohibit early placement.

For both workflows, every course except mandatory `ACCPPDE101` Personal & Professional Development must make a concrete substantive contribution to the programme's evidenced concept. Generic claims such as breadth, context or another perspective are insufficient unless that role is itself evidenced and specific to the concept.

The course-traceability rationale must make clear whether a course directly implements an evidenced subject or method, or makes a specific complementary contribution to it. A complementary course is acceptable only when its actual content materially supports the concept. Mere adjacency, general context or possible relevance does not justify inclusion, and an adjacent course must never be described as a direct substitute for disciplinary content that UCR does not offer.

Do not invent additional cluster, unit, concentration, breadth or disciplinary-distribution requirements.

Run `python scripts/validate-course-feasibility.py <canonical.json>` on a temporary compiled counselor record or to recheck an existing student file. For student generation use the same tool in Section 3.3 preparation mode. Both modes verify active codes, the planning horizon, offerings, earlier prerequisites and numerical rules against the current enriched workbook. The tool does not select courses, judge relevance or infer new prerequisite syntax. Review advisory progression when choosing among feasible schedules, but do not treat it as an additional mechanical constraint or independent completion gate. Mechanical and repository/schema validation do not replace the course-to-concept test above.

## 2.3 Shared alternative-selection rule

Always attempt the UCR alternatives in order.

### Alternative 1 — workflow-specific starting point

For a student record, construct a coherent UCR programme directly from the complete interpreted interest statement. Do not use the external comparator as a generation target or naming reference. For a counselor record, construct the strongest defensible UCR response to the external target and its permitted target-specific evidence. If no defensible 24-course UCR programme can be built, treat the case as an exception rather than exporting a weak comparison.

### Alternative 2 — first genuinely different route

Consider one additional coherent programme concept supported by the applicable evidence boundary. Include it only if it passes all four tests:

1. **evidence** — the concept is supported by permitted evidence;
2. **coherence** — it has a clear academic organising logic before course selection;
3. **distinctness** — it represents a substantively different choice from Alternative 1 rather than cosmetic reshuffling;
4. **feasibility** — it can satisfy all UCR mechanical constraints, including formal prerequisites and planned semester availability.

If Alternative 2 fails, stop. Do not manufacture Alternative 3.

A different label or thematic framing does not by itself establish a different route. The candidate concept must change the programme's academic priorities and lead to material curricular consequences. When Alternative 1 already covers the candidate evidence and no genuinely different curriculum follows from it, reject the candidate as `not-substantively-distinct` even if arbitrary substitutions could satisfy the numerical floor.

### Alternative 3 — second genuinely different route

Only after Alternative 2 is included, consider one further concept under the same four tests. Include it if defensible; otherwise stop at two.

### Mechanical distinctness floor

The qualitative distinctness test above is primary, but every additional UCR alternative must also pass a hard mechanical floor.

For **every pair** of included UCR alternatives:

- each programme must contain at least **30 EC** of courses that are not present in the other programme;
- under the current 7.5-EC UCR course structure, this means at least **4 different courses** in each programme;
- equivalently, two 24-course alternatives may share at most **20 courses**.

This is a necessary condition, not a sufficient definition of distinctness. Passing the 30-EC floor does not make an alternative academically distinct by itself. The alternative must first have an evidence-backed organising concept, and the courses that differ must be genuine curricular consequences of that concept rather than arbitrary substitutions made to satisfy the number.

If an otherwise proposed alternative shares 21 or more of its 24 courses with any already included UCR alternative, reject it as `not-substantively-distinct`. Do not repair the failure by swapping unrelated courses merely to cross the threshold.

Three is the maximum, not the target. The stopping decision must be auditable in current production records.

---

# 3. Student workflow

## 3.1 Input and interpretation

Receive the actual `interest_statement`, a stable internal delivery identifier where needed, and relevant cohort/starting-semester context.

Preserve the submission verbatim and store the academic interpretation separately. Avoid collecting unnecessary personal information.

**Academic scope is a hard requirement.** Identify the academic topics, questions or skills the student wants to study and verify each against documented UCR course content. Everyday wording can express an academic question. Separate such questions from hobbies, personal circumstances, career plans, admissions or student-life requests, and unrelated remarks. Keep non-academic material and unsupported interests only in the verbatim submission. Omit them from the academic interpretation, programme design, comparator selection and all generated student-facing text. If no supported interest remains, stop and tell the operator that the submission provides no supported academic basis for a personalized curriculum.

Write a concise interpretation of the supported interests. Group related interests where useful, preserve meaningful distinctions, and weight them according to the submission and course evidence. Programmes may vary the emphasis or organisation of those interests.

## 3.2 Student programme and comparison sequence

Construct the UCR programme concepts directly from the student's interpreted interests. Once the included UCR programmes have been established, choose the Dutch bachelor that provides the most useful concrete point of comparison for those interests. Do not automatically choose the first-mentioned discipline. Prefer a current Dutch research-university bachelor where suitable. The comparator must not retroactively determine the UCR concepts, course selections, order or visible labels.

Student academic production is autonomous. Proceed from the submitted interest statement through the complete validated student record without stopping for approval after proposing the UCR concepts or comparator. A completed case may be reviewed and corrected after generation, but there is no pre-construction human approval gate. This autonomy concerns the AI academic-production workflow; it does not add live AI generation to the Shiny application. The private software workflow begins with the completed student-record JSON file.

Then work in this order:

1. preserve the student input verbatim, apply the academic scope requirement in Section 3.1 and interpret only the supported academic interests;
2. construct and validate Alternative 1 directly from the interpreted interests under Sections 2.2–2.3;
3. consider Alternative 2 under the same gates, including the pairwise 30-EC distinctness floor, and stop if it cannot be justified;
4. if Alternative 2 is included, consider Alternative 3 and require it to pass the same 30-EC floor against **each** already included UCR alternative;
5. finalize case-specific titles and programme-level descriptions against the selected course evidence under Section 3.3;
6. select and reconstruct the external comparator under Section 2.1 without changing the frozen UCR programmes;
7. construct the comparison under Section 5 using only the included programmes;
8. create the canonical student record under Section 7 and assign its ID under Section 3.4;
9. render the requested private student-app/PDF representations;
10. only after explicit public approval, derive a publication-safe record when requested.

## 3.3 Student output requirements

The student interface must preserve the distinction between:

- **You told us that…** — original wording;
- **For us, this means that…** — academic interpretation.

Do not promise a fixed number of programmes. Present the included UCR programmes in natural singular or plural language. Give every programme a case-specific title that describes its academic focus; do not use comparator-relative closest-match labels or generic progressively broader labels.

For every included UCR programme, store one student-facing description in `academicRationale.alternatives` as the `concept` linked by `programmeId`. This is the description displayed before the semester schedule.

Once the schedule is final, describe only what the scheduled courses teach. Use one or two concise sentences about the programme's focus, using supported disciplines, substantial themes and broad methods. Keep course names, named tools, case studies, assignments and other course-level details in course descriptions or working notes. Never invent a potential application, example, assignment or speciality to fit an interest. Give each included option a distinct academic emphasis and describe it independently of the comparator and internal alternative types.

Use the approved student disclaimer recorded in Section 3.4 of the Master Specification.

Apply [the repository boundary](UCR_Pathways_Master_Specification.md#91-repository-boundary--14-december-2026) to every output and fixture. The entire graduate dataset, including completed tracks and courses, and all individual student interests and interpretations remain private. Use synthetic examples in public tests.

Canonical real-student records remain private. After academic generation and validation, place completed JSON records directly in the ignored local `private/student-records/` directory. The documented registration command detects all files not yet present in the private access index and processes them as one all-or-nothing batch. Registration and deployment are separate: operators may accumulate several registered batches and deploy the complete dataset once when ready. `student-access.json` is the authoritative machine-readable index. The operator-facing private CSV is regenerated after every registration from that index and contains the complete cumulative record-ID/access-code mapping, not only the most recent batch. Never commit a record, original interest statement, interpretation or access mapping to GitHub.

Before handoff, run `python scripts/validate-course-feasibility.py <draft.json> --prepare-student <id>.json` in private staging with a new output path. The tool derives each scheduled UCR course’s numeric `level` from the hundreds digit of its official workbook code (1, 2 or 3). It writes only the bytes that pass registration’s read-only R checks. A recheck of an existing student file verifies stored levels without repairing them. If R, jsonlite or openssl is unavailable or any check fails, withhold delivery until the checks pass. Deliver the validated file unchanged. The final mechanical gate rechecks the comparator-first record structure; six semesters with four courses each; 24 unique scheduled courses; at least six 300-level courses; Personal & Professional Development exactly once in Year 1; required comparator identity and official-source metadata; complete comparator components when the record supplies canonical components; complete 180-EC comparison coverage; one-to-one correspondence between scheduled UCR courses and comparison rows; the standardized UCR-only Optional independent research element exactly once per UCR alternative and excluded from programme totals and scheduled-course matching; and the pairwise 30-EC/four-course distinctness floor for multiple UCR alternatives. The unchanged retained `p-001`–`p-005` fixtures preserve their existing legacy validation treatment and are not rewritten by this gate.

Operators continue to register and deploy with the existing R commands. They need no separate Python or Node.js step. Workbook checks remain part of academic production under Section 2.2. Course relevance, interpretation quality, alignment fairness and other substantive academic judgments likewise remain production-stage responsibilities rather than deployment rules.

## 3.4 Student record numbering

Read the [next student record ID](../data/reference/next-student-record-id.txt) on GitHub `main` for every new real-student record. Use that ID in the JSON `id` and name the file `<id>.json`. Revisions keep the existing ID. If the counter is missing or invalid, report the blocker.

After validation and before handing over the record, claim the ID by advancing the counter on `main`. Increment the numeric suffix by one, keeping at least three digits. Commit only the updated counter with the message `Advance next student record ID`, using the branch revision from which you read the counter as the commit's parent. Verify that the commit landed before handing over the record. If `main` advances before your commit lands, read the counter again. If the ID has changed, update the JSON ID and filename and revalidate before retrying.

---

# 4. Counselor workflow

## 4.1 Unit, scope and identity

The production unit is one normalized target from `data/registry/programmes.csv`.

A target is currently in scope only when:

- `production_eligible=true`;
- `production_order` is nonblank; and
- `programme_type=standard`.

`joint-degree`, `double-bachelor` and `dual-degree-route` targets remain valid normalized registry targets but are temporarily outside counselor comparison production. Do not alter registry identity or lifecycle fields merely to implement that presentation-scope exclusion.

The stable production identity is `counselor_programme_id`. Source worksheet rows, offered-programme UUIDs, programme-unit codes, recognized-programme codes, language/mode and campus registrations are provenance/normalization inputs rather than independent comparison identities.

Follow `production_order` among in-scope targets. Production is resumable: skip a target only when a completed current production record already exists and requires no repair.

## 4.2 Programme-interest evidence

Retrieve normalized programme-interest rows linked to the exact `counselor_programme_id`.

Use relationship types as follows:

- **Direct programme interest** and **Stable study direction** — strongest evidence for related directions;
- **Curricular topic** — may broaden the substantive picture;
- **Illustrative or temporary topic** and **Outcome or individual trajectory** — may inform applications/themes cautiously but do not by themselves define the core or a major direction.

Where `target_mapping_status=inherited-across-split-targets`, the row is provenance/general discovery context only and is not target-specific academic evidence unless independently corroborated by current official evidence for that exact target.

A search term never changes or personalizes the fixed comparison.

Programme-interest data describe interests associated with the target programme. They do **not** establish that an imagined individual student also has unrelated additional interests. Use them to identify defensible academic directions, not to invent a fictional personal profile.

For construction, retrieve **every** `programme_interests` row linked to the exact `counselor_programme_id` and assign it one construction role before defining additional alternatives:

- `Direct programme interest` and `Stable study direction` → **generator-eligible**: may generate a candidate direction;
- `Curricular topic` → **support-only**: may strengthen or enrich a direction but may not generate one by itself;
- `Illustrative or temporary topic` and `Outcome or individual trajectory` → **search-only**: retain for discovery but do not use to generate UCR alternatives;
- `target_mapping_status=inherited-across-split-targets` → **excluded-inherited** for construction unless the same substantive direction is independently corroborated for the exact target by current official evidence.

Do not select a convenient subset of generator-eligible rows. Account for every generator-eligible row exactly once for construction purposes in one of two ways:

1. mark it as substantively covered by the core/closest-match concept when it does not imply a genuinely different route; or
2. assign it to a coherent candidate direction that could in principle organize an additional alternative.

Do not create an omnibus residual candidate such as `Other eligible programme-interest directions` merely to collect unrelated rows or satisfy a completeness check. Each candidate direction must have a specific academic label and one coherent organising logic. Several generator-eligible rows may be clustered only when they genuinely describe the same substantive direction. A single isolated generator-eligible row may stand alone when it is itself a coherent direction. Assess each candidate direction independently for inclusion or rejection; do not use one blanket rejection rationale for substantively unrelated directions.

Record all assessed rows, the rows substantively covered by the closest-match core, and the exact generating/supporting rows for every candidate direction so that coverage, inclusion and rejection decisions are auditable. Support-only rows may strengthen a candidate but do not satisfy the requirement to account for generator-eligible rows.

## 4.3 Canonical counselor production pipeline

Complete the following sequence for **one target end-to-end** before moving to the next target.

### Step 1 — Confirm target and reconstruct the external programme

Confirm normalized identity, institutions and provenance. Research the exact academic programme/route represented by the normalized target and reconstruct one coherent valid 180-EC pathway under Section 2.1.

When the target is a normalized merge, research the current academic programme rather than re-splitting administrative registrations. When it is a normalized split, research the exact named route/track represented by that target. When the target is generic but the current programme contains formal routes, apply the neutral route-selection hierarchy in Section 2.1; never choose the route by reference to UCR fit.

If current official evidence materially conflicts with normalized identity, treat it as a registry exception rather than silently changing the target.

### Step 2 — Build the evidence-backed academic interest map

Build the map **before selecting any UCR courses**. The UCR course catalogue must not generate the map.

The map has three layers:

**Core field** — defining disciplines/subfields, foundations/progression, methods/mathematics/statistics/research training, advanced/specialist work and thesis/capstone where relevant.

**Adjacent directions** — genuinely related directions supported by formal routes/specializations, stable study directions, strong direct programme interests, recurring curricular connections or programme-supported questions/applications.

**Questions and applications** — evidenced questions, phenomena, problems and applications that the field addresses and that could support a broader programme.

Every substantive map item must be traceable to at least one current official source for the exact target or one valid target-specific programme-interest row.

Adjacent directions and questions/applications may legitimately be empty. Absence of evidence is a reason to stop generating alternatives, not a reason to fill the map from the UCR catalogue.

When programme-interest rows are available, the evidence map must reflect the complete construction assessment described in Section 4.2. Build candidate directions from substantive clusters of generator-eligible interests, using support-only rows only as supplementary evidence. Rows already substantively represented by the core/closest-match concept should be recorded as such rather than forced into an artificial residual candidate. A single isolated interest row may define a candidate only when it is itself a coherent substantive direction. Search-only and excluded-inherited rows must not enter candidate construction. Preserve the exact interest-row provenance and disposition of each candidate direction in `academicRationale.interestSelection`.

### Step 3 — Freeze Alternative 1

Define the closest feasible UCR concept from the core field. Reproduce as closely as feasible the substantive core, progression, methods and advanced work. Preserve genuine UCR limitations rather than compensating with weakly related material.

Freeze this concept before selecting courses.

### Step 4 — Select, trace and validate Alternative 1

Use the enriched UCR course database only after the concept is frozen. Select courses because their actual content implements that concept.

Except for mandatory `ACCPPDE101` Personal & Professional Development, every course must map concretely to one or more evidenced items used by the concept. Generic claims such as “adds breadth,” “adds context,” “provides another perspective,” or “helps understand complex systems” do not count unless that perspective/context is itself evidenced and directly relevant.

Create one course-traceability entry for every non-PPD course. Each entry must identify:

- the exact `courseCode`;
- one or more evidence-map items used by the alternative concept; and
- a concise rationale explaining the course's substantive contribution to that concept.

The mapping must be specific enough to answer, without reconstructing hidden reasoning, **why this particular course belongs in this particular programme**. A course may map to several evidenced items where appropriate, but a generic alternative-level rationale is not a substitute for course-level traceability.

Then schedule the curriculum under Section 2.2. Apply the mechanical prerequisite, availability and credit checks as hard constraints, and use advisory progression signals to prefer a sensible sequence where feasible. Do not fail an otherwise valid schedule solely because another academically reasonable order might be preferable.

### Step 5 — Consider Alternative 2

Return to the evidence map before looking for courses. Identify one coherent alternative concept that differs substantively from Alternative 1 and is supported by map items. It may use an adjacent direction, a question/application, or another defensible reorganisation of the evidenced field.

Freeze the concept first, then select courses, create the same per-course traceability required in Step 4, validate mechanical feasibility, review advisory progression, and record a concrete distinctness rationale explaining the educational choice that differs from Alternative 1 and how that choice materially changes course selection.

After the schedule is complete, apply the Section 2.3 mechanical floor. Alternative 2 must differ from Alternative 1 by at least **30 EC / 4 courses** in each programme. If it does not, reject Alternative 2 as `not-substantively-distinct`; do not make arbitrary course substitutions to force it over the threshold.

If no concept passes evidence, coherence, distinctness and feasibility, stop at one and record the stopping reason.

### Step 6 — Consider Alternative 3

Only if Alternative 2 is included, repeat Step 5 for one further defensible concept. It must be substantively distinct from the already included alternatives and remain inside the evidence boundary. Apply the same per-course traceability, advisory progression review and mechanical-feasibility requirements.

After scheduling, Alternative 3 must pass the **30 EC / 4-course floor separately against Alternative 1 and Alternative 2**. Failing either pairwise comparison means Alternative 3 is `not-substantively-distinct` and must not be included.

If it fails any gate, stop at two and record the stopping reason. If it passes, include three and record `maximum-reached` as the stopping state.

### Step 6A — Finalize visible UCR labels

After every included 24-course UCR curriculum has been selected, scheduled and validated, review its visible label against the completed curriculum. Preserve the generating `concept` separately in the academic rationale. The final `label` must describe what the completed programme actually contains and must not let one motivating strand masquerade as the whole programme. Use a single-field label only when the completed curriculum is genuinely dominated by that field; otherwise use an accurate combination or question/application label. Record a concise `labelRationale` for each UCR alternative.

### Step 7 — Schedule terms

For the current counselor corpus use the fixed **Fall 2026 UCR start**:

- Semester 1: `2026h2`
- Semester 2: `2027h1`
- Semester 3: `2027h2`
- Semester 4: `2028h1`
- Semester 5: `2028h2`
- Semester 6: `2029h1`

### Step 8 — Build the comparison

Only after the external curriculum, or an explicitly accepted §2.1A boundary, and all complete UCR curricula have been constructed and validated, construct comparison blocks under Section 5.

Identify whether the comparator has one clear bachelor thesis, capstone, research project or equivalent independent-research component. Record that component's stable `componentId` as `researchComponentId`; record `researchComponentId: null` when no such comparator component exists. This decision controls only placement of the standardized UCR optional-research comparison element and does not alter comparator reconstruction, UCR course selection or scheduling.

### Step 8A — Reconcile the completed academic decisions

Before encoding the production record, audit the completed curricula rather than relying on the original intentions. For every included alternative, confirm the full chain from permitted evidence to the frozen concept and from that concept to the actual content of every selected non-PPD course. Check that the final label, rationale and comparison claims describe the completed curriculum without overstating direct disciplinary coverage or turning a complementary course into a substitute.

Reassess every rejected candidate against the completed alternatives. If its evidence is already substantively covered and does not produce a genuinely different curriculum, record `not-substantively-distinct`; if its concept cannot support a credible 24-course programme, record the applicable evidence, coherence or feasibility failure. Finally, recheck every named comparator route and material comparator component against current official evidence for the applicable academic year. Schema validity and numerical distinctness do not replace this reconciliation.

Before approving a counselor comparison or an academic no-match, check the closest existing target with a different academic decision. Start with the same programme at another provider, including equivalent Dutch and English titles. Compare the exact routes, required subjects and the scope actually assessed. If a peer exists, name it in the case evidence and explain in one or two sentences which target-specific difference justifies the outcomes. If the evidence supports the same conclusion, correct the affected judgment through the decision and compiler workflow. Shared course counts can locate cases for review. The academic test remains whether the feasible UCR curriculum sustains a central question of the target through advanced taught study.

### Step 9 — Create and validate the production record

After all academic decisions and completion-gate judgments are finished, encode them using the active counselor decision contract, `decisionSchemaVersion: "2.0"`. The compact v2 decision must state every fact or judgment that the compiler cannot safely derive, including the comparator route and components, official sources, alternative concepts and outcomes, verified selected-course facts, six explicit semester assignments, final labels and label review, programme-interest construction ownership, course-to-basis relationships and substantive reasons, progression and distinctness judgments, block placement, comparator matches or explicit unmatched status, `researchComponentId` (a comparator component ID or explicit `null`), and the stopping decision.

Commit that decision file to the existing `main` branch. GitHub Actions runs the v2 deterministic compiler, builds the proposed canonical counselor record under Section 7, and runs the counselor validators. It publishes the canonical comparison to `main` only when compilation and validation both succeed. The compiler may expand source and evidence tokens, add normalized registry data and assessed-interest objects, add fixed semester labels and terms, repeat verified course metadata, create programme IDs, rows, cells, alignment objects and audit bookkeeping, and calculate counts and totals. It must never invent a missing academic decision and must fail if the target canonical comparison already exists. Decision schema v1 remains available only through the explicitly versioned fallback command; do not use it for new production files.

Do not begin the next target until the Action has published a validated canonical comparison or exception and committed it to `main`. A failed Action is an incomplete target, not a production checkpoint.

For an authorized re-audit repair of an existing canonical record whose root decision is absent, recover an explicit v2 decision from the independently verified original choices. Preserve the original canonical version, missing-decision fact and recovery provenance in the case evidence. Recovering a decision does not certify the old record by itself: recheck sources, interests, courses, schedules and claims, implement bounded corrections, compile to a new temporary path and commit the recovered decision with its regenerated canonical pair. The workflow recognizes this as a repair only when the canonical path existed in the parent commit and is modified in the same commit. It replays and compares the committed result rather than attempting to overwrite it through new-production publishing. Normal new production retains its no-overwrite guard; one active root decision per commit and independent final verification still apply. Retained v1 recovery support does not require downgrading a decision that can be explicitly recovered under v2. `python scripts/test-counselor-recovery.py` exercises these workflow boundaries in isolated git fixtures.

## 4.4 Counselor exceptions

For authorized first-stage remediation, use `ucr-assessment-pending` when a corrected, complete 180-EC external curriculum is verified but the separate UCR assessment has not been completed or must be reconsidered because the external basis changed. This is a recorded remediation handoff, not a no-match judgment or an unresolved external curriculum. It requires the same complete external reconstruction and route/source evidence as a comparison, contains no UCR alternative, and must not be counted as a completed UCR assessment. Preserve the superseded exception judgment in the remediation register. Do not use this state to bypass the academic completion gate for new production.

Research and reconstruct the external programme first. Test the closest UCR Alternative 1 against current target-specific evidence and the enriched UCR course database. If its 24 courses cannot form an academically defensible programme, publish `recordStatus: "exception"` with type `no-defensible-ucr-match`; do not manufacture a match. Preserve the complete 180-EC external curriculum by default, or the explicitly accepted verified boundary under §2.1A, with official sources, academic year, compulsory and choice structure, route-selection basis, thesis and source notes. In the compact decision and generated record, include an `exception` object with a substantive reason, date checked, curriculum context and a concrete UCR course-database assessment. No UCR programme or comparison blocks are encoded.

When official evidence cannot establish a reliable external curriculum after reasonable research, use `external-programme-unresolved`; when official evidence materially conflicts with the normalized target, use `registry-exception`. Record what is supported, explain the unresolved facts and do not invent components or force a 180-EC reconstruction for these two types. An unfinished or failed attempt is not an exception: commit the compact academic decision, pass exception-specific validation and publish the generated record in `data/counselor/comparisons/` before marking the target complete.

Existing comparison records without `recordStatus` remain comparisons; an explicit `recordStatus: "comparison"` has the same meaning. All normal comparison gates, including one to three alternatives, remain unchanged. If Alternative 2 or 3 cannot be established, stop with the number of defensible alternatives already completed rather than use an exception.

A non-standard target excluded by the current scope is not a blocked case; it is simply outside production scope.

---

# 5. Comparison construction

Construct comparison blocks only from the **completed and validated 180-EC curricula**, or the explicit external boundary accepted under §2.1A. The blocks are a lossless classification and alignment of those curricula, not a selective analytical summary.

Apply all of the following rules:

- there is no required number of blocks and no default three-block or 60/60/60 structure;
- every included UCR course must appear in the comparison **exactly once**, including `ACCPPDE101` Personal & Professional Development;
- every external curriculum component in the reconstructed coherent pathway must appear **exactly once**;
- the scheduled/canonical components for every included programme column must total **180 EC**, except the expressly qualified external boundary in §2.1A;
- every UCR alternative additionally displays **Optional independent research — 15 EC** as a standardized comparison-only element; it is not a scheduled course, is excluded from the 24-course and 180-EC totals, and must never be added to the enriched UCR course database;
- when `researchComponentId` identifies a comparator bachelor thesis, capstone, research project or equivalent independent-research component, place the UCR optional-research element in that comparator row in every UCR column when those cells are otherwise blank; if an existing substantive UCR course match already occupies that row, place the optional-research element in a separate row immediately adjacent within the same block rather than displacing the academic match;
- when `researchComponentId` is `null`, add a separate optional-research row in the same block as `ACCPPDE101` Personal & Professional Development;
- genuine open-elective, profiling or restricted-choice space in the external programme must appear explicitly as such and retain its actual EC value;
- one comparison cell represents one canonical course/component; do not combine several UCR courses into a prose bundle;

- for the UCR alternatives, exact `courseCode` identity is the **only** basis for sharing a row: build the UCR side of the comparison from the union of included UCR course codes, create one canonical row and block for each code, populate every UCR alternative that contains that exact code, and leave the other UCR cells blank;
- two different UCR course codes must occupy separate rows even when their content is similar; never create a row-level equivalence merely for visual alignment;
- assign the canonical block once for the course code within that comparison; the same course may not appear under different blocks in different UCR alternatives;
- **only after the UCR rows are fixed**, place every comparator component independently against the strongest defensible UCR counterpart, using actual component/course content rather than previous row position;
- a shared comparator/UCR row asserts a **meaningful curricular relationship**, not full course equivalence. Place components on the same row when the UCR course directly addresses an important and identifiable part of the comparator component's primary subject, disciplinary method or specific educational function, even when it does not reproduce the component's full scope, level or disciplinary framing;
- for a broad integrated comparator component that cannot defensibly be divided into separately credited elements, alignment with the strongest directly relevant UCR course is acceptable when the relationship independently meets the preceding standard. The alignment rationale must identify the shared subject, method or function and make the difference in scope clear. Being the strongest available course is not by itself sufficient;
- prefer the strongest adequate counterpart and use actual component/course content rather than title similarity alone. A direct same-subject match remains preferable to a looser thematic association (for example, Developmental Psychology belongs with Lifespan Developmental Psychology rather than with an unrelated social-science course);
- keep components on separate rows when the relationship is merely contextual, adjacent, incidental, generally useful background, based mainly on title similarity, or grounded only in a generic transferable method or educational function. Partial overlap does not by itself preclude alignment when it concerns an important and identifiable part of the comparator component. When no UCR course meets that standard, give the comparator component its own row with blank UCR cells. Never preserve or invent a weak match merely to reduce blank space;
- record the decision for every comparator component in `comparisonAlignment`: either `substantive-match` with the selected `ucrCourseCode`, or `unmatched`, together with a concise rationale. If the UCR row structure changes, comparator placement must be recomputed rather than carried over by row index;
- meaningful blank cells are legitimate when there is no sufficiently comparable component in another programme;
- unequal block sizes, unequal numbers of components within a block and structural gaps are legitimate and often desirable;
- methods, mathematics, statistics, econometrics, laboratory work and research training count as substantive disciplinary content where appropriate.

For current production records, comparison cells must refer back to the canonical programme data using stable identifiers rather than relying on free text alone:

- UCR cells use `courseCode` matching the scheduled UCR course;
- comparator cells use `componentId` matching the reconstructed external curriculum component.

Displayed text and credits must agree with the referenced canonical course/component. These stable references are validation keys; renderers may continue to display ordinary course/component names and EC values.

Start from substantive correspondences and differences and let them determine block number, titles, row alignment and size. Do not force one external component to equal one UCR course, move a component into more than one block, omit inconvenient components, or fill gaps for visual symmetry.

A pattern such as three round 60-EC blocks or identical allocations across several programme columns is a review signal when it appears repeatedly or without curricular justification; it is not forbidden when the actual curricula independently justify it.

Show EC credits consistently on both external and UCR components. Do not use numerical depth/breadth scores.

---

# 6. Reusable explanatory-note taxonomy

A note is optional and should appear only when a material difference could otherwise be misunderstood.

## `less-disciplinary-depth`

Use when UCR covers the field but the external programme provides a materially deeper specialist sequence.

> The [external programme] includes a more extensive sequence in [specialist areas]. At UCR, students can study [relevant UCR areas], but UCR does not offer the same depth or sequence in [field].

## `related-fields-not-full-discipline`

Use when UCR approaches the central subject/problem through related disciplines rather than offering the full disciplinary curriculum.

> The [external programme] combines [key components]. At UCR, students can approach [central subject/problem] through fields such as [relevant UCR fields]. These programmes therefore offer related perspectives rather than reproducing a full [discipline] curriculum.

## `missing-specialist-components`

Use when UCR provides a substantial core match but lacks particular specialist components.

> Both programmes include substantial study of [shared field]. The [external programme] additionally includes specialist work in [missing areas]. UCR students can instead combine [UCR strengths], but those specialist components are not offered at the same level of depth.

## `different-curricular-structure`

Use when similar substantive territory is organized differently.

> The [external programme] organizes study around a structured sequence in [discipline/route]. At UCR, comparable subjects are distributed across courses in [fields]. The UCR programme therefore covers related territory through a different curricular structure rather than reproducing the external programme course by course.

Populate only evidenced parameters, do not exaggerate equivalence, and omit the note when the comparison is already self-explanatory.

---

# 7. Canonical records

Create one canonical structured record before rendering any output.

## 7.1 Shared core

Preserve at minimum:

- stable record ID and `origin` (`student` or `counselor`);
- exactly one comparator identity and one to three ordered UCR alternative identities;
- comparator name, institution/provider, official source and the complete reconstructed 180-EC component list;
- complete 24-course set and six-semester schedule for each included UCR programme;
- comparison blocks that account for every canonical 180-EC component exactly once while preserving deliberate gaps in horizontal alignment, plus the standardized UCR-only **Optional independent research — 15 EC** comparison element;
- stable comparison references back to UCR course codes and comparator component IDs in current production records, with the optional-research element explicitly marked as comparison-only and excluded from programme-credit totals;
- explanatory-note type/parameters or rendered note where needed;
- academic validation status and internal source/verification metadata.

Optional internal `alternativeKind` metadata may describe an alternative as `closest-match`, `related-direction`, `question-led` or another approved type. It does not create a quota.

## 7.2 Student additions

Preserve original `interest_statement`, separate academic interpretation, internal delivery identifier where required, relevant cohort/starting-semester context and the rationale/stopping decision used to determine how many UCR alternatives were included. Store `academicRationale.alternatives` with exactly one entry for each included UCR programme; each entry contains the matching `programmeId` and its canonical `concept`. Counselor-specific evidence-map, programme-interest and course-traceability fields are not required merely to support the student description. Student records remain private.

## 7.3 Counselor additions

Current counselor production decision files use `decisionSchemaVersion: "2.0"`; compiled canonical records use `schemaVersion: "2.0"`.

The compact decision file is the auditable academic input to that canonical record. It carries the completed academic decisions and the verified UCR course facts needed at compilation time. V2 declares official URLs once in `sources`; tokens such as `s0` refer to those URLs, while integer evidence tokens refer to stable `programme_interests.csv` registry rows. The compiler obtains normalized provider metadata and the complete assessed-interest rows from current GitHub registry files, derives only mechanical record structure, and expands the explicit schedules, traceability and comparison layout. The AI production agent performs course selection and feasibility assessment against the repository workbook before compilation. The compiler deliberately does not make those academic decisions, so the verified selected-course code, name, level and credit facts remain explicit compact input. The decision file must not be treated as a second canonical comparison or as permission for the compiler to make academic choices.

The v1 compiler and v1 regression fixtures remain available as fallback and regression support during the initial v2 production period. They are not an alternative active production contract.

Preserve the permanent `counselor_programme_id`, normalized target metadata/provenance required by the current schema, and `academicRationale` containing:

- evidence-backed `coreField`;
- evidence-backed `adjacentDirections`, which may be empty;
- evidence-backed `questionsApplications`, which may be empty;
- complete programme-interest construction assessment, including every assessed row, generator-eligible rows substantively covered by the closest-match core, and each coherent candidate direction with its generating/supporting rows and disposition;
- one rationale object for every included UCR alternative, identifying its `programmeId`, concept, evidence-map basis and evidence;
- a course-traceability entry for every non-PPD course in every included UCR alternative, identifying the exact `courseCode`, the evidence-map item(s) it implements and a concise substantive rationale;
- a distinctness rationale for every included alternative after the first that explains the evidenced organising difference and the material curricular consequences.

The course-traceability set for each alternative must cover every scheduled non-PPD course exactly once. `ACCPPDE101` is exempt because its inclusion is mandatory rather than concept-generated. Traceability belongs to the canonical academic record rather than hidden working notes so that later audits can determine why each course was selected.

Preserve `alternativeSelection` containing the number of included UCR alternatives, a stopping state and a concise assessment. The included count must equal the number of UCR alternatives in `programmes`. For one or two alternatives, the stopping state explains why another was not defensible; for three, use `maximum-reached`.

The canonical comparator object must contain its complete reconstructed `components` list, or every independently verified component of its explicitly accepted §2.1A boundary. Each component has a stable `id`, display `name` and `credits`; the ordinary list totals 180 EC. Comparison cells then refer to those components by `componentId`.

Every UCR comparison cell must contain the scheduled course's `courseCode`. The cell text and credits must match that canonical course. This prevents a course from being duplicated, omitted or silently renamed in the comparison layer.

For current production records:

`id == programmeProvider.counselorProgrammeId == counselor_programme_id`

Use normalized arrays for languages and modes. Legacy provider/offering identifiers remain provenance only.

The canonical record contains semantic content, not renderer coordinates, CSS or page geometry.

---

## 7.4 Counselor audience content during progressive review

An optional top-level `audience` object is accepted by v2 decisions (and the retained v1 recovery compiler), preserved unchanged in the canonical record and checked by `counselor-audience.schema.json` and the manual audience validator. Its own `schemaVersion` is `1.0`; canonical and decision versions remain `2.0`. Absence remains valid during the case-by-case re-audit and never triggers automatic narrative migration.

Use the following fields only after checking their substance against the academic record and underlying evidence:

| Field | Meaning |
|---|---|
| `programmeDescription` | Concise account of what the external programme studies. |
| `comparisonExplanation` | Separate reader-facing explanation of comparison status, differences or limitations. |
| `curriculum.status` | `complete`, `partial` or `unresolved`; this is an evidenced display declaration, not a replacement academic decision. |
| `curriculum.componentIds` | Stable IDs of the verified curriculum components retained in the record. Complete requires all 180 EC; partial requires a nonempty verified subset and explicit limitation; unresolved requires an empty list and limitation. |
| `curriculum.yearLabel`, `routeLabel`, `limitation` | Clean academic year (`2026–2027`), concise route label, and material curriculum uncertainty. Do not copy investigation logs. |
| `conceptProgrammeIds` | Select existing `academicRationale.alternatives[].concept` text by programme ID after review. Keep the single canonical concept field. |
| `noteTypes` | Select an unambiguous existing `notes[].text` by type after reviewing its content. Internal note types are not automatically display content. |
| `componentNotes` | Reviewed reader-facing notes keyed by existing comparator component ID. |
| `cellNotes` | Reviewed `{programmeId, reference, text}` entries retained for academic traceability; `reference` is the cell's stable UCR course code or external component ID. No row-index mapping. |

The audience fields store reviewed evidence. They do not automatically generate prose sections on comparison pages. Partial or unresolved comparisons use the external-programme view unless the validated §2.1A contract supports a qualified comparison. An external-only override takes precedence. Component credits alone cannot establish a complete pathway.

For every new or revised visible comparison, read the description, comparison explanation, selected notes, alternative concepts, route, curriculum limitation and any assessed/excluded scope together. Identify the most consequential inference a reader could draw from the rows. Course names, headings and credit values often explain differences sufficiently. Where they do, use the shared introduction. Where they could obscure a disciplinary gap, professional or practical requirement, credit convention or evidential boundary, write the programme-specific introductory sentences in the existing case entry’s `introduction` in `data/counselor/presentation-overrides.json`. The renderer appends the two fixed reading sentences in Master Specification §4.4. Omit them from case copy. Use the approved academic record to verify each claim, the direction of the closest option and the treatment of shared and blank rows. Keep the wording specific to the illustrated route. Use the singular or plural opening in Master Specification §4.4. The UCR degree itself has its own introduction.

Use `route` for a concise, verified description of the pathway illustrated, and `optionTitles` keyed by programme ID for editorial labels. In `data/counselor/external-course-titles.json`, key English translations by the exact external title. Check for different meanings across programmes before sharing a translation. If only one displayed course or requirement has a translated title, show the original directly below the English title in the same cell. Offer the “Show original titles” control only when at least two displayed titles have translations. Apply this rule to comparisons and external curricula shown on their own. Preserve the academic source records and the UCR course names.

For the counselor closing section, select open minor and elective rows that need to move by their existing external component IDs in the case’s `closingChoices`. Keep named disciplinary electives with their subject. Research ordinarily follows its existing external research row or its PPD fallback into the closing section. Set `keepResearchInBlock` when its disciplinary or assessed context matters. Reuse a suitable final block by ID in `closingBlock`; otherwise the renderer creates the closing section. Use `blockTitles` to standardise headings and ensure they describe the rows that remain. These are display choices. The approved row contents, pairings, and canonical blocks remain the academic record.

Caution and qualified cases require an explicitly reviewed paragraph before release. Qualified copy includes the literal `{credits}` once where the documented total belongs. The renderer supplies the actual documented and nominal EC and links the paragraph to the full reviewed assessed and excluded scope. State any narrower assessed credit total explicitly. When editing the disclosure, store plain-language versions of the two reviewed statements in `scope.assessed` and `scope.excluded`. Preserve the distinction between unverified study and identified study with no individual correspondence assessment. For the latter, list the existing component IDs in `outside`. Keep these IDs separate from `closingChoices`. Check that every moved row contains only the external component and that every row survives exactly once. Never infer scope from a blank cell. Recheck these statements if a programme, route, status, presentation mode or scope changes. Existing academic records and decision files retain their original wording. New source fields cannot add disclosures. Run the counselor audience and rendered checks for shared presentation changes.

For presentation edits to exceptions, use `description` and `explanation` in the presentation settings. Keep the approved programme description and academic decision in the underlying records. Explain the subject first, beginning with “Students …”. For an established no-match, follow with any supported related UCR study and the principal gap. For unresolved cases, preserve the specific missing evidence. Use `status` only to identify the precise registry issue, such as a discontinued language track. For a withheld comparison, suppress the comparison explanation. Only a distinct qualification about the verified academic core needs a second paragraph. Display only the approved curriculum components with their recorded credits. Label incomplete curricula clearly and retain the brief caveat when a no-match conclusion rests on the verified academic core. Detailed credit reconciliation, access issues, and assessed or excluded scope stay in the canonical record and review documentation.

An earlier editorial pass changed only the displayed audience fields for some records. For four comparisons restored on 11 December 2026, `docs/qc/evidence/counselor-restored-comparisons-2026-12-11.json` records the exact prior file hashes. The validator restores the original description from the decision in memory and verifies the entire approved snapshot. This historical allowance cannot cover later edits.

During academic review, check selected concepts and notes against their sources and retain consequential limitations in the academic record. A comparison introduction requires a separate editorial judgment under §4.4. An ordinary case review does not require launching Shiny.

Course-description corrections remain code-keyed in `pilot/shiny/data/courses/*.json`, with `descriptionSources` provenance for reviewed entries. Record `courseName`, `sourceField`, the reviewed historical workbook blob, source/description SHA-256, review date/note and verbatim/edited mode. A changed selected source field, course name or displayed text requires course-specific review. An unrelated workbook edit does not invalidate unchanged reviewed prose; retain its historical workbook identifier. `python scripts/validate-course-descriptions.py` checks fidelity; edited prose still requires substantive review. The current selected fields are not a universal preference order.

---

# 8. Library and public-export boundaries

The counselor record library stores one completed comparison or exception per in-scope normalized target. Discovery programme metadata and programme-interest indexes remain separate from comparison content. Do not flatten all interests into a comparison record; preserve the evidence and construction assessment required to audit the included alternatives and stopping decision without turning the comparison record into a second discovery index.

During incremental counselor production, publish individual files under `data/counselor/comparisons/` through the decision-file, compiler and validation workflow. Do not create the final production `programmes.json` or `interests.json` discovery indexes until the comparison corpus is complete and quality-controlled. Leave pilot indexes unchanged.

Neither workflow publishes automatically. Public export requires substantive human review and explicit public-use approval. Derive publication-safe records from canonical academic records without reselecting courses, rebuilding alignments or inventing renderer-specific academic facts.

---

# 9. Completion gates

The purpose of final QC is to confirm that the procedure above was followed, not to restate it in a second instruction set.

Once a record has passed the completion gates and been published, reopen it only for a hard-rule violation or a material error. Material errors include a materially inaccurate comparator reconstruction, an unsupported alternative, a weak or irrelevant course choice, an omitted curriculum component, a clearly misleading alignment or an inaccurate rationale that changes the academic interpretation. Do not reopen a record merely because another reasonable course choice, sequence, block placement or alignment could have been made.

## 9.1 Record-level counselor gates

A counselor record is complete only when all six gates pass:

1. **Evidence gate** — external programme is fairly reconstructed; any named comparator route is confirmed by current official evidence for the applicable academic year, follows the neutral route-selection rule and is recorded when material; every substantive interest-map item used in an alternative is evidence-backed for the exact target; and every generator-eligible interest row is either substantively covered by the closest-match core or assigned to a coherent candidate direction rather than an omnibus residual bucket.
2. **Alternative gate** — Alternative 1 is the closest defensible response; each additional alternative passed evidence, coherence, qualitative distinctness, the pairwise **30 EC / 4-course minimum**, and feasibility; its different organising logic produces material curricular consequences; the sequential stopping decision is recorded; and no skipped slot or relabelled near-duplicate was manufactured later.
3. **Course gate** — every non-PPD course has one explicit course-traceability entry linking its actual content to evidenced concept items with a substantive rationale; the rationale accurately presents the course as a direct or specific complementary contribution; no merely adjacent course is treated as a substitute or justified only through generic breadth/context language; every included alternative after the first has a concrete distinctness rationale; and courses changed to establish distinctness are genuine consequences of the evidenced concept rather than arbitrary threshold-filling substitutions.
4. **Feasibility gate** — all mechanical UCR schedule constraints pass against the enriched database, including formal prerequisites and planned semester availability. Advisory progression has been considered where feasible but is not an independent reason for failure.
5. **Comparison gate** — every included programme still accounts for exactly 180 EC of canonical curriculum, except the explicitly accepted external boundary in §2.1A; each canonical UCR course/external component appears exactly once; PPD is visible; **Optional independent research — 15 EC** appears once in every UCR column as a comparison-only element and is excluded from the 180-EC total; its placement follows `researchComponentId` or the PPD-block fallback; stable references agree with canonical data; every shared comparator/UCR row represents a meaningful curricular relationship under Section 5; and block alignment preserves genuine gaps rather than imposing a symmetry template.
6. **Record gate** — the current counselor schema/validator passes and normalized identity/provenance matches the registry.

## 9.2 Batch-level counselor QC

After all individually completed records pass the gates, use batch QC primarily to identify **systematic** failure modes and recurring process problems:

- unsupported domains or cross-disciplinary jumps;
- generic/interchangeable alternative concepts across unrelated targets;
- recurring course palettes or course reuse without independent justification;
- systematic disregard of clear advisory progression despite readily available foundation-first sequencing;
- omnibus residual interest clusters or repeated use of blanket rejection rationales for unrelated candidate directions;
- systematic production of three alternatives regardless of evidence;
- systematic production of only one alternative to avoid the work of testing additional possibilities;
- recurring block templates or equal allocations that are not independently justified by the curricula;
- systematic weakening of external programmes or route choices selected for UCR convenience.

Similarity between genuinely related programmes is not itself a defect. Do not change a sound record merely to create artificial variety. The 30-EC rule is a minimum safeguard against near-duplicates, not a target for maximizing difference.

If the same debatable judgment recurs across otherwise valid records, improve the governing rule for future production rather than repeatedly revising completed records. Reopen an existing record only when its own issue meets the hard-rule or material-error threshold above.

## 9.3 Student completion

Confirm the student input is preserved verbatim, interpretation stored separately, the UCR programmes were generated and named directly from that interpreted input before comparator selection, the number of alternatives follows the sequential evidence/coherence/distinctness/feasibility rule, every pair of included UCR alternatives passes the **30 EC / 4-course distinctness floor**, every included UCR schedule satisfies the mechanical constraints and has considered advisory progression where feasible, every non-PPD course has a concrete substantive relationship to the evidenced programme concept, every comparison column accounts for the complete 180 EC without duplication or omission, comparison alignment is fair, and privacy/publication boundaries are respected.

**Review the final text students will see.** Read all student-visible free text. Keep it to the verbatim submission, academic interpretation, UCR programme titles and descriptions, and explanatory notes justified under Section 6. Verify the interpretation against the submission and Section 3.1. Check every substantive claim in each programme title and description against the scheduled courses' outlines or official descriptions, including what the wording implies about depth, breadth, integration or practical experience. Use the level of detail in Section 3.3 and record supporting course codes and evidence in the working notes.

Before handoff, remove unsupported wording and internal production commentary, and correct any decisions affected by excluded interests. Establish wording accuracy from course evidence regardless of mechanical validation results. Only then release the requested artifact or library record.

## 9.4 Authorised comprehensive counselor re-audits

The [review protocol](qc/counselor-comprehensive-reaudit-protocol.md) owns the integrated six-stage review, independent source-first final verification, evidence reuse, shared checks and publication procedure. Read `data/counselor/qc/comprehensive-reaudit.json` and follow its `activeAudit` pointer when present. The active register alone owns current scope, assignments, pauses, retry counts, progress and release authority. A review or workflow-maintenance request does not resume a paused corpus.

Scheduled publication recovery follows Master Specification §12.1 and the review protocol. Recoverable technical failures checkpoint and end the current execution while the existing schedule remains enabled. Resume the same case, preserve its verified work, and count publication failures separately from academic source failures.

For ordinary counselor cases, stages 5–6 review all reader-facing record fields, audience selections, source links and selected course-description text without launching Shiny. R, browser installation, live modal checks and screenshots are not per-case completion requirements. Record source-first academic, mechanical and content verification under the active register's explicit review policy; do not infer approval merely because runtime testing is no longer required. Test app/renderer code changes through the relevant runtime regressions, and inspect representative actual desktop/mobile rendering before final release. Missing local R/browser software does not pause academic record review.

Preserve independently verified academic work and correct material errors through the existing decision/compiler workflow. Reassess only conclusions whose foundations changed, subject to any explicitly authorised fresh-review scope. Prior approval is never evidence of correctness. An integrated case review includes its necessary corrections, affected downstream reassessment and separately identified source-first final pass; it does not create a later second comprehensive academic audit.

Before final corpus release, require strict full JSON Schema validation of every canonical record as well as operational validation, closed academic dependencies, consistent indexes and representative actual release rendering. A read-only inventory of legacy schema failures is not a passing release gate. Resolve missing candidate evidence during the applicable academic case review rather than fabricating references or weakening its requirement. Historical discrepancy reports remain historical evidence; current inventories determine remaining work. Public release and counselor deployment require their own explicit authorisation.
