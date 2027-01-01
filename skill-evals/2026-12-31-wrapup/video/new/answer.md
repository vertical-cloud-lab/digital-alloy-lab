# Hardness-map clip (run R-1119-03, Thu 19 Nov): edit plan and commands

Nothing is rendered here. Everything below comes from your files. I haven't seen a frame, so the
crop rectangles are starting values; step 1 in section 6 checks them with a few still frames
before you render.

## Bottom line

- **Two of your three clock assumptions don't hold.** The OBS pause (14:02:05.6 to 14:05:12.4)
  left no gap in the file, so everything after it sits 3 min 6.8 s earlier in the file than the
  file name implies. The tester PC's clock runs 2 min 6.3 s slow, so the log times aren't clock
  times. Your phone mapping (creation time 14:07:41 = first frame) is right. Section 2 has the
  corrected mappings.
- **The tester token is in the screen recording anyway.** At 14:09:54 the agent fetched the P09
  image with `curl -v`, which printed the `Authorization: Bearer ...` header. It stays legible for
  24 s, right in the P09 beat. The plan covers it with a filled box. Reissue the token as well:
  it's in the raw recording, it's in plain text in the Codex session file, and it went to the
  model as command output.
- **Also kept out of the clip:** a Slack notification about a personal matter (14:11:08 to
  14:11:16), the second Terminal window that shows for 1.6 s after the pause, the menu bar, the
  phone's GPS location in its metadata, both audio tracks, IP addresses in the log lines, and a
  hand in the phone frame.
- **The clip runs 84.1 s at 1920×1080, 30 fps, with no sound.** 38 s of it plays in real time:
  P09 failing, the agent's diagnosis and re-queue, P09b's move and load, and its measurement.
  The waits between those run at ×2 to ×6 and the rest at ×4 to ×16, always labeled. The whole
  P09 episode at 1× is about 89 s on its own, so it can't all be real time in a 60 to 90 s clip.
- **The phone started at P05 and stopped during P14.** So the request, the "go" and the results
  are Codex only, with the right side black. No tester footage from another moment fills the
  gap.
- **The phone video is HDR** (HLG, BT.2020, Dolby Vision 8.4, portrait). It gets rotated and
  tone-mapped to SDR with zscale and tonemap, which your libzimg build has. Without that it would
  look washed out next to the screen.
- **Don't end on the agent's final summary.** It says P09b measured 68.9 HV0.5, but the log, the
  CSV and the agent's own message at 14:11:10 all say 71.6. 68.9 is P10's value. The clip ends on
  the results CSV instead.

## 1. Sources

| File | Shows | Its clock | Video | Watch out for |
|---|---|---|---|---|
| `2026-11-19 13-58-40.mkv` (OBS) | MacBook screen, Codex in a terminal | macOS menu-bar clock, with seconds | 1920×1200, 60 fps constant, 1403.0 s | The pause, which left no gap in the file; a mic track |
| `IMG_4472.MOV` (iPhone 15 Pro) | Stage and turret, with the HVLink monitor at the left edge | HVLink's status-bar clock in the picture (tester PC clock); file creation time 19:07:41Z = 14:07:41 EST (phone clock) | HEVC 10-bit 3840×2160 rotated -90°, so 2160×3840 portrait; HLG/BT.2020 with Dolby Vision 8.4; variable frame rate (29.9 fps average); 271.6 s | Starts at P05; GPS location tags; audio |
| `tester_log.txt` (HVLink) | Every move, indent, measurement and API request | Tester PC clock | - | Runs 126.3 s slow; client IP address in two lines |
| `rollout-...jsonl` (Codex) | Messages, commands and outputs | Mac clock, in UTC | - | Token in plain text (the curl output) |

## 2. Lining up the clocks

**Reference clock: the MacBook's, in EST (UTC-5).** The Codex session timestamps are that same
clock in UTC, and the menu-bar clock in the screen recording shows it. The phone's own clock agrees
with it (see the table). The tester PC is the odd one out.

| Source | Reference time = | Measured from | Independent check | Uncertainty |
|---|---|---|---|---|
| Screen, file t < 205.000 s | 13:58:40.600 + t | Menu-bar clock ticks at t = 0.400, 60.400, 120.400 and 204.400 s, each giving 13:58:40.600 | The 401 error (t 50.5) and the plan message (t 152.2) appear 0.10 s after their session timestamps | ±0.05 s |
| Screen, file t ≥ 205.000 s | 14:01:47.400 + t | 8 ticks from t = 205.600 to 1402.600 s, each giving 14:01:47.400 | 8 Codex events from the "go" to the final summary, each 0.10 s after its session timestamp | ±0.05 s |
| Codex session | timestamp - 5 h | - | Same clock as the screen | - |
| Tester log | log time + 126.3 s | 17 hvlab and curl requests. Each log line falls between the Codex call and its output, which bounds the offset to 126.05 to 126.60 s. The bound is the same from 13:57 to 14:15, so there is no drift. | The phone: its own clock says it started at 14:07:41, and the HVLink clock in its first frame read 14:05:34.69, a difference of 126.3 s (±1 s) | ±0.3 s |
| Phone | 14:07:40.99 + t (tester clock: 14:05:34.69 + t) | HVLink clock ticks at t = 5.316, 65.300, 125.318, 185.302 and 245.319 s; the five values of t0 agree within 0.02 s | Motion cross-correlation (below). HVLink events appear 0.16 to 0.21 s after their log lines, and the stage starts moving 0.02 s after its move line. The creation time marks the first frame. | ±0.3 s |

**Motion check for the phone.** I turned the log into the motion it should produce: turret
rotations high, stage moves medium, autofocus low, dwell near zero. I averaged that per second
like `phone_motion.csv` and correlated the two at lags from -60 to +140 s in 0.1 s steps.

- The best lag is -0.1 s, with r = 0.84.
- The next-best peaks are one indent cycle away: -26.5 s (r = 0.67) and +26.2 s (r = 0.66). A
  repeating 26.3 s cycle produces exactly that, which is why the HVLink clock, not the motion,
  decides which cycle is the right one.
