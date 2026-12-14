# UCR Pathways — Master Specification and Decision Record

**Status:** Authoritative product specification

## Purpose and document boundary

This document contains the durable product, academic, content and architectural decisions for the UCR Pathways project.

It does **not** contain the detailed procedure for generating academic records, public-publication operations, implementation status, completed work, temporary problems, exact build commands or a running backlog.

Use the following sources of truth:

- **UCR Pathways Production Instructions** — academic generation, validation and record creation;
- **UCR Pathways Web and LinkedIn Workflow** — public curation, website and LinkedIn publication operations;
- the enriched UCR course database — UCR course evidence and availability;
- `data/registry/` — normalized counselor identity, production order, provenance and programme-interest discovery data;
- repository schemas and validators — executable data contracts and mechanical record checks;
- GitHub repository state, Actions and commit history — implementation state and build mechanics;
- **UCR Pathways Supporting Research Workflows** — programme-interest enrichment and synthetic-interest work only, not routine student/counselor academic production.

The Maintenance Concept owns incremental change assessment; the comprehensive review protocol owns review execution; the active audit register owns current scope, assignments, pauses and progress. Historical operating amendments do not override those current authorities.

A rule should be stated in the document that owns it rather than repeated across documents. A batch assignment may invoke authoritative instructions but must not redefine them.

---

# 1. Project identity and four-surface architecture

## 1.1 UCR Pathways is the internal project name

**UCR Pathways** remains the internal project name and the name of the GitHub repository.

It is **not** a user-facing product or sub-brand. Student-facing, counselor-facing and public interfaces must use UCR branding without displaying `UCR Pathways`, `Pathways` or equivalent project identifiers as a visible product identity.

Technical repository paths and internal identifiers may continue to contain `ucr-pathways` where changing them would add no user value.

## 1.2 Four user/public surfaces

The project supports four distinct surfaces that share academic comparison content but serve different purposes:

1. **Student app** — a personalized experience generated from an actual prospective student's submitted interests.
2. **Counselor app** — a deterministic searchable library of pre-produced comparisons, one per normalized counselor programme target in the current production scope.
3. **Public website** — a curated communication and showcase layer, not an exhaustive comparison database.
4. **LinkedIn** — an editorial distribution channel using selected approved comparisons and stories.

The website and LinkedIn are downstream communication surfaces. They do not regenerate academic content.

## 1.3 UCR Program Builder

The **UCR Program Builder** is a separate downstream experience in which a prospective student can build or modify a programme.

Canonical destination:

`https://program.ucr.nl/`

Do not imply that a displayed programme transfers automatically into the Program Builder unless that functionality has actually been implemented.

---

# 2. Core comparison model

The project should make curriculum choices and trade-offs visible rather than explain Liberal Arts and Sciences primarily in abstract language.

Every comparison contains:

1. exactly one `comparator` — one external Dutch bachelor programme; and
2. between **one and three UCR alternatives**.

The relationship between those elements differs by workflow:

- **Student records:** UCR programmes are generated directly from the student's submitted interests and academic interpretation. The external bachelor is selected as a useful point of comparison only after the UCR programme concepts have been established. It is not the generating reference point, and the first UCR programme is not defined as the closest match to that comparator. The UCR programmes are ordered as needed for clear presentation.
- **Counselor records:** the external bachelor is the explicit production target. The first UCR alternative is therefore the closest feasible UCR response to that target, with any additional alternatives constructed from valid target-specific evidence.

Any second or third UCR programme is an additional defensible response with a genuinely different organising logic; it may be narrower, thematic, question-led, application-led or otherwise differently organised, and it does not need to be broader than the preceding programme. Include it only when it represents another coherent, evidence-backed and substantively distinct way of pursuing the applicable field, interests, question or application at UCR.

There is **no requirement to reach three UCR alternatives**. Three is the maximum, not a quota. Do not manufacture additional interests, domains, questions or curricular differences merely to fill a fixed number of programme slots. One strong alternative is preferable to one strong alternative plus weak or redundant ones.

Concepts such as **closest match**, **related direction** and **question-led/thematic programme** remain useful analytical types in the contexts where they apply, but they are not mandatory programme roles and not every record must instantiate all three types. Comparator-relative closest-match logic applies to counselor production, not to student programme generation.

Neither the external bachelor nor UCR should be presented as inherently superior. Genuine strengths of the external programme and genuine limitations of UCR must remain visible.

## 2.1 Visible programme labels

Use ordinary, case-specific labels rather than internal taxonomy.

