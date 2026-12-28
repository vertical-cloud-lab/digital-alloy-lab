# FT-1 audit, Dec 26 (3 of 8): laser, optics and melting

Asked in [issue 662](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/662): will the used 400 W fiber
laser, the hurrySCAN 25, the f = 254 mm f-theta lens, the window stack and the beam dump make three dense sub-size
tensile bars, and what in this part of FT-1 could damage the laser or the head, hurt someone or cost a week?

- **Audited:** PR 294's head `499a3a4` (`desktop-lpbf/fast-track/`), with PR 508 `c7437d4` (commissioning), PR 562
  `85ab455` (build modules) and PR 653 `43c39a4` (scan controller) where they change this topic. All four heads were
  at the commits the request lists.
- **Findings F1 to F11 were written cold,** before I opened the earlier reviews (`shop/rubber-duck-dec18.md`,
  `assumptions-audit/`, `ablation/`, `study-rev-a1/review/system/`); that version is commits `af26180a` and
  `5e7d202d` on this branch. Section 6 compares with the earlier reviews and lists what I changed here after
  reading them. Design files that already carry an earlier review's outcome (for example
  `shop/jan4-changes/optics.csv`) count as the design.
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
| F4 | **should-fix** | The f-theta lens's own heating is not in the fast-track plan. Its glass and CW rating are not published. For crown glass my model gives 0.3 to 1.5 Rayleigh ranges of focus shift while hatching at 255 W, astigmatic and changing within a layer, and 6 to 20 mm for a beam parked at 400 W | Measure it: F3's hot-against-cold ladder at S2. Buy nothing until it is measured. The CAD already lets the head go about 4 mm down and 20 mm up with the beam tube closed | Commissioning owner at S2 |
| F5 | **should-fix** | No S2 power-ladder procedure fits the dump that was bought. PR 508's ladder scans a Ø10 mm circle "on the absorbing cone" of the EKSMA dump; the dump bought is Kentek's flat-target TRAP-IT behind a Ø6 mm diverging lens, and that circle misses the lens altogether. The README says to park the beam instead, which the supervisor's 100 mm/s floor refuses. Parked through the lens, the peak is at Kentek's limit (144 to 150 of "under 150" W/cm²) with no margin for a focus that is off | One procedure, written into PR 508: a Ø0.5 mm circle at 100 mm/s or more through the lens (or a dump exposure the supervisor accepts at S2 only); the target 155 mm below the lens (120 W/cm²); a burn-paper check of the spot first | Commissioning owner; by the Dec 30 decision on how S2 runs |
| F6 | later (cheap) | A 255 W command puts 221 to 229 W on the powder (235 to 244 W with V-coated slides): the power table is taken with the window and slide out, the slides bought are uncoated (6.8 % reflected) and the lens passes 96 % or more | Measure the stack's transmission once (PR 508's check 13) and command power divided by it | Recipe owner; before the first coupons |
| F7 | later | At the far corners of bar 3 the beam grazes the window flange's Ø88 bore. With k from the data sheet (0.58 along y, 0.46 along x) 0.4 to 1.2 W is clipped there. If k is 0.03 lower it is 37 W | Measure k along x and y at S2 before any T3 build; nothing to machine now | Commissioning owner; before T3 (February) |
| F8 | later | The window's lower-face ghost comes to a focus 4 mm inside the lens's last surface, over half of bar 1, and stays in one place when the beam is parked for PR 508's check 13. With the NIR II coat it is 28 to 131 kW/cm²; with the uncoated alternate window it is 380 to 600 | Never run above about 100 W with the uncoated alternate (#17-561); look at the lens's protective glass after the first full-power hour | Whoever orders on Jan 4; operator |
| F9 | later | Starting set: I found no reason to change it. My own Eagar-Tsai model reproduces the design's pool (177 µm wide, 83 µm deep, lack-of-fusion sum 0.45). The margin is thin only when F4 and F6 add up on a cold plate | Keep the coupon matrix; add one coupon at 0.9 times power | Recipe owner |
| F10 | **should-fix** | The 1° head tilt that the README proposes for FT-0 (and the Jan 4 list buys an angle gauge for) is not in the CAD. Turned about the bed, the lens exit moves 5.2 mm toward the nozzle. The beam tube and lens collar are drawn for a level head, with 3 mm spigots, 0.5 mm of radial play and 2.2 to 3.6 mm of beam margin | Decide before MK-09 and MK-10 are cut: either leave the head level for FT-1 and say so, or draw the tilt in | Sterling and the CAD owner; before machining (Jan 4-6) |
| F11 | later | The contour (150 W, 0.8 m/s) is at the lack-of-fusion edge once F6 is counted: 130 W on the powder is 1,710 W/mm of beam diameter against a published floor of 2,000 for AlSi10Mg. It is machined off the tensile bars, but it can read as open porosity on the Archimedes coupons | Add a 200 W contour to the coupon matrix | Recipe owner; first coupons |

