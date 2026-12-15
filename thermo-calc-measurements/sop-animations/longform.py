"""The five SOP videos as one long-form video with chapters and narration (#262, PR #263).

    python longform.py cards       # out/mp4/lf_intro.mp4 and lf_outro.mp4: title cards at the long-form's size and rate
    python longform.py parts sop02 # encode a finished part of the long-form ahead of the build (reused by build)
    python longform.py build       # out/mp4/sop_longform.mp4: intro, SOP 01-05, outro; narration mixed in at -16 LUFS;
                                   # out/longform.json (every part's offset, every line's time), out/longform_chapters.txt
    python longform.py describe    # out/youtube_title.txt, out/youtube_description.txt (with the chapter list)
    python longform.py check       # every narration line transcribed back by faster-whisper -> out/narration_check.json
    python longform.py cuts        # out/720p/sop0N.mp4 (+ .srt, _chapters.txt): each SOP cut from the narrated long-form
                                   # at 1280x720, small enough to commit
    python longform.py small       # out/mp4/sop0N_720p.mp4: each SOP at 1280x720, silent (from the joined SOP video)

Narration is ``narration/sop0N.json``, one file per SOP (and ``narration.json``, if present, for anything else): a
list of ``{"sop": "sop01", "at": "<sub-step label, or the start of its caption>", "dt": 0.4, "text": "..."}``. Each line starts dt seconds after the start of the sub-step it names. It is
spoken by Kokoro-82M (kokoro-onnx, Apache-2.0 weights, voice af_heart: an open local voice, not a clone of anyone)
from its phonemes, with SAY respellings for the words espeak gets wrong, each line levelled, and the whole track
normalised to -16 LUFS (EBU R128), as byu-vcl's long-forms are. The picture waits for the voice: where a line would
still be speaking when the next narrated sub-step starts, the video holds the frame before it until the line is done
(``plan_sop``), so no line drifts onto a later step; the holds are listed in out/longform.json.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
MP4 = OUT / "mp4"
SOPS = ["sop01", "sop02", "sop03", "sop04", "sop05"]
NARRATION = HERE / "narration.json"
NARRATION_DIR = HERE / "narration"
TTS_DIR = Path("/tmp/sop_tts")
VOICE = os.environ.get("NARRATION_VOICE", "af_heart")
SPEED = float(os.environ.get("NARRATION_SPEED", "0.96"))
SR = 24000
KOKORO = (os.environ.get("KOKORO_MODEL", "/tmp/kokoro/kokoro-v1.0.onnx"),
          os.environ.get("KOKORO_VOICES", "/tmp/kokoro/voices-v1.0.bin"))
LINE_RMS_DB = -18.0
GAP = 0.35                      # s of silence kept between lines
TAIL = 0.4                      # s of quiet kept before the next narrated sub-step starts

# how the voice should say what the captions write
SAY = {
    "DSC": "D S C", "DTA": "D T A", "STA": "S T A", "ICP-OES": "I C P O E S", "ICP": "I C P", "OES": "O E S",
    "O/N/H": "oxygen, nitrogen and hydrogen", "LPBF": "L P B F", "SEM": "S E M", "SEM-BSE": "S E M backscatter",
    "EDS": "E D S", "XRD": "X R D", "HV": "H V", "HV0.5": "H V zero point five", "HV1": "H V one",
    "HV0.05": "H V zero point zero five", "%IACS": "percent I A C S", "IACS": "I A C S", "CRM": "C R M",
    "ESPEI": "ESPY", "ORCHID": "orchid", "pycalphad": "pie calphad", "CALPHAD": "calphad", "Thermo-Calc": "Thermo Calc",
    "TC-PRISMA": "T C Prisma", "JMAK": "J mack", "PTFE": "P T F E", "HF": "H F", "BYU": "B Y U", "LFA": "L F A",
    "LECO": "Leco", "NETZSCH": "Netch", "aluminium": "aluminum", "Keller's": "Kellers", "Fiji": "Fiji",
    "Al": "aluminum", "Cu": "copper", "Mg": "magnesium", "Zn": "zinc", "Si": "silicon", "Ar": "argon",
    "µm": "microns", "µL": "microliters", "°C": "degrees C", "K/min": "kelvin per minute",
}


def _word(keys):
    return re.compile(r"(?<![\w-])(" + "|".join(map(re.escape, sorted(keys, key=len, reverse=True))) + r")(?![\w-])")


def spoken(text: str) -> str:
    return _word(SAY).sub(lambda m: SAY[m.group(1)], text)


def tts(lines: list[dict]) -> list[Path]:
    import soundfile as sf
    TTS_DIR.mkdir(parents=True, exist_ok=True)
    k, out = None, []
    for ln in lines:
        text = spoken(ln["text"])
        key = hashlib.sha256(f"{VOICE}|{SPEED}|{text}".encode()).hexdigest()[:16]
        p = TTS_DIR / f"{key}.wav"
        if not p.exists():
            if k is None:
                from kokoro_onnx import Kokoro
                k = Kokoro(*KOKORO)
            y, sr = k.create(text, voice=VOICE, speed=SPEED, lang="en-us")
            assert sr == SR, sr
            sf.write(str(p), y, sr)
        out.append(p)
    return out


def load_narration() -> list[dict]:
    """Every narration line, SOP by SOP in the long-form's order (narration/sop0N.json, then narration.json)."""
    lines = []
    for p in ["longform", *SOPS]:                      # narration/longform.json: the intro and outro cards
        f = NARRATION_DIR / f"{p}.json"
        if f.exists():
            lines += json.loads(f.read_text())
    if NARRATION.exists():
        lines += json.loads(NARRATION.read_text())
    return lines


