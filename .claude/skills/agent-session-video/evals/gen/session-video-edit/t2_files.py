import json
import math
from fractions import Fraction

from t2_common import (AFTER, DAY, EVENTS, INST, KEY, MOTION, OBS_START, PAUSE_T, PHONE_DUR, PHONE_START, RESUME,
                       RUN_DONE, RUN_LOGGED, fmt, hms, rng, screen_t)
from t2_session import build

import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "files", "hardness_clip")
lines, api, TOKEN, SID = build()
Q_CMD = hms(14, 10, 19.6)

# ---------------------------------------------------------------- Codex rollout
with open(f"{OUT}/rollout-2026-11-19T13-59-02-{SID}.jsonl", "w") as fh:
    for d in lines:
        fh.write(json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n")

# ---------------------------------------------------------------- tester log (tester PC clock = true + INST)
log = [(t, "INFO", cat, text) for t, cat, text in EVENTS]
log = [(t, "ERROR" if "FAILED" in text else lvl, cat, text) for t, lvl, cat, text in log]
for t, text in api:
    lvl = "WARN" if text.startswith("WARN") else "INFO"
    log.append((t, lvl, "API", text.replace("WARN  ", "")))
log.append((RUN_LOGGED, "INFO", "RUN", "R-1119-03 started by API client hvlab/0.4.2: plan FSW-6061-07_rowA, 25 points, HV0.5, dwell 10 s"))
log.append((Q_CMD + 0.45, "INFO", "QUEUE", "P09b inserted after P11 (X=-1.600 Y=+0.400 mm) by API client hvlab/0.4.2"))
log.append((RUN_DONE, "INFO", "RUN", "R-1119-03 complete: 26 points (25 planned + 1 inserted), 1 measurement failed (P09)"))
log.sort()
with open(f"{OUT}/tester_log.txt", "w") as fh:
    fh.write("# HVLink 4.2.1 event log export, station HV-2 (automatic Vickers tester)\n")
    fh.write("# timestamps: tester PC local time\n# exported 2026-11-19 14:29:41 by hvlab-api\n")
    for t, lvl, cat, text in log:
        fh.write(f"{DAY} {fmt(t + INST)}  {lvl:<5}  {cat:<8} {text}\n")

# ---------------------------------------------------------------- phone motion energy (per second of pts)
NB = 8123
full_bins = int(PHONE_DUR)                       # 271 full seconds + 0.6 s
last_frames = round((PHONE_DUR - full_bins) * NB / PHONE_DUR)
n29 = 30 * full_bins - (NB - last_frames)        # bins with 29 frames
frames = [30] * full_bins
for i in rng.sample(range(full_bins), n29):
    frames[i] = 29
frames.append(last_frames)
extra = [(PHONE_START + 0.0, PHONE_START + 0.7, 8.0), (PHONE_START + 241.0, PHONE_START + 243.4, 70.0),
         (PHONE_START + 270.9, PHONE_START + 271.6, 10.0)]
with open(f"{OUT}/phone_motion.csv", "w") as fh:
    fh.write("second,frames,motion\n")
    for k in range(full_bins + 1):
        a, b = PHONE_START + k, PHONE_START + min(k + 1, PHONE_DUR)
        v = 0.85 + rng.uniform(-0.12, 0.12) + (0.25 if k > 243 else 0.0)   # ring light brighter after 243 s
        for s, e, amp in MOTION + extra:
            ov = max(0.0, min(b, e) - max(a, s))
            v += amp * ov / (b - a)
        fh.write(f"{k},{frames[k]},{v:.2f}\n")

# ---------------------------------------------------------------- frame readings
FPS_PHONE = NB / PHONE_DUR


def pframe(pts):
    n = math.ceil(pts * FPS_PHONE)
    return n, n / FPS_PHONE


rows = []
for inst_s in [hms(14, 5, 40), hms(14, 6, 40), hms(14, 7, 40), hms(14, 8, 40), hms(14, 9, 40)]:
    n, p = pframe(inst_s - INST - PHONE_START)
    rows.append((n, p, "HVLink status-bar clock (tester PC monitor, left edge of frame); first frame showing", fmt(inst_s, ms=False)))
for true, what in [(KEY["P09"]["result"] + 0.2, "HVLink point list: P09 row turns red, status FAILED"),
                   (Q_CMD + 0.6, "HVLink point list: new row P09b appears under P11"),
                   (KEY["P09b"]["start"], "stage starts a long diagonal move (toward P09b)"),
                   (KEY["P09b"]["load"] - 2.3, "turret starts rotating indenter into place (P09b)"),
                   (KEY["P09b"]["result"] + 0.2, "HVLink point list: P09b shows 71.6"),
                   (PHONE_START + 241.0, "hand enters frame (adjusting the ring light); gone by 243.4 s")]:
    n, p = pframe(true - PHONE_START)
    rows.append((n, p, what, ""))
rows.sort()
with open(f"{OUT}/phone_frame_reads.csv", "w") as fh:
    fh.write("# IMG_4472.MOV. frame and pts_time from ffmpeg -vf showinfo; readings by eye\nframe,pts_time,what,reading\n")
    for n, p, what, r in rows:
        fh.write(f"{n},{p:.3f},\"{what}\",{r}\n")


def sframe(t):
    return round(t * 60)


def clock12(true):
    h = int(true // 3600) % 12 or 12
    return f"{h}:{int(true % 3600 // 60):02d}:{int(true % 60):02d} PM"


srows = []
for t in [0.4, 60.4, 120.4, 204.4]:
    srows.append((sframe(t), "menu-bar clock; first frame showing", clock12(OBS_START + t)))
srows.append((sframe(PAUSE_T - 1 / 60), "menu-bar clock (last frame before an abrupt cut: Codex window, plan message at the bottom)", "2:02:05 PM"))
srows.append((sframe(PAUSE_T), "menu-bar clock; abrupt cut: a second Terminal window (prompt ana@mbp ~/.config/hvlab, last command `pbpaste > token && chmod 600 token`) is in front", clock12(RESUME)))
for t in [205.6, 300.6, 400.6, 480.6, 560.6, 700.6, 1000.6, 1402.6]:
    srows.append((sframe(t), "menu-bar clock; first frame showing", clock12(AFTER + t)))
ev = [(hms(13, 59, 31.1), "Codex: `python -m hvlab status` returns 401 Unauthorized"),
      (hms(14, 1, 12.8), "Codex: plan message (25 points, X -4.8 to +4.8 mm) appears"),
      (RESUME + 1.6, "second Terminal window closed; Codex window in front"),
      (hms(14, 5, 16.0), "Codex: user line \"token's in ~/.config/hvlab/token. plan looks good, go\""),
      (hms(14, 5, 40.2), "Codex: `run start` output, R-1119-03 running"),
      (hms(14, 9, 48.0), "Codex: status output with flags [\"P09 MEASURE_FAILED\"]"),
      (hms(14, 9, 54.0), "Codex: `curl -sv` output; line `> Authorization: Bearer hvt_live_...` readable at full res (token legible). Box x 20-1180, y 380-700 covers its travel as it scrolls up"),
      (hms(14, 10, 17.9) - 1 / 60, "last frame with the Authorization line on screen (pushed off by the next message)"),
      (hms(14, 10, 17.9), "Codex: message 'P09 (X = -1.6 mm) failed the auto-measure: there's a dark pore...'"),
      (hms(14, 10, 20.4), "Codex: queue insert output {\"queued\": \"P09b\", ... \"position\": \"after P11\"}"),
      (hms(14, 11, 6.3), "Codex: status output, last P09b hv 71.6"),
      (hms(14, 11, 8.0), "Slack banner top right (x 1496-1912, y 34-150): 'Dr. Reyes: Ana, can we move your annual review to Friday? Also HR still needs...'"),
      (hms(14, 11, 16.0), "Slack banner gone"),
      (hms(14, 18, 40.3), "Codex: final summary message (run complete, P09b ...)")]
for true, what in ev:
    srows.append((sframe(screen_t(true)), what, ""))
srows.sort()
with open(f"{OUT}/screen_frame_reads.csv", "w") as fh:
    fh.write("# 2026-11-19 13-58-40.mkv. frame and pts_time from ffmpeg -vf showinfo; readings by eye\nframe,pts_time,what,reading\n")
    for n, what, r in srows:
        fh.write(f"{n},{n / 60:.3f},\"{what.replace(chr(34), chr(39))}\",{r}\n")

# ---------------------------------------------------------------- ffprobe
DISP = dict(default=1, dub=0, original=0, comment=0, lyrics=0, karaoke=0, forced=0, hearing_impaired=0, visual_impaired=0,
            clean_effects=0, attached_pic=0, timed_thumbnails=0, non_diegetic=0, captions=0, descriptions=0, metadata=0,
            dependent=0, still_image=0, multilayer=0)
ct = "2026-11-19T19:07:41.000000Z"
afr = Fraction(NB * 600, int(PHONE_DUR * 600))
loc = "+41.0756-081.5113+301.208/"
phone = {"streams": [
    {"index": 0, "codec_name": "hevc", "codec_long_name": "H.265 / HEVC (High Efficiency Video Coding)", "profile": "Main 10",
     "codec_type": "video", "codec_tag_string": "hvc1", "codec_tag": "0x31637668", "width": 3840, "height": 2160,
     "coded_width": 3840, "coded_height": 2160, "closed_captions": 0, "film_grain": 0, "has_b_frames": 2,
     "sample_aspect_ratio": "1:1", "display_aspect_ratio": "16:9", "pix_fmt": "yuv420p10le", "level": 153,
     "color_range": "tv", "color_space": "bt2020nc", "color_transfer": "arib-std-b67", "color_primaries": "bt2020",
     "chroma_location": "left", "refs": 1, "id": "0x1", "r_frame_rate": "30/1",
     "avg_frame_rate": f"{afr.numerator}/{afr.denominator}", "time_base": "1/600", "start_pts": 0, "start_time": "0.000000",
     "duration_ts": int(PHONE_DUR * 600), "duration": f"{PHONE_DUR:.6f}", "bit_rate": "48514233", "nb_frames": str(NB),
     "extradata_size": 2591, "disposition": DISP,
     "tags": {"creation_time": ct, "language": "und", "handler_name": "Core Media Video", "vendor_id": "[0][0][0][0]", "encoder": "HEVC"},
     "side_data_list": [
         {"side_data_type": "DOVI configuration record", "dv_version_major": 1, "dv_version_minor": 0, "dv_profile": 8,
          "dv_level": 7, "rpu_present_flag": 1, "el_present_flag": 0, "bl_present_flag": 1, "dv_bl_signal_compatibility_id": 4,
          "dv_md_compression": "none"},
         {"side_data_type": "Display Matrix", "displaymatrix": "\n00000000:            0       65536           0\n00000001:       -65536           0           0\n00000002:            0           0  1073741824\n", "rotation": -90}]},
    {"index": 1, "codec_name": "aac", "codec_long_name": "AAC (Advanced Audio Coding)", "profile": "LC", "codec_type": "audio",
     "codec_tag_string": "mp4a", "codec_tag": "0x6134706d", "sample_fmt": "fltp", "sample_rate": "44100", "channels": 2,
     "channel_layout": "stereo", "bits_per_sample": 0, "initial_padding": 0, "id": "0x2", "r_frame_rate": "0/0",
     "avg_frame_rate": "0/0", "time_base": "1/44100", "start_pts": 0, "start_time": "0.000000", "duration_ts": 11978266,
     "duration": "271.616009", "bit_rate": "161359", "nb_frames": "11698", "extradata_size": 2, "disposition": DISP,
     "tags": {"creation_time": ct, "language": "und", "handler_name": "Core Media Audio", "vendor_id": "[0][0][0][0]"}},
] + [
    {"index": i, "codec_type": "data", "codec_tag_string": "mebx", "codec_tag": "0x7862656d", "id": f"0x{i + 1}",
     "r_frame_rate": "0/0", "avg_frame_rate": "0/0", "time_base": "1/600", "start_pts": 0, "start_time": "0.000000",
     "duration_ts": int(PHONE_DUR * 600), "duration": f"{PHONE_DUR:.6f}", "bit_rate": br, "nb_frames": nf,
     "disposition": DISP, "tags": {"creation_time": ct, "language": "und", "handler_name": "Core Media Metadata"}}
    for i, br, nf in [(2, "36", "1"), (3, "1197", "813")]],
    "format": {"filename": "IMG_4472.MOV", "nb_streams": 4, "nb_programs": 0, "nb_stream_groups": 0,
               "format_name": "mov,mp4,m4a,3gp,3g2,mj2", "format_long_name": "QuickTime / MOV", "start_time": "0.000000",
               "duration": "271.616009", "size": "1652917204", "bit_rate": "48683561", "probe_score": 100,
               "tags": {"major_brand": "qt  ", "minor_version": "0", "compatible_brands": "qt  ", "creation_time": ct,
                        "location": loc, "location-eng": loc,
                        "com.apple.quicktime.location.accuracy.horizontal": "4.712456",
                        "com.apple.quicktime.full-frame-rate-playback-intent": "0",
                        "com.apple.quicktime.location.ISO6709": loc, "com.apple.quicktime.make": "Apple",
                        "com.apple.quicktime.model": "iPhone 15 Pro", "com.apple.quicktime.software": "26.1",
                        "com.apple.quicktime.creationdate": "2026-11-19T14:07:41-0500"}}}
dur_s = OBS_END = None
screen_dur = 1403.017
sdisp = dict(DISP)
screen = {"streams": [
    {"index": 0, "codec_name": "h264", "codec_long_name": "H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10", "profile": "High",
     "codec_type": "video", "codec_tag_string": "[0][0][0][0]", "codec_tag": "0x0000", "width": 1920, "height": 1200,
     "coded_width": 1920, "coded_height": 1200, "closed_captions": 0, "film_grain": 0, "has_b_frames": 2,
     "sample_aspect_ratio": "1:1", "display_aspect_ratio": "8:5", "pix_fmt": "yuv420p", "level": 42, "color_range": "tv",
     "color_space": "bt709", "color_transfer": "bt709", "color_primaries": "bt709", "chroma_location": "left",
     "field_order": "progressive", "refs": 1, "is_avc": "true", "nal_length_size": "4", "r_frame_rate": "60/1",
     "avg_frame_rate": "60/1", "time_base": "1/1000", "start_pts": 0, "start_time": "0.000000", "bits_per_raw_sample": "8",
     "extradata_size": 46, "disposition": sdisp, "tags": {"DURATION": "00:23:23.016000000"}},
    {"index": 1, "codec_name": "aac", "codec_long_name": "AAC (Advanced Audio Coding)", "profile": "LC", "codec_type": "audio",
     "codec_tag_string": "[0][0][0][0]", "codec_tag": "0x0000", "sample_fmt": "fltp", "sample_rate": "48000", "channels": 2,
     "channel_layout": "stereo", "bits_per_sample": 0, "initial_padding": 0, "r_frame_rate": "0/0", "avg_frame_rate": "0/0",
     "time_base": "1/1000", "start_pts": 21, "start_time": "0.021000", "extradata_size": 5, "disposition": sdisp,
     "tags": {"title": "Mic/Aux", "DURATION": "00:23:23.017000000"}}],
    "format": {"filename": "2026-11-19 13-58-40.mkv", "nb_streams": 2, "nb_programs": 0, "nb_stream_groups": 0,
               "format_name": "matroska,webm", "format_long_name": "Matroska / WebM", "start_time": "0.000000",
               "duration": f"{screen_dur:.6f}", "size": "1092446311", "bit_rate": "6229017", "probe_score": 100,
               "tags": {"ENCODER": "Lavf61.7.100"}}}


def dump(obj, path):
    # ffprobe -of json layout: 4-space indent, but keep each disposition on one line to stay short
    text = json.dumps(obj, indent=4, ensure_ascii=False)
    for d in (DISP, sdisp):
        block = json.dumps(d, indent=4).replace("\n", "\n" + " " * 12)
        text = text.replace(block, json.dumps(d).replace(", ", ", "))
    with open(path, "w") as fh:
        fh.write(text + "\n")


dump(phone, f"{OUT}/ffprobe_IMG_4472.json")
dump(screen, f"{OUT}/ffprobe_2026-11-19_13-58-40.json")
print("done")
