# What each field counts

The [current pilot](../../docs/Degree_Simulator_Six_Decisions_Assignment.md) offers [25 starting fields and combinations](starting-plans.md). The [ordinary Psychology start](focus.md#psychology-in-the-ordinary-chooser) now includes nine direct courses. The historical benchmark still uses the [same fictional psychology programme](../degree-simulator/original.json) as the first simulator. Its [academic rationale](../degree-simulator/academics.md) connects mental health across the lifespan to research methods, neuroscience and the body. Seven courses study psychology directly, including four at 300 level. A further 16 courses contribute methods, applications or context. Personal & Professional Development completes the programme.

## Evidence and scope

The [enriched course workbook](../../data/reference/ucr_courses_enriched.xlsx) from GitHub main opened successfully on 12 December 2026. Its Git blob is `22783315e6d5510522d16a72281859dd62a05294`. All 151 course codes are present in the [mapping](mapping.json). The key is `osiris`. The review used the course attributes and the available `profile`, `discipline`, `topics` and `methods` evidence. For the 22 courses without an enriched profile, the official `description2` supplies the content evidence. The browser shows the profile or that description alongside a short course-specific rationale.

The [compiler](build.py) checks the workbook blob, the exact 22 headers and the SHA-256 of the original plan. It reads `preq1` for formal prerequisites and counts only an explicit X in `2026h2`, `2027h1`, `2027h2`, `2028h1`, `2028h2` and `2029h1` as a planned offering. A different cohort or a change to the reference requires a new review. The evidence cannot establish timetable compatibility, available places or graduation.

The six groups follow the workbook departments. Students can choose any of the 25 subjects. Gateway courses can contribute to a subject. Neither GATE nor PPDE is a separate interest.

## How to read an allocation

- **Direct study** requires a central question, method or application in the field. The `direct` array lists the fields eligible to count that course. Its order carries no priority.
- **Supporting preparation** includes essential tools, related perspectives and complementary research. The `support` array records these contributions, including every formal prerequisite in a direct course’s chain that lacks direct eligibility in that field. Support contributes no direct count. The `why` entry describes what the student studies.
- **Shared courses** receive one allocation among the eligible selected subjects. The optimizer chooses it with the schedule. The seven original psychology courses retain their psychology allocation whenever present. A course outside the selected subjects still contributes its 7.5 EC. No course contributes credits twice.

Of 151 courses, 144 qualify for at least one field. Of those, 29 qualify for two and one qualifies for three. The 175 entries in the table therefore overlap. The table counts eligible courses before any decision date, formal prerequisite, semester limit or competition between fields applies.

| Field | Key | 100 | 200 | 300 | Main basis for direct study |
| --- | --- | ---: | ---: | ---: | --- |
| Business | BUSI | 2 | 3 | 4 | Firms, accounting, commercial law, markets, finance and strategy |
| Economics | ECON | 1 | 3 | 4 | Economic models, econometrics, policy and the behaviour of markets |
| Entrepreneurship | ENTR | 2 | 2 | 1 | Product development, venture creation, customers and digital strategy |
| Leadership | LEAD | 2 | 1 | 2 | Leading groups, public speaking, negotiation and behaviour at work |
| Artificial intelligence | ARIN | 1 | 3 | 3 | Agents, search, learning, recognition and the ethics of AI |
| Computer science | COMP | 1 | 3 | 3 | Programming, algorithms, systems, databases and robot control |
| Data science | DATA | 1 | 3 | 1 | Preparing, managing and analysing data, including predictive models |
| Mathematics | MATH | 1 | 4 | 2 | Proof, calculus, algebra, numerical methods, signals and probability |
| Delta challenges | DELT | 1 | 1 | 3 | Coastal infrastructure, water management, remediation and regional policy or research |
| Ecology | ECOL | 3 | 2 | 2 | Organisms, biodiversity, evolution, habitats and ecosystems |
| Environmental studies | ENVI | 4 | 4 | 3 | Earth systems, climate, water, hazards, geochemistry and spatial analysis |
| Sustainability | SUST | 3 | 1 | 6 | Resource use, adaptation, energy, food systems, governance and design |
| History | HIST | 2 | 2 | 3 | Historical change, interpretation of sources and historical research |
| Law | LAWJ | 2 | 3 | 3 | Legal reasoning, rights, institutions and public, private and commercial law |
| Philosophy | PHIL | 3 | 2 | 2 | Philosophical argument about mind, agency, ethics, rights and politics |
| Political science | POLI | 2 | 1 | 4 | Power, political thought, institutions, international relations and policy |
| Sociology | SOCI | 1 | 2 | 1 | Social theory, movements, institutions and social change |
| Biomedical science | BIOM | 2 | 1 | 4 | Human biology, disease, public health, immunity and drug action |
| Cognitive science | COGN | 1 | 1 | 2 | Nervous systems and mechanisms of perception, action, cognition and language |
| Life science | LIFE | 1 | 4 | 1 | Molecular and cellular biology, biochemistry, physiology, genetics and laboratory research |
| Psychology | PSYC | 2 | 2 | 5 | Behaviour, development, mental processes, disorders and intervention |
| Communication | COMM | 3 | 3 | 2 | Rhetoric, persuasion, misinformation, style and public communication |
| Cultural heritage | HEAM | 2 | 3 | 3 | Archaeology, art history, heritage interpretation and museums |
| Film and media | MEDI | 2 | 2 | 3 | Film form, media history, representation, adaptation and documentary production |
| Literature | LITR | 2 | 3 | 2 | Literary interpretation, narrative, style, adaptation and writing |

## Decisions that affect the outcome

**Psychology and related fields.** HCBGATE102 introduces psychological explanations of learning, personality and disorder. Its neural content prepares students for cognitive science. It counts only for psychology. The four COGN courses retain the first pilot’s neuroscience pool under the broader track name. HCBGATE101 and HCBLIFE311 can each contribute to life science or biomedical science. The first is already in semester 1. Its allocation can change with the selected subjects even though its place and academic content remain fixed.

**Research methods.** HCBPSYC211 and HCBPSYC313 develop experimental, statistical and evidence synthesis skills. GOSSOCI212 teaches qualitative inquiry. These three support the original programme without increasing field counts. BENGATE102 teaches general empirical methods and ENSGATE201 supplies physics, chemistry and materials knowledge. Both can unlock later work. Econometrics qualifies directly for economics because it addresses estimation of economic relationships. Everyday Dutch in MCCCOMM112 supports communication skills. These six supporting courses and ACCPPDE101 have no direct allocation.

**Business and behaviour.** BENLEAD211 and BENLEAD311 investigate emotions, motivation and group behaviour in leadership. Each can count for leadership or psychology. BENECON314 uses psychology to explain economic decisions, so it counts for economics. BENBUSI211 studies what AI does to firms and markets. It can count for business or economics. The course provides context for students interested in AI.

**Computing and AI.** Machine learning, computer vision and deep learning (DISDATA211, DISDATA212 and DISDATA311) qualify for both AI and data science. The combined pool therefore has nine distinct courses. Even with unlimited space the student could not allocate five to each field. DISARIN111 studies AI ethics and supplies no evidence of programming depth. DISARIN212 centres on mathematical proof. DISDATA312 uses programming and geometric models to control robots. DISCOMP212 studies databases as both computing systems and tools for managing data.

**Environment.** The first pilot grouped environmental science broadly. This pilot distinguishes ecology, Earth and environmental processes, sustainability and applied delta challenges. ENSDELT311 covers resource recovery and soil remediation, an applied part of the delta track. A specific regional case is explicit in the governance course ENSDELT312, which can count for delta challenges, sustainability or political science. ENSSUST113 studies how misinformation spreads and how to counter it. It contributes to communication.

**Society and culture.** GOSLAWJ111 examines both the legal protection of rights and philosophical arguments for them. MCCHEAM315 uses historical sources and archaeological evidence to investigate ancient democracy. MCCLITR311 examines literary adaptation through film form. A historical setting or the use of a video alone is insufficient to qualify a course for history or media study.

## What the original psychology student can still take

This section describes the retained benchmark for adding an interest. A [change of focus](model.md#changing-focus-and-finishing-an-exploration) can also bring in new complementary courses. The benchmark search includes the original 24 courses, courses eligible for direct study in a selected field, and their formal prerequisites recursively. A new course that contributes only preparation must unlock a course the student actually takes. This excludes unrelated electives and excludes MCCCOMM112 even with communication selected. The [preparation preferences](../../degree-lab/preparation.json) favour useful sequences among otherwise suitable plans, such as machine learning before deep learning. They neither add formal prerequisites nor open extra elective places.

The earliest decision comes after semester 1. Introduction to Economics and Research in a Sustainable Delta appear only in that completed semester. Spatial Planning appears only in semester 4 and requires ENSGATE201, which requires ENSGATE101. Starting after semester 1, the earliest available gateway sequence is semesters 3 and 4. A prerequisite must precede the course it unlocks. These three courses remain visible in the evidence but cannot enter a revised plan.

Cognitive science and sociology each have only four direct courses. Delta challenges has five on paper, but one is already out of reach. Each falls short of a five-course primary target even before competition for places. Other shortfalls can arise from the student’s mix of priorities, allocation of shared work and the preference for retaining original courses. A result below a target alone does not establish an absolute limit. The targets describe this experiment and confer no formal UCR qualification.