| F12 | later | S1's guide-laser field check reads the field's scale in red light through a lens made for 1,064 nm. The lens is 1.5 to 2.9 % shorter in red, so a good head can fail the ±2 % mark, and a gain "corrected" in red is wrong in the infrared | Use the guide beam for axes, sign and the lens axis only; take the scale from the burned grid (check 7), and burn one over the T3 field before a T3 build | Commissioning owner; before S1 |
| F13 | **should-fix** | SCANLAB cools this head's mirrors with air (20 L/min of clean, filtered air) and gives its 1,500 W rating "with air cooling". The design records that in one row of `control/io-list.csv` and nowhere else: no air source, filter, tube, flow check or commissioning step, and the README quotes the rating without the condition | Add a clean, oil-free air supply for the head's AIR port to the Jan 4 list (a filter-regulator on lab air if CB 154 has it, or a small oil-free compressor with a filter), and a flow check before S2 | Sterling (Jan 4 list); cooling and commissioning owners before S2 |

No finding in this topic stops the Jan 4 orders. F1 is a step to add before first light. F10 (the tilt) is the one
item that touches machining.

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
  - How far off could it be? LINOS's catalog gives the focal length ±1 % (±2.5 mm here). The used collimator's
    residual divergence moves the focus 26 mm per milliradian (`beam_chain.py`). F4 adds a shift that grows with
    power. F1 can add anything.
  - With a 7.5 mm collimator the Rayleigh range is 1.72 mm and ±1 mm shows a 16 % change: better, but still not a
    range that brackets an unknown error.