- Reading the log times as clock times (your first idea) puts the lag at +126.3 s, where
  r = -0.13.

**One event through all four sources: the re-queue.**

1. Codex sends `queue insert` at 14:10:19.6.
2. The tester logs it at 14:08:13.7 tester time, which is 14:10:20.0 on the reference clock.
3. HVLink lists P09b on the phone at t 159.222, which is 14:10:20.2.
4. Codex records the reply at 14:10:20.3 and shows it on screen at 14:10:20.4.

Each step follows the one before.

**Your first idea, checked:**

| Your mapping | Verdict |
|---|---|
| screen t = clock - 13:58:40 | 0.6 s off before the pause and **187.4 s off after it**. It would look for the P09 flag (14:09:48) at t = 668 s, but the flag is at t = 480.6 s. |
| phone t = clock - 14:07:41 | Right to 0.01 s, on the Mac and phone clock. Here the creation time marks the first frame, not the last one (which is at 14:12:12.6), and the HVLink clock confirms it. |
| log times = clock times | No. The tester PC is 2 min 6.3 s slow, so every log line would show up 2 min 6 s before the event it records, and P09's failure would land before the phone started. The PC is on the lab network (the agent talks to it), but its clock isn't synced. |

## 3. Edit list

Every panel plays the same reference-clock window, and the strip shows each log line at its log
time + 126.3 s. From entry 3 to entry 11 time is continuous and only the speed changes. Time is
skipped only at the cuts after entries 1, 2 and 11. The numbers in parentheses in the last column
are output seconds.

| # | Out (s) | Clock (EST) | Speed | Screen file t (s) | Phone file t (s) | What it shows |
|---|---|---|---|---|---|---|
| 1 | 0.0-6.0 | 13:59:09.0-13:59:33.0 | ×4 | 28.40-52.40 | - | Codex only. The request is sent (0.7). hvlab `status` gets a 401 (5.5), and the WARN 401 line appears in the strip (5.35). |
| 2 | 6.0-15.0 | 14:05:14.4-14:05:50.4 | ×4 | 207.00-243.00 | - | Codex only. "token's in ..., plan looks good, go" (6.4); `run start` reports R-1119-03 running (12.5); "I'll poll the status about every 45 s" (14.2). The strip shows token accepted, RUN started and the P01 move. |
| 3 | 15.0-22.2 | 14:07:41.3-14:09:36.5 | ×16 | 353.90-469.10 | 0.31-115.51 | The phone comes in during P05. P06 to P08 are indented and measured, and their MEASURE lines tick by in the strip. Two status polls. P09 moves in (20.8) and is loaded (21.2). |
| 4 | 22.2-36.2 | 14:09:36.5-14:09:50.5 | **×1** | 469.10-483.10 | 115.51-129.51 | The objective swings over P09 (22.2-23.2). ERROR P09 appears in red (26.7) and P09's row turns red on HVLink (26.9). The tester moves on to P10 (26.8). The agent's poll shows the flag (33.7), and it starts fetching the image (35.9). |
| 5 | 36.2-42.7 | 14:09:50.5-14:10:16.5 | ×4 | 483.10-509.10 | 129.51-155.51 | `curl` fetches the P09 image, with the token covered (37.0-44.3). The agent views the image (38.7). P10 is measured (40.4). |
| 6 | 42.7-52.7 | 14:10:16.5-14:10:26.5 | **×1** | 509.10-519.10 | 155.51-165.51 | The diagnosis: a pore on the lower-left tip, so it re-indents at Y = +0.4 mm (44.1). QUEUE P09b appears in green (46.25), P09b appears on HVLink (46.4), and the `queue insert` output appears (46.6). |
| 7 | 52.7-54.3 | 14:10:26.5-14:10:32.9 | ×4 | 519.10-525.50 | 165.51-171.91 | P11 finishes. |
| 8 | 54.3-63.5 | 14:10:32.9-14:10:42.1 | **×1** | 525.50-534.70 | 171.91-181.11 | The long diagonal move to P09b (55.1); the indenter swings in (60.4-62.5); load (62.7). |
| 9 | 63.5-66.3 | 14:10:42.1-14:10:58.9 | ×6 | 534.70-551.50 | 181.11-197.91 | Dwell, unload (65.9), and the objective swings back (66.25). |
| 10 | 66.3-71.1 | 14:10:58.9-14:11:03.7 | **×1** | 551.50-556.30 | 197.91-202.71 | MEASURE P09b ... HV0.5=71.6 (69.5); HVLink shows 71.6 (69.7). |
| 11 | 71.1-78.1 | 14:11:03.7-14:11:17.7 | ×2 | 556.30-570.30 | 202.71-216.71 | The agent's poll (72.4), then "P09b measured cleanly: 71.6 HV0.5. Back on the row with P12." (74.25). |
| 12 | 78.1-84.1 | 14:17:19.5-14:17:43.5 | ×4 | 932.10-956.10 | - | Codex only. Run complete (78.5). The results CSV shows P09 MEASURE_FAILED and P09b 71.6 (80.3). The strip shows RUN complete. Fade out (83.1-84.1). |

- **Real time:** entries 4, 6, 8 and 10, 38 s in all. Entry 5 (the agent fetching and viewing the
  image) runs at ×4 because the token box covers most of the Codex panel then. At 1× it would add
  19.5 s, for a 103.6 s total.
- **The plan message isn't its own beat.** It should still be on screen above the "go" in entry 2
  (check the storyboard). If it isn't, add
  `("14:01:09.0", "14:01:41.0", 4, "codex", "the plan")` after entry 1. That adds 8 s.
- **The ending.** The agent's final summary (14:18:40) gives P09b as 68.9 HV0.5, which is P10's
  value; the log, the CSV and the agent's own message at 14:11:10 all say 71.6. So the clip ends
  on the CSV. If you want the summary in, it needs a correction on screen. Fix it too wherever the
  summary was copied. The summary also calls X = -3.2 mm the advancing side, which nothing in the
  session establishes; check that before the newsletter text quotes it.