- comparator: **[Programme] at [Institution]**;
- student UCR programmes: descriptive titles that name the actual programme direction and the particular way it responds to the student's interests; do not label the first programme as a closest match to the external comparator or define later programmes as progressively broader versions of it;
- counselor first UCR alternative: normally **Closest match to [programme or field]** or another accurate case-specific label;
- counselor additional UCR alternatives: descriptive labels that state the actual direction, combination, question or application represented.

Do not expose internal implementation names such as `ucr-alternative`, `closest-match`, `related-direction` or `question-led` as user-facing product taxonomy unless a later design decision explicitly does so.

For every UCR alternative, distinguish the **generating concept** from the **visible programme label**. The concept records why the alternative was constructed. Assign the final visible label only after the complete UCR curriculum has been built and validated. The label must describe the actual curricular composition broadly enough that it does not present one strand as though it defined the whole programme.

The comparator heading or an adjacent clear source link should lead to the approved official programme/curriculum source.

---

# 3. Student app

## 3.1 Input and generation model

The student app is **organic and personalized**. It is generated from actual prospective-student input received through the approved intake route.

The standard question remains:

**“What are your interests?”**

The answer may contain disciplines, topics, questions, problems, practical interests, skills or phenomena in any combination.

**Academic scope is a hard requirement.** Preserve the original submission verbatim and store the academic interpretation separately. Use only stated academic interests supported by documented UCR course content in the interpretation, programme design, comparator selection and generated student-facing text. Keep other material only in the verbatim submission. Stop if no supported academic interest remains.

Weight supported interests according to the submission and course evidence. For a single interest, explore supported subfields, questions and neighbouring perspectives. For several, programmes may vary their emphasis or organisation. Include only defensible programmes and select the Dutch comparator after establishing the UCR programmes, as set out in Section 2.

## 3.2 Student app journey

The student experience should begin with a personalized welcome screen showing both:

