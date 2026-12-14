# Using the WO-MA register

This release freezes the population as it appeared on 21 August 2026. Start with **Register** in [Admissions-Register.xlsx](Admissions-Register.xlsx). The [validation report](Validation.md) reconciles the counts and fingerprints. The Phase 1 independent review reconciled every original record.

## How to organise the work

The 831 initial review groups put a programme and its registered variants together for the first catalogue check. Of these groups, 655 contain one target and 176 contain a parent and one or more variants. The largest has 19 targets. Assign a group to one collector where practical. The collector can save a common source once and compare it with each track before leaving the website.

Keep three counts distinct. The register contains 1,549 provisional targets. They cover 1,686 groups of local offering labels, including 281 groups with a blank label, and 1,873 source rows. Each source row needs a documented disposition, including every mode, language, location and date combination. The catalogue determines how many distinct admissions routes require evidence. The export cannot establish that number.

For example, Maastricht International Business has one programme target, 18 local labels and 29 rows. The MA-32 pilot identifies one of those labels on two rows. A review of its full-time route leaves the part-time route and all other labels open. At Utrecht, two titles under MA-30 share one offer ID. Verify the dates and aliases before treating them as one admission route.

Use the [catalogue procedure](../operations/catalogue.md), [review groups](../operations/review_groups.csv) and [catalogue log](../operations/catalogue.csv) alongside a working copy. Preserve the frozen workbook. A new named track, provider, partner, route or replacement may require a new record in **Additions**. If it already has a baseline target, record the relationship to that target. Keep a dated reason and official locator for each link, split, exclusion, change or unresolved case. Count additions separately.

## Workbook fields

| Sheet | Unit and use |
| --- | --- |
| Register | One row per provisional investigation. `target_id` identifies the historical unit and provider. `review_group_id` is the parent target if linked, otherwise the target itself. The board is an identity check. The admitting office and rule sharing remain unverified. |
| Crosswalk | One row per WO-MA record with the first 42 original columns in source order after the derived fields. `source_record` starts at 1 after the header, before filtering. `first_line` and `last_line` count physical CSV lines including the header. Some records span several lines. |
| Listings | One row per target and exact local `EIGENNAAM`, including blank. Read the underlying rows for every difference. A label may be an alias, language, mode or track. |
| Pilot links | One historical identifier per row. The first 40 units come from `programmes.csv`. The last five come from the second production batch note. Check the actual scope of each pilot. `production_rows` counts conditions. |
| Scope links | One anchor for each historical ID plus more precise or competing locations for selected cases. A matching label narrows the search. It does not establish route coverage. |
| Transitions | Pairs to reconcile, with reasons and source pointers. Candidate succession, joint delivery and overlapping registrations require separate verification. Direction alone establishes no succession. |
| Additions | Empty in this release. Use the same columns in the working register. Identify both the newly discovered item and the target responsible for its review. |

**Stable keys.** A row ID uses the snapshot date and unfiltered data-record number. A target key uses `P` or `V`, the full unit identifier and the provider ID, with `UNK` for blank. Every unit in this snapshot belongs to exactly one board. The builder checks that assumption. A listing key prefixes the first 14 hexadecimal digits of SHA-256 of the UTF-8 target ID, a zero byte and the unchanged local label. A collision stops the build. Always retain the original identifiers when a provider, name or code changes. Link later findings through dated relationships. Use the row-level fields for joins because display lists can contain commas.

**Parent and code.** A variant links only when its nonblank `VARIANT_VAN` identifies exactly one `ERKENDEOPLEIDINGSCODE` under the same board. The parent and child study loads must agree here. A missing parent leaves the programme and parent link blank. The variant remains named in `track`. For programme rows `track` stays blank, even when **Listings** includes named specialisations. `rio_code` is a text copy of the recognised code or the recorded parent code. It stays empty when absent. Missing providers remain explicit, including the 32 Twente records. A blank neither justifies exclusion nor authorises substituting a board.

