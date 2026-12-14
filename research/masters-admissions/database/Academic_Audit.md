# Maastricht academic requirements audit

14 December 2026 · Offline comparison against [MA-46](calibration/README.md) and [the independently reviewed cohort](https://github.com/solmyr1980/ucr-pathways/commit/7b66986d0815aa63e7da139e562067c3d505d4f0). All original evidence, application links, source versions, questions and reviews remain archived. No university source was revisited. Academic fit does not establish enrolment feasibility.

## Decisions and workload

The [decision table](academic-map.csv) contains one disposition per original rule or question. Retain uses the original operative clause. Extract gives the academic part of a mixed clause. Archive removes a record from active academic research and leaves it recoverable. The replay keeps 491 clauses and extracts 97 others. Counts refer to records within the two trials. Common conditions may recur across trials.

| Measure | MA-46 before → after | MA-47–51 before → after | Combined before → after | Reduction |
| --- | ---: | ---: | ---: | ---: |
| Rule records | 307 → 216 | 508 → 372 | 815 → 588 | 27.9% |
| Applications of a rule to a route | 1,149 → 715 | 3,529 → 2,192 | 4,678 → 2,907 | 37.9% |
| Question records | 17 → 12 | 37 → 30 | 54 → 42 | 22.2% |
| Route scopes | 10 → 10 | 73 → 73 | 83 → 83 | 0% |

The MA-46 starting point is its earlier consolidated replay. Its 17 question records include four already archived there. Do not interpret the 42 remaining records as 42 independent problems. A common uncertainty may occur in both cohorts. Of 126 different primary or supporting URLs cited by the original rules, 101 still support at least one retained rule. Some of the other 25 may remain useful for identity or discovery.

Of the [24 additions during review](https://github.com/solmyr1980/ucr-pathways/compare/fdded7cf8f16931bca3b907320f430dd6affc6a2...7b66986d0815aa63e7da139e562067c3d505d4f0), 19 fall outside academic scope. They contributed 238 of 258 added route applications. The five retained additions cover a conflicting qualification list, GPA precision, the older scale, English scores in assessment and an assumed prior course. Of 42 existing application records changed during review, 30 changed only evidence identifiers and 12 changed scope. These counts measure different types of work.

[The five-programme log](pilot/metrics.csv) records 38.77 wall minutes through validation, 58.46 shared role-minutes and 430 inspections across the two sessions. It does not allocate minutes, visits or credits to individual facts. The 1,771 removed applications quantify a smaller review inventory. Many were generated from a single shared rule. No defensible percentage of time or credits saved follows. The next trial must measure both sessions, including rework. Earlier account-wide readings cannot isolate the cost of this work.

## Academic safeguards

| Case | What remains usable |
| --- | --- |
| MA-46 | The Business preparation list includes LDO, the separate Economics list omits it. Each unit must pass. Averaging cannot rescue a failed unit. Preserve the minimum of 5.5 for numeric grades and the two-year academic limit. |
| MA-47 | Preserve the named preparation and its title discrepancy. An interim enrolment document cannot establish successful completion by itself. |
| MA-48 | Hold the conflicting Dutch and English HBO-ICT listing for Hogeschool Utrecht. Preserve the original scale, version uncertainty and two decimal places. Formatting confers no permission to round a GPA up. |
| MA-49 | The GRE double plus does not bypass the Board. Retain writing and other conditions. EBC2170 assumes prior preparation absent from the published HDS plan. Keep this uncertainty separate from a formal prerequisite. |
| MA-50 | Keep the prior-credit exception and its cycle, including the unresolved majority interpretation. Do not import older document exemptions. |
| MA-51 | Keep the separate Economics and Financial Economics preparations, their own courses and progression rules. No automatic transfer of a common rule. |
| Shared | Separate English-waiver evidence from language assessment, preserve TOEFL 2026 uncertainty and academic proof of graduation despite a delayed certificate. Exclude fees, residence conditions, application windows and document transmission. |

The pilot's 2027–28 uncertainties still limit advice. This audit found no lost academic decision in the saved material. It cannot certify that the original sites contained no further conditions. It deliberately omits administrative barriers, even where they would affect attendance.

## Reproduce

From this directory run `python -B manage.py --test --export /tmp/maastricht-academic` with a fresh output directory. The export writes rules, routes, questions and four academic logic expressions. Keep generated views outside Git. Join scopes with the route table using vertical bars as separators. For detailed predicates, supporting evidence, named matrices, review reasons, question consequences and follow-up use the original IDs in [calibration](calibration/) or [pilot](pilot/). MA-46 question keys use the original question text and scoped condition IDs. The academic disposition governs the join. Historical coverage, logic and timing do not impose new obligations.

The validator verifies the old digests, exact decision table, route and option coverage, credit pools, lookups, question links and selected exceptions. The replay removes the test-centre delivery predicate from four expressions. It compares all 1,024 binary input combinations across the four against the original expressions with delivery satisfied. Unknown real inputs still require a hold. The numeric decision-time fields are suppressed in the extracted minimum-score clauses. The new trial requires eight topics, explicit academic issues, correction counts and independent review. Mechanical checks cannot establish substantive completeness. A reviewer must still check the official academic sources.

## Next comparison

[MA-52–56](academic/plan.csv) span 12 register rows and 11 listings. The narrower scope, model setting and sample all change. Assess operational feasibility, consequential omissions per reviewed programme, affected routes, corrections, unresolved holds and combined resource use. This design cannot isolate the effect of High. Require a separate decision before any further cohort.
