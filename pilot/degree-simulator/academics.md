# Academic basis of the pilot

## A fixed starting point

The fictional student wants to understand mental health across the lifespan. How do social relationships, development and the body affect illness and recovery? [The original plan](original.json) puts the study of behaviour at the centre and connects it to clinical questions, research methods and relevant neuroscience.

- **Year 1** introduces brain and behaviour, cell biology, data analysis and academic writing. Social Psychology and Psychopathology give the student two ways of studying behaviour. Neurobiology and Philosophy of Mind address the relationship between the brain and experience.
- **Year 2** develops experimental and statistical methods alongside interviews and observation. Human Physiology and Epidemiology & Public Health connect individual responses to patterns of illness. Perception & Action, developmental psychology and philosophical work on agency and ethics prepare the student to ask how people experience and make decisions about care.
- **Year 3** connects health psychology, prevention and persuasion to the study of medication and disease. Clinical assessment follows psychopathology. Evidence synthesis follows experimental methods. Philosophy of Emotion gives the student a way to examine different explanations of fear and grief.

The only gateway courses are HCBGATE102 for psychology and cognition, and HCBGATE101 for the physiology, pharmacology and disease sequence. Data preparation in R supports later behavioural research. The plan includes no programming, mathematical methods, business or sustainability gateway. Personal & Professional Development fills one first-year place.

On 12 December 2026 the original passed the repository feasibility validator as a six-term, 180 EC fixture before the transition search began. Its frozen SHA-256 is `b66c46b6d5055206d7c5a0497aaa059b74a1970e39a88be872c880a635ca0bab`. It has seven direct psychology courses, four of them advanced, and two direct neuroscience courses. Ten courses across the whole plan are at 300 level.

## Evidence and allocation

The [course reference](../../data/reference/ucr_courses_enriched.xlsx) on GitHub main opened successfully. Its Git blob is `22783315e6d5510522d16a72281859dd62a05294`. All six columns from 2026h2 through 2029h1 are present. Only an explicit X counts as a planned offering. The reference establishes neither seat availability nor timetable compatibility.

Join [the mapping](mapping.json) to the reference by `osiris`. For each course, read the subject matter and research activities in `profile`, `discipline`, `topics` and `methods` alongside the official attributes. Ten mapped courses lack an enriched profile and use `description2` alone. These are HCBCOGN212, HCBCOGN312, GOSSOCI215, BENECON312, BENECON314, DISARIN312, ENSENVI112, ENSENVI213, ENSENVI312 and ENSSUST315.

Each row names one primary subject in `direct` or leaves it null. A course counts when its main questions, methods or applications directly address that subject. The `overlap` list marks another substantive contribution. The `supports` list identifies useful preparation or a complementary role. Neither list adds to the direct count. The `why` text describes each course’s contribution to the plan, including how the student can use what they learn. Each course contributes 7.5 EC once, even when both interests draw on it. Personal & Professional Development contributes credits only.

The table describes the reviewed pool before timing, prerequisites and competition for places in each semester restrict the choices. Courses outside this pool contribute no direct credit in this pilot.

| Interest | 100 level | 200 level | 300 level | Basis for inclusion |
| --- | ---: | ---: | ---: | --- |
| Psychology | 2 | 2 | 5 | Behaviour, mental processes, development, disorders, assessment and interventions. Two leadership courses centre on psychological research into emotions and behaviour at work. |
| Neuroscience | 1 | 1 | 2 | Nervous systems and the neural mechanisms of perception, language and cognition. |
| Sociology | 1 | 2 | 1 | Sociological theory and its application to movements, institutions and civil society. |
| Economics | 1 | 3 | 4 | Economic models, econometric estimation and applications to policy, financial systems, technology and decision-making. |
| Artificial intelligence | 1 | 3 | 3 | Agents, search, learning and recognition, plus one explicit course on AI ethics. |
| Environmental science | 8 | 5 | 6 | Earth systems, ecology, environmental measurement and the effects of human interventions. |
| Film and media | 2 | 2 | 3 | Moving images, media technologies, representation, adaptation and documentary production. |

