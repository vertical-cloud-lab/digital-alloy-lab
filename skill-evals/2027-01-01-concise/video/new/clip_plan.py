#!/usr/bin/env python3
"""Edit plan for the hardness-map newsletter clip -> make_clip.sh, log_strip.ass, edl.json.

    python3 -I clip_plan.py hardness_clip/tester_log.txt

Edit EDL (or an offset) below and re-run; it rewrites all three files. It renders nothing.

Every time here is on one reference clock: the MacBook's clock in EST (UTC-5), which is the
menu-bar clock in the OBS recording and, minus 5 h, the UTC timestamps in the Codex session file.
Offsets and their anchors are derived by sync_check.py; see sync_notes.md.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FPS = 30
W, H = 1920, 1080
PANEL_H = 900                 # panels above, tester-log strip below (y 900-1080)
PHONE_W = 506                 # portrait phone (1080x1920 after prep) fitted to 900 px tall
GAP = 8
CODEX_W = W - PHONE_W - GAP   # 1406


def clock(s):
    h, m, x = s.split(":")
    return int(h) * 3600 + int(m) * 60 + float(x)


def hhmmss(x, dec=1):
    h, r = divmod(x, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:0{3 + dec}.{dec}f}"


# ---- sources: reference = t0 + t in each file ------------------------------------------------
# OBS screen recording, 60 fps CFR, 1920x1200. OBS was paused, so two pieces with two offsets.
# Menu-bar clock ticks (12 reads) plus 10 Codex events shown 0.10 s after their session
# timestamps, in both pieces: +/- 0.1 s.
SCREEN_PIECES = [(0.0, 205.0, clock("13:58:40.60")),        # (t from, t to, ref at t = 0)
                 (205.0, 1403.0, clock("14:01:47.40"))]
# Tester PC clock (HVLink log, and the status-bar clock seen in the phone video) is slow:
# 17 hvlab/curl calls bracket the API line each produced: 126.05-126.60 s.
TESTER_TO_REF = 126.33
# iPhone, portrait 2160x3840 after rotation, HLG HDR, variable frame rate (29.91 fps average).
# HVLink status-bar clock ticks put t = 0 at tester 14:05:34.69 (spread 0.02 s); the stage's
# move to P09b starts 0.02 s after its log line; + TESTER_TO_REF. creation_time 14:07:41 agrees.
PHONE_T0 = clock("14:05:34.69") + TESTER_TO_REF             # 14:07:41.02
PHONE_END = 271.6

# Privacy covers, applied once to the whole screen recording in `prep` (source seconds,
# 1920x1200 pixels). Box = the reported area plus a 10 px margin.
COVERS = [
    ("Authorization: Bearer line from curl -sv, over its whole scroll", 486.40, 510.55,
     (10, 370, 1180, 340)),
    ("Slack notification banner (seen at 560.6, not at 558.9; gone by 568.6)", 558.80, 568.70,
     (1486, 24, 434, 136)),
    ("second Terminal window after the OBS pause (user@host prompt, token file)", 204.99,
     206.70, None),                                          # None = whole frame to black
]

# ---- the edit: one entry per beat, reference-clock window and playback speed ------------------
# layout "full": Codex across the whole width (no tester footage exists for these windows);
# "split": Codex left, phone right. Every panel and the log strip play the same window.
EDL = [
    dict(id="b01", start="13:59:10.0", end="13:59:23.0", speed=2, layout="full",
         what="your request is sent to Codex (25 points, HV0.5; re-indent a failed point "
              "once, 0.4 mm over in Y, without asking)"),
    dict(id="b02", start="14:01:11.0", end="14:01:32.0", speed=6, layout="full",
         what="Codex's plan (25 points, X -4.8 to +4.8 mm); it asks for the tester token"),
    dict(id="b03", start="14:05:15.0", end="14:05:51.0", speed=12, layout="full",
         what="'plan looks good, go'; Codex starts run R-1119-03"),
    dict(id="b04", start="14:08:25.0", end="14:09:37.0", speed=24, layout="split",
         what="P07 and P08 indented and measured, P09 indented"),
    dict(id="b05", start="14:09:37.0", end="14:09:51.0", speed=1, layout="split",
         what="P09 fails the auto-measure (red ERROR line); 7 s later Codex's poll shows the flag"),
    dict(id="b06", start="14:09:51.0", end="14:10:16.0", speed=5, layout="split",
         what="Codex fetches the P09 image and looks at it (token line covered); the tester "
              "carries on with P10 and P11"),
    dict(id="b07", start="14:10:16.0", end="14:10:24.0", speed=1, layout="split",
         what="Codex explains the pore and queues P09b; QUEUE line, P09b row in HVLink"),
    dict(id="b08", start="14:10:24.0", end="14:10:33.6", speed=4, layout="split",
         what="P11 finishes its dwell; turret back to the objective"),
    dict(id="b09", start="14:10:33.6", end="14:11:03.0", speed=1, layout="split",
         what="P09b: long diagonal move, turret, 10 s dwell, measure: HV0.5 = 71.6"),
    dict(id="b10", start="14:11:03.0", end="14:11:12.0", speed=2, layout="split",
         what="Codex polls and confirms 'P09b measured cleanly: 71.6' (Slack banner covered)"),
    dict(id="b11", start="14:11:12.0", end="14:12:12.0", speed=20, layout="split",
         what="back on the row: P12, P13, P14 (the phone stops at 14:12:12.6, in P14's dwell)"),
    dict(id="b12", start="14:17:12.0", end="14:17:40.0", speed=4, layout="full",
         what="P25 measured, RUN complete (26 points, P09 failed); Codex pulls the results "
              "CSV; fade out"),
]
DIP = 6          # frames of fade to black on each side of a cut forward in time
END_FADE = 1.0   # s, fade out at the end of the clip
LOG_LINES = 3    # lines in the rolling log tail


# ---- tester log -> strip lines ----------------------------------------------------------------
def shorten(src, msg):
    """One log line for the strip: no date, ms, LAN addresses or focus heights; <= 70 chars."""
    msg = re.sub(r" from \d+\.\d+\.\d+\.\d+ \((.*?)\)", r" from \1", msg)
    msg = re.sub(r"for client \d+\.\d+\.\d+\.\d+ \((.*?)\)", r"for client \1", msg)
    msg = re.sub(r"(FAILED: )?AF ok z=[\d.]+ mm; ", r"\1", msg)
    msg = msg.replace(" by API client hvlab/0.4.2", " by API client")
    msg = msg.replace("started by API client: plan ", "started: ")
    msg = msg.replace(", dwell 10 s", ", 10 s") if src == "RUN" else msg
    msg = re.sub(r"complete: 26 points \(25 planned \+ 1 inserted\), 1 measurement failed",
                 "complete: 25 planned + 1 inserted, 1 failed", msg)
    return f"{src:<8}{msg}".replace("{", "(").replace("}", ")").replace("\\", "/")


def read_log(path):
    rows = []
    for line in open(path, encoding="utf-8"):
        m = re.match(r"\S+ (\d\d:\d\d:\d\d\.\d+)\s+(\w+)\s+(\w+)\s+(.*)", line)
        if not m:
            continue
        lvl, src, msg = m.group(2), m.group(3), m.group(4).strip()
        kind = ("error" if lvl == "ERROR" else "warn" if lvl == "WARN" else
                "queue" if src == "QUEUE" else "run" if src == "RUN" else "normal")
        rows.append(dict(ref=clock(m.group(1)) + TESTER_TO_REF, src=src, msg=msg, kind=kind,
                         text=shorten(src, msg)))
    return rows


def level(speed):
    """Which log lines a beat shows: all at <= 2x, fewer as the speed rises."""
    return "all" if speed <= 2 else "mid" if speed <= 8 else "key"


def shown(row, lvl):
    if lvl == "all" or row["kind"] != "normal":
        return True
    status_poll = row["src"] == "API" and re.fullmatch(r"GET /api/v1/(status|runs/R-\d+-\d+)",
                                                       row["msg"])
    if lvl == "mid":
        return not (row["src"] == "TURRET" or "unload complete" in row["msg"] or status_poll)
    return row["src"] == "MEASURE" or (row["src"] == "API" and "token accepted" in row["msg"])


# ---- build --------------------------------------------------------------------------------------
def screen_t(ref_a, ref_b):
    for lo, hi, t0 in SCREEN_PIECES:
        if lo <= ref_a - t0 and ref_b - t0 <= hi:
            return ref_a - t0
    sys.exit(f"window {hhmmss(ref_a)}-{hhmmss(ref_b)} is not inside one piece of the recording")


def build(log):
    beats, t_out = [], 0.0
    for i, e in enumerate(EDL):
        a, b = clock(e["start"]), clock(e["end"])
        n = int(round((b - a) / e["speed"] * FPS))
        k = (b - a) * FPS / n                        # exact divisor so n frames span [a, b]
        s = screen_t(a, b)
        for name, c0, c1, _ in COVERS:
            if c1 > s and c0 < s + (b - a) and "second Terminal" in name:
                sys.exit(f"{e['id']} overlaps the blacked-out span after the OBS pause")
        p = None
        if e["layout"] == "split":
            p = a - PHONE_T0
            if p < 0 or b - PHONE_T0 > PHONE_END:
                sys.exit(f"{e['id']} is outside the phone recording")
        prev_b = clock(EDL[i - 1]["end"]) if i else None
        next_a = clock(EDL[i + 1]["start"]) if i + 1 < len(EDL) else None
        beats.append(dict(e, a=a, b=b, n=n, k=k, screen_t=s, phone_t=p,
                          out_start=t_out, out_end=t_out + n / FPS,
                          dip_in=i > 0 and abs(prev_b - a) > 1e-6,
                          dip_out=next_a is not None and abs(next_a - b) > 1e-6))
        t_out += n / FPS
    # visibility of each log line: the level of the beat it falls in, or (for lines in a cut)
    # the level of the next beat, so the tail never jumps at a speed change
    for r in log:
        owner = next((bt for bt in beats if bt["a"] <= r["ref"] < bt["b"]), None) or \
            next((bt for bt in beats if bt["a"] > r["ref"]), beats[-1])
        r["vis"] = shown(r, level(owner["speed"]))
    return beats, t_out


def ass_time(t):
    cs = int(round(t * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


COLORS = {  # ASS &HBBGGRR: (newest line, older lines)
    "normal": ("&HF0F0F0&", "&H8C8C8C&"), "error": ("&H5A5AFF&", "&H4646B4&"),
    "warn": ("&H409AFF&", "&H306CB4&"), "queue": ("&H40C8FF&", "&H308CB4&"),
    "run": ("&H78DC78&", "&H58A058&"),
}


def write_ass(beats, total, log, path):
    ev = [f"Dialogue: 1,{ass_time(0)},{ass_time(total)},Caption,,0,0,0,,"
          "{\\an9\\pos(1890,908)}tester log"]
    vis = [r for r in log if r["vis"]]
    log_ev, speed_ev = [], []
    for bt in beats:
        # states of the tail inside this beat: at the start, then at each visible line
        times = [bt["out_start"]] + [bt["out_start"] + (r["ref"] - bt["a"]) / bt["k"]
                                     for r in vis if bt["a"] <= r["ref"] < bt["b"]]
        refs = [bt["a"]] + [r["ref"] for r in vis if bt["a"] <= r["ref"] < bt["b"]]
        for j, (t, ref) in enumerate(zip(times, refs)):
            t_end = times[j + 1] if j + 1 < len(times) else bt["out_end"]
            if t_end - t < 0.01:
                continue
            tail = [r for r in vis if r["ref"] <= ref + 1e-9][-LOG_LINES:]
            if not tail:
                continue
            parts = []
            for m, r in enumerate(tail):
                new, old = COLORS[r["kind"]]
                parts.append("{\\c" + (new if m == len(tail) - 1 else old) + "}" + r["text"])
            text = "{\\an1\\pos(40,1066)}" + "\\N".join(parts)
            if log_ev and log_ev[-1][2] == text and abs(log_ev[-1][1] - t) < 0.005:
                log_ev[-1][1] = t_end
            else:
                log_ev.append([t, t_end, text])
        label = "real time" if bt["speed"] == 1 else f"×{bt['speed']:g}"
        speed_ev.append(f"Dialogue: 2,{ass_time(bt['out_start'])},{ass_time(bt['out_end'])},"
                        "Speed,,0,0,0,,{\\an3\\pos(1890,1066)\\fad(150,150)}" + label)
    ev += [f"Dialogue: 0,{ass_time(t0)},{ass_time(t1)},Log,,0,0,0,,{x}" for t0, t1, x in log_ev]
    ev += speed_ev
    head = f"""[Script Info]
