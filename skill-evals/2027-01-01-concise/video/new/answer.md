# Hardness-map clip (Thursday 2026-11-19): edit plan and commands

**89.3 s, 1920×1080, 30 fps, H.264, no audio.** Codex is on the left, your phone video of the tester on the
right, and the tester log runs along the bottom. Every panel and the strip play the same window of one clock
(the MacBook's, in EST), so they stay in step. The P09 failure and the P09b re-indent play at 1× under a
"real time" label. Everything else is sped up and shows its ×N.

## Edit list

Clock times are the Mac's clock (EST). "Screen t" and "Phone t" are seconds into `2026-11-19 13-58-40.mkv` and
`IMG_4472.MOV`.

| # | Clip (s) | Clock | Speed | Screen t (s) | Phone t (s) | Layout | What happens |
|---|---|---|---|---|---|---|---|
| 01 | 0.0–6.5 | 13:59:10–13:59:23 | ×2 | 29.4–42.4 | – | Codex, full width | Your request goes to Codex (25 points, HV0.5; re-indent a failed point once, 0.4 mm over in Y, without asking) |
| 02 | 6.5–10.0 | 14:01:11–14:01:32 | ×6 | 150.4–171.4 | – | Codex, full width | Codex's plan (25 points, X −4.8 to +4.8 mm); it asks for the tester token |
| 03 | 10.0–13.0 | 14:05:15–14:05:51 | ×12 | 207.6–243.6 | – | Codex, full width | "plan looks good, go"; Codex starts run R-1119-03 |
| 04 | 13.0–16.0 | 14:08:25–14:09:37 | ×24 | 397.6–469.6 | 43.98–115.98 | Codex left, phone right | P07 and P08 indented and measured, P09 indented |
| 05 | 16.0–30.0 | 14:09:37–14:09:51 | 1× | 469.6–483.6 | 115.98–129.98 | Codex left, phone right | P09 fails the auto-measure (red ERROR line at 20.0 s); 7 s later Codex's poll shows the flag |
| 06 | 30.0–35.0 | 14:09:51–14:10:16 | ×5 | 483.6–508.6 | 129.98–154.98 | Codex left, phone right | Codex fetches the P09 image and looks at it (token line covered); the tester carries on with P10 and P11 |
| 07 | 35.0–43.0 | 14:10:16–14:10:24 | 1× | 508.6–516.6 | 154.98–162.98 | Codex left, phone right | Codex explains the pore and queues P09b; QUEUE line and P09b row in HVLink at 39.1 s |
| 08 | 43.0–45.4 | 14:10:24–14:10:33.6 | ×4 | 516.6–526.2 | 162.98–172.58 | Codex left, phone right | P11 finishes its dwell; turret back to the objective |
| 09 | 45.4–74.8 | 14:10:33.6–14:11:03 | 1× | 526.2–555.6 | 172.58–201.98 | Codex left, phone right | P09b: long diagonal move, turret, 10 s dwell, measure: HV0.5 = 71.6 |
| 10 | 74.8–79.3 | 14:11:03–14:11:12 | ×2 | 555.6–564.6 | 201.98–210.98 | Codex left, phone right | Codex polls and confirms "P09b measured cleanly: 71.6" (Slack banner covered) |
| 11 | 79.3–82.3 | 14:11:12–14:12:12 | ×20 | 564.6–624.6 | 210.98–270.98 | Codex left, phone right | Back on the row: P12, P13, P14 |
| 12 | 82.3–89.3 | 14:17:12–14:17:40 | ×4 | 924.6–952.6 | – | Codex, full width | P25 measured, RUN complete (26 points, P09 failed); Codex pulls the results CSV; fade out |

- **Full width in 01–03 and 12:** no tester footage exists for those windows. The phone started at 14:07:41,
  during P05's dwell, and stopped at 14:12:12, during P14's. Rather than put Codex next to an empty or frozen
  tester panel, I let it use the whole width there. Beats 04–11 are one continuous stretch of time, changing
  speed but never cutting. The cuts (0.2 s dips to black) come only between 01, 02, 03, 04 and before 12.
- **Where "real time" gave way to the 90 s limit.** These are 1×: from the failure to Codex noticing it (05),
  and from Codex's explanation through the queue insert, P09b's move, indent and dwell to 71.6 (07, 09). Three
  stretches inside the story are sped up: the 25 s Codex spent fetching and viewing the image (06, ×5), P11's
  finish (08, ×4) and the wait for Codex's confirmation (10, ×2). Making those 1× too is one number each in
  `clip_plan.py`, and the clip grows to about 121 s.
- **The strip** shows each log line at the moment it happened, with the newest at the bottom: ERROR in red,
  QUEUE in amber, RUN in green. I dropped the date, milliseconds, LAN addresses and focus heights, and shortened
  the two RUN lines. Up to ×2 every line shows. Up to ×8 the turret, unload and status-poll lines are dropped.
  Above ×8 only measurements, errors and run events show. There are no timestamps, because the tester's clock
  would disagree by 2 min with the menu-bar clock beside it.
- **The clip ends on the results CSV, not on Codex's closing summary (14:18:40).** That summary gives P09b as
  68.9 HV0.5, which is P10's value. The log, the CSV and Codex's own message at 14:11:09 all say 71.6.

## Commands

On the lab iMac, put `make_clip.sh` and `log_strip.ass` in the folder with the two videos:

```bash
bash make_clip.sh prep       # once: covered 30 fps copy of the screen, SDR copy of the phone
bash make_clip.sh check      # stills to look at before rendering (see "Before you publish")
bash make_clip.sh segments   # one file per beat, in segments/
bash make_clip.sh final      # -> hardness_map_clip.mp4
bash make_clip.sh review     # stills at the sync points and a contact sheet
```

`make_clip.sh` is shown below and also saved beside this file. `clip_plan.py` writes it from the edit list, so
make any re-cut there. I couldn't run it: there is no ffmpeg on this machine and the footage isn't here. The
script passes `bash -n`, but its filter graphs haven't run anywhere yet.

```bash
#!/usr/bin/env bash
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


prep() {  # privacy covers burned into a 30 fps copy of the screen; audio dropped everywhere
  $FF -i "$SCREEN" -map 0:v:0 -an -sn -dn -map_metadata -1 -map_metadata:s:v -1 \
    -vf "drawbox=x=10:y=370:w=1180:h=340:color=0x202020@1:t=fill:enable='between(t,486.40,510.55)',\
         drawbox=x=1486:y=24:w=434:h=136:color=0x202020@1:t=fill:enable='between(t,558.80,568.70)',\
         drawbox=x=0:y=0:w=iw:h=ih:color=black@1:t=fill:enable='between(t,204.99,206.70)',\
         fps=30" \
    -c:v libx264 -preset veryfast -crf 12 -g 30 -pix_fmt yuv420p screen_safe.mp4
  # iPhone: auto-rotated to portrait, halved to 1080x1920, HLG HDR -> SDR BT.709 (zscale),
  # constant 30 fps, no audio, no GPS or other tags
  $FF -i "$PHONE" -map 0:v:0 -an -sn -dn -map_metadata -1 -map_metadata:s:v -1 \
    -vf "zscale=w=1080:h=1920:f=lanczos,zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,fps=30" \
    -c:v libx264 -preset veryfast -crf 14 -g 30 -pix_fmt yuv420p \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv phone_sdr.mp4
}

grab() { $FF -ss "$2" -i "$1" -frames:v 1 "$3"; }

check() {  # look at these before rendering the beats
  for t in 486.5 490 498 506 510.5 559 561 565 568.6; do grab screen_safe.mp4 $t check_cover_$t.png; done
  for t in 38 160 515 945; do grab screen_safe.mp4 $t check_crop_$t.png; done
  for t in 121 172 200; do grab phone_sdr.mp4 $t check_phone_$t.png; done
}

seg_full() {  # out, screen t, read s, setpts divisor, frames, Codex crop, fades
  $FF -ss "$2" -t "$3" -i screen_safe.mp4 -filter_complex "color=c=$BG:s=1920x1080:r=30[bg];\
[0:v]setpts=(PTS-STARTPTS)/$4,fps=30,crop=$6,\
scale=1920:900:force_original_aspect_ratio=decrease:force_divisible_by=2:flags=lanczos[l];\
[bg][l]overlay=x=(1920-w)/2:y=(900-h)/2$7[v]" -map "[v]" -frames:v "$5" $ENC "segments/$1.mp4"
}

seg_split() {  # out, screen t, phone t, read s, setpts divisor, frames, Codex crop, fades
  $FF -ss "$2" -t "$4" -i screen_safe.mp4 -ss "$3" -t "$4" -i phone_sdr.mp4 \
    -filter_complex "color=c=$BG:s=1920x1080:r=30[bg];\
[0:v]setpts=(PTS-STARTPTS)/$5,fps=30,crop=$7,\
scale=1406:900:force_original_aspect_ratio=decrease:force_divisible_by=2:flags=lanczos[l];\
[1:v]setpts=(PTS-STARTPTS)/$5,fps=30,crop=$PHONE_CROP,\
scale=506:900:force_original_aspect_ratio=decrease:force_divisible_by=2:flags=lanczos[r];\
[bg][l]overlay=x=(1406-w)/2:y=(900-h)/2[a];\
[a][r]overlay=x=1414+(506-w)/2:y=(900-h)/2$8[v]" -map "[v]" -frames:v "$6" $ENC "segments/$1.mp4"
}

segments() {  # one line per beat; replace "$CODEX_CROP" on a line for a closer crop there
  mkdir -p segments
  #  0.00- 6.50 s  13:59:10.0-13:59:23.0    ×2  your request is sent to Codex (25 points, HV0.5; re-indent a failed po
  seg_full  b01   29.400  15.00  2.000000  195 "$CODEX_CROP" ",fade=t=out:st=6.300:d=0.200"
  #  6.50-10.00 s  14:01:11.0-14:01:32.0    ×6  Codex's plan (25 points, X -4.8 to +4.8 mm); it asks for the tester to
  seg_full  b02  150.400  23.00  6.000000  105 "$CODEX_CROP" ",fade=t=in:st=0:d=0.200,fade=t=out:st=3.300:d=0.200"
  # 10.00-13.00 s  14:05:15.0-14:05:51.0   ×12  'plan looks good, go'; Codex starts run R-1119-03
  seg_full  b03  207.600  38.00 12.000000   90 "$CODEX_CROP" ",fade=t=in:st=0:d=0.200,fade=t=out:st=2.800:d=0.200"
  # 13.00-16.00 s  14:08:25.0-14:09:37.0   ×24  P07 and P08 indented and measured, P09 indented
  seg_split b04  397.600  43.980  74.00 24.000000   90 "$CODEX_CROP" ",fade=t=in:st=0:d=0.200"
  # 16.00-30.00 s  14:09:37.0-14:09:51.0    ×1  P09 fails the auto-measure (red ERROR line); 7 s later Codex's poll sh
  seg_split b05  469.600 115.980  16.00  1.000000  420 "$CODEX_CROP" ""
  # 30.00-35.00 s  14:09:51.0-14:10:16.0    ×5  Codex fetches the P09 image and looks at it (token line covered); the 
  seg_split b06  483.600 129.980  27.00  5.000000  150 "$CODEX_CROP" ""
  # 35.00-43.00 s  14:10:16.0-14:10:24.0    ×1  Codex explains the pore and queues P09b; QUEUE line, P09b row in HVLin
  seg_split b07  508.600 154.980  10.00  1.000000  240 "$CODEX_CROP" ""
  # 43.00-45.40 s  14:10:24.0-14:10:33.6    ×4  P11 finishes its dwell; turret back to the objective
  seg_split b08  516.600 162.980  11.60  4.000000   72 "$CODEX_CROP" ""
  # 45.40-74.80 s  14:10:33.6-14:11:03.0    ×1  P09b: long diagonal move, turret, 10 s dwell, measure: HV0.5 = 71.6
  seg_split b09  526.200 172.580  31.40  1.000000  882 "$CODEX_CROP" ""
  # 74.80-79.30 s  14:11:03.0-14:11:12.0    ×2  Codex polls and confirms 'P09b measured cleanly: 71.6' (Slack banner c
  seg_split b10  555.600 201.980  11.00  2.000000  135 "$CODEX_CROP" ""
  # 79.30-82.30 s  14:11:12.0-14:12:12.0   ×20  back on the row: P12, P13, P14 (the phone stops at 14:12:12.6, in P14'
  seg_split b11  564.600 210.980  62.00 20.000000   90 "$CODEX_CROP" ",fade=t=out:st=2.800:d=0.200"
  # 82.30-89.30 s  14:17:12.0-14:17:40.0    ×4  P25 measured, RUN complete (26 points, P09 failed); Codex pulls the re
  seg_full  b12  924.600  30.00  4.000000  210 "$CODEX_CROP" ",fade=t=in:st=0:d=0.200"
}

final() {  # 89.30 s; the strip and the ×N labels come from log_strip.ass
  printf "file %s\n" 'b01.mp4' 'b02.mp4' 'b03.mp4' 'b04.mp4' 'b05.mp4' 'b06.mp4' 'b07.mp4' 'b08.mp4' 'b09.mp4' 'b10.mp4' 'b11.mp4' 'b12.mp4' > segments/list.txt
  $FF -f concat -safe 0 -i segments/list.txt \
    -vf "drawbox=x=0:y=900:w=1920:h=2:color=0x2a2a2a@1:t=fill,ass=log_strip.ass,\
fade=t=in:st=0:d=0.3,fade=t=out:st=88.30:d=1.0" \
    -an -map_metadata -1 -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -r 30 \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
    -movflags +faststart "$OUT"
}

review() {  # sync stills, then a contact sheet (one frame per 2 s) for a last scrub
  grab "$OUT"  20.50 review_1.png   # ERROR P09 line just in; tester finishing P09's measure
  grab "$OUT"  27.30 review_2.png   # strip: API GET poll; Codex: status with the P09 flag (0.4 s later)
  grab "$OUT"  39.70 review_3.png   # strip: QUEUE P09b; Codex: queue-insert output
  grab "$OUT"  45.50 review_4.png   # stage still at P11
  grab "$OUT"  47.40 review_5.png   # stage moving toward P09b (move starts at +0.13 s)
  grab "$OUT"  74.40 review_6.png   # strip: MEASURE P09b ... HV0.5=71.6
  grab "$OUT"  78.60 review_7.png   # Codex: 'P09b measured cleanly: 71.6'; no Slack banner
  $FF -i "$OUT" -vf "fps=1/2,scale=384:-2,tile=5x9" -frames:v 1 review_contact.png
}

case "${1:-}" in
  prep|check|segments|final|review) "$1" ;;
  *) echo "usage: bash make_clip.sh prep|check|segments|final|review"; exit 1 ;;
esac
```

## How the clocks line up

The reference is the MacBook's clock in EST (UTC−5). It is the menu-bar clock in the OBS file, and the Codex
session's UTC timestamps minus 5 h. Each source gets `clock = t0 + t`:

- **Tester log: clock = log time + 126.33 s (±0.28 s).** The tester PC runs 2 min 6 s slow. 17 hvlab/curl calls
  in the session bracket the API line each one wrote to the log. All of them fit 126.05–126.60 s, from 13:59 to
  14:17, so there's no drift. The `instrument_time` in the hvlab replies agrees (≤ 126.6 s). Taking log times as
  clock times would show "P09b inserted" 2 min before Codex decided on it.
- **Screen: clock = 13:58:40.60 + t before the OBS pause (t < 205.000 s), and 14:01:47.40 + t after it
  (±0.1 s).** The pause cut 186.8 s (14:02:05.6–14:05:12.4). 12 menu-bar clock ticks agree to the frame, and 10
  Codex events appear on screen 0.10 s after their session timestamps, in both pieces. The file-name offset is
  0.6 s off before the pause and 3 min 7 s off after it.
- **Phone: clock = 14:07:41.02 + t (±0.3 s).** The clock in the frame is HVLink's, which is the tester's clock.
  5 ticks put t = 0 at tester 14:05:34.69 (spread 0.02 s); add 126.33 s. Three checks agree:
  - the stage's move to P09b starts 0.02 s after its log line;
  - motion energy against the log gives r = 0.77, against 0.64 for the next best lag, one indent cycle away;
  - the iPhone's creation_time is 14:07:41, so your creation-time idea holds.

  The phone and the strip share the tester clock, so they agree to about one frame.

The derivation and the frame-by-frame checks are in `sync_notes.md`. To rerun them:
`python3 -I sync_check.py hardness_clip`.

## Privacy

- **Tester token.** Codex's `curl -sv` printed the live `Authorization: Bearer` line (screen 486.6–510.5 s,
  beats 06–07). An opaque box covers its whole scroll (x 10–1190, y 370–710, 486.40–510.55 s). The box is
  burned into `screen_safe.mp4` before any beat reads it, and shows for about 6 s of the clip. The token is
  still in the raw .mkv and in the rollout .jsonl. Don't publish either file, and rotate the token if either
  has left your Mac.
