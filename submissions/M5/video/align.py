"""Force-align the known script to the recorded read, section by section (PocketSphinx).

Writes aligned.json: for every sentence, the start time of each of its words.
"""
import json
import re
import sys
import wave
from pathlib import Path

from pocketsphinx import Decoder

src = Path("build.py").read_text()
SECTIONS = eval(src[src.index("SECTIONS = [") + len("SECTIONS = "):src.index("\n]\n", src.index("SECTIONS = [")) + 2])
plan = json.loads(Path("out/plan.json").read_text())
HEADS = plan["heads"]
wav = wave.open("asr/read16k.wav")
assert wav.getframerate() == 16000
PCM = wav.readframes(wav.getnframes())
DUR = wav.getnframes() / 16000

ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "x x twenty thirty forty fifty sixty seventy eighty ninety".split()


def num(n: int) -> str:
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + ("" if n % 10 == 0 else " " + ONES[n % 10])
    if n < 1000:
        return ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " " + num(n % 100))
    return num(n // 1000) + " thousand" + ("" if n % 1000 == 0 else " " + num(n % 1000))


def say(tok: str) -> str:
    t = tok.replace(",", "")
    if re.fullmatch(r"\d+\.\d+", t):
        a, b = t.split(".")
        return num(int(a)) + " point " + " ".join(ONES[int(c)] for c in b)
    if re.fullmatch(r"\d+", t):
        return num(int(t))
    return tok


def words(sentence: str) -> list[str]:
    s = sentence.replace("C105", "c one oh five").replace("microfarad", "micro farad").replace("SPICE", "spice")
    s = s.replace("-", " ").replace("’", "'")
    out = []
    for tok in re.findall(r"[A-Za-z']+|\d[\d,]*\.?\d*", s):
        out += say(tok.strip(",.")).lower().split()
    return [w.strip("'") if w.strip("'") in ("") else w for w in out]


dec = Decoder(samprate=16000, loglevel="ERROR")
result = []
for k, (num_, sents) in enumerate(SECTIONS):
    b0 = HEADS[k][1]
    b1 = HEADS[k + 1][0] if k + 1 < len(HEADS) else DUR
    seq, owner = [], []
    for si, (cue, s) in enumerate(sents):
        parts = s.split("|")
        text_parts = parts[0::2]
        wi = 0
        for pi, part in enumerate(text_parts):
            for w in words(part):
                if dec.lookup_word(w) is None:
                    w2 = w.replace("'", "")
                    if dec.lookup_word(w2) is None:
                        print("  skip OOV:", w, file=sys.stderr)
                        wi += 1
                        continue
                    w = w2
                seq.append(w)
                owner.append((si, pi, wi))
                wi += 1
    a, b = int(max(b0 - 0.15, 0) * 16000) * 2, int(b1 * 16000) * 2
    dec.set_align_text(" ".join(seq))
    dec.start_utt()
    dec.process_raw(PCM[a:b], full_utt=True)
    dec.end_utt()
    segs = [(s.word, s.start_frame / 100 + max(b0 - 0.15, 0)) for s in dec.seg() if not s.word.startswith(("<", "(")) or s.word[0].isalpha()]
    segs = [(w, t) for w, t in segs if w not in ("<sil>", "<s>", "</s>", "(NULL)")]
    ok = len(segs) == len(seq)
    print(f"section {num_}: {len(seq)} words, {len(segs)} aligned, {'ok' if ok else 'MISMATCH'}", file=sys.stderr)
    per = {}
    if ok:
        pairs = list(zip(owner, segs))
    else:  # a word or two dropped by the aligner: match the two word lists and keep what lines up
        import difflib
        sm = difflib.SequenceMatcher(a=seq, b=[re.sub(r"\(\d+\)$", "", w) for w, _ in segs], autojunk=False)
        pairs = [(owner[i + d], segs[j + d]) for i, j, n in sm.get_matching_blocks() for d in range(n)]
        missing = [seq[i] for i in range(len(seq)) if owner[i] not in {o for o, _ in pairs}]
        print("  unmatched script words:", missing, file=sys.stderr)
    for (si, pi, wi), (w, t) in pairs:
        per.setdefault(si, []).append({"w": w, "t": round(t, 2), "part": pi})
    for si, (cue, s) in enumerate(sents):
        result.append({"section": num_, "i": si, "cue": cue, "text": s, "words": per.get(si, [])})
Path("out/aligned.json").write_text(json.dumps(result, indent=0))
for r in result:
    if r["words"]:
        mids = sorted({w["part"] for w in r["words"]})
        marks = " ".join(f"[{p}@{next(w['t'] for w in r['words'] if w['part'] == p):.2f}]" for p in mids[1:])
        print(f"{r['words'][0]['t']:7.2f}  {r['cue'] or '-':18s} {r['text'][:70]} {marks}")
