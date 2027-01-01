# What we have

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
