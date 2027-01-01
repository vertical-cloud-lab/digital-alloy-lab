# Thursday's furnace run: recording checklist and edit plan

Each recording will carry a clock you can read in its frames, and each clock gets tied to exact time (NTP). The
screen recording gets a clock overlay with tenths of a second. The GoPro, whose clock was never set, films a phone
showing exact time at the start and at the end. The lab PC's hand-set clock is measured rather than trusted. The run
start, seen three ways (the agent's click in the web UI, the controller's panel responding, the status change in the
CSV), then checks each offset independently. The chat's server timestamps, the agent's log and the CSV tell you where
each moment is, so nobody has to scrub 4 h of video, and the 90 s and 10 min cuts are two edit lists over the same
offsets.

## Changes to your setup

| In setup.md | Problem | Fix |
|---|---|---|
| GoPro, one battery | Lasts far less than 4 h of continuous video | Run it from a USB-C wall adapter |
| GoPro, one 64 GB card | 6 h fits only below about 24 Mbit/s (1 Mbit/s fills 0.45 GB an hour); GoPro video usually runs well above that | A 256 GB card; confirm with the rehearsal file |
| GoPro clock never set | No usable time in the footage | It films an exact-time phone clock at the start and the end |
| Teams, Outlook, lab accounts on the laptop | Pop-ups, names and addresses in the recording | Quit the apps, Do not disturb, sign in before recording, close other tabs |
| OBS never used for a long take | A crash loses a plain .mp4; dropped frames and disk use unknown | .mkv at the native 2560x1440, a clock overlay, a 30-45 min rehearsal |
| Lab PC clock set by hand | The CSV's times can be minutes off (check the hour too) | Measure its offset at the start and the end; don't change it on the day |
| "About 4 h", then furnace-cool | Cooling from 950 °C takes hours, so the length depends on when you stop | Decide the end point; size power and storage for 6 h |

## 1. Before Thursday

### Buy or find
- [ ] A 256 GB microSD card, V30 or faster and on GoPro's list for the HERO11. Keep the 64 GB card as the spare.
- [ ] A USB-C wall adapter and a 2-3 m USB-C cable for the GoPro. Route the cable away from hot surfaces and tape it down.
- [ ] A lamp, if the room lights are on an occupancy timer: with nobody moving for hours they switch off, and the
  GoPro sees only the display.
- [ ] Tape to mark the tripod's feet, so a bumped camera can go back where the crops expect it.

### Decide with whoever runs the agent
- [ ] **The end point.** Ramp and hold take 3.5 h; cooling takes hours more. Pick when the agent's supervision and the
  recording end (for example, its final report once the program has ended).
- [ ] **A visible browser.** The agent must drive a headed Chrome window on the laptop's own screen; a headless browser
  can't be recorded.
- [ ] **A fixed window layout.** The furnace web UI on the left; on the right, the run's chat channel, so the agent's
  messages arrive on camera. Skip the chat window if the agent already posts through a chat tab in its own browser, or
  if it works from screenshots and a second window could distract it. Nothing moves all run, so crops chosen once stay
  valid.
- [ ] **Bigger text.** Set Chrome's page zoom so ordinary text in the web UI and the chat is about 36 px tall on the
  2560x1440 screen (16 px text × 150 % Windows scaling × 150 % zoom; measure on a screenshot). The talk can then show
  crops 1.5 times as wide (table in 4.3). Rehearse with the agent at that zoom.
- [ ] **A chat channel just for the run,** so no unrelated messages get filmed. Tell the people in it.
- [ ] **Sound.** The plan is a silent video, with the GoPro's audio used only to find the claps. Say now if you want
  sound in some real-time moments.

### Set up the laptop (Windows 11)
- [ ] Pause Windows Update for a week (Settings > Windows Update), so it can't restart the laptop mid-run.
- [ ] Power: plugged in, lid open; screen and sleep "Never" when plugged in; no screen saver; Dynamic lock off
  (Settings > Accounts > Sign-in options). A locked screen stops the agent and records a lock screen.
- [ ] Date & time: "Set time automatically" on, the right time zone. Optional backup clock in the picture: Taskbar
  behaviors > "Show seconds in system tray clock".
