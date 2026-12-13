# Historical examples for a changing degree

Degree Lab uses only previously approved programme–institution pairs and employer names. Its [matcher](../../degree-lab/destinations.js) checks the 24 courses on screen. It does not infer a subject from a title, an interest toggle or a student's previous plan. The examples describe historical destinations of alumni with related subjects. The evidence cannot establish admission, employment, likelihoods or equivalent curricula.

## Evidence checked on 13 December 2026

I checked the UCR Pathways overview, the linked reviewed curriculum coverage workbook (version 5), the linked destination review (version 2), the private source export and the current course workbook. The course blob is `22783315e6d5510522d16a72281859dd62a05294`. The source fingerprints matched. The [existing export](../../_study-options-pilot/alumni.py) reads the reviewed selections. Its separate exploratory candidate helper reads later degrees and lacks the reviewed employment exclusions, so Degree Lab never uses that helper.

Before evaluating the new method, the offline check reproduced all seven [approved selections](../../_study-options-pilot/destinations.json), including 114 programme entries and 99 employer entries. They include repeat appearances across curricula. It independently reconstructed eligible pools from the first recorded degree and all five job columns, checked every selection against its reviewed evidence and confirmed the academic links used by the matcher.

| Reference curriculum | Approved programmes / employers | Degree Lab on the same courses |
| --- | ---: | ---: |
| Politics, law and public institutions | 20 / 20 | 8 / 5 |
| Economics, business and data | 2 / 0 | 2 / 0 |
| AI, language and the brain | 20 / 17 | 8 / 3 |
| Biomedical science and health | 20 / 20 | 11 / 4 |
| Earth, climate and economics | 20 / 19 | 9 / 4 |
| Environmental modelling and data science | 15 / 11 | 13 / 6 |
| Film, literature and visual culture | 17 / 12 | 7 / 3 |

The approved and generated columns answer different questions. The first reproduces the original editorial selection. The second keeps examples that have specific course evidence in the displayed degree. A degree can support more than one previously approved group. For example, the environmental modelling curriculum contains introductory economics, econometrics, data science and machine learning, so it also supports the Economics and Data group. Duplicate pairs and employer names appear once.

Economics, business and data requires both historical Economics and Data Science. The eligible pool itself contains the two first-degree programmes and no employers. Employment screening, identity review and ranking introduced no discrepancy. The two examples always travel together within this rule. Degree Lab never infers an employer from a later qualification or a placement.

## How a course set qualifies

1. The offline review treats each historical row once. It requires two distinct relevant subjects among the six track columns. It accepts only the reviewed postgraduate first degree, with no substitution when a first degree is missing, unresolved or ineligible. It checks every employment column against the reviewed dispositions, excluding internships, summer jobs, placements and doctoral appointments. Verification addresses the destination's identity. The recorded role or degree and the scheduled courses determine academic fit.
2. The browser uses the reviewed primary and secondary links for the 14 historical fields needed here. A course adds one unit for its primary field and half a unit for a secondary link. Gateways contribute half of either weight. Each qualifying field needs at least 1.5 units and its own primary non-gateway course at level 200 or 300. At least one field needs three units. One course cannot supply two primary witnesses. These are editorial criteria for historical comparisons. They do not affect the solver's direct counts.
3. Require the complete subject group behind a public selection. The groups are Politics, Law and Sociology • Economics and Data Science • Cognition, Computing and Linguistics • Life Science and Biomedicine • Earth, Environmental Studies and Economics • Earth, Computing and Data Science • Film and Literature. Alumni in each reviewed group met the two-subject rule. We never split a three-subject group into private pairs.
4. Historical names need interpretation. The earlier Theatre and Media Studies route to film counts with Film and Media once. Current earth science courses contribute to historical Earth. Computing includes selected algorithmic AI courses, while statistical learning contributes to Data Science. Some business courses contribute to Economics. Leadership alone cannot stand in for a historical entrepreneurship group. In the reviewed cognition route, advanced Psycholinguistics can connect language to both Cognition and Computing if both have at least three units. A linguistics programme still requires another language course.
5. Apply a second test for each example. For instance, Drug Innovation needs Pharmacology and either Biochemistry or Mechanisms of Disease. European Commission needs EU politics and EU law. Water Science and Management needs Living with Water and supporting study of hazards, aquifers or spatial planning. Water policy also needs governance evidence. Broad employers qualify through relevant reviewed professional work. Employer names alone cannot justify a match. Where the connection was too indirect to reuse, the example stays out.
6. The browser sorts the resulting lists alphabetically and switches to “Postgraduate programmes” when the professional doctorate is present. It omits empty lists. During a partial degree the section disappears. When the evidence is insufficient, it explains that the gap says nothing about eligibility.

## Review of generated plans

| Scenario and scope | Plans with at least one example | Illustration |
| --- | ---: | --- |
| Focus, every single start | 11 of 25 | Biomedical science has 11 programmes and 4 employers. Psychology includes health methods but lacks a substantial historical biomedical or life science strand. |
| Change of focus, every other field after a year of Psychology | 7 of 24 | A switch to Biomedical science yields 4 programmes and 2 employers. A change to Philosophy gives no supported examples. |
| Combine, every equal-primary pair | 131 of 300 | Computing and Film has 4 programmes and 1 employer. Its documentary production supports film examples. Computing alone cannot establish the historical environment or cognition groups. |
| Explore, every first semester followed by every single field | 96 of 250 | From the slide opening, Biomedical science supports 11 programmes and 4 employers. A single introduction to data science on the way to Psychology does not justify a computing destination. |
| Investigate, every feasible subset | 68 of 112 | The guided degree supports 4 programmes and 3 employers, including Deltares. Its water and governance courses support coastal policy. They provide too little evidence for aquaculture. |

The independent workbook check and the repository validator accepted all 711 complete schedules. Of these, 313 matched at least one approved example. Relaxing the substantial-strand requirement from three to two weighted courses gave examples to ten additional plans. Seven were exploration routes to History where an introduction to film and one documentary course would trigger a film programme and employer. I retained the stricter threshold. The count of matched plans measures the coverage of the approved examples. It says nothing about graduate outcomes.

## Privacy and reproducibility

The browser contains only course links, editorial tests and a subset of already public destination labels. Changing a plan changes the academic tests applied to public labels. It never queries people, intersects private groups, exposes row counts, associates programmes with employers or shows chronology. The criteria describe the proposed degree and reveal no additional track pair for an individual. No person, row, employer-role history, evidence link, private workbook or source identifier goes into public fixtures. The remaining risk is that someone already familiar with a rare public example recognises it. Do not extend the public pool without a new disclosure review and explicit approval.

Run the offline check with the three private files outside the checkout. It writes no files and reports only results for the seven public options. Run the public checks from the repository root with Node and Python Playwright. Pass a local Chromium executable with `--chromium` if needed.

```sh
python pilot/degree-lab/destinations_review.py "$COVERAGE" "$REVIEW" "$EXPORT"
node pilot/degree-lab/destinations_test.mjs
python pilot/degree-lab/destinations_survey.py
python pilot/degree-lab/scenarios_test.py
```

The public tests check label and institution pairs, absence of private data files and unexpected data literals, partial schedules, missing support, doctoral labelling and academic exclusions. The browser survey regenerates the five groups above, checks each schedule against the workbook and tests the weaker threshold in memory. The interaction test compares the actual lists with the displayed schedule through comparison, adoption, undo, reset, replay and infeasible perspective choices. Human review remains necessary for the academic fit of these analogies, particularly employers with several lines of work and interdisciplinary plans whose supporting subjects drive the examples.
