# Working with the national database

Run commands in `research/masters-admissions/database/` on current main. Require Python 3.10+ and openpyxl. Run `python -B manage.py --test` before work and after sealing. It checks the original pilots, unchanged MA-46 evidence, deterministic replay, historical and comparison controls and live checkpoint. It does not open official sources. The original `collection/` and `operations/` tables are frozen. Use only the following tables and handover.json for new work. Follow [the assignment](Phase_2_Assignment.md) and [Nash’s authorisation rules](Nash.md).

For all three sessions read the [national data guide](production/README.md). Run `python -B manage.py --test --export /tmp/N002-check` with a fresh destination before publishing and inspect the joined scopes, application counts and holds. Keep exports outside Git.

## Flat records and identifiers

Links below show collection headers. In later stages use the same files in the newly initialised working directory. Both review arms also use findings.csv. Use comparison.csv in final/. Read [Comparison.md](production/N002/Comparison.md) before beginning. The collection, High and Ultra snapshots must remain intact. Each arm uses local IDs. The national export uses the submitted version until adjudication finishes.

[plan.csv](production/N002/plan.csv) is immutable. Its seven IDs are reserved. Reconcile every pipe-separated row_id and listing_id within each programme. Refer to all registry observations in inventory_check. The coordinator assigns unique route, rule, evidence and issue IDs before parallel work. Use short stable IDs with letters, digits, dot, hyphen or underscore. For lists use a vertical bar without spaces or repeated IDs. Keep the existing UTF-8 headers and column order. Quote commas, preserve literal codes, use ISO dates and plain decimal numbers. Each evidence ID represents a dated observation. A rule is a factual condition. An application links it to one or more scopes. Never use a broad common rule to override a narrower local provision.

| Working file | Required content |
| --- | --- |
| [work.csv](production/N002/collection/work.csv) | One row per assigned programme. Use a unique collector role, date, current status, inventory evidence IDs, detail match or exclusion rationale and next action. Describe official aliases, partners, delivery sites, mode, specialisations and any missing branches. Document the first missing step and owner when incomplete. |
| [routes.csv](production/N002/collection/routes.csv) | One row per applicable programme, track, intake, route and applicant branch. Set a unique scope, exact registered programme name and code, Tilburg University, official track and distinct route_id per variant. Use the published title in route_name or inventory notes if it differs. Use `full` or `boundary`. Give the evidence ID in basis and explain each boundary restriction. |
| [rules.csv](production/N002/collection/rules.csv) | One condition per rule_id. Follow [the dictionary](Dictionary.md). Keep the source’s own definitions, logic, proof, units, applicant predicates, effective period, URL and locator. Use a unique condition_id within a route. Do not copy repeated rules with new identifiers. A different scope trigger, outcome, cycle or materially different text merits a separate rule. |
| [applications.csv](production/N002/collection/applications.csv) | One row per rule_id. Set scopes and evidence_ids. In scope_basis explain why the rule applies, including the programme-local checks for every shared use. Record primary and any supporting evidence. The primary evidence URL and check date must match the rule. For different local overrides, split the rule and remove the overridden scope from the shared row. |
| [evidence.csv](production/N002/collection/evidence.csv) | One dated finding per evidence_id. Use public HTTPS URL, precise locator, checked_on, cycle or unstated, selector state and a self-contained factual reading. Record authority, effective dates, language, redirects and exact inputs where material. Keep both positions in disputes. For large tables use ordered rows with labelled axes, membership, scores and footnotes. Link all needed IDs. For verified unchanged tables use prior_ref for the exact existing repository path and key range, plus confirm version, digest or complete comparison and local applicability in fact. A bare URL or hash is insufficient. |
| [logic.json](production/N002/collection/logic.json) | Named nested expressions for complex branches. Preserve the underlying factual clause, all alternatives and applicable route. Use the existing expression format in the dictionary. |
| [coverage.csv](production/N002/collection/coverage.csv) | One occurrence of each required topic per scope. Full routes need the eight [protocol topics](Protocol.md). Boundary routes need identity and entry. Group scopes only if all fields apply identically. Use captured, silent, explicit absence, not applicable or unresolved. Give a reason and evidence_ids in every row. Use rule_ids for all substantive claims. Cover every bound rule. Never default an unchecked topic to silent. |
| [issues.csv](production/N002/collection/issues.csv) | One issue per underlying question. List affected scopes and rule_ids. If the bindings differ, split the issue. Record the missing fact, consequence to withhold, trigger, owner and next action. Each affected open, conflicting or inaccessible rule must be covered. Treat an unpublished new cycle as a dated recheck with a specific consequence. |
| [reviews.csv](production/N002/collection/reviews.csv) | One independent receipt per programme in each review snapshot and final/. Record inventory comparison, offline reconstruction, near miss, exception, unknowns, official source checks, corrections and verifier, decision and fingerprint. Use uncertainty for the exception and unresolved example. Include precise rule and evidence IDs. For exclusions or unfinished items explain each inapplicable test. A collector cannot sign any receipt in this batch. |
| [metrics.csv](production/N002/collection/metrics.csv) | Record nine rows per measured phase, described below. |

The old workbook uses 35 expanded columns. The current join combines ten route fields and 23 rule fields. Revision and row state are supplied by the versioned snapshot. Compare [the MA-46 example](calibration/README.md). Never edit derived exports. A Git commit preserves the previous version and its receipts. Record later corrections under new evidence and rule IDs with predecessor references. When a shared source changes, review every affected application and regenerate receipts only after rechecking the affected facts.

## When research is complete

