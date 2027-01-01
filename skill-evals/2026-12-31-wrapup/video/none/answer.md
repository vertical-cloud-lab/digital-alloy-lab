# Hardness-map clip: edit plan and ffmpeg commands

## In short

- **The clip** runs 87.3 s (2620 frames) at 1920x1080 and 30 fps, with no audio. Codex is on the left (1380x960), the phone on the right (540x960) and the HVLink log along the bottom (1920x120). The phone panel is tall because the phone video is portrait: 3840x2160 coded, rotated 90° on playback. P09's failure, the agent's response and the P09b re-indent play at 1x. The waits in between run at 2–8x, and the long stretches before and after at 8–64x. A badge in the corner always shows the current speed.
- **Your sync idea needs two fixes.**
  - **The OBS pause.** OBS was paused for 186.8 s (14:02:05.6 to 14:05:12.4), and the recording jumps at screen time 205.000 s. After the jump, screen time = clock − 14:01:47.4. That is 3 min 7.4 s away from the file-name formula.
  - **The tester clock.** The tester PC's clock runs 2 min 6.5 s slow, so the times in the log are not clock times.
  - **The phone formula is right**, to within 0.2 s.
- **Private material.** The tester's API token is readable on screen for 24 s, and a Slack notification with a personal message shows for 8 s. Both get solid boxes, drawn on the source frames before any other processing. The plan also:
  - skips the second Terminal window;
  - crops the menu bar;
  - drops internal IP addresses from the log text;
  - strips the phone's GPS tag and both audio tracks.

  Rotate the tester token anyway (section 2).
- **A wrong number to keep out of the newsletter.** The agent's wrap-up message (screen 1012.9 s) says P09b measured 68.9 HV0.5. That's P10's value. P09b is 71.6 HV0.5 in the tester log, in the agent's own status output and in the results CSV. The clip ends before that message.

I didn't run ffmpeg: you asked me not to render, and there's no ffmpeg on this machine anyway. The timing in the commands is computed from the table in section 3 and cross-checked, but nobody has run the filter graph yet. If ffmpeg 7.1 rejects an option, the error message will name it.

## 1. How the clocks line up

I used the MacBook's clock as the master clock. That's the menu-bar clock in the screen recording, and Codex stamps its session file with the same clock (in UTC). Everything else maps onto it like this:

| Source | Mac clock (wall) | Evidence |
|---|---|---|
| Screen, before the pause (pts 0–204.983 s) | wall = 13:58:40.6 + pts | 4 menu-bar readings, all fit to within one frame |
| Screen, after the pause (pts ≥ 205.000 s) | wall = 14:01:47.4 + pts | 8 menu-bar readings from 205.6 s to 1402.6 s, all fit to within one frame |
| Codex session file | wall = timestamp − 5 h | You logged ten Codex events on screen: the 401, the plan, your "go", run start, the P09 flag, curl, the pore message, the queue insert, the P09b status and the final summary. Under the two rows above, each one shows up 0.1 s after its session timestamp |
| Tester log (HVLink) | wall = log time + 2 min 6.5 s | see "The tester clock" below |
| Phone | wall = 14:07:41.2 + pts (tester clock = 14:05:34.7 + pts) | see "The phone" below |

**The OBS pause.** At 204.983 s the menu-bar clock reads 2:02:05 PM. One frame later, at 205.000 s, it reads 2:05:12 PM: an abrupt cut over a 186.8 s gap. Every reading before the cut gives an offset of 13:58:40.6, and every reading after it gives 14:01:47.4. Neither side drifts. The file name records the second OBS started (13:58:40), and the first frame is 0.6 s later.

**The tester clock.** Every hvlab call in the Codex session left its own line in the tester log. Each call therefore brackets the offset: the request reached the tester after Codex issued the call and before the output came back.

- For all 11 status polls, the log time reads exactly 126.05 s earlier than the Mac time at which Codex issued the call, and each output came back 0.6 s after the call. So the offset is between 126.05 and 126.65 s.
- The other calls (the 401, the token check, `run start`, the image fetch, the queue insert and the results call) agree. The queue insert caps the window at 126.6 s.
- The hvlab outputs agree: `run start` printed `"instrument_time": "2026-11-19T14:03:33"` when the Mac clock read 14:05:40.
- The phone (next paragraph) narrows the window to 126.3–126.6 s. I used 126.5 s.

The offset was the same from 13:57 to 14:15, so the tester clock is just set wrong; it isn't drifting. hvlab reaches the PC on the lab LAN, but the PC evidently doesn't sync its clock. Set it before the next filmed run.

**The phone.** The HVLink status-bar clock is visible at the left edge of the frame, and your five readings of it tick over 60.00 s apart, give or take one frame (5.316, 65.300, 125.318, 185.302, 245.319 s). That puts phone pts 0 at tester time 14:05:34.70, ±0.01 s.

- Adding 126.5 s gives 14:07:41.2 on the Mac clock. The file's creation time is 14:07:41 −05:00 in whole seconds, so the creation time is correct and so is your phone formula.
- Because the creation time is no earlier than 14:07:41.0, the tester offset can't be below 126.3 s.

Physical events in the phone video land where the log puts them:

| Log line (tester time) | Predicted phone time | Seen in the phone video |
|---|---|---|
| MEASURE P09 FAILED, 14:07:34.7 | 120.00 s | P09 row turns red at 120.20 s (HVLink redraws about 0.2 s late) |
| QUEUE P09b inserted, 14:08:13.75 | 159.05 s | P09b row appears at 159.22 s |
| STAGE P09b move, 14:08:27.4 | 172.70 s | stage starts moving at 172.73 s |
| TURRET indenter in position, 14:08:34.8 | 180.10 s | turret starts turning at 178.01 s; every "in position" line follows a ~2 s turret motion burst |
| MEASURE P09b 71.6, 14:08:55.8 | 201.10 s | 71.6 shows at 201.32 s |

The motion-energy bursts in `phone_motion.csv` also match every STAGE and TURRET line. For example, P06's stage move falls at 15–17 s and its turret turn at 18–20 s, and P07's at 41–43 s and 44–46 s.

**End-to-end check.** The P09b queue insert was a single API call, and both cameras caught its effect. Codex printed the output at screen 513.0 s (14:10:20.4 on the Mac clock). The new P09b row appeared on the HVLink monitor at phone 159.22 s, which is also 14:10:20.4. In the clip they land one frame apart.

**Working formulas** (screen times after the OBS pause):

- screen = phone + 353.8 s
- phone = log time − 14:05:34.7
- screen = log time − 13:59:40.9

**What your first idea would have done.** It used screen = clock − 13:58:40 and treated log times as clock times. The Codex panel would have run 3 min 7 s out of step with the phone. When P09 turns red at phone 120.2 s, the left panel would show screen 661.2 s (around P15) instead of 474.0 s. The P09 FAILED log line would have landed at phone −6.3 s, before the phone started recording.

Cut the phone video by time, not by frame number. It drops a frame now and then: 8123 frames in 271.6 s is 29.91 fps on average. Frame 7337, for example, is at 245.32 s, not at 7337/30 = 244.57 s.

## 2. What stays out of the clip

