"""Narration for the v2 progression video (#363): one passage per chapter, written from the same files the picture uses
(orders/out/stages.csv and boxes.csv for dates, counts and money; the story's own numbers for the rest), spoken by
Kokoro-82M (kokoro-onnx, voice af_heart, speed 0.96: the open local voice the lab's SOP and flywheel videos use, not a
clone of anyone), each passage leveled, the track normalized to -16 LUFS, and heard back with faster-whisper.

    /tmp/venv/bin/python narration3.py tts      # /tmp/ft-video3/narr/chN.wav and out/narration.json (text, seconds)
    /tmp/venv/bin/python narration3.py mix      # out/narration.wav: each passage at its chapter's start (compose.json)
    /tmp/venv/bin/python narration3.py check    # out/narration_check.json: every passage transcribed back
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
ORD = HERE.parents[1] / "orders" / "out"
SCR = Path(os.environ.get("FT_VIDEO", "/tmp/ft-video3")) / "narr"
VOICE, SPEED, SR = "af_heart", 0.96, 24000
KOKORO = ("/tmp/kokoro/kokoro-v1.0.onnx", "/tmp/kokoro/voices-v1.0.bin")
LEAD = 1.2                      # s after a chapter starts before its passage does (the chapter card)

STAGES = {r["stage"]: r for r in csv.DictReader(open(ORD / "stages.csv"))}
BOXES = list(csv.DictReader(open(ORD / "boxes.csv")))
DAY0 = min(dt.date.fromisoformat(r["order_date"][:10]) for r in BOXES)


def D(s):
    return dt.date.fromisoformat(str(s)[:10])


def say_date(d):
    return f"{d:%B} {d.day}"


def wk(d):
    w = (d - DAY0).days / 7.0
    return f"{w:.1f}".rstrip("0").rstrip(".")


def money_words(s):
    """'$48,500-66,500' -> 'about 48,500 to 66,500 dollars'."""
    t = s.replace("$", "").replace("up to ", "")
    if "-" in t:
        a, b = t.split("-", 1)
        return f"about {a} to {b} dollars"
    return f"about {t} dollars"


def passages():
    ch = {}
    for r in BOXES:
        ch[r["channel"]] = ch.get(r["channel"], 0) + 1
    st = STAGES
    total = BOXES[-1]["total"]
    s1, s2, f0, f1, t3, fv = (st[k] for k in ("S1", "S2", "FT-0", "FT-1", "FT-1T3", "FT-1V"))
    day0 = [r for r in BOXES if r["order_date"][:10] == DAY0.isoformat()]
    ch0 = {}
    for r in day0:
        ch0[r["channel"]] = ch0.get(r["channel"], 0) + 1
    dos = next((r for r in BOXES if "M5" in r["ids"].split()), None)     # v3: the doser line, bought later (#354)
    fv_end = D(fv["finish"])
    a0, a1 = fv_end + dt.timedelta(weeks=10), fv_end + dt.timedelta(weeks=11.5)
    return {
        0: (f"This is version three of the fast-track progression. The machine is PR 364's model, with the second wave "
            f"of fidelity work merged: the fiber, the scan head, gas and vacuum, electronics, monitoring, and motion. "
            f"The calendar is a mock order schedule. On {DAY0:%A}, {say_date(DAY0)}, the first orders go out: "
            f"{ch0.get('PCard', 0)} card purchases, {ch0.get('eBay', 0)} on eBay, {ch0.get('PO', 0)} purchase orders, "
            f"and the lab's own PC. FT-1V's parts and the doser line are ordered later, when the build reaches them. "
            f"The chart gives each vendor's lead time and transit, and which arrivals hold up which stage. The boxes "
            f"arrive on their days, each with its cost and the running total."),
        1: (f"S1, the optics bench, starts on {say_date(D(s1['start']))}. Its boxes are unpacked, and each part goes in "
            f"along a path checked every two millimeters against what is already there. Parts already in are muted, and "
            f"anything in front of the part going in turns see-through. A part with no clear path fades in, and the "
            f"panel says what blocks it. Then the guide laser traces the scanner's field on the target. S1's checks "
            f"are done on {say_date(D(s1['milestone_date']))}."),
        2: (f"S2 closes a stainless box round the beam: the window stack, the beam tube and the interlocks. From here "
            f"on, the parts go in in the reverse of the order the finished stage comes apart, so each goes in after "
            f"what it mounts on. In later stages the lid swings open on its hinges while parts go in, and a step "
            f"inside the box is drawn in section. Then four "
            f"hundred watts goes through the window into the water-cooled dump, with the box interlocked. Full power "
            f"into the dump on {say_date(D(s2['milestone_date']))}, or {say_date(D(s2['milestone_late']))} in the late "
            f"case."),
        3: (f"FT-0 adds the heated plate, the argon purge, the oxygen analyzers and the first monitoring parts. The "
            f"laser draws the process program's twenty-five single tracks, one power and speed pair each, on a fifty "
            f"micron layer, shown slowed down. First tracks on {say_date(D(f0['milestone_date']))}, week {wk(D(f0['milestone_date']))}."),
        4: (f"FT-1 puts the forty-millimeter plate on a Zaber stage under the box, and the hopper on a linear stage. "
            f"The hopper study found that, with its vibrator on for the whole stroke, it lays about twenty-five times "
            f"a layer. So the controller now pulses it: on for zero point one five seconds, then a relay brakes the "
            f"motor, for zero point six grams, about twice a layer. The laser hatches the process program's first "
            f"layer, and five hundred layers of thirty microns build the first coupons, on "
            f"{say_date(D(f1['milestone_date']))}."),
        5: (f"FT-1T3 swaps in the three-bar plate: a one hundred twelve by fifty-one millimeter substrate in a heated "
            f"well block. The laser hatches the T3 build program, and three tensile-bar blanks grow eleven "
            f"millimeters tall in three hundred sixty-six layers. First bars on {say_date(D(t3['milestone_date']))}."),
        6: (f"The hopper is the fallback. The doser-line study recommends, once a bench day proves it, a doser on a "
            f"fixed bridge that lays a weighed line of powder for the blade to spread. After the first bars and a "
            f"bench day, the schedule orders it on {say_date(D(dos['order_date']))}, for about a thousand dollars, and "
            f"it arrives on {say_date(D(dos['arrival_date']))}, ready for FT-1's later builds.") if dos else
           (f"The hopper is the fallback. The doser-line study recommends, once a bench day proves it, a doser on a "
            f"fixed bridge that lays a weighed line of powder for the blade to spread, for about a thousand dollars."),
        7: (f"For FT-1V the cassette moves into a twelve-inch vacuum cube, with the pump, valve and bellows outside it. "
            f"Pumping down and back-filling with argon takes the oxygen below one hundred parts per million. "
            f"Low-oxygen coupons on {say_date(D(fv['milestone_date']))}, or {say_date(D(fv['milestone_late']))} in "
            f"the late case. Bought by then: {money_words(total)}, before shop time."),
        8: (f"Then the step to the full machine, PR 266's design: a welded chamber, a servo-driven build module, a "
            f"ball-screw recoater and doser, a recirculating gas loop and a laser guard. In orange are the parts whose "
            f"jobs FT-1's purchases already do: the laser chain, the oxygen analyzer, the safety relay and its "
            f"interlocks, the stack light and the camera. FT-1's heater control, stages and monitoring set carry over "
            f"too. With those in hand, fabrication sets the date: about ten to eleven and a half weeks, so an "
            f"assembled machine around {say_date(a0)} to {say_date(a1)}, if its fabrication starts when FT-1V is done."),
        9: (f"In this mock schedule, S1's checks come {wk(D(s1['milestone_date']))} weeks after the order day, first "
            f"tracks at {wk(D(f0['milestone_date']))}, first coupons at {wk(D(f1['milestone_date']))}, the first bars "
            f"at {wk(D(t3['milestone_date']))}, and FT-1V's low-oxygen coupons at {wk(D(fv['milestone_date']))} weeks, "
            f"or {wk(D(fv['milestone_late']))} in the late case. Prices are rounded to the nearest five hundred "
            f"dollars, and nothing here has been ordered."),
    }


SAY = {"FT-0": "F T zero", "FT-1T3": "F T one T three", "FT-1V": "F T one V", "FT-1": "F T one", "S1": "S one",
       "S2": "S two", "PR 364's": "P R three sixty-four's", "PR 294's": "P R two ninety-four's", "PR 266's": "P R two sixty-six's", "PC": "P C",
       "eBay": "e-Bay"}


def spoken(t):
    for k in sorted(SAY, key=len, reverse=True):
        t = re.sub(r"(?<![\w-])" + re.escape(k) + r"(?![\w-])", SAY[k], t)
    return t


def tts():
    import soundfile as sf
    from kokoro_onnx import Kokoro
    SCR.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    k = Kokoro(*KOKORO)
    only = {int(x) for x in sys.argv[2:]}                      # tts 1 3: redo those passages, keep the rest
    old = json.loads((OUT / "narration.json").read_text()) if only and (OUT / "narration.json").exists() else {}
    info = {int(n): v for n, v in old.items()}
    for n, text in passages().items():
        if only and n not in only:
            continue
        y, sr = k.create(spoken(text), voice=VOICE, speed=SPEED, lang="en-us")
        assert sr == SR
        y = np.asarray(y, np.float32)
        rms = float(np.sqrt(np.mean(y ** 2)) + 1e-9)
        y = y * (10 ** (-18.0 / 20) / rms)                      # each passage leveled to -18 dB RMS
        sf.write(str(SCR / f"ch{n}.wav"), y, SR)
        info[n] = dict(text=text, spoken=spoken(text), seconds=round(len(y) / SR, 2))
        print(f"ch{n}: {len(y) / SR:.1f} s", flush=True)
    (OUT / "narration.json").write_text(json.dumps({str(n): info[n] for n in sorted(info)}, indent=1) + "\n")


def mix():
    import pyloudnorm as pyln
    import soundfile as sf
    comp = json.loads((OUT / "compose.json").read_text())
    total = comp["frames"] / comp["fps"]
    starts = {}
    for line in comp["chapters"]:
        m, rest = line.split(" ", 1)
        mm, ss = m.split(":")
        starts[len(starts)] = int(mm) * 60 + int(ss)
    # exact chapter starts from the shots list (the first shot of each chapter)
    for sh in comp["shots"]:
        starts.setdefault(sh["chapter"], sh["start_s"])
        starts[sh["chapter"]] = min(starts[sh["chapter"]], sh["start_s"]) if sh["chapter"] in starts else sh["start_s"]
    first = {}
    for sh in comp["shots"]:
        first.setdefault(sh["chapter"], sh["start_s"])
    track = np.zeros(int((total + 1.0) * SR), np.float32)
    placed = {}
    for n, t0 in sorted(first.items()):
        p = SCR / f"ch{n}.wav"
        if not p.exists():
            continue
        y, sr = sf.read(str(p), dtype="float32")
        a = int((t0 + LEAD) * SR)
        b = min(len(track), a + len(y))
        track[a:b] += y[:b - a]
        placed[n] = dict(start_s=round(t0 + LEAD, 2), seconds=round(len(y) / SR, 2),
                         chapter_end_s=round(sorted(first.values())[sorted(first).index(n) + 1], 2)
                         if sorted(first).index(n) + 1 < len(first) else round(total, 2))
    meter = pyln.Meter(SR)
    lufs = meter.integrated_loudness(track)
    track = pyln.normalize.loudness(track, lufs, -16.0)
    track = np.clip(track, -0.99, 0.99)
    sf.write(str(OUT / "narration.wav"), track[: int(total * SR)], SR)
    (OUT / "narration_mix.json").write_text(json.dumps(dict(lufs_before=round(lufs, 1), target=-16.0, passages=placed),
                                                       indent=1) + "\n")
    print("mixed", placed, flush=True)


def check():
    import soundfile as sf
    from faster_whisper import WhisperModel
    info = json.loads((OUT / "narration.json").read_text())
    wm = WhisperModel("base.en", device="cpu", compute_type="int8")
    res = {}
    for n, d in info.items():
        y, sr = sf.read(str(SCR / f"ch{n}.wav"), dtype="float32")
        idx = np.round(np.arange(0, len(y), sr / 16000.0)).astype(int)
        y16 = y[idx[idx < len(y)]]
        segs, _ = wm.transcribe(y16, language="en", beam_size=5)
        heard = " ".join(s.text.strip() for s in segs)
        a = re.findall(r"[a-z0-9]+", d["spoken"].lower())
        b = re.findall(r"[a-z0-9]+", heard.lower())
        import difflib
        ratio = difflib.SequenceMatcher(a=a, b=b).ratio()
        res[n] = dict(said=d["text"], heard=heard, word_match=round(ratio, 3))
        print(f"ch{n}: {ratio:.3f}  {heard[:120]}", flush=True)
    (OUT / "narration_check.json").write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    {"tts": tts, "mix": mix, "check": check}[sys.argv[1]]()
