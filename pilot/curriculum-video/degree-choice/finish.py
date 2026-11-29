"""Mux the 24 fps picture, normalised voice and optional English captions."""
import json
import re
import subprocess
import struct
import sys
from pathlib import Path

film = Path(__file__).resolve().parent
output = Path(sys.argv[1]).resolve()
output.parent.mkdir(exist_ok=True,parents=True)
timing = json.loads((film / "timing.json").read_text())
(film / "concat.txt").write_text("".join(f"file 'out/{s['key']}.mp4'\n" for s in timing))
audio = str(film / "voice/narration.flac")
target = "loudnorm=I=-16:TP=-1.5:LRA=7"
measure = subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",audio,"-af",
                          target+":print_format=json","-f","null","-"],capture_output=True,text=True,check=True)
stats = json.loads(re.search(r"\{[^{}]+\}\s*(?:\[out|$)",measure.stderr).group(0).split("}")[0]+"}")
params = {"measured_I":"input_i","measured_TP":"input_tp","measured_LRA":"input_lra",
          "measured_thresh":"input_thresh","offset":"target_offset"}
af = target+"".join(f":{key}={stats[src]}" for key,src in params.items())+f",aresample=48000,atrim=duration={timing[-1]['end']}"
subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0",
                "-i",str(film/"concat.txt"),"-i",audio,"-i",str(film/"captions.srt"),
                "-map","0:v:0","-map","1:a:0","-map","2:s:0","-c:v","copy","-af",af,
                "-c:a","aac","-b:a","160k","-c:s","mov_text","-disposition:s:0","0",
                "-metadata:s:a:0","language=eng","-metadata:s:s:0","language=eng",
                "-metadata","title=Which bachelor’s degree should you choose?",
                "-metadata","description=Explore course combinations at https://program.ucr.nl/ or share your interests at https://ucr.nl/tell-us-about-your-interests/", "-movflags","+faststart",str(output)],check=True)

# The MP4 muxer enables a lone subtitle track even with a zero disposition.
# Keep the track selectable, with the picture clear when playback starts.
with output.open("r+b") as mp4:
    def boxes(start, end):
        while start + 8 <= end:
            mp4.seek(start)
            size, kind = struct.unpack(">I4s", mp4.read(8))
            assert 8 <= size <= end-start
            yield kind, start+8, start+size
            start += size
    def child(start, end, key):
        return next((a,b) for k,a,b in boxes(start,end) if k==key)
    movie = child(0, output.stat().st_size, b"moov")
    for kind, start, end in boxes(*movie):
        if kind != b"trak":
            continue
        media = child(start, end, b"mdia")
        handler, _ = child(*media, b"hdlr")
        mp4.seek(handler+8)
        if mp4.read(4) == b"sbtl":
            header, _ = child(start, end, b"tkhd")
            mp4.seek(header+3)
            flags = mp4.read(1)[0]
            mp4.seek(header+3)
            mp4.write(bytes([flags & ~1]))
