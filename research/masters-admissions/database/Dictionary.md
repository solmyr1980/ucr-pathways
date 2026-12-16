# Conditions and evidence

14 December 2026 · Phase 2 collection standard

The [working tables](Operations.md) separate a condition from its route assignments. The first ten fields below come from routes.csv. The remaining fields come from rules.csv, except revision and row_state. During each bounded batch use immutable Git checkpoints for history. Each checkpoint presents one current candidate per composite key. Once published, give a changed fact a fresh rule_id, cite its predecessor in evidence.prior_ref and update only affected links. Keep the prior commit. The validation join uses revision 1 within each current snapshot. Never identify a version without the commit SHA. The original workbook keeps its own revision and history fields.

## The existing fields

| Fields | Meaning and control |
| --- | --- |
| programme_id | Permanent programme or separately assessed specialisation ID. Reuse an MA number only for the same scope. Never key by name, board or RIO code. Map to the register via Pilot links or a dated catalogue relationship. |
| university, programme_name, rio_code, specialisation | Official names and text code, including leading zeroes. A variant uses its recognised parent code. Keep missing codes blank with an open identity check. Preserve registered name, marketing name, joint award, teaching partner and location in the crosswalk. A blank track does not imply shared rules. |
| intake | Intake attached to this route record, in YYYY-MM or `unstated`. For imported rows it retains the November convention. Never derive an academic effective date from this field. Do not copy February 2027 dates into February 2028. |
| route_id, route_name | Stable path within programme, and readable label. Preserve one whole path before considering any alternative. A remediation offer, entry to a bridge and progression from one can have separate conditions. |
| applicant_scope, route_outcome | Applicable degree, institution, major, status and other restrictions. Repeat consistently. Use `direct_eligibility`, `individual_assessment` or `bridge`. Direct eligibility can still involve selection. |
| condition_id, condition_type, subject | Stable name within programme, route and intake. Types are `required`, `selection`, `recommended`, `conditional_outcome` or `information`. Use the source’s own subject terminology. A missing threshold is not zero. |
| operator, value, unit | Use numeric values with their units and `min`, `max`, `equal`, `approx`, `gt` or `lt`. Use `stated` for a published quantity without an explicit comparison. Use `lookup` for a retained matrix or named list with no scalar threshold. Leave all three blank for qualitative rules. Record range endpoints on linked rows, with exact bound wording. Never infer inequality, rounding, credit conversion or an absolute floor from an indicative figure. |
| condition, source_rule | Short reading aid and the full operative meaning. Keep exact numbers, units, examples, definition, logical connectors, scope, exceptions and outcomes in a faithful factual paraphrase. Preserve official names as written. Include the capture ID and table position for referenced facts. A pointer alone cannot reconstruct a rule. |
| accepted_evidence | Academic content and alternatives accepted to demonstrate attainment, including assessed work, workload and proof of prior study. Omit delivery and certification mechanics. |
| choice_group_id, option_id | Both blank or both present. Group within the route and intake. Each required row in the same option applies together. One complete option suffices unless the source specifies a different rule. Conditional outcomes in the same option are consequences, never extra minimums. |
| credit_pool_id | Shared pool within one path. A cap, subset and total must point to the same pool. State whether other pools can overlap and what credits are excluded. Different labels alone impose no reuse policy. |
| assessment | `explicit` for a published statement, `individual_review` for an institutional decision, `not_published` for scoped silence, `unverified` for incomplete, inaccessible or conflicting support. A specific threshold and uncertainty about recognising an applicant’s work can coexist. |
| source_url, source_section | Primary official URL and exact paragraph, named tab, page, table, selector path or regulatory article. A programme home page alone is insufficient. |
| supporting_source_url, supporting_source_section | Paired fields for a second source. Preserve more sources and their separate positions as dated observations linked to this condition. |
| verified_on | ISO date of the source check supporting that version. A copy, structural edit, attempted retrieval or new programme timetable never renews an old observation. |

## Seven additions

