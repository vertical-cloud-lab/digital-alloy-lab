# Failure modes and their fixes

**Contents:** [Running the agent](#running-the-agent) · [1. The runner dies when simulations share memory](#1-the-runner-dies-when-simulations-share-memory) · [2. The memory cap itself broke rendering after hours](#2-the-memory-cap-itself-broke-rendering-after-hours) · [3. Out of usage credits partway through](#3-out-of-usage-credits-partway-through) · [4. Retries refused, or failing in seconds](#4-retries-refused-or-failing-in-seconds) · [5. The agent planned for the wrong time limit](#5-the-agent-planned-for-the-wrong-time-limit) · [6. A thin pass when the prompt gives no budget](#6-a-thin-pass-when-the-prompt-gives-no-budget) · [7. Everything in /tmp dies with the runner](#7-everything-in-tmp-dies-with-the-runner) · [8. Several runs on one branch at once](#8-several-runs-on-one-branch-at-once) · [9. Outside services run out](#9-outside-services-run-out) · [Making the visuals](#making-the-visuals) · [10. An analysis kept an old copy of the geometry](#10-an-analysis-kept-an-old-copy-of-the-geometry) · [11. Checking only what was planned](#11-checking-only-what-was-planned) · [12. A video that is correct but hard to watch](#12-a-video-that-is-correct-but-hard-to-watch) · [13. Made-up motion where real data exists](#13-made-up-motion-where-real-data-exists) · [14. Feedback given as an adjective](#14-feedback-given-as-an-adjective) · [Wrong numbers the checks caught](#wrong-numbers-the-checks-caught)

From the desktop LPBF record (issue #260, PRs #266, #281, #294). Each entry says what happened, how it showed, and
what fixed it, with the comment, commit or run log where it is recorded. Failures inside one model (a solver choice, a
mesh, a wrong input) are in that model's file; the wrong numbers the checks caught are listed at the end.

## Running the agent

### 1. The runner dies when simulations share memory

- **What happened:** the follow-up-simulations run started OpenFOAM, the LIGGGHTS DEM, MuJoCo and several CAD sweeps
  at once on a 4-core, 15 GB runner. At 86 minutes the log shows `Process completed with exit code 143` and
  `The runner has received a shutdown signal`
  ([run 44673179904](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/44673179904)). Nothing said
  "out of memory"; the person only saw that "the job quit early"
  ([c7041092299](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7041092299)).
- **Fix:** the retry "capped every simulation's memory; it peaked at 8.2 GB and never touched swap"
  ([c7041099336](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7041099336)). Later
  rounds ran the heavy checks in sequence with a cap each (`rerun_all.sh`) and queued parallel workers on a shared
  ledger ([`memslot.py`](memslot.py)). Details in [tools-and-versions.md](tools-and-versions.md#memory-caps-what-kept-the-runner-alive).

### 2. The memory cap itself broke rendering after hours

- **What happened:** jobs capped with `systemd-run --user --scope -p MemoryMax=...` could no longer reach the X display
  after about 4.5 h of uptime; renders failed with "Render window is not current".
- **Fix:** round 9 made `/tmp/capmem` a pass-through and kept only the ledger
  ([`runner/setup.sh` at 58d28d9](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/58d28d9044a9b71c8e5e3c47b972766795b12942/desktop-lpbf/cad/robotbuild/runner/setup.sh),
  [`capmem.sh`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/58d28d9044a9b71c8e5e3c47b972766795b12942/desktop-lpbf/cad/robotbuild/runner/capmem.sh)).
  If you cap with cgroups, test a render inside the cap late in a long run, not only at the start.

### 3. Out of usage credits partway through

- **What happened:** usage credits ran out in at least ten runs. Four stopped for good: the UR12e run after 29 min,
  the parallel OEM-parts run after 20 min ("pushed nothing"), and the first robot-build run and PR #281's first run,
  both at 09:14 on 11-25 (the log of [run 45559848102](https://github.com/vertical-cloud-lab/digital-alloy-lab/actions/runs/45559848102)
  says "Out of usage credits for `opus`, and no different fallback model is configured, so there is no retry"). Six
  more switched to another account inside the same job: round 8's first attempt, round 10, PR #281's not-done list
  (twice) and PR #294's rounds 2 and 3. Two of those in-job retries were refused (item 4)
  ([c7050999496](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7050999496),
  [c7051174281](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7051174281),
  [c7174377560](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7174377560),
  [c7228246235](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7228246235),
  [#294 c7215694931](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7215694931)).
  On #294 the stopped run's workers' worktrees had been deleted.
- **Fix:** push each finished piece as its own commit, so a retry starts from the branch
  ("It picked up from that run's f4171e4",
  [c7051629464](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7051629464)). On #294 the
  retry's five workers "recovered the uncommitted files from the session transcripts" (commits such as
  [cec2f61](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/cec2f6199193e298655df5b3f8f3181935c55482) say "recovered from the transcript").
  From 11-26 the workflow retried on another account inside the same job, and the retry posted its own progress
  comment.

### 4. Retries refused, or failing in seconds

- "PR #266 was updated after the trigger ... Mention Claude again to run on the latest version"
  ([c7173229915](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7173229915),
  [c7182453286](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7182453286)). The
  retry (in the same job, or a re-run of the job hours later) refused to run because the branch had been pushed to after
  the comment, in round 8's case by the first attempt itself. Fix: a new comment
  ("try again"); on 11-26 `main`'s workflow was changed to let the retry run in that case
  ([#298](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/298)).
- Runs that errored after 0–2 s while the lab switched accounts
  ([#281 c7169890753](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/281#issuecomment-7169890753),
  [c7174385953](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7174385953)). Fix: "try
  again" once the account was fixed.

### 5. The agent planned for the wrong time limit

- **What happened:** round 9's first run "read the job limit from this PR branch's copy of `claude.yml`, which is from
  Nov 13 and says 180 minutes. Comment-triggered runs use main's `claude.yml`, though, and that gives the job 360
  minutes" ([c7212737569](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7212737569)).
  The person cancelled it.
- **Fix:** state the budget in the prompt ("plan ahead so the full 6 hours go to meaningful work").

### 6. A thin pass when the prompt gives no budget

- PR #294's first run stopped after 35 minutes. Reply: "quite lazy. Plan ahead so you'll use full 6 hrs, install and
  run what you need, etc. Run in parallel without running out of memory, etc."
  ([#294 c7213184941](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7213184941)). The
  next run took 5 h and found two buy-list errors. See [prompts.md](prompts.md#quite-lazy).

### 7. Everything in `/tmp` dies with the runner

- Round 8 re-planned and re-rendered every chapter "because round 7's frames and trajectories were lost with its
  runner" ([c7184800318](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7184800318)).
- **Fix:** a one-command setup for a fresh runner (about 5 min,
  [`runner/setup.sh`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/58d28d9044a9b71c8e5e3c47b972766795b12942/desktop-lpbf/cad/robotbuild/runner/setup.sh)),
  commit the scripts and small results (Markdown and JSON tables, stills, the final MP4), and budget a full
  re-render into every video round.

### 8. Several runs on one branch at once

- Runs started minutes apart pushed to the same branch. The OEM-parts run kept "to new files (`cad/oem/`)" and rebased
  before each push ([c7051174281](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7051174281));
  the robot-build run merged two other runs' pushes first
  ([c7153529041](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7153529041)). Inside a
  run, parallel workers each had their own git worktree, and the main session merged them and re-ran the checks on the
  merged model ([c7115502251](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7115502251):
  "fixed the one clash between their parts").

### 9. Outside services run out

- "this run's shared web-search quota is used up, so the remaining lookups go straight to vendor pages through the lab
  Pi" ([c7030227187](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7030227187)). The Pi
  is a machine on a campus network that the runner reached over SSH and used as a SOCKS proxy, for vendor sites that
  block cloud IPs.
- Edison "ran out of credit at 22:28 UTC" (HTTP 402): the next literature query was saved in the repo to run later
  ([c7051629464](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7051629464)).

## Making the visuals

### 10. An analysis kept an old copy of the geometry

- The CFD case writer "still drew the outlet boot at the right end (x +86) after round 5 moved it to the left (x -86)".
  Fix: the CFD scripts read the plenums from the model
  ([502f680](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/502f6806421340dba7b099e8697d4923a7c8cfd3)). The FEA script already took
  each body straight from `lpbf_low.build()` (low-profile.md §4.3). Rule: every analysis imports the CAD; none
  keeps its own numbers. See [cfd-openfoam.md](cfd-openfoam.md).

### 11. Checking only what was planned

- Round 8 found that "only the planned arm motions were ever checked. The frames also draw unplanned moves, parts that
  "appear in the gripper", people reaching through the VF-4's enclosure and a jib boom over the machine, and nothing
  audited those" ([c7181955464](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7181955464)).
- **Fix:** audit every drawn frame, every pair of bodies, at a fixed depth threshold (1.5 mm), and classify each
  remaining pair by hand. See [cad-assembly.md](cad-assembly.md).

### 12. A video that is correct but hard to watch

- Measured on the file: the picture jumped "84 and 103 times a minute" in the two assembly chapters, steady stretches
  lasted 0.2–0.4 s, and pans ran at 0.47–0.51 frame widths a second against the 0.14 the panning rule allows
  ([c7181955464](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7181955464)). Bases slid
  sideways and in reverse ("moonwalk"). Fix: a pixel-level check on the rendered file before upload, and bases that
  pivot, drive, pivot. See [cad-assembly.md](cad-assembly.md).

### 13. Made-up motion where real data exists

- "Dummy tool paths: the cutter follows made-up paths over a part that changes in steps. The real G-code (FreeCAD CAM,
  checked in CAMotics) isn't what is shown" ([c7181955464](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7181955464)).
  Fix: drive the animation from the real G-code.

### 14. Feedback given as an adjective

- "human looks weird" ([c7115442509](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7115442509))
  and "also the human still looks weird" ([c7153551935](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7153551935))
  each produced a new figure that still didn't satisfy. The version-4 request said what natural means ("proportions,
  posture, plain clothing ... or use a simple, clean mannequin ... Nothing uncanny") and closed it in one run
  ([c7279628182](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7279628182)).

## Wrong numbers the checks caught

One or two per model; each model's file has the full list. "Caught by" is the route that found it.

| Model | What was wrong | Caught by | Fix | Record |
|---|---|---|---|---|
| CAD + interference | about 20 clashes in the first low layout, one a door hinge angle with the wrong sign | exact interference sweep | parts moved; 0 clashes since | [86c5d15](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/86c5d15e4ee723c6ad1161c6d2f8792572e0c910) |
| CAD + interference | the f-theta lens's Ø53 nose ran 161 mm³ into the galvo riser | interference sweep after the window was drawn as the bought part | riser bore Ø40 → Ø56 | [05a9d7d](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/05a9d7d84402d6eb96baa55ebe768a66a0a7b5af) |
| Structural FEA | committed results older than the model: lid SF 18 (now 5.8), blade sag 3.4 µm (now 5.1, over the 5 µm limit) | full re-run on the current model | numbers and a run record (model commit, solver, nodes) in `fea.json` | [301bf3f](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/301bf3f5babde28483c0ee364beeab728147206b), [ff622be](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/ff622bea77df746ba8f4420eaa622c1629f80c20) |
| Structural FEA | held latch patches hid the latches prising the door off its seal (23–25 % squeeze shown, 9–15 % real) | force-controlled latches, cord springs, land contact | hinge holds the bottom edge, lower preload | [c2a9c22](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/c2a9c2223ddd7a1013a6c8bc8cf3e8e47399d5ef) |
| Modal FEA (#294) | gantry 62 Hz with bonded joints; 44–54 Hz with bolted joints as springs | joint-compliance model | braces and foot plates (g4b) | [#294 c7237788042](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7237788042) |
| Thermal FEA | 1–2 × 40 W heaters never reach 200 °C; the hot plate closes a 0.10 mm cold clearance to −36 µm | first thermal run | 2 / 3 / 5 × 50 W; clearances 0.10 / 0.15 / 0.20 mm | [8be0b4f](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/8be0b4f64bc23812174d470818a38db4ea7e8a3b) |
| CFD | the design flow gives 1.5 m/s mean over the plate, none at the 2.5 m/s target | first CFD | screened slots, bigger outlet, 200 + 40 L/min | [1e50ce5](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/1e50ce599051db0fa93e59d82a46f4fff7705a3a) |
| CFD | the case writer still drew the outlet at its old end after a redesign | setting up the round-6 re-run | plenums read from the model; mirrored control run | [502f680](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/502f6806421340dba7b099e8697d4923a7c8cfd3) |
| DEM | the FEA's 10 N spreading load is ~1000 × the real blade load; a cold-zeroed gap would strike once the plate grows 112 µm at 200 °C | DEM blade forces; theory script | 10 N re-read as a jam load; zero the gap hot | [ef58e3d](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/ef58e3d33c1cbd6397e61f58c1b6cf7007d0b713) |
| Robot operations | static torques put every link's mass on the flange: 228 % of a wrist limit instead of 21–31 % | not stated in the record | each joint carries only what hangs outboard; now matches a second torque routine over 200 random poses | [64e46f4](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/64e46f4e3b103a76e08ee47aca76e5c493ef37df) |
| Robot operations | the module was dragged 3.6 mm sideways in its drop, hidden by a floor plate treated as soft | zero-point pins reading 12 mm "into" their clamps | path from the pads' centre after closing; hard fixtures | [feccd8f](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/feccd8f8786bae638500284f81b68262f46e35d7) |
| Optics | the planned 5 mm collimator gives a 48 µm spot at f = 160 mm, not the 75 µm assumed; the window and cover slide put the focus 3.4 mm below the powder | Gaussian beam-path script | lens raised 3.41 mm onto the focus on a shim stack; collimator options compared | [d8222ee](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/d8222ee6ec57c26abbe43e29f81f7c102b28d0d1), [2f7d98a](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/2f7d98ab0c9fa20ae100b0eacd4acbbe2de5d03c) |
| Melt pool | a fit claimed ("0 to +8 %") before two cases had finished; −9 to +10 % once they had | the finished runs | corrected table | [5f117cd](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/5f117cdb7e66834c67cdadc03fbeb44a4c186095) |
| Melt pool (#294) | keyhole classed by Gan's Ke > 6, which doesn't fit Al powder tracks; King's formula with the wrong beam size | comparison with measured tracks and the papers | King > 30 with σ = w₀/2, and Patel's bands | [96d15e0](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/96d15e02dceef5f4cf0bcf146c6415cc1d44ef11) |
| Interlock | one servo-bus contactor: if it welded, nothing safety-rated stopped the motors; a welded limit relay went unnoticed | 49-case single-fault run | two contactors in series with read-back; PLC cross-check | [bf3cf70](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/bf3cf70edcd53661e0cba60f14bf16f94e602a7b) |
| Interlock (#294) | two coded lid switches in series mask each other's stuck contacts | reachable-state search with single faults | one direct-opening switch, daily proof test | [0c030f2](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/0c030f2c809925668ac47d6f35d1c62668bc83d9) |
| Robot-build video | 73 parts drawn inside other parts: every held part was drawn on the gripper's TCP, not its tool's (4–160 mm off) | frame audit at 1.5 mm, pair by pair | parts drawn on their own tool; 0 real clipping | [c7228246235](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7228246235) |
| Robot-build video (round 7) | the camera jumped 84–103 times a minute in the assembly chapters; the cutter followed made-up paths | pixel check of the MP4; comparing with the real G-code | fixed tripods; the real FreeCAD CAM programs, cut in a voxel simulation | [c7181955464](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266#issuecomment-7181955464) |
