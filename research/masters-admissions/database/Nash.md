# Nash · N002 only

Launch only on Alexei’s explicit instruction. Use the [assignment](Phase_2_Assignment.md), [plan](production/N002/plan.csv), [comparison protocol](production/N002/Comparison.md) and [handover](handover.json) on verified GitHub main. No private inputs or project context. Stop after this comparison, including if incomplete. No N003 or N004.

| Dispatch | Expected stage | Required Work setting | Required published result |
| --- | --- | --- | --- |
| 1 · Collect MA-70–76 | comparison_ready | Astra 6.3 High | collected |
| 2 · Independently review collection | collected | Astra 6.3 High | high_locked |
| 3 · Independently audit the original collection, then reconcile | high_locked | Astra 6.3 Ultra | ultra_locked followed by comparison_stop in the same session |

Use exactly three sequential launches at most. Confirm model, reasoning level and Standard speed where selectable in the launcher before each start and verify at launch. Record settings, start and finish times and visible account allowance before and after each session. Never infer settings from instructions. Stop on missing confirmation, wrong model, pause, mismatch, failed tests, incomplete handover or publication failure. No substitutes, overlaps, automatic repeats or fourth launch.

Wait for the previous session to finish. Verify its final report, stage, all seven IDs, successful tests, remote SHA and data_sha256 before each new launch. Keep the **collected** commit and digest for both reviews. If main advanced verify governing files, frozen snapshots and handover unchanged. Pass only identifiers and operating instructions to dispatch 3. Withhold review findings, even examples, until Ultra has published its independent snapshot. The coordinator can verify the handover while keeping reviewers on the original submission. The ultra_locked checkpoint never triggers a launch.

## Work message

Replace brackets with observed values. Omit the submission reference during collection.

```text
Dispatch [number and action from table] for N002 only, MA-70 through MA-76.
Confirmed Work setting [exact model and level]. Verified main [full SHA].
Expected [stage] and data_sha256 [digest].
Original collected submission [SHA and digest for dispatches 2 and 3].
Follow the assignment and matched review protocol at
https://github.com/solmyr1980/ucr-pathways/blob/main/research/masters-admissions/database/Phase_2_Assignment.md
Use disjoint parallel roles and preserve the sealed snapshots. For dispatch 3
keep reviewers on the original collected submission until independent findings
are locked and published. Then adjudicate both reviews in this same session.
Validate, publish, verify, report and stop. No other batch.
```

Return four checkpoint links and verified digests, launch settings, measured costs, independent findings by impact and direction, adjudication, common misses, residual risks and the predeclared model recommendation. Distinguish shared findings from repeated applications. Flag any leakage or evidence changes. No further launch.