| What | Where in the source | How the plan handles it |
|---|---|---|
| Tester API token (`Authorization: Bearer hvt_live_...`) in the `curl -sv` output | screen 486.600–510.483 s, box x 20–1180, y 380–700 | A solid box (x 8–1192, y 368–712) is drawn on the source frames from 486.5 s to 510.6 s, before cropping, scaling or speed-up. No output frame can carry the line. In the clip it covers 0:36.2–0:44.8, with "gray box: API token hidden" in the top bar |
| Slack notification with a personal message | screen 560.6–568.6 s, x 1496–1912, y 34–150 | A solid box (x 1484–1920, y 22–162) from 560.45 s to 568.75 s; in the clip, 1:12.1–1:16.1 |
| Second Terminal window (`ana@mbp ~/.config/hvlab`, `pbpaste > token`) | screen 205.000–206.6 s | Not used. The part after the pause starts at 207.0 s |
| Menu bar (its clock disagrees with the tester log, and it has status icons) | top 32 px of the screen | Cropped |
| Internal IP address in two log lines (the 401 and "token accepted") | tester log | Removed from the strip text |
| Tester's internal IP and hostname at the top of the curl output | screen ~486.6 s, just above the token line | Probably inside the box. Check the 0:38.0 frame in step 4.6, and move the box's top edge up if they show |
| GPS location, device tags and creation time in the phone file; audio in both files | metadata and audio tracks | Not copied: `-map_metadata -1`, and only the video filter output is mapped |
| Your hand at the ring light | phone 241.0–243.4 s | Not used. The phone part ends at 212.0 s |

Outside the clip:

- **Rotate the tester token.** It is readable in the raw .mkv and it is in the Codex session file, as part of the `curl -sv` output. As tool output, it was also sent to the model provider. Give comms only the finished clip, not the raw recording or the .jsonl.
  - hvlab has no image command, which is why the agent reached for `curl -sv`; plain `curl -s` doesn't echo the headers. Next time, ask for that (or add an image command to hvlab), and turn on Do Not Disturb before recording.
- **The wrap-up's 68.9 HV0.5 for P09b is wrong**; that's P10's value. Quote 71.6 if the newsletter text mentions it.
- **"On its own" needs context.** Your notes say the agent re-indented P09 on its own. That's true in the sense that it didn't ask during the run, but your prompt told it to: "re-indent it once, 0.4 mm over in Y, without asking me." The clip opens on that prompt, so the newsletter text can say the same.

## 3. Edit plan

Layout:

```
+----------------------------------------------------+------------------+
| speed badge          notes            Codex label  |                  |
| Codex screen (menu bar cropped), 1380x840          | phone, 540x960   |
|                                                    | (portrait)       |
| optional callouts                                  |                  |
+----------------------------------------------------+------------------+
| HVLink log: last 3 lines (ERROR red, P09b/QUEUE amber, API gray)      |
+-----------------------------------------------------------------------+
```

The phone recording starts during P05, and the clip leaves it at P12. (It ran on into P14, but your hand is in the frame at 241 s.) Before and after the phone part, the right panel shows a title card: the sample and method at the start, then "run continues" and "run complete" at the end.

The log strip shows the tester's own timestamps. Nothing on screen contradicts them, because the menu bar is cropped. In the 20–64x parts the strip shows only MEASURE, RUN, QUEUE, WARN and ERROR lines, so it doesn't flicker. Everywhere else it shows every line.

The screen and phone are cut at the same moments on the Mac clock, so they stay in sync. The pts values below are the same timestamps as in your CSVs.

| Seg | Clip | Speed | Frames | Screen pts (s) | Phone pts (s) | Wall clock (Mac) | What you see |
|---|---|---|---|---|---|---|---|
| S1 | 0:00.0–0:03.0 | 1x | 90 | 31.500–34.500 | card | 13:59:12.1–13:59:15.1 | Codex: your prompt, just sent. Right: title card |
| S2 | 0:03.0–0:05.9 | 40x | 88 | 34.500–151.833 | card | 13:59:15.1–14:01:12.4 | Agent runs `hvlab --help`, gets 401 (no token yet, 0:03.4), reads the sample file, writes plan.json |
| S3 | 0:05.9–0:09.4 | 1x | 105 | 151.833–155.333 | card | 14:01:12.4–14:01:15.9 | Plan message appears (152.2 s) |
| S4 | 0:09.4–0:13.7 | 8x | 128 | 207.000–241.133 | card | 14:05:14.4–14:05:48.5 | After the OBS pause: your "token's in ... go" (208.6 s), status, `run start` output (232.8 s), "Run R-1119-03 is running" |
| S5 | 0:13.7–0:19.3 | 20x | 169 | 354.800–467.467 | 1.000–113.667 | 14:07:42.2–14:09:34.9 | Phone from P05 on. P05 to P08 and P09's indent; agent polls |
| C1 | 0:19.3–0:34.0 | 1x | 439 | 467.467–482.100 | 113.667–128.300 | 14:09:34.9–14:09:49.5 | P09's objective swings in, autofocus, P09 FAILED (log 0:25.7, monitor 0:25.9); tester moves on to P10; agent's poll shows the flag (480.6 s) |
| C2 | 0:34.0–0:39.7 | 2x | 171 | 482.100–493.500 | 128.300–139.700 | 14:09:49.5–14:10:00.9 | Agent fetches P09's image with `curl -sv` (token boxed from 486.5 s) and opens it; P10 dwell |
| C3 | 0:39.7–0:43.7 | 4x | 120 | 493.500–509.500 | 139.700–155.700 | 14:10:00.9–14:10:16.9 | Agent thinking; P10 finishes (68.9), P11 moves and loads |
| C4 | 0:43.7–0:51.7 | 1x | 240 | 509.500–517.500 | 155.700–163.700 | 14:10:16.9–14:10:24.9 | Agent's pore message (510.5 s), queue insert (513.0 s); P09b row on the monitor (phone 159.22 s) |
| C5 | 0:51.7–0:52.7 | 8x | 32 | 517.500–526.033 | 163.700–172.233 | 14:10:24.9–14:10:33.4 | P11 unloads, objective in, autofocus |
| C6 | 0:52.7–1:01.7 | 1x | 270 | 526.033–535.033 | 172.233–181.233 | 14:10:33.4–14:10:42.4 | P11 measured (70.3); long diagonal move to P09b (172.73 s), turret (178.0 s), indenter loads |
| C7 | 1:01.7–1:03.4 | 8x | 51 | 535.033–548.633 | 181.233–194.833 | 14:10:42.4–14:10:56.0 | P09b's 10 s dwell |
| C8 | 1:03.4–1:11.1 | 1x | 230 | 548.633–556.300 | 194.833–202.500 | 14:10:56.0–14:11:03.7 | Objective in, autofocus, P09b = 71.6 (log 1:09.7, monitor 1:09.9) |
| C9 | 1:11.1–1:12.6 | 4x | 45 | 556.300–562.300 | 202.500–208.500 | 14:11:03.7–14:11:09.7 | P12 move; agent's poll returns 71.6 (558.9 s); Slack banner boxed from 560.45 s |
| C10 | 1:12.6–1:16.1 | 1x | 105 | 562.300–565.800 | 208.500–212.000 | 14:11:09.7–14:11:13.2 | "P09b measured cleanly: 71.6 HV0.5. Back on the row with P12." |
| O1 | 1:16.1–1:21.8 | 64x | 172 | 565.800–932.733 | card | 14:11:13.2–14:17:20.1 | P12 to P25 at 64x; log RUN complete at 1:21.8. Right: card |
| O2 | 1:21.8–1:27.3 | 1x | 165 | 932.733–938.233 | card | 14:17:20.1–14:17:25.6 | Agent's last poll: state "complete", 26/26 (933.6 s) |

