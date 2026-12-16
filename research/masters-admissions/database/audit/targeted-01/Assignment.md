# Targeted verification after N004

Alexei authorised targeted verification and fresh independent review on 16 December 2026. This assignment applies only to the repair at ddd44f86da7ea5a5dc24d39e7246410c987b346d, with handover SHA-256 fde63cfa07ccc27b0483466d7cab1163be23bb87259b5e10b389e50a96a85b2f. Keep production_stop, the signed history and MA-56 exclusion intact. No N005 or expansion.

Work under research/masters-admissions/database. Follow AGENTS.md, Protocol.md, Operations.md, Dictionary.md, Nash.md and Repair.md. Use audit/targeted-01/ for new outputs. Cover MA-09, 14, 26, 31, 46–55 and 57–87. Check common provisions across all 45 groups. Start with individual access to CIS courses for MA-78 and MA-80. Check international coverage, certificates, preparation, remedies, exemption limits, prior failure and exceptions. Investigate both directions and each provider in Repair.md and any further providers found through independent enumeration. Preserve the MA-82 corrections. Distinguish the applicable year of preparation from entry in September 2027.

Use Astra 6.3 Ultra for both teams. Separate parallel searches for programme rules, shared conditions, host and course access, and missed branches. Freeze each inventory before exchanging findings. Keep independent source records, version and section, applicant predicates, decisions, A/B/C effects, and advice withheld. Reconcile the union including negative results. Require independent confirmation of A/B changes. Flag incomplete coverage and stop release on any missing investigation, mismatch or unresolved disagreement. Report feasibility and workload separately from academic findings.

Verify the starting commit and handover. Run these checks from the database directory with two fresh export paths.

~~~sh
python -B manage.py --test --export "$FIRST"
python -B manage.py --test --export "$SECOND"
diff -qr "$FIRST" "$SECOND"
python -B coverage_gate.py audit/targeted-01
~~~

The last command requires both collection/ and review/ in the working format described in Operations.md. Preserve partial evidence as such if coverage fails. Verify manifest hashes and GitHub blobs for each checkpoint. Publish only structured academic findings and citations. Keep clock readings and allowance private. Return the unresolved decisions and release assessment to Alexei. Stop after review.
