# Recording the furnace run: day-of checklist and edit plan

## How to get sources that line up

- **Use two recorders that run independently.** OBS records the laptop's whole screen, and the GoPro records the furnace door and the controller's front panel to its own card. If one fails, the other keeps going, and recording never needs a window on top of the agent's browser. (You could plug the GoPro into OBS as a webcam so everything lands in one file that lines up by itself. But that puts extra load on the agent's laptop, one crash would lose both views, and the GoPro doesn't record to its card in webcam mode.)
- **Use one reference clock:** internet time on a phone. Open time.is in the phone's browser: it shows seconds and corrects for the phone's own clock error. Don't trust any other clock. Measure each one against the phone.
- **Film that clock at the start and at the end of each recording, and again after any restart.** Two marks per recording give you its start time and how far it drifted. You can't film the lab PC's clock, so photograph it next to the phone, also at the start and the end.
- **Keep a clock in the frame wherever that's easy.** Set the Windows taskbar clock to show seconds; it then appears in every frame of the screen recording. If you have a spare phone, it can stand in the GoPro's view showing a large clock.
- **Keep a paper log** of events, with times read from the phone.
- **In the edit,** first convert every source to seconds since one chosen start time, and check the result at a few points. Then build one real-time side-by-side of the whole run and cut both videos from it, so nothing can slip out of sync while you edit.

How precise this gets: the two videos within a frame or two of each other, and the CSV and chat within a second. That's finer than the CSV's 10 s logging interval.

## What in setup.md needs changing

| In setup.md | The problem | What to do |
|---|---|---|
| "About 4 h", ending with a furnace cool | The ramp and hold alone take 3.5 h. A closed furnace usually takes several hours to cool from 950 °C to near room temperature. | Decide now when recording stops, for example at the agent's final post or when the controller reads below a set temperature. Plan power and storage for at least 6 h including setup, and longer if you want the whole cool. |
| GoPro: one battery | At video settings it runs out well before the end. | Run the GoPro from a USB-C wall charger with the battery still in, and tape the cable down. |
| GoPro: one 64 GB card | At GoPro's usual bit rates that's roughly 1 h of 4K or 3 h of 1080p. | Buy a 256 GB V30 card, then confirm it's big enough with the rehearsal measurement below. |
| GoPro: date and time never set | File dates and the GoPro's timecode mean nothing. | Set them (pairing the camera with the GoPro Quik app does this), but sync from the clock you film, not from file metadata. |
| OBS: never used for hours | A plain MP4 can't be opened after a crash or power cut. Windows may sleep, lock or restart for updates. OBS saves to the Videos folder, which OneDrive may be uploading. | Record MKV with automatic remux, change the Windows settings below, record to a local folder, and do a long test run. |
| Teams, Outlook and a signed-in browser profile | Message previews, Outlook reminders, Teams calls, profile names, tab titles and the controller's address all end up in the recording. Windows can let calls and reminders through Do Not Disturb. | Quit Outlook, and quit Teams unless the agent posts through it. Turn on Do Not Disturb, tidy the Chrome window, and do a privacy pass in the edit. |
| Lab PC clock set by hand last spring | The CSV times could be off by minutes, or by an hour if a daylight-saving change was missed. | Don't change the clock on the day: a jump would break the CSV mid-run. Photograph it next to the phone clock at the start and the end. |
| Chat timestamps | The chat window only shows minutes. | After the run, export the messages with their full server timestamps. |
| 2560 × 1440 screen | Shrunk to half of a 1080p frame, the UI text can't be read. | Record at full resolution, then crop to the part of the UI that matters in the edit. |

## Before Thursday

**Decide**
- [ ] The stop rule. It sets how long you record: setup, plus 3.5 h, plus whatever part of the cool you want, plus 30 min of margin.
- [ ] Which part of the web UI you'll show, and where the agent's window sits on the screen. If the agent shows its actions or reasoning somewhere (a side panel or a console), put that on the same screen so it gets recorded. Settle this in the rehearsal and don't change it on the day.

**Get**
- [ ] A 256 GB V30 (or faster) microSD card.
- [ ] A USB-C wall charger, and a cable long enough to reach the tripod without pulling on it. A power bank only works if it doesn't switch itself off.
- [ ] Optional: a spare phone or tablet to stand in the GoPro's view as a clock, plus its charger.

