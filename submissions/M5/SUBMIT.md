# M5 - Capstone: submission sheet

**Submit:** the recorded presentation, the repository link (branch `main`, tag `m5-ready`) and
`M5_report.pdf`, the final design document.

| File | What it is |
|---|---|
| `../../docs/media/m5/Differential_M5.mp4` | The recorded presentation (7 min 30 s, 1920 x 1080) |
| `M5_report.pdf` | The final design document: the M3 document carried forward, with what M5 adds |
| `../../docs/media/m5/diagnosis.mp4`, `refusal.mp4`, `events.json` | The live-agent recordings used in the video, with the time of every step |
| `video/` | The files that assembled the video |
| `../../templates/M5/build.py` | The document's source: it runs the M3 build with the M5 section |

## Regenerate

```bash
make demo                                # with DIFFERENTIAL_API_KEY set, for the live agent
python tools/capture_m5.py               # docs/media/m5/*.mp4 and events.json
python tools/m5_demo_summary.py          # results/m5_demo.json
python templates/M5/build.py . submissions/M5/M5_report.pdf "<signer>"
python tools/check_claims.py "$PWD/submissions/M5/M5_report.pdf"
python tools/check_pages.py M5
```

## Human actions before submitting

1. Create the tag `m5-ready` on GitHub, target branch `main` (tag pushes are blocked from the
   cloud sessions): Releases, "Draft a new release", type the tag name, publish.
2. The assignment takes a text entry or a URL, not a file. The repository link to the video
   downloads it; for a link that plays in the browser, upload the same file to a video host and
   submit that link with the repository link.
