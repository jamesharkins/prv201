# How the M5 video was assembled

`docs/media/m5/Differential_M5.mp4` is the narration over slides and the recorded demonstration.
These are the files that built it, as used; they are kept for the record and expect the paths
they were run with.

| File | What it does |
|---|---|
| `slides.py` | Renders every slide state to a 1920 x 1080 image (HTML, then Chromium) |
| `align.py` | Aligns the script to the narration recording, word by word (PocketSphinx) |
| `aligned.json` | The result: the start time of every word of every sentence |
| `build.py` | Cuts slides and footage to those times and joins them with the narration (ffmpeg) |
| `plan.json` | The resulting scene list: what is on screen from when, and for the demonstration, which part of the footage at what speed |

The demonstration footage is `docs/media/m5/diagnosis.mp4`, recorded by `tools/capture_m5.py`.
In the video it is replayed in order from start to finish; each stretch runs faster or slower
to stay with the narration (`plan.json` lists the speeds). The narration recording itself is
not in the repository.
