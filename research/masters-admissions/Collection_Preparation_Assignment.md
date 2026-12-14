# Phase 1 — Prepare collection of Dutch master's admission requirements

14 December 2026 · University College Roosevelt

Prepare a repeatable process for collecting the full population of relevant Dutch research-university master's admission requirements. The immediate deliverable is a tested collection method and a complete register of work. Stop before population-wide admissions research.

## Decisions already made

Read the [project roadmap](../../future/postgraduate-planning.md), [repository rules](../../AGENTS.md), [database instructions](database/AGENTS.md), [pilot protocol](PILOT_PROTOCOL.md) and [expansion review](EXPANSION_REVIEW.md) on current GitHub main. Inspect the actual workbooks, CSV files, evidence notes and validators. Record the starting commit and source versions.

- Focus on a UCR Liberal Arts and Sciences graduate with a Dutch research-university degree. Prioritize direct September 2027 entry. Record other intakes, routes and exceptions where relevant. Identify undated, future, superseded and conflicting evidence explicitly.
- Phase 2 will collect what universities require. Preserve their terminology and logical rules. Defer academic taxonomy, UCR course mappings and equivalence decisions until the entire collection exercise is complete. For example, record any university definition of methods credits. Leave an unspecified definition open.
- Treat UCR psychology courses as continuous across curriculum renewal for later interpretation. Preserve the wording of named UCR routes. Neither this assumption nor any other equivalence needs confirmation before collection.
- Maintain the existing flat Excel design with one row per condition. Prefer the smallest changes that preserve the evidence. Keep the work register separate from admissions conditions.

## 1. Establish the work register from the existing population

In the UCR Pathways project, retrieve the saved file by exact name, `DUO_RIO_HO_Opleidingsoverzicht_2026-08-21.csv`. The [DUO dataset](https://onderwijsdata.duo.nl/datasets/ho_opleidingsoverzicht) identifies its origin. Use the dated copy for reproducibility. Its SHA-256 is `b84a318ee723993c7f5401bac550601d52d187f70467be1c19c2d66e0a913810`. If unavailable, check the project files and UCR Pathways Space. If still missing or materially different, report the discrepancy and continue the independent audit.

Filter NIVEAU to WO-MA. Reproduce the following baseline using the original columns.

| SOORT | Rows | Distinct ONDERWIJSBESTUURID and OPLEIDINGSEENHEIDCODE pairs |
| --- | ---: | ---: |
| OPLEIDING | 1,068 | 810 |
| VARIANT | 805 | 733 |

These 1,873 rows describe current and planned publicly funded provision in the snapshot. They do not establish the number of separate admissions investigations.

- Retain a stable crosswalk from every source row to a programme, variant, parent or documented exception. Preserve recognised codes as text. Check joint degrees, multiple providers, locations, delivery modes, languages, duplicate listings, dates, closed intake and missing values.
- Distinguish shared admission rules from track-specific conditions. Do not equate a governing board with an admissions unit or merge solely on title or code. Where evidence is missing, mark the proposed grouping for reconciliation.
- Create a register with stable identifiers, provider, programme and track, parent links, scope, grouping rationale, source pointers, verification status and next action. Reconcile existing pilot IDs. Explain the counts from raw rows through provisional investigation targets, exclusions and unresolved records.
- Provide a procedure for Phase 2 to check official university catalogues for omitted specialisations, changed offerings and routes shared across programmes. Preserve baseline counts separately from additions. Report gaps outside the source population.

## 2. Audit the collection design

For each item below identify what the current schema captures, what would be lost and how to preserve it. Distinguish evidence that must be captured at first visit from derived classifications that can wait.

| Area | Information to preserve |
| --- | --- |
| Identity and applicability | Institution, programme, specialisation, intake, applicant category, degree or major restrictions, named university college, LAS and UCR provisions |
| Admission routes | Direct admission, individual assessment, selection, alternatives, exceptions, minors, bridging courses and pre-masters with access restrictions |
| Logic | Mandatory combinations, nested alternatives, thresholds, units, levels, subsets, shared credit pools, caps, reuse rules, exclusions and ambiguous cases |
| Academic content | University definitions and examples, named subjects, methods, research, projects, writing, thesis, competencies and documentation of workload |
| Additional conditions | Grades, tests and alternatives, language exemptions, motivation, references, portfolios, selection, timing and applicant-specific deadlines |
| Evidence and updates | Official URLs, precise sections, checklists, regulations, source dates, verification dates, applicable cycles, unresolved conflicts, evidence revisions and dependencies |

Design the record so another reviewer can reconstruct the rule without relying on the first researcher's interpretation. Distinguish absent information from a confirmed absence of a requirement. Keep permissible dated evidence privately where useful. Preserve provenance for each claim. Retain the source rule when introducing a structured representation.

## 3. Test before scaling

Inventory the 40-programme research pilot and reconcile it with the production workbook's 11 IDs and 298 condition rows. These sets can overlap. Check the actual overlap. Preserve both originals, including their identifiers and evidence history. Review the latest private pilot evidence in the UCR Pathways Space for omissions and changes since the November collection. The prototype's academic judgments remain provisional.

Apply the proposed structure to all 11 production cases in a separate test copy. Use the other pilot records to find missing structures and test exceptions. Run the existing reconstruction checks and add cases for nested alternatives, subject-credit caps, mutually exclusive routes, named UCR provisions, deadline exceptions and incomplete evidence. Verify against original sources where needed. Have an independent reviewer reconstruct a varied subset, including a near miss and an unresolved case. Record disagreements, corrections and limits. Do not silently rewrite the production workbook.

## 4. Deliver and stop

Provide the following in a form a fresh session can use.

1. A concise audit with required changes, reasons, findings and any recurring decisions for Alexei.
2. A flat population and work register with row-level reconciliation, a reproducible builder and validation report.
3. A proposed data dictionary, collection protocol, test workbook and migration instructions that preserve old records.
4. Reusable checks for coverage, missing sources, logic, consistency, duplicate assignments and independent verification. Demonstrate that deliberately invalid examples fail.
5. A practical batch and checkpoint procedure. Identify who is working on each target, what was verified, what remains blocked and how to resume without repeating accepted work. Demonstrate a restart using the test cases.

Keep internal workbooks, test outputs and private inputs in ChatGPT and link deliverables from the UCR Pathways Space. Record the date, changes, checks, last checkpoint and blockers. Keep any authorized repository collection work under `research/masters-admissions/database/`. Do not publish private materials, contact institutions, change live applications or start Phase 2. Report readiness and the few decisions that would materially affect collection. Write the definitive Phase 2 assignment only after Alexei reviews Phase 1.