def probe(path: Path) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height,r_frame_rate,nb_frames:format=duration", "-of", "json", str(path)],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    s = d["streams"][0]
    num, den = s["r_frame_rate"].split("/")
    return dict(w=s["width"], h=s["height"], fps=float(num) / float(den), dur=float(d["format"]["duration"]))


# =================================================================================================== cards
def cards():
    W, H, F = (int(v) for v in os.environ.get("LONGFORM_FORMAT", "1920x1080x30").split("x"))
    os.environ["VIZ3D_SIZE"] = f"{W}x{H}"           # at the long-form's own size and rate (read when scene is imported)
    os.environ["VIZ3D_FPS"] = str(F)
    import stage as S
    sc = S.SOPScene("lf_intro", "", gif=False)
    sc.card("Measuring what Thermo-Calc calculates: five draft SOPs, step by step",
            ["01  DSC melting and freezing of atomized powder",
             "02  Single tracks and heat-source calibration",
             "03  Archimedes density, pores and cracks",
             "04  Hardness, eddy-current conductivity and aging",
             "05  Composition (ICP-OES) and O/N/H, sent out"],
            seconds=9.0, label="intro",
            note="Draft SOPs from thermo-calc-measurements/sops (DAL #262, PR #263). Instruments modelled from "
                 "published specifications and registered to footage; data panels are synthetic examples.")
    sc.save()
    sc = S.SOPScene("lf_outro", "", gif=False)
    sc.card("What is checked, and what is not",
            ["Each new instrument: published W x D x H, fitted to reference frames (RMS px in notes/)",
             "Every frame: a collision audit of everything that moves (out/collisions/)",
             "Data panels: synthetic inputs through the repo's own analysis code, not measurements",
             "Nothing here has been run on our instruments yet: the SOPs are drafts"],
            seconds=10.0, label="outro",
            note="Code: thermo-calc-measurements/sop-animations. CAD framework from byu-vcl PR 318 (vertical-lab).")
    sc.save()


# =================================================================================================== build
# chapter names taken from a terse first sub-step label, spelled out
RENAME = {("sop01", "Set-up"): "Equipment and set-up", ("sop01", "Calibrate"): "Calibration",
          ("sop01", "Program 1"): "The program", ("sop01", "After the run"): "After the run and the analysis",
          ("sop01", "Acceptance"): "Acceptance, export, open questions"}


def _locate(meta: dict, at: str) -> dict:
    for s in meta["substeps"]:
        if s.get("label") == at:
            return s
    for s in meta["substeps"]:
        if s.get("caption", "").startswith(at):
            return s
    raise KeyError(f"no sub-step {at!r} in {meta['name']}")


def _locate_idx(meta: dict, at: str) -> int:
    for i, s in enumerate(meta["substeps"]):
        if s.get("label") == at:
            return i
    for i, s in enumerate(meta["substeps"]):
        if s.get("caption", "").startswith(at):
            return i
    raise KeyError(f"no sub-step {at!r} in {meta['name']}")


