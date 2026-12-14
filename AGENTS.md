# Repository operating rules

## Public repository boundary

Follow [Master Specification §9](docs/UCR_Pathways_Master_Specification.md#9-public-curation-and-privacy). Use this repository by default for authorised public work. Never publish graduate data, including completed tracks or courses, individual student interests, personal records, confidential material, private links, credentials, or restricted third-party material. Inspect files and generated results before staging. Keep admissions evidence to structured public facts and citations. Never commit university page or document copies.

## GitHub destination and branch policy

- The canonical repository is `solmyr1980/ucr-pathways`.
- Work directly on the existing `main` branch. Do not create another branch or pull request unless the user explicitly requests one.
- Never force-push or rewrite published history.

## ChatGPT Work GitHub writes

- In ChatGPT Work, use the authenticated GitHub connector for repository writes. Do not first attempt an HTTPS `git push`; the execution environment does not provide GitHub HTTPS credentials.
- When the user says to push or upload work in this project without naming another destination, use `solmyr1980/ucr-pathways:main`.
- Immediately before writing, verify the current remote `main` SHA. Create one atomic commit on that parent and update `main` only as a fast-forward.
- After writing, verify that remote `main` points to the new commit and report the GitHub commit link.
- Use `scripts/github-publication.cjs` for Work commits. Read large shared files from a complete Git checkout verified against the fresh parent, transfer complete bytes programmatically, and verify Git blob SHAs. Follow the review protocol for durable repair checkpoints and Master Specification §12.1 for scheduled retries. Recoverable publication errors end the execution and keep its schedule enabled.

## Student record production

For requests to construct the next student record, follow the [Production Instructions](docs/UCR_Pathways_Production_Instructions.md#3-student-workflow) and use the [GitHub numbering procedure](docs/UCR_Pathways_Production_Instructions.md#34-student-record-numbering).

## Printed UCR programme lookup

When Alexei shares a prospective student's interests and asks which printed programme to hand out, use [the print-handout lookup](publication/print-handouts/README.md). Run `node scripts/find-print-handout.mjs "<academic interests>"` against the checked-in index. Reply with up to three printed sheet numbers, best fit first, and briefly explain any partial match. Use the existing index for each lookup.

## Master's admissions database

- Before working on the master's admissions database, read [the subproject instructions](research/masters-admissions/database/AGENTS.md). Follow the [Phase 2 assignment](research/masters-admissions/database/Phase_2_Assignment.md) and its authorisation limits. Keep admissions collection in that directory. Linking admissions to curricula, counselor comparisons or student records is a separate phase.

## Validation

- Run the relevant repository validators and tests before publishing changes.

## Active counselor audit authority

- Before every counselor review publication, read fresh `data/counselor/qc/comprehensive-reaudit.json`. When `activeAudit` is present, follow its register and case directory; earlier run state is historical.
- On 27 October 2026 the user superseded the 402-case continuation with a full 438-case restart. Old continuation workers/tasks must checkpoint and stop without further academic publication. Both old schedules are paused. Do not alter the new tasks from a superseded execution.
- New workers must check their active register and `systemicPause` again immediately before each write, preserve prior evidence, and count only newly verified reviews in this audit.
