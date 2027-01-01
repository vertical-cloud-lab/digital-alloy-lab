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
