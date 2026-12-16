# Admissions verification after N004 · 16 December 2026

**Release blocked. Keep N005 paused.** No new programme, eligibility decision or production amendment was approved. Preserve all 45 groups as reviewed with open questions, the MA-56 exclusion and the five provisional findings. The [assignment](Assignment.md) and [original inventories](Inventory.md) precede comparison. The starting database was ddd44f86da7ea5a5dc24d39e7246410c987b346d.

## What changes advising

- **MA-79, JADS exchange.** One confirmed omission with a bachelor planning consequence (A) affects two existing boundaries, N003.R79.exchange.feb and .sep. Tilburg requires enrolment in a technical bachelor on its [spring course list](https://www.tilburguniversity.edu/education/exchange-programs/courses). Both existing sets of rules cover the foundation year, 15 EC in maths and statistics with 5 in each, and stricter individual subject checks. Neither explicitly binds technical enrolment to these exchange routes. The separate MSc technical profile cannot supply that test. An economics student with 10 plus 5 EC clears the arithmetic alone. Ask Tilburg which degrees qualify before recommending exchange. Retain the five-course certificate requirement. See TV001, SP38–39 and RL066–069. This is a proposed repair pending a fresh family check. Other differences have not been exhaustively classified against production.
- **MA-78 and MA-80, CIS.** Both teams read the eight autumn and spring course records for 2026–27. Statistics, Methodology, Academic English and Research Seminar each restrict participation to the named BDM, CC and NMD pre-master cohorts. MA-80 previously bound only Seminar to this restriction. Confirm the assigned cohort before suggesting access, including for Digital Health, general CIS, WU and the research route. The [course table](course_access.csv) separates 56 dated checks across 14 routes from 28 later checks across seven routes requiring a 2027–28 catalogue. These counts repeat subjects across routes. Neither a listed course nor an intended destination guarantees a place.
- **MA-80, WU.** Withhold a decision for 30–44 EC of economics or business pending reconciliation of the substantive rule with proof and selector wording. Verify whether the degree offered as English proof is already complete at application. The general right to apply before graduation cannot settle that question.
- **MA-52 and MA-54.** Maastricht recognises completed Eindhoven IAM preparation. Eindhoven decides access individually. Work inside the Eindhoven master does not prove separate completion. Confirm the earlier preparation year, faculty assignment and evidence date. The ordinary Erasmus matrix remains indicative for UCR. Retain the prior qualifications on external preparation.
- **MA-82 and MA-84.** Preserve all 23 ESST corrections. The Madrid economics faculty specifies a B2 certificate in its ordinary master application list. Aalborg exceptions remain partly unverified. In Cologne retain the proposed subject thresholds, unresolved sequence and conditional fallback. The prior failure provision needs a ruling on the applicable ordinance.

No B or C change was promoted. The 30/45 WU difference, the conditional Cologne figures and the Rotterdam matrix are examples of prior evidence, not three new omissions. A counts concern bachelor choices, B admission or progression, C exceptional relief.

## How well did the review recover known decisions?

The [recovery ledger](recovery.csv) compares 12 repaired decisions and 23 earlier ESST host corrections with the independent evidence before comparison supplements. Each unit is one historical finding at its original level. Full means the substantive historical test was reproduced within its original scope. It does not certify target-year availability, every possible branch or an individual result.

| Consequence | Full | Partial | Missed |
|---|---:|---:|---:|
| A | 4 | 0 | 0 |
| B | 21 | 5 | 1 |
| C | 4 | 0 | 0 |
| Total | 29 | 5 | 1 |

The first review missed the MA-79 application of the statutory opportunity to remedy a feasible gap. It partly recovered separate AI registration and the MA-78 reduction procedure. The remaining partials concern Aalborg prior study, thesis arrangements and English evidence. RLS001–005 and TV003 subsequently checked the statutory rule, local discretion, separate registration and possible 30 EC preparation. No package is guaranteed. Viadrina was missing from an initial inventory, then found during independent investigation before exchange of findings.

The 35 decisions were deliberately selected and the reviewers knew the topics. These results cannot estimate nationwide error rates. The MA-82 reviewer had collected unrelated Maastricht partners. A different investigator collected MA-82. Two other independent reviewers checked local and host rules. The operational launch requests used Astra 6.3 Ultra for the teams. Runtime settings were not independently measurable from the evidence.

## What remains open

1. Reconcile the [138 observations outside explicit comparisons](unlinked.csv), including repeated host and direction records. Prioritise Rome outgoing selection, EBS and EDHEC conditions, course access at Glasgow and partner universities, and the ENGAGE and Tilburg waivers. Do not equate 138 observations to 138 missing rules.
2. Resolve the specific provisional cases and disagreements in the [local](local-reconciliation.csv), [host](host-reconciliation.csv) and [ESST](esst-reconciliation.csv) comparisons. Start with the actual reduction authority, Tilburg school annexes, prior failure, the dated preparatory language rules, Aalborg and later catalogues. Check the programme and direction before using any comparator. For Rome Finance use §§6–6.3 for ranking and ties as corrected in the host comparison. For Antwerp the five-place limit covers Antwerp recruitment only.
3. Bind the union of inventories to the actual scope, provider, direction and year. The [selected comparisons](comparisons.csv) and the other three files contain 234 overlapping comparisons. Evidence IDs point to the [observation files](records/). Supplementary findings qualify the frozen originals. A comparison may include contextual sources from another programme. Confirmation applies only to the stated proposition.
4. Recheck all missed or partial A/B families and any proposed changes independently. Repeat the coverage check before a fresh readiness decision. No subsequent dispatch is authorised.

## Validation and workload

The two original and two repeated exports passed the management tests and matched byte for byte. The current view digest is 49c9e2c10ccaa704f2514d4adddbf7beadc8598d774bf6f607f374be7513ba9a. The handover digest remains fde63cfa07ccc27b0483466d7cab1163be23bb87259b5e10b389e50a96a85b2f. All 298 audit references remain. Both local rosters cover 764 full and 1,097 boundary scopes.

The investigators recorded 769 collection and 699 review observations across 381 distinct URL strings including attempts. Six parallel investigators and the lead worked for approximately 36 elapsed minutes through validation, roughly 175 role-minutes from overlapping work intervals. These are estimates. Source inspections and version counts by programme were incomplete. No reliable allowance delta was available. Do not use the figures to estimate national production cost.

The generated working tables are a common synthesis with separate evidence references for the two roles. They contain 336 paired determinations, 122 verified and 214 held, including mappings for 243 of 244 historical repair applications. The remaining MA-78 September 2027 course application needs the new catalogue. A mapping may preserve only part of a prior finding. These tables are deliberately partial and do not replace the independently frozen rosters. Both the local and host coverage requirements remain unmet.

From the database directory, use new empty paths for the export and working output. The last command must currently stop on missing provider decisions, first on MA-46. The separate index, unlinked and unbound files identify work still to be done. Unbound lists only cover paths already materialised.

~~~sh
python -B manage.py --test --export "$EXPORT"
python -B audit/targeted-01/check.py "$EXPORT" "$WORK"
python -B coverage_gate.py "$WORK"
~~~
