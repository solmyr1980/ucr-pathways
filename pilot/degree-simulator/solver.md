# How the pilot chooses a plan

The solver works offline. Every run starts from the same [psychology plan](original.json) and the [reviewed subject mapping](mapping.json). For each new interest it considers the original courses, all direct courses in either interest and their formal prerequisites, including prerequisites of prerequisites. The result is optimal within this pool for this cohort and these rules. An omitted course, a different academic mapping or revised offerings could change the result.

## Feasible schedules

[solve.py](solve.py) checks the source workbook's Git blob and the frozen plan's checksum before generating options. It checks all six term headings from Fall 2026 to Spring 2029. Only an explicit X creates a choice for that term. A course can appear at most once, and its prerequisite must appear in an earlier term. Each term contains four courses at 7.5 EC each, giving 180 EC. The programme needs six or more 300-level courses overall and exactly one ACCPPDE101 in year one.

Each course and term combination has a binary selection variable. In completed terms only the four original courses are candidates. Those courses cannot recur later. The solver preserves the position of every course that stays in its term, so a completed term also retains its original order.

## Academic ranking

For each interest the solver counts all direct study, including completed courses. Supporting preparation and secondary overlaps add no credit to that count. The outcome comprises a depth score, the number of direct courses and the number of direct 300-level courses. The highest applicable score wins.

| Score | Label | Minimum direct study | Additional evidence |
| --- | --- | ---: | --- |
| 0 | None | 0 | No direct study |
| 1 | Explore | 1 | |
| 2 | Develop | 3 | One or more 200-level courses |
| 3 | Focus | 5 | At least one 300-level course and progression |
| 4 | Specialize | 7 | At least two 300-level courses and progression |

For progression, a direct 100- or 200-level course or a relevant gateway must precede at least one direct 300-level course. The gateway alternatives are BENGATE102 for psychology, HCBGATE102 for neuroscience, BENGATE101 or BENGATE102 for economics, DISGATE101 or DISGATE102 for AI and ENSGATE101 or ENSGATE201 for environmental science. Film and media and sociology rely on their own direct study. A gateway contributes to the course count only when [the academic mapping](academics.md) assigns it directly to that field. These labels describe the example. They are separate from formal UCR qualifications.

The solver maximizes each criterion in order. A later gain can never justify losing a higher priority.

- **One interest first.** Maximize depth, direct count and advanced count for the chosen primary interest. Then maximize those three measures in the same order for the other interest.
- **Equal weight.** Maximize the lower depth, the smaller direct count and the smaller advanced count, comparing each measure across the two interests. Then maximize the combined direct count. This fixes the absolute gap in course counts because the gap equals the total minus twice the smaller count. Resolve remaining ties by maximizing combined advanced study and then combined depth.

A goal expresses a preference. Keeping a useful psychology course can leave psychology larger than an already maximized new interest. Dropping that course to change the apparent winner would sacrifice study. The same schedule can therefore be optimal under different controls.

## Resolving ties

1. Retain the most original courses, including any moved to a different term.
2. Minimize gaps in advisory preparation, then maximize the number of interests with 200-level study. The list in `PREFER_BEFORE` identifies where earlier preparation improves academic sequencing. For example, programming before computer vision helps students work with Python. Each selected target without any of its listed preparations in a prior semester incurs one gap. These preferences never rule out a feasible schedule.
3. Keep as many retained courses as possible in their original terms. Where earlier preparation cannot fit, prefer concurrent preparation to its absence. Then retain as many of the two psychology methods courses as possible and minimize the sum of absolute semester shifts.
4. Sort remaining course choices by term, course level and code. Prefer inclusion at the first differing position. Fill vacated slots in level and code order. This makes ties reproducible even when the underlying optimizer could pick several solutions.

## Reproduction and status

From the repository root, run `python pilot/degree-simulator/solve.py`, followed by `python pilot/degree-simulator/verify.py --model-only`. The tested versions were Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and openpyxl 3.1.5. Use the repository's LF line endings for the frozen input.

The mixed-integer solver uses SciPy's HiGHS backend. Within each stage, integer weights put a higher priority ahead of the entire range of the remaining priorities. Each optimized criterion is fixed before the next stage. The final choice uses blocks of 18 binary decisions to bound coefficients. Every solve requires optimal status and a zero reported relative gap. The generator also checks the rounded integer assignments, bounds, constraint rows and objective. It stops before writing any schedules if a solve fails, times out or returns an unverified result. Such a failure cannot establish an academic limit.

On 12 December 2026, two builds with Python hash seeds 123 and 456 each returned all 90 optima. Both produced [solutions.json](solutions.json) with SHA-256 `7189cf7637e4f39a0532e32db3ab785ce74e6579661b711dafc2f573e7542555`. The 90 choices yielded 45 distinct schedules, including the original. See the [academic review](review.md) for the effects of timing, shared optima and remaining advisory trade-offs.
