# Maastricht replay · Learning and Development in Organisations

14 December 2026 · MA-46 · Offline comparison against [the reviewed pilot](https://github.com/solmyr1980/ucr-pathways/commit/7c68e6e53b0f098ba8cf483b4abc9d4fc9c52005)

The evidence search and independent review were completed with open findings. The earlier workflow blocked all ten routes. Under the revised criteria, the research status is **reviewed_open**. A student cannot rely on a disputed option merely because the search is complete. There is still no institution-wide catalogue sign-off or applicant eligibility judgement.

Open the [flat Excel workbook](Maastricht-replay.xlsx) or follow the CSV links below. The [original handover](legacy-handover.json), [collection](../collection/), original catalogue and all earlier review receipts remain intact. No university source was revisited. The findings describe the evidence available at the time of collection.

## Where the work went

| Step | Count | Interpretation |
| --- | ---: | --- |
| Original MA-46 versions | 1,629 | 1,571 active rows and 58 superseded versions |
| Set aside | 422 | Administrative detail preserved only in the original records |
| Retained applications | 1,149 | All ten routes remain traceable |
| Repeated applications consolidated | 842 | Retain applicability through links instead of repeating the rule |
| Distinct active rules | 307 | 216 apply to multiple scopes and 91 to one |
| Rule citations | 67 → 51 | Distinct URL strings used by active primary or supporting citations |
| Unresolved questions | 69 occurrences → 17 questions | 9 affect specific advice, 1 needs a new cycle check, 3 concern other applicant branches and 4 are administrative |

The number of separately maintained condition rows falls **80.5%**. If the original scope were kept and only exact repetition removed, 381 distinct rules would remain. Narrowing the scope removes 74 of these 381 distinct rules (19.4%). Narrowing scope removes 26.9% of the original rows. Consolidation accounts for the remaining 53.6 percentage points. The active rule set still needs applicability links, scope checks, proof and review. Across all 92 captured URL strings, some supported definitions, lists or exceptions rather than a condition citation. The 16 fewer citation URLs do not establish that 16 visits could have been avoided.

The first two sessions took roughly 33 minutes of reported Work time. No timed repeat was conducted. The figures above measure record maintenance, not time saved, agent effort or Work allowance. The five-programme trial will separate common research from programme-specific work and measure both sessions. Generalisation is limited because these five targets share an institution and each has a single registered listing.

## How to audit a decision

1. Filter [routes](routes.csv) by intake and applicant. The Dutch WO assessment, WO bridge, UM pre-master completion and listed pre-master progression have full scope. Six named or unrelated paths have boundary scope for future research. All previously collected academic detail survives, including 61 rules used only outside the four full routes. A relevant exception reopens the full path.
2. Use [applicability](applicability.csv) to identify the [rules](rules.csv) for the exact scope. Split on the vertical bar and match whole IDs. Deduplication requires equality across all 23 factual, logical and source fields, including condition identifier, trigger, evidence, locators, dates and qualifications. The first occurrence supplies the record. It has no greater authority than the other applications.
3. Use [crosswalk](crosswalk.csv) to trace every original active revision. Join original to record in [citations](../collection/source_links.csv), condition_key in [exceptions](../collection/exceptions.csv), and complete identifiers in claim_ids or condition_refs in the original [captures](../collection/captures.csv) or [findings](../collection/findings.csv). Read the [independent receipts](../collection/reviews.csv) for the original tests. Follow [versions](../collection/versions.csv) for retired records.
4. Consult [questions](questions.csv) for the treatment, affected IDs, triggers and next checks. For a conflict preserve both positions. Do not promise that a portfolio alone suffices, that a waiver applies, or that a prior regulation applies to September 2027. Verify only the affected claim when the authority or cycle changes.

| Archive reason | Applications | Boundary |
| --- | ---: | --- |
| Appeal procedures and refusal notices | 130 | Includes the 17:00 versus 18:00 hand-delivery question |
| Immigration paperwork | 113 | Keep filing cutoffs, prior graduation, selection, remedy deadlines and the effect of residence on progression |
| Prices and payment mechanics | 85 | Keep payment prerequisites and deadlines that can prevent entry |
| Routine logistics | 80 | Keep academic document requirements and proof schedules |
| Other funding | 14 | Keep the distinction between an inapplicable scholarship date and the degree deadline |

## What was verified

The replay uses a reviewed list of condition IDs, never a keyword, stage or URL filter. Every archived ID has a reason. The complete historical digest covers the workbook, the 212 captures, 1,229 findings, 766 exception records, ten reviews and all companion tables. Each of the 1,149 retained applications was expanded and matched against all 35 original fields. This includes all choice groups, credit pools, entry, selection and progression clauses. The replay does not validate the completeness of the original university search.

An independent offline reviewer reconstructed the following cases from the original evidence. The checks in [rebuild.py](rebuild.py) exercise the corresponding retained records.

- At GRE verbal 145, quantitative 160 fails and 161 reaches assessment with writing 3.5. Writing 3.0 falls short. A double plus at 170 does not give automatic entry to MA-46. The [retained score table](../collection/findings.csv) uses B001-gregrid positions 1–41 and the legend at 42–45. Keep the table separate from destination-specific consequences.
- The portfolio limits a general course description to ten sentences. The FAQ and the specific application instructions disagree on who can rely on that alternative. An institution appearing on a named degree list does not imply recognition of UCR or LAS.
- At the WO bridge, a 7.00 GPA uses the statement. A 6.99 requires qualifying test evidence. The five course loads add to 30 ECTS. The two-academic-year limit differs from the shorter residence preparation period. Delayed diploma proof does not shift permit-related graduation requirements. The February 2027 bridge application dates had already passed.

Run `python -B manage.py --test` from the database directory. The test checks the original seal, reconstructs the projection, compares the workbook, verifies the synthetic five-programme handover and rejects deliberate errors. To regenerate the derived records only, use `python -B calibration/rebuild.py --build` and `python -B calibration/excel.py --build`. The latter uses the optional Node exporter described in the [population guide](../population/README.md). Never regenerate the original evidence to silence a mismatch.
