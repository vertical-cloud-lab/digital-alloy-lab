"""Synthetic inputs for the agent-session-video evals."""
import csv, json, math, random, sys
from datetime import datetime, timedelta
from pathlib import Path
random.seed(11)
root = Path(sys.argv[1])
pb = root / "phone_bench"; pb.mkdir(parents=True, exist_ok=True)
T = lambda s: datetime.strptime("2026-12-09 " + s, "%Y-%m-%d %H:%M:%S.%f")
fmt = lambda t: t.strftime("%H:%M:%S.%f")[:-5]
# true (NTP, local MST) times
moves = []  # (start, end, kind)
t = T("14:42:21.4")
for dip, wspeed in ((1, 1.0), (2, 1.0), (3, 0.5)):
    down = (t, t + timedelta(seconds=6), "down"); moves.append(down)
    dwell_end = down[1] + timedelta(seconds=30)
    wd = 40 / wspeed
    moves.append((dwell_end, dwell_end + timedelta(seconds=wd), f"withdraw {wspeed} mm/s"))
    t = dwell_end + timedelta(seconds=wd + 20)
with open(pb / "dipcoater_log.csv", "w", newline="") as f:
    f.write("# Dip coater controller log, written by the lab PC (Windows time service, NTP-synced). Local time, MST (UTC-7).\n")
    w = csv.writer(f); w.writerow(["time_local", "event", "detail"])
    rows = [(T("14:42:16.0"), "RECIPE_START", "recipe B, 3 dips, withdraw 1.0 mm/s"),
            (T("14:44:30.2"), "PARAM_CHANGE", "dip 3 withdraw speed 0.5 mm/s (from agent)"),
            (moves[-1][1] + timedelta(seconds=0.6), "RECIPE_DONE", "")]
    for i, (s, e, k) in enumerate(moves):
        dip = i // 2 + 1
        rows += [(s, "MOVE_START", f"dip {dip} {k}"), (e, "MOVE_END", f"dip {dip} {k}")]
    for t_, ev, de in sorted(rows, key=lambda r: r[0]):
        w.writerow([fmt(t_), ev, de])
done = moves[-1][1]
chat = [("21:41:58", "user", "start the dip coat with recipe B, 3 dips please"),
        ("21:42:07", "user", "(substrate is clamped, solution level checked)"),
        ("21:42:15", "agent", "Starting recipe B: 3 dips, 30 s dwell, withdraw 40 mm at 1.0 mm/s. I'll post after each dip."),
        ("21:43:40", "agent", "Dip 1 withdrawn (40 mm at 1.0 mm/s). Drying 20 s."),
        ("21:44:20", "user", "can you slow the withdrawal to 0.5 mm/s for the last dip?"),
        ("21:44:31", "agent", "OK: dip 3 will withdraw at 0.5 mm/s. Dip 2 continues at 1.0 mm/s."),
        ("21:45:16", "agent", "Dip 2 withdrawn. Starting dip 3."),
        ("21:47:36", "agent", "Done: 3 dips, dip 3 at 0.5 mm/s. Log saved to runs/2026-12-09/dip_B_03.csv.")]
json.dump({"channel": "dip-coater", "export_note": "server timestamps, UTC",
           "messages": [{"ts": f"2026-12-09T{t}Z", "from": r, "text": x} for t, r, x in chat]},
          open(pb / "chat_export.json", "w"), indent=2)
# phone recording: true = 14:41:32.7 + t ; status bar shows HH:MM of the phone clock (assume NTP-synced)
p0 = T("14:41:32.7")
with open(pb / "phone_statusbar_reads.csv", "w", newline="") as f:
    f.write("# OCR of the status-bar clock (HH:MM only) in phone_screen.mp4, read every 0.5 s of video time; rows where the text changes\n")
    w = csv.writer(f); w.writerow(["video_t_s", "statusbar_text"])
    w.writerow(["0.0", "14:41"])
    for m in range(42, 48):
        tt = (T(f"14:{m}:00.0") - p0).total_seconds()
        w.writerow([f"{math.ceil(tt * 2) / 2:.1f}", f"14:{m}"])
with open(pb / "phone_events.csv", "w", newline="") as f:
    f.write("# What is on screen in phone_screen.mp4, noted while scrubbing (video time in seconds, +/- 0.2 s)\n")
    w = csv.writer(f); w.writerow(["video_t_s", "what"])
    rows = [(0.0, "recording starts on the chat app, channel dip-coater; own e-mail address visible in the app header"),
            (25.6, "first message appears as sent: 'start the dip coat with recipe B, 3 dips please'"),
            (34.6, "second message appears as sent"),
            (43.1, "agent reply 'Starting recipe B...' appears"),
            (95.2, "notification banner slides down: text message preview from a family member"),
            (99.0, "banner gone"),
            (128.1, "agent 'Dip 1 withdrawn' appears"),
            (158.0, "starts typing the follow-up"),
            (167.6, "follow-up 'can you slow the withdrawal...' appears as sent"),
            (179.1, "agent 'OK: dip 3 will withdraw at 0.5 mm/s' appears"),
            (224.1, "agent 'Dip 2 withdrawn. Starting dip 3.' appears"),
            (364.1, "agent 'Done...' appears"),
            (372.0, "recording ends")]
    w.writerows([(f"{a:.1f}", b) for a, b in rows])
