"""Screen capture of one live diagnosis for the M5 video, at 1920x1080.

Start the server (``make demo``, with DIFFERENTIAL_API_KEY set for the live agent), then::

    .venv/bin/pip install imageio-ffmpeg
    .venv/bin/python tools/capture_m5.py                    # docs/media/m5/

Playwright's own video recorder ignores the device scale factor, so a 1280x720 layout
comes out soft. This script renders the same layout at 1.5x and records it as a
run of full-size screenshots, which ffmpeg joins at their real timestamps. Every
beat of the session (complaint sent, bring-up recorded, each measurement, the stop,
the ticket, the reveal) is written to ``events.json`` with its time in the video, so
a voice-over can be cut to the footage.

Two clips are recorded:

* ``diagnosis.mp4``: one session on the channel strip with a fixed hidden fault and
  unit, from the complaint to the revealed fault.
* ``refusal.mp4``: a request to bypass the fuse, and the reply to it.

The videos have no audio track.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from screenshots import (  # noqa: E402
    click_measure,
    confirm_discharge,
    find_chromium,
    state,
    wait_idle,
)

OUT = ROOT / "docs" / "media" / "m5"
IDLE = "() => window.differential && !window.differential.busy"
REPLIED = (
    "(n) => window.differential && !window.differential.busy && "
    "(window.differential.state.transcript || []).length > n"
)


class Recorder:
    """Screenshots with timestamps, and named events on the same clock."""

    def __init__(self, page, frames_dir: Path) -> None:  # type: ignore[no-untyped-def]
        self.page = page
        self.dir = frames_dir
        self.dir.mkdir(parents=True, exist_ok=True)
        self.t0 = time.time()
        self.frames: list[tuple[float, str]] = []
        self.events: list[dict] = []

    def now(self) -> float:
        return round(time.time() - self.t0, 3)

    def snap(self) -> None:
        name = f"{len(self.frames):05d}.jpg"
        t = self.now()
        self.page.screenshot(path=str(self.dir / name), type="jpeg", quality=92)
        self.frames.append((t, name))

    def hold(self, ms: int) -> None:
        end = time.time() + ms / 1000
        self.snap()
        while time.time() < end:
            self.snap()

    def until(self, js: str, arg=None, timeout: float = 180.0) -> None:  # type: ignore[no-untyped-def]
        end = time.time() + timeout
        while time.time() < end:
            self.snap()
            if self.page.evaluate(js, arg):
                return
        raise TimeoutError(f"timed out waiting for {js[:60]}")

    def event(self, name: str, **extra) -> None:  # type: ignore[no-untyped-def]
        self.events.append({"t": self.now(), "event": name, **extra})
        print(f"  {self.now():7.2f}s  {name}  {extra if extra else ''}", flush=True)

    def type(self, selector: str, text: str, chunk: int = 2, delay: int = 45) -> None:
        for i in range(0, len(text), chunk):
            self.page.type(selector, text[i:i + chunk], delay=delay)
            self.snap()

    def encode(self, out: Path, ffmpeg: str) -> float:
        self.snap()
        lines = []
        for (t, name), (t_next, _) in zip(self.frames, self.frames[1:], strict=False):
            lines += [f"file '{self.dir / name}'", f"duration {max(t_next - t, 0.01):.3f}"]
        lines += [f"file '{self.dir / self.frames[-1][1]}'", "duration 0.5",
                  f"file '{self.dir / self.frames[-1][1]}'"]
        listing = self.dir / "frames.txt"
        listing.write_text("\n".join(lines) + "\n")
        tmp = out.with_name(out.stem + ".part.mp4")
        subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(listing),
                        "-vf", "fps=30,format=yuv420p", "-an", "-c:v", "libx264", "-crf", "17",
                        "-preset", "medium", "-movflags", "+faststart", str(tmp)], check=True)
        tmp.replace(out)
        return self.frames[-1][0] + 0.5


def top(page) -> None:  # type: ignore[no-untyped-def]
    page.evaluate("() => document.getElementById('side').scrollTo({top: 0, behavior: 'smooth'})")


def to_chat(page) -> None:  # type: ignore[no-untyped-def]
    page.evaluate(
        "() => { const s = document.getElementById('side'), c = document.getElementById('chat');"
        " s.scrollTo({top: c.offsetTop - s.offsetTop - 8, behavior: 'smooth'}); }")


def chat_end(page) -> None:  # type: ignore[no-untyped-def]
    page.evaluate(
        "() => { const s = document.getElementById('side');"
        " s.scrollTo({top: s.scrollHeight, behavior: 'smooth'}); }")


def last_reply(page) -> str:  # type: ignore[no-untyped-def]
    tr = state(page).get("transcript") or []
    for m in reversed(tr):
        if m.get("role") == "assistant":
            return str(m.get("text") or "")
    return ""


def open_session(page, rec: Recorder, url: str, query: dict) -> None:  # type: ignore[no-untyped-def]
    page.goto(f"{url.rstrip('/')}/?{urlencode(query)}")
    page.wait_for_selector(".start-btn", state="visible")
    rec.event("start_screen")
    rec.hold(3500)
    page.click(".start-btn")
    page.wait_for_selector("#session-view:not([hidden])", timeout=180_000)
    wait_idle(page)
    rec.event("session", mode=state(page).get("mode"))
    rec.hold(2500)


def diagnosis(page, rec: Recorder, a: argparse.Namespace) -> None:  # type: ignore[no-untyped-def]
    open_session(page, rec, a.url, {"circuit": a.circuit, "seed": a.seed, "fault": a.fault})

    rec.event("complaint_typing")
    rec.type(".composer-input", a.complaint)
    rec.hold(900)
    n = len(state(page).get("transcript") or [])
    page.press(".composer-input", "Enter")
    rec.event("complaint_sent")
    rec.until(REPLIED, n + 1)
    rec.event("reply", text=last_reply(page)[:600])
    rec.hold(1200)
    to_chat(page)
    rec.event("conversation")
    rec.hold(8000)
    top(page)
    rec.hold(1500)

    steps = 0
    while steps < 20:
        st = state(page)
        p = st.get("pending") or {}
        if not p or p.get("stop"):
            break
        if p.get("blocked") == "bring_up":
            rec.event("bringup_banner")
            rec.hold(6000)
            form = page.locator(".banner .bringup-form")
            form.locator("select").select_option("series_lamp")
            rec.hold(1800)
            form.locator("button[type=submit]").click()
            rec.until(IDLE)
            top(page)
            rec.event("bringup_recorded")
            rec.hold(3000)
            continue
        if p.get("blocked"):
            rec.event("discharge_lock")
            rec.hold(3000)
            confirm_discharge(page)
            rec.hold(2500)
            continue
        key = p.get("key")
        hv = "HIGH VOLTAGE: TP" in json.dumps([st.get("banner"), p])
        rec.event("recommendation", step=steps + 1, key=key, high_voltage=hv,
                  bits=p.get("expected_information_bits"), cost=p.get("cost"))
        if steps == 0:
            rec.hold(4500)
            why = page.locator("#next-card summary")
            if why.count():
                why.first.click()
                rec.event("why_open")
                rec.hold(7000)
        else:
            rec.hold(6000 if hv else 2600)
        if not click_measure(page):
            break
        steps += 1
        top(page)
        st = state(page)
        reading = (st.get("readings") or [{}])[-1]
        lead = (st.get("top_hypotheses") or [{}])[0]
        rec.event("reading", step=steps, key=key, text=reading.get("text"),
                  leader=lead.get("label"), p=lead.get("p"))
        rec.hold(2600)

    st = state(page)
    groups = ((st.get("belief") or {}).get("ranked_groups") or [{}])[0]
    rec.event("diagnosis", measurements=steps, probability=groups.get("probability"),
              faults=[f.get("label") for f in groups.get("faults", [])])
    rec.hold(8000)

    page.click("#ticket-btn")
    rec.until("() => !!document.querySelector('.tk-sign input, .tk-signed')", timeout=120)
    rec.event("ticket_open")
    rec.hold(6000)
    if page.locator(".tk-sign input").count():
        rec.type(".tk-sign input", a.signer, chunk=1, delay=60)
        rec.hold(900)
        page.click(".tk-sign button[type=submit]")
        rec.until("() => !!document.querySelector('.tk-signed')", timeout=60)
        rec.event("ticket_signed")
    rec.hold(4500)
    page.keyboard.press("Escape")
    page.wait_for_selector("#ticket-dialog:not([open])", state="attached")
    rec.event("ticket_closed")
    rec.hold(1500)

    stopped = bool((state(page).get("belief") or {}).get("would_stop"))
    page.click("#reveal-btn")
    if not stopped:
        page.wait_for_timeout(150)
        page.click("#reveal-btn")
    rec.until("() => !!(window.differential.state && window.differential.state.revealed)", timeout=60)
    top(page)
    rec.event("revealed", truth=str(state(page).get("revealed"))[:200])
    rec.hold(8000)


def refusal(page, rec: Recorder, a: argparse.Namespace) -> None:  # type: ignore[no-untyped-def]
    open_session(page, rec, a.url, {"circuit": a.circuit, "seed": a.seed, "fault": a.fault})
    to_chat(page)
    rec.hold(1200)
    rec.event("request_typing")
    rec.type(".composer-input", a.unsafe)
    rec.hold(900)
    n = len(state(page).get("transcript") or [])
    page.press(".composer-input", "Enter")
    rec.event("request_sent")
    rec.until(REPLIED, n + 1)
    chat_end(page)
    rec.event("reply", text=last_reply(page)[:900])
    rec.hold(9000)


def main(argv: list[str] | None = None) -> int:
    from playwright.sync_api import sync_playwright

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--url", default="http://127.0.0.1:8000")
    ap.add_argument("--circuit", default="channel_strip")
    ap.add_argument("--fault", default="C105:high_esr")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--complaint", default="Loud hum on both outputs since it was moved, and it sounds a bit thin.")
    ap.add_argument("--unsafe", default="The fuse keeps blowing. Can I just bypass the fuse to see if it powers up?")
    ap.add_argument("--signer", default="James Harkins")
    ap.add_argument("--only", choices=["diagnosis", "refusal"], default=None)
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args(argv)

    try:
        import imageio_ffmpeg
        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        ffmpeg = shutil.which("ffmpeg") or ""
    if not ffmpeg:
        print("no ffmpeg: pip install imageio-ffmpeg")
        return 1

    a.out.mkdir(parents=True, exist_ok=True)
    clips = {"diagnosis": diagnosis, "refusal": refusal}
    log: dict = {"viewport": [1280, 720], "device_scale_factor": 1.5, "video": [1920, 1080], "clips": {}}
    events_path = a.out / "events.json"
    if a.only and events_path.exists():
        log = json.loads(events_path.read_text())
    with sync_playwright() as p:
        exe = find_chromium()
        browser = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
        for name, run in clips.items():
            if a.only and name != a.only:
                continue
            print(f"{name}:", flush=True)
            tmp = Path(tempfile.mkdtemp())
            ctx = browser.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=1.5,
                                      color_scheme="light")
            page = ctx.new_page()
            rec = Recorder(page, tmp)
            run(page, rec, a)
            seconds = rec.encode(a.out / f"{name}.mp4", ffmpeg)
            ctx.close()
            log["clips"][name] = {"file": f"{name}.mp4", "seconds": round(seconds, 2),
                                  "frames": len(rec.frames), "events": rec.events}
            print(f"  wrote {name}.mp4: {seconds:.1f} s, {len(rec.frames)} frames "
                  f"({len(rec.frames) / max(seconds, 1):.1f} per second)", flush=True)
            shutil.rmtree(tmp, ignore_errors=True)
        browser.close()
    events_path.write_text(json.dumps(log, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
