# Finding a printed UCR programme

Use this lookup during a conversation with a prospective student. The number in each result is the **Example programme** number printed at the top right of the curriculum sheet in [UCR-100-Curriculum-Handouts.pdf](UCR-100-Curriculum-Handouts.pdf).

## Look up a student's interests

From the repository root, run the command with the academic interests the student actually expressed. It uses Node.js and the local [interest index](interest-index.json).

```sh
node scripts/find-print-handout.mjs "business with less math"
node scripts/find-print-handout.mjs "law and public policy"
node scripts/find-print-handout.mjs "modern history, sociology, human geography, environmental sustainability"
```

Return up to three sheet numbers, best fit first, with a short reason for each. If the best match is partial, give one number and say which interest is missing or has limited coursework. If there is no suitable printed example, say so. Omit admissions, logistics and personal details from the query. Keep substantive academic interests even if the index may have no match for them.

The lookup recognises common requests such as “less math” and “no statistics”. You can also pass `--less-math`, `--no-math`, `--less-statistics` or `--no-statistics` alongside the interest query. The “no” flags require zero courses in the named category. Other courses may still use quantitative methods. Add `--json` for structured results.

## What the index records

The index uses the 100 printed schedules, the catalogue's course-supported interest links and the fields in the [UCR course reference](../../data/reference/ucr_courses_enriched.xlsx). It checks both interests in a combination against the same catalogue entry for a schedule. It gives precedence to stronger curricular coverage and uses the printed title as a cue for emphasis.

The mathematics count includes Mathematics courses, Mathematical Methods, and Logic & Discrete Mathematics. The statistics count includes the named statistics courses and Econometrics. The lookup also counts courses in the Data Science field and the dedicated accounting or finance courses. Probability & Statistics counts in both mathematics and statistics.

The index records the PDF's Git blob SHA. If the print set changes, check the index against the actual printed titles, numbers and schedules before using it with that edition. Keep student queries out of repository files.
