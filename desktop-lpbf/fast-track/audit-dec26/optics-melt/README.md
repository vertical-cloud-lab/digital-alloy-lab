# FT-1 audit, Dec 26 (3 of 8): laser, optics and melting

Asked in [issue 662](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/662): will the used 400 W fiber
laser, the hurrySCAN 25, the f = 254 mm f-theta lens, the window stack and the beam dump make three dense sub-size
tensile bars, and what in this part of FT-1 could damage the laser or the head, hurt someone or cost a week?

- **Audited:** PR 294's head `499a3a4` (`desktop-lpbf/fast-track/`), with PR 508 `c7437d4` (commissioning), PR 562
  `85ab455` (build modules) and PR 653 `43c39a4` (scan controller) where they change this topic. All four heads were
  at the commits the request lists.
- **This file was written cold,** before I opened the earlier reviews (`shop/rubber-duck-dec18.md`,
  `assumptions-audit/`, `ablation/`, `study-rev-a1/review/system/`). Section 6 compares with them afterwards. Design
  files that already carry an earlier review's outcome (for example `shop/jan4-changes/optics.csv`) count as the
  design here.
- **Nothing was measured on hardware.** The laser, head and stage were due the day this was written. Every number
  below is calculated or simulated by the scripts in this folder, read from a file at a named commit, or read from a
  maker's data sheet. Each finding says which.
- **Report only.** No design file, order or other PR was changed.

## 1. Findings

Ratings: **must-fix** could hurt someone, damage the laser or head, or stop the machine working. **Should-fix** would
cost about a week or about $500. The rest is **later**.

| # | Rating | What goes wrong | Smallest fix | Who, by when |
|---|---|---|---|---|
| F1 | **must-fix** | The used head's input turret holds a lens of unknown focal length, between the collimator and the galvo mirrors. The plan's only word on it is "set to infinity". A lens that once collimated a bare fiber's cone would focus the IPG collimator's 5 mm beam inside the head | Before anything above the guide laser: look into the turret and take the lens cell out (or measure it). Pass mark with the guide beam: about 5 mm across at the head's exit and still about 5 mm one meter on | Whoever unpacks the head; before S1's alignment, and written into the arrival checks now |
| F2 | **should-fix** | The supervisor's default back-reflection rule cuts each hatch line at the point nearest the lens axis and runs both halves toward it. On the T3 flat bars that puts 6,000 to 14,000 pairs of vector ends, with no overlap and no sky writing, inside each machined gauge section. As planned there are none | Overlap the halves and stagger the cut, or stop cutting inside a part; then prove a seam on a coupon before any tensile build | `ftctl` owner; before the first tensile build (late January). It touches no order |
| F3 | **should-fix** | The first-light focus ladder steps the plate ±1 mm. The beam's Rayleigh range is 3.88 mm, so the spot changes 3 % across the whole ladder: it cannot find the focus. No commissioning check has a focus pass mark or a hot-against-cold focus test | Ladder from −8 to +8 mm in 1 mm steps (or one line on a plate tilted 10°); pass mark ±1 mm; repeat after 5 min of hatching at 255 W | Commissioning (PR 508) owner; before S2 |
| F4 | **should-fix** | The f-theta lens's own heating is not in the fast-track plan. Its glass and CW rating are not published. For crown glass my model gives 0.3 to 1.5 Rayleigh ranges of focus shift while hatching at 255 W, astigmatic and changing within a layer, and 6 to 20 mm for a beam parked at 400 W | Measure it: F3's hot-against-cold ladder at S2. Keep ±8 mm of head height adjustment in the mount and beam tube. Buy nothing until it is measured | Commissioning owner at S2; the frame and beam-tube owner before machining (Jan 4-6) |
| F5 | **should-fix** | The S2 power ladder on PR 508 scans a Ø10 mm circle "on the absorbing cone" of the EKSMA dump. The dump bought is Kentek's flat-target TRAP-IT behind a Ø6 mm diverging lens. The circle misses the lens's 5.4 mm clear aperture altogether; without the lens it puts about 3 times Kentek's limit on the target. With the lens and a parked beam the peak is at the limit (144 to 150 of "under 150" W/cm²) with no margin for a focus that is off | Run the ladder on a Ø1 mm circle at 100 mm/s or more through the lens; put the target 155 mm below the lens (120 W/cm²); check the spot on thermal paper at 20 W or less first | Commissioning owner; by the Dec 30 decision on how S2 runs |
| F6 | later (cheap) | A 255 W command puts 221 to 229 W on the powder (235 to 244 W with V-coated slides): the power table is taken with the window and slide out, the slides bought are uncoated (6.8 % reflected) and the lens passes 96 % or more | Measure the stack's transmission once (PR 508's check 13) and command power divided by it | Recipe owner; before the first coupons |
| F7 | later | At the far corners of bar 3 the beam grazes the window flange's Ø88 bore. With k from the data sheet (0.58 along y, 0.46 along x) 0.4 to 1.2 W is clipped there. If k is 0.03 lower it is 37 W | Measure k along x and y at S2 before any T3 build; nothing to machine now | Commissioning owner; before T3 (February) |
| F8 | later | The window's lower-face ghost comes to a focus 4 mm inside the lens's last surface, over half of bar 1, and stays in one place when the beam is parked for PR 508's check 13. With the NIR II coat it is 28 to 131 kW/cm²; with the uncoated alternate window it is 380 to 600 | Never run above about 100 W with the uncoated alternate (#17-561); look at the lens's protective glass after the first full-power hour | Whoever orders on Jan 4; operator |
| F9 | later | Starting set: I found no reason to change it. My own Eagar-Tsai model reproduces the design's pool (177 µm wide, 83 µm deep, lack-of-fusion sum 0.45). The margin is thin only when F4 and F6 add up on a cold plate | Keep the coupon matrix; add one coupon at 0.9 times power | Recipe owner |
| F10 | **should-fix** | The 1° head tilt that the README proposes for FT-0 (and the Jan 4 list buys an angle gauge for) is not in the CAD. Turned about the bed, the lens exit moves 5.2 mm toward the nozzle. The beam tube and lens collar are drawn for a level head, with 3 mm spigots, 0.5 mm of radial play and 2.2 to 3.6 mm of beam margin | Decide before MK-09 and MK-10 are cut: either leave the head level for FT-1 and say so, or draw the tilt in | Sterling and the CAD owner; before machining (Jan 4-6) |
| F11 | later | The contour (150 W, 0.8 m/s) is at the lack-of-fusion edge once F6 is counted: 130 W on the powder is 1,710 W/mm of beam diameter against a published floor of 2,000 for AlSi10Mg. It is machined off the tensile bars, but it can read as open porosity on the Archimedes coupons | Add a 200 W contour to the coupon matrix | Recipe owner; first coupons |

