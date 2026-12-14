# Phase 2 · N002 matched review

14 December 2026 · Only the seven Tilburg groups MA-70–76 in [the plan](production/N002/plan.csv) are in scope. Estimated 102 full routes. Complete the actual inventory regardless of estimate. Do not start [deferred batches](production/Batches.md), classify UCR courses, assess applicants, contact institutions, use private material or deploy anything.

## Before each dispatch

Use a fresh complete checkout of [main](https://github.com/solmyr1980/ucr-pathways) at the verified SHA. Read [root rules](../../../AGENTS.md), [database rules](AGENTS.md), [roadmap](../../../future/postgraduate-planning.md), [protocol](Protocol.md), [dictionary](Dictionary.md), [operating procedure](Operations.md), [national guide](production/README.md), [comparison](production/N002/Comparison.md), [Nash instructions](Nash.md) and [handover](handover.json). No other input is needed.

From research/masters-admissions/database run `python -B manage.py --test` with Python 3.10+ and openpyxl. Confirm model, stage, digest and roster. Stop on mismatch. Use parallel roles with disjoint scratch files and one coordinator. Assign shared checks and programme owners, record inspection purposes and time, and use the same search depth for both reviews. Use public structured facts and source pointers only.

## Dispatch 1 · Astra 6.3 High

Begin at comparison_ready. Reconcile all seven rows and listings in both directions. Check responsible faculty, aliases, sites, titles, languages, partners, tracks, actual starts, closures and exceptions. Record other leads without pursuing them. For Dutch WO LAS graduates prioritise September 2027. Follow all plausible academic paths, including preparatory entry and onward gates. Check formal degree or major restrictions, subject-credit requirements, methods, selection, evidence and language. Distinguish any professional recognition rules from academic admission.

Check Dutch and English evidence, operative regulations, matrices, forms and references. Verify common evidence once per version and applicability locally. Reuse prior facts only after checking for changes. Preserve numerical meanings, rival interpretations, effective cycles, separate preparation and destination dates, duration and conditional completion. Summarise preparation and omit internal assessment, ordinary graduation and administration. Reconstruct a qualifying example, near miss, exception and unresolved case offline. Resolve feasible gaps. Seal collected, validate, publish, verify and stop.

## Dispatches 2 and 3 · High review and Ultra audit

Use independent teams. Follow [the fixed protocol](production/N002/Comparison.md) and [checkpoint commands](Operations.md). Both teams start with the unchanged collected submission. Reconstruct the four cases offline, independently enumerate official routes and check each application, timing claim, missing condition and exception. Apply identical academic boundaries. Record one underlying finding once, link every affected programme and have a second person or independent role check amendments. Document residual holds precisely. Mark missing feasible checks or unchecked changes incomplete.

Dispatch 2 seals high_locked and stops. Dispatch 3 first seals and publishes ultra_locked. Verify it remotely before inspecting High findings. Then reconcile and independently verify the union in final/ in the same dispatch. Preserve every snapshot. Seal comparison_stop, run full tests, publish, verify and stop.

Report checkpoint links, hashes, dispositions, confirmed findings and misses in both directions, common misses, actual changes to advice, open decisions, model settings and measurements prescribed in the comparison. State whether the decision criteria were met. Never promote a model or release a later batch automatically.