## 4. Layout and text

- **Picture area, y 0-900.** On the left is a 1406×900 crop of the screen at (x 0, y 300), shown
  1:1. Then comes an 8 px gap, and on the right the whole phone frame scaled to 506×900. Codex-only
  entries keep the Codex panel where it is and leave the right side black.
- **Strip, y 900-1080.**
  - **What shows:** the last three log lines, newest at the bottom.
  - **Colors:** the newest line is white and older lines gray. ERROR is red, WARN amber, and the
    P09b lines green. The font is Menlo 34.
  - **At ×16 (entry 3):** the strip shows only MEASURE, QUEUE, RUN, WARN and ERROR lines. With
    every line it would turn over five times a second.
  - **Timestamps:** lines keep the tester's own timestamps. These match the HVLink clock in the
    phone picture and the `instrument_time` in the agent's status outputs. The Mac menu bar is
    cropped out, so no clock on screen disagrees with them.
  - **Shortened to fit:**
    - the date and milliseconds are dropped
    - the client IP is removed
    - the autofocus z value is removed from MEASURE lines
    - "by API client hvlab/0.4.2" becomes "by hvlab"
    - the two RUN lines are abbreviated

    These rules are the `SHORTEN` list in the script.
- **Speed label.** `×N` sits at the bottom right of the picture in Menlo Bold 46, white at 78 %
  with a 2 px shadow. There's no label at 1×.
- **Cuts and output.** Hard cuts, a 0.5 s fade in and a 1 s fade out. H.264 High, yuv420p, BT.709,
  no audio, `+faststart`.
- **Legibility.** The Codex text appears at its recorded size.
  1. In `check_screen_514.png`, measure the height of one line of Codex text. About 28 px per line
     is the least that reads on a phone-sized YouTube player.
  2. If lines are smaller, use a smaller crop with the same 1406:900 shape over the newest lines,
     for example `CODEX = (1125, 720, 0, 480)`, which shows them 1.25× larger.
  3. If lines run past the right edge of the yellow frame, use a bigger crop, for example
     `(1640, 1050, 0, 150)`, which shows them at 0.86×.

  The script scales any crop of that shape, and the privacy boxes stay where they are on the
  source.
- **Phone crop (optional, not in the script).** If `check_phone_*.png` show a lot of empty space
  above or below the stage, a tighter phone crop would show the machine bigger. That means a wider
  phone panel and a narrower Codex panel.

## 5. Privacy

| What | Where (file time) | Handling |
|---|---|---|
| Tester API token, legible in the `curl -v` output | Screen t 486.6-510.48 (14:09:54.0-14:10:17.9), in x 20-1180, y 380-700 | A filled black box over x 10-1190, y 370-710 from t 486.5 to 510.6 (clip time 37.0-44.3 s). Reissue the token as well. |
| Slack notification (personal) | Screen t 560.6-568.6 (14:11:08-14:11:16), x 1496-1912, y 34-150 | Outside the crop, which starts at y 300. It's also boxed in entry 11 in case the crop moves up. |
| Second Terminal window after the pause, showing the account and host name and the token-file command | Screen t 205.000-206.6 | Not used. The script refuses any entry that touches t 205.0-206.7. |
| Menu bar | Top ~35 px of the screen | Cropped out |
| Phone metadata: GPS position, device make and model | MOV tags | `-map_metadata -1` on every encode |
| Audio (OBS mic, phone) | Both files | Dropped with `-an` |
| Client IP address | 2 log lines | Removed from the strip |
| Tester IP address and hostname in the `curl -v` lines above the token | Screen t 486.6-510.5 | Low risk, since it's an internal address. Check `check_screen_498.png`, and if these lines show outside the box, raise its top (y and h in `BOXES`). |
| A hand adjusting the ring light | Phone t 241.0-243.4 | Not used. The script refuses any entry that touches it. |

**What I couldn't check without frames:** anything else inside the crop (a Codex header or status
line with your home-folder path, the Dock), what's on the HVLink screen, and the room behind the
tester. The contact sheet in step 4 below is for that. At ×16 a 3 s notification lasts only 6
frames, so also skim the source windows of the sped-up entries (the file times in section 3) in
QuickTime.

## 6. Commands (lab iMac)

Put `make_clip.py` (below) in the folder that holds `hardness_clip/`, `cd` there, and run these
steps:

```sh
# 1. Check the crops before rendering (12 PNG stills, nothing else)
python3 make_clip.py checks > checks.sh && sh checks.sh
#    check_screen_*.png: yellow = what goes in the Codex panel, black = the privacy boxes.
#    Adjust CODEX (and BOXES) in make_clip.py until the yellow frame holds the Codex text and
#    nothing else. check_phone_*.png: the rotated, tone-mapped phone frames.
# 2. The log strip and the speed labels -> overlay.ass
python3 make_clip.py overlay
# 3. Render 12 segments, then the clip (a few minutes; decoding the 4K HEVC is the slow part)
python3 make_clip.py render > render.sh && sh render.sh
# 4. Check the result -> storyboard.png, sync_*.png, contact_sheet.png
python3 make_clip.py review > review.sh && sh review.sh
```

Run the generated scripts with `sh`; pasting them into zsh trips over the `#` comment lines. After
any change to the edit list or the crop, rerun steps 2 to 4. `python3 make_clip.py table` reprints
the table in section 3.

**In step 4, look at these before uploading anywhere:**

- **`sync_*.png`.** In each frame both panels and the strip show the same moment; the comment next
  to each command says what to look for. For example, P09b's row should appear on HVLink within a
  few frames of the `queue insert` output in Codex; by the numbers it comes about 6 frames before
  it. At 1× the phone is good to ±0.3 s (±9 frames).
- **`storyboard.png`** (one frame per entry). Check that the text is readable, the boxes sit over
  the token, and the plan message shows above the "go".
