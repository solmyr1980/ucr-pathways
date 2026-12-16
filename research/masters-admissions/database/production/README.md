# National admissions register and evidence

16 December 2026 · Of 831 groups covering 1,549 targets and 1,873 source rows, 45 have independent reviews with open questions, one is excluded and 785 remain unassigned. Production stopped after N004. The export includes the [residual repair](../Repair.md) and the [subsequent reconciliation](../audit/reconciliation-01/README.md). Coverage remains incomplete. No new dispatch.

## Reproduce the national view

In research/masters-admissions/database run the following command with a new output directory.

```sh
python -B manage.py --test --export /tmp/admissions-national
```

The immutable historical tables and the current batch supply the facts. The command materialises a single set of joined tables from those sources. The registry status updates with the checkpoint. Never edit or commit a generated copy. Use the commit SHA and handover digest together. The validation runs offline and rereads each exported CSV to verify the round trip.

| Export | How to use it |
| --- | --- |
| register.csv | Start with review_group_id. Follow target_ids into [the population](../operations/review_groups.csv). Use programme_id for the reviewed scope. Inspect inventory_evidence and next_action for an exclusion. |
| routes.csv | Join programme_id to one or more scope keys. Keep applicant, track, intake, outcome and depth together. Boundary rows explain exclusions or other categories. Legacy preparation labels require the original rule text. |
| applications.csv and rules.csv | Join scope to rule_id. Read academic_clause with qualification, value_role, operator, assessment, cycle, choice and pool. A shared fact applies only on enumerated scopes. Local condition, group, pool and option IDs are meaningful within the same scoped route. |
| holds.csv and issues.csv | Match both scope and rule_id. Follow issue_id for the disputed consequence, affected decisions, recheck trigger and possible readings. One question may affect several decisions. A hold limits that claim. Its absence never guarantees admission. |
| provenance.csv and evidence.csv | Join rule_id to all originals. Split evidence_ids on the vertical bar and join to evidence_id. Keep each locator and version. Original keys and source_hash recover the complete source row including original wording and qualifications. |
| logic.json | Select batch before resolving a local relation. Preserve logic scope and unknown outcomes. A wildcard stays inside its cohort. |
| consequences.csv | Join by batch, kind and local_id. See [the decision levels](Consequence_Audit.md). Historical comparison ratings remain unchanged. |
| trace.csv | Inspect Maastricht planning dispositions together with the two earlier maps. Signed history remains intact. |
| amendments.csv and superseded.csv | Read each RA2 clause with its explicit scopes, cycle, qualification, example and limit. Superseded rows supply earlier wording only. |
| reconciliation.csv, reconciliation_reports.csv and reconciliation_sources.csv | Join decisions to both roles by key. Follow the evidence IDs using the [dictionary](../Dictionary.md). |
| reconciliation_context.csv | Additional historical or downstream material. Exclude from operative admission tests. |
| audit_links.csv, audit_context.csv, audit_sources.csv and audit_limits.csv | Follow every RA1 reference and provisional limit using the [dictionary](../Dictionary.md). |
| screening.csv, shared_sources.csv and course_checks.csv | Inspect review leads and scoped course-access cautions before advice. |

National scope, rule, issue and evidence keys start with the batch and a dot. Split only on the first dot. Original rule IDs point to rules.csv in [46](../calibration/), [47-51](../pilot/), [52-56](../academic/), [57-61](../tilburg/) or [N001](N001/). For MA-46 use [the crosswalk](../calibration/crosswalk.csv) to retrieve each revision and [source link](../collection/source_links.csv). Its generated evidence keys identify dated citations, with the original snapshot in prior_ref. The factual content remains in rules, [captures](../collection/captures.csv) and [findings](../collection/findings.csv). MA-46 question numbers count original data rows from one. Historical evidence includes superseded and administrative material. Only the active academic clauses belong in the planning view.

## Migration audit

[Group totals](migration.csv) cover 15 independently reviewed groups with open issues and the confirmed closure of MA-56, including both tracks. Group totals for distinct rules and issues overlap. Across the four cohorts the view retains 1,516 active rules, 14,789 applications, 196 full scopes, 358 boundary scopes and 187 questions linked through 1,652 holds. All full scopes have at least one open question. The [academic replay](../Academic_Audit.md) and [planning replay](../Planning_Audit.md) preserve earlier consolidations and exclusions. No new institutional check took place during migration.

- [Numerical meanings](values.csv) cover all 360 populated value fields. Numbers embedded in descriptions, source tables and examples retain their original context. Never sum them automatically.
- [Decision effects](decisions.csv) preserve the offline assessment’s primary counts. Thirty questions can change course planning, 14 directly and 16 through preparation or alternative paths. Another 70 concern routes or timing, 57 grades, tests or proof, seven future regulations, three assessment or context and 20 other applicant groups. Secondary effects can overlap. These are analytical annotations of existing evidence.
- [Rival readings](readings.json) model nine selected disputed decisions. For MA-50 and MA-51 both scenarios assume the older majority branch survives. Its survival remains unresolved. For MA-59 the grade comparison applies only to standard HRS preparation. A qualifying later result with a deficient bachelor average and no granted exception separates the two readings. The tests preserve this disagreement. Other unresolved questions retain their text, evidence and consequences. The annotations do not interpret UCR courses or grant exemptions.

## Reuse and refresh

Within a batch record one shared fact and enumerate every applicable scope with its basis. Keep local exceptions distinct. Across batches inspect the prior evidence version, recheck authority, date, exact clause, selector, footnotes and applicability, and cite the earlier global ID in prior_ref. Never edit a signed historical cohort. Preserve the previous commit for changed facts.

For annual review start with the changed URL, cycle or issue trigger. Find all matching evidence versions, then follow provenance to rules and applications, holds and routes. Check inventory_evidence, route basis and the originating coverage tables as well. Review shared changes across every affected programme before regenerating receipts. Unchanged neighbouring decisions retain their own evidence. The national projection checks identifiers and source links. Human review still determines whether the official wording is exhaustive and whether a shared provision really applies.

The [timing migration](Timing.md) preserves the signed December records. N002 snapshots are separate. The national view uses N002/final and preserves both signed independent reviews. [Consequence annotations](Consequence_Audit.md) join to the original records without modifying the comparison. For N003 and N004 use the latest sealed collection or independent review folder. The export adds consequences.csv for the three classified batches. Each key combines batch, kind and local_id. Stop after N004.
