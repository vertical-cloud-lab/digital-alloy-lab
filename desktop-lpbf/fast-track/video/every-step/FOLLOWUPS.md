# Follow-up requests drafted by the run that made the video (issue #476)

> **These are v1's (Dec 16).** Pings 4-10 became issues 485-492 and PRs 498-511 (the consistency fixes and the
> remaining gaps became issues 493-495); v2 reads the open ones at their pinned heads (`V2.md`). Ping 1 was run
> through the YouTube workflow (v1's captions, Dec 17), and ping 2 became issue 496. v2's own open items are in its
> final comment on issue 476.

Each block is ready to paste as a comment, on the thread named above it. The first three are about the video
itself. The rest turn the video's biggest gap clusters ([`GAPS.md`](GAPS.md)) into design work, so the next cut can
show the steps instead of red banners.

## The video

**1. Captions and playlist** (on issue 476; needs the full-control YouTube token, so it is the YouTube workflow,
which only Sterling can start):

```text
@claude-youtube Add desktop-lpbf/fast-track/video/every-step/out/every-step.srt from branch claude/every-step-video-20261216 to https://youtu.be/fHOmK-BAYaE as its English captions, and add the video to the design-and-build playlist PLZm3aDUArLXE.
```

**2. One video per chapter** (on issue 476, after YouTube's daily upload quota resets at midnight Pacific time):

```text
@claude Upload chapters 1-8 of the every-step video as separate unlisted videos. Rebuild them from the committed storyboards on claude/every-step-video-20261216 (ch1/build_storyboard.py and ch2/gcode_anim.py regenerate their scratch clips first, then es.py tts and render; the narration is cached per sentence, so expect about 2 h of CPU). Write each description with publish.py: the chapter's sections as YouTube chapters, and a link to the full video at the chapter's start. Each upload takes 1,600 units of the lab's shared daily API quota, which other runs use too, so leave them room and split the uploads over two days if needed. Add the links to the folder's README.
```

**3. Fold in the review** (on issue 476, once the build team has commented):

```text
@claude Fold the build team's review of the every-step video into its storyboards. I'll paste the timestamped YouTube comments here; also read the replies to the video's post in Slack #lpbf-build with scripts/lpbf_slack.py. Map each time to its beat with out/every-step-beats.csv, fix the storyboard, or the design file it was built from, re-render only the changed chapters, upload the new cut unlisted, and list every change with the comment it answers.
```

## The design gaps the video shows

**4. Fasteners and torques** (on PR 294; chapter 3 has 51 gap banners, most of them this):

```text
@claude Write FT-1's fastener schedule where the every-step video shows gaps (its GAPS.md, chapter 3): a screw, washer and torque for each of the 183 holes in our own parts that have none, a torque for every joint now marked "snug", the hinge screws' size, and a real joint for each part that floats in the assembly model (v4's check.md). Fix v4's label errors (the window flange's M3 flat heads typed as washers, the latch bezels and rivets typed as nuts). Update parts.csv, PR 473's BOM and v4's procedure.yaml so the next cut shows them.
```

**5. Shop programs** (on PR 466):

```text
@claude Finish the programs that chapter 2 of the every-step video shows as missing: a Haas post for the DM-1 and a prove-out, every ST-25Y program (the window ring, the flange, the tube ends, the rod, the port blocks, the heater plate, the rod gland), the 4th-axis radial holes, the tilted flange planes, the box's holes, four work offsets for the four-bracket vise setup, and a slitting program and fixture for the tube. Draw the FX-1 ten-pocket fixture plate and MK-09d's power-in slot, and add the 1/4 in. long-flute end mill to the tool library. Settle the wedge angles where fab/parts.py and printed/README.md disagree, and MK-02e's height.
```

**6. Wiring and gas drawings** (on PR 294):

```text
@claude Write FT-1's point-to-point wire list for the cabinet and the station cable's core-by-core map, and add the cables chapter 4 of the every-step video shows as missing to PR 473's cable list: the O2 instruments' power and signal, the four valve cables, the scope's six signal cables, and every route, length and gland. Draw the gas panel plate and its brackets, the stack-light plate, and the door and lid switch mounts; choose the box relief valve and the flow-cap orifice; design the purge diffuser and the door-top vent; write the box pressure-decay test.
```

**7. Commissioning pass marks** (on PR 294):

```text
@claude Set the pass marks that chapter 6 of the every-step video shows as gaps, each with its source or reasoning: the field's size and distortion at S1, the grid pattern and its acceptance error, the bond resistance limit, the power tolerance and how well the probes must agree, the heater setpoint steps and hold times, the O2 response time, the drift that fails a build, the cover slide's transmission loss, the bare-plate track widths, the single-layer pad program, and the coupons' acceptance test. Put them in the fast-track README's commissioning list and in ftctl's commission.py.
```

**8. Supervisor features** (on PR 294):

```text
@claude Add to ftctl what chapters 5, 7 and 8 of the every-step video show as missing: hold and resume, the per-stroke piston current check and its log, the camera-frame check of each spread layer, PicoScope acquisition, the dew-point check at arming (SHT45), the chilled-water flow relay, and an input per safety contact so a fault names the open one. Settle where the repo disagrees: the chain proof test's interval (daily in control/README.md, monthly in the maintenance plan), the purge time (3.1 min from CFD, 14.6 min in ftctl, 13-31 min in the purge study), and the fault codes (22 in control/README.md, 26 in faults.py).
```

*Its last sentence is done: issue 493 settled the proof test (daily), the purge time (about 3 min to 1000 ppm, from the purge CFD; `ftctl` simulates 3.6 min) and the fault codes (26, as `faults.py` has). The features are still open.*

**9. Written procedures** (on PR 294):

```text
@claude Draft the written procedures the every-step video shows as missing, for review with EHS and the laser safety officer before the first aluminum build: receiving and inspection (chapter 1); the operating SOP, the service procedure and the training records (chapter 6); filling the hopper, a spill response, emptying the calibration cup and the overflow, depowdering, a powder reuse limit, taking the coupons off the disc, their acceptance test, a disc reuse limit, passivation and disposal, and an attendance rule for long builds (chapter 7); and the HEPA filter change, the dust hazard analysis and the incident plan (chapter 8).
```

**10. The Ø40 hopper's capacity** (on PR 294; chapter 7):

```text
@claude Chapter 7 of the every-step video finds that FT-1's Ø40 hopper holds about 42 g, against the 45-50 g the first-coupon build needs, with about 25 g of excess going to a 12 cm³ overflow slot. Settle it: a larger hopper, a written mid-build refill, or a shorter first build, and make the README, readme_parts/powder.md and the process files agree on the powder per build (45 g or 50 g) and the drying time (2 h or overnight).
```

## For a person, not a run

These gaps wait on people, not on design work:

- Send the day-0 requests: the laser safety officer (registration, SOP), EHS (field evaluation, O2 sensor height,
  lockout, cylinder restraint, filter procedure) and Facilities (the laser's 208/240 V two-pole circuit, the
  chilled-water tie-in and its questions 1-8, the exhaust connection).
- Ask IPG, with the laser's serial number, whether back-reflection protection is fitted and at what power it trips.
- Measure CB 154: the room's layout, the wall behind the bench, the slab, and the doorway.
- Decide the open items that hold orders: the T3 bed, acoustic emission, the feed-piston study (issue 422), the
  glovebox, the spare PC, and where the build powder comes from.