| Field | Entry rule |
| --- | --- |
| revision | Positive integer, starting at 1 per key. A change to the same condition increments its revision. New split conditions start at 1. |
| row_state | `candidate` for the working version, `history` for a replaced one. At most one candidate per key. An older regulation can still be a candidate information row if its historical scope is explicit. |
| evidence_state | `stated` includes explicit discretion. `explicit absence` needs a positive statement that a requirement or option is absent. `silent` follows a check of a defined source. `inaccessible` means a needed detail could not be read. Use `conflict` for competing claims and `open` for other unresolved points. No row means unchecked. |
| cycle_basis | What dates the actual clause. The examples distinguish `unstated`, `event only`, `2027-28 page`, `2026-27 only`, `2025-26 filename`, `2026-27 filename`, `mixed cycles`, `future regulation` and `transition`. A filename is a clue. Record the effective date separately in evidence when available. Preserve source-specific qualifications even on a dated page. |
| stage | Use entry, application (academic evidence only), selection, remedy or progression. Historical enrolment rows remain in the archive. |
| applies_if | Exact academic trigger, track, academic exception or language waiver predicate. Keep nationality only where it determines an academic requirement. |
| relation | Plain cross-reference to the parent condition, exclusions or reuse policy. A `logic.json#name` points to a tested exception that needs more structure. Preserve the underlying rule in every case. |

## Links and supporting records

For current data use [the pilot tables](Operations.md). Each rule has one row in applications.csv, identifying its scopes and evidence. Use the tuple of commit, programme, route, intake and condition to reproduce a specific claim. A source change prompts a new check of linked scopes. The scope of a rule never expands automatically. Keep distinct triggers or exceptions on separate rows even if the basic test is the same.

For nested expressions use [production/N003/collection/logic.json](production/N003/collection/logic.json) following the [historical examples](collection/logic.json). Bind a relation as `logic.json#name`. Include the programme, route and intake in scope. Use all, any, one, not or at_least and preserve unknown inputs. Recheck every alternative and threshold. Do not mix branches across routes.

The [first trial](collection/requirements.xlsx), [original citations](collection/source_links.csv), [versions](collection/versions.csv), [captures](collection/captures.csv), [findings](collection/findings.csv) and [earlier observations](test/observations.csv) retain their dated keys. For MA-46 only, [the crosswalk](calibration/crosswalk.csv) links each original condition revision to its disposition and [questions](calibration/questions.csv) link to affected scopes and condition IDs.


## Operational fields

The 35-column expanded claim remains compatible with the earlier vocabulary. Three additional fields in the working tables determine depth and are covered by review fingerprints.

- In routes.csv set `preparation` to `none`, `local` or `external`. Use the latter two even when a completed credential confers direct eligibility. Separate different providers when their decisions differ. A bridge cannot have none.
- In rules.csv classify `planning_role` as `identity`, `entry`, `selection`, `evidence`, `outline` or `progression`. Use entry for admission to either level. Use outline only for informational summaries, without choice, pool or expression links. Use progression at stage remedy or progression for destination recognition, conditions and exceptions. Store actual entry minima and selection criteria outside the outline.
- State the affected academic decision in `decision_effect`. For example, “Determines whether an LAS graduate may enter this preparation” or “A first-sitting pass is required for nomination to the partner”. For a summary identify the preparation it describes. Do not copy boilerplate.

## Decision fields for national batches

In rules.csv set `value_role` for every nonempty value and leave it blank otherwise. Preserve the actual operator, units, scope, cycle, rounding and exception. Split independently operative numbers. Use the role that describes the published function.

- `entry_minimum` and `grade_minimum` identify lower bounds only. `degree_size` identifies an exact credential size. `test_score` retains the test, scale and component. `exemption` describes a waiver or relief condition.
- `indicative`, `recommendation`, `best_fit_disputed`, `reference` and `comparator` distinguish a profile, advice, disputed stronger language, a reference unit and a comparison curriculum. None alone establishes an admission floor. A disputed fit needs rival readings.
- `programme_load`, `package_bound`, `deficiency_cap`, `curriculum_constraint`, `progression`, `permission`, `capacity`, `conversion`, `time_or_attempt` and `evidence_format` retain the other academic uses. A maximum remedy size never promises an offer.