### Decisions at the boundaries

- **Psychology and neuroscience.** HCBGATE102 introduces learning, personality, social influence, disorders and treatment. It counts towards psychology throughout, including after a switch. Its neural signalling, anatomy and imaging content remains visible as overlap. HCBCOGN212, 311 and 312 count towards neuroscience because the brain mechanisms are central. Their psychological content remains visible too. Pharmacology includes psychoactive drugs within a broader study of drug action. Physiology covers multiple organ systems. Both support the student's understanding of the brain without adding direct neuroscience courses.
- **Methods and applications.** HCBPSYC211 and 313 teach research methods across behavioural and health questions. GOSSOCI212 teaches qualitative inquiry across social research. All three support study without adding to subject depth. BENECON312 develops methods specifically for estimating economic relationships. HCBPSYC315 directly examines psychosocial pathways and prevention in adolescence. Persuasion, negotiation, personal leadership and marketing use psychological ideas to pursue other objectives. GOSPOLI313 draws on sociology alongside law, history and politics to explain conflict. It does not add to the sociology count.
- **Economics.** BENBUSI211 examines labour markets, productivity, market structure and inequality. BENBUSI312 covers monetary policy, money creation and financial crises. Both study economic outcomes directly. BENENTR312 uses trade theory and foreign exchange to inform international business strategy and market entry, so it falls outside this allocation. BENECON314 uses psychology to investigate economic decisions and carries a psychology overlap.
- **AI.** DISARIN111 directly evaluates AI systems and their ethical implications, with a psychology project. It provides no evidence of programming depth. DISDATA212 includes object classification and evaluation on unseen images. General computing, logic, data preparation and mathematics supply tools. DISDATA312 centres on robot kinematics and manipulation. BENBUSI211 studies the effects of AI on firms and economies. None of those latter courses increases the AI count.
- **Environment.** ENSGATE101 studies planetary boundaries and Earth processes. ENSGATE201 primarily teaches physics, chemistry and materials, so it serves as preparation. ENSSUST211 and 311 emphasise energy systems and design. Governance, environmental activism and media coverage of ecological issues do not count as environmental science. ENSSUST315 qualifies through its use of GIS and remote sensing for environmental monitoring, but its only offering in semester 4 comes too early for this student to complete the two gateways first.
- **Film and media.** MCCLITR311 examines film form and adaptation through acting, sound, editing and images. A film used as a teaching example or a video produced to report work in another discipline is insufficient.

## Calibration

The four thresholds in the [assignment](../../docs/Degree_Simulator_Pilot_Assignment.md) describe the highest level supported by the schedule. They are illustrative and carry no formal UCR qualification. Zero direct courses gives no level. One allows Explore. Three with a 200-level course allow Develop. Five with a 300-level course allow Focus. Seven with two 300-level courses allow Specialize. Focus and Specialize also require a lower-level course in the subject or a relevant gateway in a strictly earlier term than at least one advanced course. This tests the sequence behind the label without adding prerequisites to the catalogue.

The pilot keeps the same thresholds across subjects. Four direct courses are available in the mapping for neuroscience and four for sociology. Each can reach Develop. Counting shared preparation again to lift either to Focus would overstate the evidence. Environmental science after semester 4 illustrates how the sequence matters. The student can study biodiversity in semester 5, followed by advanced work on agriculture and ecosystem impacts in semester 6. After semester 5, at most four places remain. The student can take a 300-level course but the set as a whole can reach at most Develop.

A student who chooses economics after semester 1 has missed the only planned offering of Introduction to Economics. The methods gateway in semester 2 can still lead to intermediate theory, then advanced work. After semester 4 the next methods gateway comes in the final semester, too late to unlock those courses. The other route through Entrepreneurship & Business Foundations in semester 5 still permits Money, Banking & Finance in semester 6. These are limits within this particular plan and mapping.
