# Conditions and evidence

14 December 2026 · Phase 2 collection standard

The working copy keeps the 28 production fields in order and appends seven. It has one plain worksheet, `admission_requirements`. Each new row records one operative condition, exception, consequence or unresolved point. Retained statements can include the surrounding clause. Some inherited rows still bundle several conditions. The version history preserves their original content. Filter `row_state` to `candidate` for the current research view. Only separately reviewed scopes count toward completion.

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
| accepted_evidence | Permitted proof, fields, format, language, authentication, deadlines, assessor and alternatives. State workload evidence, assessment conditions and how a course or project must be documented. Blank means not recorded. |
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
| stage | `entry`, `application`, `selection`, `enrolment`, `remedy` or `progression`. Record events separately, including bridge start, completion and first possible master start. |
| applies_if | Trigger or restriction inside the route. Record nationality, permit, legal residence, funding, enrolment status, partner, track, deadline exception or other predicate. A blank adds no new trigger. For imported records still inspect source_rule. |
| relation | Plain cross-reference to the parent condition, exclusions or reuse policy. A `logic.json#name` points to a tested exception that needs more structure. Preserve the underlying rule in every case. |

## Links and supporting records

A condition key is `programme_id/route_id/intake/condition_id`. Append `@revision` for an immutable version. Keep slashes and @ out of IDs. A changed intake creates a different key. Link the old and new records if the later finding resolves a previous uncertainty. Never substitute an observation number, source number or worksheet row for the stable key.

- [Versions](collection/versions.csv) records a previous version, successor, reason and date. Multiple edges represent a split. The evidence date stays unchanged on five scope-only revisions.
- [Source links](collection/source_links.csv) identifies each version’s primary and supporting citations and any retained files. The source ID hashes the exact URL. The snapshot ID hashes URL and check date for this once-per-day exercise. A later same-day observation requires a separate event identifier, timestamp and content digest. The rule digest checks all row fields. A file digest identifies retained bytes. Neither proves a live page is unchanged.
- The [261 pilot observations](test/observations.csv) link to November condition keys. Treat them as leads with their recorded dates and limits. [Captures](collection/captures.csv) and [findings](collection/findings.csv) record new dated facts. [Operations](Operations.md) specifies how to join and validate these tables.
- The [test expressions](collection/logic.json) represent only the named fragments. Atoms refer to condition IDs or explicit predicates from the anchor. `all` requires all, `any` at least one, `one` exactly one, `not` negates a predicate and `at_least` counts distinct alternatives. Count topics only when the source provides the universe and the grouping. The evaluator propagates unknown facts. It must not choose an easier interpretation or infer that two individually valid routes can be combined.

The catalogue files define investigation ownership and relationships. The evidence observations define university rules. Future classifications, UCR mappings, applicant decisions and schedule calculations belong outside both.
