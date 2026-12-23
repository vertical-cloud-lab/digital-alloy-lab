# The five measurement SOPs, animated step by step (#262)

Every step of the five draft SOPs in [`../sops/`](../sops/), drawn in 3-D on CAD models of the instruments. Each new
model is sized from the maker's published dimensions and, where usable footage or photos were found, registered to
frames of the real machine. Each video also shows the data its measurement produces: synthetic inputs run through
this repo's own analysis code ([`../analysis/`](../analysis/)).

<!-- WATCH -->
**Watch all five as one narrated video with chapters** (36:41, 1920 × 1080, 30 fps): [on YouTube](https://youtu.be/VVxPhtCt3GI) (unlisted). Chapters: [`out/longform_chapters.txt`](out/longform_chapters.txt); subtitles: [`out/sop_longform.srt`](out/sop_longform.srt). Each SOP below is cut from it at 720p.
<!-- /WATCH -->

<!-- VIDEOS -->
| SOP | Video | Steps | Length |
|---|---|---|---|
| [01 · DSC melting and freezing of atomized powder](../sops/01-dsc-solidification.md) | [video, narrated, 720p](out/720p/sop01.mp4) · [every step](out/sop01_steps.jpg) · [fast preview](out/sop01_preview.gif) | 79 | 6:09 |
| [02 · Single tracks and the heat-source fit](../sops/02-single-track-melt-pool.md) | [video, narrated, 720p](out/720p/sop02.mp4) · [every step](out/sop02_steps.jpg) · [fast preview](out/sop02_preview.gif) | 85 | 6:59 |
| [03 · Archimedes density, pores and cracks](../sops/03-density-porosity-cracks.md) | [video, narrated, 720p](out/720p/sop03.mp4) · [every step](out/sop03_steps.jpg) · [fast preview](out/sop03_preview.gif) | 100 | 6:59 |
| [04 · Hardness, eddy-current conductivity and aging](../sops/04-hardness-conductivity-aging.md) | [video, narrated, 720p](out/720p/sop04.mp4) · [every step](out/sop04_steps.jpg) · [fast preview](out/sop04_preview.gif) | 164 | 8:23 |
| [05 · Composition (ICP-OES) and O/N/H, sent out](../sops/05-composition-interstitials.md) | [video, narrated, 720p](out/720p/sop05.mp4) · [every step](out/sop05_steps.jpg) · [fast preview](out/sop05_preview.gif) | 96 | 7:43 |
<!-- /VIDEOS -->

## How it is built

- **Framework.** byu-vcl's vertical-lab code, from [byu-vcl PR 318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318). `vl_fetch.py` fetches it into the git-ignored `vl/`, pinned to commit `0425020`. It supplies:
  - the scene: PyVista/VTK, rendered off-screen, captions drawn with PIL, frames piped to ffmpeg;
  - CadQuery instrument models with joints;
  - `register.py` / `frames.py`, which fit a model to video frames;
  - `people.py`: MakeHuman's CC0 body, skinned, in a lab coat and nitrile gloves;
  - `runner_guard.py`, which keeps several renders from running the runner out of memory.

  This folder adds:
  - `stage.py`: the bench, rigs, mesh cache, data panels, title cards and chapter joins;
  - `fit.py`: `register.py`, pointed at `refs/`;
  - `audit.py`: an FCL collision check on every frame;
  - `longform.py`: one video with chapters and narration;
  - `validation.py`: the table below.
- **Reused models** (byu-vcl):
  - the lab's own **LECO PX500** polisher, fitted to the lab's SOP videos;
  - the **LECO MX400** mounting press;
  - the **Nabertherm NAT 15/65** furnace, fitted to Nabertherm's video;
  - the **Mitutoyo HM-220** micro-Vickers;
  - the **Labconco** fume hood;
  - the **Keyence VHX-7000**;
  - the **Hitachi TM4000PlusII**;
  - a quench tank.
- **New models** (this PR), in `models_dsc.py`, `models_track.py`, `models_density.py`, `models_props.py` and `models_chem.py`. Each one's sources and fit are in `notes/<key>.md`.
- **Edison** (`edison/`): three `LITERATURE_HIGH` searches on the hardware and handling behind each step. They give crucible sizes, purge flows, calibration standards, mounting and polishing parameters, Archimedes practice, Vickers and eddy-current practice, ICP-OES digestion and inert-gas fusion. Each folder has the query, answer, artifacts, references and full trajectory.

## What "validated" means here

<!-- VALIDATION -->
Every instrument model, its maker's published size against the model's own, and its registration to reference frames (RMS pixel error of the picked points before and after the fit; a held-out view was not used in the fit). `python validation.py` rebuilds it; `gallery.py` draws every model ([`out/gallery.jpg`](out/gallery.jpg)).

| Model | Key | Published W × D × H (mm) | Model (mm) | Registration: RMS px before → after (held out) | From |
|---|---|---|---|---|---|
| NETZSCH STA 449 F5 Jupiter | `dsc_sta` | 600 × 700 × 650 | 680 × 702 × 663 | 5.03 → 2.75; 6.59 → 5.42; held out: 6.06 | this PR |
| Sartorius Cubis II MCA6.6S-2S00-M | `microbalance` | 139 × 340 × 129 | 439 × 366 × 129 | 3.87 → 1.73 | this PR |
| Humboldt H-3971C (Jones type, 16 x 3.2 mm chutes) | `riffle_splitter` | 110 × 114 × 148 | 149 × 152 × 166 | 10.34 → 8.04; held out: 4.52 | this PR |
| Aconity MIDI build platform (170 mm), layout typical | `lpbf_chamber` | 580 × 565 × 230 | 604 × 577 × 430 | not registered | this PR |
| LECO VC50 Vari/Cut (low-speed diamond saw) | `precision_saw` | 432 × 457 × 330 | 440 × 456 × 331 | 10.89 → 5.78; 11.6 → 9.45; held out: 28.36; held out: 26.12 | this PR |
| LECO MX400 | `mount_press` | 203 × 460 × 546 | 203 × 464 × 672 | not registered | byu-vcl (LECO MX400, from the lab's own video) |
| LECO PX500 semi-automatic | `polisher` | 558 × 711 × 677 | 632 × 729 × 677 | not registered | byu-vcl (LECO PX500, fitted to the lab's SOP videos) |
| Labconco Protector XStream 4 ft | `fumehood` | 1219 × 958 × 2431 | 1219 × 959 × 2581 | not registered | byu-vcl (Labconco XStream) |
| Keyence VHX-7000 (VHX-S750E free-angle stand) | `vhx` | 630 × 625 × 716 | 630 × 625 × 716 | not registered | byu-vcl (Keyence VHX-7000, fitted) |
| Hitachi TM4000PlusII | `sem` | 330 × 614 × 547 | 832 × 653 × 547 | not registered | byu-vcl (Hitachi TM4000PlusII, fitted) |
| Mettler Toledo XPR225DR + density kit 30460852 | `density_balance` | 170 × 486 × 292 | 195 × 494 × 292 | 11.23 → 7.57; 4.46 → 4.91; held out: 13.96 | this PR |
| Branson Bransonic CPX2800H | `ultrasonic_bath` | 337 × 304 × 302 | 337 × 304 × 303 | 9.32 → 5.78; 19.92 → 4.88 | this PR |
| Memmert UN30 | `drying_oven` | 585 × 490 × 704 | 590 × 510 × 704 | 9.72 → 2.45; 5.88 → 6.04; held out: 4.89 | this PR |
| Micromeritics AccuPyc II 1345 | `he_pycnometer` | 222 × 362 × 200 | 222 × 363 × 239 | not registered | this PR |
| Nabertherm NAT 15/65 | `furnace` | 470 × 790 × 460 | 510 × 824 × 510 | not registered | byu-vcl (Nabertherm NAT 15/65, fitted) |
| Water tank with a lift basket (our design) | `quench_tank` | 240 × 200 × 210 | 240 × 238 × 326 | not registered | byu-vcl (our design) |
| Mitutoyo HM-220 Type D (AVPAK) | `hardness` | 533 × 672 × 595 | 533 × 696 × 595 | not registered | byu-vcl (Mitutoyo HM-220, catalogue) |
| Foerster SIGMATEST 2.070 | `eddy_meter` | 102 × 211 × 40 | 102 × 235 × 44 | 5.07 → 4.84; 2.02 → 2.16 | this PR |
| NETZSCH LFA 717 HyperFlash | `laser_flash` | 620 × 626 × 577 | 620 × 645 × 583 | 2.1 → 2.15; held out: 4.78 | this PR |
| Stainless tray and boats (our layout) | `aging_rack` | 160 × 142 × 16 | 160 × 142 × 16 | not registered | this PR |
| Agilent 5900 ICP-OES (SVDV) + SPS 4 | `icp_oes` | 625 × 740 × 887 | 625 × 741 × 887 | 4.54 → 3.3; 4.09 → 2.46; held out: 3.65 | this PR |
| LECO ONH836 | `onh_analyzer` | 762 × 711 × 928 | 784 × 777 × 928 | 26.49 → 5.72; 20.39 → 2.96; held out: 13.91 | this PR |
| CEM MARS 6 | `microwave_digester` | 533 × 635 × 635 | 533 × 705 × 680 | not registered | this PR |
| Uline H-163 class, 8 in | `heat_sealer` | 320 × 81 × 150 | 320 × 81 × 150 | not registered | this PR |
| corrugated box with a foam insert | `ship_box` | 305 × 230 × 150 | 305 × 230 × 150 | not registered | this PR |
| small bench drill press (8 in class) | `bench_drill` | 230 × 360 × 560 | 350 × 430 × 540 | not registered | this PR |
| Ar 5.0, US size 300 cylinder | `gas_supply` | 355 × 275 × 1647 | 315 × 315 × 1538 | not registered | this PR |
| Edwards RV5 | `vacuum_pump` | 430 × 158 × 225 | 440 × 160 × 220 | not registered | this PR |
| Crucible tongs, 16 in (400 mm), plated steel | `tongs` | 400 × 30 × 40 | 398 × 13 × 56 | not registered | this PR |
| Stainless bath with a lift-out basket (our layout) | `quench_bath` | 240 × 200 × 210 | 248 × 208 × 258 | not registered | this PR |
| Mitutoyo HM-220 Type D (AVPAK) | `hv_manual` | 533 × 672 × 595 | 618 × 672 × 595 | not registered | this PR |
| Nabertherm NAT 15/65 | `furnace_hinged` | 470 × 790 × 460 | 508 × 824 × 510 | not registered | this PR |
| Aconity3D AconityMIDI (byu-vcl's model) | `lpbf_exterior` | 2450 × 1500 × 2320 | 2472 × 1234 × 2324 | not registered | this PR |

The collision audit (`audit.py`: FCL on the drawn meshes, every third frame of the final renders, a contact deeper than 1.5 mm counts, intended contacts such as a glove on its tweezers excepted by name). Per chapter: [`out/collisions/`](out/collisions/).

| SOP | Chapters audited | Frames with a collision | Pairs |
|---|---|---|---|
| 01 | 6 | 9 | 3 |
| 02 | 7 | 0 | 0 |
| 03 | 5 | 0 | 0 |
| 04 | 6 | 14 | 9 |
| 05 | 6 | 13 | 3 |
<!-- /VALIDATION -->

## Run it

```bash
python vl_fetch.py                                   # byu-vcl's framework into vl/ (pinned)
pip install cadquery pyvista trimesh pillow numpy scipy python-fcl matplotlib opencv-python-headless kokoro-onnx soundfile
python vl/runner_guard.py slot --mem 3000 -- xvfb-run -a python sop01_dsc.py sop01_c1   # one chapter, in a render slot
PREVIEW=1 xvfb-run -a python sop01_dsc.py sop01_c1   # only the last frame of each sub-step: a contact sheet in /tmp
VIZ3D_SIZE=1920x1080 VIZ3D_FPS=30 xvfb-run -a python sop01_dsc.py sop01_c1   # the delivered size and rate
python sop01_dsc.py join                             # out/mp4/sop01.mp4, out/sop01.json, step sheet, preview GIF
python fit.py solve dsc_sta && xvfb-run -a python fit.py draw dsc_sta   # registration and its overlays
python longform.py cards                             # the intro and outro cards
python longform.py parts sop01 ...                   # encode finished SOPs into the long-form ahead of the build
python longform.py build                             # out/mp4/sop_longform.mp4, narrated, with chapters and subtitles
python longform.py cuts && python longform.py describe   # the 720p cuts in out/720p/; the YouTube text
python longform.py check                             # every narration line transcribed back (faster-whisper)
python validation.py && python readme_fill.py        # out/validation.md; this README's tables
```

Each chapter renders on its own, so they run in parallel; `vl/runner_guard.py` holds them to three at a time and
checks memory first (a 1080p render takes 1.5-2.5 GB). On a 4-core runner a 1080p, 30 fps chapter renders at about
2-3 frames a second, the collision audit included: about 5-40 minutes a chapter.

Frames from makers' videos and photos are not committed. Each view's JSON in `refs/` has the source URL (and the
video ID and time), so `fit.py` fetches them again through a Pi.

## Limits

<!-- LIMITS -->
- **Drafts, not practice.** None of these SOPs has been run on our instruments; step times are the SOPs' estimates.
  The contract-lab chapters (ICP-OES, inert-gas fusion, laser flash) show the makers' instruments as a typical lab
  runs them; ask the lab how it actually does it.
- **Models.** Each instrument is a CAD model sized from the maker's published W × D × H. 11 of the 25 new models are
  registered to frames of the real machine (the table above). Of the 14 that aren't:
  - generic items: the box, tongs, bath and rack;
  - variants of byu-vcl's models;
  - instruments for which no usable frames were found: the MARS 6, AccuPyc II, sealer, drill press, cylinder and
    pump.

  Of the 8 models reused from byu-vcl, 4 were fitted there: the PX500, VHX-7000, TM4000 and NAT 15/65.
  Where the model's box is larger than the published size (the microbalance's separate terminal, the SEM's pump
  unit, the riffle splitter's pans), the model includes an accessory the published size leaves out. The weakest fit
  is the LECO VC50 saw (held-out views 26-28 px). The inside of the Aconity build chamber is a typical layout; Aconity
  publishes no drawing of it.
- **Collisions left in the videos** (36 flagged frames of 30 chapters; per chapter in `out/collisions/`):
  - SOP 01 c1: for under a second, fingertips go up to 5 mm into the powder heap and the splitter's insides as the
    pan is drawn out (9 frames).
  - SOP 04 c2: the tongs clip the open furnace door's plug by about 14 mm while lowering a boat (mostly hidden behind
    the plug), and the rack touches the furnace mouth by 1.6 mm (3 frames).
  - SOP 04 c4: a glove goes about 5 mm into the bench at the probe pickup, and into the mat at the coupon flip; a
    shoe touches the kick plate mid-step (9 frames).
  - SOP 04 c5: the glove dips 2.5-3 mm into the laser-flash unit's top (2 frames).
  - SOP 05 c4: the glove's fingers enter the autosampler's clear cover, up to 5.5 mm, while placing a tube (11
    frames), and the autosampler arm passes its own badge (1 frame).
  - SOP 05 c2: 1 frame at an intended cut from the cube to the feedstock bar.
- **Other known defects:**
  - In SOP 05 c5 the tweezers are left floating near the loading head after the drop; the script is fixed, but the
    video was rendered before the fix.
  - In SOP 05 c1 the shipping box sits 120 mm further back than in c2, c3 and c6.
  - In SOP 02 c4 the abrasive papers and cloths fade on and off under the hand, because the polisher model's disc
    can't be peeled.
  - Some moves are fades or cuts, not motions: SOP 02's second saw piece, loose powder, the SEM drawer; SOP 05's
    feedstock bar.
  - The camera passes behind the operator for about a second in SOP 04 c2 and c3.
  - In SOP 01 c2 two camera moves graze the STA's deck.
  - In SOP 03 c1 the hand rides about 5 cm above the tweezers it carries: the hand model has no wrist.
- **Frame rates.** SOP 01's chapters c1-c3 and c5-c6 and SOP 05's c4 were drawn at 15 fps to finish in time, and
  their frames are repeated to 30 fps; everything else is drawn at 30 fps.
- **The audit** checks every third frame. A contact counts if it is deeper than 1.5 mm. Intended contacts are
  excepted by name, e.g. a glove on its tweezers, a crucible on its sensor, the blade in the cut.
- **Narration** is a synthetic voice (Kokoro-82M) reading `narration/`. `longform.py check` transcribes it back with
  faster-whisper (`out/narration_check.json`).
<!-- /LIMITS -->