def plan_sop(meta: dict, lines: list[dict], durs: list[float]) -> dict:
    """Fit one SOP's narration to its video. Each line starts dt s into its sub-step and may run on over the sub-steps
    that have no line of their own; if it would still be speaking when the next narrated sub-step starts (less TAIL),
    the video holds the last frame before that sub-step for as long as needed, so the voice never drifts onto a later
    step. Returns the holds {sub-step index: extra frames, at its end} and each line's place."""
    fps = meta["fps"]
    subs = meta["substeps"]
    items = sorted(((_locate_idx(meta, ln["at"]), float(ln.get("dt", 0.4)), n, ln, d)
                    for n, (ln, d) in enumerate(zip(lines, durs))), key=lambda t: (t[0], t[1], t[2]))
    ks = sorted({t[0] for t in items})
    nxt = {k: (ks[i + 1] if i + 1 < len(ks) else None) for i, k in enumerate(ks)}
    ext: dict[int, int] = {}

    def before(k: int) -> int:
        return sum(v for j, v in ext.items() if j < k)

    placed, last_end = [], -1e9
    for k, dt, _, ln, dur in items:
        s_k = (subs[k]["start_frame"] + before(k)) / fps
        start = max(s_k + dt, last_end + GAP)
        end = start + dur
        k2 = nxt[k]
        if k2 is None:                                   # the last narrated sub-step: the video's end is the limit
            j, bound = len(subs) - 1, (meta["n_frames"] + sum(ext.values())) / fps
        else:
            j, bound = k2 - 1, (subs[k2]["start_frame"] + before(k2)) / fps
        if end + TAIL > bound:
            ext[j] = ext.get(j, 0) + int(np.ceil((end + TAIL - bound) * fps))
        placed.append(dict(ln=ln, k=k, start=start, end=end, pushed=round(start - (s_k + dt), 2)))
        last_end = end
    return dict(ext=ext, placed=placed, frames=meta["n_frames"] + sum(ext.values()), before=before)


def _hold_filter(meta: dict, ext: dict) -> str:
    """ffmpeg filters that repeat each held sub-step's last frame (loop repeats the frame before `start`)."""
    out, shift, n = [], 0, meta["n_frames"]
    tail = 0
    for k in sorted(ext):
        e = meta["substeps"][k]["end_frame"]
        if e + 1 >= n:
            tail += ext[k]
            continue
        out.append(f"loop=loop={ext[k]}:size=1:start={e + 1 + shift}")
        shift += ext[k]
    if tail:
        out.append(f"tpad=stop_mode=clone:stop={tail}")
    if out:
        out.append(f"setpts=N/({meta['fps']}*TB)")
    return ",".join(out)


def part_video(p: str, meta: dict | None, ext: dict) -> Path:
    """out/mp4/lf_part_<p>.mp4: one part of the long-form, with its narration holds, at the long-form's size and rate.
    Skipped when the source, the holds and the settings are what made the existing file (lf_part_<p>.key)."""
    W, H, FPS_OUT = (int(v) for v in os.environ.get("LONGFORM_FORMAT", "1920x1080x30").split("x"))
    preset, crf = os.environ.get("LONGFORM_PRESET", "veryfast"), os.environ.get("LONGFORM_CRF", "20")
    src = MP4 / f"{p}.mp4"
    hold = _hold_filter(meta, ext) if meta and ext else ""
    vf = (f"{hold + ',' if hold else ''}scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos,"
          f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:white,fps={FPS_OUT},setsar=1")
    st = src.stat()
    key = hashlib.sha256(f"{st.st_size}|{st.st_mtime_ns}|{vf}|{preset}|{crf}".encode()).hexdigest()[:16]
    dst, tag = MP4 / f"lf_part_{p}.mp4", MP4 / f"lf_part_{p}.key"
    if dst.exists() and tag.exists() and tag.read_text() == key:
        return dst
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-vf", vf, "-an", "-c:v", "libx264",
                    "-preset", preset, "-crf", crf, "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.2",
                    str(dst)], check=True)
    tag.write_text(key)
    return dst


