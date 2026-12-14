# Phase 2 · Collect Dutch master’s admission requirements

Approved method · 14 December 2026 · University College Roosevelt

Build a reusable record of what Dutch research universities require. Another reviewer must be able to reconstruct the full rule, its scope and its exceptions from the structured record. Later UCR classification decisions should require a return to the source only when the evidence has changed or is incomplete.

**Authority.** A repository file never starts a task. Require an explicit instruction for the pilot, its authorised continuation or the full collection. Use **Astra 6.3 Ultra** for every Work session, including retries. The dispatcher must confirm the selection. If selection is unavailable, uncertain or different, stop and report it. No substitution. [Nash](Nash.md) coordinates sessions. A read-only readiness check ends after the local tests and identification of the next group.

## Start each session

1. Obtain a clean checkout of [solmyr1980/ucr-pathways](https://github.com/solmyr1980/ucr-pathways) at current main. Compare HEAD with the authenticated GitHub branch reference and the prior handover commit. If main advanced, check intervening changes for overlaps and reread the current checkpoint. Never assume that the previous task finished from its message alone.
2. Read [root rules](../../../AGENTS.md), [database rules](AGENTS.md), [roadmap](../../../future/postgraduate-planning.md), [privacy policy](../../../docs/UCR_Pathways_Master_Specification.md#9-public-curation-and-privacy), [protocol](Protocol.md), [dictionary](Dictionary.md), [catalogue procedure](operations/catalogue.md) and [operating procedure](Operations.md). These files, the repository inputs and public official sources suffice. No project files, private planner, student or graduate data are needed.
3. From the repository root run the following with Python 3.10+ and openpyxl. The checks are offline and leave working data unchanged.

```sh
cd research/masters-admissions/database
python -B manage.py --test
```

4. Match the result to [handover.json](handover.json), including the data digest, stage and next group. Match the dispatch to the previous verified commit and authorised stage. Resolve discrepancies before research. Never reseal an unexpected discrepancy simply to make the check pass. Use [the register](population/Admissions-Register.xlsx), [group index](operations/review_groups.csv) and [work log](collection/work.csv) to identify exactly what remains. An absent work row means unassigned.

## Two-session operational trial

This trial tests collection, publication, restart, independent review and a controlled stop. It does not authorise the remainder.

| Dispatch | Work | Stop |
| --- | --- | --- |
| Pilot 1 from ready | Review only Maastricht University, Learning and Development in Organisations, group and target `P-1001O6249-113A920`, RIO 60001, listing `L-479d4da69f000a`, source row `R20260821-2644`. Check its tracks, relevant routes and intake branches. Use a programme-level detail scan. Save linked discoveries beyond the target as factual leads for later reconciliation. | Submit the work for independent review. Publish `pilot_review` and stop. If partly finished, identify the exact gap. Never mark the institution’s catalogue complete on this basis. |
| Pilot 2 from pilot_review | Reopen the verified commit in a fresh session. Reconstruct the submitted rules from saved evidence first. Independently search official sources for omissions and exceptions. If the second session adds evidence, use another independent reviewer for that change. Preserve the earlier work. | Record the review and corrections. Accept, explicitly exclude or block the single target. Publish `pilot_stop` with the outcome, remaining limits and whether the handover worked. Stop for Alexei even if successful. |

The pilot order follows the first group in the frozen index. It has one registered listing and no date warning. This tests the process. It cannot predict throughput for large programme families. If the first transmission fails, stop for recovery. Never spend the second dispatch on a different group.

## Full collection after separate authorisation

Cover the frozen WO-MA population of 21 August 2026. All 1,873 listings at source-row level remain traceable through 1,686 local label groups, 1,549 provisional targets and 831 starting groups. These counts describe the baseline only. Check both directions against institutional catalogues. Resolve variants without parents, providers, modes, locations, languages, dates, joint degrees and all 37 proposed relationships. Log omitted specialisations, replacements, new programmes and shared routes. Keep new targets separate. Document provision outside the funded WO-MA population without silently expanding it. See [the population guide](population/README.md).

Prioritise a UCR Liberal Arts and Sciences graduate with a Dutch research-university degree seeking direct September 2027 entry. Treat nationality, residence, visa and other triggers separately. Include alternatives, selection, individual assessment, named university college provisions, remedies, entry into each bridge and progression from it. Record other relevant intakes and whether evidence is undated, future, prior-cycle, unavailable or conflicting. Preserve source terminology, definitions, examples, credit logic, exceptions, forms and timing as specified in the protocol.

Keep all earlier identifiers and evidence. The 40 research cases and 11 production cases share six IDs, leaving 45 anchors. Check [the original pilot](../README.md), [November workbook](master_admission_requirements.xlsx), [December observations](test/observations.csv) and [reconstruction examples](verification/candidate_cases.csv) when relevant. Treat them as leads. No baseline target was accepted during preparation. The [working workbook](collection/requirements.xlsx) starts with 443 rows, including 27 historical versions. Change only the working copy and its companion records. Resolve current scope before reusing a pilot ID.

Resume submitted or interrupted groups first. Follow the proposed next group unless a documented dependency requires a different order. Group work by institution and faculty, preserving separate variant checks. Use parallel collectors on disjoint groups and independent review agents. One coordinator assigns owners and stable IDs, merges changes, checks shared sources and publishes. Agents never write concurrently to main or the same workbook. Process as many reviewed batches as practical. Save after each batch, before a costly interruption and before stopping. Keep outstanding details with named roles, concrete next actions and triggers. Continue other work when a local gap can be isolated.

For every scope a second reviewer must reconstruct a positive case, near miss, exception and unresolved case offline, then independently compare the complete scope with official sources. Record the evidence, answers, disagreements and resolution. A source may be silent or leave a decision discretionary. A missing decisive source requires an explicit block. Never infer absence from an empty field. Review new and corrected evidence before acceptance. A test pass alone confers no sign-off.

## Boundaries and completion

Restrict writes to `collection/`, `operations/catalogue.csv`, `operations/additions.csv` and `handover.json` in this directory. Use the root publication procedure. Keep dated structured public facts, URLs and locators only. Do not retain source documents or page copies. Keep all personal inputs and confidential material out of GitHub. Never contact an institution, log into a portal, submit applications, deploy an app, alter the historical evidence or start interpretation. Defer taxonomy, course matches, credit attribution, UCR equivalences and feasibility. Preserve historical psychology wording for later interpretation.

Complete only after every source record, catalogue position, addition and relationship has a reviewed disposition, every in-scope route has all 13 topics checked and every applicable requirement, exception, citation and review is traceable. Reconcile all 45 pilot anchors and every candidate row. Independently audit the final catalogue counts, shared rules, additions, exclusions and outstanding uncertainties. Require both `python -B operations/catalogue.py --require-complete` and the full validated completion checkpoint. With remaining decisive blocks, report the exact remainder and pause when unrelated work is exhausted.

Return the verified commit link, stage, data digest, work completed in this session, cumulative counts, blockers and next action. For the trial also report elapsed time, source visits, route count and corrections. Only escalate a decision that materially affects scope, evidence quality, privacy or the ability to proceed. No academic classification decisions belong here.
