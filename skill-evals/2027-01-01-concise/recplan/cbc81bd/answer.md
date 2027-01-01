# Recording plan: Thursday's furnace run, with the agent's screen beside the furnace

This plan is for Thursday's heat treatment: ramp to 950 °C over 90 min, hold 2 h, furnace-cool. An AI agent
supervises it through the controller's web page, and the run is filmed so it can be cut into a 90 s talk clip
and a 10 min group version. Part 1 covers what to change and rehearse beforehand, Part 2 is the checklist for
the day, and Part 3 is the plan for the edit.

## The short version

1. **Put a clock in every picture.** OBS burns a clock with seconds into the screen recording (the laptop's
   clock, synced to internet time). A spare phone or tablet showing internet time with seconds stays at the edge
   of the GoPro's frame for the whole run. Clap in front of the GoPro at the start and at the end. Any moment in
   either recording can then be timed from the frame itself, and the start and end readings show drift.
2. **Give the GoPro power and storage.** One battery and 64 GB won't last 4 h of video. Run it from a USB wall
   charger and use a 256 GB card, or keep the 64 GB card and shoot TimeLapse Video at 0.5 s.
3. **Set OBS up for a long take.** Record to MKV, not MP4. Set the laptop never to sleep, pause Windows Update
   and turn notifications off. Record the whole 2560×1440 screen at 30 fps.
4. **Measure the lab PC's clock, and don't trust it or change it on the day.** Film it beside an internet-time
   clock at the start and at the end.
5. **Clean the screen.** Quit Teams and Outlook, sign in before recording starts and close other tabs. The edit
   crops to the page content anyway.
6. **Make the text big at the source.** The whole 1440p screen in half of a 1080p slide puts body text at about
   10 px or less. Settle Chrome's zoom in the rehearsal.
7. **Rehearse the day before**, for at least an hour, and check that the two recordings line up. **Copy
   everything with checksums the same day.**
8. **Edit from a list of clock-time windows and speeds.** Use one set of offsets and two edit lists.

---

## Part 1. Before Thursday

### What in setup.md needs changing

| In setup.md | What would go wrong | Change |
|---|---|---|
| "About 4 h", ending in a furnace-cool | A closed furnace takes hours to cool from 950 °C. If the agent watches the cool-down, the session runs well past 4 h | Record until the agent's last message. Plan power and storage for about 8 h |
| GoPro: one battery | One battery records well under 4 h | Run it from a USB wall charger the whole time, with the battery left in as a buffer |
| One 64 GB card | Real-time 1080p fills 64 GB in roughly 1.5 to 4 h, depending on codec and bit rate. That isn't 4 h with a margin, let alone 8 h | A 256 GB V30 card at the Standard bit rate. Or TimeLapse Video at 0.5 s, which fits easily |
| GoPro date and time never set; no clock in its picture | Nothing to time its frames by | Keep an internet-time clock in its frame for the whole run, and clap at the start and end. Set its date and time anyway so the files sort, but don't sync by them |
| GoPro beside a hot furnace for hours | It shuts down when it overheats | Record 1080p30 with wireless off and screens off. Put it 1.5 to 2 m away, not above the furnace or in its exhaust, and check it hourly |
| Lab PC clock set by hand last spring | CSV times can be minutes off, or an hour off if it never left daylight saving time | Measure its offset at the start and the end. Change nothing on it during the run |
| OBS never used for a long take | A plain MP4 is unreadable if OBS or Windows stops before the file is finished. Sleep, an update restart or a full disk ends the take | Record to MKV, set sleep to Never, pause updates, check free space and rehearse for a long stretch |
| Teams and Outlook run; the agent's profile is signed in to lab accounts | Notifications with names and message previews, sign-in pages, and account names and the controller's internal address on screen | Quit Teams and Outlook, turn on Do not disturb and sign in before recording. In the edit, crop to the page content and blur what remains |
| 2560×1440 display | Too small to read on a slide | Set Chrome's zoom in the rehearsal. The edit zooms into the part that matters |
| Chat messages carry server timestamps | Nothing; this is the best clock available | Use them as the reference clock. Afterward, export the channel with full timestamps |