No finding in this topic stops the Jan 4 orders. F1 is a step to add before first light. F10 (the tilt) and F4's
head-height range are the two items that touch machining.

## 2. Each finding

### F1. The lens in the used head's input turret (must-fix)

- **Place:** `fast-track/README.md` (499a3a4) lines 695-698, the seller's description: the head comes with "an
  adjustable focusing input lens, a goniometer-adjustable input mirror and a water-cooled entrance aperture".
  `cad/vendor/laser-optics/FIDELITY.md` row "hurrySCAN input stack": a focusing turret (sleeve Ø54, brass focus ring,
  lock ring) with a Ø32 lens cell, between the 45° mirror block and the head's entrance. `process/README.md` §6: "The
  head's adjustable input lens must be set to infinity (collimated) for the LINOS lens, or it moves the focus."
  The measure-on-arrival list (`README.md` lines 1279-1332) does not name it.
- **What goes wrong:** FT-1 mounts IPG's own collimator on the mirror block's port, so a collimated 5 mm beam goes
  through whatever is in that turret.
  - The port is 110 mm out along the input axis and 50 mm above it, and the turret is about 50 mm further on. A
    lens there that collimated a bare fiber end's cone into a 20 to 25 mm beam for a 25 mm head has a focal length of
    roughly 100 to 160 mm. That is an inference from the geometry, not a measurement.
  - Such a lens brings a collimated 5 mm beam to a focus 30 to 50 µm across, 100 to 160 mm later: inside the head,
    near the galvo mirrors. At 10 W that is 0.45 to 2.8 MW/cm² at the focus (`beam_chain.py`, `turret_lens`); the plan's first
    burn is at 50 W.
  - A single lens has no "infinity" setting for a collimated input. Only an afocal pair (a beam expander) has one,
    and then the beam at the f-theta is not 5 mm, so the 76 µm spot and every number built on it change.
  - A weak leftover lens is also not harmless: f = ±5 m moves the focus 13 mm (3.3 Rayleigh ranges), ±1 m moves it
    62 to 68 mm.
