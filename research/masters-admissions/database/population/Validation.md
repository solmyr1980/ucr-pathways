# Population validation

14 December 2026. Frozen DUO/RIO export of 21 August 2026.

All 1,873 WO-MA rows reconcile to 1,549 provisional investigations. All remain queued. No university catalogue has been treated as complete. No WO-MA rows were excluded. No target has confirmed common rules. There are no additions.

| Source type | Rows | Board and unit pairs | Targets with providers separated | Local label groups, including blanks |
| --- | ---: | ---: | ---: | ---: |
| OPLEIDING | 1,068 | 810 | 816 | 953 |
| VARIANT | 805 | 733 | 733 | 733 |

Of 6,919 data records, 5,046 have another NIVEAU. HBO-AD 565, HBO-BA 2,523, HBO-MA 684, HBO-O 8, HBO-PM 73, WO-BA 1,051, WO-PM 142. The WO-PM records describe post-initial masters across 98 board and unit pairs. They fall outside this baseline. A bridge into a WO-MA programme belongs with that programme regardless of how the bridge is registered.

## Identity and scope

- The source identifies 22 boards and 26 provider IDs. Six joint units each have two providers. One provider ID appears under three boards. Of 524 nonblank recognised programme codes, 104 span multiple boards.
- The 831 initial review groups comprise 816 programme targets with any linked variants plus 15 variants awaiting parent identification. Use these groups to coordinate catalogue checks. Verify each target and every source row separately.
- 274 targets lack a provider, mode and offer ID. Of the 226 programme targets in this set, 150 have linked variants. Retain the 76 others and the 48 variants without providers for catalogue checks.
- 9 programme targets (10 rows) lack a recognised code. 15 variants (18 rows) lack VARIANT_VAN. The other 718 variants each link to one programme by board and recognised code. 289 targets in total lack the provider ID, applicable code or both.
- 195 targets contain multiple rows. Across targets, 52 vary by local name, 162 by mode, 25 by language and 7 by location code. Within the 1,686 local name groups, 2 vary by English label, 160 by mode, 13 by language and 3 by location code. The comparison includes blanks.
- 623 rows lack a location code, 286 lack language, 1,415 lack a website and 665 lack first intake. A populated website can still be generic.
- 38 rows name joint provision, 6 mention double degrees and 15 list partners. These checks overlap. Confirm any partner identified via text, catalogues or existing evidence, including the Konstanz option in MA-02.
- Check 5 WO-MA records under four boards whose names indicate universities of applied sciences, 29 Delft exchange or visiting-student variants and 16 Leiden teaching module rows. Keep all until a dated decision distinguishes degree entry from other participation.
- 104 rows signal employment requirements and 38 signal a study choice check. Check the actual rules and exceptions on official university pages.

## Duplicate and timing checks

- Exact duplicates across all source fields total 0. Three offer IDs each appear twice under different names. Another 6 rows form three pairs with matching unit, provider, labels, mode, language and location but different offering dates. In Maastricht unit 1001O6250, the study choice check indicators also differ.
- For 1 September 2027, 32 rows reach or pass an exclusive registration end, 84 an exclusive offering end and 104 have an earlier last intake. One registration starts later. These overlap in 147 distinct rows. A parent end affects seven rows, bringing the total to 151 distinct rows. Five last-intake dates equal the reference date and need explicit confirmation.
- Of 1,549 targets, 136 have date warnings on every row and 7 have mixed evidence. The remaining 1,406 have no negative date signal. An open September intake still requires official confirmation. 26 rows start registration after the freeze, 61 start an offering later and 361 have a future first intake relative to the freeze.
- Transitions records 37 pairs for review. Sixteen pairs match on board, study load, normalised Dutch or international title and contiguous dates. These include fifteen Leiden pairs and one VU pair. Fifteen additional comparisons flag similar or overlapping registrations. Six compare providers of a joint unit. Each pair remains separate pending evidence.

## Historical evidence

All 40 programme CSV IDs and 11 production IDs (298 conditions) reconcile. The overlap is MA-04, MA-07, MA-08, MA-22, MA-28 and MA-32. The 45 historical IDs map to 34 programme and 11 variant anchors. The 14 additional links in Scope links identify narrower listings, related variants or candidate code changes. They add no baseline targets.

MA-23 uses the historical 60087 registration. Check 60864 for September 2027. MA-44 uses the new 60 EC Philosophy code 60866, with 60822 retained as a candidate predecessor. Keep the 120 EC Philosophy registration distinct. MA-43 links to variant 1015O6651 under 1001O7540. MA-18 remains attached to Biology and has a separate link to the named variant.

## Reproduction checks

The saved workbook reopened. Every populated and blank field matched the regenerated matrices, including all 78,666 retained DUO fields. Identifiers remain literal text. No formulas or error cells were found.

The validator rejected each deliberate error below.

| Sheet | Altered field | Detection |
| --- | --- | --- |
| Crosswalk | target_id | Target coverage |
| Crosswalk | row_id | Duplicate or missing source record |
| Register | rio_code | Incorrect or non-text code |
| Register | parent_target_id | Missing or inconsistent parent |
| Register | work_status | Unexpected assignment in baseline |
| Register | source_rows | Incomplete target crosswalk |
| Pilot links | programme_id | Pilot IDs |
| Scope links | source_rows | Pilot row mismatch |

## Frozen input versions

| Source | SHA-256 |
| --- | --- |
| WO-MA-2026-08-21.csv | `6ffcd993cd9a18ec22b098013eda78b9790aadeb208b722d0268e45036af8cf1` |
| batch-02-2027-09.md | `16450a192327a01ea9566d94656df0f2bddecbda2ccb2aa8a03cbb71a5ae9f22` |
| programmes.csv | `6c06ec26c0a4f140a99ad8cd24d3e62cf487ee41257dae7312fe8bc56943101a` |
| master_admission_requirements.xlsx | `8a67d3716fd1b0dd623883eb580fd56e8e533891ae4beab26bff6a3b697f5262` |