def parts_cmd(names: list[str]):
    """python longform.py parts sop02 sop03 ...: encode those parts now (their narration must be final)."""
    lines = load_narration()
    for p in names:
        meta = json.loads((OUT / f"{p}.json").read_text()) if (OUT / f"{p}.json").exists() else None
        ext = {}
        idx = [i for i, ln in enumerate(lines) if ln["sop"] == p]
        if idx and meta:
            import soundfile as sf
            wavs = tts([lines[i] for i in idx])
            ext = plan_sop(meta, [lines[i] for i in idx], [sf.info(str(w)).duration for w in wavs])["ext"]
        f = part_video(p, meta, ext)
        print(f.name, f"{f.stat().st_size / 1e6:.0f} MB, holds {round(sum(ext.values()) / meta['fps'], 1) if meta else 0} s")


def build():
    parts = ["lf_intro", *SOPS, "lf_outro"]
    files = [MP4 / f"{p}.mp4" for p in parts]
    for f in files:
        if not f.exists():
            raise SystemExit(f"missing {f}")
    info = {p: probe(f) for p, f in zip(parts, files)}
    metas = {p: json.loads((OUT / f"{p}.json").read_text()) for p in parts if (OUT / f"{p}.json").exists()}
    # ---------------------------------------------------------------------------- narration, and the holds it needs
    lines = load_narration()
    plans = {}
    if lines:
        import soundfile as sf
        wavs = tts(lines)
        durs = [sf.info(str(w)).duration for w in wavs]
        for p in parts:
            idx = [i for i, ln in enumerate(lines) if ln["sop"] == p]
            if not idx:
                continue
            plans[p] = plan_sop(metas[p], [lines[i] for i in idx], [durs[i] for i in idx])
            for q, i in zip(plans[p]["placed"], idx):
                q["wav"] = wavs[i]
    dur = {p: info[p]["dur"] for p in parts}
    for p, pl in plans.items():
        dur[p] = pl["frames"] / metas[p]["fps"]
    offsets, t = {}, 0.0
    for p in parts:
        offsets[p] = t
        t += dur[p]
    total = t
    # ---------------------------------------------------------------------------- video
    # each part encoded on its own (holds, scale, rate), reused while its source and holds are unchanged, so the
    # parts finished early can be encoded while later ones still render (`longform.py parts`); then joined by copy
    video = MP4 / "sop_longform_video.mp4"
    segs = [part_video(p, metas.get(p), plans[p]["ext"] if p in plans else {}) for p in parts]
    lst = MP4 / "longform.concat.txt"
    lst.write_text("".join(f"file '{f.name}'\n" for f in segs))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                    str(video)], check=True)
    lst.unlink()
    # ---------------------------------------------------------------------------- the narration track
    placed = []
    if plans:
        import soundfile as sf
        track = np.zeros(int((total + 2.0) * SR), np.float32)
        for p in [q for q in parts if q in plans]:
            for q in plans[p]["placed"]:
                y, sr = sf.read(str(q["wav"]), dtype="float32")
                rms = float(np.sqrt(np.mean(y ** 2))) or 1e-6
                y = np.clip(y * (10 ** (LINE_RMS_DB / 20) / rms), -0.89, 0.89)
                start = offsets[p] + q["start"]
                i0 = int(start * SR)
                track[i0:i0 + len(y)] += y[: max(0, len(track) - i0)]
                placed.append(dict(sop=p, at=q["ln"]["at"], text=q["ln"]["text"], start_s=round(start, 2),
                                   end_s=round(offsets[p] + q["end"], 2), pushed_s=q["pushed"]))
        wav = MP4 / "sop_longform_narration.wav"
        sf.write(str(wav), track, SR)
        dst = MP4 / "sop_longform.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(wav), "-map", "0:v",
                        "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac",
                        "-b:a", "160k", "-ar", "48000", "-t", f"{total:.3f}", "-movflags", "+faststart", str(dst)],
                       check=True)
        video.unlink()
        wav.unlink()
        srt = [f"{k}\n{_ts(q['start_s'])} --> {_ts(q['end_s'])}\n{q['text']}\n" for k, q in enumerate(placed, 1)]
        (OUT / "sop_longform.srt").write_text("\n".join(srt))
    else:
        video.rename(MP4 / "sop_longform.mp4")
    # ---------------------------------------------------------------------------- chapters
    chapters = [(0.0, "Intro")]
    titles = {"sop01": "SOP 01 · DSC", "sop02": "SOP 02 · Single tracks", "sop03": "SOP 03 · Density",
              "sop04": "SOP 04 · Hardness, conductivity, aging", "sop05": "SOP 05 · Composition, O/N/H"}
    for p in SOPS:
        meta = metas[p]
        before = plans[p]["before"] if p in plans else (lambda k: 0)
        seen = set()
        for k, s in enumerate(meta["substeps"]):
            ch = s.get("chapter", p)
            if ch in seen:
                continue
            seen.add(ch)
            t0 = offsets[p] + (s["start_frame"] + before(k)) / meta["fps"]
            name = s["caption"] if s.get("card") else (s.get("label") or s.get("caption", ""))
            name = re.sub(r"\s+", " ", name.split("|")[0]).strip()
            name = RENAME.get((p, name), name)
            label = titles[p] if len(seen) == 1 else f"{titles[p].split(' · ')[0]} · {name}"
            if not chapters or t0 - chapters[-1][0] >= 10.5:
                chapters.append((t0, label[:90]))
    chapters.append((offsets["lf_outro"], "What is checked, and what is not"))
    txt = "\n".join(f"{_mmss(t)} {name}" for t, name in chapters)
    (OUT / "longform_chapters.txt").write_text(txt + "\n")
    holds = {p: round(sum(pl["ext"].values()) / metas[p]["fps"], 1) for p, pl in plans.items()}
    (OUT / "longform.json").write_text(json.dumps(dict(parts=parts, offsets_s=offsets, total_s=round(total, 2),
                                                       held_for_narration_s=holds, narration=placed,
                                                       chapters=[[round(t, 2), n] for t, n in chapters]), indent=1,
                                                  ensure_ascii=False) + "\n")
    pushed = [q for q in placed if q["pushed_s"] > 0.5]
    print(f"sop_longform.mp4: {total / 60:.1f} min, {len(placed)} lines, {len(chapters)} chapters; held for the "
          f"narration (s): {holds}; {len(pushed)} lines started more than 0.5 s late")
    for q in pushed:
        print("  ", q)