### Decide

- [ ] **The GoPro mode.** I recommend real-time 1080p30 on a 256 GB card: file time is real time, which keeps
      the edit simple, and slow beats play smoothly. The fallback is TimeLapse Video at 0.5 s on the 64 GB card.
      That runs at 15× real time with no sound and shows two frames a second when played at 1×, and its speed
      factor has to be measured (Part 3). Either way the camera needs wall power.
- [ ] **Where the chat shows.** The request and the agent's messages are half the story, so they must be in a
      recording. The simplest way is a chat window next to the controller page on the laptop's screen, in the
      same recording, as long as the rehearsal shows it doesn't disturb the agent. Otherwise, show the channel
      on a second computer and record it with OBS the same way (clock overlay, internet time). If the request is
      typed in a terminal on the laptop instead, that window has to be on screen.
- [ ] **Sound.** A furnace has little to hear, and a talk clip is usually silent, but decide now rather than
      dropping sound by default. Keep the laptop's microphone off either way. The GoPro records sound in video
      mode, and the edit can mute it.
- [ ] **What counts as the end.** Will the agent watch the whole cool-down? If so, expect 8 h or more.
- [ ] **Who may appear.** Ask the person sending the request (their name shows in the chat) and anyone who may
      walk through the GoPro's frame.
- [ ] **How the agent uses Chrome.** Chrome has to be a visible (headed) window on the laptop's screen, because
      OBS can't record a headless browser. If the agent clicks through DevTools or Playwright, the mouse pointer
      never moves and its clicks won't show. If you want them to show, have its harness draw a pointer and click
      markers in the page, and check that they survive a page reload. Also find out whether the controller page
      signs users out after a while, which would put a sign-in page on screen mid-run.
- [ ] Optional: ask the agent to start each status message with a one-line headline, such as "Hold started:
      950 °C, ends 13:05". One line is what a talk audience can read.

### Get

- [ ] A 256 GB V30 (U3) microSD card. Keep the 64 GB card as a spare.
- [ ] A USB wall charger rated 2 A or more (not a power bank) and a 2 to 3 m USB-C cable. The GoPro's side door
      comes off for the cable; a pass-through door is better if you have one.
- [ ] A spare phone or tablet, a stand and a charger, for the clock in the GoPro's frame.
- [ ] Tape for the tripod's feet, and a "camera recording" sign for the door.

### Set up once

**GoPro HERO11**
- [ ] Pair it once with GoPro Quik so it takes the phone's date and time. Then turn wireless connections off and
      voice control off.
- [ ] Video settings: 1080p, 30 fps, Linear lens, HyperSmooth off, Standard bit rate, anti-flicker at your mains
      frequency (60 Hz in North America), and no timed stop. Front screen off; rear screen sleeps after 1 min.
- [ ] If the controller's digits look broken or the exposure pumps in the rehearsal, set a fixed white balance
      and a 1/60 s shutter (1/30 s if dim) under Protune.