- **`contact_sheet.png` plus one full-screen viewing.** Look for anything private, and check that
  the longest strip line (RUN started, at 12.3 s) fits the frame. If it doesn't, lower the 34 in
  the `Style: Log` line.
- **If the strip font isn't monospaced,** libass didn't find Menlo. Use
  `ass=overlay.ass:fontsdir=/System/Library/Fonts` in the last command of render.sh.
- **If the phone looks too dark or flat** next to the screen, try `tonemap=mobius` instead of
  `hable` in `HDR`.

### make_clip.py

```python
#!/usr/bin/env python3
"""Newsletter / YouTube clip of run R-1119-03 (FSW-6061-07 hardness map, Thu 2026-11-19).

Codex screen recording on the left, the phone video of the tester on the right, the tester
log along the bottom. Every time in this file is on ONE reference clock: the MacBook's clock
in EST (UTC-5). The Codex session file uses the same clock (its timestamps are UTC).

    python3 make_clip.py table              # beat table: output times, clock windows, seeks
    python3 make_clip.py overlay            # writes overlay.ass (log strip + speed labels)
    python3 make_clip.py checks > checks.sh # frames to check the crops before rendering
    python3 make_clip.py render > render.sh # the ffmpeg commands for the clip
    python3 make_clip.py review > review.sh # storyboard, sync frames, contact sheet of the render
Run it in the folder that holds hardness_clip/. Needs Python 3.8+, no packages.
"""
import math
import re
import sys

SRC = "hardness_clip"
SCREEN = SRC + "/2026-11-19 13-58-40.mkv"
PHONE = SRC + "/IMG_4472.MOV"
LOG = SRC + "/tester_log.txt"
OUT = "R-1119-03_hardness_map_1080p30.mp4"
FPS, W, H, TOP = 30, 1920, 1080, 900  # picture area y 0-900, log strip y 900-1080


def clock(s):
    h, m, x = s.split(":")
    return int(h) * 3600 + int(m) * 60 + float(x)


def hms(t, nd=1):
    h, m = int(t // 3600), int(t % 3600 // 60)
    return "%02d:%02d:%0*.*f" % (h, m, 3 + nd, nd, t - h * 3600 - m * 60)


# --- Clocks (how each was measured: answer.md, section 2) -------------------------------
# Screen, OBS, 60 fps constant. OBS was paused from 14:02:05.6 to 14:05:12.4 and the file has
# no gap there, so it needs two offsets: reference = t0 + file time, per part.
SCREEN_PARTS = [
    (0.0, 205.0, clock("13:58:40.6")),     # menu-bar clock ticks at 0.4, 60.4, 120.4, 204.4 s
    (205.0, 1403.0, clock("14:01:47.4")),  # ticks at 205.6 ... 1402.6 s (8 reads)
]
TESTER_TO_REF = 126.3            # reference = tester log time + 126.3 s (+-0.3 s)
PHONE_T0 = clock("14:05:34.69") + TESTER_TO_REF  # = 14:07:40.99; HVLink clock in the picture
PHONE_LEN = 271.6

# --- Privacy: filled boxes in screen pixels, by screen file time (applied before the crop) ----
BOXES = [
    (486.5, 510.6, 10, 370, 1180, 340),    # curl -v output with the bearer token (29196-30629)
    (560.5, 568.7, 1486, 24, 434, 136),    # Slack banner (33636-34115)
]
AVOID = {  # spans never to use (file time, s); segments() refuses an entry that touches one
    "screen": [(205.0, 206.7)],  # second Terminal in front after the pause: account, host, token file
    "phone": [(240.9, 243.5)],   # a hand in the frame, adjusting the ring light
}

# --- Layout ------------------------------------------------------------------------------
LEFT_W, GAP, PHONE_W = 1406, 8, 506  # Codex panel 1406x900 | 8 px gap | phone panel 506x900
CODEX = (1406, 900, 0, 300)  # w, h, x, y of the Codex crop in screen pixels. CHECK IT (checks.sh).
                             # Keep w:h = 1406:900; a smaller crop is scaled up (bigger text).
HDR = ("zscale=w=%d:h=%d:f=lanczos,zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,"
       "tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p" % (PHONE_W, TOP))

# --- Edit list: reference-clock window, speed, layout -------------------------------------
EDL = [
    ("13:59:09.0", "13:59:33.0", 4, "codex", "request sent; hvlab gets 401 (no token yet)"),
    ("14:05:14.4", "14:05:50.4", 4, "codex", "'plan looks good, go'; run R-1119-03 starts"),
    ("14:07:41.3", "14:09:36.5", 16, "split", "P05-P09 indented and measured"),
    ("14:09:36.5", "14:09:50.5", 1, "split", "P09 fails the auto-measure; agent's poll sees it"),
    ("14:09:50.5", "14:10:16.5", 4, "split", "agent fetches and views the P09 image (token boxed)"),
    ("14:10:16.5", "14:10:26.5", 1, "split", "diagnosis (pore on a tip); P09b queued and listed"),
    ("14:10:26.5", "14:10:32.9", 4, "split", "P11 finishes"),
    ("14:10:32.9", "14:10:42.1", 1, "split", "stage moves to P09b, indenter swings in, loads"),
    ("14:10:42.1", "14:10:58.9", 6, "split", "P09b dwell; objective swings back"),
    ("14:10:58.9", "14:11:03.7", 1, "split", "P09b measured: 71.6 HV0.5"),
    ("14:11:03.7", "14:11:17.7", 2, "split", "agent: 'P09b measured cleanly: 71.6 HV0.5'"),
    ("14:17:19.5", "14:17:43.5", 4, "codex", "run complete; results CSV"),
]
FADE_IN, FADE_OUT = 0.5, 1.0


def segments():
    out, segs = 0.0, []
    for k, (a, b, speed, layout, note) in enumerate(EDL, 1):
        a, b = clock(a), clock(b)
        n = int(round((b - a) * FPS / speed))
        part = [p for p in SCREEN_PARTS if p[0] <= a - p[2] and b - p[2] <= p[1]]
        if len(part) != 1:
            sys.exit("entry %d crosses the OBS pause or leaves the recording" % k)
        st = a - part[0][2]
        pt = a - PHONE_T0 if layout == "split" else None
        if pt is not None and not (0 <= pt and b - PHONE_T0 <= PHONE_LEN):
            sys.exit("entry %d is outside the phone video" % k)
        for src, t in (("screen", st), ("phone", pt)):
            if t is not None and any(t < z1 and t + b - a > z0 for z0, z1 in AVOID[src]):
                sys.exit("entry %d uses a private span of the %s video" % (k, src))
        segs.append(dict(k=k, a=a, b=b, speed=speed, layout=layout, note=note, n=n,
                         f=(b - a) * FPS / n, out=out, screen=st, phone=pt))
        out += n / FPS
    return segs


def table():
    print("| # | Out (s) | Clock (EST) | Speed | Layout | Screen file t (s) | Phone file t (s) | Shows |")
    print("|---|---|---|---|---|---|---|---|")
    for s in segments():
        d = s["b"] - s["a"]
        ph = "%.2f-%.2f" % (s["phone"], s["phone"] + d) if s["phone"] is not None else "-"
        print("| %d | %.1f-%.1f | %s-%s | x%g | %s | %.2f-%.2f | %s | %s |" % (
            s["k"], s["out"], s["out"] + s["n"] / FPS, hms(s["a"]), hms(s["b"]), s["speed"],
            s["layout"], s["screen"], s["screen"] + d, ph, s["note"]))
    print("total %.2f s" % sum(s["n"] / FPS for s in segments()))


# --- Log strip and speed labels as ASS subtitles, in output time -------------------------
SHORTEN = [  # for the strip only; tester_log.txt itself is not changed
    (r" ?(from |for client )?\d+\.\d+\.\d+\.\d+ \(hvlab/[\d.]+\)", ""),  # client IP address
    (r"AF ok z=[\d.]+ mm; ", ""),                                        # autofocus height
    (r" by API client hvlab/[\d.]+", " by hvlab"),
    (r" by hvlab: plan ", ": "),
    (r"\(25 planned \+ 1 inserted\), 1 measurement failed", "(25 + 1 inserted), 1 failed"),
]
FAST = 6  # above this speed the strip shows only MEASURE, QUEUE, RUN, WARN and ERROR lines


def log_lines():
    rows = []
    for line in open(LOG, encoding="utf-8"):
        m = re.match(r"\d{4}-\d\d-\d\d (\S+)\s+(\S+)\s+(\S+)\s+(.*)", line.rstrip("\n"))
        if not m:
            continue
        t, lvl, src, msg = clock(m.group(1)), m.group(2), m.group(3), m.group(4)
        for a, b in SHORTEN:
            msg = re.sub(a, b, msg)
        color = ("&H005A5AFF&" if lvl == "ERROR" else "&H0047B3FF&" if lvl == "WARN"
                 else "&H009AFC7C&" if "P09b" in msg else None)  # red, amber, green
        key = lvl != "INFO" or src in ("MEASURE", "QUEUE", "RUN")
        rows.append((t + TESTER_TO_REF, "%s %-5s %-7s %s" % (hms(t), lvl, src, msg), color, key))
    return rows


def cs(t):  # ASS time, floored to centiseconds so an event starts on its own frame
    c = int(math.floor(t * 100 + 1e-6))
    return "%d:%02d:%02d.%02d" % (c // 360000, c // 6000 % 60, c // 100 % 60, c % 100)


def overlay(path="overlay.ass"):
    ev = []
    for s in segments():
        rows = [r for r in log_lines() if s["speed"] <= FAST or r[3]]
        t_end = s["out"] + s["n"] / FPS
        changes = [(s["out"], s["a"])] + [(s["out"] + (r[0] - s["a"]) / s["f"], r[0])
                                          for r in rows if s["a"] < r[0] < s["b"]]
        for i, (t0, ref) in enumerate(changes):
            t1 = changes[i + 1][0] if i + 1 < len(changes) else t_end
            shown = [r for r in rows if r[0] <= ref][-3:]
            for j, (_, text, color, _) in enumerate(shown):
                y = TOP + 16 + 54 * (3 - len(shown) + j)
                c = color or ("&H00FFFFFF&" if j == len(shown) - 1 else "&H009A9A9A&")
                ev.append("Dialogue: 0,%s,%s,Log,,0,0,0,,{\\an7\\pos(28,%d)\\c%s}%s"
                          % (cs(t0), cs(t1), y, c, text))
        if s["speed"] != 1:
            ev.append("Dialogue: 1,%s,%s,Speed,,0,0,0,,{\\an3\\pos(1894,884)\\fad(150,150)}×%g"
                      % (cs(s["out"]), cs(t_end), s["speed"]))
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Log,Menlo,34,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Speed,Menlo,46,&H37FFFFFF,&H000000FF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,0,2,3,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(head + "\n".join(ev) + "\n")
    print("wrote %s: %d events" % (path, len(ev)), file=sys.stderr)


# --- ffmpeg commands (printed as a POSIX sh script; also fine to paste into zsh) -------------
ENC = ("-an -sn -dn -map_metadata -1 -map_chapters -1 -c:v libx264 -pix_fmt yuv420p "
       "-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv")


def box_filters(s, margin=2.0 / FPS):
    """drawbox for each privacy box that overlaps the segment, timed in segment output seconds."""
    d, out = s["b"] - s["a"], ""
    for t0, t1, x, y, w, h in BOXES:
        lo, hi = max(t0, s["screen"]), min(t1, s["screen"] + d)
        if lo < hi:
            out += (",drawbox=x=%d:y=%d:w=%d:h=%d:color=black:t=fill:enable='between(t,%.3f,%.3f)'"
                    % (x, y, w, h, (lo - s["screen"]) / s["f"] - margin, (hi - s["screen"]) / s["f"] + margin))
    return out


def seg_cmd(s):
    d = s["b"] - s["a"]
    cw, ch, cx, cy = CODEX
    if abs(cw * TOP - ch * LEFT_W) > 0.01 * cw * TOP:
        sys.exit("CODEX crop must have the panel's aspect, %d:%d" % (LEFT_W, TOP))
    left = "[0:v]setpts=(PTS-STARTPTS)/%g,fps=%d%s,crop=%d:%d:%d:%d" % (s["f"], FPS, box_filters(s), cw, ch, cx, cy)
    if (cw, ch) != (LEFT_W, TOP):
        left += ",scale=%d:%d:flags=lanczos" % (LEFT_W, TOP)
    inputs = '-ss %.3f -t %g -i "$S"' % (s["screen"], d + 1)
    if s["layout"] == "split":
        inputs += ' -ss %.3f -t %g -i "$P"' % (s["phone"], d + 1)
        graph = (left + ",pad=%d:%d:0:0:black[L];" % (LEFT_W + GAP, TOP)
                 + "[1:v]setpts=(PTS-STARTPTS)/%g,fps=%d,$HDR[R];" % (s["f"], FPS)
                 + "[L][R]hstack=inputs=2,pad=%d:%d:0:0:black,setsar=1[v]" % (W, H))
    else:
        graph = left + ",pad=%d:%d:0:0:black,setsar=1[v]" % (W, H)
    return 'seg seg%02d.mp4 %s -frames:v %d -filter_complex "%s"' % (s["k"], inputs, s["n"], graph)


def render():
    segs = segments()
    total = sum(s["n"] for s in segs) / FPS
    print("#!/bin/sh")
    print("# Generated by make_clip.py. Run with: sh render.sh  (in the folder holding hardness_clip/ and overlay.ass)")
    print("set -e")
    print("S='%s'" % SCREEN)
    print("P='%s'" % PHONE)
    print("HDR='%s'" % HDR)
    print("seg() { out=$1; shift; ffmpeg -hide_banner -y \"$@\" -map '[v]' %s -preset medium -crf 12 \"$out\"; }" % ENC)
    for s in segs:
        print("\n# %d. %s-%s  x%g  %s: %s" % (s["k"], hms(s["a"]), hms(s["b"]), s["speed"], s["layout"], s["note"]))
        print(seg_cmd(s))
    print("\n# Join, burn in the log strip and speed labels, fade in and out")
    print("printf \"file '%s'\\n\" " + " ".join("seg%02d.mp4" % s["k"] for s in segs) + " > segments.txt")
    print('ffmpeg -hide_banner -y -f concat -safe 0 -i segments.txt -vf "ass=overlay.ass,fade=t=in:st=0:d=%g,fade=t=out:st=%.2f:d=%g" %s -preset slow -crf 18 -movflags +faststart %s'
          % (FADE_IN, total - FADE_OUT, FADE_OUT, ENC, OUT))


def out_time(ref):
    for s in segments():
        if s["a"] <= ref < s["b"]:
            return s["out"] + (ref - s["a"]) / s["f"]
    raise ValueError(hms(ref))


SYNC_POINTS = [  # reference times where two sources must agree in the render
    (clock("13:59:31.3"), "Codex shows the 401; strip shows WARN 401 (tester 13:57:24.1)"),
    (clock("14:09:41.3"), "strip: ERROR P09 (tester 14:07:34.7); phone: HVLink row P09 turns red"),
    (clock("14:09:48.1"), "Codex: status output with flags ['P09 MEASURE_FAILED']"),
    (clock("14:10:20.5"), "Codex: queue-insert output; strip: QUEUE P09b; phone: P09b row"),
    (clock("14:10:34.0"), "phone: stage starts the long diagonal move; strip: STAGE P09b"),
    (clock("14:11:02.4"), "phone: HVLink shows P09b 71.6; strip: MEASURE P09b 71.6"),
]


def review():
    segs = segments()
    frames = [int(round(s["out"] * FPS + 0.55 * s["n"])) for s in segs]
    print("#!/bin/sh\nset -e\nV=%s" % OUT)
    print("# one frame per edit-list entry (at 55 % of it), 3 per row")
    print('ffmpeg -hide_banner -y -i "$V" -vf "select=\'%s\',scale=640:-1,tile=3x%d" -fps_mode vfr -frames:v 1 storyboard.png'
          % ("+".join("eq(n,%d)" % f for f in frames), (len(segs) + 2) // 3))
    print("# the sync points: both panels and the strip must agree in each of these frames")
    for t, what in SYNC_POINTS:
        print('ffmpeg -hide_banner -y -ss %.2f -i "$V" -frames:v 1 sync_%04.1f.png   # %s' % (out_time(t), out_time(t), what))
    print("# one frame per second of the clip, for the privacy scrub")
    print('ffmpeg -hide_banner -y -i "$V" -vf "fps=1,scale=320:-1,tile=7x12" -frames:v 1 contact_sheet.png')


def checks():
    cw, ch, cx, cy = CODEX
    marks = "drawbox=x=%d:y=%d:w=%d:h=%d:color=yellow:t=6" % (cx, cy, cw, ch)
    marks += "".join(",drawbox=x=%d:y=%d:w=%d:h=%d:color=black:t=fill" % b[2:] for b in BOXES)
    print("#!/bin/sh\nset -e")
    print("S='%s'\nP='%s'" % (SCREEN, PHONE))
    print("# screen: yellow = the Codex crop, black = the privacy boxes, as they will be applied")
    print('for t in 40 232.8 481 498 514 562.6 950; do\n  ffmpeg -hide_banner -y -ss $t -i "$S" -frames:v 1 -vf "%s" check_screen_$t.png\ndone' % marks)
    print("# phone: rotated, tone-mapped to SDR, full frame at 1080x1920")
    print('for t in 60 120.4 160 175 201.5; do\n  ffmpeg -hide_banner -y -ss $t -i "$P" -frames:v 1 -vf "%s" check_phone_$t.png\ndone'
          % HDR.replace("w=%d:h=%d" % (PHONE_W, TOP), "w=1080:h=1920"))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "table"
    {"table": table, "overlay": overlay, "render": render, "checks": checks, "review": review}[cmd]()
```

