# Maastricht admissions and progression audit

14 December 2026 · Offline review of MA-46–56 at [the last Maastricht checkpoint](https://github.com/solmyr1980/ucr-pathways/commit/80134a399810afb18c4b38ecd55683f5677fa84f). No university sources were opened. The ten open programmes retain their 244 route scopes. MA-56 remains excluded for new entrants on both tracks, with the original [inventory](academic/work.csv) and [independent review](academic/reviews.csv) intact.

## What changes

The active question is whether a UCR graduate can enter a particular programme, directly or through preparation. Preserve what the student must do before entry and any additional conditions on progression. Keep the broad preparation, its duration, total load and destination. Stop before ordinary teaching and assessment detail.

The starting point is the [academic view](Academic_Audit.md) for MA-46–51 and the independently reviewed academic trial for MA-52–56. The first six programmes already exclude administration. This comparison measures the additional effect of limiting depth.

| Cohort | Rule records before → after | Route applications before → after | Questions before → after |
| --- | ---: | ---: | ---: |
| MA-46 | 216 → 202 | 715 → 673 | 12 → 12 |
| MA-47–51 | 372 → 343 | 2,192 → 2,071 | 30 → 30 |
| MA-52–56 | 672 → 491 | 5,510 → 5,102 | 84 → 80 |
| Total | 1,260 → 1,036 | 8,417 → 7,846 | 126 → 122 |
| Reduction | 17.8% | 6.8% | 3.2% |

The replay preserves 999 clauses directly, extracts ten mixed clauses, combines 120 records into 27 summaries with their original route links, and archives 131 records. For the most recent batch alone the reduction in rule records is 26.9%. Of 264 distinct primary and supporting URLs in that batch, 36 support only archived rules. Other URLs may serve both admission and internal teaching. This is a count of citations. It cannot establish how many of the 2,190 reported inspections, minutes or weekly credits would have been saved. The earlier cohort has a different mix of preparation and shared provisions.

Four questions leave the active research agenda. They concern Antwerp thesis timing, an Amsterdam examination opportunity, an Amsterdam unit grade floor and bookkeeping for later professional accountancy. Eight mixed questions are narrowed to admission, package size, access, exemptions or recognition. The remaining questions still constrain decisions. Counts include shared issues and do not measure error rates.

## Checks on decisions

| Programmes | Information still available |
| --- | --- |
| MA-46 | LDO preparation access, load, two-year completion window and the earlier Business destination list. Unit rounding and resit mechanics are archived. |
| MA-47–48 | Named certificates, spelling ambiguity, the conflicting HBO-ICT qualification pair, GPA form precision and original scale. |
| MA-49–51 | HDS Board assessment despite a double plus, unresolved preparation for EBC2170, earlier BISS majority language, and distinct Economics and Financial Economics paths into ESEM. Separate subject outlines preserve differences between routes. |
| MA-52 | Explicit UCR treatment at Erasmus, alternative providers, unresolved course-access restrictions, package conflicts and the absence of an additional Radboud thesis entry prerequisite. The thesis mark breakdown does not affect the UCR choice. |
| MA-53 | First-sitting requirement and credit thresholds for partner nomination and departure. Internal course profiles become readiness context. Internship requirements solely for later graduation leave scope. |
| MA-54 | Quantitative preparation, formal conditions versus course expectations, alternatives for small deficiencies, the distinction between remediation and an accepted certificate, and conflicting ESE package information. |
| MA-55 | Lateral entry and its credit rules, internship credit conflict and the bounded four-credit remedy. These affect the route itself. |
| MA-56 | Closed to new entrants. No artificial admission route is added. |

I found no missing admission or exceptional progression decision in the saved material after these checks. This is an offline judgement. A current institutional interpretation or a missing original source cannot be established mechanically. The information retained does not predict whether a student will pass an internal course or complete a degree.

## Reproduce and inspect

Run `python -B manage.py --test --export /tmp/maastricht-planning` from this directory using a new output directory. The [map](planning-map.csv) records departures from retention. The generated trace lists every input rule and the latest cohort's question decisions. The first cohorts' question decisions remain in [the earlier map](academic-map.csv). The planning export comprises rules, routes, questions, logic and trace. Use it as an index into the authoritative dated evidence.

Match each source_ids item to its cohort, stripping the first period-separated prefix. Use [calibration](calibration/) for 46, [pilot](pilot/) for 47-51 and [academic](academic/) for 52-56. Rule IDs repeat across batches. Summary rows deliberately point to all underlying citations through source_ids. Join the original evidence, application predicates, relations, scope restrictions and unresolved decisions before interpreting a rule. Question anchors use the same source keys except for the original MA-46 condition IDs. The export nests logic by cohort. Apply each expression in its original scope. Archived details do not create new research obligations.

The tests cover the original digests, spelling and identity of the Tilburg register entries, exact links for retained and summarised sources, credit pools, choices, route coverage, unresolved anchors and selected consequential cases. Synthetic fixtures include an external preparation which fails validation if its entry, outline or progression record disappears. The independent reviewer must still establish factual correctness and judge whether an exception matters.

## Tilburg comparison

The [five groups](tilburg/plan.csv) span six source observations and five listings. The Dutch-language register entry for Filosofie tests language-specific handling. Current offerings, tracks and preparation availability await official verification. The register supplies no evidence that any particular preparatory route is open.

Record visits by purpose and estimate time spent on course references. Compare substantive omissions, unsupported positive and negative decisions, review effort and resource use including corrections. Institution, programme mix and collection depth change together. Keep the High and Ultra settings fixed. Stop after review.