- [ ] OBS, in a new profile and scene collection named `furnace-run`:
  - Video: base and output resolution both 2560x1440 (the edit crops into it, so don't downscale), 30 fps.
  - Output (Simple mode is fine): recording format Matroska (.mkv), which survives a crash or a power cut and which
    ffmpeg reads directly; a hardware encoder (NVENC, QuickSync or AMD) if one is listed; quality "High Quality,
    Medium File Size"; a folder on a drive with at least 50 GB free.
  - Audio: Desktop Audio and Mic/Aux "Disabled" (no notification sounds, no conversations).
  - General: "Hide OBS windows from screen capture" on.
  - Sources: Display Capture of the laptop screen, capture method "Windows 10 (1903 and up)" (the one that works on
    laptops with two GPUs), cursor on. Above it, a Browser source: Local file `clock.html` (appendix), 800 x 64, placed
    bottom-left over the taskbar, which the edit crops away anyway. The clock is only in the recording, not on the
    screen the agent sees.
  - Settings > Personalization > Taskbar > Other system tray icons: OBS on, so its recording dot stays visible.
- [ ] The agent's Chrome profile: every sign-in it needs (furnace UI, chat) done before recording starts; unrelated
  tabs closed; bookmarks bar hidden (Ctrl+Shift+B).

### Set up the GoPro HERO11
- [ ] Connect it once to the GoPro Quik app, which sets its date and time from the phone, then turn wireless off. File
  times are then roughly right, which helps find things; the sync still comes from the phone clock it films.
- [ ] 1080p at 30 fps (4K if the rehearsal shows the controller's digits too small), lens Linear, HyperSmooth off,
  anti-flicker at your mains frequency (60 Hz in North America), GPS off. If the digits bloom, lower the exposure
  compensation (-0.5 to -1) in Protune.
- [ ] Power from the wall adapter; leave the battery in as a buffer in case the plug gets pulled.
- [ ] Format the new card in the camera.
- [ ] Tripod at least 1 m from the door, not above the furnace or in its hot air; door and controller display in
  frame, controller near the center; feet marked with tape. The rehearsal can't test the heat of a furnace at 950 °C,
  so keep the distance.

### Rehearse (30-45 min, same room and positions, by Tuesday)
- [ ] Run section 2 up to the request, with a harmless task for the agent (read the UI, post one chat message), then
  do sync 2 and stop.
- [ ] GoPro file: no heat warning; 5 min of it × 72 (6 h) fits in 90 % of the card; the phone's seconds readable frame
  by frame; the controller's digits at least about 50 px tall and not blown out.
- [ ] OBS file: the Stats dock showed no missed or skipped frames; 5 min × 72 fits in the free disk space; the overlay
  and time.is readable in the same frames; ordinary text in the UI and the chat measured in px.
- [ ] Run the steps in 4.1 on these files: join the chapters, read both syncs, and check that the GoPro offsets from
  sync 1 and sync 2 agree within a few frames and that the chat message appears after its server time.
- [ ] Pick the crops on rehearsal frames (UI, chat, whole furnace, controller close-up) and write them down.
- [ ] Measure the lab PC's offset (method in section 2) and look at the CSV's time column: date, seconds, which time
  zone. If the web UI shows the lab PC's time, it's recorded beside the overlay all run: the CSV's offset for free.

## 2. On the day

Keep a run log on paper or the phone: the time to the minute for each step marked **log**, and anything unexpected.
The footage supplies the seconds.

### About an hour before the request
- [ ] Laptop plugged in, updates paused, Do not disturb on. Quit Teams and Outlook from their tray icons (quitting
  also stops reminder windows and calls that Do not disturb may let through), unless the agent posts through one of
  them; then leave that one open on the run's channel.
- [ ] **log** Date & time > Sync now. Open time.is (or time.gov) in a browser other than the agent's and note the
  laptop's offset.
- [ ] Agent's Chrome: signed in, unrelated tabs closed, zoom and window layout as rehearsed.
- [ ] **log** Lab PC offset: time.is in its browser if it has internet. If not, run this in PowerShell (it only reads
  the clock), enlarge the font, and photograph the window with the phone showing time.is beside it:
  ```powershell
  while ($true) { Write-Host -NoNewline ("`r" + (Get-Date -Format "yyyy-MM-dd HH:mm:ss.f")); Start-Sleep -Milliseconds 50 }
  ```
- [ ] CSV: note its path and check that rows are being added with `Get-Content -Tail 3 <file>`. Never open the live
  file in Excel: Excel locks it, and the logger may fail to write.
- [ ] GoPro: new card, wall power, rehearsed settings, tripod on its marks, lights on.
- [ ] Phone: time.is open (exact time with seconds, corrected for the phone's own error), brightness medium,
  notifications off.
- [ ] A sign on the lab door: camera recording, and until when.

### About 15 min before: start both recordings, then sync
Both run from before the request to after the agent's last message: a request that wasn't recorded can't be added in
the edit.
- [ ] **log** Start the GoPro; check that its timer runs.
- [ ] **log** Start the OBS recording; check the overlay in the preview and that the file in the recording folder
  grows. Minimize OBS and leave it closed until the end (an open window could sit where the agent clicks).
- [ ] **log** Sync 1, GoPro: hold the phone 30-50 cm from the lens for 10 s, so several seconds tick over; clap once
  with the phone in view; say "sync one".
- [ ] Sync 1, screen: show time.is on the laptop, in the other browser, for 10 s so OBS records it with the overlay;
  close it.
- [ ] **log** If the sample goes in today, load it now, in the camera's view.

### The request
- [ ] Send it where the recording sees it: the agent's prompt on the laptop, or the chat window on screen. Any
  correction later goes the same way; those moments stay in the video.

### Every 30 min (without touching the laptop or the tripod)
- [ ] OBS's tray icon shows the red recording dot; the GoPro is recording, powered, with no heat warning; the CSV still
  grows.
- [ ] **log** Anything that happens: someone in frame, the door opened, an alarm, a sign-in page on the laptop, a
  correction typed to the agent, a bumped tripod.
- [ ] **log** If a recorder has stopped, restart it at once and repeat sync 1 for it: each new file needs its own
  anchor.

### After the agent's last message
- [ ] **log** Sync 2: phone clock and clap to the GoPro ("sync two"); time.is on the laptop for 10 s; the lab PC's
  offset again.
- [ ] Stop OBS (Stop Recording), then the GoPro. Wait for the GoPro's light to go out before unplugging it or taking
  the card.

## 3. The same day: secure the files
- [ ] Copy with a card reader or a plain file copy (not an app that re-encodes) into one folder:
  - `raw/gopro/`: the whole DCIM folder: every chapter (GX01xxxx.MP4, GX02xxxx.MP4, ...) and the .LRV low-resolution
    previews, which are quick to browse;
  - `raw/obs/`: the .mkv;
  - `raw/csv/`: a copy of the CSV taken after the run;
  - `raw/chat/`: the run's messages exported with server timestamps to the second (the app often shows only minutes);
  - `raw/agent/`: the agent's transcript or log with its timestamps (it times every action);
  - `notes/`: the run log and the clock photos.
- [ ] Write `sources.md`, one line per file: what it shows, its clock, frame rate, duration, anything private in it.
- [ ] Checksums, then a copy on storage that outlives the laptop and the card; keep the card until the copy checks out:
  ```powershell
  Get-ChildItem -Recurse -File .\raw | Get-FileHash -Algorithm SHA256 | Export-Csv -NoTypeInformation .\SHA256SUMS.csv
  ```
- [ ] Work only on copies, and don't publish the raw files: they show the taskbar, tabs and accounts and carry the
  room's sound.

## 4. The edit

### 4.1 One clock, one offset per source
The reference is exact local time, with its UTC offset written once at the top of the edit script. Convert the chat
export (often UTC) and the CSV (the lab PC's local time, perhaps without the daylight-saving change) explicitly. Each
source gets `reference = t0 + k·t`, with t the time in its file and k = 1 unless the end anchor shows drift. Use an
offset only once its two anchors agree.

| Source | Its clock | Anchor 1 | Anchor 2, independent | Expected error |
|---|---|---|---|---|
| Screen: OBS .mkv, 2560x1440, 30 fps | Overlay (laptop clock, NTP) | The overlay on any frame, corrected by the laptop's error read off the time.is frames at sync 1 and 2 | Chat messages appearing vs. their server times; each puts t0 a little early, so take the latest | ~0.1 s |
| Furnace: GoPro, 30 fps, chapters joined | None (its file times are rough and carry no real time zone: use them only to find the claps) | The frame where the phone's seconds tick over at sync 1; sync 2 gives the drift k | The run start: the panel responding vs. the agent's click in the screen recording | ≤ 0.5 s |
| CSV, a row every 10 s | Lab PC, hand-set | Its offset, measured at the start and the end | The run-start row; the panel's reading at 2-3 temperatures on the ramp vs. the matching rows | ±10 s |

- The chat export's server times are reference-grade. The agent's log (laptop or server clock; check which) locates
  each action, including clicks that leave no visible pointer when an agent drives Chrome through DevTools.
- Drift: with anchors (t₁, ref₁) and (t₂, ref₂), k = (ref₂ − ref₁)/(t₂ − t₁) and t0 = ref₁ − k·t₁; a reference
  window [a, b] is (a − t0)/k to (b − t0)/k in the file. A camera's clock can drift by up to about a second in 6 h.
- An offset error e shows as e/speed on screen: 0.5 s is 5 frames at ×3 and invisible at ×400. That is why the slow
  moments (the request, the start, the report) sit close to the best anchors.
- Read a clock by stepping to the frame where its seconds change (`mpv --osd-level=3 --osd-fractions <file>`, then
  `.` and `,`) and noting the file time.
- Join the GoPro chapters without re-encoding. Chapters of one recording share the last four digits (here 0123):
  ```bash
  ls G?[0-9][0-9]0123.MP4 | sort | sed "s/^/file '/; s/$/'/" > chapters.txt
  ffmpeg -f concat -safe 0 -i chapters.txt -map 0:v -map 0:a -c copy furnace_cam.mp4
  ```
  Then check that its duration (`ffprobe -v error -show_entries format=duration -of csv=p=0 furnace_cam.mp4`) equals
  the sum of the chapters'.

### 4.2 The beats, found in the logs
Take each time from the chat export, the agent's log or the CSV, then confirm it on video: **R** the request, **S**
the program start, **M** the agent's status messages, **H** 950 °C reached, **C** any correction a person typed
mid-run (keep it: it shows the human in the loop), **E** the end of the hold, **F** the agent's final report.

### 4.3 Layouts and readable text (1920x1080, 30 fps)
- **side**, for the machine working: the screen crop in a 1280 x 1080 panel on the left, a 6 px gap, the furnace in a
  634 x 1080 panel on the right (wider if the door and the controller sit side by side rather than stacked). The
  furnace panel opens on the whole furnace and zooms to the controller display at the run start.
- **screen**, for text the viewer reads (the request, messages, the report): a 16:9 screen crop fills the frame, with
  the controller close-up as an inset about 360 px tall in a corner. Move the inset if it covers line ends.
- `×N` in a bottom corner whenever the speed isn't 1×. The lists below run continuously; if you skip a span instead,
  dissolve across the cut.

On a full-screen 1080p slide, text needs to be about 48 px tall to read from the back of a room. The text height h you
measured in the rehearsal sets the widest crop:

| h in the recording | side panel: crop width at most | screen layout: crop at most |
|---|---|---|
| 24 px (100 % page zoom at 150 % scaling) | 640 px (scale ×2) | 960 x 540 |
| 36 px | 960 px (×1.33) | 1440 x 810 |
| 48 px | 1280 px (×1) | 1920 x 1080 |

The controller's digits follow the same rule. The group version, watched closer on monitors, can use wider crops;
judge them on the storyboard.

### 4.4 Edit lists
Windows are relative to the beats (m:ss); speed = window length / its time on screen, rounded to a clean number. Both
panels play the same window, so they stay in step. The two cuts share sources, offsets and crops, and differ only in
these lists.

**Talk, 90 s**

| # | Window | Speed | On screen | Layout | Shows |
|---|---|---|---|---|---|
| 1 | R − 0:04 → R + 0:20 | ×3 | 8 s | screen (chat or prompt), whole-furnace inset | The request arrives |
| 2 | R + 0:20 → S − 0:12 | window / 10 s (×30 for 5 min) | 10 s | side (UI) | The agent reads the UI and sets the program |
| 3 | S − 0:12 → S + 0:12 | ×3 | 8 s | side (UI, controller close-up) | The click and the panel responding: the sync the audience can see |
| 4 | S + 0:12 → H − 1:00 | ×400 | 13 s | side | The ramp: readings climb on both sides |
| 5 | H − 1:00 → H + 0:20 | ×10 | 8 s | screen (chat) | 950 °C, and the agent says so |
| 6 | H + 0:20 → E − 1:00 | ×700 | 10 s | side | The hold (split it around C) |
| 7 | C − 0:10 → C + 0:50 | ×6 | 10 s | screen (chat) | A correction typed mid-run, if there was one |
| 8 | E − 1:00 → E + 0:20 | ×10 | 8 s | side | The hold ends, cooling starts |
| 9 | E + 0:20 → F − 0:10 | window / 3 s (×600 for 30 min) | 3 s | side | Cooling |
| 10 | F − 0:10 → F + 0:50 | ×5 | 12 s | screen (chat), fade out | The final report |

With no correction, give its 10 s to the ramp and the report.

**Group, 10 min**

| # | Window | Speed | On screen | Layout | Shows |
|---|---|---|---|---|---|
| 1 | loading → R − 0:05 | window / 25 s | 25 s | whole furnace | The sample loaded, the door shut (if that happens on the day) |
| 2 | R − 0:05 → R + 0:25 | 1× | 30 s | screen | The request, in real time |
| 3 | R + 0:25 → S − 0:20 | window / 50 s (×5 for 4 min) | 50 s | side (UI) | The agent reads the UI and sets the program |
| 4 | S − 0:20 → S + 0:20 | 1× | 40 s | side | The start, in real time |
| 5 | S + 0:20 → H − 2:00 | ×45; ×4 for 40 s around each status message | ~145 s | side; screen at the messages | The ramp |
| 6 | H − 2:00 → H + 1:00 | ×4 | 45 s | screen (chat) | 950 °C |
| 7 | H + 1:00 → E − 2:00 | ×75; ×4 around each message | ~110 s | side; screen at the messages | The hold |
| 8 | C − 0:20 → C + 1:00 | ×2 | 40 s | screen | A correction, if any |
| 9 | E − 2:00 → E + 1:00 | ×4 | 45 s | side | The hold ends |
| 10 | E + 1:00 → F − 0:30 | window / 20 s (×90 for 30 min) | 20 s | side | Cooling |
| 11 | F − 0:30 → F + 1:30 | ×2 | 60 s | screen, fade out | The final report |

Keep each list as data at the top of one script (ffmpeg plus Python): per entry, the reference-clock start and end,
speed, layout, crops, inset and fades. Each panel reads its window from its file starting at (start − t0)/k, resampled
to 30 fps, and the script composes the frames and draws the speed label. A re-cut is then a one-line change that reads
as a diff, and both cuts rebuild from the same offsets.

### 4.5 Privacy
Cut or blur: sign-in pages; e-mail addresses and account names (Chrome's profile button, tab titles, the chat);
notifications; the taskbar; the controller's serial number or network address if a page shows them; anything about the
sample that shouldn't be public; people who didn't agree to be filmed. Scrub every source window the edit uses, not
just the render: at ×400 a 5 s pop-up lands on one frame or none, easy to miss on a contact sheet.

### 4.6 Check, then render
- A storyboard first: one frame per list entry, labeled with its output time, window and speed. Then frames at sync 1,
  the run start and sync 2 with both panels: the panel must respond when the agent clicks.
- Render at 1920x1080, 30 fps, H.264 (CRF 20), silent unless you decided otherwise.
- A contact sheet of the render (a frame every 2 s) before sharing:
  `ffmpeg -i talk_90s.mp4 -vf "fps=1/2,scale=480:-1,tile=6x8" contact_%02d.jpg`
- Before publishing: recheck crops picked on rehearsal frames against Thursday's footage (windows move, tripods get
  bumped); check that the last entry reaches the end state, with the whole report visible; make any title or narration
  ("4 h in 90 s") match the list.

## Appendix: clock.html, the OBS clock overlay
Save this as `clock.html` and point the Browser source at it (Local file, 800 x 64). It shows the laptop's clock with
tenths, the date and the UTC offset, for example `2027-01-07 09:45:20.3 UTC-07:00`.

```html
<!doctype html>
<meta charset="utf-8">
<title>clock</title>
<body style="margin:0; background:#000">
<div id="c" style="font: bold 40px/64px Consolas, monospace; color:#fff; padding:0 12px; white-space:nowrap"></div>
<script>
// Laptop clock with tenths, date and UTC offset, e.g. "2027-01-07 09:45:20.3 UTC-07:00"
const p = (n) => String(n).padStart(2, "0");
setInterval(() => {
  const d = new Date(), o = -d.getTimezoneOffset();
  document.getElementById("c").textContent =
    `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ` +
    `${p(d.getHours())}:${p(d.getMinutes())}:${p(d.getSeconds())}.${Math.floor(d.getMilliseconds() / 100)} ` +
    `UTC${o < 0 ? "-" : "+"}${p(Math.floor(Math.abs(o) / 60))}:${p(Math.abs(o) % 60)}`;
}, 20);
</script>
```