In issues.csv record one or more pipe-separated `decision_effects`. Use `curriculum` for direct subject, level or credit choices and `preparation` for choices on a preparatory or alternative route. Add `route`, `progression`, `timing`, `grade`, `test`, `proof`, `selection`, `cycle` or `context` as applicable. Specify the precise conclusion to withhold in consequence. Split distinct scopes or decisions when their effects differ.

Use `readings` for competing interpretations of a decision. Leave it empty for a simple missing fact. Encode a JSON object as a quoted CSV field. In [examples](production/readings.json) the outer keys identify historical issues. Store only the inner object. Use local rule IDs in facts, a local scope or an empty string for every listed scope, and two or more named options. Each option is a fact name or a nested object with one key (`all`, `any` or exactly `one`) and at least two operands. Each fact must cite a rule on the affected scope. State what constitutes each predicate in the clause or consequence. A reading models one possible interpretation. Never join competing readings with applicant choice OR. Use logic.json for the source’s own nested requirements. Review fingerprints include the new fields.

## Date and progression fields from N002

Each route has two distinct planning events. Keep intake as the original scope key in YYYY-MM or unstated. Label its meaning in original_event as `master`, `preparation` or `unknown`. Match the labelled field exactly. Use the event at which the route is assessed. A different sequence needs a separate scope and route ID.

- preparation_start gives a year and month, `unknown` when needed but not pinned, or `na` for direct routes without preparation. In duration give the published duration or range with units, distinguish a maximum from the usual duration, use `unknown` for an undated length and `na` only with no preparation.
- master_entry is the intended destination year and month or `unknown`. The two dated events must be in chronological order. A target month alone cannot establish that the package fits. If remediation runs during an MSc, record the concurrent condition separately from prior preparation.
- timing_rules lists applicable rule IDs for dates, duration, conditions and gaps. State the planning implications in qualification. Include the intended intake, mode, timetable, academic completion and recognition conditions. Retain the detailed progression rules. Where a date is conditional, explain the scenario. Never infer a unique start by subtracting a nominal duration.
- For each full route with unknown timing record the specific issue and affected decision (timing, cycle or progression). Do not turn a future planning window into a verified admission offer. For the historical projection retain the original date even where its event cannot be established. See [the reconciliation](production/Timing.md).

## N003 and N004 fields

Use the active batch folder. Links to N003 collection show the templates. The expanded 35-field view excludes operational metadata. The signed source rows retain it.

- rules.csv and issues.csv require one uppercase `level` from [A, B and C](Protocol.md). Keep planning_role, decision_effect, decision_effects, value_role, readings and scoped holds. An issue may affect a different decision from the underlying rule. Justify the level through decision_effect or consequence. Keep C conditions separate from ordinary progression.
- [checks.csv](production/N003/collection/checks.csv) has one entry for each programme in each session, including exclusions. Name distinct faculty_checker, pathway_checker and challenger roles, different from the programme owner. Record an actual shared-source test in faculty_check, a preparation-to-destination test in pathway_check and a contrary case and resolution in challenge. Include rule keys where applicable. Cite applicable local evidence_ids. Use verified in disposition only when every check has been made and amendments have been checked. Document why a test is inapplicable on a closed or restricted path.
- [findings.csv](production/N003/collection/findings.csv) stays header-only during collection. In review give every distinct correction a finding_id, all affected programmes, kind, before, correction, evidence_ids, decision, level and verifier. Use omission or interpretation for academic changes with A, B or C. Use evidence or scope with a blank level for support-only changes or scope removals. Split distinct consequential changes. Identify old and new keys, affected routes and a separating case in the text. Cite at least one linked item per affected programme. Each verifier must be independent of collection and the affected reviewers. Reconcile all per-programme counts with reviews.csv, including zeros. Any programme with a changed route, rule, application or issue needs a finding, including a reclassification. A C issue cannot carry the curriculum decision tag. Do not count open questions as corrections merely because they remain unresolved.
- The national consequences.csv export joins by batch, kind (rule, issue or change) and local_id. For N002 changes use comparison.csv. For later changes use findings.csv. A blank level on an evidence or scope correction is intentional. Earlier cohorts remain unclassified.

