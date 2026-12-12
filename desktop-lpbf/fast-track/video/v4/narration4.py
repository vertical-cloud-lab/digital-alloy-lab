#!/usr/bin/env python3
"""Video v4 (#363): the narration. Short passages cued to the picture's own events (out/timeline.json, written by
`anim4.py plan`: each event's time, kind and step), to the close-ups' beats (closeup4.py) and to the cards
(cards4.py). Spoken by Kokoro-82M (kokoro-onnx, voice af_heart, speed 0.96, as in v3), each passage leveled, each
chapter's track normalized to -16 LUFS, and heard back with faster-whisper (out/narration_check.json).

  python narration4.py cues            # out/narration_cues.json: where each passage goes
  python narration4.py tts             # $FT_VIDEO/narr/*.wav
  python narration4.py mix             # $FT_VIDEO/narr/ch<N>.wav, one per chapter (with its close-up)
  python narration4.py check           # hear it back
"""
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUTD = os.path.join(HERE, "out")
SCR = os.path.join(os.environ.get("FT_VIDEO", "/tmp/ft-video4"), "narr")
KOKORO = ("/tmp/kokoro/kokoro-v1.0.onnx", "/tmp/kokoro/voices-v1.0.bin")
VOICE, SPEED, SR = "af_heart", 0.96, 24000
GAP = 0.4                                     # s between passages that would overlap

SAY = {
    "LPBF": "L P B F", "FT-0": "F T zero", "FT-1": "F T one", "FT-1T3": "F T one T three", "FT-1V": "F T one V",
    "S1": "S one", "S2": "S two", "T3": "T three", "MK-08": "M K oh eight", "PR 418": "P R four eighteen",
    "DEM": "D E M", "KF": "K F", "OSH Cut": "Osh Cut", "µm": "microns", "Ø40": "forty millimeter",
    "Zaber": "Zaber", "Macor": "Macor", "TC": "thermocouple",
}


def spoken(t):
    for k in sorted(SAY, key=len, reverse=True):
        t = re.sub(r"(?<![\w-])" + re.escape(k) + r"(?![\w-])", SAY[k], t)
    return t


def first(ev, kind=None, rx=None, after=0.0):
    for e in ev:
        if e["t0"] < after:
            continue
        if kind and e["kind"] != kind:
            continue
        if rx and not re.search(rx, (e.get("title") or "") + " " + (e.get("what") or ""), re.I):
            continue
        return e["t0"]
    return None


