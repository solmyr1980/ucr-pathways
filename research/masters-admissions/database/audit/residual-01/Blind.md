# Independent reconstruction of academic entry requirements

Use this brief alone. Work from official public university and regulatory sources. Do not consult prior project material, chat history, GitHub search, admissions datasets, cached team notes or other reviewers’ conclusions. If earlier answers or findings are visible, stop and disclose the exposure. Do not search for the project. Give fresh specialists only this text and their allocation.

## Fixed sample

| ID | University | RIO | Programme |
|---|---|---|---|
| MA-78 | Tilburg | 60960 | Linguistics and Communication Sciences (research) |
| MA-79 | Tilburg | 65018 | Data Science in Business and Entrepreneurship (joint degree) |
| MA-82 | Maastricht | 60002 | European Studies on Society, Science and Technology |
| MA-83 | Maastricht | 60003 | European Public Affairs |

Use Astra 6.3 Ultra. Assign one independent lead per group in parallel. Additional specialists may divide distinct source families within the session. Keep initial searches independent. The coordinator checks every group and resolves internal disagreements using original sources before publication. Log anonymous roles, their work and any limits.

## Research question

What published academic conditions determine entry and progression for a student planning a Dutch research-university Liberal Arts and Sciences bachelor’s degree? Prioritise September 2027 entry. Reconstruct the position as of 15 December 2026. Record later evidence separately. Never backdate a current page merely because it covers the same intake.

Verify identities against the official catalogue in both directions. Enumerate all applicable tracks, starts, applicant categories, selection paths, preparation options and onward academic gates. Follow substantive references to the issuing authority. Compare relevant official language versions, programme rules and general regulations. Keep distinct cohorts and conditional alternatives separate. Document negative searches and inaccessible sources. Where a path demonstrably excludes this profile, retain the boundary and evidence. If it can plausibly be reached through additional study, investigate it fully.

Record academic subjects, levels, credits, combinations, grades, language, selection, assessed evidence and exemptions. For preparation cover entry, assignment, broad content, load, duration, starts, completion, timing, credit recognition, reassessment and consequences of failure. Follow later academic gates only where they determine admission or progression. Inspect units only where an academic decision depends on them. Cover consequential exceptional relief encountered in applicable regulations. Exclude routine assessment mechanics, administration, fees, immigration and personal information. No UCR course matching, applicant assessment, institutional contact or production work.

Classify A when a bachelor’s course, major, thesis or other choice could change, B for access, selection, duration or progression, C for exceptional relief during preparation. Split independent effects. For inseparable effects take A before B before C and explain. Preserve recommendations, discretion, conflicts and unknowns. Give a qualifying case and a near miss for each material threshold or disputed interpretation. State precisely which conclusion to withhold.

## Frozen return

Produce UTF-8 CSVs with headers even if empty. Use stable IDs and pipe-separated lists for links. Use one row per distinct scope, claim, evidence version or unresolved question. Reuse shared claims only after checking each binding.

- routes.csv — route_id, programme_id, track, intake, applicant, stage, disposition, rationale, evidence_ids
- claims.csv — claim_id, route_ids, level, condition, alternatives, consequence, certainty, evidence_ids, separating_case
- evidence.csv — evidence_id, issuer, title, url, locator, cycle, accessed_on, as_of_status, supported_fact
- questions.csv — question_id, route_ids, level, uncertainty, withheld_decision, checked_sources, recheck_trigger
- coverage.md — catalogue reconciliation for each group, role and source coverage, remaining gaps, independent checks, estimated visits including revisits, unique URLs, elapsed and overlapping role-minutes. Separate genuine public uncertainty from unfinished work.

Check all keys, bindings, dates, locators, scope coverage and examples. Use structured facts and links only. No source copies or private data. Freeze the complete files before comparison. Do not inspect the repository to write them. Return the files to the publication coordinator with a SHA-256 manifest and stop. No comparison in this role.
