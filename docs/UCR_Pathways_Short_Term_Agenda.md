# UCR Pathways — Short-term agenda

23 December 2026 · Planning overview

The immediate decision is to convert the counselor comparison app to a single, compressed, self-contained HTML file. Keep the existing Shiny app available for comparison during the transition. The private student-record app stays on Shiny.

This agenda records decisions and open questions. It does not start implementation, authorise a comprehensive academic review or approve public release of any app or dataset.

| Workstream | First step | Intended outcome |
| --- | --- | --- |
| [Integrated Degree Lab](#1-integrated-degree-lab) | Compare its interest search with counselor search and check the admissions review checkpoint | Broader search and reliable academic entry requirements |
| [Counselor app](#2-counselor-app) | Build and test a standalone version against Shiny | One offline file with equivalent functionality |
| [Comparison quality](#3-comparison-quality) | Explain the placement of two archaeology courses | A decision on the example and a plan for wider review |
| [UCR website](#4-ucr-website) | Assess the FAQ proposal and WordPress constraints | Directly accessible pages that staff can publish and maintain easily |
| [AI visibility](#5-ai-visibility) | Coordinate the next tests with the Strategic Plan project | Evidence on whether AI systems find and use UCR material |
| [YouTube](#6-youtube) | Investigate visibility settings and channel effects | A decision on whether and how to publish videos |
| [Course disciplinary classification](#7-course-disciplinary-classification) | Review the flagged course classifications | Consistent disciplinary labels and evidence of academic depth |
| [Maintenance and release process](#8-maintenance-and-release-process) | Agree how to maintain and rebuild shared outputs | Consistent, verified releases from authoritative data |
| [Reddit and other communities](#9-reddit-and-other-communities) | Continue the Reddit pilot and assess other relevant platforms | Identify prospective students' questions where UCR Pathways can offer useful guidance |

## 1. Integrated Degree Lab

- [ ] **Expand interest recognition.** Use the counselor vocabulary and matching behaviour as the benchmark. Aim for roughly 22,000 entries or equivalent coverage. The current counselor index contains 21,212 programme–interest links and 17,422 distinct phrases. Test whether students can find relevant options using their own words, including synonyms and unexpected combinations.
- [ ] Check how interests linked to external bachelor’s programmes map to the existing UCR curricula. Review missed searches and misleading matches. Retain the current programme collection for now.
- [ ] **Continue collecting master’s admission requirements.** Verify the latest saved review status, resolve outstanding academic issues and continue independent verification. Keep N005 paused pending a separate decision. Preserve evidence on preparatory routes and progression. Eventually match requirements to the courses in a curriculum, regardless of which interest led the student to it.

## 2. Counselor app

- [x] Choose compressed standalone HTML for the counselor app.
- [ ] Generate the file from the existing comparison records, presentation settings, search data and course descriptions. Include UCR fonts and branding. Exclude internal review material and private student data.
- [ ] Compare results with Shiny for programme and interest searches, ranking, institution and language filters, alternative curricula, course alignment, original titles, course descriptions and return navigation. Check cases with limited or no UCR comparison.
- [ ] Measure the complete file size, opening time and search responsiveness. Test offline use and desktop and mobile layouts before deciding when to retire the counselor Shiny app.
- [ ] Assess which search and display code can also serve the integrated Degree Lab and individual website pages.

**Sizing estimate.** The preliminary estimate is about 15 MB with plain embedded data or 5 MB with compressed embedded data. It uses the full index of 438 programmes, 151 course descriptions, branding and 44 sampled comparisons. The finished application has yet to be measured.

## 3. Comparison quality

- [ ] Start with Leiden University’s [Ancient Near Eastern Studies, cp-000312](../data/counselor/comparisons/cp-000312.json). Explain why UCR’s *Greek Archaeology* and Leiden’s *Archaeology of the Levant* appear on separate rows. Trace the academic alignment decision and the display rules before proposing any change.
- [ ] Discuss what placing the courses on the same row would imply to a prospective student. Decide whether the present arrangement is justified and whether the case reveals a wider issue.
- [ ] After the HTML conversion, consider a gradual review of the full library. Define the scope, sequence, evidence requirements and criteria for accepting corrections under the [Master Specification](UCR_Pathways_Master_Specification.md) and [Production Instructions](UCR_Pathways_Production_Instructions.md).

## 4. UCR website

### Placement and navigation

- [ ] Evaluate two proposed FAQ entries.
  1. **Can I combine different disciplines at UCR?** Link to a comprehensive list of available discipline combinations, each with its own curriculum page.
  2. **How does a UCR curriculum compare with a regular bachelor’s programme?** Link to a comprehensive list of bachelor’s programmes, each with its own comparison page.
- [ ] Compare putting the full lists inside the answers with linking to dedicated index pages. Assess whether AI systems can reach the material through ordinary links and whether prospective students can navigate long lists. Consider links from the Curriculum page alongside the FAQs.

### WordPress implementation

- [ ] Inspect UCR’s current WordPress site and identify what the website manager can import or paste, which styles the site supplies and how updates would work.
- [ ] Prepare a sample HTML package with an index and an example of each page type. Check direct URLs, readable page text, internal links, mobile display and the steps the website manager must perform.
- [ ] Agree on the publication method and quality checks before generating the full set of pages. Keep the standalone app usable independently of the website.

## 5. AI visibility

- [ ] Coordinate with the [Strategic Plan AI Visibility project](https://github.com/solmyr1980/strategic-plan-2026/tree/main/docs/recruitment/ai-visibility). Preserve the existing experiments and monitoring.
- [ ] Establish a baseline before changing the website. Repeat comparable questions after publication. Track separately whether AI systems find the pages, cite accurate curriculum evidence and include UCR in recommendations.
- [ ] Use the results to prioritise combinations, comparisons and entry points for further publication.

## 6. YouTube

- [ ] Clarify the difference between publishing a video and making it publicly listed. Compare public, unlisted and private videos for discovery through search, recommendations and direct links.
- [ ] Investigate which AI systems and search engines can access or index video pages, descriptions, captions, transcripts and audiovisual content. Distinguish documented access from observed use in answers.
- [ ] Examine evidence on whether poorly performing videos affect other videos on the channel. Assess AI-generated content separately, including disclosure requirements and potential effects on distribution.
- [ ] Decide whether to use UCR’s existing channel, a dedicated channel or a limited pilot before considering publication at scale.

## 7. Course disciplinary classification

- [ ] **Finalize the disciplinary classification of courses.** Review the 27 flagged decisions in the existing proposed classification of all 151 active courses, starting with the seven that affect conclusions about disciplinary depth. Use the agreed classifications consistently across the apps, comparisons and website.

## 8. Maintenance and release process

- [ ] **Establish one maintenance and release process.** Build on the [incremental maintenance concept](UCR_Pathways_Maintenance_Concept.md). Use the same authoritative course data wherever appropriate for the integrated Degree Lab, counselor HTML, individual website pages and private student app. Agree how changes are assessed, affected outputs rebuilt and validated, and releases versioned, rather than maintaining independent copies. Preserve the existing public/private boundaries.

## 9. Reddit and other communities

- [ ] Continue the existing work on Reddit: monitor relevant student questions and develop accurate, evidence-based responses where UCR Pathways can add value.
- [ ] Assess whether to extend monitoring to other relevant online communities, based on the quality and volume of questions, platform rules and effort required.

## Suggested sequence

Discuss the archaeology example first, while the current display is available. Verify the HTML conversion before a wider comparison review. Interest expansion and admissions verification can proceed independently. Coordinate the website pilot with the AI visibility baseline, and complete the YouTube investigation before choosing a channel.