- **How I know:** calculated two ways (the Gaussian chain in `beam_chain.py`, and thin-lens conjugates by hand: a
  collimated beam through a lens of focal length f_t, d before the f-theta's front principal plane, shifts the
  focus by about −f²/(f_t − d)). That a lens is there is from the seller's listing and photos. Its focal length is
  unknown, which is the finding.
- **Smallest fix:** add to the arrival checks, before the collimator goes on: open the turret, note what is in it,
  and remove the lens cell. Then, with the guide laser only and the f-theta off, hold a card at the head's exit and
  one meter below: the spot should be about 5 mm (or 7.5 mm) at both. Do not fire above the guide laser until that
  passes.
- **Who, when:** whoever unpacks the head; before S1's guide-beam alignment.

### F2. The inward-hatch rule puts vector ends inside the gauge sections (should-fix)

- **Place:** `control/ftctl/backref.py::_turn` and `make_inward` (499a3a4; the same on PR 653's head), applied by
  default in `supervisor.py` line 80 (`cfg.backref.direction == "inward"`). The recipe:
  `process/out/build_t3_three_bars_11mm.npz`.
- **What goes wrong:** to keep the melt pool's front wall from facing the lens, each hatch vector is made to run
  toward the lens axis. A vector that passes its nearest point to the axis is cut there, and "both halves then end
  at the foot". So every such hatch line gets two laser-off events at one point in the middle of the part.
  - On the T3 flat bars that seam is a straight line through the lens axis, at right angles to the hatch. With the
    hatch along the bar it crosses the bar at mid-length, across the full gauge width, at right angles to the load.
  - Counted on the committed build file with my own implementation of the rule (`inward_seam.py`):

    | | Seam somewhere in the bar | Seam inside the machined reduced section (32 × 6 mm) | Vector-end pairs inside it | As planned |
    |---|---|---|---:|---:|
    | bar 1 (nearest the lens axis) | 366 of 366 layers | 239 layers (65 %) | 13,811 | 0 |
    | bar 2 | 354 | 149 (41 %) | 8,483 | 0 |
    | bar 3 | 288 | 106 (29 %) | 6,036 | 0 |

    As planned, every hatch end lies in the 3.5 mm of stock that machining removes.

    ![Vector-end pairs per mm² on the three flat bars with the hatch turned inward, summed over 366 layers](img/inward-seam-t3.png)

    Each layer's seam is a straight line through the lens axis, so over the build the ends fill a fan. Bar 1, nearest
    the axis, takes the most (`seam_figure.py`).
  - For three upright blanks on the Ø40 (PR 562's first tensile build, my own placement) the seam crosses each 6 × 6 mm
    gauge cross-section on 11 to 12 % of layers, about 120 of the 1,067 layers in the reduced section.
  - This scan path has RTC-style delays and no sky writing (PR 653's `firmware-requirements.md` FW-14: 250 µs on,
    500 µs off). I simulated the melt at a vector's end with the mirror lagging the command by the head's 0.5 ms
    tracking error (`seam_melt.py`: a transient Gaussian source on a half-space, conduction only):

    | Case | Melting stops short of the cut | Unmelted between the two halves | Deepest melt near the end |
    |---|---:|---:|---:|
    | as committed (off delay 0.5 ms), 255 W on the powder | 0.15 mm | 0.30 mm | 100 µm (steady: 80) |
    | the same at 221 W | 0.16 mm | 0.32 mm | 92 µm (72) |
    | a 0.7 ms lag (worn galvos), delays scaled with it | 0.24 mm | 0.48 mm | 104 µm |
    | a 0.7 ms lag, delays left as committed | 0.35 mm | 0.70 mm | 96 µm |
    | off delay 1.0 ms | passes it by 0.02 mm | none | 120 µm |
    | off delay 1.5 ms | passes it by 0.09 mm | none | 132 µm |

    So with the delays as committed, each seam leaves a strip of unmelted powder 0.3 to 0.7 mm wide across the gauge
    in that layer, which the next layer has to melt through at twice the powder depth. Lengthen the off delay to
    close it and the pool is 1.5 to 1.65 times deeper where the two ends meet. The model's own surface temperature is
    above boiling even in the steady track, so the real pool has a vapor depression and a dwell deepens it; the
    design's own track map puts 255 W at 0.62 m/s in the keyhole corner (`process/README.md` line 599). Either way
    the seam is a row of likely defects, and the rule adds no overlap.
  - It also makes hatching one-directional: jumps go from 222 m to 14,600 m a build, the scan time from 34.2 to
    41.0 s a layer (+20 %), and the vectors from 666,456 to 811,753 (+22 %).
- **How I know:** counted on the build file with my own code (the vector count equals the 811,753 in the repo's own
  `control/custom-control/out/program_limits.csv`); simulated for the gap, with a first-order lag that is a model
  and not a measurement of this head. Confirmed a second way from measurements in the literature:
  - AlSi10Mg printed without sky writing had over 0.8 % porosity in the thin slabs where hatch tracks start or
    end, against 0.1 % overall, as round keyhole-collapse pores; at higher speed the same place showed lack of
    fusion instead ([Englert et al. 2022](https://doi.org/10.1016/j.jmatprotec.2021.117331)).
  - In Ti-6Al-4V, 87 % of pores lay within 0.2 mm of the turn points, and switching the laser off at the turn did
    not prevent them; only a power ramp did ([Martin et al. 2019](https://doi.org/10.1038/s41467-019-10009-2)).
- **Smallest fix:** in `_turn`, run each half about 0.15 mm past the cut and move the cut along the line by a random
  ±2 mm per vector, and let the direction check accept 80° instead of 90° (2 mm off the foot at 16 mm from the axis
  is 7°). Or stop cutting vectors inside a part and accept the outward half at reduced power until the laser's
  back-reflection bit has been watched at S2. Then print one coupon with a seam through it and section it before
  any tensile build.
- **Who, when:** the `ftctl` owner and whoever owns the back-reflection basis (issue 451). Before the first tensile
  build; the list-size effect matters to the scan controller now.

### F3. The focus ladder cannot find the focus (should-fix)

- **Place:** `control/ftctl/commission.py::focus_ladder` (499a3a4; unchanged on PRs 508, 556, 562, 649 and 653):
  `dz_mm=(-1.0, -0.5, 0.0, 0.5, 1.0)`. `control/README.md` §5: "one line per plate height from -1 to +1 mm". PR 508's
  17 checks (c7437d4) have no focus pass mark.
- **What goes wrong:** with a 5 mm beam the spot is 76 µm and the Rayleigh range 3.88 mm. Across ±1 mm the spot
  grows 3.3 %, and a burned line's width changes by about 2 µm in 100. The ladder shows five lines that look the
  same wherever the focus is within several millimeters.
  - How far off could it be? A lens's focal length is typically held to ±1 % (±3 mm here; LINOS gives no tolerance). The used collimator's
    residual divergence moves the focus 26 mm per milliradian (`beam_chain.py`). F4 adds a shift that grows with
    power. F1 can add anything.
  - With a 7.5 mm collimator the Rayleigh range is 1.72 mm and ±1 mm shows a 16 % change: better, but still not a
    range that brackets an unknown error.
- **How I know:** calculated from w(z) = w0·√(1 + (z/z_R)²), and from a threshold model of a burned line's width.
- **Smallest fix:** `dz_mm = range(-8, 9)`; fit width² against z; pass if the fitted focus is within ±1 mm of the
  powder plane (the spot is then within 3.5 %), and move the head otherwise. Run it twice: cold, and straight after
  five minutes of hatching at 255 W into a sacrificial plate. A second ladder at 400 W tells F4's size.
- **Who, when:** the commissioning owner, before S2.

### F4. The f-theta lens's own thermal lens (should-fix)

- **Place:** `process/out/ft1t3-optics.md` and `process/README.md` (499a3a4) treat thermal lensing in the window and
  the cover slide only. The parent design did flag the lens (`desktop-lpbf/optics.md`: "The f-theta has no CW rating,
  and its own absorption could move the focus", 3.6 to 3.7 Rayleigh ranges for N-BK7-type glass at 500 W parked);
  the fast-track notes dropped it.
- **The data sheet** (LINOS 4401-288-000-20, read directly): transmission over 96 %, coating damage threshold
  10 J/cm² for 9 ns pulses at 100 Hz. No CW figure, no glass type, no absorption.
- **What goes wrong:** absorbed power makes each element a weak extra lens. In units of the Rayleigh range the shift
  is C × G, where C = χ·P_abs/(κ·M²·λ) depends only on the glass and the absorbed power, and G only on how the beam
  moves over the element (0.5 for a parked beam).
  - G, from my own heat-flow solver (`thermal_lens.py`; it returns 0.499 for a parked beam, the known 0.5): on the
    lens's front element 0.13 to 0.18 averaged over a layer and up to 0.24, along y, because the beam's center moves
    over only about 20 × 3 mm of that element. On the window and slide it is under 0.03.
  - In millimeters, for a 255 W hatch and a 5 mm beam (`thermal_lens_cases.py`; whole-lens absorption put at the
    front element, so the upper end of each family):

    | Glass family (absorbed share) | Hatching, mean over a layer | Hatching, peak | Parked at 400 W |
    |---|---|---|---|
    | fused silica (0.01-0.05 %) | under 0.5 mm | under 0.8 mm | 0.5-2.4 mm |
    | crown, N-BK7 type (0.2-0.5 %) | 0.6-3.8 mm | 1.3-5.9 mm | 6-20 mm |
    | flint or lanthanum type (0.2-0.5 %) | 1.2-11 mm | 2.7-17 mm | 13-58 mm |

  - The shift is astigmatic (larger along y than x by up to 0.8 Rayleigh ranges for crown glass on the flat bars) and
    rises and falls within each layer, so one head-height setting cannot take it all out.
  - A sooted cover slide adds its own: 1 % absorbed gives 1.6 mm, 3 % gives 4.8 mm.
- **What it does to the melt:** one Rayleigh range off, with 221 W on the powder, my model keeps the
  lack-of-fusion sum at 0.52 under the design's calibration. Two off, the pool is a quarter shallower than planned.
  The model holds the absorptivity fixed; a defocused beam also couples less, so the real loss is larger. Crown
  glass at the low end is harmless and at the high end it is not.
- **How I know:** simulated (G) and calculated (C); my parked-beam value at 500 W and 0.3 % is 3.1 to 3.9 Rayleigh
  ranges against the parent design's 3.6 to 3.7. Not measured. The glass is unknown, which is why this is a test and
  not a purchase.
- **Smallest fix:** F3's hot-against-cold ladder is the measurement. Until it is done, keep ±8 mm of head height
  adjustment with the beam tube and lens collar in place (the tube's spigots are 3 mm long; see section 5), and do
  not order a second lens.
- **Who, when:** the commissioning owner at S2; the owner of the head mount and beam tube before machining.

### F5. The S2 power ladder does not match the dump that was bought (should-fix)

- **Place:** PR 508, `commissioning/README.md` §5 and `control/ftctl/commission.py::dump_circle_layer` (c7437d4): "Scan
  a closed Ø10 mm circle at the dump's center, continuously, at 1000 mm/s ... This spreads the heat on the absorbing
  cone ... read in EKSMA's manual". Against `fast-track/README.md` (499a3a4) lines 722-760: the dump is Kentek's
  TRAP-IT ABD-2CNP (flat 2 in. target, under 150 W/cm²) behind Edmund's #21-027 lens (Ø6 mm, 5.4 mm clear aperture),
  "centered to ±0.5 mm". `control/ftctl/config.py` `FIELDS` still sizes S2's field for the EKSMA's Ø66.3 aperture.
- **What goes wrong:**
  - With the lens in, a Ø10 mm circle never touches its clear aperture. All 400 W lands on the lens's holder in a
    2.4 mm spot, 18 kW/cm².
  - With the lens out, and the target right under the window where the beam is widest (2.6 mm), the circle spreads
    400 W over about 0.8 cm² of track: about 490 W/cm² on average and 15 to 18 kW/cm² as the beam passes, against
    "under 150". Lower down the beam is smaller and it is worse.
  - With the lens in and the beam parked, the design's own figure is 150 W/cm² at the center (mine 144). If the focus
    sits 10 mm high the spot shrinks to 24 mm and the peak is 174 W/cm²; 20 mm high gives 216. F4 says a parked
    400 W beam can do that by itself.
  - 1 mm off center, the lens's edge takes 1.4 W; 0.5 mm off, 0.1 W.
- **How I know:** calculated (`beam_chain.py`, dump section), against Kentek's limit as the design quotes it. The
  mismatch is read from the two files.
- **Smallest fix:** a Ø1 mm circle at 100 mm/s or faster keeps the beam inside the lens and above the supervisor's
  speed floor. Draw the target 155 mm below the lens (29 mm spot, 120 W/cm², under 1 W outside the target). Before
  each ladder, mark thermal paper on the target at 20 W or less and check the spot is 26 mm or more. Reset S2's
  field in `config.py` to the lens.
- **Who, when:** the commissioning owner. `shop/jan4-changes/optics.csv` says the S2 method is picked by Dec 30.

### F6. Power on the powder is 10 to 13 % under the command (later, cheap)

- **Place:** `fast-track/README.md` §3.2 (power steps "with the window and the cover slide out"); `parts.csv` L8b
  (uncoated Ø4 in. slides); `process/README.md` (255 W starting set).
- **Numbers** (`beam_chain.py`, power budget): lens 0.96 to 0.985, window 0.98 to 0.992, uncoated slide 0.932, so
  221 to 229 W of a 255 W command and 346 to 360 W of 400 W. V-coated slides would give 235 to 244 W.
- **Effect:** at 221 W my model's pool is 163 × 75 µm (lack-of-fusion sum 0.54): still inside the window. It matters
  when results are compared with published sets, and to F9.
- **Fix:** take the stack's transmission from PR 508's check 13 and put it in the laser's calibration.

### F7. Clipping at the window flange depends on k to ±0.03 (later)

- **Place:** `process/out/ft1t3-optics.md` §2 (499a3a4), which already notes that the two galvos have different k.
- **Check:** a two-group thin-lens model pinned to the data sheet (EFL 254.4, back focal length 299.1, flange focal
  length 344.8) and the head's mirror positions gives k = 0.575 to 0.597 for the Y mirror and 0.457 to 0.480 for the X
  mirror (`field_ghosts.py`). So 0.58, the low end of the design's range, is the one to design to, not the CAD's
  0.645.
- **In watts at 255 W,** worst point over the three blanks, always the far corners of bar 3 at MK-02b's Ø88 bore:
  0.4 W (0.58 / 0.463), 1.2 W (0.575 / 0.457), 37 W (0.55 / 0.43), nearly all of it (0.50 / 0.38). Bars 1 and 2 clip
  nothing in the first two cases.
- **Fix:** measure k along both axes at S2, as the note already says. If MK-02b is still on hold, a Ø90 bore would
  remove the cliff; that is the window owner's call, not a need.

### F8. A ghost focus inside the lens (later)

- **Check:** paraxial ghost foci (`field_ghosts.py`): window faces at 305.2 and 312.1 mm above the powder plane, the
  slide's at 261.9 and 263.2. These match the design's 305.3, 312.2 and "about 262". The lens's last optical surface
  is at 301.0, so the window's ghosts focus 4 and 11 mm inside the lens, almost straight above the spot being
  scanned. For 50 % of bar 1 (and 4 % of bar 2) that point is inside a Ø70 exit aperture.
- **Size:** 44 kW/cm² per watt of ghost. NIR II at its 1 % limit, 255 W: 112 kW/cm². Typical 0.25 %: 28. The uncoated
  alternate window: 380 at 255 W, 596 at 400 W. PR 508's check 13 parks 300 W under the window: 131 kW/cm², held
  still.
- **Why only "later":** the design already tells the operator to look at the lens's nose after the first full-power
  build, and warns against the uncoated window. I add only that for the near bar the focus is in the glass, not on
  the metal, and that a parked beam holds it in one place.

### F9. The starting set (later)

- **Check:** my own Eagar-Tsai integral (`melt.py`; it returns 1,445.7 K against 1,446.9 K for a point source, and
  the design's 177 µm, 83 µm, 0.45 and 22 with the design's inputs).
- **Sensitivity** (hatch 0.10 mm, layer 30 µm, 1.25 m/s, plate 200 °C, absorptivity 0.20 as calibrated):

  | Case | Width, depth, µm | Lack-of-fusion sum (fails above 1) |
  |---|---|---:|
  | 255 W on the powder, in focus | 177, 83 | 0.45 |
  | 221 W (F6) | 163, 75 | 0.54 |
  | 221 W, one Rayleigh range off (F4) | 169, 72 | 0.52 |
  | 221 W, two off | 186, 63 | 0.51 |
  | 221 W, plate at 25 °C | 130, 57 | 0.87 |
  | 244 W, 290 °C (top of an upright bar) | 203, 97 | 0.34 |

  - Charging all the latent heat at the pool's edge, a deliberately harsh variant, the nominal case goes to
    114 × 47 µm and 1.18. The 0.20 absorptivity is a fitted number that already hides latent heat, so the margin
    rests on the published tracks it was fitted to, not on first principles. The coupons settle it.
- **Real powder layer:** at 50 % packing the powder under the beam is about 60 µm deep once the bed reaches steady
  state. The lack-of-fusion sum uses the 30 µm of solid each layer adds, so it does not change. What changes is the
  powder dose (for the powder audit) and that the first five to eight layers are thinner.
- **Overhangs:** none. The blanks are rectangles on a solid base.
- **Build time:** my count of the committed T3 file is 34.2 s a layer as planned (the design says 34.3) and 41.0 s
  with the hatch turned inward (F2), so about 4.7 h for three flat bars with a 5.6 s recoat, not 4.1.

### F10. The proposed 1° head tilt is not in the parts about to be cut (should-fix)

- **Place:** `fast-track/README.md` (499a3a4) lines 234-238 and 784-796: tilt the head 1° "the right way about the
  bed (a shim, and the head moved back 6 mm), a proposal", checked with a digital angle gauge, which
  `shop/jan4-changes/optics.csv` adds for "FT-0 head tilt". `cad/ft_model.py` and `cad/ft_checks.py` have no head
  tilt (no parameter, no check). The tube's joints: `P["win_t3"]["spigot_lo"]` Ø91 × 3 mm in `tube_cb` Ø92 × 3.5.
- **What goes wrong:** turned 1° about the bed, the lens exit, 298 mm up, moves 298 × tan 1° = 5.2 mm toward −y
  (the README's own figure) and the collar on the lens leans 1°, 1.5 mm across its Ø88.
  - The half-shells sit on spigots at both ends with 0.5 mm of radial play, so the tube cannot follow.
  - If the tube stays and the lens moves, the scanned cone shifts up to 5.2 mm in a tube that has 3.6 mm of margin
    and a flange that has 2.2 mm (`process/out/ft1t3-optics.md` §2).
  - The focus itself is not the problem: the tilt defocuses the T3 plate's edges by ±0.4 mm, a tenth of the
    Rayleigh range.
- **How I know:** read on the files; the 5.2 mm is trigonometry and matches the README.
- **Smallest fix:** a decision, before the head plate (MK-09), the collar and the tube (MK-10) are cut. Level head
  for FT-1 keeps the design basis the README already states for the level case (4.65 W into the core, 18 W into the
  cladding at 400 W, with the supervisor's rules). If the tilt is wanted, it has to be drawn: the collar's seat, the
  tube's upper joint and the window stack's centers move with it.
- **Who, when:** Sterling decides; the CAD owner draws it. Before Jan 4-6.

### F11. The contour is at the lack-of-fusion edge (later)

- **Place:** `process/README.md` (499a3a4): contour 150 W at 0.8 m/s, offset 0.08 mm.
- **Check:** with F6's losses the contour has 130 W on the powder: 163 J/m and 1,710 W per mm of beam diameter. My
  model gives a 134 × 59 µm pool. Section 6 gives the published floor (2,000 W/mm) and a contour at 194 J/m that
  left an open defect.
- **Effect:** none on machined bars. On 10 mm coupons weighed for density, open pores at the skin lower the reading.
- **Fix:** one coupon with a 200 W contour, and judge density on a polished section as well as by weighing.

## 3. Checked and found fine

- Spot and depth of focus: 76.2 µm and 3.88 mm for a 5 mm beam, 50.8 µm and 1.72 mm for 7.5 mm (M² 1.1). Matches.
- Focus shift through 6 mm of fused silica: 1.861 mm. Off axis it is 0.07 mm astigmatic at 10°: negligible.
- Irradiance on the window and slide at 400 W: 11 to 16 kW/cm², about 1,300 to 1,600 W/cm. Fine for clean fused
  silica.
- The dump lens's geometry: virtual source 13.6 mm above the lens, 26.6 mm spot at 140 mm. Matches the design.
- Spot ellipticity and field flatness over the bars: the chief ray is at most 8° off vertical, about 1 %.
- The scan speed: 1.25 m/s is within the head's reach for long straight hatches; 7 m/s jumps are under its
  7.95 m/s at this focal length.

## 4. Not checked, and why

- Anything on the hardware: the collimator's beam diameter and collimation, the turret's contents, the mirrors'
  coatings, the galvos' real tracking error, the laser's interface and its back-reflection bit.
- The lens's glass and absorption, and Edmund's coating reflectance at 1,070 nm: not in the makers' sheets I read.
- IPG's limit for returned light: IPG publishes none. I did not re-derive issue 451's return powers; I checked only
  that the keep-out and the ghost heights are consistent with them.
- Whether the head can move ±8 mm with the beam tube in place: that needs the CAD, and belongs to the frame audit.
- Residual stress and bow of the 104 mm flat bars on the plate.

## 5. For the other audits

- **Frame, box and beam tube:** F4 and F3 need about ±8 mm of head height adjustment. The cross-beams slide on the
  posts, but the tube's half-shells sit on 3 mm spigots and the collar is clamped on the lens. Check what range is
  left with the tube closed, since the tube is part of the Class 1 enclosure.
- **Scan controller and `ftctl`:** F2's turned program has 811,753 vectors and up to 12,606 commands a layer.
  F5 needs a marked circle of Ø1 mm, close to the firmware's planned short-mark and still-exposure rules (FW-5).
- **Powder and recoating:** the real layer is about 60 µm of powder, so a T3 layer needs about 290 mm³ of solid
  where the nominal 30 µm gives 171 mm³. Check the dose factor against that.
- **Cooling:** the laser and the head's aperture need water before first light, and the chiller is not bought.
  `README.md` §3.2 and `cooling/README.md` should say the same thing about series or parallel flow.
- **Gas:** with F2's extra scan time, three flat bars take about 4.7 h.
- **Safety:** the collimator-to-head path and the dump's stand are inside the Class 1 claim. A dump target that
  fails (F5) reflects inside the closed box.
- **Build modules (PR 562):** the upright bars' top runs about 85 to 95 K above the plate by my fin estimate (PR 562
  says 83 K).

## 6. Against the earlier reviews

To be filled in after this cold pass is pushed: each finding labeled new, known and still open, known and fixed, or
an earlier conclusion I think is wrong.

## 7. The checks

| Script | What it does | Self-check |
|---|---|---|
| `beam_chain.py` | Gaussian beam from the collimator to the powder: spot, beam size and irradiance on each surface, clipping, the dump lens, the turret lens, the power budget | none needed beyond the hand values |
| `thermal_lens.py` | heat flow in a thin element under the scanned beam, exact in time, for four builds and four elements | a parked beam gives G = 0.499 (0.5 expected) |
| `thermal_lens_cases.py` | turns G into millimeters for three glass families | parent design's parked figure reproduced |
| `melt.py` | Eagar-Tsai melt pool, Tang and King criteria, sensitivity to power, focus, plate temperature | point source: 1,445.7 K against 1,446.9 K |
| `inward_seam.py` | applies the inward rule to the committed T3 build and counts vector ends in the gauge sections; scan time; galvo lag at a vector end | vector count equals the repo's 811,753 |
| `field_ghosts.py` | k from the data sheet, clipped watts at each opening, ghost focus heights | ghost heights equal the design's |

Run each with Python 3 and numpy, scipy: `python <script>`; outputs go to `out/`.