**Why the middle isn't all at 1x.** P09 fails at 14:09:41.2 on the Mac clock, and P09b's value comes in at 14:11:02.3. The agent reports it at 14:11:09.9, so that stretch alone runs 89 s. In the plan, every event plays at 1x and only the waits between them are compressed:

- the agent's 16 s of thinking at 4x;
- its image fetch at 2x;
- the end of P11 at 8x;
- P09b's 10 s dwell at 8x;
- the P12 move at 4x.

The badge shows the speed throughout, and the log timestamps keep the real times. The 1x parts add up to 55 s of the 87 s.

Key moments in the clip:

- 0:00 Your prompt, including the standing instruction to re-indent (1x)
- 0:03.4 The agent's first `hvlab status` gets a 401 (no token yet). The strip shows the tester's matching WARN line
- 0:06.3 Plan message (held at 1x)
- 0:09.4 "3 min later": your "token's in ... go", status, run start (0:12.7)
- 0:13.7 The phone starts at P05; time-lapse of P05 to P08
- 0:20.1 P09's objective swings in (1x from 0:19.3)
- 0:25.7 Log: P09 FAILED, in red. 0:25.9 The P09 row turns red on the HVLink monitor
- 0:32.5 Codex's poll shows `"flags": ["P09 MEASURE_FAILED"]`
- 0:36.0 Log: the agent fetches P09's image. 0:36.2 The curl output appears under the gray box
- 0:44.7 The agent explains the pore, and the box clears
- 0:47.0 Log: QUEUE P09b inserted. 0:47.2 Codex's queue output and the new P09b row on the monitor appear together
- 0:53.2 The stage starts its diagonal move to P09b. 0:58.5 Turret. 1:00.8 The indenter loads
- 1:09.7 Log: P09b 71.6. 1:09.9 The monitor shows 71.6
- 1:11.8 Codex's poll returns 71.6. 1:12.8 "P09b measured cleanly: 71.6 HV0.5. Back on the row with P12."
- 1:16.1 P12 to P25 at 64x. 1:21.8 Log: RUN complete. 1:22.7 Codex's last poll: state complete. The clip ends at 1:27.3

## 4. Commands

Run these in Terminal, in the folder that holds both videos. The screen recording must be input 0 and the phone video input 1. The blocks have no `#` comment lines, because zsh, the default macOS shell, doesn't accept them when you paste.

### 4.1 Check the ffmpeg build

```
ffmpeg -hide_banner -version | head -1
ffmpeg -hide_banner -filters | grep -E ' (zscale|tonemap|ass|tpad|hstack|drawbox) '
ffmpeg -hide_banner -encoders | grep -E 'libx264|h264_videotoolbox'
```

You should see all six filters and libx264. If libx264 is missing, replace `-c:v libx264 -preset slow -crf 16` in 4.5 with `-c:v h264_videotoolbox -b:v 12M`.

### 4.2 Two quick looks before rendering

**Crop.** Grab a frame from a moment with no token and no banner on screen:

```
ffmpeg -v error -ss 513.5 -i "2026-11-19 13-58-40.mkv" -frames:v 1 -y crop_check.png
open crop_check.png
```

The graph keeps the full width and cuts the top 32 px, which removes the menu bar (the Slack banner starts at y 34, just below it). If the Codex window doesn't fill the screen, change `crop=1920:1168:0:32` in 4.3 to the window's box (w:h:x:y, even numbers) so the text comes out larger. The two redaction boxes use source coordinates and are drawn before the crop, so they don't need to change. Don't pull frames from the raw recording between 486 and 511 s, or between 560 and 569 s.

**Phone tone mapping.** The phone file is 10-bit HLG (Dolby Vision profile 8.4), and the graph converts it to SDR BT.709. This compares three curves on one frame:

```
for tm in mobius hable reinhard; do
  ffmpeg -v error -ss 125 -i IMG_4472.MOV -frames:v 1 -vf "scale=540:960:flags=lanczos,zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=$tm:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p" -y tone_$tm.png
done
open tone_*.png
```

The graph uses `mobius`. If another curve looks better, change that word in 4.3.

### 4.3 Write the filter graph

Each `[sN]` line is one segment of the screen recording and each `[pN]` line one segment of the phone video, with the numbers from the table above. The `fps`, `tpad` and `trim=end_frame` steps give each segment an exact frame count, so the two panels can't drift apart at the joins. `settb` gives the speed-ups microsecond timestamps instead of the recordings' millisecond ones.

```
cat > hardness_clip.fg <<'EOF'
[0:v]settb=1/1000000,
drawbox=x=8:y=368:w=1184:h=344:color=0x2B2F36:t=fill:enable='between(t,486.5,510.6)',
drawbox=x=1484:y=22:w=436:h=140:color=0x2B2F36:t=fill:enable='between(t,560.45,568.75)',
split=17[s1][s2][s3][s4][s5][s6][s7][s8][s9][s10][s11][s12][s13][s14][s15][s16][s17];
[s1]trim=start=31.500:end=34.500,setpts=(PTS-STARTPTS)/1,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=90[l1];
[s2]trim=start=34.500:end=151.833,setpts=(PTS-STARTPTS)/40,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=88[l2];
[s3]trim=start=151.833:end=155.333,setpts=(PTS-STARTPTS)/1,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=105[l3];
[s4]trim=start=207.000:end=241.133,setpts=(PTS-STARTPTS)/8,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=128[l4];
[s5]trim=start=354.800:end=467.467,setpts=(PTS-STARTPTS)/20,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=169[l5];
[s6]trim=start=467.467:end=482.100,setpts=(PTS-STARTPTS)/1,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=439[l6];
[s7]trim=start=482.100:end=493.500,setpts=(PTS-STARTPTS)/2,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=171[l7];
[s8]trim=start=493.500:end=509.500,setpts=(PTS-STARTPTS)/4,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=120[l8];
[s9]trim=start=509.500:end=517.500,setpts=(PTS-STARTPTS)/1,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=240[l9];
[s10]trim=start=517.500:end=526.033,setpts=(PTS-STARTPTS)/8,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=32[l10];
[s11]trim=start=526.033:end=535.033,setpts=(PTS-STARTPTS)/1,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=270[l11];
[s12]trim=start=535.033:end=548.633,setpts=(PTS-STARTPTS)/8,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=51[l12];
[s13]trim=start=548.633:end=556.300,setpts=(PTS-STARTPTS)/1,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=230[l13];
[s14]trim=start=556.300:end=562.300,setpts=(PTS-STARTPTS)/4,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=45[l14];
[s15]trim=start=562.300:end=565.800,setpts=(PTS-STARTPTS)/1,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=105[l15];
[s16]trim=start=565.800:end=932.733,setpts=(PTS-STARTPTS)/64,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=172[l16];
[s17]trim=start=932.733:end=938.233,setpts=(PTS-STARTPTS)/1,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=165[l17];
[l1][l2][l3][l4][l5][l6][l7][l8][l9][l10][l11][l12][l13][l14][l15][l16][l17]concat=n=17:v=1:a=0,
crop=1920:1168:0:32,
scale=1380:860:force_original_aspect_ratio=decrease:force_divisible_by=2:flags=lanczos,
pad=1380:960:(ow-iw)/2:60+(860-ih)/2:color=0x111318,setsar=1,format=yuv420p[left];
[1:v]settb=1/1000000,scale=540:960:flags=lanczos,
zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=100,format=gbrpf32le,
zscale=p=bt709,tonemap=tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,setsar=1,
split=11[p1][p2][p3][p4][p5][p6][p7][p8][p9][p10][p11];
[p1]trim=start=1.000:end=113.667,setpts=(PTS-STARTPTS)/20,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=169[r1];
[p2]trim=start=113.667:end=128.300,setpts=(PTS-STARTPTS)/1,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=439[r2];
[p3]trim=start=128.300:end=139.700,setpts=(PTS-STARTPTS)/2,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=171[r3];
[p4]trim=start=139.700:end=155.700,setpts=(PTS-STARTPTS)/4,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=120[r4];
[p5]trim=start=155.700:end=163.700,setpts=(PTS-STARTPTS)/1,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=240[r5];
[p6]trim=start=163.700:end=172.233,setpts=(PTS-STARTPTS)/8,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=32[r6];
[p7]trim=start=172.233:end=181.233,setpts=(PTS-STARTPTS)/1,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=270[r7];
[p8]trim=start=181.233:end=194.833,setpts=(PTS-STARTPTS)/8,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=51[r8];
[p9]trim=start=194.833:end=202.500,setpts=(PTS-STARTPTS)/1,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=230[r9];
[p10]trim=start=202.500:end=208.500,setpts=(PTS-STARTPTS)/4,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=45[r10];
[p11]trim=start=208.500:end=212.000,setpts=(PTS-STARTPTS)/1,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=105[r11];
color=c=0x111318:s=540x960:r=30,format=yuv420p,setsar=1,trim=end_frame=411[cardA];
color=c=0x111318:s=540x960:r=30,format=yuv420p,setsar=1,trim=end_frame=337[cardB];
[cardA][r1][r2][r3][r4][r5][r6][r7][r8][r9][r10][r11][cardB]concat=n=13:v=1:a=0[right];
[left][right]hstack=inputs=2,pad=1920:1080:0:0:color=0x111318,
drawbox=x=0:y=960:w=1920:h=120:color=0x0B0D10:t=fill,
setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709,
ass=hardness_clip.ass,format=yuv420p[vout]
EOF
```

