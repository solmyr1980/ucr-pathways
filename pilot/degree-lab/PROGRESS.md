# Feasibility pilot log

## 12 December 2026 · Starting point

Verified the governing files, the frozen psychology plan and the course workbook against main at `7d79bd5b0e179c49320d9f2f034567b4dd81f679`. Workbook blob `22783315e6d5510522d16a72281859dd62a05294` opens with 151 course rows and all six planned terms. There are 24 choices in addition to psychology. The assignment covers one decision point and a fixed starting programme. Next are browser optimization, independent comparison, device testing and an unlinked release.

## 12 December 2026 · Model and evidence

Rebuilt a deterministic catalogue for 25 fields, including 30 courses eligible for more than one field. The browser worker verifies formal feasibility before returning any result. An independent Python model matched all objectives for 876 Chromium solves and 136 additional solves under CPU throttling. These include all 24 added fields and all five timings. The shipped device check uses 12 sets of reference scores, without stored plans. The next checkpoint covers the interface, browser tests and deployment.

## 12 December 2026 · Tested interface

Model checkpoint [4cebc52](https://github.com/solmyr1980/ucr-pathways/commit/4cebc52a733fca9bc30bdeb0f6a11a8c65a8adfc) verified on main. The complete interface passed keyboard, touch emulation, offline, retry, resize and accessibility checks. Reviewed phone, tablet and desktop layouts and refined the prerequisite explanations, enlarged text, field totals and controls. In the final rendering run, all 30 changes in each profile met the thresholds. The slowest responses took 126.8 ms on desktop and 494.4 ms with CPU throttling. Next verify GitHub Pages, the original pilot and site isolation.

## 12 December 2026 · Live verification

The [interface release](https://github.com/solmyr1980/ucr-pathways/commit/15b631fd967592941293ece6f9a6b88deba22b01) passed its [Pages build](https://github.com/solmyr1980/ucr-pathways/actions/runs/49014145903). All 26 pilot and assignment files on main matched their tested Git blobs. The live catalogue, preparation rules and device examples matched the local lengths and Adler-32 checksums after trimming trailing whitespace. The catalogue contains 25 fields and 151 courses.

The [live pilot](https://solmyr1980.github.io/ucr-pathways/degree-lab/) reproduced the four rows in the [review guide](README.md#expected-results-for-the-example), including the counts of original courses retained. The timing explanation identified the missing prerequisites. Adding data science and making it and AI primary showed the nine-course limit. The comparison and reset worked. All 12 device checks matched six reference scores each in the live test browser, with a median of 19.5 ms and maximum of 63.7 ms. No application errors appeared.

The homepage, first simulator and study-options pilot all loaded without a link to the new site. The first simulator still produced six economics courses after two semesters. The existing study-options search found three full matches for economics. Their Git trees and the Pages configuration remain unchanged. The technical pilot is complete. A physical phone check and academic judgement on the suggested preparation are the main remaining questions for human review.

## 12 December 2026 · Open starting subjects

Verified the unchanged reference workbook and the previous release on main. Built 25 subject examples using ranked complements for each academic question, retaining the original psychology example. Two builds matched. All 25 schedules passed the shared validator. Tested a new solver locally on 375 starting sets, including all 300 pairs. All 778 schedules in the start, repeat and revision tests passed the independent workbook checks. The browser reproduced the previous 876-case outcome digest. Next publish the subject chooser and sequential revisions after interaction tests.

## 12 December 2026 · Open-start interface ready

[Starting curricula](https://github.com/solmyr1980/ucr-pathways/commit/3dfe675fe075f968b41d7fbd01f2073ac82442b3) and all device fixtures reproduced. All 435 joint-start solves and 315 subsequent revisions agreed with the independent model. The remaining 28 solves reproduced the individual curricula. Reviewed the one preparation warning among the 375 distinct starts. All 44 automated accessibility views passed, as did offline operation, comparison, preserving completed semesters and undo. See [the review guide](starting-plans.md). Next verify the deployed chooser, adoption of a revised plan, undo and continued isolation from existing applications.

## 12 December 2026 · Open-start deployment verified

[Release 99653a8](https://github.com/solmyr1980/ucr-pathways/commit/99653a84677b72e2afa8e67010e1c1fecc298d0c) passed [Pages deployment](https://github.com/solmyr1980/ucr-pathways/actions/runs/49025107727). All 32 files in the release scope matched the local Git blobs. The homepage, first simulator, other applications and deployment configuration were unchanged.

The live site opened with zero subjects selected. Economics and data science started with eight and five direct courses. Adding psychology after semester 2 gave six, five and three respectively, with the original eight slots intact. Comparison restored the original 24 courses. Continuing to semester 3 adopted the entire revision. Adding history preserved all twelve completed slots, with five economics, five data science, three psychology and three history courses. Undo and reset worked. A second start with history, sustainability and sociology showed six, seven and four courses and correctly flagged the five-course sociology target. Undo after adding economics restored all 24 original slots. No application errors appeared.

The unlinked pilot is ready for human review. Larger combinations are sampled, and physical phone use and academic judgement on the suggested preparations remain outside automated validation.

## 13 December 2026 · Six decisions, evidence checkpoint

Checked the [assignment](../../docs/Degree_Simulator_Six_Decisions_Assignment.md), governing documents, previous pilot and repository state at `7af32e0373683d5d421135e6cb6b58a158db36b4`. Opened workbook blob `22783315e6d5510522d16a72281859dd62a05294` and verified all six terms. The live homepage, first simulator, study-options example and previous Degree Lab HTML matched this checkout before work began. The release scope is limited to the unlinked pilot, its evidence and its governing documentation. No additional alumni examples are authorised.

## 13 December 2026 · Exploration and investigation checkpoint

The browser builds Psychology with nine direct courses and a first-year encounter with Philosophy of Mind. The revised Philosophy plan after year one retains eleven courses including the eight locked slots. Computer science and Film and media still divide the curriculum into seven, seven and ten. Resolving seventeen early problems in the lists of complementary courses enabled all 500 single-subject follow-ups after exploration. At each decision, 229 of 250 match their recommended immediate starts and 21 lose one course through timing.

The 24 slide positions, six reveals and seven optional perspectives were reconciled with the workbook. All 128 choices were tested. The 112 valid degrees and the adjustments for 16 unsupported choices passed independent checks. The browser now shows each contribution and the true prerequisite term even before that prerequisite appears in the presentation. Reconciled all seven historical shortlists offline. The next checks cover late switches, device behaviour, accessibility and privacy before release.

## 13 December 2026 · Release candidate

All 3,716 cases in the [independent validation](validation.md) passed both workbook and shared feasibility checks. The full-catalogue comparison exposed nine early shortfalls after late switches. A narrowly defined continuation of earlier advanced study resolved them. All 3,000 ordered switches now reach the feasible direct count for their fixed semesters. The 578 switches with suggested preparation gaps remain visible for academic review.

The 876 historical results reproduced exactly. The 778 ordinary starts and revisions, 125 objective tests and 585 exploration schedules also passed. The [browser checks](interaction-six.md) covered 132 accessibility views and all perspective submissions. On a 1,280 × 720 screen, all 24 slots remained fixed through the six reveals. The [alumni review](destinations.md) confirmed only previously approved labels are used. The survey tested 711 schedules. The release includes no private workbooks, historical records, person-level links, tracking or additional alumni material.

## 13 December 2026 · Live verification of the six decisions

The [release](https://github.com/solmyr1980/ucr-pathways/commit/25afb738044597cdf2ffec7c0ba44385b5a63fc0) passed its [GitHub Pages build and deployment](https://github.com/solmyr1980/ucr-pathways/actions/runs/49095738813). All 40 files in the release matched the tested Git blobs. A separate download matched the 18 runtime files of the [live pilot](https://solmyr1980.github.io/ucr-pathways/degree-lab/) byte for byte, including the solver. No other HTML page linked to Degree Lab.

The live Chromium walkthrough covered all five stories. Psychology started with nine direct courses. Switching to Philosophy after two semesters kept the eight completed slots and eleven courses overall. Comparison, adoption, a second change and undo worked. Computing with Film and media gave seven direct courses each, four postgraduate examples and one employer. Economics with Data science gave two programmes and no employers. The first Explore opening led to nine Psychology courses, and a second run kept all eight completed slots after a further semester of exploration.

The six Zeeland reveals displayed 6, 11, 15, 18, 21 and 24 courses. Four programmes and three employers appeared on completion. The live test checked a legend entry, an unsupported selection, a suggested adjustment, restoration and replay. The speed test matched all six scores on each of the 12 cases, with a 26.9 ms median and 85.0 ms maximum on this test machine. The historical Psychology example still returned the expected 5, 5 and 3. No application errors occurred in the release walkthrough.

The live homepage, first simulator, study-options landing page and AI example matched the checkout. The first simulator still fitted six Economics courses after semester two. The study-options pilot returned three full matches for economics. None of their files, shared assets or Pages settings changed. The [presenter guide](README.md) separates these automated results from the remaining academic judgements and physical-device checks.