**GoPro HERO11**
- [ ] Update the firmware and pair the camera with the Quik app, which sets the date and time.
- [ ] Video settings: 1080p, 30 fps (25 fps where the mains is 50 Hz), Lens Linear, HyperSmooth off, bit rate Standard. Only use 2.7K if the display digits are too small in a test frame and the rehearsal shows 2.7K fits on the card.
- [ ] Preferences:
  - voice control off, so nobody stops the recording by saying "GoPro, stop recording";
  - anti-flicker set to your mains frequency;
  - beeps on;
  - screens off after 1 min ("status only" is fine for the front screen);
  - GPS off;
  - no duration limit on video;
  - video compression "H.264 + HEVC", so 1080p is recorded as H.264, which is easier to edit.
- [ ] Framing: fit the furnace door and the front-panel display inside the middle half of the frame's width, because the edit crops the sides. Keep room windows out of the view, since changing daylight shifts the exposure. Put the camera at least a meter from the furnace and out of the hot air rising from it.
- [ ] Watch a test clip at full size and make sure the display digits are readable. LED displays are scanned, so if digits look partly missing or flicker, set the Protune shutter to 1/60 (1/50 at 25 fps). If the digits blur into glowing blobs, lower the EV compensation.

**Laptop (Windows 11)**
- [ ] Power & battery: while plugged in, the screen never turns off and the laptop never sleeps. Closing the lid does nothing.
- [ ] Windows Update: pause updates for a week that includes Thursday.
- [ ] Remove anything that locks the screen: no screen saver, Dynamic lock off, and presence sensing ("lock when I walk away") off if the laptop has it.
- [ ] Taskbar: not hidden automatically, and "Show seconds in system tray clock" turned on (Personalization > Taskbar > Taskbar behaviors).
- [ ] Date & time: "Set time automatically" on.
- [ ] A local recording folder that OneDrive doesn't back up, for example `C:\Recordings`.