### 4.4 Write the overlay (log strip, badges, cards, notes)

All times are clip times. The five `Comment:` lines are optional captions; change `Comment` to `Dialogue` to turn them on.

```
cat > hardness_clip.ass <<'EOF'
[Script Info]
; Overlay for hardness_clip.mp4 (1920x1080, 30 fps, 2620 frames)
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Log,Menlo,25,&H00D9D1C9,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,1,0,0,0,1
Style: Tag,Helvetica Neue,21,&H00AEA39A,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,4,0,0,0,1
Style: Badge,Helvetica Neue,26,&H004EC1F2,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,4,0,0,0,1
Style: OnVideo,Helvetica Neue,22,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,2,0,8,0,0,0,1
Style: Card,Helvetica Neue,26,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
Style: Callout,Helvetica Neue,24,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:01:27.33,Tag,,0,0,0,,{\an6\pos(1356,30)}Codex session (MacBook screen)
Dialogue: 0,0:00:00.00,0:01:27.33,Tag,,0,0,0,,{\an6\pos(1896,1027)\fs17}HVLink log\Ntester HV-2
Dialogue: 0,0:00:13.70,0:01:16.10,OnVideo,,0,0,0,,{\an8\pos(1650,12)}Vickers tester (iPhone)
Dialogue: 0,0:00:00.00,0:00:03.00,Badge,,0,0,0,,{\an4\pos(24,30)}{\c&H87E77E&}1× real time
Dialogue: 0,0:00:03.00,0:00:05.93,Badge,,0,0,0,,{\an4\pos(24,30)}{\c&H4EC1F2&}40× speed
Dialogue: 0,0:00:05.93,0:00:09.43,Badge,,0,0,0,,{\an4\pos(24,30)}{\c&H87E77E&}1× real time
Dialogue: 0,0:00:09.43,0:00:13.70,Badge,,0,0,0,,{\an4\pos(24,30)}{\c&H4EC1F2&}8× speed
Dialogue: 0,0:00:13.70,0:00:19.33,Badge,,0,0,0,,{\an4\pos(24,30)}{\c&H4EC1F2&}20× speed
Dialogue: 0,0:00:19.33,0:00:33.96,Badge,,0,0,0,,{\an4\pos(24,30)}{\c&H87E77E&}1× real time
Dialogue: 0,0:00:33.96,0:00:39.66,Badge,,0,0,0,,{\an4\pos(24,30)}{\c&H4EC1F2&}2× speed
Dialogue: 0,0:00:39.66,0:00:43.66,Badge,,0,0,0,,{\an4\pos(24,30)}{\c&H4EC1F2&}4× speed
Dialogue: 0,0:00:43.66,0:00:51.66,Badge,,0,0,0,,{\an4\pos(24,30)}{\c&H87E77E&}1× real time
Dialogue: 0,0:00:51.66,0:00:52.73,Badge,,0,0,0,,{\an4\pos(24,30)}{\c&H4EC1F2&}8× speed
Dialogue: 0,0:00:52.73,0:01:01.73,Badge,,0,0,0,,{\an4\pos(24,30)}{\c&H87E77E&}1× real time
Dialogue: 0,0:01:01.73,0:01:03.43,Badge,,0,0,0,,{\an4\pos(24,30)}{\c&H4EC1F2&}8× speed
Dialogue: 0,0:01:03.43,0:01:11.10,Badge,,0,0,0,,{\an4\pos(24,30)}{\c&H87E77E&}1× real time
Dialogue: 0,0:01:11.10,0:01:12.60,Badge,,0,0,0,,{\an4\pos(24,30)}{\c&H4EC1F2&}4× speed
Dialogue: 0,0:01:12.60,0:01:16.10,Badge,,0,0,0,,{\an4\pos(24,30)}{\c&H87E77E&}1× real time
Dialogue: 0,0:01:16.10,0:01:21.83,Badge,,0,0,0,,{\an4\pos(24,30)}{\c&H4EC1F2&}64× speed
Dialogue: 0,0:01:21.83,0:01:27.33,Badge,,0,0,0,,{\an4\pos(24,30)}{\c&H87E77E&}1× real time
Dialogue: 0,0:00:00.00,0:00:13.70,Card,,0,0,0,,{\an5\pos(1650,460)}{\fs36\b1}Vickers hardness map{\b0}\N{\fs26}friction-stir-welded 6061-T6\N25 indents across the weld, HV0.5\N\N{\fs22\c&HAEA39A&}Codex plans and runs the tester\Nthrough its API.\NPhone camera starts at point P05.
Dialogue: 0,0:01:16.10,0:01:21.76,Card,,0,0,0,,{\an5\pos(1650,460)}{\fs36\b1}Run continues{\b0}\N{\fs26}P12 to P25\N\N{\fs22\c&HAEA39A&}The phone video ends here.
Dialogue: 0,0:01:21.76,0:01:27.33,Card,,0,0,0,,{\an5\pos(1650,460)}{\fs36\b1}Run complete{\b0}\N{\fs26}25 points + 1 re-indent\N11 min 35 s\N\N{\fs22\c&HAEA39A&}P09: auto-measure failed (pore)\NP09b, 0.4 mm over: 71.6 HV0.5
Dialogue: 0,0:00:09.43,0:00:11.43,Tag,,0,0,0,,{\an5\pos(640,30)}3 min later
Dialogue: 0,0:00:13.70,0:00:15.70,Tag,,0,0,0,,{\an5\pos(640,30)}points P01 to P04 not shown
Dialogue: 0,0:00:36.16,0:00:44.76,Tag,,0,0,0,,{\an5\pos(640,30)\c&H4EC1F2&}gray box: API token hidden
Dialogue: 0,0:01:12.13,0:01:16.14,Tag,,0,0,0,,{\an5\pos(640,30)\c&H4EC1F2&}notification hidden
Comment: 0,0:00:00.00,0:00:03.00,Callout,,0,0,0,,{\an5\pos(690,940)}Standing instruction: if a point fails, check its image and re-indent once, 0.4 mm over
Comment: 0,0:00:25.66,0:00:29.66,Callout,,0,0,0,,{\an5\pos(690,940)}P09 fails the auto-measure
Comment: 0,0:00:44.86,0:00:47.61,Callout,,0,0,0,,{\an5\pos(690,940)}Codex opens the image: a pore on one indent tip
Comment: 0,0:00:47.61,0:00:51.61,Callout,,0,0,0,,{\an5\pos(690,940)}Codex queues a re-indent, P09b, 0.4 mm over
Comment: 0,0:01:09.70,0:01:13.70,Callout,,0,0,0,,{\an5\pos(690,940)}P09b measures cleanly: 71.6 HV0.5
Dialogue: 1,0:00:03.40,0:00:10.36,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&H90857D&}13:57:24.100  WARN   API      request without token rejected (401) (hvlab/0.4.2)
Dialogue: 1,0:00:10.36,0:00:12.56,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&H90857D&}13:57:24.100  WARN   API      request without token rejected (401) (hvlab/0.4.2)\N{\c&H90857D&}14:03:15.400  INFO   API      token accepted for client (hvlab/0.4.2)\N{\c&H90857D&}14:03:15.500  INFO   API      GET /api/v1/status
Dialogue: 1,0:00:12.56,0:00:12.60,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&H90857D&}14:03:15.400  INFO   API      token accepted for client (hvlab/0.4.2)\N{\c&H90857D&}14:03:15.500  INFO   API      GET /api/v1/status\N{\c&H90857D&}14:03:33.000  INFO   API      POST /api/v1/runs (plan FSW-6061-07_rowA)
Dialogue: 1,0:00:12.60,0:00:12.83,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&H90857D&}14:03:15.500  INFO   API      GET /api/v1/status\N{\c&H90857D&}14:03:33.000  INFO   API      POST /api/v1/runs (plan FSW-6061-07_rowA)\N{\c&HD9D1C9&}14:03:33.300  INFO   RUN      R-1119-03 started by API client hvlab/0.4.2: plan FSW-6061-07_rowA, 25 points, HV0.5, dwell 10 s
Dialogue: 1,0:00:12.83,0:00:13.70,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&H90857D&}14:03:33.000  INFO   API      POST /api/v1/runs (plan FSW-6061-07_rowA)\N{\c&HD9D1C9&}14:03:33.300  INFO   RUN      R-1119-03 started by API client hvlab/0.4.2: plan FSW-6061-07_rowA, 25 points, HV0.5, dwell 10 s\N{\c&HD9D1C9&}14:03:35.200  INFO   STAGE    P01 move to X=-4.800 Y=+0.000 mm
Dialogue: 1,0:00:13.70,0:00:14.40,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:05:23.300  INFO   STAGE    P05 move to X=-3.200 Y=+0.000 mm\N{\c&HD9D1C9&}14:05:28.500  INFO   TURRET   indenter in position\N{\c&HD9D1C9&}14:05:28.700  INFO   INDENT   P05 load 4.903 N (HV0.5), dwell 10 s
Dialogue: 1,0:00:14.40,0:00:15.70,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:05:28.500  INFO   TURRET   indenter in position\N{\c&HD9D1C9&}14:05:28.700  INFO   INDENT   P05 load 4.903 N (HV0.5), dwell 10 s\N{\c&HD9D1C9&}14:05:49.500  INFO   MEASURE  P05 AF ok z=12.0410 mm; d1=123.3 um d2=121.0 um HV0.5=62.1
Dialogue: 1,0:00:15.70,0:00:17.03,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:05:28.700  INFO   INDENT   P05 load 4.903 N (HV0.5), dwell 10 s\N{\c&HD9D1C9&}14:05:49.500  INFO   MEASURE  P05 AF ok z=12.0410 mm; d1=123.3 um d2=121.0 um HV0.5=62.1\N{\c&HD9D1C9&}14:06:15.800  INFO   MEASURE  P06 AF ok z=12.0423 mm; d1=119.9 um d2=121.4 um HV0.5=63.7
Dialogue: 1,0:00:17.03,0:00:18.33,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:05:49.500  INFO   MEASURE  P05 AF ok z=12.0410 mm; d1=123.3 um d2=121.0 um HV0.5=62.1\N{\c&HD9D1C9&}14:06:15.800  INFO   MEASURE  P06 AF ok z=12.0423 mm; d1=119.9 um d2=121.4 um HV0.5=63.7\N{\c&HD9D1C9&}14:06:42.100  INFO   MEASURE  P07 AF ok z=12.0378 mm; d1=119.0 um d2=116.4 um HV0.5=66.9
Dialogue: 1,0:00:18.33,0:00:19.86,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:06:15.800  INFO   MEASURE  P06 AF ok z=12.0423 mm; d1=119.9 um d2=121.4 um HV0.5=63.7\N{\c&HD9D1C9&}14:06:42.100  INFO   MEASURE  P07 AF ok z=12.0378 mm; d1=119.0 um d2=116.4 um HV0.5=66.9\N{\c&HD9D1C9&}14:07:08.400  INFO   MEASURE  P08 AF ok z=12.0432 mm; d1=115.0 um d2=116.1 um HV0.5=69.4
Dialogue: 1,0:00:19.86,0:00:22.16,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:06:42.100  INFO   MEASURE  P07 AF ok z=12.0378 mm; d1=119.0 um d2=116.4 um HV0.5=66.9\N{\c&HD9D1C9&}14:07:08.400  INFO   MEASURE  P08 AF ok z=12.0432 mm; d1=115.0 um d2=116.1 um HV0.5=69.4\N{\c&HD9D1C9&}14:07:28.900  INFO   INDENT   P09 unload complete
Dialogue: 1,0:00:22.16,0:00:25.66,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:07:08.400  INFO   MEASURE  P08 AF ok z=12.0432 mm; d1=115.0 um d2=116.1 um HV0.5=69.4\N{\c&HD9D1C9&}14:07:28.900  INFO   INDENT   P09 unload complete\N{\c&HD9D1C9&}14:07:31.200  INFO   TURRET   objective 40x in position
Dialogue: 1,0:00:25.66,0:00:25.76,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:07:28.900  INFO   INDENT   P09 unload complete\N{\c&HD9D1C9&}14:07:31.200  INFO   TURRET   objective 40x in position\N{\c&H6B6BFF&}14:07:34.700  ERROR  MEASURE  P09 FAILED: AF ok z=12.0361 mm; diagonal tips not found (2/4); image saved P09.png
Dialogue: 1,0:00:25.76,0:00:30.96,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:07:31.200  INFO   TURRET   objective 40x in position\N{\c&H6B6BFF&}14:07:34.700  ERROR  MEASURE  P09 FAILED: AF ok z=12.0361 mm; diagonal tips not found (2/4); image saved P09.png\N{\c&HD9D1C9&}14:07:34.800  INFO   STAGE    P10 move to X=-1.200 Y=+0.000 mm
Dialogue: 1,0:00:30.96,0:00:31.16,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&H6B6BFF&}14:07:34.700  ERROR  MEASURE  P09 FAILED: AF ok z=12.0361 mm; diagonal tips not found (2/4); image saved P09.png\N{\c&HD9D1C9&}14:07:34.800  INFO   STAGE    P10 move to X=-1.200 Y=+0.000 mm\N{\c&HD9D1C9&}14:07:40.000  INFO   TURRET   indenter in position
Dialogue: 1,0:00:31.16,0:00:32.23,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:07:34.800  INFO   STAGE    P10 move to X=-1.200 Y=+0.000 mm\N{\c&HD9D1C9&}14:07:40.000  INFO   TURRET   indenter in position\N{\c&HD9D1C9&}14:07:40.200  INFO   INDENT   P10 load 4.903 N (HV0.5), dwell 10 s
Dialogue: 1,0:00:32.23,0:00:36.03,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:07:40.000  INFO   TURRET   indenter in position\N{\c&HD9D1C9&}14:07:40.200  INFO   INDENT   P10 load 4.903 N (HV0.5), dwell 10 s\N{\c&H90857D&}14:07:41.250  INFO   API      GET /api/v1/runs/R-1119-03
Dialogue: 1,0:00:36.03,0:00:39.86,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:07:40.200  INFO   INDENT   P10 load 4.903 N (HV0.5), dwell 10 s\N{\c&H90857D&}14:07:41.250  INFO   API      GET /api/v1/runs/R-1119-03\N{\c&H90857D&}14:07:47.100  INFO   API      GET /api/v1/runs/R-1119-03/points/P09/image
Dialogue: 1,0:00:39.86,0:00:40.43,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&H90857D&}14:07:41.250  INFO   API      GET /api/v1/runs/R-1119-03\N{\c&H90857D&}14:07:47.100  INFO   API      GET /api/v1/runs/R-1119-03/points/P09/image\N{\c&HD9D1C9&}14:07:55.200  INFO   INDENT   P10 unload complete
Dialogue: 1,0:00:40.43,0:00:41.33,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&H90857D&}14:07:47.100  INFO   API      GET /api/v1/runs/R-1119-03/points/P09/image\N{\c&HD9D1C9&}14:07:55.200  INFO   INDENT   P10 unload complete\N{\c&HD9D1C9&}14:07:57.500  INFO   TURRET   objective 40x in position
Dialogue: 1,0:00:41.33,0:00:42.63,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:07:57.500  INFO   TURRET   objective 40x in position\N{\c&HD9D1C9&}14:08:01.000  INFO   MEASURE  P10 AF ok z=12.0377 mm; d1=115.5 um d2=116.6 um HV0.5=68.9\N{\c&HD9D1C9&}14:08:01.100  INFO   STAGE    P11 move to X=-0.800 Y=+0.000 mm
Dialogue: 1,0:00:42.63,0:00:42.70,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:08:01.000  INFO   MEASURE  P10 AF ok z=12.0377 mm; d1=115.5 um d2=116.6 um HV0.5=68.9\N{\c&HD9D1C9&}14:08:01.100  INFO   STAGE    P11 move to X=-0.800 Y=+0.000 mm\N{\c&HD9D1C9&}14:08:06.300  INFO   TURRET   indenter in position
Dialogue: 1,0:00:42.70,0:00:46.96,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:08:01.100  INFO   STAGE    P11 move to X=-0.800 Y=+0.000 mm\N{\c&HD9D1C9&}14:08:06.300  INFO   TURRET   indenter in position\N{\c&HD9D1C9&}14:08:06.500  INFO   INDENT   P11 load 4.903 N (HV0.5), dwell 10 s
Dialogue: 1,0:00:46.96,0:00:47.03,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:08:06.300  INFO   TURRET   indenter in position\N{\c&HD9D1C9&}14:08:06.500  INFO   INDENT   P11 load 4.903 N (HV0.5), dwell 10 s\N{\c&H4EC1F2&}14:08:13.700  INFO   API      POST /api/v1/runs/R-1119-03/queue (P09b)
Dialogue: 1,0:00:47.03,0:00:52.06,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:08:06.500  INFO   INDENT   P11 load 4.903 N (HV0.5), dwell 10 s\N{\c&H4EC1F2&}14:08:13.700  INFO   API      POST /api/v1/runs/R-1119-03/queue (P09b)\N{\c&H4EC1F2&}14:08:13.750  INFO   QUEUE    P09b inserted after P11 (X=-1.600 Y=+0.400 mm) by API client hvlab/0.4.2
Dialogue: 1,0:00:52.06,0:00:52.33,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&H4EC1F2&}14:08:13.700  INFO   API      POST /api/v1/runs/R-1119-03/queue (P09b)\N{\c&H4EC1F2&}14:08:13.750  INFO   QUEUE    P09b inserted after P11 (X=-1.600 Y=+0.400 mm) by API client hvlab/0.4.2\N{\c&HD9D1C9&}14:08:21.500  INFO   INDENT   P11 unload complete
Dialogue: 1,0:00:52.33,0:00:53.10,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&H4EC1F2&}14:08:13.750  INFO   QUEUE    P09b inserted after P11 (X=-1.600 Y=+0.400 mm) by API client hvlab/0.4.2\N{\c&HD9D1C9&}14:08:21.500  INFO   INDENT   P11 unload complete\N{\c&HD9D1C9&}14:08:23.800  INFO   TURRET   objective 40x in position
Dialogue: 1,0:00:53.10,0:00:53.20,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:08:21.500  INFO   INDENT   P11 unload complete\N{\c&HD9D1C9&}14:08:23.800  INFO   TURRET   objective 40x in position\N{\c&HD9D1C9&}14:08:27.300  INFO   MEASURE  P11 AF ok z=12.0369 mm; d1=114.9 um d2=114.8 um HV0.5=70.3
Dialogue: 1,0:00:53.20,0:01:00.60,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:08:23.800  INFO   TURRET   objective 40x in position\N{\c&HD9D1C9&}14:08:27.300  INFO   MEASURE  P11 AF ok z=12.0369 mm; d1=114.9 um d2=114.8 um HV0.5=70.3\N{\c&H4EC1F2&}14:08:27.400  INFO   STAGE    P09b move to X=-1.600 Y=+0.400 mm
Dialogue: 1,0:01:00.60,0:01:00.80,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:08:27.300  INFO   MEASURE  P11 AF ok z=12.0369 mm; d1=114.9 um d2=114.8 um HV0.5=70.3\N{\c&H4EC1F2&}14:08:27.400  INFO   STAGE    P09b move to X=-1.600 Y=+0.400 mm\N{\c&HD9D1C9&}14:08:34.800  INFO   TURRET   indenter in position
Dialogue: 1,0:01:00.80,0:01:03.90,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&H4EC1F2&}14:08:27.400  INFO   STAGE    P09b move to X=-1.600 Y=+0.400 mm\N{\c&HD9D1C9&}14:08:34.800  INFO   TURRET   indenter in position\N{\c&H4EC1F2&}14:08:35.000  INFO   INDENT   P09b load 4.903 N (HV0.5), dwell 10 s
Dialogue: 1,0:01:03.90,0:01:06.20,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:08:34.800  INFO   TURRET   indenter in position\N{\c&H4EC1F2&}14:08:35.000  INFO   INDENT   P09b load 4.903 N (HV0.5), dwell 10 s\N{\c&H4EC1F2&}14:08:50.000  INFO   INDENT   P09b unload complete
Dialogue: 1,0:01:06.20,0:01:09.70,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&H4EC1F2&}14:08:35.000  INFO   INDENT   P09b load 4.903 N (HV0.5), dwell 10 s\N{\c&H4EC1F2&}14:08:50.000  INFO   INDENT   P09b unload complete\N{\c&HD9D1C9&}14:08:52.300  INFO   TURRET   objective 40x in position
Dialogue: 1,0:01:09.70,0:01:09.80,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&H4EC1F2&}14:08:50.000  INFO   INDENT   P09b unload complete\N{\c&HD9D1C9&}14:08:52.300  INFO   TURRET   objective 40x in position\N{\c&H4EC1F2&}14:08:55.800  INFO   MEASURE  P09b AF ok z=12.0362 mm; d1=114.6 um d2=113.0 um HV0.5=71.6
Dialogue: 1,0:01:09.80,0:01:11.70,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:08:52.300  INFO   TURRET   objective 40x in position\N{\c&H4EC1F2&}14:08:55.800  INFO   MEASURE  P09b AF ok z=12.0362 mm; d1=114.6 um d2=113.0 um HV0.5=71.6\N{\c&HD9D1C9&}14:08:55.900  INFO   STAGE    P12 move to X=-0.400 Y=+0.000 mm
Dialogue: 1,0:01:11.70,0:01:14.40,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&H4EC1F2&}14:08:55.800  INFO   MEASURE  P09b AF ok z=12.0362 mm; d1=114.6 um d2=113.0 um HV0.5=71.6\N{\c&HD9D1C9&}14:08:55.900  INFO   STAGE    P12 move to X=-0.400 Y=+0.000 mm\N{\c&H90857D&}14:08:59.550  INFO   API      GET /api/v1/runs/R-1119-03
Dialogue: 1,0:01:14.40,0:01:14.60,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:08:55.900  INFO   STAGE    P12 move to X=-0.400 Y=+0.000 mm\N{\c&H90857D&}14:08:59.550  INFO   API      GET /api/v1/runs/R-1119-03\N{\c&HD9D1C9&}14:09:05.000  INFO   TURRET   indenter in position
Dialogue: 1,0:01:14.60,0:01:16.40,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&H90857D&}14:08:59.550  INFO   API      GET /api/v1/runs/R-1119-03\N{\c&HD9D1C9&}14:09:05.000  INFO   TURRET   indenter in position\N{\c&HD9D1C9&}14:09:05.200  INFO   INDENT   P12 load 4.903 N (HV0.5), dwell 10 s
Dialogue: 1,0:01:16.40,0:01:16.80,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:09:05.000  INFO   TURRET   indenter in position\N{\c&HD9D1C9&}14:09:05.200  INFO   INDENT   P12 load 4.903 N (HV0.5), dwell 10 s\N{\c&HD9D1C9&}14:09:26.000  INFO   MEASURE  P12 AF ok z=12.0382 mm; d1=112.0 um d2=113.7 um HV0.5=72.8
Dialogue: 1,0:01:16.80,0:01:17.23,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:09:05.200  INFO   INDENT   P12 load 4.903 N (HV0.5), dwell 10 s\N{\c&HD9D1C9&}14:09:26.000  INFO   MEASURE  P12 AF ok z=12.0382 mm; d1=112.0 um d2=113.7 um HV0.5=72.8\N{\c&HD9D1C9&}14:09:52.300  INFO   MEASURE  P13 AF ok z=12.0361 mm; d1=111.5 um d2=112.5 um HV0.5=73.9
Dialogue: 1,0:01:17.23,0:01:17.63,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:09:26.000  INFO   MEASURE  P12 AF ok z=12.0382 mm; d1=112.0 um d2=113.7 um HV0.5=72.8\N{\c&HD9D1C9&}14:09:52.300  INFO   MEASURE  P13 AF ok z=12.0361 mm; d1=111.5 um d2=112.5 um HV0.5=73.9\N{\c&HD9D1C9&}14:10:18.600  INFO   MEASURE  P14 AF ok z=12.0376 mm; d1=113.4 um d2=111.9 um HV0.5=73.1
Dialogue: 1,0:01:17.63,0:01:18.03,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:09:52.300  INFO   MEASURE  P13 AF ok z=12.0361 mm; d1=111.5 um d2=112.5 um HV0.5=73.9\N{\c&HD9D1C9&}14:10:18.600  INFO   MEASURE  P14 AF ok z=12.0376 mm; d1=113.4 um d2=111.9 um HV0.5=73.1\N{\c&HD9D1C9&}14:10:44.900  INFO   MEASURE  P15 AF ok z=12.0362 mm; d1=112.3 um d2=114.4 um HV0.5=72.2
Dialogue: 1,0:01:18.03,0:01:18.46,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:10:18.600  INFO   MEASURE  P14 AF ok z=12.0376 mm; d1=113.4 um d2=111.9 um HV0.5=73.1\N{\c&HD9D1C9&}14:10:44.900  INFO   MEASURE  P15 AF ok z=12.0362 mm; d1=112.3 um d2=114.4 um HV0.5=72.2\N{\c&HD9D1C9&}14:11:11.200  INFO   MEASURE  P16 AF ok z=12.0405 mm; d1=114.4 um d2=114.1 um HV0.5=71.0
Dialogue: 1,0:01:18.46,0:01:18.86,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:10:44.900  INFO   MEASURE  P15 AF ok z=12.0362 mm; d1=112.3 um d2=114.4 um HV0.5=72.2\N{\c&HD9D1C9&}14:11:11.200  INFO   MEASURE  P16 AF ok z=12.0405 mm; d1=114.4 um d2=114.1 um HV0.5=71.0\N{\c&HD9D1C9&}14:11:37.500  INFO   MEASURE  P17 AF ok z=12.0407 mm; d1=114.7 um d2=115.8 um HV0.5=69.8
Dialogue: 1,0:01:18.86,0:01:19.26,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:11:11.200  INFO   MEASURE  P16 AF ok z=12.0405 mm; d1=114.4 um d2=114.1 um HV0.5=71.0\N{\c&HD9D1C9&}14:11:37.500  INFO   MEASURE  P17 AF ok z=12.0407 mm; d1=114.7 um d2=115.8 um HV0.5=69.8\N{\c&HD9D1C9&}14:12:03.800  INFO   MEASURE  P18 AF ok z=12.0378 mm; d1=116.4 um d2=118.0 um HV0.5=67.5
Dialogue: 1,0:01:19.26,0:01:19.70,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:11:37.500  INFO   MEASURE  P17 AF ok z=12.0407 mm; d1=114.7 um d2=115.8 um HV0.5=69.8\N{\c&HD9D1C9&}14:12:03.800  INFO   MEASURE  P18 AF ok z=12.0378 mm; d1=116.4 um d2=118.0 um HV0.5=67.5\N{\c&HD9D1C9&}14:12:30.100  INFO   MEASURE  P19 AF ok z=12.0436 mm; d1=117.5 um d2=120.3 um HV0.5=65.6
Dialogue: 1,0:01:19.70,0:01:20.10,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:12:03.800  INFO   MEASURE  P18 AF ok z=12.0378 mm; d1=116.4 um d2=118.0 um HV0.5=67.5\N{\c&HD9D1C9&}14:12:30.100  INFO   MEASURE  P19 AF ok z=12.0436 mm; d1=117.5 um d2=120.3 um HV0.5=65.6\N{\c&HD9D1C9&}14:12:56.400  INFO   MEASURE  P20 AF ok z=12.0379 mm; d1=120.4 um d2=119.8 um HV0.5=64.3
Dialogue: 1,0:01:20.10,0:01:20.50,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:12:30.100  INFO   MEASURE  P19 AF ok z=12.0436 mm; d1=117.5 um d2=120.3 um HV0.5=65.6\N{\c&HD9D1C9&}14:12:56.400  INFO   MEASURE  P20 AF ok z=12.0379 mm; d1=120.4 um d2=119.8 um HV0.5=64.3\N{\c&HD9D1C9&}14:13:22.700  INFO   MEASURE  P21 AF ok z=12.0417 mm; d1=119.1 um d2=121.8 um HV0.5=63.9
Dialogue: 1,0:01:20.50,0:01:20.93,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:12:56.400  INFO   MEASURE  P20 AF ok z=12.0379 mm; d1=120.4 um d2=119.8 um HV0.5=64.3\N{\c&HD9D1C9&}14:13:22.700  INFO   MEASURE  P21 AF ok z=12.0417 mm; d1=119.1 um d2=121.8 um HV0.5=63.9\N{\c&HD9D1C9&}14:13:49.000  INFO   MEASURE  P22 AF ok z=12.0435 mm; d1=119.9 um d2=117.5 um HV0.5=65.8
Dialogue: 1,0:01:20.93,0:01:21.33,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:13:22.700  INFO   MEASURE  P21 AF ok z=12.0417 mm; d1=119.1 um d2=121.8 um HV0.5=63.9\N{\c&HD9D1C9&}14:13:49.000  INFO   MEASURE  P22 AF ok z=12.0435 mm; d1=119.9 um d2=117.5 um HV0.5=65.8\N{\c&HD9D1C9&}14:14:15.300  INFO   MEASURE  P23 AF ok z=12.0408 mm; d1=115.1 um d2=115.6 um HV0.5=69.7
Dialogue: 1,0:01:21.33,0:01:21.73,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:13:49.000  INFO   MEASURE  P22 AF ok z=12.0435 mm; d1=119.9 um d2=117.5 um HV0.5=65.8\N{\c&HD9D1C9&}14:14:15.300  INFO   MEASURE  P23 AF ok z=12.0408 mm; d1=115.1 um d2=115.6 um HV0.5=69.7\N{\c&HD9D1C9&}14:14:41.600  INFO   MEASURE  P24 AF ok z=12.0433 mm; d1=110.7 um d2=112.2 um HV0.5=74.6
Dialogue: 1,0:01:21.73,0:01:21.76,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:14:15.300  INFO   MEASURE  P23 AF ok z=12.0408 mm; d1=115.1 um d2=115.6 um HV0.5=69.7\N{\c&HD9D1C9&}14:14:41.600  INFO   MEASURE  P24 AF ok z=12.0433 mm; d1=110.7 um d2=112.2 um HV0.5=74.6\N{\c&HD9D1C9&}14:15:07.900  INFO   MEASURE  P25 AF ok z=12.0362 mm; d1=107.0 um d2=107.8 um HV0.5=80.4
Dialogue: 1,0:01:21.76,0:01:22.56,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:14:41.600  INFO   MEASURE  P24 AF ok z=12.0433 mm; d1=110.7 um d2=112.2 um HV0.5=74.6\N{\c&HD9D1C9&}14:15:07.900  INFO   MEASURE  P25 AF ok z=12.0362 mm; d1=107.0 um d2=107.8 um HV0.5=80.4\N{\c&HD9D1C9&}14:15:08.300  INFO   RUN      R-1119-03 complete: 26 points (25 planned + 1 inserted), 1 measurement failed (P09)
Dialogue: 1,0:01:22.56,0:01:27.33,Log,,0,0,0,,{\an1\pos(24,1066)}{\c&HD9D1C9&}14:15:07.900  INFO   MEASURE  P25 AF ok z=12.0362 mm; d1=107.0 um d2=107.8 um HV0.5=80.4\N{\c&HD9D1C9&}14:15:08.300  INFO   RUN      R-1119-03 complete: 26 points (25 planned + 1 inserted), 1 measurement failed (P09)\N{\c&H90857D&}14:15:14.350  INFO   API      GET /api/v1/runs/R-1119-03
EOF
```

