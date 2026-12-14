# Compare the register with official catalogues

14 December 2026 · Phase 2 procedure. Keep dated structured observations only.

## Start with the institution

Use [review_groups.csv](review_groups.csv) to locate the 831 groups. Each `review_group_id` identifies a programme target with any linked variants, or one of the 15 variants lacking a parent code. The 816 programme targets and 718 linked variants retain their own IDs. Grouping saves repeated searches and leaves each admission rule to be checked.

Open the [register workbook](../population/Admissions-Register.xlsx) and read **Register** for every target in the group. Follow **Listings** to **Crosswalk**. Review all modes, languages, campuses and dates, even where one offering ID repeats. Check **Pilot links**, **Scope links** and **Transitions** for narrower tracks, changed codes and partners. The 26 provider IDs and 17 fallback board IDs identify records to check. Establish the admissions office and degree issuer independently.

Reuse dated Dutch and English master’s lists across groups and batches until their scope or version changes. Record filters, pagination, visible total and a numbered list of names and links. Compare faculty and programme listings, specialisations, joint providers, application routes, regulations and checklists. Include options shown only inside a programme. Preserve a dated factual extract and the exact location of each exception. A reviewer should be able to count entries independently. Where a portal or filter prevents enumeration, record partial coverage and the number seen.

## Record both directions

Use the working tables [catalogue.csv](catalogue.csv) and [additions.csv](additions.csv). Keep the register frozen. For every comparison record `institution`, `applicant_scope`, `intake`, `cycle`, official URL and section, `verified_on` (YYYY-MM-DD), public observation ID in `evidence_ref` and `rationale`. Use `UCR-WO-LAS` and `2027-09` for the priority question. Record the source’s own cycle separately, using `unstated` where necessary. Check other intakes on separate rows.

| kind | What to enter |
| --- | --- |
| scan | One unique `scan_id` per dated list, its title in `official_name`, the independent count in `expected_items` and space-separated `registry_keys` for covered targets. Use each target’s provider ID or, if absent, board ID. Mark `catalogue`, `detail` or `partial`. |
| link | For each visible item enter its `scan_id`, one-based `position`, exact `official_name` and matching `target_id`, `listing_id`, `row_id`. Repeat for each applicable record. Use `matched`, `closed`, `outside` or `open`. For matches record exceptions or the limits of the search. |
| missing | For an unmatched register row give the same three IDs and scan, leaving position blank. Mark `open` unless a specific official statement supports `closed` or `outside`. Check successors, other entry months and teach-out dates. Silence cannot establish closure. |
| extra | For an unmatched catalogue item give the scan, position and exact name. Use `added`, `outside` or `open`. Leave baseline IDs blank. For additions enter `addition_id` and exceptions. |
| relation | Review both endpoints of all 37 candidate pairs and any further links. Enter `target_id` and `other_target_id` without scan or row IDs. Use `distinct`, `successor`, `merged`, `shared` or `open`. Document direction and effective dates. |

Before sharing a rule across providers or tracks, check both applicant categories and entry channels. Record the same versioned `rule_ref` on each applicable link and the shared relation. Preserve local exclusions, deadlines and selection terms separately in `exceptions` and the condition records. Keep both IDs after a merger. Point each predecessor to the successor and retain earlier evidence. For splits, record each successor separately.

## Keep additions separate

Use the **Additions** template. Allocate `A-` followed by a fresh UUID4 in 32 lowercase hexadecimal digits per discovery. Use that ID as `assigned_target_id` for a new investigation, or reuse the existing target for a missed route under its scope. Link any known parent. A new target joins its parent’s review group or starts its own group. Record owner, reviewer and disposition in the working version. Keep old IDs through renaming or deduplication.

Report provision beyond the publicly funded WO-MA snapshot separately, including private offerings, later launches and post-initial WO-PM degrees. Log uncertainty as open. Keep relevant bridges with the destination even when the bridge falls outside the population. Never exclude an exchange, module or unusual provider’s entire parent solely from its label.

## Check coverage

Run from the database directory. Git preserves earlier versions. Keep dated factual observations in the repository.

```sh
python operations/catalogue.py --details
```

Append `--require-complete` for the full check. Reconcile all 1,873 rows, 1,686 listings, 1,549 targets, 831 groups, 37 pairs and every numbered catalogue item. Count catalogue-only positions separately from distinct additions and newly assigned targets. Pass each resolved scope to the admissions coverage check. The reviewer must verify the inventory counts, source authority, matches and unresolved issues before sign-off. The script cannot detect an omitted catalogue page or an incorrect source interpretation.

Use `--index` to print the group index or `--self-test` to reproduce [the synthetic checks](catalogue-checks.md).