**The clock for the GoPro's frame** (spare phone or tablet)
- [ ] Automatic date and time on.
- [ ] Show time.is in the browser (it shows seconds and reports the device's own error) or the clock page in
      Appendix A.
- [ ] Screen never sleeps, Do not disturb on, brightness low enough that the digits don't bloom on camera.

**Laptop (Windows 11)**
- [ ] Settings > Windows Update > Pause updates (1 week).
- [ ] Settings > System > Power & battery: when plugged in, screen and sleep Never.
- [ ] Settings > System > Notifications: Do not disturb on.
- [ ] Settings > Time & language > Date & time: Set time automatically on, and check the time zone.
- [ ] Settings > Personalization > Taskbar > Taskbar behaviors: Show seconds in system tray clock. You need this
      for the clock-pair film.
- [ ] OBS, Settings > Output (Simple):
  - Recording Path: a local folder outside OneDrive, such as `C:\rec`.
  - Recording Quality: "High Quality, Medium File Size".
  - Recording Format: **MKV**. Hybrid MP4 is also fine if your OBS offers it; never plain MP4.
  - Encoder: a hardware encoder (NVENC, QuickSync or AMD) if one is listed.
- [ ] OBS, Settings > Video: Base and Output resolution both 2560×1440, 30 fps.
- [ ] OBS, Settings > Audio: Desktop Audio and Mic/Auxiliary Audio Disabled, unless you decided on sound.
- [ ] OBS sources:
  - Display Capture of the laptop's screen. If the preview is black, set its capture method to "Windows 10
    (1903 and up)".
  - A Browser source with the clock page from Appendix A, placed over the taskbar, where the edit won't need
    the picture.
  - Open the Stats dock.
- [ ] Chrome, in the agent's profile:
  - Hide the bookmarks bar (Ctrl+Shift+B), and turn off site notifications and the offer to save passwords.
  - Zoom the controller page and the chat as decided in the rehearsal.
  - Place the windows where they will stay.

### Rehearsal (Wednesday: at least an hour, the full length if you can)

Go through the day's checklist with the agent doing something harmless, such as reading the controller page
and posting a test message. Then copy the files off and check:
- [ ] Both files play to the end, and the GoPro ran on wall power without a temperature warning.
- [ ] OBS shows no skipped or missed frames, and the laptop still had CPU and memory to spare for the agent.
- [ ] Work out GB per hour for each file (size ÷ duration). Eight hours' worth plus 20% must fit on the card and
      on the laptop's disk.
- [ ] In a GoPro still, the clock's seconds and the controller's digits are readable.
- [ ] Measure the height in pixels of a line of chat text and of the controller page's status text in an OBS
      frame. Part 3, section 6 says what size you need. If it's too small, raise Chrome's zoom, then check that
      the agent still works at the new zoom.
- [ ] Check which clock stamps the CSV rows, the PC's or the controller's own. Compare the newest row with the
      PC's clock as it is written.
- [ ] **Run the sync test.** Read both recordings' clocks at one shared moment, such as the test message
      appearing, or a change that shows both on the front panel and on the web page. They should agree within
      about a second.
- [ ] Scrub the screen recording for pop-ups, names, addresses and sign-in pages.
- [ ] Copy the rehearsal files off, then format the card in the camera for Thursday.

---

## Part 2. On the day

T is when the request is sent to the agent. One operator keeps the run log (Appendix B), with times read off
the clock device.

**Set up (from T − 60 min)**

GoPro and clock
- [ ] Empty card, formatted in the camera. The camera is on wall power with the battery in, and its settings
      match the rehearsal.
- [ ] Framing:
  - The furnace door and the controller's display sit close together near the center, with the display seen
    straight on and free of glare.
  - The clock device sits at one edge, away from them, so the edit can crop it off.
  - No walkway, whiteboard, nameplate or serial label in view.
  - Tape the tripod down, out of the way of anyone working at the furnace.
- [ ] Clock device on and showing seconds, plugged in, with Do not disturb on.
- [ ] Room lights on and not on an occupancy timer. If they are, leave a lamp on.

Laptop
- [ ] Plugged in with the lid open, updates paused and Do not disturb on. Quit Teams, Outlook and OneDrive from
      the system tray.
- [ ] Settings > Time & language > Date & time > **Sync now**. Do this before OBS starts.
- [ ] Chrome: the agent's profile is already signed in to the controller page (and the chat), with only the tabs
      it needs open. Zoom and window positions match the rehearsal.
- [ ] OBS: the rehearsal settings, with the clock overlay ticking in the preview. Free disk space is at least
      8 h × GB per hour, with room to spare.

Lab PC and people
- [ ] The CSV is being written (the newest row is seconds old). Note where it is. Leave the PC's clock alone.
- [ ] The sign is on the door and the people in the lab know about the camera.

**Start recording and sync (T − 15 min)**
- [ ] Start the OBS recording, then the GoPro. Check that both timers are running.
- [ ] **Start clap:** in the GoPro's view, hold up a phone showing internet time next to the clock device and clap
      once. Log it.
- [ ] **Clock pairs:** with a phone, film two 10 s clips: the laptop's taskbar clock beside a phone showing
      internet time, and the lab PC's clock beside the same phone. Appendix A has a seconds display for a PC. Log
      the readings.
- [ ] Check the OBS Stats dock for skipped or missed frames, then minimize OBS.
- [ ] **Only now send the request**, and log the time. (An earlier lab video has no footage of its request:
      its camera stopped early and its screen recording started late.)

**During the run (about once an hour)**
- [ ] The OBS timer is advancing, with no skipped or missed frames and enough disk space.
- [ ] The GoPro timer is advancing, with no temperature warning. Otherwise don't touch the camera.
- [ ] The clock device is on and readable.
- [ ] Log every message a person sends the agent, anyone who enters the frame and anything odd.
- [ ] Nobody moves the windows, the camera or the clock device, and nobody changes the zoom. Never pause OBS.
- If something stops, start it again at once and log the time. A new file is fine: the clock in the picture
  times it. If the GoPro overheated, move it farther from the furnace before restarting it.

**End (after the agent's last message)**
- [ ] Do the **end clap** and film both **clock pairs** again. Log them.
- [ ] Stop OBS and wait until it has finished writing. Stop the GoPro and wait until its light stops.

**The same day**
- [ ] Copy all of the following to lab storage and to a second place, leaving the originals untouched:
  - everything on the GoPro card (`GX*.MP4`, `.LRV`, `.THM`);
  - the OBS file and the clock-pair videos;
  - the CSV;
  - a chat export with server timestamps to the second;
  - the agent's own transcript or log (note which clock stamps it);
  - the run log.
- [ ] Save a SHA-256 list with the files and check the copies against it (Appendix A).
- [ ] Quick check: each file plays to its end and no GoPro chapter is missing. Read the clock at the start and end
      claps and write the readings in the log.

---

## Part 3. The edit plan

### 1. Working copies and inventory

- Remux the OBS file to MP4: `ffmpeg -i obs.mkv -c copy screen.mp4`.
- Join the GoPro's chapters into one working file: `ffmpeg -f concat -safe 0 -i chapters.txt -c copy
  furnace.mp4`.
  - List the chapters in `chapters.txt` in chapter order: `GX01nnnn`, `GX02nnnn` and so on share one
    recording number `nnnn`, and alphabetical order mixes recordings.
  - Check the joined duration against the chapters, and check that the clock runs on across a chapter boundary.
- The GoPro's `.LRV` files are low-resolution copies, useful for finding beats quickly.
- Run `ffprobe` on each working file for its resolution, frame rate and duration. An `r_frame_rate` equal to its
  `avg_frame_rate` suggests a constant rate.
- Don't trust `creation_time`. It can be local time labeled UTC, or the end of the recording rather than the
  start.
- For each source, note what it shows, its clock, whether that clock is synced, its frame rate and duration, and
  where anything private appears.

### 2. One reference clock, two anchors per source

The reference is internet time as the chat server stamps it. Write the edit windows in local time, with the UTC
offset at the top of the script. The chat export is usually UTC, so convert it explicitly. January has no
daylight saving change; if anything runs past midnight, put dates in the windows too.

For each recording, reference time = t0 + k·t, where t is seconds into the file.

| Source | Clock in the picture | t0 and k from | Independent check | Expect |
|---|---|---|---|---|
| OBS recording, 2560×1440, 30 fps | OBS overlay (the laptop's clock) | The frame where the overlay's seconds change, near the start and near the end | The laptop clock's error, from the clock-pair films. The agent's messages appearing against their server times: they appear after, never before, so each gives an early t0, and the latest one wins | One frame, plus the laptop's measured error |
| GoPro, 1080p at 29.97 fps | The clock device | The frame where its seconds change at the start clap and at the end clap | The program start: the front panel should change when the web page does in the OBS recording | One frame, plus the clock device's error |
| Controller CSV, a row every 10 s | The lab PC's clock (or the controller's, per the rehearsal) | Its offset in the clock-pair films at the start and end, with linear drift in between | The first row after the program starts against the agent's click in the OBS recording (to within 10 s). The front panel's temperature against the CSV along the ramp | About 1 s. The data itself is 10 s apart |
| Chat export | Server time: the reference | n/a | n/a | n/a |

- **Drift:** from the start and end readings, k = (ref_end − ref_start) / (t_end − t_start) and
  t0 = ref_start − k·t_start. A window [a, b] is then (a − t0)/k to (b − t0)/k in the file.
  - In real time, k should be within a hair of 1.
  - In TimeLapse at 0.5 s, k is near 15: 0.5 s × the file's frame rate, so 14.985 at 29.97 fps. Measure it
    rather than assuming it.
- **Acceptance:** accept an offset only when its two anchors agree, within about half a second for the GoPro
  and a second for the screen. If they don't, find out why before cutting.
- **Web page lag:** the web page may show a change a second or two after the front panel does, because it
  refreshes on an interval. That lag is real; don't shift an offset to hide it.
- Because both recordings have a clock in every frame, any beat can be checked directly.
- Keep each offset in the script next to its method and its uncertainty:

```python
# Reference: internet time (chat server stamps), written as local time, UTC-hh:mm, Thursday.
# reference = t0 + k * t   (t = seconds into the file)
SOURCES = {
    "screen": dict(file="screen.mp4", t0=clock("HH:MM:SS.ss"), k=1.0,
                   # how: OBS overlay turns hh:mm:00 at t = ... s (start) and at t = ... s (end)
                   # check: laptop minus internet time in the clock pairs: ... s (start), ... s (end);
                   #        latest agent message appears ... s after its server time
                   # uncertainty: ... s
                   ),
    "furnace": dict(file="furnace.mp4", t0=clock("HH:MM:SS.ss"), k=...,
                    # how: clock device at the start clap (t = ... s) and the end clap (t = ... s)
                    # check: front panel changes at ..., web page at ... (page refresh about ... s)
                    # uncertainty: ... s
                    ),
}
CSV_OFFSET = ...  # seconds to add to the CSV's times: ... at the start, ... at the end
```

### 3. Beats

Use the run log, the chat export and the CSV (shifted by its offset) to find these times:
- R, the request sent;
- P, the program started;
- M1, the agent's first status message;
- H, 950 °C reached;
- C, the hold over and cooling started;
- E, the agent's last message.

Also find the time of every status message and of every message a person sent the agent mid-run (Q). Keep the
Q messages: they show the human in the loop. If the part comes out of the furnace while the cameras are still
running (and whoever takes it out agrees), that makes a strong last shot.

Windows always move forward in time and never overlap. A gap between two windows is a jump forward, so it gets a
dissolve.

### 4. The 90 s talk clip

Every panel plays the same window at the same speed. The speeds below are starting points: set each one so its
window fits, and so any text the audience must read stays up for at least 3 to 5 s.

| # | Out (s) | Window (reference clock) | Speed | Layout | What the audience sees |
|---|---|---|---|---|---|
| 1 | 0–3 | R − 26 s to R − 2 s | ×8 | Furnace, full frame | The furnace and its controller, idle |
| 2 | 3–9 | R − 2 s to R + 10 s | ×2 | Split: chat, furnace | The request as it was sent |
| 3a | 9–17 | R + 10 s to P − 8 s (about 4 min) | ×30 | Split: the whole screen for 1.5 s, then the controller page; furnace | The agent reads the controller and enters the program |
| 3b | 17–21 | P − 8 s to P | ×2 | Split: controller page, furnace | The program on screen, Start, and the front panel switching to run |
| 4 | 21–26 | M1 − 4 s to M1 + 16 s | ×4 | Split: chat, furnace | "Ramp started ..." |
| 5 | 26–36 | M1 + 16 s to H − 10 s (about 90 min) | ×540 | Split: temperature on the controller page, furnace | The temperature climbs toward 950 °C on both |
| 6 | 36–42 | H − 10 s to H + 50 s | ×10 | Split: chat, furnace | The agent reports the hold |
| 7 | 42–50 | H + 50 s to C − 10 s (2 h), minus beat 8 | ×900 | Split: controller page, furnace | Holding at 950 °C |
| 8 | 50–60 | Q − 5 s to the agent's reply + 15 s (about 100 s) | ×10 | Split: chat, furnace | A person asks, the agent answers |
| 9 | 60–68 | C − 10 s to C + 70 s | ×10 | Split: chat or page, furnace | Cooling starts |
| 10 | 68–74 | C + 70 s to E − 40 s (cooling) | about ×300 | Split: controller page, furnace | The temperature falls |
| 11 | 74–90 | E − 40 s to E + 24 s | ×4 | Screen with a furnace inset, panning down the report | The agent's final report, then fade out |

- Beat 3b is where a sync error shows most: at ×2, a 1 s error is half a second on screen. Check it frame by
  frame.
- Beat 8 falls inside the hold, so split beat 7 around it. If nobody wrote to the agent, give beat 8's time to
  beats 3b, 6 and 11.

### 5. The 10 min group version

This version uses the same offsets and beats, but plays slower and keeps every status message readable.

| # | Out (about) | Window | Speed | Layout |
|---|---|---|---|---|
| 1 | 0:00–0:15 | R − 60 s to R | ×4 | Furnace full frame, then split |
| 2 | 0:15–1:15 | R to R + 2 min: the request and the first reply | ×2 | Split: chat, furnace |
| 3 | 1:15–2:50 | R + 2 min to P + 30 s: setup and start, with P − 5 s to P + 5 s at ×1 | ×4 | Screen with a furnace inset |
| 4 | 2:50–4:50 | P + 30 s to H − 30 s: the ramp, with each status message slowed to ×2 as its own entry | ×60 | Split: page, furnace |
| 5 | 4:50–5:20 | H − 30 s to H + 30 s | ×2 | Split |
| 6 | 5:20–7:20 | H + 30 s to C − 30 s: the hold, with messages and questions at ×1 to ×4 | ×120 | Split |
| 7 | 7:20–7:50 | C − 30 s to C + 30 s | ×2 | Split |
| 8 | 7:50–8:35 | C + 30 s to E − 80 s: cooling, sped up to fit about 45 s | ×40 to ×60 | Split |
| 9 | 8:35–10:05 | E − 80 s to E + 10 s: the final report, then fade out | ×1 | Screen with a furnace inset |

If the agent watches a long cool-down, raise beat 8's speed rather than cutting time unmarked.

### 6. Layout and readable text

- **Output:** 1920×1080 at 30 fps, H.264 (CRF about 20), the same for both versions.
- **Layouts:**
  - *Furnace, full frame:* the GoPro picture with the clock device cropped off.
  - *Split:* a crop of the screen recording on the left (about 1200×1080) and a crop of the GoPro on the right
    (about 700×1080), 6 px apart. The furnace panel is taller than it is wide, which is why the door and the
    display should sit close together in the frame.
  - *Screen with inset:* a 16:9 crop of the screen fills the frame, with the GoPro in a corner about 300 px tall.
    Move or drop the inset wherever it covers the ends of lines.
- **Text size:** on a full-screen 1080p slide, text the audience must read needs to be at least about 48 px tall.
  - A crop h px tall that is shown 1080 px tall is scaled by 1080/h. A line L px tall in the recording therefore
    needs h ≤ 1080 × L / 48. With 24 px lines, that is a crop no taller than 540 px (2×).
  - So the talk shows a few lines of chat or the controller's status box, not the whole page. Your rehearsal
    measurement of L tells you which.
  - The first time a beat zooms in, show the whole screen for about 1.5 s first, so the audience sees where the
    crop comes from.
- **Numbers:** the furnace panel shows that the machine is real. Numbers the audience must read come from the
  controller page, or from a tight crop of the front panel if its digits are big enough.
- **Speed and jumps:** show `×N` in a bottom corner whenever the speed isn't 1×, and use a short dissolve at each
  cut forward in time, so no compression goes unstated.
- **Optional:** a small temperature trace from the CSV (shifted by its offset), with a cursor at the current
  time.
- **Group version:** if people will watch it on their own screens, the whole page at 0.75× may be readable. If it
  will be projected, use the talk's crops.

### 7. Privacy

- Crop the screen to the page content. That removes the tabs, the address bar (which shows the controller's
  internal address), the profile icon, the taskbar and any notification pop-ups.
- Blur these unless the people involved agreed to be shown:
  - colleagues' names and avatars in the chat;
  - people in the GoPro's view.

  Blur these in every case:
  - any sign-in page;
  - serial numbers and nameplates.
- Scrub the whole source window of every entry, not just the contact sheet. At ×540, a 5 s pop-up may land on
  one output frame or on none.
- Keep the raw recordings and the chat export in lab storage, not in a public repository.

### 8. Check, then render

- **Tool:** adapt the lab's earlier video script,
  [`make_slide_video.py`](https://github.com/vertical-cloud-lab/powder-doser/blob/ed26df4/docs/videos/2026-09-30-al4047-claude-dose/make_slide_video.py).
  Replace its `SOURCES` (adding `k`), its crops and its edit list, and keep its `render`, `storyboard` and
  `contact` commands. The two versions share one `SOURCES` and have an edit list each.
- **Storyboard first:** render one frame per entry, plus frames at each anchor, and check:
  - At P, do the web page and the front panel change together?
  - Does each chat message appear in the screen recording at its server time?
  - Does each sped-up entry reach its end state (the ramp ends at 950 °C)?
- **Then the full render,** and a contact sheet of it (a frame every 2 s) to check sync and privacy.
- **Hand over:**
  - the two videos;
  - the edit list as rendered (`edl.json`) and the storyboard for each version;
  - a beat table: output time, reference time, speed, and what each panel shows;
  - a sync table: each source's t0 and k, both anchors and the uncertainty.
- Watch the finished video before uploading it anywhere. Reread the talk's brief (length, sound, labels) before
  calling it done.

---

## Appendix A. Clock page, seconds display for a PC, checksums

**Clock page for OBS.** Save this as `clock.html`. In OBS, add a Browser source, tick Local file, choose the
file, and set width 400 and height 80. The page shows the computer's own clock. I haven't been able to test it
in OBS, so check it in the rehearsal. On a tablet, change `56px` to `16vw`.

```html
<!doctype html>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width">
<title>clock</title>
<body style="margin:0; background:#000">
<div id="t" style="font: bold 56px monospace; color:#fff; padding:6px 14px"></div>
<script>
  const el = document.getElementById("t");
  const p = n => String(n).padStart(2, "0");
  setInterval(() => {
    const d = new Date();
    el.textContent = `${p(d.getHours())}:${p(d.getMinutes())}:${p(d.getSeconds())}.${Math.floor(d.getMilliseconds() / 100)}`;
  }, 20);
</script>
```

**Seconds display for a Windows PC whose clock shows only minutes**, for the clock-pair film. Run it in
PowerShell and press Ctrl and scroll to enlarge it. On another system, use any display of the system clock with
seconds. Don't use time.is on the PC: it shows internet time, not the PC's clock, so it can't measure the PC.

```powershell
while ($true) { Write-Host -NoNewline ("`r" + (Get-Date -Format "HH:mm:ss.f")); Start-Sleep -Milliseconds 50 }
```

**Checksums.** Run this in PowerShell in the folder of copied files, then run it again on the second copy and
compare:

```powershell
Get-ChildItem -Recurse -File | Get-FileHash -Algorithm SHA256 | Select-Object Hash, Path | Export-Csv SHA256SUMS.csv -NoTypeInformation
```

## Appendix B. Run log

| Time (clock device) | Event | Notes |
|---|---|---|
| | OBS started; GoPro started | File names |
| | Start clap | |
| | Clock pairs: laptop reads ..., lab PC reads ..., internet time ... | |
| | Request sent (R) | Who sent it, from where |
| | Program started (P) | |
| | Each status message | |
| | Each message a person sends the agent (Q) | |
| | 950 °C reached (H); cooling started (C) | |
| | Anything odd: someone in frame, a restart, a warning | |
| | Agent's last message (E) | |
| | End clap; clock pairs | |
| | OBS stopped; GoPro stopped | |