; Tester-log strip and speed labels for hardness_map_clip.mp4, in output time.
; Written by clip_plan.py from tester_log.txt (tester clock + {TESTER_TO_REF} s = Mac clock).
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Log,Menlo,42,&H00F0F0F0,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,1,40,0,14,1
Style: Speed,Menlo,46,&H00FFFFFF,&H000000FF,&H00000000,&H78000000,-1,0,0,0,100,100,0,0,1,0,2,3,0,30,14,1
Style: Caption,Menlo,24,&H00808080,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,9,0,30,8,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    path.write_text(head + "\n".join(ev) + "\n", encoding="utf-8")
    return max(len(r["text"]) for r in vis)


SH_HEAD = r'''#!/usr/bin/env bash
# Hardness-map newsletter clip: Codex session | phone video of the tester | tester-log strip.
# Written by clip_plan.py from its edit list; change the EDL there and re-run it rather than
# editing numbers here. Needs ffmpeg 7.x with libzimg (zscale) and libass.
# Run in a folder holding this file, log_strip.ass and the two videos:
#   bash make_clip.sh prep       # privacy-covered screen copy + SDR phone copy (once, a few min)
#   bash make_clip.sh check      # stills of the covers, the crop and the phone colors: look first
#   bash make_clip.sh segments   # one file per beat in segments/
#   bash make_clip.sh final      # join, burn in the log strip -> hardness_map_clip.mp4
#   bash make_clip.sh review     # stills at the sync points + a contact sheet of the clip
set -euo pipefail
SCREEN="2026-11-19 13-58-40.mkv"
PHONE="IMG_4472.MOV"
OUT="hardness_map_clip.mp4"
CODEX_CROP="1920:1200:0:0"   # w:h:x:y of the 1920x1200 screen to show (whole screen: set it
                             # to the Codex window after `check`; see answer.md)
PHONE_CROP="1080:1920:0:0"   # w:h:x:y of the 1080x1920 phone copy (whole frame)
BG=0x101010
ENC="-c:v libx264 -preset medium -crf 14 -pix_fmt yuv420p -r 30 -an -map_metadata -1"
FF="ffmpeg -hide_banner -loglevel error -y"
'''


