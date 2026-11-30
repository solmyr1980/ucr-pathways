"""Render a fresh Kokoro Heart take to the approved cue durations."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import onnxruntime as ort
from kokoro_onnx import Kokoro
from pocketsphinx import Decoder

DIRECTORY = Path(__file__).resolve().parent
sys.path.insert(0, str(DIRECTORY.parent))
from narrate import RATE, synthesize_cue, word_times
from subtitles import timed_captions, write_srt

PRONUNCIATIONS = {
    "maths": "M AE TH S",
    "programmes": "P R OW G R AE M Z",
    "specialised": "S P EH SH AH L AY Z D",
    "ucr": "Y UW S IY AA R",
    "utrecht": "Y UW T R EH K T",
    "zeeland's": "Z IY L AH N D Z",
}


def fit(speech, samples):
    tail = round(.18 * RATE)
    actual = len(speech) // 2 + tail
    ratio = actual / samples
    # Keep the approved animation durations while preserving speech pitch.
    stages = []
    while ratio > 2:
        stages.append("atempo=2")
        ratio /= 2
    while ratio < .5:
        stages.append("atempo=0.5")
        ratio *= 2
    stages.extend((f"atempo={ratio:.9f}", "apad", f"atrim=end_sample={samples}"))
    return subprocess.check_output(
        ["ffmpeg", "-v", "error", "-f", "s16le", "-ar", str(RATE), "-ac", "1",
         "-i", "pipe:0", "-af", ",".join(stages), "-f", "s16le", "pipe:1"],
        input=speech + bytes(2 * tail),
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("model", type=Path)
    args = parser.parse_args()
    storyboard = dict(json.loads((DIRECTORY / "script.json").read_text()))
    timeline = json.loads((DIRECTORY / "timing.json").read_text())
    ort.disable_telemetry_events()
    options = ort.SessionOptions()
    options.intra_op_num_threads = 3
    session = ort.InferenceSession(str(args.model / "kokoro-v1.0.onnx"),
                                   sess_options=options, providers=["CPUExecutionProvider"])
    voice = Kokoro.from_session(session, str(args.model / "voices-v1.0.bin"))
    decoder = Decoder()
    for token, pronunciation in PRONUNCIATIONS.items():
        if not decoder.lookup_word(token):
            decoder.add_word(token, pronunciation, True)

    pcm = bytearray(2 * round(timeline[-1]["end"] * RATE))
    word_map = {}
    captions = []
    for scene in timeline:
        key = scene["key"]
        word_map[key] = []
        for line, (start, end) in zip(storyboard[key], scene["cues"], strict=True):
            speech = synthesize_cue(voice, line, .99)
            samples = round((end-start)*RATE)
            fitted = fit(speech, samples)
            assert len(fitted) == 2*samples, (key, line)
            scale = samples / (len(speech) // 2 + round(.18 * RATE))
            alignment = [(token, a*scale, b*scale)
                         for token, a, b in word_times(decoder, speech, RATE, line)]
            offset = 2 * round((scene["start"]+start)*RATE)
            pcm[offset:offset+len(fitted)] = fitted
            word_map[key].extend((token, start+a, start+b) for token,a,b in alignment)
            captions.extend(timed_captions(line, alignment, scene["start"]+start, scene["start"]+end))
        print(f"Synthesized {key}", flush=True)

    # Subtitle cues cannot overlap across adjacent takes.
    for i in range(len(captions)-1):
        start, end, text = captions[i]
        captions[i] = (start, min(end, captions[i+1][0]), text)
    (DIRECTORY / "words.json").write_text(json.dumps(word_map, ensure_ascii=False, indent=2)+"\n")
    write_srt(DIRECTORY / "captions.srt", [{"captions": captions}])
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(RATE), "-ac", "1",
         "-i", "pipe:0", "-c:a", "flac", str(DIRECTORY / "voice/narration.flac")],
        input=pcm, check=True,
    )


if __name__ == "__main__":
    main()