def cues():
    tl = json.load(open(os.path.join(OUTD, "timeline.json")))
    C = {}

    def add(n, t, text):
        if t is None:
            print(f"  ch{n}: no cue for: {text[:60]}", flush=True)
            return
        C.setdefault(n, []).append(dict(t=round(float(t), 2), text=text))

    # chapter 0: the cards (title 0-9, gantt 9-29, boxes 29-51, chapters 51-63)
    add(0, 0.6, "Version four of the fast-track build: the whole assembly, step by step, in the order a person at "
                "the bench would do it.")
    add(0, 9.6, "Day zero is Monday, December fourteenth. Every order goes out that day, and each box arrives on its "
                "vendor's lead time. OSH Cut's flat parts are picked up in Spanish Fork, fifteen minutes from campus, "
                "on their ship day.")
    add(0, 29.6, "Forty-four boxes and one pickup. Everything bought comes to about fifty to sixty-eight thousand "
                 "dollars, with the shop time extra.")
    add(0, 51.6, "Each chapter is one build stage, in the order it's built.")

    def ev(n):
        return tl[str(n)]["ev"]

    # 1: arrivals and unpacking
    e = ev(1)
    add(1, 0.5, "Stage S1 starts with the boxes. They're drawn see-through, so you can see what's inside each one as "
                "it arrives on its mock delivery day.")
    add(1, first(e, "arrive", rx=r"OSH"), "OSH Cut's flat set isn't shipped: it's collected in Spanish Fork on its "
                                          "ship day.")
    add(1, first(e, "unpack"), "Each box is opened, the packing comes out, and every part goes to its own place on "
                               "the staging tables before anything is installed. Fasteners stay in their bags until "
                               "their step.")
    # 2: the frame
    e = ev(2)
    add(2, 0.5, "The frame, from bare extrusion. The members go down first, then the brackets, each with its T-nuts "
                "and button-head screws, driven with a four millimeter hex key.")
    t = first(e, "fasten")
    add(2, (t or 0) + 12.0, "The first screw of each kind is shown in full. The rest go faster, but every one goes "
                            "in, and the count matches the parts list.")
    add(2, first(e, "square"), "Before the frame is fixed, both diagonals are measured: equal diagonals mean a "
                               "square frame.")
    add(2, first(e, "module-start", rx=r"Brace 1"), "Each knee brace is built on the table first, with its two "
                                                     "pivots, then fitted to the frame.")
    add(2, first(e, "level"), "Then it's leveled on both rails and shimmed. Only then are the feet screwed to the "
                              "bench.")
    # 3: laser, cabinet, optics
    e = ev(3)
    add(3, 0.5, "Next, the laser, the cabinet and the optics. Each module is built on the assembly table first: "
                "an exploded view, then one part at a time, each named on screen.")
    add(3, first(e, "module-start", rx=r"back panel"), "The control cabinet's back panel is laid out and wired on "
                                                        "the table before it goes in.")
    add(3, first(e, "module-start", rx=r"Scan-head"), "The scan head, a SCANLAB hurrySCAN, goes onto its flange plate "
                                                       "on the table, then up onto the frame.")
    add(3, first(e, "check"), "S1 ends at a hold point: the frame square, level and plumb under load, every joint "
                              "reached and tight, and nothing energized yet.")
    # 4: S2
    e = ev(4)
    add(4, 0.5, "Stage S2 closes the box around the beam: the window stack, the beam tube and the beam dump, so the "
                "laser can run at full power into the dump.")
    add(4, first(e, "module-start", rx=r"Window stack"), "The window stack is built on the table, one ring and "
                                                          "window at a time.")
    add(4, first(e, "module-start", rx=r"Beam dump"), "Then the beam dump on its stand, and the interlock station.")
    add(4, first(e, "check"), "S2's hold point: protective earth, then the interlock chain with the laser's emission "
                              "inhibited. Its milestone, full power into the dump, is January seventh in the mid case.")
    # 5: FT-0, then its close-up
    e = ev(5)
    L5 = tl["5"]["length_s"]
    add(5, 0.5, "FT-0 starts with its boxes: the cassette's parts, the gas panel, the cylinders and the monitors.")
    add(5, first(e, "module-start", rx=r"cassette"), "The cassette, on the assembly table: the well block on its "
                                                      "Macor standoffs, its heaters and thermocouple, the heater "
                                                      "plate, the substrate disc and the overflow cup.")
    add(5, first(e, "module-start", rx=r"Gas panel"), "The gas panel is built on the table. Then the argon: the "
                                                       "cylinder stand, the cylinders, the regulators, and the hoses "
                                                       "only once both of their ends are in place.")
    add(5, first(e, "check"), "FT-0's hold point: a gas leak check, the oxygen monitors calibrated, the heater "
                              "cutout proven, and a hot test with no powder.")
    add(5, L5 + 0.5, "Rung two of first light, to scale: twenty-five single tracks, nine millimeters long, over a "
                     "fifty micron layer of powder.")
    add(5, L5 + 9.8, "Slowed a thousand times. The spot is seventy-six microns across. The melt pool, from the "
                     "model, is about a hundred and twenty microns wide here. These are estimates until the tracks "
                     "are cut and measured.")
    add(5, L5 + 24.0, "Five powers, five speeds. Each line's width and depth calibrate the model for the cubes.")
    # 6: FT-1, then its close-up (intro 0-4, dose 4-23.5, zoom 23.5, slow 27, zoomout 36, rest 41, stack 46.5)
    e = ev(6)
    L6 = tl["6"]["length_s"]
    add(6, 0.5, "FT-1 adds the piston, the hopper and the recoater on its Zaber stage.")
    add(6, first(e, "module-start", rx=r"Piston"), "The piston module: the Zaber X-VSR20A, its bracket and the "
                                                    "rod-end block.")
    add(6, first(e, "module-start", rx=r"hopper"), "The forty millimeter hopper and its silicone cord blade. Its "
                                                    "slit is being re-cut in PR 418: the close-up at the end of this "
                                                    "chapter shows the dose as the fix runs it.")
    add(6, first(e, "check"), "FT-1's hold point: both stages moved with no powder, then a dry run of the dose and "
                              "the stroke.")
    add(6, L6 + 0.5, "Before every layer, the dose.")
    add(6, L6 + 4.2, "The hopper goes back to its left park, and the plate steps down thirty microns.")
    add(6, L6 + 9.1, "With the new one and a half millimeter slit, it doses parked: a pulse of about a tenth of a "
                     "second, then the brake, and a quarter second for the heap to choke the slit.")
    add(6, L6 + 16.6, "Then the stroke, with the vibrator off. About nine hundredths of a gram, nearly two layers' "
                      "worth, from the DEM. The rest goes to the overflow cup.")
    add(6, L6 + 24.0, "Then the laser: two fifty-five watts at one and a quarter meters a second. Each track is "
                      "about a hundred and seventy-six microns wide, overlapping the last by seventy-six.")
    add(6, L6 + 46.8, "Five hundred layers make the fifteen millimeter coupons. The hatch turns sixty-seven degrees "
                      "each layer.")
    # 7: FT-1T3 (intro 0-4, dose 4-18, zoom 18, slow 21.5, zoomout 30.5, rest 35.5, stack, result)
    e = ev(7)
    L7 = tl["7"]["length_s"]
    add(7, 0.5, "FT-1T3 swaps in the T3 plate for three tensile-bar blanks.")
    add(7, first(e, "module-start", rx=r"T3 cassette"), "The T3 cassette is built on the table, the same way as "
                                                         "the forty millimeter one.")
    add(7, first(e, "module-start", rx=r"T3 hopper"), "And the T3's hopper, with the one and a half millimeter slit "
                                                       "the forty millimeter one is getting.")
    add(7, first(e, "check"), "The FT-1 checks again, for the swapped cassette, nozzle and hopper.")
    add(7, L7 + 0.5, "The T3 keeps the moving pulse: the vibrator starts at the left park, the stage follows, and "
                     "it's braked at fifteen hundredths of a second. About six tenths of a gram, two layers' worth.")
    add(7, L7 + 18.5, "Then three bars, a hundred and four millimeters long. Three hundred sixty-six layers make "
                      "eleven millimeters.")
    # 8: FT-1V
    e = ev(8)
    L8 = tl["8"]["length_s"]
    add(8, 0.5, "FT-1V moves the same cassette into a twelve inch vacuum cube: its frame and plates, the KF "
                "fittings, the pump and gauges, and the argon.")
    add(8, first(e, "module-start", rx=r"Brace 1"), "Each brace is built on the table first, with its two "
                                                     "pivots.")
    add(8, first(e, "module-start", rx=r"vacuum cube"), "The cube goes together on the table: the frame, its six "
                                                         "plates and their O-rings.")
    add(8, first(e, "module-start", rx=r"cassette for the cube"), "And the same cassette, rebuilt for the cube.")
    add(8, first(e, "check"), "FT-1V's hold point: pump down the closed cube and check its leak rate, then the "
                              "interlock, gas and heater checks again.")
    add(8, L8 + 0.5, "In the cube, under argon, the same Ø40 bed, the same parked dose and the same coupons.")
    # 9: the end cards (milestones 0-24, open 24-46, end 46-56)
    add(9, 0.6, "The milestones, mid case: S1's checks on December twenty-eighth, full power into the dump on "
                "January seventh, first tracks on the eighth, first coupons on the fifteenth, first bars on the "
                "twentieth, and first coupons in the cube on February fifth.")
    add(9, 24.6, "Still open: nineteen screws whose hex key is blocked in the model, twenty-four parts the model "
                 "doesn't yet show held up, and the hopper fix, which isn't merged yet.")
    json.dump({str(k): v for k, v in sorted(C.items())}, open(os.path.join(OUTD, "narration_cues.json"), "w"), indent=1)
    print({k: len(v) for k, v in C.items()})