## Residual repair and subsequent coverage

The [repair](Repair.md) is a derived national view. RA1 prefixes identify additions. Join audit_links by rule_id. Original N003 scopes and five new AI boundaries join applications. The other RA1 scope references join audit_context by scope and audit_sources by each evidence_ids component. They preserve overlapping blind descriptions. Do not count them as extra pathways. The five boundaries establish advertised choices only. Retain individual assessment and the scope-specific limits. Each evidence URL belongs to the combined locator for that decision. Read the complete cited set. audit_limits preserves the provisional ledger rows and their hold text.

screening joins by programme_id and test. Its rule_ids and evidence_ids refer to the original view. A candidate is a text match. no_text_match means the search returned nothing. Neither signal establishes applicability. shared_sources records an exact URL match for another programme and the original rules using it. course_checks joins by scope and rule_id and blocks an unsupported inference from Seminar to other CIS courses.

## Post-N004 reconciliation

Use the [RA2 report](audit/reconciliation-01/README.md) for the current state. The following export tables augment the RA1 view. All vertical bars in identifier lists separate individual keys.

- In reconciliation.csv, key identifies the roster item. Item preserves its original name. Investigator and reviewer give the initial classifications. Classification, level, reason and action give the adjudication. Reference identifies a nonduplicate decision. Rules lists related RA2 rule IDs. Multiple observations can support a single decision.
- In reconciliation_reports.csv, join key to both role records and read the original level, baseline, conclusion and action. Role suffix C identifies the investigator and R the independent reviewer. Follow new evidence IDs into reconciliation_sources.csv by id. Other citations point into [the targeted evidence](audit/targeted-01/records/) or to the VT finding in the [residual comparison](audit/residual-01/comparison/discrepancies.csv).
- In amendments.csv, prefix id with RA2. to join the operative rule. Finding groups related clauses. Keys lists affected checks. Scopes lists exact applications. Read provider, direction, applies_if and cycle before using clause. Limit and trigger restrict specific inferences. Example illustrates the distinction. Prefix each refs item with RA2. to join evidence.csv.
- In superseded.csv, rule_id identifies an earlier wording and replaced_by lists the amendment IDs. Only the current entry in rules.csv is operative. The original and additional provenance rows may share rule_id. Keep all of them.
- In reconciliation_context.csv, the same fields preserve comparisons beyond a restricted gate, internal study details and dated alternatives for reference only. No entry in this table grants access or creates an extra test. Its raw citations follow the same convention as the role reports.
- The earlier screening and course_checks tables retain their original scope. Use the RA2 term-specific course amendments and holds when assessing actual preparation. The registration, source versions and verified cohort control.

## Coverage working tables

For a separately authorised check keep these two additional CSV files in each role’s repair directory, outside the signed production snapshots.

- providers.csv uses `scope,provider,direction,cohort,inventory_evidence`. Use a stable institution or course identifier. Distinguish options even at the same host. Direction is local, incoming, outgoing, feeder, joint or visiting. Give one dated inventory evidence ID. Retain separate scopes for different applicant categories and starts.
- decisions.csv uses `scope,provider,direction,cohort,test,outcome,evidence_ids,rule_id,issue_id,reason,investigator`. Use the same first four fields as the inventory. List evidence IDs with vertical bars. Give a specific reason and nonpersonal role ID. For verified supply the linked rule. For held also supply its issue with consequence and trigger. For inapplicable supply evidence and the reason with both rule and issue empty. Missing evidence cannot justify inapplicability.