### What it generates

`render.sh` holds the ffmpeg commands themselves. Each segment seeks both files to the same
reference-clock window and plays it at the entry's speed. It boxes the token, crops, tone-maps and
rotates the phone (ffmpeg applies the rotation tag on its own), and stacks the two panels. The last
command joins the segments and burns in `overlay.ass`.

```sh
#!/bin/sh
# Generated by make_clip.py. Run with: sh render.sh  (in the folder holding hardness_clip/ and overlay.ass)
set -e
S='hardness_clip/2026-11-19 13-58-40.mkv'
P='hardness_clip/IMG_4472.MOV'
HDR='zscale=w=506:h=900:f=lanczos,zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p'
seg() { out=$1; shift; ffmpeg -hide_banner -y "$@" -map '[v]' -an -sn -dn -map_metadata -1 -map_chapters -1 -c:v libx264 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -preset medium -crf 12 "$out"; }

# 1. 13:59:09.0-13:59:33.0  x4  codex: request sent; hvlab gets 401 (no token yet)
seg seg01.mp4 -ss 28.400 -t 25 -i "$S" -frames:v 180 -filter_complex "[0:v]setpts=(PTS-STARTPTS)/4,fps=30,crop=1406:900:0:300,pad=1920:1080:0:0:black,setsar=1[v]"

# 2. 14:05:14.4-14:05:50.4  x4  codex: 'plan looks good, go'; run R-1119-03 starts
seg seg02.mp4 -ss 207.000 -t 37 -i "$S" -frames:v 270 -filter_complex "[0:v]setpts=(PTS-STARTPTS)/4,fps=30,crop=1406:900:0:300,pad=1920:1080:0:0:black,setsar=1[v]"

# 3. 14:07:41.3-14:09:36.5  x16  split: P05-P09 indented and measured
seg seg03.mp4 -ss 353.900 -t 116.2 -i "$S" -ss 0.310 -t 116.2 -i "$P" -frames:v 216 -filter_complex "[0:v]setpts=(PTS-STARTPTS)/16,fps=30,crop=1406:900:0:300,pad=1414:900:0:0:black[L];[1:v]setpts=(PTS-STARTPTS)/16,fps=30,$HDR[R];[L][R]hstack=inputs=2,pad=1920:1080:0:0:black,setsar=1[v]"

# 4. 14:09:36.5-14:09:50.5  x1  split: P09 fails the auto-measure; agent's poll sees it
seg seg04.mp4 -ss 469.100 -t 15 -i "$S" -ss 115.510 -t 15 -i "$P" -frames:v 420 -filter_complex "[0:v]setpts=(PTS-STARTPTS)/1,fps=30,crop=1406:900:0:300,pad=1414:900:0:0:black[L];[1:v]setpts=(PTS-STARTPTS)/1,fps=30,$HDR[R];[L][R]hstack=inputs=2,pad=1920:1080:0:0:black,setsar=1[v]"

# 5. 14:09:50.5-14:10:16.5  x4  split: agent fetches and views the P09 image (token boxed)
seg seg05.mp4 -ss 483.100 -t 27 -i "$S" -ss 129.510 -t 27 -i "$P" -frames:v 195 -filter_complex "[0:v]setpts=(PTS-STARTPTS)/4,fps=30,drawbox=x=10:y=370:w=1180:h=340:color=black:t=fill:enable='between(t,0.783,6.567)',crop=1406:900:0:300,pad=1414:900:0:0:black[L];[1:v]setpts=(PTS-STARTPTS)/4,fps=30,$HDR[R];[L][R]hstack=inputs=2,pad=1920:1080:0:0:black,setsar=1[v]"

# 6. 14:10:16.5-14:10:26.5  x1  split: diagnosis (pore on a tip); P09b queued and listed
seg seg06.mp4 -ss 509.100 -t 11 -i "$S" -ss 155.510 -t 11 -i "$P" -frames:v 300 -filter_complex "[0:v]setpts=(PTS-STARTPTS)/1,fps=30,drawbox=x=10:y=370:w=1180:h=340:color=black:t=fill:enable='between(t,-0.067,1.567)',crop=1406:900:0:300,pad=1414:900:0:0:black[L];[1:v]setpts=(PTS-STARTPTS)/1,fps=30,$HDR[R];[L][R]hstack=inputs=2,pad=1920:1080:0:0:black,setsar=1[v]"

# 7. 14:10:26.5-14:10:32.9  x4  split: P11 finishes
seg seg07.mp4 -ss 519.100 -t 7.4 -i "$S" -ss 165.510 -t 7.4 -i "$P" -frames:v 48 -filter_complex "[0:v]setpts=(PTS-STARTPTS)/4,fps=30,crop=1406:900:0:300,pad=1414:900:0:0:black[L];[1:v]setpts=(PTS-STARTPTS)/4,fps=30,$HDR[R];[L][R]hstack=inputs=2,pad=1920:1080:0:0:black,setsar=1[v]"

# 8. 14:10:32.9-14:10:42.1  x1  split: stage moves to P09b, indenter swings in, loads
seg seg08.mp4 -ss 525.500 -t 10.2 -i "$S" -ss 171.910 -t 10.2 -i "$P" -frames:v 276 -filter_complex "[0:v]setpts=(PTS-STARTPTS)/1,fps=30,crop=1406:900:0:300,pad=1414:900:0:0:black[L];[1:v]setpts=(PTS-STARTPTS)/1,fps=30,$HDR[R];[L][R]hstack=inputs=2,pad=1920:1080:0:0:black,setsar=1[v]"

# 9. 14:10:42.1-14:10:58.9  x6  split: P09b dwell; objective swings back
seg seg09.mp4 -ss 534.700 -t 17.8 -i "$S" -ss 181.110 -t 17.8 -i "$P" -frames:v 84 -filter_complex "[0:v]setpts=(PTS-STARTPTS)/6,fps=30,crop=1406:900:0:300,pad=1414:900:0:0:black[L];[1:v]setpts=(PTS-STARTPTS)/6,fps=30,$HDR[R];[L][R]hstack=inputs=2,pad=1920:1080:0:0:black,setsar=1[v]"

# 10. 14:10:58.9-14:11:03.7  x1  split: P09b measured: 71.6 HV0.5
seg seg10.mp4 -ss 551.500 -t 5.8 -i "$S" -ss 197.910 -t 5.8 -i "$P" -frames:v 144 -filter_complex "[0:v]setpts=(PTS-STARTPTS)/1,fps=30,crop=1406:900:0:300,pad=1414:900:0:0:black[L];[1:v]setpts=(PTS-STARTPTS)/1,fps=30,$HDR[R];[L][R]hstack=inputs=2,pad=1920:1080:0:0:black,setsar=1[v]"

# 11. 14:11:03.7-14:11:17.7  x2  split: agent: 'P09b measured cleanly: 71.6 HV0.5'
seg seg11.mp4 -ss 556.300 -t 15 -i "$S" -ss 202.710 -t 15 -i "$P" -frames:v 210 -filter_complex "[0:v]setpts=(PTS-STARTPTS)/2,fps=30,drawbox=x=1486:y=24:w=434:h=136:color=black:t=fill:enable='between(t,2.033,6.267)',crop=1406:900:0:300,pad=1414:900:0:0:black[L];[1:v]setpts=(PTS-STARTPTS)/2,fps=30,$HDR[R];[L][R]hstack=inputs=2,pad=1920:1080:0:0:black,setsar=1[v]"

# 12. 14:17:19.5-14:17:43.5  x4  codex: run complete; results CSV
seg seg12.mp4 -ss 932.100 -t 25 -i "$S" -frames:v 180 -filter_complex "[0:v]setpts=(PTS-STARTPTS)/4,fps=30,crop=1406:900:0:300,pad=1920:1080:0:0:black,setsar=1[v]"

# Join, burn in the log strip and speed labels, fade in and out
printf "file '%s'\n" seg01.mp4 seg02.mp4 seg03.mp4 seg04.mp4 seg05.mp4 seg06.mp4 seg07.mp4 seg08.mp4 seg09.mp4 seg10.mp4 seg11.mp4 seg12.mp4 > segments.txt
ffmpeg -hide_banner -y -f concat -safe 0 -i segments.txt -vf "ass=overlay.ass,fade=t=in:st=0:d=0.5,fade=t=out:st=83.10:d=1" -an -sn -dn -map_metadata -1 -map_chapters -1 -c:v libx264 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -preset slow -crf 18 -movflags +faststart R-1119-03_hardness_map_1080p30.mp4
```