def tts():
    import soundfile as sf
    from kokoro_onnx import Kokoro
    os.makedirs(SCR, exist_ok=True)
    k = Kokoro(*KOKORO)
    C = json.load(open(os.path.join(OUTD, "narration_cues.json")))
    info = {}
    for n, cs in C.items():
        for i, c in enumerate(cs):
            p = os.path.join(SCR, f"ch{n}-{i:02d}.wav")
            y, sr = k.create(spoken(c["text"]), voice=VOICE, speed=SPEED, lang="en-us")
            assert sr == SR
            y = np.asarray(y, np.float32)
            rms = float(np.sqrt(np.mean(y ** 2)) + 1e-9)
            y = y * (10 ** (-18.0 / 20) / rms)
            sf.write(p, y, SR)
            info[f"{n}-{i:02d}"] = dict(text=c["text"], spoken=spoken(c["text"]), t=c["t"],
                                         seconds=round(len(y) / SR, 2))
        print(f"ch{n}: {len(cs)} passages", flush=True)
    json.dump(info, open(os.path.join(OUTD, "narration.json"), "w"), indent=1)


def mix(lengths):
    """lengths: {chapter: seconds of its video (with its close-up)}"""
    import pyloudnorm as pyln
    import soundfile as sf
    info = json.load(open(os.path.join(OUTD, "narration.json")))
    mp = os.path.join(OUTD, "narration_mix.json")      # a mix of some chapters keeps the others' rows
    placed = json.load(open(mp)) if os.path.exists(mp) else {}
    for n in lengths:
        placed = {k: v for k, v in placed.items() if k.split("-")[0] != str(n)}
    for n, L in lengths.items():
        track = np.zeros(int((L + 0.5) * SR), np.float32)
        end = 0.0
        keys = sorted((k for k in info if k.split("-")[0] == str(n)), key=lambda k: info[k]["t"])
        for k in keys:
            d = info[k]
            y, sr = sf.read(os.path.join(SCR, f"ch{k}.wav"), dtype="float32")
            t = max(d["t"], end + GAP)
            if t + len(y) / SR > L:
                t = max(L - len(y) / SR - 0.3, end + 0.1)
            a = int(t * SR)
            b = min(len(track), a + len(y))
            track[a:b] += y[:b - a]
            end = t + len(y) / SR
            placed[k] = dict(cue_s=d["t"], start_s=round(t, 2), seconds=d["seconds"], late_s=round(t - d["t"], 2))
        meter = pyln.Meter(SR)
        lufs = meter.integrated_loudness(track) if np.any(track) else -70
        if np.any(track):
            track = pyln.normalize.loudness(track, lufs, -16.0)
        a = np.abs(track)                                  # a soft limit on the few peaks above -1 dBFS
        track = np.where(a > 0.9, np.sign(track) * (0.9 + 0.09 * np.tanh((a - 0.9) / 0.09)), track)
        track = track.astype(np.float32)[: int(L * SR)]
        sf.write(os.path.join(SCR, f"ch{n}.wav"), track, SR)
    json.dump(placed, open(os.path.join(OUTD, "narration_mix.json"), "w"), indent=1)
    late = {k: v["late_s"] for k, v in placed.items() if v["late_s"] > 1.0}
    print("placed", len(placed), "late by > 1 s:", late, flush=True)