def _ts(t: float) -> str:
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}".replace(".", ",")


def _mmss(t: float) -> str:
    m, s = divmod(int(t), 60)
    h, m = divmod(m, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


# =================================================================================================== check
def check(model_size: str = "base.en"):
    import jiwer
    import soundfile as sf
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    lines = load_narration()
    wavs = tts(lines)
    m = WhisperModel(model_size, device="cpu", compute_type="int8")
    rows = []
    for ln, w in zip(lines, wavs):
        y, sr = sf.read(str(w), dtype="float32")
        y16 = resample_poly(y, 2, 3).astype(np.float32)
        segs, _ = m.transcribe(y16, language="en", beam_size=5)
        heard = " ".join(s.text for s in segs).strip()
        a, b = _norm(spoken(ln["text"])), _norm(heard)
        rows.append(dict(text=ln["text"], heard=heard, wer=round(jiwer.wer(a, b), 3)))
    bad = [r for r in rows if r["wer"] > 0.15]
    (OUT / "narration_check.json").write_text(json.dumps(dict(model=model_size, lines=len(rows),
                                                              mean_wer=round(float(np.mean([r["wer"] for r in rows])), 3),
                                                              flagged=bad, rows=rows), indent=1) + "\n")
    print(f"{len(rows)} lines, mean WER {np.mean([r['wer'] for r in rows]):.3f}, {len(bad)} over 0.15")
    for r in bad:
        print("  ", r)


def _norm(s: str) -> str:
    from num2words import num2words
    s = s.replace("°", " degrees").replace("%", " percent ")
    s = re.sub(r"(?<=[A-Za-z])(?=\d)", " ", s)
    s = re.sub(r"(\d),(\d{3})", r"\1\2", s)
    s = re.sub(r"\d+(\.\d+)?", lambda m: " " + num2words(float(m.group()) if "." in m.group() else int(m.group()))
               + " ", s)
    s = re.sub(r"(?<=[A-Z])-(?=[A-Z])", "", s)                   # ICP-OES -> ICPOES
    s = re.sub(r"(?<=[A-Z])(?=\d)|(?<=\d)(?=[A-Z])", " ", s)       # HV0.5 -> HV 0.5
    s = s.lower().replace("-", " ")
    s = re.sub(r"[^a-z' ]", " ", s)
    out, single = [], False
    for w in s.split():                       # letters said one by one, written as one word: i c p -> icp
        one = len(w) == 1 and w != "a"
        if one and single:
            out[-1] += w
        else:
            out.append(w)
        single = one
    return " ".join(out)


def cuts():
    """out/720p/sop0N.mp4: each SOP cut from the narrated long-form at 1280 x 720 (small enough to commit), with its
    own subtitles (out/720p/sop0N.srt) and chapter list (out/720p/sop0N_chapters.txt) on its own clock."""
    lf = json.loads((OUT / "longform.json").read_text())
    parts, off, total = lf["parts"], lf["offsets_s"], lf["total_s"]
    src = MP4 / "sop_longform.mp4"
    dst_dir = OUT / "720p"
    dst_dir.mkdir(exist_ok=True)
    for i, p in enumerate(parts):
        if p not in SOPS:
            continue
        t0 = off[p]
        t1 = off[parts[i + 1]] if i + 1 < len(parts) else total
        dst = dst_dir / f"{p}.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t0:.3f}", "-to", f"{t1:.3f}", "-i", str(src),
                        "-vf", "scale=1280:-2:flags=lanczos", "-c:v", "libx264", "-preset", os.environ.get("CUT_PRESET", "medium"), "-crf",
                        os.environ.get("CUT_CRF", "27"), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "112k",
                        "-movflags", "+faststart", str(dst)], check=True)
        lines = [q for q in lf.get("narration", []) if q["sop"] == p]
        srt = [f"{k}\n{_ts(q['start_s'] - t0)} --> {_ts(q['end_s'] - t0)}\n{q['text']}\n" for k, q in enumerate(lines, 1)]
        (dst_dir / f"{p}.srt").write_text("\n".join(srt))
        chs = [(t - t0, n) for t, n in lf["chapters"] if t0 - 0.01 <= t < t1 - 0.01]
        (dst_dir / f"{p}_chapters.txt").write_text("".join(f"{_mmss(t)} {n}\n" for t, n in chs))
        print(dst.name, f"{(t1 - t0) / 60:.1f} min, {dst.stat().st_size / 1e6:.1f} MB")