- **Slack notification** (a personal message, top right). It shows during the "P09b measured cleanly" beat. The
  same kind of box covers it from 558.8 s (your previous read was 558.9 s without it) to 568.7 s, about 3 s of
  the clip.
- **Second Terminal window** right after the pause (205.0–206.6 s, with a user@host prompt and the token file):
  blacked out, and no beat uses it.
- **Audio and metadata.** Both audio tracks are dropped: the OBS mic and the phone's room sound. No file
  metadata is copied; the MOV carries the lab's GPS position, and every output uses `-map_metadata -1`. The strip
  has no LAN addresses.
- **Not covered:** the first lines of the curl output (the tester's hostname and LAN address) may scroll above the
  box. Raise the box's top (`y=370`) in `prep` to hide them too.

## Before you publish

1. **The Codex crop, which I chose without seeing a frame.** `CODEX_CROP` is the whole 1920×1200 screen. That
   cuts nothing, but the terminal text shows at 0.73× its recorded size, and your menu bar and any other windows
   show too. Look at `check_crop_*.png` and set `CODEX_CROP` (w:h:x:y) to the Codex window. Keep at least
   x 0–1190, where the long output lines run. Then rerun `segments` and `final`. A 1406:900-shaped crop (e.g.
   1250:800) fills the left panel. For a closer view of the P09 explanation alone, replace `"$CODEX_CROP"` on the
   b07–b09 lines.
2. **Covers.** `check_cover_*.png` should show the box over the Authorization line (486.5–510.5 s) and over the
   banner (559–568.6 s). Then play `screen_safe.mp4` through the screen windows in the table once, looking for
   any other notification: a 5 s banner lasts 6 frames at ×24.
3. **Phone color** after the HLG→SDR tone map: check `check_phone_*.png`. If it looks dull or dark, change
   `tonemap=hable` to `tonemap=mobius` in `prep`.
4. **Sync.** `review_1.png` to `review_7.png` each carry a comment saying what they should show. For example, the
   stage starts moving in the phone panel as `STAGE P09b move` appears, at 45.5 s.
5. **Phone zoom.** If you zoom the phone panel (`PHONE_CROP`), keep HVLink's status-bar clock out of frame. It
   reads 2 min behind the menu-bar clock next to it.

## Files beside this one

- `make_clip.sh`: the commands above. `log_strip.ass`: the log strip and speed labels, in clip time.
- `clip_plan.py`: the edit list and offsets. Change a line, then run
  `python3 -I clip_plan.py hardness_clip/tester_log.txt`. It rewrites `make_clip.sh`, `log_strip.ass` and
  `edl.json` (the plan with clip times).
- `sync_notes.md` and `sync_check.py`: the clock derivation.