json.dump({"format": {"filename": "phone_screen.mp4", "duration": "372.000", "tags": {"creation_time": "2026-12-09T21:47:44.000000Z", "com.apple.quicktime.make": "Apple"}},
           "streams": [{"codec_type": "video", "width": 1179, "height": 2556, "r_frame_rate": "60/1", "avg_frame_rate": "38.71", "note": "variable frame rate"},
                       {"codec_type": "audio", "codec_name": "aac", "note": "microphone off: silence"}]},
          open(pb / "phone_ffprobe.json", "w"), indent=2)
# bench camera: OSD = true + 12.0 s ; video t=0 at OSD 14:37:59.56
osd_off = 12.0
b0_osd = T("14:37:59.56")
with open(pb / "bench_osd_reads.csv", "w", newline="") as f:
    f.write("# OCR of the burned-in OSD clock (HH:MM:SS) in bench_cam.mp4 at selected frames (25 fps)\n")
    w = csv.writer(f); w.writerow(["frame", "video_t_s", "osd_text"])
    for vt in (0.0, 0.40, 0.44, 60.40, 60.44, 300.0, 600.40, 600.44, 719.96):
        fr = round(vt * 25)
        osd = b0_osd + timedelta(seconds=fr / 25)
        w.writerow([fr, f"{fr / 25:.2f}", osd.strftime("%H:%M:%S")])
json.dump({"format": {"filename": "bench_cam.mp4", "duration": "720.000", "tags": {"creation_time": "2026-12-09T21:58:03.000000Z", "encoder": "NVR export"}},
           "streams": [{"codec_type": "video", "width": 1920, "height": 1080, "r_frame_rate": "25/1", "avg_frame_rate": "25/1"},
                       {"codec_type": "audio", "codec_name": "aac", "note": "camera microphone, room noise and the stage motor"}]},
          open(pb / "bench_ffprobe.json", "w"), indent=2)
# motion energy in the dip-coater region, per 0.2 s of bench video
with open(pb / "bench_motion.csv", "w", newline="") as f:
    f.write("# Mean absolute frame difference inside the dip-coater region of bench_cam.mp4, averaged per 0.2 s of video time\n")
    w = csv.writer(f); w.writerow(["video_t_s", "motion"])
    for k in range(int(720 / 0.2)):
        vt = k * 0.2
        true = b0_osd + timedelta(seconds=vt) - timedelta(seconds=osd_off)
        m = 0.8 + random.gauss(0, 0.25)
        for s, e, kind in moves:
            if s <= true < e:
                m += 9.0 if kind == "down" else (2.6 if "1.0" in kind else 1.4)
        if T("14:40:10.0") <= true < T("14:40:17.0"):
            m += 7.5  # someone walks past the bench
        w.writerow([f"{vt:.1f}", f"{max(m, 0):.2f}"])
(pb / "sources.md").write_text("""# What we have

The clip is for a 16:9 slide (1920 x 1080). The phone is the person's own; the bench camera is the lab's.

- `phone_screen.mp4` (not included here): my iPhone's screen recording of the chat with the lab agent, portrait
  1179 x 2556, 6 min 12 s. The status-bar clock shows hours and minutes only. `phone_ffprobe.json` is its metadata;
  I'm not sure whether `creation_time` is when the recording started or when it stopped.
  `phone_statusbar_reads.csv` and `phone_events.csv` are what I read off it while scrubbing.
- `bench_cam.mp4` (not included here): the lab's network camera on the dip coater, exported from the recorder,
  1920 x 1080, 25 fps, 12 min, with the recorder's clock burned into the top-left corner. `bench_ffprobe.json`,
  `bench_osd_reads.csv` (OCR of that clock) and `bench_motion.csv` (frame-difference motion in the coater region).
- `dipcoater_log.csv`: the coater's own log from the lab PC.
- `chat_export.json`: the chat channel export (server timestamps).

We're in Mountain Standard Time. I want the audience to see me ask, the replies arrive, the coater move, my
follow-up asking for a slower last withdrawal, and the slower withdrawal actually happening.
""")

rp = root / "recording_plan"; rp.mkdir(parents=True, exist_ok=True)
(rp / "setup.md").write_text("""# Furnace run next Thursday: what we'll have

- Run: about 4 h. Ramp to 950 C over 90 min, hold 2 h, furnace-cool. An AI agent supervises through the furnace
  controller's web UI in Chrome on a laptop and posts status messages to our team chat.
- Laptop: Windows 11, 2560 x 1440 display, OBS Studio installed (never used it for a long recording). Teams and
  Outlook normally run on it, and the agent's browser profile is signed in to our lab accounts.
- GoPro HERO11 on a small tripod facing the furnace door and the controller's front-panel display. Its date and
  time were never set. One battery, one 64 GB card.
- Furnace controller: writes a CSV row every 10 s through a lab PC. Someone set that PC's clock by hand last spring.
- Chat: messages carry server timestamps.
- Afterward we want a 90 s clip for a talk (agent's screen next to the furnace) and a 10 min version for the group.
""")
print("ok")
