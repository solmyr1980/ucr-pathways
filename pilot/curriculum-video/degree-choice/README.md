# Which bachelor’s degree should you choose?

This is the approved 3:18 degree-choice video, dated 29 November 2026. It introduces the Dutch bachelor landscape, shows four ways to shape a degree at University College Roosevelt, and ends with the curriculum butterfly, the Program Builder and the interests form.

## Production credits

### The human

The human set the educational direction, decided what the examples should demonstrate, reviewed successive cuts, and approved the academic claims and final video.

### AI

ChatGPT helped draft and revise the script, develop illustrative curricula from UCR’s course and comparison records, and write the animation and editing code. Kokoro Heart generated the narration.

### Rendering

GitHub Actions ran the Python and FFmpeg scripts to render and verify the approved cut.

## Rebuild with GitHub Actions

Open [Render approved degree-choice video](https://github.com/solmyr1980/ucr-pathways/actions/workflows/render-degree-choice-video.yml), select **Run workflow** on `main`, then open the completed run. Download **UCR-degree-choice-video** from its artifacts. It includes `UCR-degree-choice.mp4` and the English SRT file. The MP4 also includes selectable English captions. Artifacts are retained for 14 days.

The render uses the approved Kokoro Heart narration stored as lossless FLAC alongside the storyboard, exact timings, captions, curriculum data and graphics. A rebuild uses these inputs directly, so changes to the comparison database and speech model do not affect the approved cut.

## Rebuild locally

Use Python 3.12, Cairo, FFmpeg with libx264 and AAC, and the Liberation Sans and Noto Serif Display fonts. From this directory, run:

```bash
python -m pip install -r requirements.txt
python render.py render
python finish.py ../../../output/UCR-degree-choice.mp4
python check.py ../../../output/UCR-degree-choice.mp4
```

The checks cover the coverage count, the 24 courses in each example, the timing of the course reveals, the butterfly and both closing QR codes.

## Evidence behind the cut

At 1:05 the map highlights 315 ordinary comparisons. The narration and the screen say “more than 300” of 436 bachelor’s programmes and routes reviewed. Each highlighted dot corresponds to a distinct comparator with a verified external pathway, including comparators with several UCR alternatives. The map and course data come from [the 29 November repository snapshot](https://github.com/solmyr1980/ucr-pathways/tree/daabe5a8158f1ac50fef222248a0bb50ee49102c).

At 1:16 the three linked examples introduce economics, PPE and the student-chosen combination. The fourth example starts from a question. It asks how Zeeland’s towns and cities can adapt to rising seas. The economics grid starts from comparison `cp-000009`, alternative `ucr-3`. The four illustrative course grids are in [schedules.json](schedules.json), and the evidence for the two animated map examples is in [network.json](network.json).