def describe():
    """out/youtube_title.txt and out/youtube_description.txt for the long-form, with its chapter list."""
    lf = json.loads((OUT / "longform.json").read_text())
    title = "Measuring what Thermo-Calc calculates: five draft lab SOPs, animated step by step"
    chapters = "".join(f"{_mmss(t)} {n}\n" for t, n in lf["chapters"])
    text = (
        "Five draft standard operating procedures for measuring what Thermo-Calc and pycalphad calculate on aluminium "
        "and copper alloys, animated step by step:\n"
        "01 DSC melting and freezing of atomized powder\n"
        "02 Single tracks and the heat-source fit (LPBF)\n"
        "03 Archimedes density, pores and cracks\n"
        "04 Vickers hardness, eddy-current conductivity and aging\n"
        "05 Composition (ICP-OES) and O/N/H, sent to a contract lab\n\n"
        "The instruments are CAD models sized from each maker's published dimensions, and most of the new ones were "
        "fitted to frames of the real machine. Every frame was checked for collisions. Every number in a data panel "
        "is a synthetic example run through the repository's own analysis code, not a measurement. None of these "
        "procedures has been run on our instruments yet.\n\n"
        "Narration: Kokoro-82M, a synthetic voice.\n\n"
        "SOPs, code, models and the validation table: "
        "https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/263\n\n"
        "Chapters\n" + chapters)
    (OUT / "youtube_title.txt").write_text(title + "\n")
    (OUT / "youtube_description.txt").write_text(text)
    print(title, f"\n{len(text)} characters, {len(lf['chapters'])} chapters")


# =================================================================================================== small copies
def small():
    for p in SOPS:
        src = MP4 / f"{p}.mp4"
        if not src.exists():
            continue
        dst = MP4 / f"{p}_720p.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-vf", "scale=1280:-2", "-c:v", "libx264",
                        "-preset", "slow", "-crf", "27", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(dst)],
                       check=True)
        print(dst.name, f"{dst.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    if sys.argv[1] == "parts":
        parts_cmd(sys.argv[2:])
    else:
        {"cards": cards, "build": build, "check": check, "small": small, "cuts": cuts,
         "describe": describe}[sys.argv[1]]()