def write_sh(beats, total, path):
    cov = []
    for name, c0, c1, box in COVERS:
        x, y, w, h = box if box else (0, 0, "iw", "ih")
        col = "black" if box is None else "0x202020"
        cov.append(f"drawbox=x={x}:y={y}:w={w}:h={h}:color={col}@1:t=fill:"
                   f"enable='between(t,{c0:.2f},{c1:.2f})'")
    tonemap = ("zscale=w=1080:h=1920:f=lanczos,zscale=t=linear:npl=100,format=gbrpf32le,"
               "zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,"
               "format=yuv420p")
    L = [SH_HEAD]
    L.append(f'''
prep() {{  # privacy covers burned into a 30 fps copy of the screen; audio dropped everywhere
  $FF -i "$SCREEN" -map 0:v:0 -an -sn -dn -map_metadata -1 -map_metadata:s:v -1 \\
    -vf "{(','+chr(92)+chr(10)+'         ').join(cov)},\\
         fps=30" \\
    -c:v libx264 -preset veryfast -crf 12 -g 30 -pix_fmt yuv420p screen_safe.mp4
  # iPhone: auto-rotated to portrait, halved to 1080x1920, HLG HDR -> SDR BT.709 (zscale),\n  # constant 30 fps, no audio, no GPS or other tags
  $FF -i "$PHONE" -map 0:v:0 -an -sn -dn -map_metadata -1 -map_metadata:s:v -1 \\
    -vf "{tonemap},fps=30" \\
    -c:v libx264 -preset veryfast -crf 14 -g 30 -pix_fmt yuv420p \\
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv phone_sdr.mp4
}}

grab() {{ $FF -ss "$2" -i "$1" -frames:v 1 "$3"; }}

check() {{  # look at these before rendering the beats
  for t in 486.5 490 498 506 510.5 559 561 565 568.6; do grab screen_safe.mp4 $t check_cover_$t.png; done
  for t in 38 160 515 945; do grab screen_safe.mp4 $t check_crop_$t.png; done
  for t in 121 172 200; do grab phone_sdr.mp4 $t check_phone_$t.png; done
}}

seg_full() {{  # out, screen t, read s, setpts divisor, frames, Codex crop, fades
  $FF -ss "$2" -t "$3" -i screen_safe.mp4 -filter_complex "color=c=$BG:s={W}x{H}:r=30[bg];\\
[0:v]setpts=(PTS-STARTPTS)/$4,fps=30,crop=$6,\\
scale={W}:{PANEL_H}:force_original_aspect_ratio=decrease:force_divisible_by=2:flags=lanczos[l];\\
[bg][l]overlay=x=({W}-w)/2:y=({PANEL_H}-h)/2$7[v]" -map "[v]" -frames:v "$5" $ENC "segments/$1.mp4"
}}

seg_split() {{  # out, screen t, phone t, read s, setpts divisor, frames, Codex crop, fades
  $FF -ss "$2" -t "$4" -i screen_safe.mp4 -ss "$3" -t "$4" -i phone_sdr.mp4 \\
    -filter_complex "color=c=$BG:s={W}x{H}:r=30[bg];\\
[0:v]setpts=(PTS-STARTPTS)/$5,fps=30,crop=$7,\\
scale={CODEX_W}:{PANEL_H}:force_original_aspect_ratio=decrease:force_divisible_by=2:flags=lanczos[l];\\
[1:v]setpts=(PTS-STARTPTS)/$5,fps=30,crop=$PHONE_CROP,\\
scale={PHONE_W}:{PANEL_H}:force_original_aspect_ratio=decrease:force_divisible_by=2:flags=lanczos[r];\\
[bg][l]overlay=x=({CODEX_W}-w)/2:y=({PANEL_H}-h)/2[a];\\
[a][r]overlay=x={CODEX_W + GAP}+({PHONE_W}-w)/2:y=({PANEL_H}-h)/2$8[v]" -map "[v]" -frames:v "$6" $ENC "segments/$1.mp4"
}}

segments() {{  # one line per beat; replace "$CODEX_CROP" on a line for a closer crop there
  mkdir -p segments''')
    for bt in beats:
        fades = ""
        if bt["dip_in"]:
            fades += f",fade=t=in:st=0:d={DIP / FPS:.3f}"
        if bt["dip_out"]:
            fades += f",fade=t=out:st={(bt['n'] - DIP) / FPS:.3f}:d={DIP / FPS:.3f}"
        read = bt["b"] - bt["a"] + 2
        sp = f"×{bt['speed']:g}"
        L.append(f"  # {bt['out_start']:5.2f}-{bt['out_end']:5.2f} s  {bt['start']}-{bt['end']}  "
                 f"{sp:>4}  {bt['what'][:70]}")
        if bt["layout"] == "full":
            L.append(f"  seg_full  {bt['id']} {bt['screen_t']:8.3f} {read:6.2f} {bt['k']:9.6f} "
                     f"{bt['n']:4d} \"$CODEX_CROP\" \"{fades}\"")
        else:
            L.append(f"  seg_split {bt['id']} {bt['screen_t']:8.3f} {bt['phone_t']:7.3f} "
                     f"{read:6.2f} {bt['k']:9.6f} {bt['n']:4d} \"$CODEX_CROP\" \"{fades}\"")
    L.append("}\n")
    names = " ".join(f"'{bt['id']}.mp4'" for bt in beats)
    L.append(f'''final() {{  # {total:.2f} s; the strip and the ×N labels come from log_strip.ass
  printf "file %s\\n" {names} > segments/list.txt
  $FF -f concat -safe 0 -i segments/list.txt \\
    -vf "drawbox=x=0:y={PANEL_H}:w={W}:h=2:color=0x2a2a2a@1:t=fill,ass=log_strip.ass,\\
fade=t=in:st=0:d=0.3,fade=t=out:st={total - END_FADE:.2f}:d={END_FADE}" \\
    -an -map_metadata -1 -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -r 30 \\
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \\
    -movflags +faststart "$OUT"
}}
''')
    # review stills: (output time, what to look for)
    def at(bid, dt):
        return next(bt for bt in beats if bt["id"] == bid)["out_start"] + dt
    review = [
        (at("b05", 4.5), "ERROR P09 line just in; tester finishing P09's measure"),
        (at("b05", 11.3), "strip: API GET poll; Codex: status with the P09 flag (0.4 s later)"),
        (at("b07", 4.7), "strip: QUEUE P09b; Codex: queue-insert output"),
        (at("b09", 0.1), "stage still at P11"),
        (at("b09", 2.0), "stage moving toward P09b (move starts at +0.13 s)"),
        (at("b09", 29.0), "strip: MEASURE P09b ... HV0.5=71.6"),
        (at("b10", 3.8), "Codex: 'P09b measured cleanly: 71.6'; no Slack banner"),
    ]
    L.append("review() {  # sync stills, then a contact sheet (one frame per 2 s) for a last scrub")
    for j, (t, what) in enumerate(review, 1):
        L.append(f"  grab \"$OUT\" {t:6.2f} review_{j}.png   # {what}")
    rows = int((total / 2 + 4) // 5)
    L.append(f'  $FF -i "$OUT" -vf "fps=1/2,scale=384:-2,tile=5x{rows}" -frames:v 1 review_contact.png')
    L.append("}\n")
    L.append('case "${1:-}" in\n  prep|check|segments|final|review) "$1" ;;\n'
             '  *) echo "usage: bash make_clip.sh prep|check|segments|final|review"; exit 1 ;;\nesac')
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def main(log_path):
    log = read_log(log_path)
    beats, total = build(log)
    longest = write_ass(beats, total, log, HERE / "log_strip.ass")
    write_sh(beats, total, HERE / "make_clip.sh")
    (HERE / "edl.json").write_text(json.dumps([
        {k: (round(v, 3) if isinstance(v, float) else v) for k, v in bt.items()
         if k not in ("a", "b")} for bt in beats], indent=1) + "\n")
    print(f"total {total:.2f} s, {len(beats)} beats, longest strip line {longest} chars\n")
    print("| # | Out (s) | Clock (EST) | Speed | Screen file t (s) | Phone file t (s) | Layout | What happens |")
    print("|---|---|---|---|---|---|---|---|")
    for bt in beats:
        d = bt["b"] - bt["a"]
        ph = (f"{bt['phone_t']:.2f}-{bt['phone_t'] + d:.2f}" if bt["phone_t"] is not None else "-")
        sp = "1× (real time)" if bt["speed"] == 1 else f"×{bt['speed']:g}"
        lay = "Codex, full width" if bt["layout"] == "full" else "Codex left, phone right"
        print(f"| {bt['id'][1:]} | {bt['out_start']:.2f}-{bt['out_end']:.2f} | "
              f"{bt['start'].removesuffix('.0')}-{bt['end'].removesuffix('.0')} | {sp} | "
              f"{bt['screen_t']:.2f}-{bt['screen_t'] + d:.2f} | {ph} | {lay} | {bt['what']} |")


if __name__ == "__main__":
    main(sys.argv[1])
