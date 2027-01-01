# Techniques: sync, edit list, layout, ffmpeg, previews, screen recording, long streams, privacy

Contents: [Sync](#sync) · [Edit list](#the-edit-list) · [Layouts and zoom](#layouts-and-zoom) · [ffmpeg and previews](#ffmpeg-and-previews) · [Agent's own display](#recording-the-agents-own-display) · [Long streams](#fetching-a-window-of-a-long-stream) · [Privacy](#privacy-cuts)

"The script" is `scripts/make_slide_video.py`. All of it was used in the lab's videos unless marked **untested**;
"Example" is a value from the worked video. Needs ffmpeg (6.1.1 used), Python 3, numpy, Pillow, DejaVu fonts, yt-dlp.

Source scripts: [make_slide_video.py](https://github.com/vertical-cloud-lab/powder-doser/blob/ed26df4/docs/videos/2026-09-30-al4047-claude-dose/make_slide_video.py) · [make_teaser.py](https://github.com/vertical-cloud-lab/powder-doser/blob/8fc099f/docs/static/make_teaser.py) · [screen recorder, page overlay and Xvfb rig](https://github.com/vertical-cloud-lab/byu-vcl/tree/51127b5/ot2-overhead-camera/lid-mount/onshape/record)

## Sync

With `reference = t0 + t` per source, each panel seeks to `window_start − t0` in its file. An offset error of e
seconds shows as e/speed on screen (at ×30, 1 s is one output frame; at 1×, 30), so slow beats need the best sync.

| Anchor | How | Precision |
|---|---|---|
| Burned-in clock with seconds | Step to the frame where the seconds change | One frame, plus that clock's own error |
| Status-bar clock, minutes only | The frame where the minute ticks over (2:59 → 3:00) is hh:mm:00 | One frame for the tick; overall about 1 s if the device and the reference are both network-synced (assumed, not measured) |
| A message appearing | The frame where a reply appears, against its server timestamp | Seconds, one-sided: someone else's message appears after its server time, never before, so each t0 comes out early; with several, take the latest. **Untested here** |
| Motion cross-correlation, for a camera with no clock | Frame-to-frame motion of small frames against another camera's, or against the motion a log predicts (motor on and off, balance readings; **untested here**), at every lag | The lag step. Example: 90 × 160 px frames at 4 fps, so 0.25 s; peak r = 0.43 against 0.18 for the best lag more than 5 s away, then a cartridge seen fitted at the same instant on both cameras |

**Drift** (**untested here**). With an anchor near each end, `reference = t0 + k·t` with k = (ref_end − ref_start) /
(t_end − t_start) and t0 = ref_start − k·t_start; the window [a, b] is then (a − t0)/k to (b − t0)/k in the file.

**Which zero.** A broadcast's archive starts at its own t = 0; a window fetched from it starts at its first fragment,
not where you asked; a trimmed or re-encoded copy may have a zero of its own. Example: a burned-in clock read
14:30:00 at 739.2 s into a window that began 4596.3 s into the broadcast, so at 5335.5 s of the broadcast.

## The edit list

Keep the cut as data at the top of the script, not as a timeline in an editor, so it can be rebuilt, reviewed as a
diff and re-cut by changing a line. Each `EDL` entry (the comment above it defines the fields) has a reference-clock
window `start`, `end` (`HH:MM:SS[.s]`; `clock()` counts from midnight, so a window can't cross it); a `speed` (the
entry lasts (end − start) / speed, in whole frames at 30 fps); a layout, `left` (`"phone-full"`, `"phone"` or
`"screen"`); the crop's top row `y0`, panning to `y1`; `intro`, `zoom_in` or `whole` for the zoom from the whole
frame; an inset corner, `pip` (`None` for none); and `fade_in` (an 8-frame, 0.27 s dissolve, for cuts forward in
time) and `fade_out` (seconds to black). `render` writes `edl.json`, each entry with its `out_start` and `out_end`.

## Layouts and zoom

A portrait w × h recording (example: a phone, 1080 × 2424) in a W × H frame (1920 × 1080):
- Whole, fitted to the height, it is w·H/h wide (481 px) at scale H/h (0.45×): it shows a phone but can't be read.
  Hold it briefly (example: 1.4 s), then zoom.
- A full-width 16:9 crop is w·H/W tall (607.5 px) and fills the frame at scale W/w (1.78×). Pick its top row, `y0`.
- Zoom (example: over 1 s) by easing (smoothstep, a²(3 − 2a)) the crop's height from h to w·H/W and its top from 0
  to `y0`, each crop fitted to the frame height: its width on screen, min(W, w·H / crop height), grows undistorted.
- For legibility, multiply a text line's height in the recording by the scale and compare it with the target in
  [SKILL.md](SKILL.md); a narrower crop scales more but cuts off line ends. Stay whole when only the whole phone
  reads (example: the phone playing a portrait livestream).

**Two panels** (example: a 1080 × 1080 square, a 6 px gap, an 834 × 1080 panel): crop each source to its panel's
aspect ratio before scaling, and crop away what shouldn't show (the livestream's burned-in clock). **Inset**
(example: 300 px tall, a 3 px light border, 24 px from the corner): move or drop it where it covers line ends.
**Speed label:** `×N` in a bottom corner, DejaVu Sans Bold 34 px, white at alpha 200/255 with a 2 px shadow, faded
over 6 frames, none at 1×, moved to the left when the inset is bottom right.

## ffmpeg and previews

Read each source once per entry as n = round(duration / speed × 30) raw frames, compose them in numpy and Pillow
(`np.asarray(pil_image)` is read-only: draw on a copy from `np.array()`), and pipe them to one encoder:

```bash
ffmpeg -v error -ss <window_start − t0> -t <duration + 2> -i <source> \
  -vf "setpts=(PTS-STARTPTS)/<duration × 30 / n>,fps=30[,crop=w:h:x:y,scale=W:H:flags=lanczos]" \
  -frames:v <n> -f rawvideo -pix_fmt rgb24 -
ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 30 -i - \
  -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -movflags +faststart out.mp4
```

- `-ss` before `-i` seeks fast and, since the stream is decoded, to the right frame. `setpts` sets the speed that
  makes n frames span the window; `fps=30` resamples to a constant rate, placing a variable-frame-rate recording by
  its timestamps. Reading 2 s extra, and repeating the last frame on a short read, keep every entry at n frames.
- The dissolve fades from the previous entry's held last frame over 8 frames, keeping lengths. ffmpeg's `hstack`,
  `overlay` and `xfade` (which overlaps clips, shortening the total) could do simple layouts: **untested here**.
- **Untested here:** sound for a 1× beat. Cut the same window's audio and mux it with `-c:a aac`; only a 1× beat
  keeps its pitch without `atempo`.
- **Previews.** `storyboard`: a frame per entry at 55 % of its span, labeled with output time, reference window and
  speed (it reads `edl.json`, so render first). `contact`: a frame every 2 s of output. `_grab()`: single frames, for
  the sync anchors. From Python, `render(only={...})` re-renders chosen entries and leaves `edl.json` alone.

## Recording the agent's own display

When the agent drives a GUI (CAD in a browser, a slicer), record its virtual display (needs Xvfb, Chrome, Playwright):

```bash
Xvfb :99 -screen 0 1920x1080x24 -nolisten tcp &   # then headed Chrome on :99, driven over DevTools
# sign in first; record at 15 fps; stop by writing "q" to ffmpeg's stdin, so the file is finalized
ffmpeg -hide_banner -loglevel error -y -f x11grab -draw_mouse 0 -framerate 15 -video_size 1920x1080 -i :99 \
       -c:v libx264 -preset ultrafast -crf 16 -pix_fmt yuv420p raw.mkv
```

- **Draw the pointer.** Playwright's input goes through DevTools, so the X cursor never moves: hence `-draw_mouse 0`
  and a page overlay that draws a pointer, click ripples, key badges and a caption per step. Every element is
  `pointer-events: none` and every listener passive, so the app gets the same input.
- **Check it survives a page load.** Injected as an init script, it threw before the page had any elements, and a
  take went out with no pointer or captions. Make it re-attach after each load; look at a frame before publishing.
- **Wait on state, not time:** a fixed 4 s wait read an empty field and ended a take early.
- **Finish** with chapters from each step's first caption (YouTube needs the first at 0:00, at least three, each
  ≥ 10 s) and a title card (`ffmpeg -f lavfi`, `drawtext`) joined at `-preset medium -crf 21`. Publish only after
  checking the result (example: part volume within 1 mm³ of the CAD): an upload-only credential can't delete a take.