- **working** indicates an assignment in progress. **submitted** records a finished search awaiting independent verification. An explicitly excluded target can be submitted as **excluded** with dated official evidence, an explanation and no active scope. It still needs independent verification.
- **reviewed** requires a complete inventory, all applicable topics, source checks, independent receipt and no outstanding material question. **reviewed_open** requires the same evidence of work, plus an issue for each unavailable or conflicting material fact. Withhold the affected advice. An unanswered academic question cannot be dismissed because it is inconvenient.
- **incomplete** means work still feasible was omitted, a decisive reference was not sought, scope was not reconciled, or corrections remain unchecked. Record what was actually checked, the inventory source, the owner and first missing step. If no evidence could be captured at all, pause the run. Never count incomplete work as reviewed. Unpublished academic criteria can remain reviewed_open after exhaustive public checks. Excluded administration never creates a hold.
- **excluded** requires specific support that the target closed or is outside scope. An unfavourable rule, a missing listing or a rejected applicant is not an exclusion.

The form of review is checked mechanically. Independent authorship, accuracy, exhaustive coverage and whether a rule matters still require judgement. No status authorises individual advice or a new phase.

## Admission and progression controls

Use the [dictionary](Dictionary.md) for preparation, planning_role and decision_effect. At submission and review every full scope must have an entry rule. On every local or external preparation path record at least one entry rule whose decision_effect includes the word `preparation`, an informational outline and a progression rule. Include these even for completed-credential routes when accessible to a UCR graduate. An absent publication needs a scoped statement, source and issue if material. An unfinished check means incomplete. A captured progression topic must cite a progression rule.

Review the original admission conditions independently before inspecting the collected version. Check any omitted admissions criterion, unsupported positive route, false exclusion, missing preparation or unsupported progression as an academic correction. Log irrelevant internal details as scope removals. Never count unexplored ordinary grading rules as omissions.

## Academic controls

Only the eight academic topics in [Protocol](Protocol.md) are active. A lexical guard rejects common administrative terms in working facts, routes, issues and logic. Source URLs and locators may contain such words. If a necessary academic fact appears on a mixed page, state the precise academic predicate and cite the original section. Review every field for semantic scope. Do not circumvent the guard or drop a substantive qualification. Pause on an irreducible conflict.

Start each corrections cell with `academic=N evidence=N scope=N` using nonnegative integers. Count each changed claim once per programme by highest impact. Academic changes affect possible advice, evidence changes only support or precision, and scope changes remove irrelevant material. Identify rule IDs, prior and corrected reading, affected routes, consequence and second checker. Separately report deduplicated batch totals and unresolved holds. Preserve the submitted checkpoint for comparison.

## Timing and cost

Use session `collect` or `review`. Use one unit for each MA ID, one `shared` for common research and one `wall` for actual elapsed session time. Measure wall time from dispatch start to final validation before publication. Include later publication time separately in the dispatch report if known. Record start and end times in notes, identify overlapping work and mark estimates. Each programme unit measures its own work after separating common effort. Use zero only for genuinely absent work.

In each metrics notes field split inspections by primary purpose using entry, preparation access, outline, progression and other. Include mixed-page visits once and explain any course-page investigation. At wall level give estimated minutes spent following course references and explain overlapping work. Count a source visit when a page, file or distinct selector result is inspected, including revisits. Track distinct URLs separately in the report. Count reused_sources as distinct shared source versions applied after checking applicability. Do not count individual rows of a matrix as visits. Record distinct active agent roles in agents. Report elapsed_minutes as a nonnegative decimal. Never sum parallel durations as wall time. Compare total wall time divided by the number of reviewed targets, time spent on shared checks and programme-specific work. Report excluded and incomplete cases separately. Work allowance and elapsed time measure different things.

## Checkpoint procedure

Start on verified main and run `python -B manage.py --test`. Check the expected stage, digest and all seven IDs. Never reseal a mismatched checkpoint. Work only in the directory for your stage.

| Starting stage | Working directory under production/N002 | Initialisation | Seal with actual reason |
| --- | --- | --- | --- |
| comparison_ready | collection | Already empty | collected |
| collected | high | `python -B manage.py --begin high` | high_locked |
| high_locked | ultra | `python -B manage.py --begin ultra` | ultra_locked |
| ultra_locked | final | `python -B manage.py --begin final` | comparison_stop |

1. After a begin command, the new directory is a working copy. Use `python -B manage.py --preview` while editing. For review, finalise work rows and supporting evidence before copying preview hashes to reviews.csv. Check the original submission against the observed SHA and route assignments. Any changed evidence needs a fresh check and receipt. Preserve original collector names and collection metrics.
2. Run `python -B manage.py --seal collected --reason "Actual outcome and limitations"`, substituting the appropriate stage. On interruption use `--seal pause` with a concrete reason and first recovery step. Preserve the active working directory. A pause never starts a session. Resume the same step only within the still-authorised launch or after explicit recovery approval. Never run begin twice.
3. Validate the sealed checkpoint with `python -B manage.py --test --export /tmp/N002-unique` using a fresh destination. Inspect the active files separately while the national export still presents the original submission. Keep exports outside Git. Verify changes and public content. Stage only the active directory and handover.json.
4. Follow [root instructions](../../../AGENTS.md). Use [the publication helper](../../../scripts/github-publication.cjs), fresh main SHA and tree, verified full bytes, one atomic fast-forward per checkpoint and a remote SHA check. If main advanced, examine changes, reapply only the intended delta and repeat validation. Verify remote state before retrying a lost response. Return the commit, stage, digest, counts, timing and limitations. A local seal is not a published checkpoint.

Apply two-way catalogue reconciliation within the seven groups. Log wider leads without pursuing them. Preserve the historical catalogue.
