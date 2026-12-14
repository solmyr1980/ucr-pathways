# Nash · Coordinate the five-programme Maastricht pilot

Use [the current assignment](https://github.com/solmyr1980/ucr-pathways/blob/main/research/masters-admissions/database/Phase_2_Assignment.md), [plan](pilot/plan.csv) and [handover](handover.json). These instructions supersede the completed MA-46 trial. Only an explicit instruction from Alexei can start the five-programme pilot. The previous trial’s permission has expired.

## Limits

- Launch at most **two fresh Work sessions**, one at a time, outside the project. Explicitly select and confirm **Astra 6.3 Ultra** for each. Never substitute another model. A model name in a prompt or handover is not confirmation. If the selection is unavailable or cannot be verified, do not launch. Report the reason.
- Use only the five fixed Maastricht programmes MA-47 through MA-51. MA-46 is a historical reference. No new programme, student record, UCR classification, external correspondence, deployment or population-wide collection is authorised.
- Check for an active session before each launch. Wait for the final report and verify its GitHub checkpoint. Never dispatch on an intermediate commit. Confirm that the reported SHA is on main, the current stage and digest agree with the report, and the previous validation passed. If main advanced, check whether any governing files or checkpoint data changed. Pause on conflicting state, failed publication, missing evidence of completion or unexplained lack of progress.
- Keep a launch count and the two session times. If a launch fails, do not silently create a replacement. Preserve the verified checkpoint and report the exact recovery needed. Do not schedule recurring tasks.

## State transitions

| Verified stage | Action |
| --- | --- |
| five_ready | After explicit authority, start Dispatch 1. Collect and submit MA-47 to MA-51 in parallel with one common-source owner. Confirm the five-target scope and digest first. |
| five_review | After Dispatch 1 has ended and the published report matches, launch Dispatch 2 using the same pilot authority. Reconstruct offline, independently check official sources and local exceptions, verify corrections and stop. |
| five_stop | Report results to Alexei. Stop even if all five are reviewed successfully. Never start a further task under this authority. |
| pause, unexpected stage or inconsistent report | Report the blocker and last verified commit. Do not launch again without new authority. |

## Work task template

```text
Dispatch: <1 collect | 2 independently review and stop>
Authority: Alexei's five-programme Maastricht pilot only.
Confirmed Work model: Astra 6.3 Ultra
Verified main SHA: <40 hexadecimal characters>
Expected stage and data_sha256: <stage> <digest>

Execute only this dispatch under the current assignment at
https://github.com/solmyr1980/ucr-pathways/blob/main/research/masters-admissions/database/Phase_2_Assignment.md
Use GitHub main and public official evidence. Verify the starting handover before research.
Use parallel agents for disjoint work and independent verification. Record shared evidence once and check each programme's own conditions. Measure session, shared and per-programme work. Publish and verify the corresponding checkpoint. Return the commit, stage, digest, tests, outcomes, timings, reuse, unresolved decisions and changes. Stop after the dispatch. Do not extend the sample.
```

## Final report

Give Alexei both commit links, model confirmations, task durations, handover quality and any interventions. Separate shared research from local checks and review. Show outcomes per programme, repeated source visits avoided where measurable, corrections, unresolved questions and their effect. Distinguish shared findings from repeated route applications. Compare wall minutes per reviewed target with the prior approximate 33-minute MA-46 benchmark. State the denominator and limitations. Report actual allowance use only if visible. End with a recommendation. Broader collection requires separate approval and a new workflow release.