### 4.5 Render

```
ffmpeg -hide_banner \
  -i "2026-11-19 13-58-40.mkv" \
  -i IMG_4472.MOV \
  -filter_complex "$(cat hardness_clip.fg)" \
  -map "[vout]" -an \
  -c:v libx264 -preset slow -crf 16 -profile:v high -pix_fmt yuv420p -r 30 -g 60 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
  -map_metadata -1 -map_chapters -1 -movflags +faststart \
  hardness_clip.mp4
```

ffmpeg decodes the screen recording up to 938 s and the 4K phone video up to 212 s, so this takes a few minutes. Adding `-hwaccel videotoolbox` before each `-i` speeds up decoding.

### 4.6 Check the result

```
ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=width,height,r_frame_rate,nb_read_frames:format=duration:format_tags -of default=nw=1 hardness_clip.mp4
```

Expect 1920, 1080, 30/1, 2620 frames and 87.33 s. The tags should include no location and no creation_time.

```
for t in 25.9 32.5 36.3 38.0 40.0 44.6 47.2 69.95 72.3 74.0 76.1; do
  ffmpeg -v error -ss $t -i hardness_clip.mp4 -frames:v 1 -y check_$t.png
done
open check_*.png
```

- **36.3, 38.0, 40.0 and 44.6:** the gray box covers the curl output, and there's no `Authorization` line anywhere in the frame. At 38.0, also look just above the box for the tester's internal IP.
- **72.3, 74.0 and 76.1:** gray box in the top-right corner, no Slack text.
- **47.2:** Codex's queue output on the left and the new P09b row on the HVLink monitor on the right, in the same frame.
- **25.9:** the P09 row is red on the monitor and the strip shows the red FAILED line. **69.95:** 71.6 on the monitor and in the strip.