def check():
    import difflib
    import soundfile as sf
    from faster_whisper import WhisperModel
    info = json.load(open(os.path.join(OUTD, "narration.json")))
    wm = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=1)
    res = {}
    for k, d in info.items():
        y, sr = sf.read(os.path.join(SCR, f"ch{k}.wav"), dtype="float32")
        idx = np.round(np.arange(0, len(y), sr / 16000.0)).astype(int)
        y16 = y[idx[idx < len(y)]]
        segs, _ = wm.transcribe(y16, language="en", beam_size=5)
        heard = " ".join(s.text.strip() for s in segs)
        a = re.findall(r"[a-z0-9]+", d["spoken"].lower())
        b = re.findall(r"[a-z0-9]+", heard.lower())
        ratio = difflib.SequenceMatcher(a=a, b=b).ratio()
        res[k] = dict(said=d["text"], heard=heard, word_match=round(ratio, 3))
        print(f"{k}: {ratio:.3f}  {heard[:100]}", flush=True)
    json.dump(res, open(os.path.join(OUTD, "narration_check.json"), "w"), indent=1)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "cues":
        cues()
    elif cmd == "tts":
        tts()
    elif cmd == "mix":
        mix({int(a.split("=")[0]): float(a.split("=")[1]) for a in sys.argv[2:]})
    elif cmd == "check":
        check()