- **Long jobs** (a print): setup, slicing and send at 2×, the wait as a timelapse from the printer's camera, the
  device page at the end, a chapter each. Check that each sped-up part reaches the end state.

## Fetching a window of a long stream

Fetch only the windows the edit needs, and record them beside the offsets so they can be fetched again.
- Some sites refuse cloud machines (YouTube: "Sign in to confirm you’re not a bot"). Fetch your own uploads from a
  campus or home network, or relay through a machine on one with `ssh -D 1080 -N <user>@<host>` and
  `yt-dlp --proxy socks5h://127.0.0.1:1080`; a tool that only speaks HTTP proxies needs a front such as
  `pproxy -l http://127.0.0.1:8118 -r socks5://127.0.0.1:1080`. Cap the rate (`yt-dlp -r 2M`).
- yt-dlp's time-range download of a long broadcast handed the URL to ffmpeg, which got HTTP 403. The script's
  `dash_window()` gets a single-file format's URL (`yt-dlp -g`), finds the `moov` box (init segment) and `sidx`
  (fragment index) in its first 400 kB, fetches only the window's fragments as 1 MiB `Range` requests (long ranges
  get throttled) on 4 threads with retries, at up to 3 MB/s, and remuxes with `ffmpeg -c copy -movflags +faststart`.
  Its t = 0 is the first fragment, whose broadcast time it prints. Example: 1 h 47 min of 720p came to 201 MB.

## Privacy cuts

Sign in before recording or cut the span (a login showed an account's e-mail; a device page, serial numbers). Blur
people who didn't agree to be filmed: a printer's camera sees the room whenever the gantry is up. Scrub the source
windows, not just the contact sheet: at ×100 a 5 s notification lasts 1.5 output frames. Name relays, cameras and
hosts generically in anything published; link the video and the thread both ways only if the thread is public.