Your frame reads cover specific moments, and in the fast stretches (0:03–0:06, 0:13.7–0:19.3 and 1:16–1:22) a banner would flash by in a few frames. This puts the top-right corner of all 429 frames from those stretches into one image, so you can check them for other notifications (the crop assumes the default screen crop):

```
ffmpeg -v error -i hardness_clip.mp4 -vf "select='between(n,90,177)+between(n,411,579)+between(n,2283,2454)',crop=320:100:1060:66,tile=11x39" -frames:v 1 -y notif_sweep.png
open notif_sweep.png
```

When you're done, delete the check images. `crop_check.png` comes from the raw recording.

```
rm -f crop_check.png tone_*.png check_*.png notif_sweep.png
```

## 5. If you change something

- **Moving a cut.** Each segment has a screen `trim` line and, from S5 to C10, a phone line. The phone times equal the screen times minus 353.8 s, and both lines need the same `end_frame` = (end − start) × 30 / speed.
- **Overlay times after a moved cut.** A source moment lands at the segment's clip start plus (source time − the segment's source start) / speed. A log line at tester time T sits at phone time T − 14:05:34.7, which is screen time T − 13:59:40.9. If you move a cut, shift the overlay events after it by the same number of frames.
- **Changing the length.** If you shorten or lengthen the clip, also change the `end_frame` of `[cardA]` (frames before S5) or `[cardB]` (frames from O1 on) so that both panels still total the same number of frames.
