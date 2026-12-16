# Reconciliation and readiness after N004

Alexei authorised this one-off investigation and independent review on 16 December 2026 at e4f6bd9df70ef24e5cd8c2be0c9d3220f647f26a. Work directly in this folder and in the national export and its documentation. Keep production stopped. Preserve the signed history, the original audit, all 45 reviewed groups and the MA-56 exclusion. No new batch, blind audit, personal data or institutional contact.

The [roster](roster.csv) identifies every outstanding observation, earlier comparison, partial or missed recovery and provisional finding. Number comparison rows from one in their original files under [targeted-01](../targeted-01/). L covers local and shared provisions, B covers Tilburg business partners and M covers the remaining partners, including MA-77, Cologne, ESST and the Maastricht feeders. For each area request separate Astra 6.3 Ultra investigators and reviewers. Work independently on the same historical baseline. Freeze each role’s inventory before comparing new findings. Record launch settings only where evidenced. The coordinator reconciles and integrates verified changes.

Follow the [protocol](../../Protocol.md) and [operating procedure](../../Operations.md). Compare published predicates to actual rule applications. Distinguish additions, interpretation errors, supporting evidence, duplicates and material outside scope. Keep uncertain applications separate. Check every proposed change against official evidence on both sides. Retain the provider, direction, level, version, affected decision, limiting case and exact recheck needed. Report open disagreements and missing coverage explicitly. Publish structured academic evidence only. Keep the private clocks and account readings out of GitHub.

From the database directory run the following checks, using fresh output directories. Verify the starting handover SHA-256 fde63cfa07ccc27b0483466d7cab1163be23bb87259b5e10b389e50a96a85b2f, sources and remote blobs. Test the original coverage assessment against the starting export, then recheck the resulting coverage and changed advice separately. A failed gate blocks release. Report workload, limitations, method changes and a decision on readiness. Stop for Alexei’s decision.

~~~sh
python -B manage.py --test --export "$FIRST"
python -B manage.py --test --export "$SECOND"
diff -qr "$FIRST" "$SECOND"
python -B audit/reconciliation-01/check.py "$FIRST" "$WORK"
python -B coverage_gate.py "$WORK"
~~~