**OBS** (update it this week, not on the day)
- [ ] Output, Simple mode:
  - Recording Path: the local folder above;
  - Recording Quality: "High Quality, Medium File Size";
  - Recording Format: "Matroska Video (.mkv)", which survives a crash (a plain MP4 doesn't);
  - Video Encoder: a hardware option (NVENC, QuickSync or AMD) if one is listed.
- [ ] Advanced > Recording: tick "Automatically remux to mp4". Keep the default file name, which starts with the date and time the recording began.
- [ ] Video: canvas and output both 2560 × 1440, and 30 fps (25 fps where the mains is 50 Hz).
- [ ] Audio: turn off Desktop Audio and Mic/Aux, so the recording picks up no chat pings and no lab conversations.
- [ ] Create one scene with a single Display Capture of the laptop screen, fitted to the canvas, with the cursor shown. If the preview is black (common on laptops with two graphics chips), switch the capture method in the source's properties.
- [ ] Show OBS's icon in the taskbar corner (Taskbar > Other system tray icons). You can then see that it's recording without opening OBS on top of the agent's window.

**Rehearsal** (at least 30 min, with the same placement and settings, and the agent working the web UI if that's safe without heating)
- [ ] Take the start and end clock shots exactly as you will on the day.
- [ ] OBS: the file was remuxed and plays, and the Stats dock showed about 0 % missed and skipped frames. Note the MB per minute.
- [ ] GoPro: still recording on USB power, and the battery level is holding. Note the MB per minute.
- [ ] For each recorder, multiply MB per minute by the planned minutes, plus 30 %. The GoPro total must fit on the card. The laptop needs twice the OBS total in free space, because the remux writes a second copy.
- [ ] Do steps 1 to 4 of the edit plan on the rehearsal files and make the check video. If the two views agree there, they will agree on the day.
- [ ] If you can, also leave both recorders running unattended for the full planned length a day or two before: an idle desktop and a cold furnace are enough. That's the only way to test power, heat, card space, sleep and updates over 6 h.

**Other clocks, logs and people**
- [ ] Find out which clock the CSV timestamps come from and what its columns are. Measure the lab PC's clock offset once now, so a large offset (say an hour) doesn't surprise you on the day.
- [ ] Post a test message and export it, to check that the chat export gives server timestamps to the second.
- [ ] If the agent's software can save its own log (steps, posts and timestamps), turn that on, and note which clock it uses.
- [ ] Tell the lab:
  - the camera records sound;
  - nobody should touch the camera, the tripod or the laptop;
  - the lights must stay on (look out for lights on occupancy timers, which switch off when nobody moves).
- [ ] Print the run log below.

## On the day

### About an hour before the start
- [ ] Plug the laptop into mains power. Quit Outlook, and Teams too unless the agent posts through it. Turn on Do Not Disturb.
- [ ] Under Date & time, click Sync now. Then open time.is in an InPrivate Edge window and write down how far off it says the laptop clock is. It should be under 0.5 s.
- [ ] The agent's Chrome window:
  - maximized, but not F11 full screen, which hides the taskbar clock;
  - only the tabs the agent needs;
  - bookmarks bar hidden;
  - already logged in to the controller UI.
- [ ] OBS: recording to the local folder, free space at least twice the expected size, and the Display Capture preview shows the screen.
- [ ] GoPro:
  - card formatted in the camera;
  - battery in, charger connected, cable taped;
  - tripod feet taped, with their outline marked so a bumped tripod can go back in place;
  - framing and settings as rehearsed.
- [ ] Optional clock phone in the GoPro's view: time.is full screen, plugged in, screen set never to sleep.
- [ ] Lights on, and a sign at the setup: "Recording in progress, please don't touch the camera or laptop."
- [ ] Measure the lab PC's clock offset.
  - Show the PC's time with seconds: on Windows, type `echo %time%` in Command Prompt; on Linux or Mac, type `date`. If the PC is online, time.is states the offset directly.
  - Photograph the PC's time and the phone clock together in one picture, using a second phone for the photo. Or read both times aloud to someone who writes them down.
  - Write both times in the log.
- [ ] At the top of the log, write the date, the UTC offset and the laptop clock's error.
- [ ] Film 15 to 20 s of the whole setup on a phone, for the intro: the laptop next to the furnace, with the screen not readable.

### About 15 minutes before the start
- [ ] Start the GoPro recording, and log the time.
- [ ] Start the OBS recording, then minimize OBS. Log the time.
- [ ] GoPro clock shot: hold the phone showing time.is about 40 cm from the lens for 10 s, and read the time aloud.
- [ ] Screen clock shot: show time.is full screen on the laptop, in the InPrivate window, for 10 s. Then close it and bring the agent's Chrome to the front.
- [ ] Start the agent. Start the furnace program, or let the agent start it, and log that moment exactly. This is T0, and you will see it on the front panel, in the web UI and in the CSV.

### Every 30 minutes (set a timer)
- [ ] GoPro: still recording (the red light blinks, or check the front status screen), charger connected, no temperature warning. Don't touch it.
- [ ] OBS: the tray icon still shows it recording. Don't open OBS on top of the agent's window.
- [ ] Lights on, and nothing and nobody between the camera and the furnace.
- [ ] Log anything worth showing, with the phone time: an agent post, an alarm, a question in the chat, someone at the furnace. These become the real-time moments in the videos.
- [ ] If a recorder stopped, restart it at once, log it, and repeat its clock shot. For the screen, only do that if the agent isn't working at that moment; otherwise the taskbar clock covers it.

### At the end (when the stop rule is met)
- [ ] GoPro clock shot again (10 s).
- [ ] Once the agent has stopped working, the screen clock shot again (10 s).
- [ ] Measure the lab PC's offset again, the same way as at the start.
- [ ] Stop OBS and wait for the remux to finish, then stop the GoPro. Log both times.

### Straight after
- [ ] Before formatting anything, copy all of the following to two places:
  - the GoPro's whole DCIM folder: all chapter files, plus the .LRV and .THM files;
  - the OBS .mkv and .mp4;
  - the whole CSV, unedited;
  - the chat export with server timestamps;
  - the agent's log;
  - the log sheet and the photos.
- [ ] Quick check: the last minute of each recording plays, and the GoPro chapters add up to roughly the time from start to stop.
- [ ] Put the laptop back: Do Not Disturb off, updates resumed, Outlook and Teams reopened.

## Run log (print this)

Date ______  UTC offset ______  Laptop clock per time.is ______ s
Lab PC: showed ______ when phone showed ______ (start); showed ______ when phone showed ______ (end)
OBS file ______________  First GoPro file ______________

| Phone time | Event | Notes |
|---|---|---|
| | GoPro recording started | |
| | OBS recording started | |
| | GoPro clock shot | |
| | Screen clock shot | |
| | Agent started | |
| | Program started (T0) | |
| | | |
| | GoPro clock shot (end) | |
| | Screen clock shot (end) | |
| | OBS stopped / GoPro stopped | |

## Edit plan

### 1. Organize

```
raw/        unedited copies: screen/, gopro/, csv/, chat/, agent/, notes/ (log, photos)
sync.csv    one row per source (step 2)
work/       everything you make from them
```

### 2. Build the sync table

Pick a master start time, M: a whole minute shortly before T0, after both recorders were running. Every source will be measured in seconds since M.

For each video, open it in the editor and step frame by frame through each clock shot. Note the file position of the first frame where the seconds digit changes, and the time it changes to. From the start mark (p1, T1) and the end mark (p2, T2), calculate:

- **K = (T2 − T1) / (p2 − p1)**: true seconds per second of file. If the end mark falls within a few frames of where the start mark predicts, use K = 1.
- **S = p1 + (M − T1) / K**: the position in the file where M falls.

For the CSV, the offset is the PC time minus the phone time from your photos; subtract it from the CSV times. If the start and end offsets differ by only a few seconds, use one value, since the log is only every 10 s. Chat server times are already correct: just convert them from UTC to local time.

Worked example (M = 08:58:00):

| Source | Start mark | End mark | Result |
|---|---|---|---|
| Screen (OBS file `2027-01-07 08-55-12`) | 118.13 s into the file, the clock turns 08:57:10 | 17,768.20 s, the clock turns 13:51:20 | K ≈ 1 (0.07 s of drift in 5 h), S = 118.13 + 50 = 168.13 s |
| GoPro (chapters joined) | 100.10 s, the phone turns 08:56:30 | 17,710.60 s, the phone turns 13:50:00 | K = 17,610 / 17,610.5 = 0.99997 (the file runs 0.5 s long), S = 100.10 + 90 / K = 190.10 s |
| CSV (lab PC) | PC showed 08:58:51 when the phone showed 08:52:00 | 13:59:52 against 13:53:00 | The PC runs 6 min 51 s fast. It drifted 1 s, which is below the logging interval. True time = PC time − 411 s |
| Chat | | | Server UTC converted to local time. Seconds since M = local time − 08:58:00 |

### 3. Make aligned working copies

Join the GoPro chapters (GX01xxxx.MP4, GX02xxxx.MP4 and so on, with the same last four digits) without re-encoding. List them in order in `chapters.txt`:

```
file 'GX010123.MP4'
file 'GX020123.MP4'
file 'GX030123.MP4'
```

```
ffmpeg -f concat -safe 0 -i chapters.txt -map 0:v:0 -map 0:a:0 -c copy gopro_full.mp4
```

The `-map` options leave out the GoPro's telemetry track, which otherwise tends to break the join.

Next, make one working copy of each video that starts exactly at M, runs D seconds (here 08:58 to 13:48, so 17,400 s) and has exactly 30 frames per second. If you recorded at 25 fps, use `fps=25` here and 25 fps everywhere below. Use the numbers from your table:

```
ffmpeg -ss 168.13 -i "2027-01-07 08-55-12.mp4" -t 17400 -vf "fps=30" -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -an screen_M.mp4
ffmpeg -ss 190.10 -i gopro_full.mp4 -t 17400 -vf "setpts=PTS*0.99997,fps=30" -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -an gopro_M.mp4
```

These take a while, so run them overnight if you like. Sound is left out here; take it from the raw GoPro file if you want it. Every working file, the CSV and the chat now share one time axis: seconds since M.

Exactly 30 fps matters because of how 29.97 fps timelines count time. Their usual non-drop-frame timecode runs 3.6 s per hour slow, so by the end of this run captions placed by time would be about 17 s off.

If you'd rather not re-encode, you can place the raw files on a 30 fps timeline, each shifted by its S. In that case, check at the end clock shots that your editor hasn't let them drift.

### 4. Check the alignment before you edit

- [ ] Make a quick side-by-side around T0 and step through it. In the command below, 180 stands for the seconds from M to T0; use your own value.

  ```
  ffmpeg -ss 180 -i screen_M.mp4 -ss 180 -i gopro_M.mp4 -t 60 -filter_complex "[0:v]scale=960:540[a];[1:v]scale=960:540[b];[a][b]hstack=inputs=2,pad=1920:1080:0:270" -c:v libx264 -crf 20 check_T0.mp4
  ```

  The front panel and the web UI should change state together when the program starts. The CSV setpoint should start rising at the same number of seconds since M, within 10 s.
- [ ] At three points (ramp, hold and cool), compare the front-panel reading in the GoPro view with the CSV value at the same time.
  - A steady lag of a few seconds between the web UI and the front panel is just the UI's refresh, not a sync error. Don't shift the clips to hide it.
  - If the web UI shows a clock, it probably runs on the lab PC's time and will be off by that PC's offset. Crop it out so viewers aren't confused.
- [ ] For one agent post, compare its server time with the moment it appears on screen, or with the agent's action just before it.
- [ ] Check that the CSV time column steps by 10 s all the way through. A jump means the PC's clock changed during the run.
- [ ] Near the end of `screen_M.mp4`, the taskbar clock should read M plus the position in the file. If you had a clock phone in the GoPro's view, check it the same way.

### 5. Make an event list

Make a spreadsheet with one row per event, timed in seconds since M:
- the program stages from the CSV: T0, reaching 950 °C, the end of the hold and the start of the cool;
- every agent post, with its time and a shortened text;
- every entry in the run log;
- anything notable you see in the recordings.

This list is the script for both cuts. Pick the real-time moments from it.

### 6. Build one master side-by-side of the whole run

Use a 1920 × 1080 timeline at the working copies' frame rate (30 fps, or 25), and set its start timecode to M's time of day (08:58:00:00 in the example). The timecode then gives the clock time of every frame. Put both working copies at the start, then lay out the following, all in real time:
- **The screen panel** on the left, taking about 60 % of the width. Crop it to the part of the UI that matters: an area about 1,500 px wide is shown at about 75 % size and stays readable. During real-time moments, move the crop to wherever the agent is looking.
- **The furnace panel** on the right: the GoPro view cropped around the door and the display. You can add a zoomed-in inset of the display digits.
- **A temperature strip** along the bottom (needed for the 10 min version): a plot of the CSV's measured temperature and setpoint from M to M + D.
  - Add a vertical cursor with two keyframes: at the left edge at the start and at the right edge at the end. In real time, those two keyframes place it exactly.
  - Use large type and two colors, with tick marks where the agent posted.
- **A clock**: burn in the timeline timecode (time of day), or the elapsed time since T0.

Render this master to a single file. From then on, every cut and speed change applies to that one file, so the screen, furnace, temperature curve and clock can't drift apart. Some editors limit how fast a clip can play. For fast time-lapse segments, you can cut them straight from the master with ffmpeg. Here `-ss` is the segment's start and `-t` its length, both in seconds of the master:

```
ffmpeg -ss 180 -t 5400 -i master.mp4 -vf "setpts=PTS/300,fps=30" -an ramp_x300.mp4
```

### 7. The 90 s talk clip

Use one speed for all time-lapse segments, about 300×, and show it on screen. Play real-time moments at 1× and label them "real time".

| In the clip | What's shown | From the run |
|---|---|---|
| 0:00–0:10 | The setup, the agent's task, the cold furnace and the agent's first post | real time, around T0 |
| 0:10–0:28 | The ramp | 90 min at 300× |
| 0:28–0:43 | One real-time moment, placed where it happened (for example, the agent noticing the hold has started) | 15 s at 1× |
| 0:43–1:07 | The hold at 950 °C | 2 h at 300× |
| 1:07–1:16 | The start of the cool | 45 min at 300× |
| 1:16–1:30 | The agent's final post, then the full temperature curve with its posts marked | real time, then a still |

Show 4 to 6 agent posts as captions, each on screen for at least 3 s. If you record more of the cool, speed up only that part rather than shortening the rest.

### 8. The 10 min group version

| In the video | What's shown |
|---|---|
| 0:00–0:45 | Intro: the setup shot, what the agent was asked to do, and how to read the layout |
| 0:45–8:30 | The run at one speed, about 48× (4¼ h becomes about 5 min 20 s), with about eight real-time moments of 15 to 20 s from the event list. Show all agent posts as captions or in a chat column. |
| 8:30–10:00 | Wrap-up: the whole temperature curve with every post marked, what the agent got right and wrong, and any human interventions |

### 9. Captions and labels

- Place each caption at: (where the segment starts in the cut) + (post time − the segment's start in the run) / speed. Keep a small table for each cut listing every segment's start and end in the run, its speed, and where it starts in the cut.
- Leave each caption up long enough to read, about 3 words per second, even when the moment itself flashes past at 300×. If two captions overlap, stack them.
- Quote posts word for word, and mark any cuts with "…". Use the server times, not times written inside a post, which may come from a wrong clock.
- Always show the speed (for example "×300" or "real time") and the clock, and never reorder events.

### 10. Privacy pass and export

- [ ] Check every frame you use for:
  - names and e-mail addresses;
  - the browser's tab strip and address bar (which shows the controller's address);
  - the profile picture and bookmarks;
  - names in the chat;
  - any pop-up.

  Crop or blur what you find. Keep the raw screen recording internal.
- [ ] Anyone who walked into the GoPro's view: get their OK or blur them.
- [ ] Mute or replace the GoPro sound, since it picked up lab conversations.
- [ ] Export MP4, H.264, 1920 × 1080 at 30 fps, about 12 Mbps for the 90 s clip, with captions burned in. Test the clip inside the actual slide deck on the computer that will present it.