- **How I know:** calculated from w(z) = w0·√(1 + (z/z_R)²), and from a threshold model of a burned line's width.
  Confirmed a second way from published tolerances: melt penetration falls off beyond ±0.3 Rayleigh ranges
  ([Reijonen et al. 2024](https://doi.org/10.1016/j.addma.2024.104180), abstract), which is ±1.2 mm here, and 316L
  density held to +0.6 and dropped to 98.2 % at +1.0 with the focus above the bed
  ([Thiel et al. 2015](https://www.wlt.de/lim/Proceedings2015/Stick/PDF/Contribution257_final.pdf), read off its
  figure). So the focus has to be known to about a millimeter, and a ±1 mm ladder cannot show it.
- **Smallest fix:** `dz_mm = range(-8, 9)`, or one line on a plate tilted 10° if the plate cannot rise 8 mm; fit
  width² against z; pass if the fitted focus is within ±1 mm of the powder plane (the spot is then within 3.5 %),
  and move the head otherwise. Run it twice: cold, and straight after five minutes of hatching at 255 W into a
  sacrificial plate. A second ladder at 400 W tells F4's size.
  - Moving the head by a known amount is not drawn either. The head plate's top flange sits on the two
    cross-beams' top faces (`cad/ft_model.py` lines 1109-1125), so one way is to set the beams about 5 mm low and
    seat the flange on a 5 mm pack of shims: the head can then go down as well as up in known steps. The frame's
    owner may have a better one.
- **Who, when:** the commissioning owner, before S2.

### F4. The f-theta lens's own thermal lens (should-fix)

- **Place:** `process/out/ft1t3-optics.md` and `process/README.md` (499a3a4) treat thermal lensing in the window and
  the cover slide only. The parent design did flag the lens (`desktop-lpbf/optics.md`: "The f-theta has no CW rating,
  and its own absorption could move the focus", 3.6 to 3.7 Rayleigh ranges for N-BK7-type glass at 500 W parked);
  the fast-track notes dropped it.
- **The maker's documents** (read directly): the data sheet (LINOS 4401-288-000-20, V4 2021.12 and V5 2025.09)
  gives transmission over 96 % and a coating damage threshold of 10 J/cm² for 9 ns pulses at 100 Hz, with no CW
  figure, no glass type and no absorption. Its page 2 says "effects such as thermal focus shift depend on the
  specific system setup and laser parameters. We recommend testing". Excelitas's laser-processing catalog (2025-10)
  lists this part under "F-Theta-Ronar 1064 nm, optical-glass", and says of the other family that "fused-silica
  lenses provide minimized thermal focus shift" and that "the most important strategy for reducing the thermal
  focus shift is to use materials that inherently absorb less energy". So the lens is optical glass, not fused
  silica: the first row of the table below does not apply to it. Its protective glass is 4401-288-005-01
  (Ø113 × 3 mm, coated for 1,064 nm and the visible).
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
  ranges against the parent design's 3.6 to 3.7. Not measured. The glass type is unknown, which is why this is a
  test and not a purchase. Confirmed a second way from measurements in the literature:
  - single thin lenses under a 5 mm beam shift the focus by D·P/(M²·λ) Rayleigh ranges, with D = 1.5 to 1.9 ×
    10⁻⁶ mm/W for N-BK7 and 0.55 for fused silica ([Faas et al. 2018](https://doi.org/10.1364/OE.26.026020)). That
    is 0.33 to 0.42 Rayleigh ranges per N-BK7 element at 255 W parked. My model gives 1.7 × 10⁻⁶ for one such
    element, and the lens has three or four (my inference from the seven back-reflex foci its sheet lists);
  - N-BK7 absorbs 0.12 % per cm at 1,060 nm, 60 times fused silica
    ([Bonhoff et al. 2017](https://www.wlt.de/lim/Proceedings2017/Data/PDF/Contribution31_final.pdf)); SCHOTT's own
    sheet gives 0.999 internal transmittance through 10 mm, about 0.1 % per cm at that table's resolution;
  - a fused-silica beam path in an LPBF machine shifted 0.65 Rayleigh ranges at 400 W with a 12.7 s time constant
    ([Goossens et al. 2018](https://lirias.kuleuven.be/retrieve/523828)), and a commercial machine 0.9 at full power
    (Thiel 2015). A flat bar takes about 11 s to hatch and a layer 34 to 41 s, so the focus drifts within every
    layer;
  - the shift is toward the lens, so the hot focus sits above the bed: the less tolerant side in Thiel's density
    plot.
- **Smallest fix:** F3's hot-against-cold ladder is the measurement. Do not order a second lens before it.
  - Head height: the CAD allows it. The cross-beams clamp anywhere on the posts, and the lens collar is a sleeve on
    the lens body with 30 mm of grip and its floor ring 4 mm under the lens's rim (`cad/ft_model.py` lines
    1559-1564). So with the beam tube closed the head can go up about 20 mm and down about 4 mm. A hot focus above
    the bed asks the head to come down, the short side. If the ladder asks for more than 4 mm, face the tube's
    center section shorter then. Nothing changes before machining.
- **Who, when:** the commissioning owner at S2.

### F5. No S2 power-ladder procedure fits the dump that was bought (should-fix)

- **Place:** three documents that do not agree.
  - PR 508, `commissioning/README.md` §5 and `control/ftctl/commission.py::dump_circle_layer` (c7437d4): "Scan a
    closed Ø10 mm circle at the dump's center, continuously, at 1000 mm/s ... This spreads the heat on the absorbing
    cone ... read in EKSMA's manual".
  - `fast-track/README.md` (499a3a4) lines 722-760: the dump is Kentek's TRAP-IT ABD-2CNP (2 in. target, under
    150 W/cm²) behind Edmund's #21-027 lens (Ø6 mm, 5.4 mm clear aperture), "centered to ±0.5 mm". "Park the beam at
    the field's center: the lens is 6 mm across, so S2 fires no vectors into the dump."
  - `control/ftctl/config.py` `FIELDS` still sizes S2's field for the EKSMA's Ø66.3 aperture, and the supervisor
    refuses any mark slower than 100 mm/s, which a parked beam is.
- **What goes wrong:**
  - Run as PR 508 writes it with the lens in, the Ø10 mm circle never touches the lens's clear aperture. All 400 W
    lands on the lens's holder in a 2.4 mm spot, 18 kW/cm².
  - With the lens out, and the target right under the window where the beam is widest (2.6 mm), the circle spreads
    400 W over about 0.8 cm² of track: about 490 W/cm² on average and 15 to 18 kW/cm² as the beam passes, against
    "under 150". Lower down the beam is smaller and it is worse.
  - Parked through the lens, as the README says, the design's own figure is 150 W/cm² at the center (mine 144). If
    the focus sits 10 mm high the spot shrinks to 24 mm and the peak is 174 W/cm²; 20 mm high gives 216. F4 says a
    parked 400 W beam can do that by itself. And the supervisor will not run it.
  - 1 mm off center, the lens's edge takes 1.4 W; 0.5 mm off, 0.1 W.
  - The README's centering shot is "5-10 W ... of under 1 s". The laser's floor is 40 W
    (`control/README.md`: "`Laser.setpoint_pct` never goes below its 10 % minimum"; IPG's sheet: "power tunability
    10-100 %"), so that shot is 40 W or a gated average.
- **How I know:** calculated (`beam_chain.py`, dump section); the mismatch is read from the files. Confirmed a
  second way in Kentek's own manual (TRAP-IT operation manual, rev. 04/23, read directly): 2.00 in. target,
  "1000 watts", "150 watts/cm2", and "we recommend users expand the beam size with a negative lens to lower the
  power density level". The same page says the rating "can increase up to 500 watts/cm2" with an external chiller
  "based on settings", so the target likely has real margin above 150; the design should not count on it without
  Kentek's settings.
- **Smallest fix:** one procedure, written into PR 508 and `commission.py`.
  - Through the lens, either a Ø0.5 mm circle at 100 mm/s or more (it stays inside the lens and above the speed
    floor), or a parked dump exposure that the supervisor allows at S2 only.
  - Draw the target 155 mm below the lens (29 mm spot, 120 W/cm², under 1 W outside the target).
  - Before each ladder, a gated shot at the 40 W floor onto burn paper at the target: the mark should be 26 mm or
    more across.
  - Reset S2's field in `config.py` to the lens.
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
- **One more input to k.** `process/README.md` R3.1 still suggests a 3 to 5 mm spacer under the head, to move the
  lens's own ghost foci off the mirrors. That table predates the mirror heights read from SCANLAB's drawing
  (`process/optics_v2.py`, #364: the Y mirror 18.6 mm before the lens's first surface, the X mirror 48.5 mm).
  - With those heights the nearest ghosts are 1.0 mm from the Y mirror (the one LINOS lists at 19.6 mm) and 4.1 mm
    from the X mirror (52.6 mm). By the design's own scaling that is about 1.9 kW/cm² per watt of ghost on the Y
    mirror, and a ghost is 0.6 to 1.3 W at 255 W (0.25 to 0.5 % a surface): no more than the main beam's own
    2.6 kW/cm² there.
  - A 3 to 5 mm spacer would now put the 52.6 mm ghost on the X mirror and lower k by 0.012 to 0.020, toward the
    cliff above. So leave the spacer out.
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
- **Real powder layer (the "60 µm, not 30" of the earlier audit):** at 50 % packing the powder under the beam is
  about 60 µm deep once the bed reaches steady state. Each layer still adds 30 µm of solid, and the pool has to
  reach through that 30 µm of new solid into the layer below, so the lack-of-fusion sum is computed with 30 µm and
  does not change. What changes is the powder dose (for the powder audit) and that the first five to eight layers
  are thinner.
- **Against published sets, with no model** (`published_sets.py`): the plan is 68 J/mm³ and 204 J/m as commanded,
  and 59 to 61 J/mm³ and 177 to 183 J/m on the powder (F6).

  | Published AlSi10Mg set | J/mm³ | J/m | W per mm of spot | Result |
  |---|---:|---:|---:|---|
  | 232.5 W, 1.2 m/s, hatch 0.10, layer 30 µm, 75 µm spot ([Van der Rest et al. 2025](https://doi.org/10.1016/j.msea.2025.148885)) | 65 | 194 | 3,100 | porosity 0.002 to 0.035 % by CT |
  | 158 W, 0.69 m/s, 0.10, 30 µm, 70 µm spot ([Patel et al.](https://arxiv.org/abs/2105.07920)) | 77 | 230 | 2,260 | 99.98 % |
  | 129 W, 0.79 m/s, same | 55 | 164 | 1,840 | 99.54 % |
  | 218 W, 0.50 m/s, same | 145 | 436 | 3,110 | 97.51 %, keyhole pores |
  | 225 W, 1.0 m/s, 0.13, 30 µm, 40 µm spot ([Englert et al. 2022](https://doi.org/10.1016/j.jmatprotec.2021.117331)) | 58 | 225 | 5,630 | 0.08 % by CT |
  | **FT-1 hatch on the powder: 221 to 229 W, 1.25 m/s, 0.10, 30 µm, 76 µm spot** | **59-61** | **177-183** | **2,900-3,000** | |

  - The nearest set (Van der Rest) is within 10 % on every axis and is dense. The window that
    [Leis et al. 2021](https://doi.org/10.3390/ma14185255) give for AlSi10Mg, 2,000 to 5,200 W per mm of spot
    diameter, holds FT-1's hatch until the spot has grown to 1.05 to 1.12 Rayleigh ranges of defocus.
  - The measured pool at 227 W and 1.25 m/s is 158 ± 12 µm wide and 83 ± 10 µm deep (Patel). With those in place
    of my model's pool, the lack-of-fusion sum is 0.53, and 0.64 at the low end of the scatter.
  - Keyholing: the design's own normalized enthalpy is 22 against its threshold of 30, and the published keyhole
    set above is at 436 J/m, more than twice FT-1's.
- **Published layer depths** say the same and more: 49.5 µm calculated
  for a 30 µm step (Spierings 2009), 4 to 5.5 times the step measured
  ([Wischeropp et al. 2019](https://doi.org/10.1016/j.addma.2019.04.019), abstract).
- **Overhangs:** none. The blanks are rectangles on a solid base, flat (T3) or upright (PR 562), with no supports.
- **Build time:**
  - Flat bars: my count of the committed T3 file is 34.2 s a layer as planned (the design says 34.3) and 41.0 s
    with the hatch turned inward (F2). That is 4.7 h for three bars with the base's 5.6 s recoat, not 4.1; with PR
    562's 11.8 s recoat on the used stage it is 5.4 h, not 4.6.
  - Upright bars (PR 562, 85ab455): 3,567 layers at 3.1 + 7.6 s is 10.6 h; I get the same scan time from the
    section (312 mm² at 0.10 mm hatch and 1.25 m/s is 2.5 s, plus contours and jumps). If the inward rule adds the same fifth to the scan
    time it is about 0.6 h more.
- **What strength to expect:** on a 200 °C plate AlSi10Mg over-ages during the build. Published as-built values on
  a 200 °C plate are 160 MPa yield and 310 MPa ultimate
  ([Van Cauwenbergh et al. 2021](https://doi.org/10.1038/s41598-021-85047-2)), against 250 and 435 MPa without
  plate heating in the same study (EOS's data sheet gives 270 and 460, plate temperature not stated). An upright
  bar spends 10 h at 200 to 290 °C. So a sound FT-1 bar will test well under the data-sheet figures; that is the
  plate temperature, not porosity.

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
- **What the tilt is for.** The design's own return study
  (`desktop-lpbf/analysis/optics/back-reflection/README.md` §10.4 and §10.9) gives, for a level head and a smooth
  pool at 400 W, 4.1 to 4.65 W into the fiber's core, 16 to 18 W into its cladding, and 258 to 293 W at one point
  inside the scan head beside the Y mirror (87 W averaged), which it calls a data gap. With 1° of tilt: 1.1 to
  1.3 W into the core and 86 to 98 W inside the head.
  - My own estimate agrees in kind (`backreflect.py`): a mirror-like surface r from the lens axis sends its return
    back as a collimated beam displaced 2·k·r from the outgoing one. Past 11 to 14 mm from the axis its center is
    off the 25 mm mirrors and it lands inside the head; nothing of it reaches the core past about 5 mm. A smooth
    curved pool returns at most 0.8 % into the core at the keep-out's edge (2.6 W at 400 W) and 0.05 % at the
    bars' ends.
  - So the tilt trades a few watts in the core for nothing in the parts, but the case it helps most, a mirror-like
    return inside the head, needs a mirror-like surface, which bead-blasted plates and a moving pool are not.
- **How I know:** read on the files; the 5.2 mm is trigonometry and matches the README. Confirmed a second way on
  the CAD's own numbers: the tube's lower counterbore is Ø92 on a Ø91 spigot (0.5 mm radial play) and both
  spigots are 3 mm long, so a collar that moves 5.2 mm sideways or leans 1.5 mm across its Ø88 cannot seat.
- **Smallest fix:** a decision, before the head plate (MK-09), the collar and the tube (MK-10) are cut. Level head
  for FT-1 keeps the design basis the README already states for the level case (4.65 W into the core, 18 W into the
  cladding at 400 W, with the supervisor's rules). If the tilt is wanted, it has to be drawn: the collar's seat, the
  tube's upper joint and the window stack's centers move with it.
- **Who, when:** Sterling decides; the CAD owner draws it. Before Jan 4-6.

### F11. The contour is at the lack-of-fusion edge (later)

- **Place:** `process/README.md` (499a3a4): contour 150 W at 0.8 m/s, offset 0.08 mm.
- **Check:** with F6's losses the contour has 130 W on the powder: 163 J/m and 1,710 W per mm of beam diameter. My
  model gives a 134 × 59 µm pool. The published floor is 2,000 W/mm (Leis 2021), and a contour at 194 J/m left an
  open lack-of-fusion defect and Ra 9 µm in Van der Rest 2025.
- **Effect:** none on machined bars. On 10 mm coupons weighed for density, open pores at the skin lower the reading.
- **Fix:** one coupon with a 200 W contour, and judge density on a polished section as well as by weighing.

### F12. S1 reads the field's scale in red light (later)

- **Place:** PR 508, `commissioning/README.md` check 1 (c7437d4): with the guide laser, "±20 mm square within ±2 %
  in scale ... hurrySCAN 25 gain and offset at f = 254.4".
- **What goes wrong:** the lens is made for 1,064 nm and is not color-corrected. In the red of the guide laser a
  lens's focal length is shorter by (n_IR − 1)/(n_red − 1): 1.5 % for N-BK7 or fused silica, 1.6 % for a lanthanum
  crown, 2.9 % for a dense flint (my arithmetic from the glasses' dispersion formulas). The red field is smaller by
  the same share, and the red focus is 4 to 7 mm above the bed.
  - A good head therefore reads 1.5 to 2.9 % small against a ±2 % mark.
  - If someone trims the gain until the red square is right, the infrared field is 1.5 to 2.9 % too big: 1.2 to
    2.3 mm at bar 3's far corners, where F7's margin is 2.2 mm.
- **How I know:** calculated; the glass is not published, so the range is the finding. Marking software carries a
  separate scale setting for the red pointer for this reason.
- **Fix:** in check 1 use the guide beam for axes, sign and the lens axis only. Take the scale from check 7's
  burned grid. That grid covers ±20 mm, so burn one over the T3 field before any T3 build.

### F13. The scan head's mirror air is on the I/O list and nowhere else (should-fix)

- **Place:** `control/io-list.csv` row H-04 (499a3a4): "Mirror air, compressed air, clean dry air, 20 L/min at dp
  < 2 bar, push-in fitting, lab air or N2 through a filter-regulator". Nothing supplies it: I found no air source,
  filter-regulator, tube or flow check in `parts.csv`, `shop/jan4-changes/`, `shop/order-now.md`, the README, the
  cooling README or PR 508's 17 checks. `parts.csv` L3 and the README's arrival check 5 quote the head as "rated to
  1500 W at 1064 nm".
- **The maker's documents** (read directly):
  - SCANLAB's hurrySCAN 20/25 data sheet of 08/2003, the year this head was tested: "water cooling of the entrance
    aperture, electronics and galvanometer scanners, supplemented by air cooling of the deflection mirrors. This
    also ensures reliable operation with applications requiring high laser powers"; "Air requirements: clean,
    filtered air, 20 l/min at ∆p < 2 bar"; "Water requirements: 5 l/min at ∆p < 0.1 bar, p < 4 bar".
  - SCANLAB's current product page: "Max. laser power (standard systems, 100 % duty cycle): 1500 W @ 1064 nm with
    air cooling".
- **What goes wrong:** without the air the 1,500 W figure does not apply, and SCANLAB publishes no figure for a
  head run without it.
  - Size: a 5 mm beam at 400 W is 4.1 kW/cm² at its center on each mirror. A mirror that absorbs 0.1 to 0.5 % takes
    0.4 to 2 W. With still air around it and little heat path through its shaft (about 0.045 W/K by my estimate)
    it settles 9 to 45 K above the head.
  - That is probably not damage for a clean dielectric mirror, but it can show as drift: SCANLAB's own figures are
    25 µrad/K and 80 ppm/K, so 20 K at a galvo is about 0.13 mm at the bed, most of check 8's 0.15 mm pass band.
    If a mirror turns out to be metal-coated (`process/README.md` notes the X mirror looks gold), it absorbs
    several watts and the air is not optional.
  - Shop air with oil or water in it is worse than no air: it goes straight onto the mirrors.
- **How I know:** read in the two SCANLAB documents and in the design's own I/O list; the temperature rise is my
  estimate, not a measurement.
- **Smallest fix:** put a clean, dry, oil-free air supply for the head's AIR port on the Jan 4 list: a coalescing
  filter and regulator if CB 154 has compressed air, otherwise a small oil-free compressor with a filter (roughly
  $100 to $200 either way, my estimate; argon from the cylinder would use more than a cylinder per long build).
  Add a flow check to the S1 or S2 checks, and when the head is open for F1, note each mirror's coating.
- **Who, when:** Sterling for the Jan 4 list; the cooling and commissioning owners before S2.

## 3. Checked and found fine

- Spot and depth of focus: 76.2 µm and 3.88 mm for a 5 mm beam, 50.8 µm and 1.72 mm for 7.5 mm (M² 1.1). Matches.
- Focus shift through 6 mm of fused silica: 1.861 mm. Off axis it is 0.07 mm astigmatic at 10°: negligible.
- Irradiance on the window and slide at 400 W: 11 to 16 kW/cm², about 1,300 to 1,600 W/cm. Fine for clean fused
  silica.
- The dump lens's geometry: virtual source 13.6 mm above the lens, 26.6 mm spot at 140 mm. Matches the design.
- Spot ellipticity and field flatness over the bars: the chief ray is at most 8° off vertical, about 1 %.
- The scan speed: SCANLAB's 2003 sheet lists 0.8 m/s marking and 5.0 m/s positioning as "typical speeds" at
  f = 163 mm. Scaled to f = 254.4 mm that is 1.25 and 7.8 m/s, so the 1.25 m/s hatch is exactly the head's typical
  marking speed, and 7 m/s jumps are under its positioning speed.
- Light returned into the fiber (`backreflect.py`, my own overlap integral, which equals its closed form): a
  mirror-like surface returns under 4 % of what it reflects into the core at 5 mm from the lens axis and under
  0.02 % at 8 mm, so the 15 mm keep-out more than covers the core; a smooth curved pool returns at most 0.8 % at the keep-out's edge, 1.6 W at 255 W and 2.6 W
  at 400 W, against the design's 4.1 to 4.65 W at 400 W. Same order; the design's is the higher.
  - IPG's YLR user guide (2012 copy) has a status bit for "High Back Reflection Level" and a fault that switches
    emission off when "the back reflected power exceeded the preinstalled maximal applicable level". It gives no
    limit in watts. So the first cost of a large return is a stopped build, not necessarily a damaged laser.
- The lens's own ghost foci against the mirrors: see F7.
- The laser's collimator: IPG's sheet gives a 5 mm affixed collimator as standard up to 400 W, with 2.5 and 7.5 mm
  options, and power tunable from 10 to 100 %. The design's 5 or 7.5 mm branches and its 40 W floor match.
- The window and lens coatings: Edmund lists #29-606 as NIR II on Corning 7980 fused silica, at most 1.0 %
  reflected per face from 800 to 1,550 nm, and its typical-transmission file for a 3 mm NIR II window gives
  99.44 % through both faces at 1,070 nm; #21-027 is a 1,064 nm V-coat, under 0.25 %, on the same glass. Both match the design's figures.

## 4. Not checked, and why

- Anything on the hardware: the collimator's beam diameter and collimation, the turret's contents, the mirrors'
  coatings, the galvos' real tracking error, the laser's interface and its back-reflection bit.
- The lens's glass type and absorption: not published (the maker's catalog says only "optical glass").
- IPG's limit for returned light: IPG publishes none. I did not redo issue 451's ray study; `backreflect.py` checks
  only its order of magnitude and its geometry.
- The galvo mirrors' coatings, their absorption and SCANLAB's power limit without mirror air: not published.
- SCANLAB's definitions of "marking speed", and what the head's PowerOK and TempOK lines trip on: not found in any
  SCANLAB document I could open. The 2003-era manual was not found.
- Any specification for the "-EOS" variant of the laser: none is published.
- Residual stress and bow of the 104 mm flat bars on the plate.
- The seam model (`seam_melt.py`) is conduction only, with a first-order galvo lag. It gives the size of the gap,
  not the defect; only a sectioned coupon does that.

## 5. For the other audits

- **Frame, box and beam tube:**
  - F10 is a decision for whoever owns MK-09 and MK-10: a level head, or a tilt that is drawn.
  - F3 needs a way to move the head a known millimeter (shims under the head plate's top flange are one way).
  - The tube's center section may need a facing cut after the hot focus is measured (F4). Do not fit the 3 to 5 mm
    spacer under the head that `process/README.md` R3.1 suggests (F7).
- **Scan controller and `ftctl`:**
  - F2's turned program has 811,753 vectors and up to 12,606 commands a layer, and PR 653's own review found the
    turned T3 program refused on 242 of 366 layers for short marks. The same rule causes both.
  - F5 needs either a parked exposure or a marked Ø0.5 mm circle at S2, close to the firmware's short-mark,
    still-exposure and long-gate rules (FW-5).
  - The committed off delay (0.5 ms) equals the head's tracking error; with no sky writing the gate drops 0.23 mm
    before a vector's end at 0.46 m/s of mirror speed (`inward_seam.py`, `seam_melt.py`).
- **Electrical:** SCANLAB's sheet asks for ±(15 + 1.5) V DC at up to 6 A each. Set the two supplies (not bought
  yet) so the head's connector sees 15 to 16.5 V under load, not 15.0 V at the supply's terminals.
- **Cooling:**
  - The head's mirror air (F13).
  - SCANLAB's water figures for the head are 5 L/min at under 0.1 bar of drop and no more than 4 bar. Kentek's for
    the dump are 2.83 L/min at 201 to 500 W and no more than 50 psi. The laser and the head's aperture need water
    before first light, and the chiller is not bought.
  - `README.md` §3.2 and `cooling/README.md` should say the same thing about series or parallel flow.
- **Powder and recoating:** the real layer is about 60 µm of powder, so a T3 layer needs about 290 mm³ of solid
  where the nominal 30 µm gives 171 mm³. Published layer depths run 1.7 to 5.5 times the step. Check the dose
  factor against that.
- **Gas:** with F2's extra scan time, three flat bars take 5.4 h at PR 562's recoat time, not 4.6 h.
- **Safety:** the collimator-to-head path and the dump's stand are inside the Class 1 claim. A dump target that
  fails (F5) reflects inside the closed box. With F1's lens in place the beam leaving the head is not the beam the
  enclosure was checked for.
- **Build modules (PR 562):** the upright bars' top runs about 85 to 95 K above the plate by my fin estimate (PR 562
  says 83 K). The strength to expect is in F9.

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
| `seam_melt.py` | melts the two halves of one turned hatch vector with the committed gate delays and a lagging mirror; reports the unmelted gap at the cut | steady track: 80 µm deep against `melt.py`'s 83 |
| `seam_figure.py` | draws `img/inward-seam-t3.png` from `inward_seam.py`'s counts | none |
| `published_sets.py` | energy per length, per volume and per spot diameter for the plan and for published AlSi10Mg sets; defocus at which the plan leaves the published window | none needed: arithmetic |
| `backreflect.py` | overlap of a returned beam with the fiber's mode for a flat and a curved reflecting surface; where a mirror-like return lands | numeric overlap equals the closed form (0.01246) |

Run each with Python 3 and numpy, scipy: `python <script>`; outputs go to `out/`.

## 8. Sources

Makers' documents, each read directly in the maker's own file (or an archived copy of it) unless marked:

- LINOS F-Theta-Ronar 4401-288-000-20 data sheet, Qioptiq/Excelitas, V4 2021.12 and V5 2025.09; Excelitas "Laser
  Material Processing" brochure (the optical-glass and fused-silica lens tables, the thermal focus shift page).
- SCANLAB "hurrySCAN 20, hurrySCAN 25" data sheet, 08/2003 (archived copy of scanlab.de's file), and SCANLAB's
  current hurrySCAN 25 product page. No manual for a 2003 head was found.
- IPG "YLR Series" data sheet (collimators, 10-100 % tunability, 0-50 kHz modulation); "YLR-Series User Guide"
  P21-010078 rev. A, 2012, in a third-party copy (status bit 3 and the back-reflection fault; read by a helper, not
  by me).
- Edmund Optics product pages for #29-606 and #21-027 and Edmund's typical-transmission file for NIR II on fused
  silica (read by a helper).
- Kentek "TRAP-IT Laser Beam Dumps Operation Manual", rev. 04/23 (archived copy).
- SCHOTT N-BK7 data sheet (internal transmittance at 1,060 nm; read by a helper).

Papers (the helper that searched them read each in full text unless marked):

- Thermal focus shift: [Faas et al. 2018](https://doi.org/10.1364/OE.26.026020);
  [Bonhoff et al. 2017](https://www.wlt.de/lim/Proceedings2017/Data/PDF/Contribution31_final.pdf);
  [Goossens et al. 2018](https://lirias.kuleuven.be/retrieve/523828);
  [Thiel et al. 2015](https://www.wlt.de/lim/Proceedings2015/Stick/PDF/Contribution257_final.pdf) (density values
  read off a figure); [Reijonen et al. 2024](https://doi.org/10.1016/j.addma.2024.104180) (abstract only).
- AlSi10Mg parameter sets and pools: [Van der Rest et al. 2025](https://doi.org/10.1016/j.msea.2025.148885);
  [Patel et al.](https://arxiv.org/abs/2105.07920); [Leis et al. 2021](https://doi.org/10.3390/ma14185255).
- Vector ends: [Englert et al. 2022](https://doi.org/10.1016/j.jmatprotec.2021.117331);
  [Martin et al. 2019](https://doi.org/10.1038/s41467-019-10009-2).
- Powder layer depth: Spierings and Levy, SFF Symposium 2009 (calculated);
  [Wischeropp et al. 2019](https://doi.org/10.1016/j.addma.2019.04.019) (abstract only);
  [Jansen et al. 2021](https://doi.org/10.1016/j.jmatprotec.2021.117305).
- Plate at 200 °C: [Van Cauwenbergh et al. 2021](https://doi.org/10.1038/s41598-021-85047-2);
  [Bosio et al. 2021](https://doi.org/10.1007/s11837-020-04523-8).

No publisher PDF is committed here; the links are to the publishers or to open copies.