> **You told us that…**
>
> [student's original wording]

and:

> **For us, this means that…**
>
> [concise academic interpretation]

The welcome screen should provide access to two views of the same approved personalized record:

- **Explore my UCR programme/programmes** — dynamically singular or plural, with semester-by-semester views of every included UCR programme in record order;
- **Compare with a Dutch bachelor** — the external comparator alongside the same one to three UCR programmes.

The interface must not promise a fixed number of UCR programmes. Its singular/plural wording must adapt to the record without adding a heading that states how many programmes were prepared.

In the programme view, every UCR programme displays its canonical programme concept immediately below its title and before its six-semester schedule. This concept is the sole source of the displayed description. It describes only what the scheduled courses teach, in general programme-level language.

On narrow screens, each programme schedule must provide a direct route back to the programme selector when the record contains more than one UCR programme. The comparison view must show one complete programme column at a time, with touch-swipe navigation and visible previous/next and position controls. Wider screens retain the full side-by-side comparison.

Student-app interface copy written within the application uses American spelling, apart from any deliberately retained call-to-action label. Text supplied by canonical records, the course database or other source data remains unchanged.

## 3.3 Student calls to action

Near the top of the student record, before the interest summary and substantive programme content, provide two distinct next steps where supported:

- **Speak to Admissions** — to the approved Admissions contact or booking route;
- **Build your own UCR program** — to the canonical UCR Program Builder destination, without implying that a displayed programme transfers automatically.

Exact Admissions destination is implementation/configuration data.

## 3.4 Student disclaimer

Each personalized programme option must display the approved disclaimer about the course offer at publication and possible changes before the student starts.

Use the following approved text:

> This app gives you an overview of the courses UCR offers at the time of publication. Because our curriculum keeps developing, the course offer does too: courses may be updated, new ones may be added, and others may be changed or removed. So use this app to explore the possibilities at UCR, but keep in mind that the exact course offer may look different by the time you start. No rights can be derived from the information in this app.

## 3.5 Student privacy and access

Names and unnecessary personal information remain outside academic pathway records.

Student-specific access codes or links must not expose private pathway records through a public code-to-record mapping. A student case is not automatically approved for public website or LinkedIn use.

GitHub contains no real student data. Completed records, access codes and code-to-record mappings belong in the ignored local `/private/` tree and the server-side shinyapps.io deployment bundle. Operators place completed records directly in `/private/student-records/`; the registration workflow validates and indexes new files before deployment. The public examples and their development codes remain tracked test fixtures and are not real student data.

The student app uses one cumulative private production dataset and one shinyapps.io application, `ucr-student`. Registering one or more completed student records adds one validated record and one new unique access mapping per student while preserving all existing records and codes. Registration does not deploy the app: operators may accumulate several batches locally and deploy the complete dataset once when ready. A student's code is generated once and remains stable across later registrations and redeployments. `student-access.json` remains the authoritative machine-readable index; the operator-facing private CSV is regenerated as a complete cumulative record-ID/code mapping after every registration. After a valid code is entered, the app renders only the corresponding record.

shinyapps.io is the approved deployment target for this private workflow. The local cumulative `/private/` dataset is the authoritative operational copy and requires secure institutional backup; backup design and automation remain outside the application repository.

---

# 4. Counselor app

## 4.1 Deterministic corpus and current production scope

The counselor app is **deterministic**, not a live personalization engine.

Produce one completed counselor record for every normalized target in the current production scope: either a fixed comparison or an explicit exception when no academically defensible comparison can be made. Both outcomes count as processed. A target is currently in scope only when `data/registry/programmes.csv` shows:

- `production_eligible=true`;
- nonblank `production_order`; and
- `programme_type=standard`.

Targets with `programme_type=joint-degree`, `double-bachelor` or `dual-degree-route` remain legitimate normalized registry targets but are temporarily excluded from comparison production until an approved presentation method exists. Do not change their permanent identity, lifecycle fields, institutions or normalization decisions merely to implement this presentation-scope exclusion.

The permanent production identity is `counselor_programme_id`. Source worksheet rows, offered-programme UUIDs, programme-unit codes, recognized-programme codes, language, mode and campus registrations are provenance/join information rather than independent counselor comparison identities.

Permanent counselor target IDs must be preserved across later registry refreshes. Production proceeds in `production_order` after applying the current scope filter; do not prioritize by UCR fit, popularity or marketing value.

## 4.2 Two discovery routes, one comparison library

The counselor may discover the same fixed comparison through either programme identity or student-facing interests associated with programmes in the programme-interest data.

The counselor interface and its discovery search operate in **English**. Every normalized counselor target must have a nonblank `display_name_en` in `data/registry/programmes.csv`; this is the user-facing programme name used for counselor display and programme-name search. `canonical_name` and aliases remain provenance/normalization data and must not be exposed or indexed merely to provide Dutch-language programme search. Teaching language remains separate metadata and may of course be Dutch.

Student-facing programme interests used for counselor discovery must likewise be in English.

Use one search experience where practical:

> **Search in English by programme or interest**

Double quotation marks require the enclosed words together, in order, in the English programme name or in a single listed interest. Each quoted phrase must match. Unquoted words continue to support broad discovery and rank the results.

Interest search is a discovery mechanism only. Entering an interest does not regenerate or personalize the selected comparison.

The teaching-language filter includes a multilingual listing under each of its registered languages.

## 4.3 Interest-search ranking

Use `interest_relationship` as the principal evidence distinction for deterministic search ranking:

1. direct programme interest;
2. stable study direction;
3. curricular topic;
4. illustrative or temporary topic;
5. outcome or individual trajectory.

Categories 1–2 form the conservative core; category 3 may broaden discovery; categories 4–5 should receive lower confidence/priority.

Where `target_mapping_status=inherited-across-split-targets`, the inherited interest record is provenance/general discovery evidence only. It is not target-specific academic evidence unless independently corroborated for that exact normalized target.

For counselor programme construction, programme-interest evidence is stricter than discovery search. All target-linked programme-interest rows must be assessed. `Direct programme interest` and `Stable study direction` rows may generate candidate directions; `Curricular topic` rows may support but not independently generate a direction; `Illustrative or temporary topic` and `Outcome or individual trajectory` rows remain discovery evidence and do not generate UCR alternatives. Eligible interests must be considered as evidence-backed substantive directions rather than selected ad hoc as isolated rows. Generator-eligible interests must not be placed in an omnibus residual category merely to prove that they were considered: each must either be substantively covered by the core/closest-match concept or belong to a genuinely coherent candidate direction.

## 4.4 Counselor alternatives and transparency

A counselor comparison contains the comparator plus one to three UCR alternatives under the common architecture in Section 2.

Use the same programme name, institution and teaching languages in search and on the detail page. Omit redundant degree prefixes while retaining meaningful distinctions. Show the academic year, any route needed to interpret the illustrated curriculum and the official source in the heading. Show each matching interest once.

Immediately before the table, give the counselor one short paragraph, usually 40–70 words. For multiple alternatives, begin “The first UCR option is the closest match.” For a single alternative, begin “The closest UCR option …”. When UCR itself is the reference, explain how the examples meet its requirements. Every table with a UCR option uses the same two reading sentences. “Courses in the same row cover related material without necessarily being equivalent. A blank cell means there is no close counterpart.” The responsive column controls belong to the table.

| Case | Introduction | Supplementary text |
|---|---|---|
| Ordinary | Use the common paragraph unless a material difference would otherwise be misunderstood. In that case, write a case-specific lead that explains the difference. | None by default. |
| Caution | Identify the particular difference in specialist study, practical training or professional preparation within the paragraph. | None by default. |
| Qualified | Name the assessed boundary and the consequential uncertainty in the paragraph. Give the documented external credits against the nominal total. Distinguish the credits displayed from the work actually assessed, including when all 180 EC are listed. | Link to one collapsed disclosure with the headings “What the comparison covers” and “What the comparison excludes”. Preserve the approved scope and explain each consequential uncertainty. |
| Exception or external-only | Use the distinct external-programme view below. | Show its applicable status, official source and verified external curriculum. |

Keep the detailed academic rationale, course notes, curriculum limitations and reviewed audience fields in the record. Editors read them together to decide what the reader needs before seeing the table. Their presence creates no section on a comparison page. Keep the Program Builder link after the table and any qualified scope disclosure.

When no defensible UCR closest match exists, retain the external programme and publish an exception in the same counselor record corpus. An exception remains searchable and opens a clear external-programme view without an empty UCR column. Use “No close UCR match” for an academic judgement, “Incomplete curriculum information” for insufficient evidence and “UCR comparison unavailable” for a withheld comparison. Identify a discontinued programme or track precisely. Retain the distinct pending assessment status when applicable. Begin with what students study. For an established no-match, describe related UCR study where supported, then explain the central difference with “The main gap is …”. For incomplete information, identify what remains unknown. A separate short paragraph can identify a distinct evidential qualification. Retain the status, institution, academic year and official source. Show the reviewed external curriculum directly, with a clear label when the curriculum is partial. Withhold the curriculum table when there are no verified components to display. Detailed verification evidence stays in the canonical record and review documentation. Existing comparison records without `recordStatus` mean `comparison`; new exception records use `recordStatus: "exception"`. No separate exception register or registry status is needed. The Production Instructions govern the detailed exception decisions and evidence.

The external programme and valid target-specific programme-interest evidence establish the evidence boundary. They may justify neighbouring directions or broader questions, but they do not justify assuming that an imagined student has unrelated additional interests.

The interface must explain that comparisons are pre-produced at normalized target level, interest search does not personalize them, and UCR programmes are illustrative feasible compositions rather than official tracks or guaranteed future schedules. It should not imply that every comparison contains the same number of UCR alternatives.

Counselor presentation decisions are reversible and separate from academic production status. A case may show its full comparison, state a material limitation in its introduction, or show only the external programme while retaining the complete UCR comparison internally. Withholding a comparison from presentation never changes its canonical academic decision, provenance, validation status or accumulated research. Presentation-specific settings live outside the academic records and default to the full comparison; the counselor app and deployment must apply them consistently. The initial historical baseline marks comparisons retained from original production as normal, comparisons created by later reassessment of pending or no-match cases as caution, and remaining exceptions as external-only. This is a transparent review-provenance classification, not an academic quality score; individual presentation decisions may subsequently change without altering the academic record.

---

# 5. Durable academic comparison principles

Detailed execution belongs exclusively to the **Production Instructions**. The durable principles are:

Qualified counselor comparisons may present a clearly bounded academic claim when external verification remains incomplete. They retain the academic and full UCR feasibility thresholds. A confirmed-academic-core view identifies assessed and excluded required study prominently; it never represents unknown requirements as open electives or complete degree training. Robust no-matches may rely on verified defining external substance when missing details cannot reverse the substantive shortfall. Ordinary verified comparisons retain their complete-pathway default. Production Instructions §2.1A owns acceptance evidence and gates; top-level status and presentation visibility remain separate.

## 5.1 External programme fairness

Reconstruct comparators from current official university evidence. Represent compulsory, restricted-choice, route/specialization, open-elective, methods/research, thesis/capstone and EC structure fairly. Where choices must be instantiated, use one coherent valid pathway.

When a generic programme target contains several formal routes and one route must be instantiated, select the route that best represents the programme's broad academic identity. If no route is clearly more representative, use the least specialized or most general route available under the official curriculum. Never choose a route because it happens to improve the apparent UCR match. Preserve the selected route and the basis for the choice in the academic record when it materially shapes the comparator.

Never present optional material as compulsory, combine mutually exclusive choices, invent components, violate programme rules, deliberately choose weak options to favour UCR, or make the external programme artificially narrow.

## 5.2 UCR feasibility

Use `data/reference/ucr_courses_enriched.xlsx` as the single authoritative Pathways course reference for course content, prerequisites and planned semester availability. The cumulative course-outline database is a separate upstream evidence source; it does not replace the merged Pathways reference.

Each included UCR programme must contain exactly 24 unique courses, four courses in each of six semesters, at least six 300-level courses, and Personal & Professional Development during Year 1. Prerequisites must precede dependent courses and every course must be available in its assigned semester.

For course sequencing, formal prerequisites and planned semester availability are hard constraints. Other progression signals in the course evidence, such as language that a course builds on or assumes earlier study, are advisory. Prefer to place relevant foundational study before advanced work that clearly builds on it when the formal constraints and programme concept allow, but do not reject or rebuild an otherwise valid programme merely because another academically reasonable sequence might be preferable. This reflects UCR's open curriculum: where no formal prerequisite exists, alternative sequencing is permitted within the remaining formal constraints.

Do not invent additional cluster, unit, concentration, breadth or disciplinary-distribution requirements. Validate mechanical feasibility against the enriched database.

## 5.3 Alternative-selection integrity

For a student record, construct the first UCR programme directly from the student's interpreted interests, without using the external comparator as its generating reference. For a counselor record, construct the closest feasible UCR alternative to the external target first. In both workflows, consider additional alternatives sequentially and include another only when it passes all four tests:

1. **evidence** — its organising basis is supported by the applicable evidence boundary;
2. **coherence** — it is a coherent programme concept rather than an assortment of attractive courses;
3. **distinctness** — it represents a substantively different educational choice rather than cosmetic reshuffling;
4. **feasibility** — it can be built as a valid UCR programme under Section 5.2.

Stop when the next alternative cannot pass these tests. Do not skip a failed second alternative in order to manufacture a third. Record-level production rules must make the stopping decision auditable.

## 5.4 Comparison integrity

Construct and validate the comparator and every included UCR programme before designing comparison blocks. Use actual content rather than titles alone and preserve actual EC weights.

The ordinary academic comparison is a **lossless 180-EC representation of each completed programme**, organised into meaningful substantive blocks. An explicitly qualified counselor external view is lossless within its accepted verified boundary, with unassessed requirements stated separately. Every included UCR course must appear exactly once in the comparison, including Personal & Professional Development. The external programme must likewise account for its complete 180 EC under the ordinary verified route; the explicit bounded counselor route instead preserves every component in its accepted verified scope and identifies unassessed requirements separately; genuine open-elective, profiling or restricted-choice space must be represented explicitly rather than disappearing from the comparison.

In addition to that 180-EC academic representation, every UCR alternative must display one standardized comparison-only opportunity: **Optional independent research — 15 EC**. This element is not one of the 24 scheduled UCR courses, is not included in the six-semester schedule, and does not count toward the displayed programme's 180 EC. Where the comparator contains an identifiable bachelor thesis, capstone, research project or equivalent independent-research component, show the UCR optional-research element in parallel with that comparator component. Where the comparator contains no such component, place the optional-research element in the same substantive block as Personal & Professional Development. The enriched UCR course database must not contain this comparison-only element.

In the counselor table, label the credits for optional independent research “15 EC outside the scheduled 180 EC” once per UCR column. Group theses, optional independent research and open minor or elective space in a closing section by default. Move whole rows with their reviewed counterparts. Keep discipline-specific projects in their subject block where the pairing is clearer there, and retain explicit assessed or excluded boundaries. Section headings describe their displayed rows. Use sentence case and “and” in editorial headings and UCR option titles. Preserve official names and acronyms. On qualified pages, move listed requirements with no assessment of individual correspondence to a final “Outside the comparison” section. Mark those UCR cells “Not assessed”. A blank in the assessed section retains its usual meaning. Show English titles for external courses with access to the university’s original wording. Preserve the UCR course titles, codes and credits.

Blocks classify and align programme components; they do not replace them with selective summaries. Preserve meaningful blank cells and structural differences, and do not force row-by-row symmetry, equal block sizes, identical credit allocations or one-to-one course equivalence. The number and size of blocks should follow the curricula rather than a fixed template. Do not use numerical depth/breadth scores.

Within one comparison, **exact UCR course identity is the only basis for sharing a UCR comparison row**. A UCR course code has one canonical row and one canonical block. Every included UCR alternative containing that exact code populates that row; alternatives not containing it remain blank. Different UCR course codes occupy different rows even when their content is closely related. This identity rule does not require symmetry between different courses or between UCR and the external comparator.

After the canonical UCR rows are fixed, place each external comparator component independently according to a **meaningful curricular relationship**. Co-location in a row does not assert full equivalence: a UCR course may align when it directly addresses an important and identifiable part of the comparator component's subject, disciplinary method or specific educational function, even if it does not reproduce the component's full scope, level or disciplinary framing. For a broad integrated comparator component that cannot defensibly be divided into separately credited elements, alignment with the strongest directly relevant UCR course is acceptable when the relationship independently meets this standard and the rationale makes the difference in scope clear. Being the strongest available course is not by itself sufficient. Preserve a blank where the relationship is merely contextual, incidental, generally useful background, based mainly on title similarity or grounded only in a generic transferable method or function.

Detailed block construction, stable component references and anti-template checks belong to the Production Instructions and executable validators.

---

# 6. Explanatory notes and canonical records

Explanatory notes should use reusable semantic templates defined in the Production Instructions and appear only when needed to prevent a material misunderstanding. Each representation must communicate a material limitation accurately. Counselor comparisons express it in the introduction under §4.4. Comparison cells ordinarily show the course or component name and its EC value. Keep individual alignment rationales, including counselor `audience.cellNotes`, in the academic record. State material qualifications at programme or comparison level and retain course-description links where available.

Create one canonical structured comparison record before rendering any surface. The record must identify its origin (`student` or `counselor`) and preserve the comparator identity, between one and three ordered UCR alternative identities, complete UCR schedules, the complete reconstructed comparator curriculum (or the explicitly accepted counselor verified boundary), comparator evidence, lossless comparison structure, deliberate gaps, credits, validation status and source/verification metadata.

Student-origin records additionally preserve the original interest statement and academic interpretation.

Counselor-origin records additionally preserve the permanent `counselor_programme_id`, normalized provenance required to audit the target and connect it to programme-interest discovery, the evidence/rationale supporting each included UCR alternative and the decision to stop before three where applicable, and enough course-level traceability to audit why every non-PPD UCR course belongs to its generating concept. Under the current counselor contract, the stable record `id` equals the same permanent `counselor_programme_id`.

Counselor production uses a two-stage record architecture. ChatGPT makes and records the academic decisions explicitly in a compact decision file. A deterministic compiler then adds only mechanically derivable registry, programme-interest, schedule and comparison scaffolding. Existing validators must pass before GitHub Actions publishes the canonical comparison. The compiler must not select courses, schedule them, define alternatives, name programmes, assign substantive blocks or decide comparator matches. A failed compilation or validation produces no canonical comparison, and production never overwrites a completed canonical record.

The active counselor decision contract is `decisionSchemaVersion: "2.0"`; compiled canonical counselor records remain `schemaVersion: "2.0"`. Decision schema v2 uses compact source tokens, programme-interest row references, tuple-form verified course facts, explicit semester groups, shared course-to-basis traceability with explicit overrides, and compact block-row assignments. The v1 compiler and regression fixtures remain available only as a temporary fallback and regression reference until v2 has succeeded on a new production target.

Canonical records contain semantic content, not renderer coordinates, CSS or page geometry. Renderers may ignore fields they do not need, but they must not reinterpret or invent programme facts.

User-facing explanations and internal research documentation serve different purposes. Preserve source investigations, cohort reconciliation, validation reasoning and technical evidence internally. Display only clear, academically accurate explanations relevant to prospective students and counselors, including material limitations. A field's presence in the canonical record does not by itself make it suitable for display. Review the rendered experience separately from academic and technical validity.

Counselor records may carry an explicit, progressively reviewed `audience` object through the existing decision → canonical record → renderer pipeline. It supplies a programme description, comparison/status explanation, clean curriculum year and route labels, and an explicit complete/partial/unresolved curriculum status. The curriculum declaration identifies independently verified components by stable ID and records missing requirements. No-comparison pages use the declaration to communicate material verification limits. Actual comparisons display their verified scope under the applicable complete or qualified standard. A curriculum's numerical total alone does not establish its verification status.

Counselor renderers allow only ordinary canonical academic facts and explicitly reviewed audience prose. Internal exception reasons/context, source investigations, unrestricted year/route text, component/cell notes and presentation-override messages have no narrative display fallback. The canonical concepts, notes and audience selections remain evidence for the reviewed paragraph under §4.4. Comparison pages read that paragraph from the presentation policy. Exception pages use the reviewed description and status explanation. Records awaiting audience review use neutral status-specific explanations, clear qualification limits and official-source links. Presentation modes continue to control visibility independently of academic status.

On narrow counselor screens, preserve the full comparison table and its row relationships in horizontally navigable, readable-width columns. Provide previous/next and programme-selection controls, the current column name and position, visible block titles and a route back to the comparison overview. Preserve partial correspondences and deliberate blank cells; scrolling between columns does not assert course equivalence. Wider screens retain the side-by-side table.

Course modals use the existing shared course-description cache. A reviewed correction records the selected enriched-workbook field and version, text hashes and review basis. Select or edit coherent audience-ready prose after reading the evidence; do not automatically promote profiles, topic lists or internal metadata into descriptions. Genuinely absent descriptions receive a readable neutral fallback.

Course-evidence provenance and its strength or limitations are internal production and review information. Do not display outline-versus-description classifications, evidence-quality labels, confidence indicators, extraction notes, hashes or source-review explanations in either Shiny app, the public website or other customer-facing outputs. Use these distinctions internally to keep academic claims accurate and proportionate; they are not interface content.

When a comprehensive counselor re-audit is authorised, each case proceeds through review, necessary correction or reconstruction, reassessment of affected downstream decisions, source-first final verification and final disposition as one integrated process. Preserve all independently verified work. Case approval requires implemented and verified corrections, source-based academic verification, mechanical validity and substantive review of every reader-facing field and selected course description. Case review does not require launching Shiny or repeating desktop/mobile tests. App/renderer changes require the applicable runtime regressions; final release requires representative actual rendering. Genuinely unavailable academic evidence remains explicit and cannot support unsupported case approval. Case approval does not authorise final release or deployment. The Production Instructions and review protocol govern execution; one final corpus release check does not create a second comprehensive academic re-audit.

---

# 7. Public website

The public website is a **curated communication and showcase layer**, not the exhaustive counselor database and not the private student app.

It should:

- use UCR branding without visible Pathways branding;
- present a deliberately selected set of examples or stories;
- explain programme possibilities through concrete comparisons rather than an exhaustive catalogue;
- provide clear routes toward the student experience, counselor tool and Program Builder where appropriate.

Most public examples will normally be selected from approved counselor comparisons because they are stable and privacy-safe. A student-origin case may be used only after explicit public-use approval and removal of identifying information.

Programme-specific content must come from approved structured publication records rather than being hardcoded into the renderer. A public example retains the same comparator plus one-to-three-UCR-alternative architecture as its approved source record; public presentation must not invent extra alternatives to fill a layout.

## 7.1 Interest-led public pilot

The direct-link study-options pilot starts with a prospective student's interests. It presents selected, validated six-semester UCR curricula. Dutch bachelor targets connect counselor interests to UCR schedules during preparation. The public pages and browser index contain only UCR study options. Only approved postgraduate programme–institution pairs and employer names from the reviewed related-track alumni shortlists may accompany a curriculum. The pilot stays outside the main navigation during review. Replacing the homepage or expanding to the full catalogue requires a separate decision.

## 7.2 Degree Lab

[Degree Lab](Degree_Simulator_Six_Decisions_Assignment.md) is a separate, unlinked pilot for exploring illustrative UCR degrees. It supports focus, a change of focus, combining interests, open exploration and a curated question. Students can try choices locally without creating a record. Every complete degree must meet the same course evidence and feasibility rules as other UCR schedules. Target counts and illustrative choices carry no official standing.

Only already approved, non-identifying alumni examples may appear with a complete plan. Match them to coursework independently of any comparison title. New material requires explicit public-use approval. Keep the original simulator and study-options pilot separate.

---

# 8. LinkedIn

LinkedIn is an editorial distribution channel, not a separate academic source.

Use selected approved publication records from the counselor corpus or an explicitly approved privacy-safe student case. When website and LinkedIn present the same case, both should consume the same approved public programme content.

Editorial framing belongs in LinkedIn commentary rather than in a second hand-edited academic-content copy. LinkedIn may omit the comparator page as an editorial presentation choice, but it must not add, remove or substitute UCR alternatives relative to the approved public record.

Existing editorial scenarios may continue, including:

- the degree that does not exist;
- what do you have to give up?;
- start with the question;
- same interest, surprisingly different programmes;
- findings from the Dutch bachelor market.

Publication remains human-controlled unless a later decision explicitly changes that rule.

---

# 9. Public curation and privacy

## 9.1 Repository boundary · 14 December 2026

Use the existing public repository by default for approved project work, including instructions, reusable code, structured public facts, sources and quality checks. Publication to GitHub does not grant permission to publish a case in an application, on the website or on social media.

Keep these materials out of GitHub, including history, issues, logs, test fixtures and generated files.

- All real student and prospective student interests, interpretations and records. Keep the **entire graduate dataset** private, including completed tracks, individual courses, curricula, destinations and linkages. Removing names or replacing identifiers does not release any part of these records.
- Confidential institutional material and unapproved internal analyses. Project uploads remain private unless specifically cleared for a public purpose. Prefer independently reproducible public inputs.
- Credentials, private access links and mappings, personal contact data, and third-party material unsuitable for redistribution.

For admissions, publish only structured facts from public sources, concise factual paraphrases, public URLs, precise locators, version history and review metadata. Do not retain copies of university pages, PDFs, screenshots or attachments in the repository. If a necessary detail cannot be represented safely, record the gap and its effect without disclosing the material.

## 9.2 Publication of examples

Neither the student app nor the counselor app automatically publishes a case.

A comparison becomes public only after substantive human review, explicit approval for public use, and creation of a publication-safe record conforming to the current repository contract.

Do not maintain separate hand-edited programme-content copies for website and LinkedIn.

---

# 10. Optional event/PDF outputs

Existing Open Day and other PDF renderers may continue to use canonical academic records where useful. They are output formats, not separate academic products, and must not force separate programme-content copies or a fixed number of UCR alternatives.

---

# 11. Visual identity

All user-facing surfaces should follow the settled UCR visual identity.

Approved palette:

- Heritage Plum: `#491E34`
- Foundation White: `#F8F5EE`
- Academic Black: `#2E2D2D`
- Thoughtful Grey: `#5C606B`
- Reflective Lilac: `#D0B7D0`
- Clarity Blue: `#C8DFE6`
- Open Yellow: `#FFE1A4`
- Grounded Green: `#4A6857`

Use **IvyMode** for display headings and **Inter** for body text in the configured UCR rendering environment.

Use colour primarily for identity, navigation and orientation rather than as the main substantive classification of courses. Use the UCR logo without redundant institutional naming beside it. Keep text readable against its actual background, including link, visited, hover, selected and keyboard-focus states, and check narrow screens and enlarged text.

If required brand fonts are unavailable, treat that as a rendering limitation to fix or report rather than silently inventing a different visual identity.

---

# 12. Document ownership and implementation boundary

Maintain three **authoritative** project documents:

1. **Master Specification** — durable product, academic, content and architectural decisions.
2. **Production Instructions** — the single authoritative procedure for academic generation, validation and record creation for student and counselor workflows.
3. **Web and LinkedIn Workflow** — operational public curation, website and LinkedIn publication workflow.

Maintain **UCR Pathways Supporting Research Workflows** as a supporting reference for programme-interest enrichment and synthetic-interest work. It is not part of the routine context for student or counselor comparison production.

`Counselor_Batch_Assignment.md` is an execution wrapper. It selects and runs a batch under the Production Instructions; it must not duplicate or redefine academic methodology.

Exact schema fields, storage paths, search implementation and deployment commands belong to repository implementation unless a durable architectural decision explicitly promotes them into this specification. For the private student workflow, Section 3.5 records the current durable hosting decision: the approved architecture is the server-side Shiny app on shinyapps.io under the fixed application name `ucr-student`. Shinylive is not an approved private-data deployment architecture.

## 12.1 Human handoff for tool limitations

When a required repository or file operation cannot be completed safely and directly with the available tools, ChatGPT must not keep improvising increasingly fragile workarounds. It must stop and request the smallest specific human action needed to unblock the workflow.

Human escalation is mandatory when any of the following applies:

- an exact file must be preserved but the available tools cannot reliably download, edit or upload it without reconstruction risk;
- the operation would require reconstructing a large or complex file from partial responses;
- an integrity, hash or equivalent validation check fails;
- the required repository action is unavailable through the active connector or toolset;
- two reasonable attempts at the same repository or file operation fail, subject to the scheduled-work exception below; or
- a short human action would materially reduce the risk or complexity compared with continued automated workaround attempts.

The first integrity failure is a mandatory stop-and-escalate point for the affected write. Outside scheduled work, the second failed attempt at the same operation also requires escalation.

For scheduled work, two recoverable technical failures end the current execution after a durable checkpoint and a clear report. Keep the existing schedule enabled and resume the same unfinished case on its next run, with fresh inputs and a verified publication procedure. A timeout, incomplete response, response-format error or local parsing exception does not establish corrupted repository data. After three consecutive executions fail to publish the same case, escalate with the exact errors and durable repair location. Continue safe recovery checks on the existing schedule while escalation is outstanding. Reset that counter after verified publication. Technical retries do not count as unsuccessful academic source retrieval or grant case approval.

Disable a scheduled task only on explicit user instruction, exhaustion of its authorised assignment and revisits, or an evidenced systemic integrity or safety problem that makes further execution unsafe. Record and report the exact reason immediately. A recoverable publication failure alone does not authorise disabling the task. Preserve a user-requested hold until the user lifts it.

A handoff request must state exactly:

1. what ChatGPT cannot safely complete;
2. why continuing automatically is risky;
3. the minimum action the user needs to perform; and
4. what ChatGPT will verify and continue doing after the handoff.

After the user completes the requested action, ChatGPT must verify the resulting repository or file state before continuing.

If wording conflicts across layers, resolve it according to ownership: this Master governs durable product decisions; Production Instructions govern academic generation; Web and LinkedIn Workflow governs public publication; schemas/validators govern executable data contracts; batch assignments cannot override those sources unless the user explicitly changes the underlying decision.

Do not use authoritative documents to record successful or failed runs, temporary bugs, deployment status or routine next steps.
