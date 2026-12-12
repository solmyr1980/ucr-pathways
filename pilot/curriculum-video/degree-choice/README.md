# Which bachelor’s degree should you choose?

The approved 4:43 cut dated 30 November 2026 introduces the Dutch bachelor landscape, follows four ways to start at University College Roosevelt, and closes with the three-year graduation comparison and two QR codes. This cut and its PowerPoint supersede the 29 November version.

## Live presentation

[Download the revised 22-slide PowerPoint](UCR-Choosing-a-Bachelors-Degree-Live.pptx). Open it in Slide Show mode and follow the click cues in the speaker notes. The Dutch degree examples lead into the butterfly and five ways to shape a degree. On slide 21, click once for the three-year graduation rates and again for the estimated €38,000 in net earnings from a full year of work after a master’s degree. The speaker notes include the sources and assumptions.

## Original PowerPoint for the 30 November video

[Download the animated PowerPoint](UCR-Choosing-a-Bachelors-Degree.pptx). Open it in Slide Show mode and advance the builds on the `[Click]` cues in the speaker notes. The 24 slides include an open-slots view between Focus and Change Focus. Combine opens with both computing and media highlighted in semester one. Investigate highlights Environmental Science and Sustainability in one click, followed by Economics, Mathematics and Statistics, and Philosophy. Law and Political Science share a click but have distinct colors and legend entries. Sociology and Communication appear in the same way.

## Build with GitHub Actions

Open [Build the degree-choice video and PowerPoint](https://github.com/solmyr1980/ucr-pathways/actions/workflows/render-degree-choice-video.yml) and select **Run workflow** on `main`. The default **approved** option uses the lossless recording reviewed for this cut. The **regenerate** option synthesizes a fresh Kokoro Heart narration from `script.json`, fits it to the approved cue durations, and regenerates the word cues and captions. It saves the result as a review artifact.

The workflow renders and checks the MP4 and builds the editable PowerPoint from the same script, timings and curriculum graphics. The **UCR-degree-choice-video** artifact contains `UCR-degree-choice.mp4` with selectable English captions, `UCR-degree-choice.en.srt`, and `UCR-Choosing-a-Bachelors-Degree.pptx`. Review runs use the artifact name **UCR-degree-choice-review**. Artifacts are retained for 14 days.

## Production credits

The human directed the video, reviewed successive cuts, and approved the final version. ChatGPT helped develop the script, curriculum examples, and production code. Kokoro synthesized the narration. GitHub Actions builds and verifies the video and PowerPoint.

## Evidence behind the cut

At 1:05 the map highlights 315 ordinary comparisons. The narration and the screen say “more than 300” of 436 bachelor’s programmes and routes reviewed. Each highlighted dot corresponds to a distinct comparator with a verified external pathway, including comparators with several UCR alternatives. The map and course data come from [the 29 November repository snapshot](https://github.com/solmyr1980/ucr-pathways/tree/daabe5a8158f1ac50fef222248a0bb50ee49102c).

At 1:16 the three linked examples introduce economics, PPE and the student-chosen combination. The fourth example starts from a question. It asks how Zeeland’s towns and cities can adapt to rising seas. The economics grid starts from comparison `cp-000009`, alternative `ucr-3`. The four illustrative course grids are in [schedules.json](schedules.json), and the evidence for the two animated map examples is in [network.json](network.json).


Focus gives way to Change Focus at 3:21. Investigate starts at 3:32 and uses the discipline and track labels recorded for its courses in the [UCR course reference](../../../data/reference/ucr_courses_enriched.xlsx). The national 35% figure on the penultimate slide refers to full-time research university bachelor’s entrants in the 2016–17 cohort. The Ministry reports it in [answer 33 on the 2026 budget](https://www.tweedekamer.nl/kamerstukken/detail?did=2025D46190&id=2025Z19669).