`checks.sh` (step 1):

```sh
#!/bin/sh
set -e
S='hardness_clip/2026-11-19 13-58-40.mkv'
P='hardness_clip/IMG_4472.MOV'
# screen: yellow = the Codex crop, black = the privacy boxes, as they will be applied
for t in 40 232.8 481 498 514 562.6 950; do
  ffmpeg -hide_banner -y -ss $t -i "$S" -frames:v 1 -vf "drawbox=x=0:y=300:w=1406:h=900:color=yellow:t=6,drawbox=x=10:y=370:w=1180:h=340:color=black:t=fill,drawbox=x=1486:y=24:w=434:h=136:color=black:t=fill" check_screen_$t.png
done
# phone: rotated, tone-mapped to SDR, full frame at 1080x1920
for t in 60 120.4 160 175 201.5; do
  ffmpeg -hide_banner -y -ss $t -i "$P" -frames:v 1 -vf "zscale=w=1080:h=1920:f=lanczos,zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p" check_phone_$t.png
done
```

`review.sh` (step 4):

```sh
#!/bin/sh
set -e
V=R-1119-03_hardness_map_1080p30.mp4
# one frame per edit-list entry (at 55 % of it), 3 per row
ffmpeg -hide_banner -y -i "$V" -vf "select='eq(n,99)+eq(n,328)+eq(n,569)+eq(n,897)+eq(n,1193)+eq(n,1446)+eq(n,1607)+eq(n,1781)+eq(n,1951)+eq(n,2068)+eq(n,2248)+eq(n,2442)',scale=640:-1,tile=3x4" -fps_mode vfr -frames:v 1 storyboard.png
# the sync points: both panels and the strip must agree in each of these frames
ffmpeg -hide_banner -y -ss 5.58 -i "$V" -frames:v 1 sync_05.6.png   # Codex shows the 401; strip shows WARN 401 (tester 13:57:24.1)
ffmpeg -hide_banner -y -ss 27.00 -i "$V" -frames:v 1 sync_27.0.png   # strip: ERROR P09 (tester 14:07:34.7); phone: HVLink row P09 turns red
ffmpeg -hide_banner -y -ss 33.80 -i "$V" -frames:v 1 sync_33.8.png   # Codex: status output with flags ['P09 MEASURE_FAILED']
ffmpeg -hide_banner -y -ss 46.70 -i "$V" -frames:v 1 sync_46.7.png   # Codex: queue-insert output; strip: QUEUE P09b; phone: P09b row
ffmpeg -hide_banner -y -ss 55.40 -i "$V" -frames:v 1 sync_55.4.png   # phone: stage starts the long diagonal move; strip: STAGE P09b
ffmpeg -hide_banner -y -ss 69.80 -i "$V" -frames:v 1 sync_69.8.png   # phone: HVLink shows P09b 71.6; strip: MEASURE P09b 71.6
# one frame per second of the clip, for the privacy scrub
ffmpeg -hide_banner -y -i "$V" -vf "fps=1,scale=320:-1,tile=7x12" -frames:v 1 contact_sheet.png
```

## 7. Next time

- Sync the tester PC's clock, or note its offset at the start of each run.
- Turn on Do Not Disturb before recording. Ask the agent to fetch files through `hvlab`, not
  `curl -v`, so credentials never reach the screen.
- Start the phone before you send the request, and show one clock to the screen and the camera at
  the start and at the end. That gives two anchors per source without reading logs.