**Review signals.** Compare `listing_differences` with each row's `review_flags`. A flag for identical registered titles means that more than one unit under one board uses the title. `same_offer_rows` links repeated nonblank identifiers. `similar_rows` uses identical target, local and English labels, mode, language and location code. Missing dates, restrictions, names and programme sites remain visible in the source columns. The website field is only a lead. Partnership and scope checks search labels and selected descriptions. They can miss cooperating or foreign institutions, unregistered routes and specialist tracks. Even the supplied pilot records identify partners and track names absent from the registration fields.

**Time.** Compare 1 September 2027 with the registration and offering periods, first and last intake dates, and the linked parent's registration period. Starts are inclusive. Registration and offering ends are exclusive. A last intake on that date remains a possible intake. Earlier last intake, a later start or first intake, or an end on or before that date triggers a warning. A missing boundary supplies no positive evidence. `all flagged` and `mixed` count affected source rows within the target or listing. A future start relative to the 2026 freeze is also recorded even when it precedes the priority intake. Keep the actual dates for August entry, other intakes and neighbouring years.

## Reproduce the baseline

[WO-MA-2026-08-21.csv](WO-MA-2026-08-21.csv) contains all 1,873 WO-MA records in source order. The original DUO/RIO file dated 21 August 2026 had SHA-256 `b84a318ee723993c7f5401bac550601d52d187f70467be1c19c2d66e0a913810`. Its 6,919 rows include other levels. The level totals in the report are historical controls from that full file. No full export or external workbook is required to reproduce the register.

To recreate the projection from that exact CSV, read UTF-8 with optional BOM and standard CSV quoting. Record the one-based data record and its first and last physical lines before filtering. Keep NIVEAU equal to WO-MA. Copy the first 42 columns in order. Omit OMSCHRIJVING, which contains prose and contact details. Replace it with the lower-case SHA-256 of the UTF-8 description, blank if absent, and a partnership hint. The hint is yes when the description matches the partnership expression in build.py and blank otherwise. Write the header and rows using minimal CSV quoting, UTF-8 and LF. The supplied projection is pinned in build.py. The register excludes all internal pilot fields.

Run from the database directory with Python 3.10+ and openpyxl.

```sh
python -B population/build.py --check population/Admissions-Register.xlsx
python -B population/build.py --csv-only --out /tmp/wo-rerun
```

Choose a fresh output directory. Omit `--csv-only` for optional Excel generation with Node.js and `@oai/artifact-tool` available under CODEX_PRIMARY_RUNTIME_NODE_MODULES or population/node_modules. Checks and normal continuation need only Python and openpyxl. Keep the register frozen. Use the working tables to record decisions.

## Source boundaries

The [DUO dataset](https://onderwijsdata.duo.nl/datasets/ho_opleidingsoverzicht) describes current and planned publicly funded provision. The [DUO data specification](https://onderwijsdata.duo.nl/dataset/dc678e5d-2648-469b-a82e-c88e60d2df0b/resource/d4109133-8fd9-46f3-90d5-a97b61c77fe9/download/pvl-ho-opleidingsoverzicht-tbv-ho-keten-v1.0.pdf) of 22 July 2026 defines the date fields and identifiers on pages 8–10. The dated export has 43 columns. Preserve these even where a later specification differs. [DUO's list of degree levels](https://www.duo.nl/zakelijk/images/programma-van-eisen-hoger-onderwijs.pdf#page=130) distinguishes WO-MA and WO-PM.

The snapshot cannot enumerate all privately funded degrees, offerings launched later, unregistered specialisations or admission routes. Their number remains unknown. Review catalogues in both directions. Check each frozen row against the university, then check every relevant named offering in the university catalogue against the register. Keep jointly delivered degrees in scope even when a partner lacks a separate row. Record any wider gap separately so the frozen coverage figures remain interpretable.
