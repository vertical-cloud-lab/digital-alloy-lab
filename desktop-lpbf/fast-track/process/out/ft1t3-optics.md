# FT-1T3: the beam through the Ø100 window stack, three tensile bars, and the layer camera

For [issue #260](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/260), PR 294, 2026-12-09.
FT-1T3 builds three 104 × 13 mm tensile blanks, 11 mm tall including their 3 mm bases, on the 112 × 51 mm T3 plate
(PR 339). The box gets a Ø100 window stack. [`../optics_t3.py`](../optics_t3.py) reads that geometry from
`cad/ft_model.py` (`P['win_t3']`, `T3`, `levels('FT-1')`) and reuses round 2's and round 3's solvers
(`optics.py`, `scan_program.py`, `rtc4_list.py`). It writes [`ft1t3-optics.json`](ft1t3-optics.json),
[`heat_input_t3.csv`](heat_input_t3.csv) and [`../img/ft1t3-field.png`](../img/ft1t3-field.png). Nothing here has been
run on hardware.

**Re-run on the final window stack (6b02246, 2026-12-09).** This note was first run on b8fafd4, before the CAD drew the
T3 stack. The CAD has since taken its two fixes (the holder Ø92 at (0, −3.0), the tube at y −10, `1d1b944`) and the
fab's redraw of the flange (`d82410f`): the flange is bored Ø88 about the tube's center, its Ø91 × Ø88 spigot sits in a
counterbore in the tube's half-shells, and the lens collar's floor ring and upper spigot are bored Ø80. §2's table, the
ghost cast in §4.3 and the plate's clear region are now on that stack. §2 keeps the first run's alternatives, which the
script re-computes on the stack as first drawn (`apertures_first()`, the same numbers as the first run). Everything else
comes out as first run: the field, the focus, the return to the core, the thermal lens, the build time and the camera.
The openings are still the parameters' circles, placed as build() draws them;
[`cad/ft_checks.py`](../../cad/ft_checks.py) checks the same openings with the CAD's own helper (§2).

**Re-run for the 1.0 mm cover slide (#348, 2026-12-10).** The box's slide is 1.0 mm thick (`P['win_t3']['slide']`),
not 1.1. Only the slide's upper face (z 131.0) and what the beam does above it move: the focus shift is 1.861 mm
(was 1.892) and the lens working distance 298.06 mm (298.1 to one place, as before), the far corner's focus shifts are
0.03 mm smaller, the openings' margins change by 0.01 mm at most, and a sooted slide's peak while scanning is 1–2 K
warmer. The CAD still holds the box's head where 6.1 mm of glass put it (`P['glass_head_box']`, 298.09), so its focus
sits 0.03 mm above the plate until the focus ladder sets it. §2's alternatives keep the first run's numbers: the
script now computes them (`alternatives`, `apertures_first_drawn`) with the 1.0 mm slide, so the JSON differs from
them by 0.01 mm (margins) to 0.1 mm (footprints).

R3.x and §1.x refer to sections of [the process README](../README.md); §2 to §8 without a prefix are this note's.

The conventions are R3.1's:
- The lens axis is at (0, −30) on the bed.
- The chief ray from a field point p crosses height h (air-equivalent: glass counts t/n) at axis + (p − axis)(1 − k h/F),
  with F = 254.4 mm.
- The telecentricity k runs from 0.58 to 0.86, which puts the pivot between 439 and 296 mm. Every result is the worse
  end unless both are given.
- The beam is counted to twice its 1/e² radius: D 5 mm, M² 1.1, w0 38.1 µm, z_R 3.88 mm.
- The laser is 1070 nm. Corning 7980 is n = 1.4496 there (Malitson).

## Short answer

- **The field is fine.**
  - Scan angles over the blanks: 0.204 rad (x, galvo 1) and 0.240 rad (y, galvo 2). That leaves 0.056 rad (14 mm at the
    bed) and 0.160 rad of the head's ±0.26 / ±0.40 rad.
  - The LINOS flat field (±78.5 mm an axis) has 26.5 mm to spare in x and 17.5 mm in y.
  - The blanks' front edge is exactly at R3.1's 16 mm keep-off from the lens axis, with no margin.
- **Every opening of the final stack clears the beam by 2.2 mm or more.** Margins are a side, to 2w, over the three
  blanks, at k 0.58; k 0.86 leaves 8.7 mm or more.
  - The tightest is the window flange's Ø88 bore about the tube, at its lower face: **+2.21 mm**. Next come the inner
    clamp ring (+2.79), the holder's lower lip (+2.89) and the flange's spigot (+3.13).
  - As first drawn, two openings were too tight. The holder's Ø88 lower lip had 0.26 mm, and the beam tube's Ø84
    lower spigot clipped by 0.05 mm. The CAD took this note's fixes, the holder **Ø92 at (0, −3.0)** and the tube at
    **y = −10**, and then the fab's flange redraw. The sockets this note proposed weren't needed: the flange's own
    Ø91 × Ø88 spigot keeps the bore Ø88 up into the tube.
  - The CAD's own helper (`beam_need_r`) now counts the beam to 2w through the glass. At the CAD's single pivot it
    reports 1.3–3.2 mm more than this. `ft_checks.py` also runs it at both ends of the pivot range and gets +2.09 mm
    at the flange.
- **Focus: the new stack shifts it 1.86 mm** (5 mm window + 1.0 mm slide), not 3.27 mm. **The box's lens working
  distance becomes 298.1 mm and its FFL 346.7 mm** (−1.4 mm from the CAD's 299.5 / 348.1). FT-1V keeps the old stack
  and 299.5. The CAD still holds the head where the first 1.1 mm slide put it (298.09), 0.03 mm high.
- **Back-reflection: nothing from the blanks reaches the fiber core.**
  - An off-axis return comes back tilted 2u against the fiber's mode (§4.2). At the blanks' nearest point (16 mm,
    k 0.58) that alone cuts the coupling by 10⁻²⁴.
  - A face ghost would need to start within 6.6 mm of the lens axis to put 1 µW into the core.
  - The NIR II window (≤ 1.0 % a face) makes **4 W of ghost a face at 400 W**, where the old V-coat made 1 W. These
    ghosts focus to the main beam's own 76 µm spot 7–14 mm above the lens's exit plane. From 44–48 % of the blanks'
    area they land on the lens's nose or collar, at 81–144 µm radius: **12–39 kW/cm² at 400 W**. That is a scanned spot of
    about 3 J/cm² a pass, which may mark the nose's finish over a build. Look at it after the first full-power build.
- **Use a V-coated slide.**
  - An uncoated slide reflects 6.6 % at its two faces. The plate then gets 6.2 % less power than through a V-coated
    slide: stack transmission 0.915 against 0.975.
  - It also makes 13.5 W of ghost a face. That ghost focuses at z ≈ 262 inside the beam tube, about 590 kW/cm² at its
    focus.
  - A V-coated slide's coating adds at most 0.20 mm of thermal lens while scanning at 400 W, against z_R 3.88 mm.
- **Thermal lens of the Ø100 window at 400 W:**
  - while scanning: 0.05 mm (200 ppm a face, plausible) to 0.25 mm (0.1 % a face, bound): 0.01–0.07 z_R;
  - parked beam: 1.9 mm (0.49 z_R) to 8.8 mm (2.3 z_R).
  - A sooted slide is still the real risk: 1.0 mm (1 %) and 2.0 mm (2 %) while scanning at 400 W.
- **Build: 4.06 h for 11 mm with no dwell**, which matches PR 339's ~4.1 h.
  - Each layer: 34.3 s of list (33.0 s laser on), then 5.6 s of recoat with the X-LSM150B over its 140.5 mm stroke.
  - Spreading at 10 mm/s makes it 5.1 h.
  - Heat input: 8.32 kJ a layer, 209 W averaged over the layer's 39.9 s, 63–125 W absorbed (A 0.3–0.6).
  - **The dwell decides.** To stay at 4.1 h, the T3 bed has to carry away 63–125 W absorbed (A 0.3–0.6) within its
    temperature band. At the Ø40 bed's 26.7 W, the build takes 9.5–19 h.
- **RTC4: 169 of 366 layers need more than one 4,000-command list** (805–5,809 commands; hatch lines at 45–60° to the
  bars are short and many). Use the RTC4's single 8,000-entry list, loaded during the recoat, or alternate its two
  4,000-command lists.
- **Layer camera: the 8 mm lens is the right one.**
  - It sees 160 × 120 mm at the plate center. The plate fills 67 × 46 % of the frame, with 545 px to spare.
  - Pixel footprint: 39.5 µm across the tilt and 49.2 µm along it at the plate center, 33–66 µm over the blanks.
  - At f/4 the depth of field normal to the plate is ±10.5 mm with a **1.7° Scheimpflug wedge**. MK-20c's box wedge is
    2.96°, cut for the 16 mm lens.
  - The 12 mm lens does not fit the plate (102 % of the frame's width). The 6 mm fills only 50 × 34 % of the frame.
  - `camera_geometry("FT-1")` gives the same numbers.

## CAD parameters this note proposed, and what the CAD took

| Parameter | First run (b8fafd4) | Proposed | Why | In the CAD now |
|---|---|---|---|---|
| `P['win_t3']['cs_id']` and `cs_c`, the holder's opening | Ø88 at (0, −4.5) | Ø92 at (0, −3.0) | 0.26 → 2.89 mm at k 0.58. Ø92 at the drawn center gives 2.26 mm. The Ø101.6 slide keeps a ledge of 4.8 mm if it moves with the opening, 3.3 mm if only the opening moves | taken (`1d1b944`) |
| `P['win_t3']['spigot']`, the beam tube's joints | Ø84 spigots inside the Ø88 bore | the tube's ends sit in sockets, so the bore stays Ø88 end to end | the lower spigot clips by 0.05 mm | the fab's redraw instead (`d82410f`): the flange's own Ø91 × Ø88 spigot (`spigot_lo`) in a counterbore in the half-shells (`tube_cb`), the flange bored Ø88 about the tube (`flange_ir`), the collar's spigot and floor ring Ø80 (`collar_ir`): +2.21, +3.12 and +11.1 mm |
| `P['win_t3']['tube_c']`, with the lens collar's floor hole | (0, −13) | (0, −10) | with the sockets, the tube's lower end 1.95 → 3.5 mm. The collar end keeps 15 mm | taken (`1d1b944`) |
| `P['lens_wd']`, `P['lens_ffl']` for the box states | 299.5, 348.1 | 298.1, 346.7 (FT-1V keeps 299.5, 348.1) | 6.1 mm of glass shifts the focus 1.89 mm, not 3.27 | taken: `P['lens_wd_box']` 298.09, `P['lens_ffl_box']` 346.69 (kept for the 1.0 mm slide: `P['glass_head_box']` 6.1) |
| `beam_rect`, `beam_need_r` | w + 0.1 mm, pivot 392.9, no glass | 2w, both pivot ends (296 and 439), heights through the glass at t/n | they report the holder at +3.4 mm where it has +0.26 | 2w (`P['beam_clip_w']`) and the slide's and window's glass at t/n; `ft_checks.py` runs it at the CAD's pivot, 296 and 439 |
| MK-20c, the box's Scheimpflug wedge | 2.96° (16 mm lens) | 1.7° (8 mm lens, `P['cam_f_t3']`) | the wedge angle is atan(m tan tilt) | taken: MK-20 lists a 1.7° wedge for the 8 mm lens |

Not CAD, for `control/`:
- The RTC4 list mode (§6).
- The X-LSM150B's parks at x = −64 / 76.5.
- `Scan.y_offset_mm` = −30, as R3.4 said.

## 1. Field

| | Three blanks | Whole plate (bound) |
|---|---|---|
| Distance from the lens axis | 16.0–80.2 mm | 13.0–85.0 mm |
| x, y from the axis | \|x\| ≤ 52; y 16–61 | \|x\| ≤ 56; y 13–64 |
| Galvo 1 (x): angle, margin of ±0.26 rad | 0.204 rad; 0.056 rad = 14.1 mm at the bed | 0.220; 0.040 rad = 10.1 mm |
| Galvo 2 (y): angle, margin of ±0.40 rad | 0.240 rad; 0.160 rad = 40.8 mm | 0.252; 0.148 rad = 37.8 mm |
| Largest mechanical angle | 6.9° | 7.2° |
| LINOS flat field ±78.5 mm an axis: margin x / y | 26.5 / 17.5 mm | 22.5 / 14.5 mm |
| R3.1's 16 mm keep-off: margin | 0.0 mm | −3.0 mm (the plate's front 3 mm) |

- **The LINOS limit is per axis.** The datasheet gives ±θ_x,y = 17.7° and a 157 × 157 mm field. The blanks' far corner
  is 80.2 mm from the axis, which is 0.315 rad radially, more than 0.309 rad. It is still inside the square field.
  README R3.1's "lens ±0.309 rad" is the per-axis figure.
- The 5 mm-thick window and 1.0 mm slide shift the far corner sideways by 0.34 mm (k 0.58) to 0.52 mm (k 0.86).
  Burning the correction grid through the stack removes this, as §1.2 says.
- Their tangential focus at the far corner is 0.11–0.24 mm further than on the axis. That is 0.06 z_R at most.

## 2. Apertures

![The T3 bed with the beam's footprint at the tightest opening, and every opening's margin](../img/ft1t3-field.png)

*Left: the plate and the three blanks; the lens axis with its 16 mm keep-off; the tightest opening, the window flange's
Ø88 bore about the tube's center (0, −10); and the scanned beam's footprint at the flange's lower face (z 157.5),
counted to 2w, at k 0.58 (blue) and 0.86 (orange). Right: each opening's margin a side over the three blanks at each
k, and the whole plate at k 0.58 (hollow). Both on the final stack (6b02246).*

Margin a side, mm, beam to 2w. "Needed" is the diameter the beam's envelope needs about the drawn center (k 0.58),
with the beam's own 2w included. "Best center" is the y that would minimize it.

The final stack (6b02246):

| Opening (z, mm) | Drawn | Needed | Blanks, k 0.58 / 0.86 | Whole plate, k 0.58 | Best center y: needed Ø, margin |
|---|---|---:|---:|---:|---|
| Cover-slide holder, under the slide (125.5–130.0) | Ø92 at (0, −3.0) | 86.2 | +2.89 / +8.71 | −0.60 | −2.5: 85.8, +3.08 |
| Cover-slide holder, over the slide (131.0–142.1) | Ø92 at (0, −3.0) | 84.7 | +3.64 / +9.24 | +0.22 | −3.0: 84.7, +3.64 |
| Inner clamp ring (142.1–148.1) | Ø90 at (0, −6.5) | 84.4 | +2.79 / +11.18 | −0.55 | −3.9: 82.3, +3.85 |
| Door bore (148.1–150.0) | Ø94 | 82.6 | +5.68 / +13.81 | +2.42 | −4.5: 81.0, +6.52 |
| Window ring ledge (150.0–152.0) | Ø90 | 82.1 | +3.96 / +12.01 | +0.72 | −4.6: 80.6, +4.72 |
| Window clear aperture (152.0–157.0) | Ø90 | 81.5 | +4.26 / +12.21 | +1.04 | −4.8: 80.1, +4.95 |
| **Window retaining flange, bored about the tube (157.5–163.5)** | Ø88 at (0, −10) | 83.6 | **+2.21** / +13.35 | −0.99 | −5.2: 79.2, +4.37 |
| Flange's spigot, in the tube's counterbore (163.5–166.5) | Ø88 at (0, −10) | 81.8 | +3.13 / +14.02 | −0.01 | −5.7: 77.9, +5.04 |
| Beam tube (166.5–285.1) | Ø88 at (0, −10) | 80.8 | +3.58 / +14.34 | +0.48 | −6.0: 77.3, +5.36 |
| Lens collar's spigot (285.1–288.1) | Ø80 at (0, −10) | 57.8 | +11.09 / +14.82 | +9.32 | |
| Lens collar's floor ring (288.1–294.1) | Ø80 at (0, −10) | 57.5 | +11.24 / +14.44 | +9.51 | |
| Lens exit (298.1; CAD estimate) | Ø70 on the lens axis | 63.7 | +3.15 / +29.07 | +1.56 | |

As first drawn (b8fafd4; `apertures_first_drawn` in the JSON), the holder's lower lip had +0.26, the tube's Ø84 lower
spigot at (0, −13) −0.05, and the Ø90 flange about the window (its bore then an estimate) +4.76. The others were as
above, except the tube (+2.42) and the collar's Ø84 spigot and Ø88 floor hole (+14.80 and +16.99).
`ft_checks.py`'s aperture check, the CAD's helper over the pivot range, gives the flange's lower face +2.09.

- **k 0.58 sets every margin.** At the low k the pivot is 439 mm up, so the scanned cone is still wide at the stack.
- **The whole-plate column is a bound.** Only the blanks are scanned. The beam clears every opening and the keep-off
  over 99.2 % of the plate (97.9 % as first drawn), including:
  - the back margin strip (y 31–34) for x within ±55.6;
  - both end strips (|x| 52–56) for y −16.9 to 33.9.

  Focus ladders and reference crosses can go anywhere in those strips, but not on the front 3 mm.
- **Correction (Dec 19 rubber-duck, `shop/rubber-duck-dec18.md` §2, `shop/duck/window_cone.py`): this section gives
  both galvos one k.** The hurrySCAN 25's X mirror sits 29.88 mm further up the beam than its Y mirror, so with each
  galvo pivoting on its own mirror (as `beamline.py` does) k1 = k2 − 29.88/254.4 = k2 − 0.117, on the blanks' long
  axis. Traced that way, MK-02b's bore sets the blanks' margin: −1.78 mm at k2 0.58, −0.84 at 0.60, 0 at 0.618,
  +4.72 at 0.72. The whole plate clears only from k2 0.727. Until k is measured along both galvos (§6's crosses,
  along x as well as y), keep focus ladders and reference crosses inside the blanks' outline, not in the strips.
- **PR 339's needs (holder Ø85, window Ø80, tube Ø77) agree with the best-centered column here** (85.8, 80.1, 77.3).
  Neither includes a margin.
- **What the alternatives gave on the stack as first drawn** (worst margin over the blanks, k 0.58). The CAD took the
  holder's Ø92 at y −3.0 and the tube at y −10, with the flange's own Ø88 spigot in place of sockets:

  | Change | Openings it moves | Worst margin |
  |---|---|---:|
  | Holder Ø88 moved to y −2.5 | holder | +1.08 |
  | Holder opened to Ø92 at the drawn center, y −4.5 | holder | +2.26 |
  | **Holder opened to Ø92 at y −3.0** | holder | **+2.89** |
  | Tube and both spigots moved to y −10, spigots Ø84 | tube, lower spigot, collar | +1.50 |
  | Tube and both spigots moved to y −9, spigots Ø84 | same | +1.98 |
  | Tube at y −13, spigots opened to Ø88 (sockets outside the bore) | lower spigot | +1.95 |
  | **Tube and sockets at y −10, bore Ø88 throughout** | tube, lower end, collar | **+3.50** (tube +3.96, collar +15.2) |

  Moving the tube to y −9 would also need the collar's floor ring enlarged, so y −10 is the proposal.
- **Low parts.** The beam clears the slot nozzle's exit by 9.0 mm, the collector's face by 9.9 mm and the hopper at
  its right park (x 76.5) by 9.4 mm.

## 3. Focus shift and the lens's working distance

The paraxial shift of a plate is t(1 − 1/n) = 0.310 t at 1070 nm.

| Stack | Glass | Shift | Lens WD (296.2 + shift) | FFL |
|---|---|---:|---:|---:|
| Box, Ø100 stack: window 5.0 + slide 1.0 mm | 6.0 mm | **1.861 mm** | **298.1 mm** | **346.7 mm** |
| as first drawn, with a 1.1 mm slide (the CAD's head height, `P['glass_head_box']`) | 6.1 mm | 1.892 mm | 298.1 mm | 346.7 mm |
| window only | 5.0 mm | 1.551 mm | 297.8 mm | 346.4 mm |
| FT-1V (cube) keeps the Ø50.8 × 9.53 window and slide | 10.53 mm | 3.266 mm | 299.5 mm | 348.1 mm |

At the blanks' far corner the stack's tangential focus is 1.97 mm (k 0.58) to 2.10 mm (k 0.86) and the sagittal
1.90–1.94 mm. The extra 0.04–0.24 mm is within the ±1.24 mm depth for ≤ 5 % spot growth.

## 4. Back-reflection and ghosts

### 4.1 Coatings and what each face sends back at 400 W

| Face (z, mm) | Coating, R a face | Reflected | Into the core, on the lens axis (bound) | Ghost focus, z |
|---|---|---:|---:|---|
| Slide, lower / upper (130.0 / 131.0) | uncoated fused silica, 3.37 % | 13.5 W | 12.0 / 11.9 mW | 261.9 / 263.2 |
| | V-coat 1064 nm, 0.25 % (as §1.5) | 1.0 W | 0.89 / 0.88 mW | |
| | NIR II, 1.0 % | 4.0 W | 3.6 / 3.5 mW | |
| Window #29-606, lower / upper (152.0 / 157.0) | NIR II, 1.0 % (taken at 1070 nm) | 4.0 W | 2.6 / 2.5 mW | 305.3 / 312.2 |
| | as before: V-coat, 0.25 % | 1.0 W | 0.65 / 0.62 mW | |

| Stack transmission (4 faces) | |
|---|---:|
| Ø50.8 stack, V-coat on all four faces (before) | 0.990 |
| **Ø100 NIR II window + V-coated slide** | **0.975** |
| Ø100 NIR II window + NIR II slide | 0.961 |
| Ø100 NIR II window + uncoated slide | 0.915 |

- **The NIR II figure is taken as given.** The brief has R ≤ 1.0 % a face at 1064 nm; Edmund's page was not re-read
  for this note. NIR II is a broadband coat, so this note takes 1.0 % at 1070 nm too. A V-coat for 1064 nm would make
  the window's ghosts 4 times weaker.
- **The on-axis column is §1.5's bound.** A face at air-equivalent height h returns a beam whose waist is 2h out of
  place, η0 = 1/(1 + (h/z_R)²). §4.2 shows why none of it reaches the core from the blanks.

### 4.2 Into the core: the tilt of an off-axis return

§1.5 counted only the defocus of a face's return. Off the lens axis, a plane face also mirrors the chief ray. The
incoming chief ray meets the face at u = k r / F from the vertical. Its reflection leaves at −u, so it comes back
tilted 2u against the reversed outgoing beam, which is the mode that would couple into the fiber.

Write the two beams at the face, where their axes cross:
- the reversed outgoing beam has q1 = h′ + i z_R, with its waist h′ = h / cos u behind;
- the return has q2 = −h′ + i z_R, with its waist h′ ahead;
- the relative tilt is α = 2u.

Because q2* = −q1, the overlap in the plane of the tilt is

  ∫ exp(−ik x²/(2q1) + ik x²/(2q2*) − ikαx) dx = ∫ exp(−ik x²/q1 − ikαx) dx ∝ exp(i k α² q1 / 4).

Its squared modulus is exp(−k α² z_R / 2) = exp(−(α/θ0)²), with θ0 = λ/(π w0) for an ideal Gaussian. This note uses
the real beam's θ0 = w0/z_R = 9.8 mrad (M² 1.1). That is slightly larger, so it errs toward more coupling. h′
appears only in the phase and in the prefactor, which with the other transverse direction is §1.5's 1/(1 + (h/z_R)²).
So

  **η = η0(h) · exp(−(2 u z_R / w0)²)**, u = k r / F.

The tilt factor does not depend on which face it is:

| Field point from the lens axis | k 0.58 | k 0.86 |
|---|---:|---:|
| 16 mm (the blanks' nearest) | 1.2 × 10⁻²⁴ | 2.4 × 10⁻⁵³ |
| 13 mm (the plate's front edge) | 1.6 × 10⁻¹⁶ | 1.8 × 10⁻³⁵ |

- **How close to the axis a ghost would have to start.** Take the worst faces: the uncoated slide (12 mW on the axis)
  and the NIR II window (2.6 mW). They fall below 1 µW in the core beyond 6.6 and 6.0 mm from the axis, at k 0.58.
- **For the plate itself the factor is not new.** At h = 0, η0 = 1, and the factor is §1.5's walk-off overlap
  exp(−(Δ/(D/2))²) with Δ = 2kr. A tilt α at the focus is a shift Fα in the collimated beam, and F θ0 = 2.5 mm = D/2.
  What is new is applying it to the faces: §1.5 gave only their on-axis value.

### 4.3 Where the ghosts go

A face at h returns its ghost along the mirrored chief ray. At the scan mirrors the ghost is displaced
Δ = 2kr(1 − kh/F) from the input axis: 0.76–0.96 mm per mm of field radius, so 12.0–15.4 mm from the blanks' nearest
point. The ghost cast below follows the chief ray from every point of the three blanks (1 mm grid) up through the
openings in order, and reports what stops it first.

| First thing the ghost meets (share of the blanks' area) | Slide faces, k 0.58 / 0.86 | Window faces, k 0.58 / 0.86 |
|---|---|---|
| Beam tube's Ø88 bore | 34 / 40–41 % | 21–23 / 17–20 % |
| Lens's nose or collar, outside its Ø70 exit | 35–36 / 32.5 % | 44–46 / 46–48 % |
| Back into the lens, inside its Ø70 exit | 14.5 / 13–14 % | 19–20 / 20–21 % |
| Lens collar's Ø80 spigot and floor ring | 13.6–13.7 / 13.5–14.1 % | 12.9–13.0 / 13.9–14.3 % |
| Window flange's Ø88 bore and its spigot | 2.3–2.5 / 0 % | 0 / 0 % |
| Touches the scan mirrors (25 mm; only from within 18.6 mm of the axis) | 0.5 / 0 % | 0.7–0.8 / 0 % |
| Reaches the head's entrance (Ø18) or the input turret (Ø16), CAD estimates | 0 | 0 |

On the final stack. As first drawn, the collar's wider Ø84 spigot took about 6 %, and more reached the tube's bore and
the lens's nose (window faces: 47–52 % on the nose).

- **Which field points matter.**
  - Ghosts from points nearer than 10–14 mm to the axis would pass the head's entrance.
  - Ghosts from points nearer than 6–6.6 mm would also put ≥ 1 µW into the core.
  - The blanks start at 16 mm, so neither happens.
- **Ghosts focus as sharply as the beam.** A plane face keeps the beam's q, so each ghost comes to the main beam's own
  76 µm spot. The focus is directly above its field point, h further up from the face.
  - **The slide's ghosts focus at z ≈ 262, inside the beam tube.** For field points about 44 mm from the tube's axis,
    the focus lands on the tube's wall. At focus the peak, normal to the ghost, is 44 kW/cm² per watt of ghost:
    590 kW/cm² from an uncoated slide's 13.5 W, 44 kW/cm² from a V-coated slide's 1 W. The wall meets the ghost at
    grazing incidence, so it sees several times less. Where these ghosts reach the lens's nose (z 294–298) they are
    0.34–0.36 mm in radius, which is 7 kW/cm² uncoated.
  - **The window's ghosts focus at z 305 and 312**, 7.2 and 14.1 mm above the lens's exit plane. The share that misses
    the Ø70 exit meets the nose at 81 and 144 µm radius. With the NIR II coat's 4 W that is 39 and 12 kW/cm² at 400 W,
    and 25 and 8 kW/cm² at 255 W. The ghost moves with the beam at about 1.25 m/s, which gives about 3 J/cm² a pass
    from the lower face. That may mark the finish of the lens's nose over many layers. Look at it after the first
    full-power build.
  - The share that enters the lens focuses inside it, as the old stack's did. It comes out ≥ 12 mm off the input
    axis at the mirrors.
- **The plate's own specular return** (a polished plate, R 0.9, 342 W, as in R3.1):

  | Field point from the axis | k | Δ at the mirrors | Mirror edge | On the mirrors / past the entrance / in the core |
  |---|---|---:|---:|---|
  | 16 mm, the blanks' front edge | 0.58 | 18.6 mm | +1.1 mm | 0.17 mW / 0 / 0 |
  | | 0.86 | 27.5 mm | +10.0 mm | 0 |
  | 13 mm, the plate's front edge (not scanned) | 0.58 | 15.1 mm | −2.4 mm | 6.0 W / 0.15 mW / 0 |
  | | 0.86 | 22.4 mm | +4.9 mm | 0 |
  | 80.2 mm, the blanks' far corner | either | 93–138 mm | | 0 |

  The T3 layout meets R3.1's rule (scan nothing nearer than 16 mm to the lens axis) with nothing to spare. Don't put
  focus ladders or crosses on the plate's front 3 mm.

### 4.4 The slide: V-coated

| Slide | Power lost | Ghosts at 400 W (two faces) | At a ghost's focus | Coating's lens while scanning, 400 W |
|---|---:|---:|---:|---:|
| Uncoated fused silica | 6.6 % (17 W of 255 W) | 27 W | 590 kW/cm² | none: bulk only, 0.0002 mm |
| V-coated, 1064 nm, 0.25 % a face | 0.5 % | 2 W | 44 kW/cm² | ≤ 0.20 mm (0.1 % a face, bound) |
| NIR II, 1.0 % a face | 2.0 % | 8 W | 175 kW/cm² | ≤ 0.20 mm |

- **Use a V-coated slide.** An uncoated one would have to be allowed for in two ways:
  - set the power 6.6 % higher than through a V-coated slide, or measure the power at the plate through the slide;
  - accept 13.5 W ghosts focusing in the beam tube.
- The slide is a consumable either way. Once soot is on it, the soot's absorption (1–2 %) outweighs any coating's.

## 5. Thermal lens of the Ø100 window

Method: `optics.py`'s, the same as README §1.4.
- **Parked beam:** an r-z solve of the 5 mm disc with its rim held at the mount temperature at r = 50 mm.
- **Scanning:** the 2D thin-plate transient along layer 1's time-stamped scan path. It runs two layer periods (scan,
  then the T3 recoat), and the beam is centered on the window's (0, −6.5) and on the slide's (0, −4.5).
- **Absorption:**
  - Corning 7980 bulk: 20 ppm/cm.
  - NIR II coat: 200 ppm a face (plausible, an estimate) and 0.1 % a face (bound, as §1.4).

The scan runs at 255 W. "At 400 W" scales the result, since the model is linear in the power.

| Element, absorption | Absorbed | Parked beam at 400 W: ΔT, Δz (× z_R) | Scanning, transient max: at 255 W / at 400 W (× z_R) | ΔT max while scanning, 255 W |
|---|---:|---|---|---:|
| Window, 200 ppm a face | 0.041 % | 12 K, 1.89 mm (0.49) | 0.033 / 0.052 mm (0.013) | 1.2 K |
| Window, 0.1 % a face | 0.20 % | 60 K, 8.84 mm (2.28) | 0.162 / 0.255 mm (0.066) | 5.8 K |
| Slide, uncoated (bulk only) | 2.2 ppm | | 0.0001 / 0.0002 mm | 0.01 K |
| Slide, V-coat, 0.1 % a face (bound) | 0.20 % | | 0.126 / 0.198 mm (0.051) | 8.9 K |
| Slide, 1 % soot | 1 % | | 0.63 / 0.99 mm (0.25) | 44 K |
| Slide, 2 % soot | 2 % | | 1.26 / 1.98 mm (0.51) | 89 K |

- **The window's lens is negligible while scanning.** The parked rows are bounds, as in §1.4: they need the beam held
  still for longer than ~0.5 s at full power.
- **The layer period is now 38.8 s, not round 2's 6.5 s,** so the layer-averaged part of the lens is small. The peak
  comes while a bar is hatched.
- **A 2 %-sooted slide gives 2.0 mm at 400 W,** against R3.1's 2.4 mm for the Ø40 plate's coupons. Round 2's rule
  stands: change the slide when it looks gray.

## 6. Build time, heat input and the RTC4 lists

Inputs:
- Three bars of 104 × 13 mm, 11 mm tall including the 3 mm base. That is 366 layers of 30 µm and 4,056 mm² a layer.
- Round 2's starting set:
  - hatch: 255 W, 1.25 m/s, 0.10 mm, with the 67° rotation skipping ±30° of Y;
  - contour: 150 W at 0.8 m/s.
- Bars are scanned downstream first (+Y to −Y), each layer starting and ending on the lens axis.
- The list time is `scan_program.layer_time`, which models the RTC4's 10 µs clock, the delays and the variable jump
  delay. `rtc4_list`'s dry run of layer 1 agrees to 0.1 ms.

**The recoat, with the X-LSM150B-E03** (152.4 mm travel, 104 mm/s published): the hopper runs between its parks at
x = −64 and 76.5, a 140.5 mm stroke with 11.9 mm of travel to spare.

| Recoat | Return | Spread | Plate step + host | Total |
|---|---:|---:|---:|---:|
| 1000 mm/s², spreading at 40 mm/s | 1.45 s | 3.55 s | 0.12 + 0.5 s | **5.63 s** |
| 250 mm/s², 40 mm/s | 1.77 s | 3.67 s | 0.62 s | 6.06 s |
| 1000 mm/s², 10 mm/s (Heriot-Watt) | 1.45 s | 14.06 s | 0.62 s | 16.14 s |
| 250 mm/s², 10 mm/s | 1.77 s | 14.09 s | 0.62 s | 16.48 s |

**A layer:**
- List: 34.3 s on average (33.1–35.2 s). Laser on: 33.0 s (32.7–33.3 s). Energy: 8.32 kJ (8.23–8.40 kJ).
- Period without a dwell: 39.9 s, with the laser on 83 % of it (PR 339: 80 %).
- The whole build is 3.05 MJ of laser energy.

| Hatch angle from x (layer) | List | Laser on | Energy | Vectors | RTC4 commands |
|---|---:|---:|---:|---:|---:|
| 0° (1) | 33.15 s | 32.84 s | 8.28 kJ | 396 | 805 |
| 15° (71) | 33.76 s | 32.84 s | 8.28 kJ | 1,188 | 2,389 |
| 30° (22) | 34.37 s | 33.02 s | 8.33 kJ | 1,899 | 3,811 |
| 45° (92) | 34.90 s | 33.18 s | 8.37 kJ | 2,484 | 4,981 |
| 60° (41) | 35.23 s | 33.29 s | 8.40 kJ | 2,898 | 5,809 |

**Build time for 11 mm (366 layers):**

| | Spreading at 40 mm/s | at 10 mm/s |
|---|---:|---:|
| 1000 mm/s² | **4.06 h** | 5.13 h |
| 250 mm/s² | 4.10 h | 5.16 h |

**With R3.3's dwell**, each layer takes max(list + recoat, A E / P_allowed). That gives 11 mm in hours (1000 mm/s²,
40 mm/s):

| P_allowed (mean absorbed power the bed holds within its band) | A 0.3 | A 0.45 | A 0.6 |
|---|---:|---:|---:|
| 14.0 W (the Ø40 bed, block at the set point) | 18.1 | 27.2 | 36.3 |
| 26.7 W (the Ø40 bed, block 20 K below) | 9.5 | 14.3 | 19.0 |
| 50 W | 5.1 | 7.6 | 10.2 |
| 75 W | 4.06 | 5.1 | 6.8 |
| 100 W | 4.06 | 4.06 | 5.1 |
| 150 W | 4.06 | 4.06 | 4.06 |

The 4.1 h holds only if the T3 bed can carry away the whole layer's heat: 63 / 94 / 125 W absorbed on average at
A 0.3 / 0.45 / 0.6. That number is the thermal worker's to give.

**Heat input for the thermal worker:** [`heat_input_t3.csv`](heat_input_t3.csv) has one row a layer. The columns are:
- start time;
- list time;
- laser energy;
- the power averaged over the layer's period (recoat 5.63 s, no dwell);
- laser-on time;
- period;
- hatch angle;
- RTC4 commands.

On average that is 8.32 kJ and 209 W a layer: 63 / 94 / 125 W absorbed at A 0.3 / 0.45 / 0.6. If a dwell is added,
divide by the longer period.

**RTC4 changes:**
- **List memory.**
  - A layer needs 805–5,809 commands, 3,655 on average, and 169 of the 366 layers need more than 4,000. R3.2's "one
    4,000-command list a layer" no longer holds.
  - The angle sets the count. Hatch lines across a 13 mm bar at 45–60° are about 15–18 mm long, and there are
    2,500–2,900 of them.
  - Either configure the RTC4 for one 8,000-entry list and load each layer while the recoat runs, or split each layer
    at ≤ 4,000 commands and alternate the two lists (`auto_change`, `get_list_space`).
  - `control/ftctl/hw/rtc4.py`'s `load_layer` assumes one list a layer.
- **Field.** The far corner is 52 / 61 mm from the axis: 19,200 / 22,500 bits at 368.6 bits/mm, inside ±32,767.
- **Recoat.** The parks become x = −64 / 76.5 with the X-LSM150B, replacing v2's −31.1 / 35.5.

## 7. Layer camera

The port is at (−95, −50) on the box's door (z 150.0), aimed at the plate center (0, 8.5, 0). The sensor is the Pi
HQ camera's IMX477: 4056 × 3040 px of 1.55 µm, 6.29 × 4.71 mm. The entrance pupil is taken 25 mm behind the port, as
`ft_model.camera_geometry` does (estimate).
- Line of sight: 36.6° off vertical, 212 mm from the pupil to the plate center.
- The plate's corners and the blanks lie 175.5–248.4 mm from the pupil along the camera's axis.
- Pixel footprints come from the projection's Jacobian.

| Lens | m | Field at the plate center | µm/px at the center, across / along the tilt | over the blanks | Plate fills the frame | Scheimpflug wedge | DOF normal to the plate with the wedge, f/4 / f/5.6 |
|---|---:|---|---|---|---|---:|---|
| 6 mm | 0.029 | 216 × 162 mm | 53 / 66 | 45–89 | 50 × 34 % | 1.24° | ±18.8 / ±26.5 mm |
| **8 mm** | **0.039** | **160 × 120 mm** | **39.5 / 49.2** | **33–66** | **67 × 46 %, 545 px spare** | **1.67°** | **±10.5 / ±14.7 mm** |
| 12 mm | 0.060 | 105 × 79 mm | 26 / 32 | 22–43 | 102 × 70 %: does not fit | 2.56° | ±4.5 / ±6.4 mm |
| 16 mm | 0.082 | 77 × 58 mm | 19 / 24 | 16–32 | 139 × 95 %: does not fit | 3.47° | ±2.5 / ±3.5 mm |

- **Use the 8 mm lens.** The 12 mm lens would be sharper, but it loses the plate's ends.
- **Keep a wedge.** The depth of field is counted to 2 px of blur.
  - Without a wedge, the 8 mm lens needs f/21 to hold the whole plate in focus (175–248 mm along the axis). Its Airy
    disk is then 28 µm, 18 px.
  - With the lens tilted 1.67° (atan(m tan 36.6°)), the plane of focus lies on the plate. f/4 then gives ±10.5 mm
    about it, ample for a flat layer, with a 5.4 µm Airy disk (3.5 px).
  - MK-20c's box wedge is cut at 2.96° for the 16 mm lens. A 1.7° wedge replaces it on T3.
- **The port is big enough.** The sight lines from the plate's corners cross the port window within 7.3 mm of its
  center. The 8 mm lens at f/4 needs 8.3 mm of the 1-inch window's ~11.4 mm clear radius (estimate).
- **`camera_geometry("FT-1")` agrees.** It uses the T3 port and the 8 mm lens and gives tilt 36.6°, 212 mm, m 0.0392,
  39.5 / 49.2 µm/px, 160 × 120 mm and a 1.67° wedge. It reports the center's footprint only: over the blanks it runs
  from 33 µm (the near corner, across) to 66 µm (the far corner, along).

## 8. Not done, and what is uncertain

- **The openings are the parameters' circles,** placed as `build('FT-1')` draws them (§2). There are no OpenCascade
  distances to the real parts as in R3.1. `ft_checks.py` checks the same openings with the CAD's helper, and its beam
  check finds no part in the beam. The lens's exit (Ø70) is an estimate.
- **k, the head's mirror heights, its entrance (Ø18) and turret (Ø16) are estimates,** as in R3.4. The k range sets
  every margin in §2, so measure k at S2 (a focus ladder at two heights, burned in the closed box).
- **The NIR II reflectance is the brief's ≤ 1.0 % at 1064 nm,** taken as the same at 1070 nm and not re-read on
  Edmund's site. The coat's absorption (200 ppm a face) is an estimate; 0.1 % is the bound.
- **Ghosts use a thin-lens model** of the LINOS lens to follow them past its exit. Their focus heights and spot sizes
  before the lens are exact for a plane face. Their irradiance on the lens's nose assumes the nose is at the Ø70 exit's
  plane.
- **The specular-return analysis assumes a flat, polished plate,** as in R3.1. The diffuse return from powder was not
  modeled.
- **The build time assumes no dwell.** The T3 bed's allowed heat input decides the real time. The list times have not
  been run on a card.
- **The camera assumes a thin lens.** The DOF uses a 2 px circle of confusion. The 8 mm lens's distortion and
  vignetting are not modeled.
