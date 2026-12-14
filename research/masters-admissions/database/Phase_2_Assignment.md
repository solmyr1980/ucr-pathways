# Phase 2 · Tilburg admissions trial MA-57–61

14 December 2026 · Run only the two confirmed sessions in [Nash.md](Nash.md) on explicit launch. The three Maastricht trials are closed. No sixth target, national expansion, UCR equivalences, personal data, applicant assessment, deployment or institutional contact.

## Start from GitHub

Use a fresh complete checkout of [main](https://github.com/solmyr1980/ucr-pathways) at the verified SHA. Read [root rules](../../../AGENTS.md), [database rules](AGENTS.md), [roadmap](../../../future/postgraduate-planning.md), [protocol](Protocol.md), [dictionary](Dictionary.md), [operating procedure](Operations.md), [replay](Planning_Audit.md), [plan](tilburg/plan.csv) and [handover](handover.json). No project files or private inputs are needed.

Run from repository root with Python 3.10+ and openpyxl.

```sh
cd research/masters-admissions/database
python -B manage.py --test
```

Check stage, expected hash and targets against the dispatch. Pause on mismatch. Use only structured public facts, URLs and locators. Do not retain source files. Edit only the nine operational CSVs under tilburg/, tilburg/logic.json and handover.json. Preserve the plan, historical cohorts, mapping and tests.

## Sample

Use the five Tilburg register groups below. The [plan](tilburg/plan.csv) includes every source key. These are registered identities awaiting current catalogue checks. One group can contain several offerings, years or tracks.

| ID | Registered title | RIO |
| --- | --- | --- |
| MA-57 | Finance | 60046 |
| MA-58 | Law and Technology | 60069 |
| MA-59 | Individual Differences and Assessment (research) | 60954 |
| MA-60 | Business Analytics and Operations Research | 60057 |
| MA-61 | Filosofie | 60822 |

The register gives five distinct groups with six source rows. It labels Filosofie as Dutch and lists the others in English. Verify language by current route. Test for finance and quantitative prerequisites, law conversion options, research selection, and humanities prerequisites. These are sampling hypotheses. The register alone establishes no university admission rule or preparation. Preserve the observed absence of a bridge if explicit. Never substitute another target.

## Dispatch 1 · Astra 6.3 High

Start at tilburg_ready. Assign one owner per target in parallel and a coordinator for shared research, merging and publication. Use disjoint scratch files. Record start times and source inspections as work proceeds.

1. Reconcile all six register rows and five listings in both directions against current official detail pages. Preserve aliases, modes, sites, partners, tracks, changed titles, relevant intakes, closures and unexplained differences. Record wider leads without pursuing them.
2. Prioritise a Dutch WO UCR LAS graduate seeking September 2027 entry. Check every plausible academic route, preparatory path and progression decision. Apply the eight topics and boundary rules in the protocol. Preserve the university's own terminology. Apply the stopping rule in [Protocol](Protocol.md) on every path. Record complete admission criteria at both levels, a short programme outline and any exceptional progression conditions. Skip internal assessment, ordinary graduation and administration.
3. Independently inspect both languages where available, including linked forms, exceptions, tables and regulations. Check common evidence once per version and applicability locally. Reuse earlier facts only after verifying content, scope, effective cycle and destination. Compare all relevant cells, axes and notes before reusing a grid.
4. Reconstruct a qualifying example, near miss, exception and unresolved case offline. Resolve missing accessible evidence. Link remaining academic uncertainty to affected decisions. Measure shared and local effort, seal tilburg_review, validate, publish and verify. Stop without self-review.

## Dispatch 2 · Astra 6.3 Ultra

Start only after Dispatch 1 ends and its remote checkpoint and report agree. Use fresh independent reviewers. Before opening sources, reconstruct the four cases. Then enumerate routes independently from official sources, verify shared material once and compare every local application. Check the Dutch and English lists, progression from each preparation, course prerequisites versus recommendations, language waivers, score matrices, Board exceptions and future-year uncertainty. Apply the same stopping rule as collection. Reject routine assessment research and administrative material. Independently check any material ambiguous entry barrier, including those mentioned inside a curriculum.

Preserve the submission commit. Trace every correction to its prior claim and source. Have someone independent check additions and changed interpretations. Record correction counts and affected advice under [Operations](Operations.md). Mark unperformed checks or unchecked changes incomplete. A documented academic uncertainty can be reviewed_open. Hold the affected advice. Seal tilburg_stop with actual limitations, run the full tests, publish, verify and stop. An incomplete case never authorises expansion.

## Report

Provide commit, stage, digest, validation, model confirmation and dispositions. Compare with [the academic baseline](Planning_Audit.md). Report distinct academic rules, applications, academic questions, named exceptions, consequential omissions before review, evidence-only changes, scope removals and residual risks. Avoid counting a common error repeatedly in batch totals. Report shared, local and wall minutes, inspections, reuse, rework and any observed allowance changes with measurement limits. If measured, divide total cost including review by reviewed programmes and report groups, listings and scopes. Keep incomplete cases visible. Stop after the two sessions. The 831-group national register remains outside this assignment.
