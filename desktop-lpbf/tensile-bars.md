# Printing a full sub-size ASTM E8 tensile bar: FT-1 and the full machine (issue #338)

**A design study only.** Nothing in the model changes here, because PR #266's D5 run owns the CAD. [Issue
#338](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/338) asks whether FT-1 ([PR 294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294))
or the full machine (PR 266) can print a full sub-size ASTM E8 flat tensile bar, which is 100 mm overall, and what it would take.
Sterling picks an option and a later run builds it.

**Built on 2026-12-09** (PR 266, [`decisions.md`](decisions.md) item 4 and
[what the tensile-bar modules moved](decisions.md#what-the-tensile-bar-modules-moved-2026-12-09)): B3 and the M50C as §10
has them, with §5.3's decisions. The checks changed five things from this study and settled a sixth:
- **The floor port** is 119 × 100 mm (not about 124 × 100), with its rebate at x ±67.5: at 124 mm the rebate cut into
  the inserts for the overflow bin's left brackets and one Z-flange screw. B3's plug keeps a 3.1 mm wall.
- **B3's bore** is 112.52 × 51.4 mm (not 112.4 × 51.4): a 3D thermal model of B3 found the hot plate's ends closing
  the 0.20 mm cold gap to −6 µm at build start. On 112.52 they keep 54 µm.
- **The window flange** is a Ø107 core with six screw lugs, and the cover slide is Ø100 (Edmund #29-621) in a drawer
  with a rounded back: a Ø132 flange ran into the layer camera's adapter, the LP port's cap and the reservoir's load cell.
- **Superseded by D8 (2026-12-09, [D8](decisions.md#d8-2026-12-09-the-window-b3-by-robot-no-prc-optics-or-control) item 2; [`modules.md`](modules.md) §2.1): the robot swaps B3 and its plate.** The clamps
  hang 44 mm lower, B3 has two zero-point arms of its own, its plate lifts straight out of a four-plunger detent, and
  the B3 plate fingers take the plate by its ends. By hand is the fallback. What D7 found:
- **B3 goes in and out by hand, between campaigns,** with the two zero-point clamps unbolted. B3 has no zero-point
  arms, and its 132.5 mm body can't pass the clamps' plates, the Z stage's bracket or the outlet plenum's KF-25 flange
  on the round modules' path.
- **B3's plate comes out by hand.** The robot's plate fingers close along x, and B3's plate is 112 mm along x, past the
  2F-85's 85 mm stroke; a plate in a rectangular bore can't take the bayonet's twist either. Run anyway, the drawbar job
  failed in all five MiR positions ([`robot-ops.md`](robot-ops.md), 2026-12-09). §10.3 had the fingers gripping it
  across its 51 mm; fingers turned to do that are not designed yet.
- **A 140 mm inlet slot** (233 + 47 L/min), which §3.2 found brings the 112 × 34 plate to 100 %, doesn't raise B3's
  slowest point on the new lid stack: its jet's fast edges fall outside the blanks' ends
  ([`b3_full_machine_cfd.md`](analysis/out/tensile/b3_full_machine_cfd.md)). The slot stays 120 mm.

One thing the checks left open, **closed in D8** ([D8](decisions.md#d8-2026-12-09-the-window-b3-by-robot-no-prc-optics-or-control) item 1: Edmund #29-631, Ø100 × 8 mm, safety factor 12.5): **the Ø100 × 5 mm window holds 1 atm at a safety factor of about 4.9** (`fea.py` case 7, simply
supported on its seat O-ring at Ø92), as §3.2's "about 5" said, but under the 6 that case asks of the window. 5.6 mm would make 6
([`decisions.md`](decisions.md#what-the-tensile-bar-modules-moved-2026-12-09)).

The numbers come from these scripts, all re-runnable. §10's three-bar scripts are listed there.

| Script | What it does | Output |
|---|---|---|
| [`analysis/tensile/plates.py`](analysis/tensile/plates.py) | the specimens, their blanks, what fits on each candidate plate, powder and build time | [`plates.md`](analysis/out/tensile/plates.md), [`plates.png`](analysis/out/tensile/plates.png) |
| [`analysis/tensile/optics_reach.py`](analysis/tensile/optics_reach.py) | scan angles and the clear diameter each opening in the lid or window stack needs, on both machines | [`optics_reach.md`](analysis/out/tensile/optics_reach.md) |
| [`analysis/tensile/cfd_cases.py`](analysis/tensile/cfd_cases.py), [`cfd_post.py`](analysis/tensile/cfd_post.py) | the full machine's cross-flow re-run in OpenFOAM for a 112 × 34 plate and a Ø120 plate | [`cfd.md`](analysis/out/tensile/cfd.md), [`cfd_planes.png`](analysis/out/tensile/cfd_planes.png); B on the fine mesh, [`cfd_fine.md`](analysis/out/tensile/cfd_fine.md) |
| [`analysis/tensile/ft1_cfd/`](analysis/tensile/ft1_cfd/) | FT-1's own purge-box CFD case (PR 294) with the plate and nozzle lengthened | [`ft1_cfd.md`](analysis/out/tensile/ft1_cfd.md) |
| [`analysis/tensile/sections.py`](analysis/tensile/sections.py) | side sections of option B on both machines: openings drawn and needed, the beam's envelope | [`sections.png`](analysis/out/tensile/sections.png) |

Costs are rounded to the nearest $500, with shop hours at $65/h, the BYU Prototype Manufacturing Lab's academic labor
rate and the base rate in [`outsourcing.md`](outsourcing.md). They are estimates built up from the BOM's own prices
(§3.4), not quotes. x is the recoat direction on both machines, and the gas crosses the plate along y.

## Short answer

- **The bar.** E8/E8M's sub-size flat specimen has these dimensions:
  - 100 mm overall;
  - a 10 mm wide grip;
  - a reduced section 6 mm wide;
  - a 25 mm gauge;
  - up to 6 mm thick.

  Printed as a blank and machined all over, it is a **104 × 13 × 8 mm block** (§1.3). Laid flat it stands 11 mm tall on
  a 3 mm base for the cut-off; upright it is 107 mm tall.
- **Neither machine can print it today.**
  - **Full machine:** the largest plate is the L75 (Ø75.8). The lid stack passes only r 22–34 mm of that plate
    ([`optics.md`](optics.md)), and the stroke is 40 mm.
  - **FT-1:** the plate is Ø40 and the stroke 15 mm.
  - **Small rounds:** E8M's are shorter, but none fits upright in either stroke. Laid flat, three Ø4 mm rounds (58 mm
    blanks) fit on the L75, but they reach past the r 22–34 mm that today's lid stack passes. None fits on FT-1's Ø40
    (§2).
- **Full machine: B, a 112 × 34 mm rectangular module in today's chamber.**
  - **What it gives:** two bars a build, laid flat. That takes 101 g of powder and about 2 h.
  - **What it can keep unchanged:**
    - the recoater: its dose line at x −90 and overflow at x +90 already span a 112 mm plate;
    - the scan head and lens: the bar ends need 0.33 rad of the galvo's ±0.35 rad;
    - the gas: today's 200 + 40 L/min holds both blanks at 2.5–3.2 m/s, 3 mm above the powder, 100 % of their area at
      2.5 m/s or more, on the coarse mesh and the fine one (§6).
  - **What changes:**
    - **the floor port**, from Ø96 to the union of the Ø96 and a rounded rectangle of about 124 × 46 mm, or one 124 × 100
      rounded rectangle, with an insert that keeps the round modules as they are (corrected in §10.3: a 124 × 46
      rectangle alone can't hold the Ø96 insert);
    - **a short rectangular module.** Flat bars need 11 mm of build, so it can have 20 mm of stroke and keep L75's rod and
      coupling;
    - **the lid stack**, opened from Ø36–56 to about Ø80–85 (a Ø4 in. window, a bigger cover slide, a slot-shaped field
      stop);
    - **the reservoir's outlet,** shortened to about 45 mm by an insert. Through 70 mm, half the dose line would lie
      beside the 34 mm plate (§3.2). It goes in the L, not the M: counting the heel, two bars need about 125 g, more
      than the M's 104 g fill (corrected in §10.3);
    - the zero-point clamps under the floor, which the module's body reaches.
  - **Cost and time:** about **$6,000–10,000**, 55–80 shop hours, and 4–6 weeks.
- **Full machine: C, a 110 mm stroke, is how to get Z-direction bars later.**
  - **What it gives:** six upright bars a build on the L75 inside what today's lid stack passes.
  - **What it costs to run:** 1.2 kg of powder and about 11 h a build.
  - **What it costs to build:** **$5,500–10,500**, a longer Z actuator, and a machine about 130–140 mm taller. That is
    over the Modula bay's 695 mm, though inside Kardex's 727.5 mm.
- **Full machine: A (Ø120) isn't worth it.**
  - **Gas:** at 267 + 53 L/min, with the chamber 44 mm deeper and a 160 mm inlet slot, only 69 % of the plate sees
    2.5 m/s. Three bar blanks see 82 %.
  - **Everything else:** it needs a new chamber frame, floor and lid, a 144 mm blade, new reservoirs, a bigger heater
    supply and a wider gripper.
  - **Cost:** about **$18,000–31,000** and 10–16 weeks.
  - **What it buys over B:** only a third bar.
- **FT-1: B, here called FT-1T, is the fastest way to tensile data.** It is a 112 × 34 mm plate in a new heated well
  block on FT-1's own Z stage.
  - **What it gives:** two flat bars a build.
  - **What can stay:**
    - the scan head and lens: the bars need 0.20 rad on galvo 1, whose limit is 0.26 rad;
    - the hopper's 46 mm blade, which already spans the plate's 34 mm;
    - FT-1's off-axis lens and its back-reflection rule: the bars stay 16 mm or more from the lens axis.
  - **What changes:**
    - the recoat stage, an X-LSM150B in place of the X-LSM100B;
    - a taller hopper, about 80 cm³ against today's ~30, or two refills a build;
    - a 120 mm nozzle at 72 L/min, and an exhaust collector that draws evenly along its width;
    - the window stack, which as drawn would clip the beam over a long plate by 10–22 mm: it needs a Ø4 in. window, a
      bigger cover-slide holder and a Ø80 beam tube.
  - **Cost:** about **$7,500–10,500**, or about $4,500–7,500 on top of FT-1 now that the X-LSM150B is in FT-1's first
    order (§5.4). It can follow FT-1's first coupons by 2–4 weeks, which is months before the full machine runs. FT-1
    is the machine that is built first ([`decisions.md`](decisions.md) item 1).
- **What I recommended:**
  - **FT-1T first.** It makes the first bars, laid flat (XY), machined and tested to E8.
  - **Full machine B, designed in before the module family is machined.**
  - **Full machine C** only when Z-direction properties are needed.
  - **No to A, on either machine.**
- **Decided (Sterling, 2026-12-09; §5.3):**
  - **FT-1T: yes,** with the X-LSM150B in FT-1's first order. §5.4 lists what that changes in PR 294's BOM: the stage
    is $3,004, $133 more.
  - **Full machine: B and C, both now,** with C designed in from the start.
  - **Z-direction data in the first year: yes.**
  - **The specimen: the sub-size E8 flat bar,** with the smaller plates kept for small batches and density cubes.
- **Three bars a build (§10).** Three 104 × 13 blanks, 3 mm apart, need a **112 × 51 mm** plate, 17 mm wider than two
  bars'. The gap doesn't control spatter; exposing the downstream bar first does.
  - **Full machine: three bars (B3).**
    - **Gas:** today's flow holds all three blanks at 2.50–3.24 m/s on the fine mesh, all of their area at 2.5 m/s or
      more. The downstream edge is at the criterion, where two bars have 0.03–0.05 m/s to spare.
    - **Scan head, lens and recoater:** no change.
    - **What changes:** the lid stack grows from two bars' Ø77–84 to about Ø80–88. The floor port is the union of the
      module and the Ø96, or a 124 × 100 rounded rectangle. The reservoir is the L, cut to a 70 mm outlet.
    - **Cost:** about **$6,500–11,500**, $500–1,500 over two bars, and the same 4–6 weeks.
  - **FT-1T: three bars (FT-1T3) work too.**
    - **What stays:** the X-LSM150B, the nozzle, the collector and the window.
    - **What grows:** the plate to 112 × 51 and the well block to 132 × 91.
    - **Gas:** at FT-1T's 72 L/min, the blank nearest the collector sees 2.25 m/s, 3 mm up. That is 0.1 m/s under two
      bars' far blank, and FT-1's own standard. At 86 L/min (1.2×), all three blanks are at 2.5 m/s or more over 99 %
      of their area or better, and the bed shear stays under the pick-up band's top except on 0.3 % of the plate,
      outside the blanks. 97 % of the fume is caught either way.
    - **Two bars at 86 L/min do a little better:** all of both blanks at 2.5 m/s or more, the far one 2.65 m/s at its
      slowest, and none of the plate over the band's top. So 86 L/min is FT-1's fix with two bars or three (§6.2),
      and the gas doesn't decide between them.
    - **What it needs:** five to seven 50 W heaters in all, which FT-1's 350 W supply carries at its limit; a hopper of
      about 120 cm³; and the recoat stage moved back about 12 mm.
    - **Cost:** about **$8,000–11,500** as §4.1 counts FT-1T ($500–1,000 over two bars), and the same 2–4 weeks. With
      the X-LSM150B now in FT-1's first order, FT-1T costs about $4,500–7,500 on top of FT-1, and FT-1T3 about
      $5,000–8,500.
  - **C: three upright bars fit on the M50,** inside today's lid stack, with up to six for the same 517 g a build.
    The L75 needs 1,165 g. The Z actuator is THK's stock KR2602A-0160. Cost: about **$5,000–10,000**.
  - **Standard parts:** three bars need none that two bars don't. The window is the one part outside a 1064 nm
    laser-line catalog: two bars already need more clear aperture than that line's largest, Edmund's Ø76.2 mm, gives
    (68.6 mm clear). The nearest catalog part is Edmund's Ø100 × 5 mm fused-silica window with a broadband NIR coat
    (#29-606, 90 mm clear, about $1,000), which covers two bars or three. Its coat reflects up to 1 % a surface at
    1064 nm, against a laser-line coat's 0.25 %, which still sends only milliwatts back to the laser. (An earlier
    draft named a Ø127 mm laser-line window; that part is Ø12.7 mm.)
  - **Smaller plates:** they still swap in beside the bar module. A 10 mm build of density cubes needs at least 26 g on
    the S25, 70 g on the M50, 138 g on the L75 and 36 g on FT-1's Ø40, and 15 g on a Ø25 sleeve, which would be new.
  - **What I recommend (§10.8):**
    - **full machine:** three bars;
    - **FT-1:** three bars if the plate is settled before the well block is cut, or else two bars and a second build;
      86 L/min of argon either way;
    - **C:** on the M50.

## 1. The specimen

### 1.1 E8/E8M's sub-size flat specimen

ASTM E8/E8M-25, the edition in force, Figure 1, sub-size column. The vendor copies of -25 and the snippets of -22 and
-13a that I could check give the same values. Since -22 the reduced section has been called the "reduced parallel
section".

| Dimension | Sub-size, mm [in.] |
|---|---|
| G, gauge length | 25.0 ± 0.1 [1.000 ± 0.003] |
| W, width of the reduced section | 6.0 ± 0.1 [0.250 ± 0.005] |
| T, thickness | ≤ 6 [0.25]: the thickness of the material |
| R, fillet radius, min. | 6 [0.25] |
| L, overall length, min. | 100 [4] |
| A, length of the reduced section, min. | 32 [1.25] |
| B, length of the grip section, min. | 30 [1.25] |
| C, width of the grip section, approx. | 10 [0.375] |

The figure's notes, paraphrased. I had no licensed copy of E8/E8M or of any ISO standard, so these and the table come
from vendor copies (Universal Grip Co., ZwickRoell) and search snippets of the standard. Check them against a licensed
copy before a drawing is released.

- **Taper:** the width may narrow gradually from the ends of the reduced section toward its center, each end at most
  1 % wider than the center. On this 6 mm specimen the two ends' widths may differ by at most 0.02 mm.
- **Symmetry:** the grip ends must be symmetric about the reduced section's centerline within 0.13 mm.
- **Thickness:** T is "the thickness of the test specimen as provided for in the applicable material specification".
  A printed blank has no product thickness, so T is a choice of up to 6 mm. This study sizes the blank for T = 6 mm;
  a 3 mm bar takes 3 mm off the blank's height ([`plates.md`](analysis/out/tensile/plates.md)).
- **Length and grips:** L is a minimum. For 6 mm wide specimens E8 suggests making L "as large as the material will
  permit, up to 200 mm", to help axial loading. Ideally the grips hold at least two thirds of B, 20 mm here, without
  reaching the fillets. On the plates in this study only the minimum, 100 mm, fits.
- **Smaller still:** this is the smallest rectangular specimen in the body of E8/E8M. Three miniature flats, with
  8.5, 4 and 2 mm gauges, have been in Annex A1 since E8/E8M-24 (§1.4).

### 1.2 Small-size round specimens

E8/E8M Figure 8. E8 (inch) uses a gauge length of 4D and E8M (metric) 5D. Values in mm:

| D | D tolerance | G, E8 (4D) | G, E8M (5D) | R, min. | A, min., E8 / E8M |
|---|---|---|---|---|---|
| 12.5 | ± 0.2 | 50.0 ± 0.1 | 62.5 ± 0.1 | 10 | 56 / 75 |
| 9 | ± 0.1 | 36.0 ± 0.1 | 45.0 ± 0.1 | 8 | 45 / 54 |
| 6 | ± 0.1 | 24.0 ± 0.1 | 30.0 ± 0.1 | 6 | 30 / 36 |
| 4 | ± 0.1 | 16.0 ± 0.1 | 20.0 ± 0.1 | 4 | 20 / 24 |
| 2.5 | ± 0.1 | 10.0 ± 0.1 | 12.5 ± 0.1 | 2 | 16 / 20 |

The same sources as §1.1, plus Laboratory Testing Inc.'s drawings for the inch values. The diameter tolerances for
the 12.5 and 9 mm rounds are unconfirmed.

- **Small sizes need agreement.** Diameters under 6 mm are for material too small for the larger specimens, or by
  agreement, and they take suitable equipment and more skill. A Ø4 or Ø2.5 round is therefore a specimen to agree
  with the tester, which decision 4 already asks for (§5.3).
- **Taper:** the diameter may narrow toward the center, each end at most 1 % larger. The center is the controlling
  dimension.
- **Alignment matters more as D shrinks.** Earlier editions put the bending that 0.025 mm of eccentricity adds at about
  3.2 percentage points of stress on a 6 mm round. That scales as 1/D, so it is about 5 points on 4 mm and 8 on 2.5 mm
  (my arithmetic). The load train's alignment is checked per ASTM E1012.
- **Ends.** Figure 9 details ends only for the 12.5 mm round and lets the small sizes use similar ones. Practice:
  - **Laboratory Testing Inc.'s drawings:**
    - 0.250 in. (6.35 mm) 4D rounds: 3/8-24 UNF ends, 76.2 mm overall, from 12.7 × 12.7 × 102 mm stock;
    - 0.160 in. (4.06 mm) rounds: 1/4-28 ends, 50.8 mm overall;
    - 0.113 in. (2.87 mm) rounds: 10-32 ends, 31.8 mm overall.
  - **DIN 50125 form B,** the threaded rounds that go with ISO 6892-1: B 6 × 30 has M10 ends and is at least 60 mm
    overall; B 4 × 20 has M6 ends and is at least 40 mm overall.
  - **NIST IR 8234** machined 2.5 mm LPBF rounds with grooved grips from printed Ø6.5 × 37 mm cylinders.
- **Aluminum:** ASTM B557 (B557M in metric) is the tension method for aluminum products, "derived from Test Methods
  E8".

### 1.3 Blanks, stock and footprints

No standard I could read gives a machining allowance for an LPBF blank. ISO/ASTM 52908:2023 has clauses on machining
allowances (6.5.2) and on specimen geometry and surface quality (7.3.3), but I could not read them. Published practice:

| Source | Material and blank | Stock a side |
|---|---|---|
| Hitzler et al. 2017 | 316L flats (DIN 50125 E 5 × 10 × 40), milled | 0.4 mm |
| NIST IR 8234 (2019) | 17-4PH, 2.5 mm rounds | 0.5 mm |
| Dzugan et al. 2024 | 316L rounds, Ø8 machined to Ø7 | 0.5 mm |
| VTT report VTT-R-03160-16 (2016), after VDI 3405 Part 3 | H13 test prints | sound metal after 0.5 mm; rule of thumb 1 mm or more, and more on downskin and inclined faces |
| Sert et al. 2020 (search snippet only) | AlSi10Mg rounds | 1 mm |

So the blanks here carry:

- **1 mm a side** on the flat bar's thickness and on the rounds' grip diameter;
- **1.5 mm a side** on the flat bar's width, which is what a 34 mm wide plate leaves for two blanks;
- **2 mm on each end;**
- **a 3 mm base** under every blank, for the wire-EDM or band-saw cut off the plate.

The blanks are plain blocks rather than near-net dog-bones. NIST IR 8234 found the machining effort the same for plain,
oversize and near-net blanks and recommends plain ones, and a block is easy to hold in a vise. The rounds' lengths are
this study's sketch. The Ø6's 72 mm lies between DIN 50125's 60 mm minimum and Laboratory Testing Inc.'s 76.2 mm; the
Ø4 and Ø2.5 are a few millimeters longer than either source's, which costs nothing on these plates.

| Specimen | Net: length, grip (mm) | Blank (mm) | Flat (XY): footprint, height | On edge (XZ): footprint, height | Upright (ZX): footprint, height |
|---|---|---|---|---|---|
| E8 sub-size flat, T 6 | 100, 10 wide | 104 × 13 × 8 | 104 × 13, 11 | 104 × 8, 16 | 13 × 8, 107 |
| E8 sub-size flat, T 3 | 100, 10 wide | 104 × 13 × 5 | 104 × 13, 8 | 104 × 5, 16 | 13 × 5, 107 |
| E8M round, D 6 (G 30) | 72, Ø10 | 76 × 12 × 12 | 76 × 12, 15 | as flat | 12 × 12, 79 |
| E8M round, D 4 (G 20) | 54, Ø8 | 58 × 10 × 10 | 58 × 10, 13 | as flat | 10 × 10, 61 |
| E8M round, D 2.5 (G 12.5) | 40, Ø6 | 44 × 8 × 8 | 44 × 8, 11 | as flat | 8 × 8, 47 |

Heights include the 3 mm base. The flat bar's 104 mm sets every plate size in this study: laid flat it needs only 11 mm
of build, but upright it needs 107 mm, against strokes of 40 mm (full machine) and 15 mm (FT-1). The Ø6 round still
needs 76 mm laid flat and 79 mm of stroke upright.

### 1.4 What the AM standards and literature expect

**Orientation names.** ISO withdrew ISO/ASTM 52921:2013 in 2023 in favor of ISO 17295:2023, and the coordinate terms
now sit in ISO/ASTM 52900:2021: the origin at the center of the plate, +Z up and normal to the layers, +X along the
machine's front. A specimen is named by the axis along its longest dimension, then the next. This study writes a flat
bar as XY, a bar on edge as XZ and an upright bar as ZX; the three-letter form of 52921 adds the third axis (XYZ, XZY,
ZXY). Here x is the recoat direction, as everywhere in this study, so a test report should say how that maps onto the
machine's front.

**Qualification standards.**

- **NASA-STD-6030 (2021), AM requirements for spaceflight systems:**
  - **Witness specimens:** 6 tensile per independent build for part classes A1 to B4 and 2 for class C, or 4 per build
    in continuous production. "Sample direction should be chosen from the most process-sensitive orientation
    (typically the Z-direction)."
  - **Machined:** the commentary recommends "that all samples be fully machined", except for surface-dependent tests
    such as fatigue, and that the witness specimens' direction, size and shape match the qualification specimens'.
  - **Qualification:** a qualified material process (QMP-A, B or C) needs 15, 15 or 6 machined tensile specimens per
    E8/E8M, spread over the build area and the process extremes. A Sub-QMP, and the statistical-process-control build
    that continuous production repeats every 60 days, need 10, 10 or 4. A small plate can spread a set over several
    builds.
  - **Allowables:** "Test specimens are machined to represent bulk AM material and are tested according to ASTM
    E8/E8M", at least 100 of them.
  - **Size** is not fixed, but it must stay the same, and a non-standard geometry is an effect to characterize.
- **NASA-STD-6033 (revalidated 2026-01-07), AM equipment and facility control:**
  - It sets no specimen counts of its own; a machine is qualified through a 6030 QMP.
  - It dedicates a powder machine to one material (EFCR-5), but its commentary expects tailoring for machines designed
    for quick material changes, which both of these are.
  - It calls for optical calibration at the center and the extremes of the build area every 90 days.
- **NCAMP ND-ME 001 (Wichita State NIAR, 2025), LPBF operational qualification:** at least 9 tensile specimens, at
  least 3 per laser, "vertical with a minimum of 3 horizontal". The qualified build area ends 5 mm outside the outermost
  specimens, so on a small plate the bars belong near the edges.

**AM test and material standards.**

- **ISO/ASTM 52927:2024** replaced ASTM F3122-14, and ASTM sells it as F3122-24. It sends tension tests to E8/E8M or
  ISO 6892-1, asks for the test direction relative to the build direction for every result, and asks for the part's
  property-changing post-processing to be applied to the specimens too.
- **ISO/ASTM 52909:2024** (orientation and location dependence of PBF metal properties): specimens may be net shape,
  near-net or cut from a part, and the report gives their location and orientation and the scan strategy.
- **ISO/ASTM 52908:2023** (post-processing, inspection and testing of PBF parts) covers machining allowances,
  orientation in the build space and specimen surface quality. I could not read it.
- **ASTM F3318-18, AlSi10Mg by PBF:** tension per E8/E8M, elongation over 4D. Its Table 2 gives one set of minima for
  the X, Y and Z directions, with no statistical significance for design. As quoted on a vendor data sheet:

  | Condition | UTS, MPa | YS, MPa | Elongation, % |
  |---|---|---|---|
  | As built | 413 | 220 | 4 |
  | Stress relief SR1 (about 285 °C) | 241 | 138 | 10 |
  | Stress relief SR2 (about 190 °C) | 345 | 207 | 4 |
  | T6 | 345 | 207 | 5 |
  | HIP + T6 | 276 | 207 | 10 |

  The same sheet gives a build-platform limit of 95 °C unless agreed. Both machines' plates run hotter: the full
  machine's L75 reaches 214–221 °C at the start of a dense build ([`heat.md`](heat.md)), and FT-1T's well block is
  heated too. So bars from either machine meet F3318 only by agreement, and the plate's temperature belongs in every
  report.
- **F3184 (316L), F3055 (IN718) and F3001 (Ti-6Al-4V ELI):** tension per E8/E8M. Specimen location, orientation and
  counts are left to supplier and purchaser.
- **Miniature specimens:**
  - E8/E8M Annex A1 (2024) adds three miniature flats, 25, 15 and 8 mm overall.
  - ISO/TS 6892-5:2025 adds flats and rounds 23 to 70 mm overall, and says its results are not directly reproducible
    with ISO 6892-1's.
  - The F42 interlaboratory study behind the annex found more scatter as specimens shrink, and recommends at least
    5 tests.
  - These fit FT-1's Ø40 plate today, but they are not the full sub-size bar the issue asks for.

**Does testing as built or machined matter? Yes.** An as-built surface makes a bar read weaker and less ductile, mainly
because its roughness inflates the measured cross section, and the effect grows as the bar shrinks.

- **316L rounds** (Dzugan et al. 2024): as-built Ø8 mm bars gave 479 MPa yield and 535 MPa UTS, machined Ø7 mm bars
  497 and 553 MPa. As-built miniature flats read about 10 % low across five labs (461–481 against 518–540 MPa UTS).
- **IN718:**
  - Bass et al. 2022: most of the as-built shortfall was the error in the gauge diameter. Correcting it for the
    roughness depth brought UTS within 1 % of machined.
  - NRC Canada (2024), on vertical Ø4 mm E8M sub-size rounds: machined and hybrid surfaces gave about 10 % more
    ductility at room temperature than as-built.
- **AlSi10Mg:**
  - Tradowsky et al. 2016: machining raised strength over the as-built surface, though HIP + T6 bars met the required
    properties without it.
  - Sandia's high-throughput study (JOM 2021, over 500 tests across powder reuse, plate location and specimen size)
    traced its trends to porosity and a surface crust.
- **Size:**
  - Sandia (Addit. Manuf. 2020), on vertical as-built 316L gauges 0.4–6.25 mm wide: yield, UTS and modulus fell by
    nearly half from 6.25 to 0.4 mm with no change in hardness or microstructure, which points at the surface.
  - Leicht et al. 2021: 1 mm thick as-built bars had the lowest yield, and 3 mm bars matched standard specimens.
  - Machined miniatures agree with standard specimens in strength (Dzugan et al. 2022, IN718), but not in elongation,
    which depends on the gauge's geometry.

So machine every bar whose numbers will be compared with E8 data, with F3318 or with another lab, as NASA-STD-6030
recommends. Test as-built bars only to measure the surface's effect, and label them so.

**Orientation matters too, for AlSi10Mg mostly in elongation.**

- Kempen et al. 2012, AlSi10Mg as built: UTS 391 ± 6 MPa flat against 396 ± 8 MPa upright, but elongation 5.55 ± 0.4 %
  against 3.47 ± 0.6 %.
- Hitzler et al. 2017, 316L in seven orientations: horizontal bars reached 634–644 MPa UTS and 33–43 % elongation,
  vertical ones 512–530 MPa and 12–17 %.

Flat bars therefore give the best case, while qualification asks for the worst, which is usually Z (§5.2).

**How many, and what to report.** E8/E8M doesn't fix a count. Five bars per condition is what the F42 study recommends
for miniatures and a sensible floor here; NASA-STD-6030's counts are above. ISO/ASTM 52927 and 52909 and
NASA-STD-6030 together ask a report to carry:

- the direction relative to the build;
- the bar's location on the plate;
- the scan strategy and the plate's temperature;
- the powder lot and its reuse;
- every post-process: stress relief, heat treatment, machining.

## 2. What limits each machine today

| | Full machine (PR 266) | FT-1 (PR 294) |
|---|---|---|
| Largest plate | L75, Ø75.8 in a Ø76.2 honed bore ([`modules.md`](modules.md) §2) | Ø40 (Ø39.8 in a Ø40.00 bore); the build area is Ø30 |
| Stroke | 40 mm ([`cad/module_params.py`](cad/module_params.py) `BUILD_STROKE`) | 15 mm (X-VSR20A, 20 mm travel) |
| Scan reach | ±56 mm (basiCube 20, ±0.35 rad at f = 160); the FTH160-1064's field is 110.6 mm square | about the lens axis, which sits 30 mm in front of the plate center: x ±66 mm (galvo 1, ±0.26 rad at f = 254.4), y ±78.5 mm (the LINOS's flat field) |
| What actually stops a 100 mm bar | the plate, then the lid stack: the Ø36 field stop passes r 22–34 mm, depending on k, and the Ø42.5 cover slide and the Ø42 window flange bore r 27–41 mm ([`optics_reach.md`](analysis/out/tensile/optics_reach.md); optics.md §9.3) | the plate; then the Ø44 cover-slide holder, the Ø45.72 window and the Ø54 beam tube, sized for the Ø40 plate with 3–7 mm to spare |
| Recoat | dose line at x −90, park −106, overflow x 90–110; a 104 mm blade; reservoirs S, M and L with 45, 70 and 95 mm slots | a 20 × 46 mm hopper-blade on an X-LSM100B (101.6 mm travel), parked at x −31 and +36 |
| Gas | 120 × 8 mm inlet slot, 200 L/min plus 40 L/min through the upper slot | 45 × 4 mm slot nozzle, 27 L/min |

The decision record already says it: "a 100 mm sub-size ASTM E8 flat bar fits none of the three" modules
([`decisions.md`](decisions.md) item 4).

What fits today, from [`plates.md`](analysis/out/tensile/plates.md). Blanks are kept 3 mm in from the plate's edge and
2 mm apart. On the full machine they are also kept inside the radius today's lid stack passes at the low end of k
(22.5 mm), and on FT-1 16 mm or more off the lens axis.

| Plate | Sub-size flat bars, flat | upright | Ø6 rounds flat / upright | Ø4 rounds flat / upright |
|---|---|---|---|---|
| Full machine, L75 | 0 | 6, if the stroke were 107 mm | 0 / 4 | 0 / 6 |
| FT-1, Ø40 | 0 | 4, if the stroke were 107 mm | 0 / 2 | 0 / 4 |

None of the rounds fits upright in either stroke today: the Ø4 round's blank stands 61 mm tall and the Ø6 round's 79 mm.
If the lid stack passed the L75's whole plate, three Ø4 rounds would lie flat on it.

## 3. Full machine (PR 266)

Three options, each drawn in §8:

- **A:** a Ø120 round module, Ø119.6 plate.
- **B:** a 112 × 34 mm rectangular module, laid along x (the recoat direction), in today's chamber.
- **C:** the L75 with a 110 mm stroke, for upright bars.

The fourth option in the issue, FT-1's plate and stages enlarged, is FT-1's own option B (§4).

### 3.1 Option A: a Ø120 round module

- **Scan field.**
  - **What stays:** f = 160 mm, the basiCube 20 and the 96 µm spot. Three 104 × 13 blanks need 0.325 rad on the x
    galvo, whose limit is ±0.35 rad.
  - **The rim isn't scannable.** Beyond x or y = ±55.3 mm the plate lies outside both the lens's field and the galvo's
    ±56 mm, so about 5 % of a Ø120 plate can't be reached. Scanning the whole plate takes the FTH254-1064 (156.7 mm
    field), whose spot is 152 µm unless the collimator goes from 2.5 to 4 mm.
  - **The field stop goes.** The drawn Ø36 stop becomes an 80 × 35 mm slot.
- **Window.** The drawn Ø2 in. window (Edmund 38-990, 45.72 mm clear) must pass 76 × 34 mm over the three blanks (Ø82 if
  round; Ø87 for the plate's edge at k 0.33), so it becomes a Ø4 in. window.
- **Chamber and lid.**
  - **The chamber grows 44 mm in y,** to 280 × 234 mm inside: a ±72 mm dose line has to clear the recoater's drive on the
    back wall, as the L75's ±50 mm line did when the chamber went from 150 to 190 mm deep.
  - **That means new parts:** a new through-frame, floor and lid, and a new door seal and floor seal.
  - **Every opening in the lid grows to Ø80–87:** the lid bore, the drawer, the cover slide (§7).
- **Recoater and reservoirs.**
  - **Blade:** 104 → about 144 mm. The recoater's FEA (load case 4) has to be re-run.
  - **New blade cartridges.**
  - **An XL reservoir** with a 140 mm slot. A 15 mm build on Ø120 doses 410 g, more than the L reservoir's ~315 g.
  - **A longer overflow slot and bin.**
- **Gas (re-run, §6).**
  - **The case:** the chamber 44 mm deeper, a 160 mm inlet slot, 267 + 53 L/min (the same speed through the slot as
    today's 200 + 40 L/min).
  - **The result:** only **69 % of the Ø120 plate and 82 % of three bar blanks** are at 2.5 m/s or more, 3 mm up
    (2.15–3.51 m/s). The far corners downstream fall to 2.2 m/s.
  - **What it would take:** something like 350 L/min or a taller slot. The pressure drop is already 704 Pa, against
    today's 587 Pa, so the blower has to be checked too.
- **Heater and uniformity.**
  - **Losses:** the module would lose about 1.6 times the L75's (perimeter scaling), about 115–155 W at 200 °C.
  - **Heaters:** 8–10 × 50 W.
  - **Power:** that is past the 24 V, 350 W supply and the 16 A heater lead.
  - **Uniformity:** not modeled.
- **Piston and seals.**
  - **Bore:** a Ø120 honed bore in a 5 in. 316 tube.
  - **Bore seal:** a Ø120 felt and PTFE seal.
  - **Port seal:** the floor port grows to about Ø130–140. The spigot O-ring's friction rises from 132 N (robot-ops.md) to about 180–195 N
    (est.), which is more than the 167 N the robot can push in the pull-out pose.
  - **Plate mount:** a drawbar, because L75's bayonet lugs already yield ([`hot-swap.md`](hot-swap.md)).
- **Oxygen and pump-down.** The chamber's 6.4 L grows to about 7.9 L, so each pump cycle takes about 13–23 % longer:
  roughly 4.5 min instead of 3.9 min.
- **Powder and time.** Three bars a build: 298 g and 2.9 h.
- **What breaks.**
  - **Robot:**
    - the plate fingers need a 116–126 mm opening, against the 2F-85's 77 mm (est.), so a 2F-140 is needed;
    - the zero-point clamps have to move out to 114–119 mm from the axis (est.; they are at 105–108 mm now);
    - the module overlaps the Z flange and the actuator;
    - the swap path, the clamps' arms, the process section's layout on the VLM tray and its mass all change.
  - **Re-checks:** every check in §9 has to be re-run.
- **Cost and schedule.** About **$18,000–31,000**: $8,000–15,000 in parts and 150–250 shop hours. That is **10–16
  weeks**, and the CAD and every analysis have to be redone.

### 3.2 Option B: a 112 × 34 mm rectangular module in today's chamber

The plate lies along x, the recoat direction, so the gas crosses its 34 mm width. It holds two 104 × 13 blanks, 2 mm
apart, 3 mm from the edges.

- **Scan field: no change.** The blanks' ends need 0.325 rad on the x galvo (limit ±0.35 rad) and lie inside the lens's
  ±55.3 mm. The spot stays 96 µm and lengthens by 0.6–2.1 % at the bar ends (k 0.33–0.62); the chief ray reaches the
  plate at 6–12°.
- **Field stop.** The Ø36 stop becomes a **slot about 80 × 25 mm**, because the beam over the two blanks is 79 × 24 mm at
  z 131–136 (k 0.33–0.62, < 0.1 % clipped).

  A slot still does what the stop is for: it blocks the field outside the bars. It is one more per-module insert, like
  M50's Ø41 (S25 and L75 keep the fixed Ø36; optics.md §9.3), and BOM F5 already budgets three.
- **Window.** The beam is 76 × 23 mm at the window's clear aperture (Ø79 if round), against the drawn Ø45.72. Two ways to
  pass it:
  - **A Ø4 in. fused-silica window**, AR 1064. Under 1 bar across a Ø96 clear aperture, 5 mm of fused silica gives a
    safety factor of about 5 (Edmund's formula, modulus of rupture 50 MPa), so the drawn 9.5 mm is ample. *Checked
    2026-12-09 (§10.7):* Edmund 38-990's 1064 nm laser-line family stops at Ø76.2 mm, so the nearest catalog part is
    Edmund's Ø100 × 5 mm NIR II window (#29-606), with a broadband coat.
  - **A rectangular window about 90 × 40 mm.**

  Either way the window flange's bore grows from Ø42 to about 78 × 23 mm, or Ø81 if round, and the retaining ring from
  Ø44 to about 77.
- **Chamber and lid.**
  - **The chamber doesn't change.**
  - **The lid's openings do:**
    - the lid bore goes from Ø56 to about 81 × 24 (Ø84);
    - the drawer opening from Ø46 to 80 × 24;
    - the cover slide's clear aperture from Ø42.5 to 80 × 24. That is a Ø3.5–4 in. slide, or a rectangular one about
      90 × 35 mm, in a wider drawer, with the gas knife across the slide lengthened to match.
  - **The layer camera** has to see a 112 mm plate, so check it in `analysis/optics/layer_camera.py`.
- **Recoater: no change. Reservoir: the M, with its outlet shortened to about 45 mm.**
  - **Travel:** the dose line at x −90 and the overflow at x 90–110 are 34 mm beyond each end of the plate.
  - **Blade:** the 104 mm blade spans the plate's 34 mm width.
  - **Reservoir:** the dose line is as long as the reservoir's outlet slot ([`modules.md`](modules.md) §3), and the M's is
    70 mm, twice the plate's width. The powder beside the plate goes to the overflow.
    - **By the repo's rule** (1.8 × the bed volume), two bars dose 101 g (75 cm³, 6.9 cm³ for each mm of build). The M is
      filled to 80 % of its 97 cm³, 104 g ([`modules.md`](modules.md) §3.1), so that leaves 3 g.
    - **Scaled by the dose line instead,** from how the 1.8 factor sits on the round plates (Ø50 under 70 mm, Ø75 under
      95 mm), a 70 mm line takes about 120–130 g for the same build: more than the M holds. A 45 mm line, as the S
      reservoir's, takes about 75–85 g.
    - **So B gets an insert** that blocks the ends of the M's slot down to about 45 mm, or a fourth reservoir like the M
      with the S's outlet. The L reservoir with the same insert would hold two to three builds.
    - **Corrected 2026-12-09 (§10.3):** with the heel left in the dosing path (about 19 g, est.), two bars need about
      125 g, more than the M's 104 g. So B takes the L with the 45 mm insert. Bars 3 mm thick need 8 mm
      of build and about a quarter less powder.
- **Gas: no change for the bars** (§6).
  - **Today's flow:** 200 + 40 L/min through the 120 mm slot holds both blanks at 2.61–3.21 m/s, 3 mm above the powder,
    **100 % of their area at 2.5 m/s or more**. The whole rectangle is at 97 %: its downstream corners are at 2.1 m/s.
  - **On the fine mesh** the blanks are still at 100 %, but their slowest point falls to 2.53 m/s, along the downstream
    blank's far edge, so the margin is small (§6.1).
  - **For the whole plate:** a 140 mm slot at 233 + 47 L/min brings the rectangle to 100 % for 641 Pa (+9 %). Only a
    full-plate build needs it.
- **Heater and uniformity.**
  - **Losses:** the plate's area is 38 cm² against the L75's 45, but its perimeter is 22 % longer. By perimeter scaling
    from the L75's 72–98 W it loses about **88–120 W at 200 °C**.
  - **Heaters:** 6 × 50 W, which the 24 V, 350 W supply just carries.
  - **Uniformity:** the plate's ends will run cooler than its middle. `thermal_module.py` is axisymmetric and can't say
    by how much, so B needs a 3D thermal model.

    A hand estimate puts it at a few kelvin:
    - each end face (34 × 24 mm of plate and block) loses about 12 W at the edge flux that 100 W over the whole
      perimeter implies;
    - carrying that 12 W about 20 mm through 6061 (167 W/m·K) costs about 2 K.
    - So with heaters spread along the block, the ends run roughly 1–3 K under the middle.
    - For scale, the repo's axisymmetric model puts the L75's 6061 plate edge 1.9–2.3 K under its center, with 65–75 %
      of the heat leaving through the gaps at the edge ([`thermal.md`](analysis/out/thermal/thermal.md)).
  - **Laser heat:** two bars are a dense layout (71 % of the plate). At [`heat.md`](heat.md)'s process set they put
    about 104 W into the plate, the same as a dense L75 build. A flat bar's 11 mm all sit at the start of the stroke,
    where heat.md finds dense L75 builds at **214–221 °C whatever the cooling**. So plan on its third control change: a
    dwell when the plate passes the set point, and the plate thermocouple logged every layer.
- **Piston and seals.**
  - **The bore** can't be honed. Cut it by wire EDM in a 316L block (112.4 × 34.4 mm with R5 corners), or mill it in a
    6061 block with a lined bore.
  - **The plate's PTFE wiper and the head's felt and PTFE scraper** are cut to the rounded rectangle; the corners are
    where powder gets by.
  - **The plate mount:** a plate in a rectangular bore can't turn, so the bayonet becomes a drawbar or two screws.
  - **The floor port** becomes a rounded rectangle about 124 × 46 mm, sealed with the 3.53 mm cord the floor already
    uses, in place of the 2-238 radial O-ring. To keep S25, M50 and L75 as drawn, the port takes an insert with a Ø96
    bore. **Corrected 2026-12-09 (§10.3):** a 124 × 46 rectangle can't hold a Ø96 insert, so the port is the union of
    the two shapes, or one rounded rectangle about 124 × 100 mm. The robot doesn't need to handle it, because module
    swaps are by hand between campaigns ([`modules.md`](modules.md) §2).
  - **Stroke:** flat bars need 11 mm. B can be a **short module with 20 mm of stroke**: its body ends about 20 mm higher
    than L75's, and it keeps L75's rod, rod end and Z coupling.
- **Oxygen and pump-down: no change.**
  - **Volume:** the chamber's volume doesn't change, so neither does the pump-down: about 3.9 min a cycle, 12 min for three.
  - **Seal:** the port seal grows from ~302 to ~340 mm, about a 1 % rise in the machine's permeation.
- **Powder and time.** Two bars: **101 g** of powder dosed and **about 2.2 h** (1.1 m/s, 182 µm hatch, 30 µm layers,
  8 s recoat).
- **What breaks.**
  - **Under the floor.** B's body is at least x ±59 (the round modules' are at most ±41). The zero-point clamps' inner edges are at
    x +56 and −58, and the module's exit lane is x ±53 ([`hot-swap.md`](hot-swap.md) §3.2a). A 20 mm-stroke body that
    ends above the clamp plates (z −89) may clear them; `interference.py` with B drawn will say. If it doesn't, the clamp
    plates move out about 8 mm (two plates, four posts and six arms re-made), or B is held by screws and swapped by hand.
  - **The robot.**
    - **Plate:** the 2F-85 grips B's plate across its 34 mm (the fingers open to 40), but the plate job's path and
      capture are re-planned for a plate that can't turn.
    - **Module:** the module job, which runs only in simulation, doesn't apply.
  - **The VLM tray: no change.** The machine is no taller (581 mm) and no wider.
  - **Assembly:**
    - **M16** grips the body across its 40 mm width, which suits the 2F-85.
    - **C10**, the module into the port, has a longer seal to push past.
- **Cost and schedule.** About **$6,000–10,000** (§3.4), 55–80 shop hours, **4–6 weeks** from the go. The wire-EDM bore
  and the window take 1–2 weeks each from outside, alongside the shop work. Add one design run: the CAD, `interference.py`,
  a 3D thermal model and the drawings.

### 3.3 Option C: the L75 with a 110 mm stroke, for upright bars

- **Scan field, window, lid and chamber: no change.**
  - **Bars a build:** upright blanks are 13 × 8 mm, so six fit inside the radius today's lid stack passes at k 0.33
    (22.5 mm). Sixteen would fit if the lid stack were opened as in B.
- **Recoater and reservoirs.**
  - **Powder:** a full 107 mm build on the L75 doses **1,165 g**, about four L reservoirs. So either the reservoir is
    refilled 3–4 times during a build, or the reserved KF-16 side port gets a reservoir of 500 cm³ or more with an auger
    ([`modules.md`](modules.md) §3).
  - **Overflow:** the bin's 221 cm³ fills after about 61 mm of L75 build, so it needs emptying during the build or a bigger
    bin.
- **Gas: no change.**
- **Heater: no change at the start; re-check the end of the stroke.**
  - **Layout:** six upright bars are a sparse layout (14 % of the plate).
  - **The deep end:** the module's tube and rod grow 70 mm, so the losses at the end of a 110 mm stroke differ from those
    at 40 mm. Re-run `thermal_module.py`.
- **Piston, seals and Z.**
  - **Module:** the honed bore is 70 mm longer (a 12 in. blank), and ROD_L goes from 91 to 161 mm.
  - **Z travel:** 53 → 120 mm, more than the KR2602A-0110's 110 mm, so a longer KR26 is needed.
- **Oxygen and pump-down.**
  - **Gas volume:** a few tenths of a liter more inside the module.
  - **Moisture:** 1.2 kg of powder in the chamber carries eight times the water of
    [`vacuum-and-purge.md`](vacuum-and-purge.md)'s 150 g case, so drying the powder matters more.
- **Powder and time.** Six bars: 1,165 g and about 11 h, most of it recoating 3,567 layers.
- **What breaks.**
  - **Height:** the module grows downward from 141 to 211 mm, and on the swap path its rod end drops to z −251, 39 mm
    below the tray top. The actuator sets the rise, though: a KR26 long enough for 120 mm of Z travel puts its bottom at
    about z −340, about 128 mm below the tray top. So the machine has to rise about 130–140 mm, to about
    **710–720 mm**.
  - **The VLM:** that is over the Modula bay's 695 mm, though inside Kardex's published 727.5 mm.
  - **The guard:** the margin through its opening at the exit drops from 88 to about 18 mm.
  - **Re-checks:** the service loop, the Z limit sensor, the motion ranges, the thermal model and the tip margin.
- **A cheaper variant, C′: 70 mm of stroke, for E8M's Ø4 mm round standing up.** Its blank is 10 × 10 × 61 mm.
  - **Z:** the travel becomes about 83 mm, inside the KR2602A-0110.
  - **Height:** the rod end on the swap path comes to about z −211, 1 mm above the tray top. So it may need no rise at
    all; `interference.py` decides.
  - **The catch:** it gives Z data only on a Ø4 mm gauge (§1.2).
- **Cost and schedule.** About **$5,500–10,500**, 40–70 shop hours, **4–7 weeks** (C′ needs about half the parts).
  - **Parts, $3,000–6,000:**
    - a longer KR26, $1,000–1,500 (BOM M3 has the 110 mm one at $923–1,113);
    - a 12 in. L75 tube, bored and honed, $400–900;
    - a side reservoir with an auger, $1,000–2,500;
    - posts and guard panels for the extra height, $500–1,000.

### 3.4 The three side by side

| | Today (L75) | A: Ø120 | B: 112 × 34 | C: L75, 110 mm stroke |
|---|---|---|---|---|
| Sub-size flat bars a build | 0 | 3, flat | 2, flat | 6 upright (16 with B's lid stack) |
| Orientation (ISO/ASTM 52900) | – | XY | XY | ZX |
| Powder dosed a build | – | 298 g | 101 g | 1,165 g |
| Build time | – | 2.9 h | 2.2 h | 11.2 h |
| Gas, 3 mm above the bars | – | 82 % at ≥ 2.5 m/s, 320 L/min | 100 % at ≥ 2.5 m/s, 240 L/min (as today) | as today |
| Lid stack | Ø36–56 | about 80 × 35 mm | about 81 × 24 mm | as today |
| Chamber inside | 280 × 190 × 120 | 280 × 234 × 120 | as today | as today |
| Machine height | 581 mm | as today | as today | ~710–720 mm |
| Parts | | $8,000–15,000 | $2,000–5,000 | $3,000–6,000 |
| Shop hours ($65/h) | | 150–250 | 55–80 | 40–70 |
| **Cost** | | **$18,000–31,000** | **$6,000–10,000** | **$5,500–10,500** |
| Schedule from the go | | 10–16 weeks | 4–6 weeks | 4–7 weeks |

**How B's parts add up:**

| Item | Low | High | Basis |
|---|---|---|---|
| Ø4 in. fused-silica window, AR 1064 | 500 | 900 | the Ø2 in. Edmund 38-990 is $295 (BOM L7); a Ø4 in. window of the same grade costs two to three times as much (estimate). Checked 2026-12-09: Edmund's Ø100 × 5 mm λ/10 NIR II window (#29-606) lists at $905, and the same in 8 mm, 1λ (#29-629) at $625 (§10.7) |
| Cover slides for the bigger opening, a pack | 300 | 600 | estimate |
| 316L block for the body, 6061 for plate, heater block, head and field stop, a floor insert blank | 500 | 900 | bar and plate prices in [`outsourcing.md`](outsourcing.md) (estimate) |
| Wire EDM of the rectangular bore, outside | 300 | 1,300 | 4–7 h at $65–180/h ([`outsourcing.md`](outsourcing.md)) |
| Heaters (6 × 50 W), thermocouples, cutoff, Macor, shields, seals, wiper | 500 | 900 | the module heater stacks are $1,250–1,425 each in BOM H1 |
| Clamp plates and arms re-made, if the CAD check needs it | 100 | 300 | material only |
| Insert that shortens the M reservoir's outlet to 45 mm | 20 | 50 | 304 stock, made with the module's parts |
| **Parts** | **2,220** | **4,950** | |
| Shop: module body finish, plate, heater block, head, the reservoir insert | 20 h | 30 h | |
| Shop: floor port and its Ø96 insert | 15 h | 25 h | |
| Shop: lid stack (flange, ring, drawer, slot stop) and the lid's bore | 12 h | 15 h | |
| Shop: clamp plates and arms | 8 h | 10 h | |
| **Shop at $65/h** | **55 h, $3,600** | **80 h, $5,200** | |
| **Total, rounded** | **$6,000** | **$10,000** | |

## 4. FT-1 (PR 294)

FT-1 is a purge box, read here from PR 294's head (`claude/desktop-lpbf-fast-track`):
- **The box:** a stock 304 NEMA box (Saginaw SCE-16EL1208SSLP, 16 × 12 × 8 in.) laid on its back, with its door as the
  lid.
- **The plate:** Ø40, riding in a heated 80 × 80 × 40 mm 6061 well block. A Zaber X-VSR20A lowers it 15 mm through an
  O-ring gland in the box's floor.
- **Recoat:** a 20 × 46 mm hopper-blade on an X-LSM100B.
- **Gas:** a 45 × 4 mm slot nozzle at 27 L/min.
- **Optics:** an f = 254.4 mm LINOS lens on a hurrySCAN 25, its axis 30 mm in front of the plate center so that a flat
  plate's specular return misses the fiber.

The same three options:

- **A:** a Ø126 plate.
- **B:** a 112 × 34 mm plate, called FT-1T here.
- **C:** a 110 mm stroke.

### 4.1 Option B, "FT-1T": a 112 × 34 mm plate in a new well block

- **Scan field: no change.**
  - **Angles:** the two blanks need 0.204 rad on galvo 1 (limit 0.26 rad) and 0.173 rad on galvo 2 (limit 0.40 rad).
    The whole plate needs 0.220 / 0.185 rad, inside the LINOS's ±78.5 mm.
  - **Spot:** 76 µm, unchanged, with FT-1's lens axis and scan offset of −30 mm.
  - **Back-reflection:** the bars stay 16 mm or more from the lens axis, which keeps PR 294's rule.
- **Window stack: everything in the beam grows** (§7.2):
  - the Ø2 in. window becomes a Ø4 in. one, or a rectangle about 85 × 35 mm, still centered at y −11;
  - the Ø44 cover-slide holder becomes about Ø81, or 85 × 30 mm;
  - the beam tube's Ø54 center section becomes about Ø73–78, so a Ø80 tube;
  - the door's window bore, the window ring and flange, and the inner clamp ring grow to match.
- **The well and the plate.**
  - **The well block:** a new 6061 block about 132 × 80 × 40 mm, as the CFD draws it (the deck is 245 mm). Its bore is
    112.2 × 34.2 mm with R5 corners, cut by wire EDM or with a long-reach end mill.
  - **The plate:** 112.0 × 34.0 mm, the same alloy as the block and held at the same temperature, so the 0.1 mm clearance
    a side stays put, as it does on the Ø40 (Ø39.8 in Ø40.0).
  - **The heaters:** six to eight cartridges in the block in place of four, plus the plate's own heater. **Revised
    2026-12-09 (§10.2):** that count, 400–500 W, is more than FT-1's LRS-350-24 carries. Sized at two to three times
    the estimated losses, five to seven 50 W cartridges in all are enough, which the LRS-350-24 carries at its limit.
  - **The rod:** a single rod in the middle will do, because the bore guides the plate.
- **Z stage: no change.** Two flat bars stand 11 mm tall, inside the X-VSR20A's 15 mm build. The plate, the rod and
  101 g of powder are far inside its 100 N.
- **Recoater.**
  - **The blade:** the hopper's 46 mm blade already spans the plate's 34 mm.
  - **The travel:** today's parks are 11 mm beyond the plate's left edge and 16 mm beyond its right. Scaled to a 112 mm
    plate that is x −67 to +72, 139 mm of travel, so an **X-LSM150B** (152.4 mm) replaces the X-LSM100B (101.6 mm).
  - **The deck:** the X-LSM150B is about 290 mm long against 239 mm, so the deck grows along x. The box is about 403 mm
    inside along x (16 in. outside), so the deck fits; FT-1V's 12 in. cube can't take it.
- **The hopper.** Two bars dose 75 cm³, against the hopper's ~30 cm³. Make it about 80 cm³ (taller), or refill it twice
  a build.
- **Gas (re-run, §6.2).** A 120 × 4 mm slot nozzle at 72 L/min, FT-1's flow per mm of slot. It gives the long plate
  FT-1's own jet: 2.46 m/s mean 3 mm up, 2.2–2.7 m/s from the downstream edge to the upstream one.

  Two changes are needed to get that:
  - an exhaust collector that draws evenly along its 125 mm, which a single central port doesn't (the downstream
    corners fall to 1.1–1.5 m/s);
  - a manifold behind the slot.

  *Added 2026-12-09 (§6.2, §10.2):* at 1.2× the flow, 86 L/min, both bars are at the full machine's 2.5 m/s or more
  over all their area, with the bed shear still under the powder pick-up band's top. That takes about 11 m³ of argon
  a build.
- **Heat.** Two bars are a dense layout.
  - **Power:** at FT-1's starting set (255 W, 1.25 m/s, 0.10 mm hatch) the laser is on 21.6 s a layer, about 83 W
    absorbed on average with an 8 s recoat.
  - **What PR 294 already found:** that the Ø40 plate needs a dwell, or the block held 20 K below the plate, to stay in
    its band.
  - **What isn't known:** how much dwell a long plate needs. `analysis/fea/ft_thermal.py` has to be re-run for it.
- **Oxygen.** The box, its purge and its +5–10 mbar don't change, so neither does the 100–1,000 ppm. But the gas runs
  once through FT-1, so the wider nozzle uses 2.7 times today's argon: about 9–10 m³ for a 3 h build.
- **Powder and time.** Two bars: **101 g** of powder dosed, **about 3.0 h** at FT-1's starting set, plus whatever dwell
  the thermal re-run asks for.
- **What breaks.** In FT-1's CAD (`cad/ft_model.py`) the well block, the plate, the deck, the stage and the hopper's
  parks, the nozzle and the window stack all change. Then re-run:
  - `ft_checks` (beam clearance, travel, the camera's and lights' sight lines);
  - the purge CFD and the thermal FEA;
  - the door's structural check, because its window bore grows;
  - the cassette check.

  `control/` keeps its −30 mm scan offset; its field limits and the RTC4 lists are re-generated for the longer plate.
- **Cost and schedule.** About **$7,500–10,500**, 40–60 shop hours, **2–4 weeks** from the go. It can run alongside
  FT-1's commissioning.

  | Item | Low | High | Basis |
  |---|---|---|---|
  | Zaber X-LSM150B-E03 | 3,000 | 3,200 | the X-LSM100B-E03 is $2,871 (PR 294); estimate. Ordered in place of the X-LSM100B from the start, it costs only the difference |
  | Ø4 in. window, cover slides | 800 | 1,500 | as for the full machine (§3.4) |
  | Well block and plate stock, heaters, thermocouples | 400 | 700 | estimate |
  | Wire EDM of the well's bore, outside | 200 | 900 | 3–5 h at $65–180/h |
  | Nozzle, exhaust collector, beam tube, hopper, window ring and clamp ring stock | 300 | 400 | estimate |
  | **Parts** | **4,700** | **6,700** | |
  | Shop at $65/h | 40 h, 2,600 | 60 h, 3,900 | |
  | **Total, rounded** | **$7,500** | **$10,500** | |

  **Decided 2026-12-09 (§5.3):** the X-LSM150B-E03 ($3,004) is in FT-1's first order, $133 over the X-LSM100B. So
  FT-1T's own cost, on top of FT-1, falls by about $3,000, to about **$4,500–7,500**.

### 4.2 Option A: a Ø126 plate

- **The lens axis has to move onto the plate.** With the axis left 30 mm in front of the plate center, a Ø126 plate's far
  edge would be 93 mm out, past the LINOS's 78.5 mm.

  With the axis on the plate center, two blanks at y ±22.5 mm keep PR 294's 16 mm off it, and need 0.204 / 0.114 rad.
  (At 16 mm they fit a Ø126 plate with a 3 mm edge, but not a Ø125.)
  But most of the plate is then back inside the zone that sent up to 342 W back to the fiber on the Ø40 study, so every
  layer depends on the plate never being scanned bare there.
- **Everything else grows:**
  - **the well and plate:** a Ø126 well block and plate, with about ten times the Ø40's heater power;
  - **the window stack:** a Ø4 in. window, a Ø89 cover-slide holder and a Ø78 beam tube for the two blanks (Ø94 and Ø83
    for the whole plate);
  - **recoat and gas:** a 130 mm hopper-blade and an X-LSM200B; a 140 mm nozzle at about 85 L/min;
  - **the head:** its mount and the beam tube move 30 mm.
- **What it gives:** two flat bars a build, the same as B, at about **$11,000–17,000** and a re-design of FT-1's deck.
  Not recommended.

### 4.3 Option C: a 110 mm stroke on the Ø40

- **The hardware:**
  - the X-VSR20A becomes a vertical stage with 110–130 mm of travel and 100 N or more;
  - the well block and its heaters become 130 mm tall, and the rod and gland lengthen;
  - the box has to sit about 100 mm higher on the frame.
- **What it gives:** four upright bars on the Ø40. Each build needs 324 g of powder, about eight of today's hoppers, and
  takes about 11 h.
- **Cost:** about **$6,500–11,500**. It turns FT-1 into a different machine for one orientation. Not recommended: get Z
  data from the full machine's C instead.

### 4.4 FT-1 side by side

| | Today (Ø40) | A: Ø126 | B: FT-1T, 112 × 34 | C: Ø40, 110 mm stroke |
|---|---|---|---|---|
| Sub-size flat bars a build | 0 | 2, flat | 2, flat | 4, upright |
| Powder dosed a build | – | 331 g | 101 g | 324 g |
| Build time (no dwell) | – | 3.0 h | 3.0 h | 11.4 h |
| Lens axis | 30 mm in front | on the plate center | 30 mm in front | 30 mm in front |
| Window stack | Ø44–54 | Ø78–89 | Ø73–81 | as today |
| Recoat stage | X-LSM100B | X-LSM200B | X-LSM150B | X-LSM100B |
| **Cost** | | **$11,000–17,000** | **$7,500–10,500** | **$6,500–11,500** |
| Schedule from the go | | 6–10 weeks | 2–4 weeks | 4–8 weeks |

## 5. Recommendation

### 5.1 One path for each machine

- **FT-1: build FT-1T (option B) as soon as FT-1 has made dense coupons on its Ø40 plate.**
  - **What it costs:** about $7,500–10,500 and 2–4 weeks.
  - **What it buys:**
    - **The first real E8 data from this lab:** two sub-size flat bars a build, laid flat (XY), machined and tested to
      E8/E8M. At 3 h a build, a set of five bars a condition takes three builds.
    - **A way to keep the Ø40:** the Ø40 well and plate stay in the drawer, so FT-1 can go back to coupons.
    - **Answers for the full machine:** what a 104 mm-long scan does to a heated plate's temperature, how the hopper spreads
      over 112 mm, and the dwell that holds the plate.
  - **Why FT-1 rather than waiting for the full machine:** FT-1 is the machine that is built first
    ([`decisions.md`](decisions.md) item 1), and PR 266 is about 10–11.5 weeks from an assembled machine.
- **Full machine: design option B in now, before the module family is machined.**
  - **What it costs:** about $6,000–10,000 and 4–6 weeks.
  - **What it buys:** two bars a build in today's chamber, gas, recoater and scan head, with no change to the VLM tray or
    the machine's height.
  - **Why now:** the floor port and the lid stack are the two parts that change, and both are cheaper to change before
    they are machined than after. Decision 4 already holds the M50's machining until the tensile specimen is settled.
- **Full machine, later: C (or C′) when Z-direction data are wanted.**
  - **C:** six upright bars a build for about $5,500–10,500, but a machine about 130–140 mm taller, over the Modula's
    695 mm bay.
  - **C′:** a 70 mm stroke, for Ø4 rounds standing up, may avoid the height change.
  - **Why later:** neither is needed for the first tensile data, which XY bars give.
- **No to A, on either machine.**
  - **What it costs:** a new chamber, floor, lid and gas system on the full machine; a re-design and a lens move on FT-1;
    about three times B's cost on the full machine and 1.5 times FT-1T's on FT-1.
  - **What it buys:** one bar more than B on the full machine and none on FT-1. On the full machine the gas still falls
    short.

### 5.2 Orientation and machining, in short

- **The first bars are a screening set:** flat (XY), machined all over from 104 × 13 × 8 mm blanks, and tested to E8/E8M
  at room temperature, with the report ISO/ASTM 52927 asks for (§1.4). They give the best-case numbers, to set against
  F3318's minima and published AlSi10Mg data.
- **Qualification needs a different set.** NASA-STD-6030 asks for witness bars in the most process-sensitive direction,
  usually Z, and NCAMP's qualification asks for vertical bars with at least 3 horizontal ones. Those need option C or
  C′ on the full machine, or a taller FT-1 (§4.3). FT-1T's flat bars can't stand in for them.
- **Machined, not as built.** Test as-built bars only as a side study of the surface's effect, and label them so (§1.4).
- **The plate's temperature goes in every report.** Both machines' plates run hotter than F3318's 95 °C, so their bars
  meet F3318 only by agreement.

### 5.3 Decisions (Sterling, 2026-12-09)

Sterling answered this section's four questions on [PR #339](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/339)
on 2026-12-09. Where they differ from §5.1, they replace it: C is now part of the first design, not a later upgrade.

1. **FT-1T: yes.** The X-LSM150B goes into FT-1's first purchases in place of the X-LSM100B. §5.4 lists what that changes
   in PR 294's BOM. PR 294's branch isn't edited here; the run that builds FT-1T makes those changes.
2. **Full machine: B and C, both now.**
   - **B:** flat bars from the 112 × 34 mm module, or 112 × 51 for three bars (§10).
   - **C:** a 110 mm stroke for upright (Z) bars, designed in from the start rather than added later.
3. **Z-direction data in the first year: yes.** That is C, in item 2.
4. **The specimen: E8/E8M's sub-size flat bar** (§1.1). The swappable smaller plates stay, for small atomization batches
   and for density cubes:
   - **full machine:** the S25 (Ø25.2) and M50 (Ø50.5), beside the L75;
   - **FT-1:** the Ø40, and a Ø25 sleeve if a smaller load is wanted. The sleeve is new: FT-1 has only the Ø40 today.

   §10.6 checks that each still swaps in beside the bar module, and gives each one's smallest powder load.

Sterling also asked whether a build could hold **three bars, for replicates**, and whether that would move the machines
off standard parts. §10 answers that.

**What the run that builds these draws:**
- **FT-1:** FT-1T (§4.1), with the X-LSM150B from the first order, and the plate size §10.8 recommends.
- **Full machine:**
  - B's floor port, module and lid stack (§3.2, or §10.3 for three bars);
  - C's longer stroke (§3.3, or §10.4 for C on the M50), drawn together with B.

  Then it re-runs `interference.py`, the thermal model (3D for the rectangular module) and the drawings.

### 5.4 What the X-LSM150B changes in PR 294's BOM

PR 294's branch (`claude/desktop-lpbf-fast-track`) is not edited here. These are the changes for the run that builds
FT-1T. Prices are Zaber's, read on 2026-12-09.

| Where in PR 294 | Today | With the X-LSM150B |
|---|---|---|
| `parts.csv` M1c, the recoat stage | X-LSM100B-E03: 101.6 mm, 104 mm/s, 25 N, 0.39 kg, $2,871 | **X-LSM150B-E03: 152.4 mm, 104 mm/s, 25 N, 250 N centered load, 0.43 kg, $3,004** (+$133). Zaber lists it at 1–5 days, possibly longer until 2027-01-04 over the holidays |
| The Zaber purchase order (M1c with M2, the X-VSR20A-E01 at $3,025) | $5,896 | **$6,029** |
| `parts.csv` C5, the stage supply | PS14S-48V37 for both stages | no change: Zaber lists the X-LSM150B-E03 at 350 mA at most on 24–48 V, the same current PR 294's `zaber.py` gives for the X-LSM100B-E03 |
| `cad/ft_vendor.py`, `zaber_x_lsm100` | the X-LSM100A-E03 STEP's body, 239.2 mm long | the X-LSM150's body, about 290 mm (50.8 mm more channel); measure it on Zaber's STEP |
| `cad/ft_model.py` P | `rc_stage`, `rc_travel` 101.6 | `X-LSM150B-E03`, 152.4; the parks and `rc_x0` re-set for a 112 mm plate (§4.1: about x −67 to +72) |
| MK-01, the deck plate (245 × 245 × 10 mm 6061) | the X-LSM100B's base slots | about 51 mm longer along x, with new tapped holes for the longer base; the box (about 403 mm inside along x) takes it |
| MK-12, the stage shield (bent 304 sheet) | sized to the X-LSM100B | about 51 mm longer, with its carriage slot lengthened to the new travel |
| MK-08, the hopper's arm and carriage bracket | as drawn | re-checked for the new parks. The bracket stays if the carriage's holes match; Zaber's page lists M3 and M6 holes and an M4 center hole, so check them on the STEP |
| `control/ftctl/config.py` | `recoater_travel_mm` 101.6, `recoater_offset_mm` 48.5, `park_left_x` −31.1, `park_right_x` 35.5 | 152.4, and the offset and parks re-set from the CAD |
| `control/ftctl/hw/zaber.py` | `DEVICES = {"recoater": "X-LSM100B", ...}` | `"X-LSM150B"` |
| `cad/ft_checks.py` and `cad/ft_cassette.py` | the travel sweep and the cassette's spread use the X-LSM100B | re-run. FT-1V's 12 in. cube is 289.6 mm inside, so its cassette can't take a 290 mm stage: if FT-1V is built, it keeps an X-LSM100B and a Ø40-only well |
| `analysis/cfd/geom.py` | the stage, carriage and shield drawn as one envelope at y 82, sized to the X-LSM100B | about 51 mm longer; it sits behind the collector, so the purge CFD needs only a re-run |

I found nothing else in PR 294 that depends on the stage's length. The X-LSM150B is also what FT-1T needs whether it
prints two bars or three, because both plates are 112 mm long in the recoat direction.

## 6. The gas flow, re-run

### 6.1 The full machine

**The setup.**
- **Layout:** [`gas-flow.md`](gas-flow.md)'s screened layout with the upper slot (the "fix" layout): screened slots, the
  35 mm channel, the KF-40 boot and the upper slot over the plate.
- **Solver:** OpenFOAM v2406, simpleFoam, k-ω SST, the coarse mesh (178,000–206,000 cells), 800 iterations, residuals
  under 10⁻³. The base case, which is B as it stands, was re-run on the fine mesh (442,611 cells, 600 iterations mapped
  from the coarse solution, as gas-flow.md ran its fine cases), with residuals under 3 × 10⁻³.
- **How the cases are made:** [`cfd_cases.py`](analysis/tensile/cfd_cases.py) loads `analysis/cfd/make_case.py`
  unchanged and widens or shifts its inlet cavity, channel, link and boot:
  - **wide140:** the slot 20 mm wider;
  - **r120:** 40 mm wider, with the chamber 44 mm deeper.

  In every case the flow scales with the slot's width, so the speed through the slot doesn't change.
- **Check:** the base case reproduces gas-flow.md's fix200 exactly: 2.94 m/s mean over the L75, 3 mm up, and 587 Pa.
  On the fine mesh it reproduces gas-flow.md's fine run of the same layout: 2.96 m/s (2.61–3.30, against 2.60–3.30)
  and 608 Pa.

| Case | Flow (L/min) | Region, 3 mm above the powder | Mean (min–max), m/s | Share at ≥ 2.5 m/s | 10 mm up, mean | Bed shear, mean / max (Pa) | Pressure drop |
|---|---|---|---|---|---|---|---|
| base: today's chamber, 120 mm slot | 200 + 40 | Ø75 (control) | 2.94 (2.60–3.31) | 100 % | 2.34 | 0.080 / 0.090 | 587 Pa |
| | | 112 × 34 plate | 2.87 (2.08–3.22) | 97 % | 2.21 | 0.080 / 0.094 | |
| | | **two 104 × 13 blanks on it** | **2.89 (2.61–3.21)** | **100 %** | 2.28 | 0.080 / 0.094 | |
| base, fine mesh | 200 + 40 | Ø75 (control) | 2.96 (2.61–3.30) | 100 % | 2.36 | 0.079 / 0.101 | 608 Pa |
| | | 112 × 34 plate | 2.88 (2.21–3.22) | 98 % | 2.24 | 0.078 / 0.111 | |
| | | **two blanks** | **2.90 (2.53–3.21)** | **100 %** | 2.31 | 0.076 / 0.108 | |
| wide140: 140 mm slot | 233 + 47 | 112 × 34 plate | 2.87 (2.49–3.34) | 100 % | 2.30 | 0.080 / 0.096 | 641 Pa |
| | | two blanks | 2.89 (2.51–3.32) | 100 % | 2.30 | 0.080 / 0.096 | |
| r120: chamber 44 mm deeper, 160 mm slot | 267 + 53 | Ø110 | 2.77 (2.24–3.49) | 76 % | 2.27 | 0.078 / 0.103 | 704 Pa |
| | | Ø120 | 2.73 (2.15–3.51) | **69 %** | 2.26 | 0.077 / 0.103 | |
| | | three 104 × 13 blanks | 2.78 (2.23–3.32) | **82 %** | 2.30 | 0.078 / 0.099 | |

![Horizontal gas speed 3 mm above the powder: base, wide140 and r120](analysis/out/tensile/cfd_planes.png)

**What the cases show.**
- **B needs nothing.**
  - **Speed:** the jet out of today's 120 mm slot is about 120 mm wide when it reaches the plate, and the blanks end at
    x ±52.
  - **Along the flow:** at x = 50 the speed falls from 2.95 m/s upstream to 2.69 m/s downstream; on the center line,
    from 3.22 to 3.04 m/s.
  - **Shear:** bed shear is the same as over today's L75. Its 0.09 Pa maximum is inside the 63 µm pick-up band, as for
    the L75 ([`gas-flow.md`](gas-flow.md) §3.4).
  - **On the fine mesh B still holds, with less margin** ([`cfd_fine.md`](analysis/out/tensile/cfd_fine.md),
    [`cfd_planes_fine.png`](analysis/out/tensile/cfd_planes_fine.png)).
    - **Speed:** the blanks stay at 100 % at ≥ 2.5 m/s, but their slowest point falls from 2.61 to 2.53 m/s. It lies
      along the downstream blank's far edge (y −13.5, x −40 to +40), and 2.4 % of the blanks' area is under 2.6 m/s.
      Today's L75 is at 2.61 m/s at its slowest on the same mesh.
    - **Along the flow:** at x = 50 the speed falls from 3.03 m/s upstream to 2.79 m/s downstream.
    - **Shear:** 0.108 Pa at most over the blanks and 0.111 Pa over the plate, still under the band's 0.118 Pa top.
      The strip of loose powder just upstream of the plate sees 0.089 Pa on average and 0.125 Pa at most, against
      0.100 and 0.131 on the strip in front of today's L75.
    - **What it means:** the bed slot already runs at the 200 L/min top of the blower's range (BOM G4), so more margin
      would take a faster slot or the plate set a few millimeters toward the inlet. The first builds' fume and spatter
      on the downstream bar will say whether it's needed.
- **A 140 mm slot covers the whole plate but stirs the chamber more.** The gas under the cover slide (z 121) speeds up
  from 0.32 to 0.50 m/s. gas-flow.md ties that to more of the plume passing under the window, so it's for full-plate
  builds only.
- **Ø120 is short of gas even at 320 L/min.**
  - **Where:** the plate's downstream half and its ends. At x = 50 the speed falls from 2.53 m/s upstream to 2.26 m/s
    downstream.
  - **What it would take:** a still wider jet, about 350 L/min or more, or a different slot. That is beyond this study.
  - **Pressure:** the drop rises to 704 Pa, 20 % over today's.
- **Mesh:** on the fine mesh the base case's means move by 0.01–0.02 m/s and the blanks' slowest point by 0.08 m/s.
  wide140 and r120 ran on the coarse mesh only, so read their shares to about ±5 %.

### 6.2 FT-1

**The setup.**
- **Case:** PR 294's own cross-flow case (`fast-track/analysis/cfd/`: k-ω SST, 600 iterations, its default mesh), re-run
  by [`ft1_cfd/ft1_long_plate.py`](analysis/tensile/ft1_cfd/ft1_long_plate.py). That wrapper changes the model's
  parameters in memory and edits none of PR 294's files.
- **What FT-1 B changes:**
  - the well block, to 132 × 80 × 40 mm;
  - the slot nozzle, to 120 × 4 mm, at FT-1's 0.6 L/min per mm of slot (72 L/min);
  - the collector, to 125 mm wide;
  - the hopper's park, to x 73.5.
- **Check:** the control reproduces the study's 2.50 m/s over the Ø30, 3 mm up, to 0.05 %.

All numbers are in [`ft1_cfd.md`](analysis/out/tensile/ft1_cfd.md).

| Case | Flow | Plate, 3 mm up: mean (min–max) | Downstream / upstream bar, 3 mm | Bed shear, max | Fume caught / escaped |
|---|---|---|---|---|---|
| FT-1 as drawn (Ø30) | 27 L/min | 2.50 (2.29–2.66) over the Ø30 | – | 0.071 Pa | 94 % / 0 |
| FT-1 B, one central port | 72 L/min | 2.43 (0.91–2.68) | 2.33 / 2.57 | 0.093 Pa | 75 % / 7 % |
| FT-1 B at 1.5× the flow | 108 L/min | 3.57 (1.35–3.92) | 3.44 / 3.75 | **0.172 Pa** | 77 % / 8 % |
| **FT-1 B, port as wide as the collector** | **72 L/min** | **2.46 (2.13–2.69)** | **2.36 / 2.57** | 0.077 Pa | **94 % / 0** |
| The same at 1.2× the flow (added 2026-12-09, §10.2) | 86 L/min | 2.90 (2.51–3.17) | 2.79 / 3.03 | 0.107 Pa | 95 % / 0 |

**What the cases show.**
- **The same jet.** At the same flow per mm of slot, the long plate gets the same jet as FT-1's Ø40: about 2.7 m/s at
  the slot's exit and 2.2–2.4 m/s at the plate's downstream edge, 3 mm up.
  - FT-1's own Ø30 is at 2.5 m/s only on its upstream half, so this is FT-1's standard, not a new shortfall.
  - The full machine's 2.5 m/s criterion (gas-flow.md) is met on FT-1 only upstream.
- **The collector has to draw evenly.** With one central port, the downstream corners drop to 1.1–1.5 m/s at |x| ≥ 40
  and 7 % of the fume escapes. With the port as wide as the collector:
  - the speed is even along x to within 0.03 m/s;
  - 94 % of the fume is caught and none escapes;
  - the pressure drop falls from 89 Pa to 2 Pa.

  So FT-1T's collector is a 125 mm plenum with an even draw (a manifold, several ports, or a baffle), and its nozzle a
  120 mm slot with a manifold behind it. The CFD assumes the nozzle's even spread; it doesn't model it.
- **1.5× the flow is too much; 1.2× is enough.** 1.5× the flow (108 L/min) clears 2.5 m/s almost everywhere, but a
  third of the plate then sees more than 0.118 Pa of bed shear, the top of the 63 µm powder pick-up band.
  - **1.2× (86 L/min, added 2026-12-09 for §10.2):** with the even-draw collector, both bars are at 2.5 m/s or more
    over all their area, the far one at 2.79 m/s mean and 2.65 at its slowest. The bed shear stays under the band's
    top everywhere on the plate (0.107 Pa at most), and 95 % of the fume is caught, none escaping.
  - **So FT-1T meets the full machine's 2.5 m/s at 86 L/min.** Its argon goes up to about 11 m³ a build, and the
    regulator and flow meter have to pass 86 L/min.
- **Argon.** FT-1 is a once-through purge, so 72 L/min is 2.7 times today's argon. A 3 h build at 72 L/min while lasing
  (about 70 % of the time) and 2 L/min otherwise uses about 9–10 m³, a large cylinder or more a build.

## 7. The optics, re-run

**Method.** [`optics_reach.py`](analysis/tensile/optics_reach.py) re-implements both machines' clearance checks so that
CadQuery isn't needed.
- **The full machine:** `analysis/optics/beam_path.py`'s method. A Gaussian beam (M² 1.1, 1070 nm) rides the chief ray;
  the chief ray's angle at the plate is k times the optical scan angle, with k 0.33–0.62 (optics.md §8.3); an opening
  passes a field point when less than 0.1 % of the beam is clipped.
- **FT-1:** PR 294's model. The chief ray runs from a pupil f/k above the focus, k 0.58–0.86, and the beam is counted to
  2w.
- **Checks:**
  - It reproduces optics.md's reach of r 22.4–33.8 mm through the Ø36 field stop.
  - At FT-1's Ø40 edge it gives 3.3 mm to spare in the cover-slide holder, against 2.8 mm in PR 294's CAD distance, and
    5.2 mm in the window, against 5.4 mm in its analytic check.

### 7.1 The full machine

| Opening (z above the powder, mm) | Drawn | Needed for one blank's corner (r 52.4), k 0.33 / 0.48 / 0.62 | B: two blanks, x × y (Ø if round) | A: three blanks | Ø120 plate edge, k 0.33 |
|---|---|---|---|---|---|
| Lid bore (120–125) | Ø56 | 81.7 / 69.7 / 58.4 | 81 × 24 (84) | 81 × 35 (87) | 93.1 |
| Drawer opening (125.3–127) | Ø46 | 80.7 / 68.2 / 56.3 | 80 × 24 (83) | 80 × 35 (86) | 91.9 |
| Cover slide clear aperture (127–129) | Ø42.5 | 80.3 / 67.7 / 55.7 | 80 × 24 (82) | 80 × 35 (86) | 91.5 |
| Field stop (131–136) | Ø36 | 79.6 / 66.5 / 54.1 | 79 × 24 (82) | 79 × 35 (85) | 90.6 |
| Window flange bore (136–146.5) | Ø42 | 78.6 / 65.0 / 52.2 | 78 × 23 (81) | 78 × 34 (84) | 89.5 |
| Window clear aperture (146.5–156) | Ø45.72 | 76.6 / 62.0 / 48.1 | 76 × 23 (79) | 76 × 34 (82) | 87.1 |
| Window retaining ring (156.75–163) | Ø44 | 74.6 / 59.0 / 44.1 | 74 × 23 (77) | 74 × 33 (80) | 84.8 |

- **The scan head and lens are not the limit.**
  - **A blank's corner** needs 0.328 rad radially. Per axis it is 0.325 rad on x, inside the basiCube 20's ±0.35 rad, and
    52 mm, inside the FTH160-1064's ±55.3 mm field.
  - **Incidence:** at the plate the beam arrives at 6.2–11.6° and the spot lengthens by 0.6–2.1 %.
  - **Ø120's edge** along an axis needs 0.375 rad, outside both.
- **The lid stack is the limit.** Every opening clips the two 104 mm blanks at every k. Since k isn't known until the lens is
  measured (optics.md §8.3), size for k 0.33: about 81 × 24 mm for B.

### 7.2 FT-1

| Case | Scan x / y (rad) | Farthest / nearest from the lens axis | Cover-slide holder Ø44: margin; Ø needed | Window CA Ø45.72: margin; Ø needed | Beam tube Ø54: margin; Ø needed | Beam at the window, x × y |
|---|---|---|---|---|---|---|
| Today: Ø40 plate | 0.079 / 0.197 | 50 / 10 mm | +3.3; 33 | +5.2; 33 | +6.5; 38 | 32 × 33 |
| Today: Ø30 build area | 0.059 / 0.177 | 45 / 15 | +6.8; 26 | +7.5; 26 | +8.9; 33 | 26 × 26 |
| **B: two blanks on 112 × 34** | **0.204 / 0.173** | **68 / 16** | **−19.0; 81** | **−15.5; 76** | **−10.5; 73** | **74 × 25** |
| B: the whole 112 × 34 plate | 0.220 / 0.185 | 73 / 13 | −22.4; 87 | −18.6; 83 | −13.4; 78 | 79 × 29 |
| A: two blanks at y ±22.5 on Ø126, axis on the center | 0.204 / 0.114 | 60 / 16 | −22.4; 89 | −19.0; 84 | −12.2; 78 | 74 × 44 |
| A: the whole Ø126 plate | 0.248 / 0.248 | 63 / 0 | −24.9; 94 | −21.3; 88 | −14.3; 83 | 88 × 88 |

(The galvo limits are ±0.26 rad on x and ±0.40 rad on y; the LINOS is flat-field corrected over ±78.5 mm. The beam
tube's heights, z 175–285, are my estimate.)

- **FT-1's scan head and lens reach a 112 mm plate.** Its far corner is 73 mm from the lens axis: 0.220 rad on galvo 1,
  whose limit is 0.26 rad. That is the margin PR 294 kept off-axis.
- **The back-reflection rule holds on B.**
  - **The bars:** the plate's front edge is 13 mm from the lens axis, and the bars' nearest point 16 mm. That is PR 294's
    rule of 16 mm or more (process/README.md R3.1), exactly.
  - **Bare plate:** the plate's front strip, like today's, must not be scanned bare at full power.
- **The window stack doesn't pass it.** Over the two blanks the beam's footprint is 74 × 25 mm at the window and
  78 × 25 mm at the cover-slide holder. The stack would need:
  - **window:** a Ø4 in. window, or a rectangular one about 85 × 35 mm, centered where today's is (y −11); its own center
    moves only from y −11 to −16 across k 0.58–0.86;
  - **cover-slide holder:** about Ø81, or 85 × 30 mm;
  - **beam tube:** about Ø73–78, against today's Ø54.

  The door's window bore and the inner clamp ring grow to match.

## 8. Sketches

**Top views** ([`plates.py`](analysis/tensile/plates.py)): every candidate plate with the bar blanks it holds, the
scan's per-axis reach about the lens axis, the radius the full machine's lid stack passes, and FT-1's 16 mm keep-off round
its lens axis.

![Candidate plates with the bars laid out](analysis/out/tensile/plates.png)

**Side sections of option B** ([`sections.py`](analysis/tensile/sections.py)): the plate and its two blanks at the end of
a build, each opening of the lid or window stack as drawn today (shaded) against the edge B needs (orange), and the
scanned beam to the blanks' far ends at the two ends of the k range. On both machines the beam to a 104 mm blank passes
outside every opening above about z 120 mm. Nothing at the plate or in the scan head is the limit.

![Side sections of option B on the full machine and on FT-1](analysis/out/tensile/sections.png)

## 9. What breaks or needs re-checking

From a sweep of PR 266's model, scripts and notes. "(est.)" marks a number derived from the repo's parameters rather
than stated in it.

- **The VLM tray holds the machine, not the modules.**
  - **The tray:** one Kardex tray (2,450 × 864 mm) carries the rack, process and gas sections ([`low-profile.md`](low-profile.md)).
  - **Modules:** they go to a rack on the MiR, which isn't modeled.
  - **What that means here:**
    - **B and A** change nothing on the tray but the process section's layout (A's chamber is 44 mm deeper).
    - **C** raises the machine from 581 mm to about 710–720 mm (est.), over the Modula's 695 mm bay and inside Kardex's
      727.5 mm.
- **Module swaps are done by hand between campaigns** ([`modules.md`](modules.md) §2). The robot's module job exists only
  in simulation (`analysis/robot/ops.py`; robot-ops.md).
  - **For B:**
    - **The simulated job:** it would need re-planning, since B's body (x ±59 at least) is wider than the exit lane
      (x ±53).
    - **The plate job:** the 2F-85 can take B's plate across its 34 mm. Its capture and path are re-planned for a plate
      that can't turn (a drawbar, not a bayonet).
  - **For A:**
    - **Gripper:** the plate needs a 116–126 mm finger opening, against the 2F-85's 77 mm (est.).
    - **Clamps:** the module's zero-point clamps move out to 114–119 mm from the axis (est.).
    - **Seal force:** the spigot's O-ring needs about 180–195 N, against the 167 N the arm can push in that pose (est.).
- **Under the floor.** Today's layout is described in [`hot-swap.md`](hot-swap.md) §3.2a:
  - the zero-point clamps' inner edges at x +56 and −58;
  - the Z flange from y 60;
  - the outlet plenum at y −106 to −75;
  - the base plate's rod-end slot, x ±56.

  B must be drawn and checked against all of them. A 20 mm-stroke body may pass above the clamps.
- **Assembly steps.**
  - **M16** (gripping the module body) and **C10** (the module into the port: 109 N needed against 132 N available, in
    assembly.md's check) are computed for a round spigot. B changes both, and gets a seal mandrel of its own shape.
  - **Bar stock:** stock over 82 mm goes to a lathe the robot shop doesn't have, so B's body (a block, wire-EDM'd) and
    A's (a 5 in. tube) are outside work, as the honed bores already are.
- **Checks to re-run after any of these changes, with their run times:**
  - `analysis/interference.py`, which includes the module and piston sweeps: 40–170 s;
  - `analysis/mujoco_check.py`: 7–36 min;
  - `analysis/fea/fea.py`: about 20 min;
  - `analysis/thermal_module.py`, which is axisymmetric, so B needs a 3D model;
  - `analysis/hotswap/hotswap_fea.py`;
  - the robot jobs (`analysis/robot/ops.py`, 13–35 min);
  - the hand operations (`analysis/ops/run_ops.py`, 4.5–16 min);
  - the two-arm assembly planner (about 33 min);
  - the renders (6–19 min);
  - the 163 drawing sheets (12 min).

  The module's sheets are DLP-031, 040–062, 065–066, 081–082, 084–095 and 117–119, and DLP-001–014 for the bin.
  `rerun_all.sh` doesn't run the robot jobs, the planner, the renders or the drawings.
- **The cross-flow CFD.** Re-run `analysis/cfd/` with B drawn. The results here (§6, coarse and fine mesh) are for a
  flat plate with the module's actual walls left out, and with the upper slot at z 114–118 as gas-flow.md ran it; the
  model now draws it at z 110–114 ([`decisions.md`](decisions.md) item 8).
- **FT-1's own checks,** for FT-1T: `cad/ft_checks.py`, the purge and heat CFD (`analysis/cfd/`), `analysis/fea/ft_thermal.py`,
  `ft_struct.py` (the door with a bigger bore), `cad/ft_cassette.py` and `control/`'s field limits.
- **Numbers in the repo that are stale or don't agree,** found on the way:
  - the rod's length: `module_params.py` and modules.md say 77 mm, but it evaluates to 91 mm;
  - the Z actuator: "100 mm stroke class" in the model and BOM line M3, a 110 mm part in the README;
  - the spigot O-ring's running friction: 132 N in robot-ops.md and assembly.md's notes on C11, but 109 N in
    assembly.md's C10 check, where 132 N is what the arm can push;
  - the plate job's ±3 mm capture can't be met on L75, because the 2F-85 opens only to about 77 mm (est.).

## 10. Three bars a build, for replicates

Sterling asked on 2026-12-09 whether a build could hold three sub-size E8 bars, for replicates, and whether that would
move the machines off standard parts. This section answers for three machines: FT-1T, the full machine's flat module
(B), and upright bars under C. Each is set against its two-bar design above. The numbers come from three scripts:

| Script | What it does | Output |
|---|---|---|
| [`analysis/tensile/three_bars.py`](analysis/tensile/three_bars.py) | the layouts, powder, build time and smallest powder load; the scan angles and the beam at every opening; the small plates' smallest loads | [`three_bars.md`](analysis/out/tensile/three_bars.md), [`three_bars.png`](analysis/out/tensile/three_bars.png) |
| [`analysis/tensile/three_bars_cfd.py`](analysis/tensile/three_bars_cfd.py) | the full machine's cross-flow over three blanks 2–5 mm apart, centered and moved 5 mm toward the inlet, on both meshes | [`three_bars_cfd.md`](analysis/out/tensile/three_bars_cfd.md), [`three_bars_cfd_fine.md`](analysis/out/tensile/three_bars_cfd_fine.md) |
| [`analysis/tensile/ft1_cfd/ft1_three_bars.py`](analysis/tensile/ft1_cfd/ft1_three_bars.py) | FT-1's purge case re-run over a 112 × 51 plate | [`ft1_cfd_three.md`](analysis/out/tensile/ft1_cfd_three.md) |

**The smallest powder load** is what a build needs in the hopper or reservoir before it starts. It adds up three things:
- the powder dosed (the repo's 1.8 × the bed volume);
- 0.5 mm of leveling doses before the first layer;
- the heel, the powder left in the dosing path after the last dose, estimated from the CAD.

![Three-bar layouts on each machine](analysis/out/tensile/three_bars.png)

### 10.1 The layout and its spacing

- **The plate.** Each 104 × 13 × 8 mm blank lies along x, the recoat direction, as in B. The three sit side by side
  along y, 3 mm apart and 3 mm from the plate's edge, so the plate is **112 × 51 mm**, 17 mm wider than B's 112 × 34.
- **Why that way round.** A 104 mm blank fits along x only, where the blade meets it at its 13 mm end. Turned along y,
  the gas would have to cross 112 mm of plate rather than 51.
- **Spatter.** The blanks sit one behind another in the gas, as B's two already do.
  - **What the literature says:** spatter travels mainly downstream. A Carnegie Mellon University and NIST study suggests
    that parts placed side by side across the flow, rather than one behind another, may trade less spatter (Sources).
    Three 104 mm bars can't sit side by side across the flow on any plate either machine can take.
  - **So the exposure order controls it, not the gap.** Each layer exposes the downstream blank first and works
    upstream, hatching against the gas. Spatter thrown downstream then lands on blanks already melted in that layer,
    which the next recoat covers.
- **The gap: 3 mm.** It only has to keep neighbors from bridging, and the gas is indifferent to it. On the full machine,
  from 2 to 5 mm the blanks' slowest point goes from 2.51 to 2.49 m/s (fine mesh). B's two bars kept 2 mm.
- **FT-1's lens axis.** On FT-1 the blanks also stay 16 mm or more from the lens axis (PR 294's back-reflection rule). So
  FT-1T3's plate grows toward +y only, away from the axis and the nozzle, and its center sits 38.5 mm behind the axis
  instead of 30.
- **Upright, for C:** three blanks (13 × 8 mm each) stand in one row along x, 3 mm apart. The row is 30 × 13 mm, and
  its far corner is 16.3 mm from the axis. Six stand in two rows, out to 20.9 mm. The row is side by side across the
  flow, which the study above favors.

### 10.2 FT-1T3: a 112 × 51 mm plate on FT-1

- **Scan field: no change.**
  - **Angles:** the blanks need 0.204 rad on galvo 1 (limit 0.26) and 0.240 rad on galvo 2 (limit 0.40).
  - **Field:** they lie 16–80 mm from the lens axis, inside the LINOS's 157 × 157 mm field. The farthest corner is 61
    mm from the axis along y, against the field's 78.5.
- **Window stack: as for FT-1T, a little larger** (two bars in brackets):
  - the beam is 74 × 36 mm at the window, centered at y −11.5 (74 × 25 at y −15.7). The stack's drawn center at y −11
    still serves;
  - the cover-slide holder needs Ø85 (Ø81);
  - the window's clear aperture needs Ø80 (Ø76). A Ø4 in. window still covers it;
  - the beam tube needs Ø77 (Ø73). The Ø80 tube planned for FT-1T still passes it, with 1.5 mm a side.
- **The well and the plate.**
  - **The well block:** 132 × 91 × 40 mm, against FT-1T's 132 × 80. Its bore is 112.2 × 51.2 mm with R5 corners, by
    wire EDM.
  - **The plate:** from 2-1/4 in. 6061 bar.
  - **The rod:** it stays at the Ø40's center so that the Ø40 still swaps in (§10.6). That puts it 8.5 mm off the
    plate's center, which the bore guides.
  - **Seals: nothing new.** The plate runs in its bore with FT-1's 0.1 mm a side, as on the Ø40, and the rod keeps its
    O-ring gland in the box's floor.
- **Z stage: no change.** Eleven millimeters of build is inside the X-VSR20A's 15 mm, and the load is far inside its
  100 N.
- **Recoater.**
  - **The stage:** the X-LSM150B, as for FT-1T. The plate is still 112 mm along x.
  - **The blade:** it grows from 46 to 57 mm along y, the plate's 51 plus FT-1's own 3 mm a side.
  - **The hopper:** a build's smallest load is 164 g, about 122 cm³ (two bars: 82 cm³; today's hopper: ~30). At the
    hopper's 20 mm width that is about 105 mm tall, or refill it once during the build.
- **Gas: re-run, see below.** The nozzle and the collector keep FT-1T's 120 and 125 mm widths and its 72 L/min. The
  wider block moves each of them 5.5 mm out, so the jet crosses 65 mm of bed, against FT-1T's 54.

**FT-1T3's gas** ([`ft1_cfd_three.md`](analysis/out/tensile/ft1_cfd_three.md),
[`ft1_cfd_speed_3mm_ft1t3.png`](analysis/out/tensile/ft1_cfd_speed_3mm_ft1t3.png),
[`ft1_cfd_speed_3mm_ft1t3_q86.png`](analysis/out/tensile/ft1_cfd_speed_3mm_ft1t3_q86.png)), against FT-1T's
even-draw run at both flows (86 L/min: [`ft1_cfd_two_q86.json`](analysis/out/tensile/ft1_cfd_two_q86.json),
[`ft1_cfd_speed_3mm_ft1b_port120_q86.png`](analysis/out/tensile/ft1_cfd_speed_3mm_ft1b_port120_q86.png)):

| 3 mm above the bed | FT-1T3, 72 L/min | **FT-1T3, 86 L/min (1.2×)** | FT-1T (two bars), 72 L/min | FT-1T (two bars), 86 L/min |
|---|---|---|---|---|
| the plate: mean (min–max), share ≥ 2.5 m/s | 2.45 (1.94–2.72), 46 % | 2.88 (2.30–3.20), 96 % | 2.46 (2.13–2.69), 44 % | 2.90 (2.51–3.17), 100 % |
| the blank nearest the nozzle | 2.63 (2.58–2.67), 100 % | 3.10 (3.04–3.15), 100 % | 2.57 (2.48–2.66), 92 % | 3.03 (2.92–3.14), 100 % |
| the middle blank | 2.47 (2.31–2.60), 36 % | 2.92 (2.72–3.07), 100 % | – | – |
| the blank nearest the collector | **2.25 (2.03–2.38), 0 %** | **2.66 (2.39–2.81), 99 %** | 2.36 (2.24–2.48), 0 % | 2.79 (2.65–2.94), 100 % |
| bed shear, max over the blanks / the plate | 0.083 / 0.098 Pa | 0.109 / 0.138 Pa | 0.077 / 0.077 Pa | 0.102 / 0.107 Pa |
| plate area over the band's 0.118 Pa top | 0 | 0.3 %, outside the blanks | 0 | 0 |
| fume caught / escaped | 97 % / 0.3 % | 97 % / 0.3 % | 94 % / 0 | 95 % / 0 |
| pressure drop | 1.6 Pa | 2.0 Pa | 1.5 Pa | 1.8 Pa |

![FT-1T3: horizontal gas speed 3 mm above the bed](analysis/out/tensile/ft1_cfd_speed_3mm_ft1t3.png)

- **The same jet, carried further.** FT-1T3 gets FT-1's own jet, about 2.7 m/s at the slot and slowing across the bed.
  The jet crosses 11 mm more bed, and the third blank's center sits 14 mm further from the slot than FT-1T's far
  blank's (48.5 against 34.5 mm). So it sees about 0.1 m/s less: 2.25 m/s against 2.36.
- **FT-1's standard, as before.** On FT-1 only the blank nearest the nozzle meets the full machine's 2.5 m/s, for two
  bars or three. FT-1's own Ø30 is at 2.5 m/s only on its upstream half (§6.2).
- **The fume is caught.** The collector draws evenly along its 125 mm, as for FT-1T, and catches 97 % of the tracers,
  with 0.3 % escaping.
- **Shear:** at most 0.098 Pa over the plate and 0.083 Pa over the blanks, inside the 63 µm pick-up band and under its
  0.118 Pa top.
- **A little more flow fixes the far blank.** At 1.2× the flow (86 L/min, 0.72 L/min per mm of slot):
  - **Speed:** every blank is at 2.5 m/s or more over 99 % of its area or better. The far blank's mean is 2.66 m/s.
  - **Shear:** it rises to 0.109 Pa over the blanks, still under the band's top. 0.3 % of the plate, all outside the
    blanks, sees more (up to 0.138 Pa).
  - **Fume and argon:** the fume is caught as before, and the argon goes up to about 17 m³ a build.
  - **Against two bars at the same flow:** FT-1T at 86 L/min, run for this comparison, puts both blanks at 2.5 m/s or
    more over all their area (the far one 2.79 m/s mean, 2.65 at its slowest) with none of the plate over the band's
    top. So at either flow the third blank runs about 0.1 m/s slower than two bars' far blank, and 1.2× is what FT-1
    needs with two bars or three. The gas doesn't decide between them.
  - **Against FT-1T at 1.5×:** two bars at 108 L/min put a third of their plate over 0.118 Pa (§6.2), so there isn't
    much room above 1.2×.
- **The hose moves with the collector.** The first FT-1T3 run moved the collector 5.5 mm out but left PR 294's exhaust
  hose where the model draws it. The hose then filled the collector's back half and closed half of its port, so the
  collector drew from one side and the far blank's corner stalled. The script now moves the hose and the feed tube
  with the collector and nozzle, and that run was discarded. The machine has the same constraint: see the stage's
  clearance below.

- **Heat.**
  - **Losses:** about 113 W at the set point (est.: plate ~51 W, block ~62 W), roughly twice the Ø40's.
  - **Heaters:** at two to three times the loss for heat-up, that is about 230–340 W: five to seven of PR 294's 50 W
    cartridges in all, the plate's two (BOM H1) and three to five in the block.
  - **The supply:** FT-1's LRS-350-24 carries seven at its full 350 W, with no headroom. §4.1's count for FT-1T (six
    to eight in the block plus the plate's two, 400–500 W) is more than it carries, which §4.1 missed. So either size
    the cartridges from the losses, as here, and keep the LRS-350-24, or fit a 24 V supply of about 600 W (Mean Well's
    HRP-600-24 class), a stock part, for headroom.
  - **Uniformity:** as on B3, the plate's ends run cooler than its middle. The same hand estimate (§10.3) puts that at a
    few kelvin with the cartridges spread along the block; `ft_thermal.py`, re-run for the long plate, will say.
  - **Laser heat:** the laser is on 80 % of each layer (FT-1T: 73 %), so the dwell that `ft_thermal.py` has to size
    grows with it.
- **The stage's clearance.** The 91 mm block, centered 8.5 mm behind the Ø40's center, ends at y +54 (Ø40 coordinates).
  - **The block alone:** PR 294's stage shield (MK-12) starts at y +56, which leaves 2 mm.
  - **With the hose:** the exhaust hose behind the collector needs about 12 mm more.
  - **The fix:** move the stage back about 12 mm, with a hopper arm 12 mm longer, or take the hose out of the
    collector's end. (The CFD case is drawn about the plate, so it already has the stage 8.5 mm further back.)
- **Oxygen and argon.** The box and its purge don't change. A 4.1 h build at 72 L/min while lasing (80 % of the time)
  and 2 L/min otherwise uses about 14 m³ of argon, or about 17 m³ at 86 L/min, against FT-1T's 9–10 m³ for two bars
  (about 11 m³ at 86 L/min). Per bar that is about the same. The argon's regulator and flow meter have to pass
  86 L/min, with two bars or three.
- **Powder and time.** Three bars: **152 g** dosed (smallest load 164 g) and **about 4.1 h** at FT-1's starting set,
  plus any dwell. Two bars: 101 g (110 g) and 3.0 h.
- **Cost and schedule.** About **$8,000–11,500** as §4.1 counts FT-1T, $500–1,000 over FT-1T. The extra covers the larger
  block and plate stock, a longer EDM path, a cartridge or two, the taller hopper and the bigger cover-slide holder.
  The window, nozzle and collector are FT-1T's. **2–4 weeks,** as FT-1T.
  - **After the decision:** §4.1's cost includes the whole X-LSM150B ($3,000–3,200). FT-1's first order now buys that
    stage for $133 more than the X-LSM100B. So FT-1T's own cost, on top of FT-1, falls to about **$4,500–7,500**, and
    FT-1T3's to about **$5,000–8,500**.

### 10.3 Full machine B3: a 112 × 51 mm module

- **Scan field: no change.** The blanks need 0.325 rad on x (limit ±0.35) and 0.141 rad on y. Their far corner is 56.7
  mm from the axis, inside the lens's ±55.3 mm a side (x 52, y 22.5).
- **Lid stack.** The beam is as long in x as for two bars and 12 mm wider in y. With B's two bars in brackets:

  | Opening | Drawn | B3: beam, x × y (round) | B: beam |
  |---|---|---|---|
  | lid bore | Ø56 | 81 × 37 (Ø88) | 81 × 24 (Ø84) |
  | drawer opening | Ø46 | 80 × 36 (Ø87) | 80 × 24 (Ø83) |
  | cover slide clear aperture | Ø42.5 | 80 × 36 (Ø87) | 80 × 24 (Ø82) |
  | field stop | Ø36 (Ø41 for M50) | 79 × 36 (Ø86) | 79 × 24 (Ø82) |
  | window flange bore | Ø42 | 78 × 36 (Ø85) | 78 × 23 (Ø81) |
  | window clear aperture | Ø45.72 | 76 × 35 (Ø83) | 76 × 23 (Ø79) |
  | window retaining ring | Ø44 | 74 × 34 (Ø80) | 74 × 23 (Ø77) |

  - **The field stop** becomes a slot about 80 × 37 mm, one more per-module insert.
  - **The window** has to clear Ø83 round, against two bars' Ø79. Both are past a Ø3 in. window, so the window question
    (§10.7) is the same for two bars and three.
  - **The cover slide** becomes a Ø4 in. slide, or a rectangle about 90 × 45 mm, with the gas knife lengthened to match.
- **Floor port.** It has to pass B3's module, about 124 × 63 mm over its walls, and the round modules' Ø96.
  - **Either shape works:** the union of the two, or one convex rounded rectangle about 124 × 100 mm, whose seal has no
    inside corners.
  - **The seal:** the floor's 3.53 mm cord.
  - **The round modules:** a flush insert with the Ø96 bore and its 2-238 seat keeps S25, M50 and L75 as drawn.
  - **A correction to B:** §3.2's 124 × 46 rectangle can't hold a Ø96 insert either, so B's port is the union or the
    124 × 100 rectangle as well.
- **Recoater: no change.** The 104 mm blade spans 51 mm, and the travel is set by the plate's length, which doesn't
  change.
- **Reservoir: the L, with an insert that shortens its outlet from 95 to about 70 mm.**
  - **The load:** a build's smallest load is 187 g, and the L's 80 % fill is 250 g, so one fill covers one build. The
    M's 104 g doesn't.
  - **A correction to B:** two bars need 125 g with the heel (19 g, est.), which is also more than the M's 104 g. So
    §3.2's M with a 45 mm insert is short by about 20 g. B takes the L with a 45 mm insert, or a refill.
- **Gas: no change** ([`three_bars_cfd_fine.md`](analysis/out/tensile/three_bars_cfd_fine.md),
  [`three_bars_cfd_planes_fine.png`](analysis/out/tensile/three_bars_cfd_planes_fine.png)). These runs are at today's
  200 + 40 L/min, re-run on the model as it stands on 2026-12-09. B's two blanks and the Ø75 control are quoted from the
  same run, so they differ slightly from §6.1's: B's slowest point is 2.55 m/s here, against 2.53 there.

  | 3 mm above the powder | Coarse mesh | Fine mesh |
  |---|---|---|
  | three blanks: mean (min–max), share ≥ 2.5 m/s | 2.89 (2.49–3.25), 100 % (99.95 %) | **2.90 (2.50–3.24), 100 %** |
  | downstream blank | 2.80 (2.49–3.09) | 2.81 (2.50–3.09) |
  | the 112 × 51 plate, share ≥ 2.5 m/s | 95.6 % | 97.9 % |
  | bed shear, max over the blanks / the plate | 0.096 / 0.097 Pa | 0.115 / 0.118 Pa |
  | for reference: B's two blanks, fine mesh | | 2.90 (2.55–3.21), 100 % |
  | for reference: the Ø75 control, fine mesh | | 2.96 (2.60–3.29), 608 Pa |

  - **The margin is thinner than for two bars.** The downstream blank's slowest point is 2.50 m/s, at the criterion,
    where B's two blanks have 0.03–0.05 m/s to spare (§6.1's run and this one). It lies along the downstream blank's
    far edge, as for B.
  - **Keep the layout centered.** Centered, the plate's highest bed shear is already at the 63 µm pick-up band's
    0.118 Pa top, at its upstream edge, with the blanks at 0.115 Pa. Moved 5 mm toward the inlet, the slowest point
    rises to 2.53 m/s, but the shear reaches 0.119 Pa over the upstream blank and 0.123 Pa on the plate. The coarse
    mesh puts all of these under 0.1 Pa, so the fine mesh is the one to trust here.
  - **Check it on the first builds,** as for B: fume and spatter on the downstream bar will show whether more margin is
    needed. If it is, the 140 mm slot (§6.1) is the next step; it wasn't run for B3.
- **Heater and uniformity.**
  - **Losses:** B3's perimeter, 326 mm, is 1.37 times the L75's, so it loses about **99–134 W at 200 °C** (B: 88–120 W).
  - **Heaters:** B's 6 × 50 W still give 2.2–3 times that, so the 350 W supply stays. Heat-up is a little slower.
  - **Uniformity:** the same hand estimate as B's gives about 2 K across each end (about 18 W through a 51 × 24 mm
    section over 20 mm of 6061). So the ends run roughly 1–3 K under the middle, as for B. A 3D thermal model is still
    needed.
  - **Laser heat:** three bars are 71 % of each layer's time, against 62 % for two, so about 14 % more heat goes into
    the plate. The dwell at the set point matters more.
- **Piston and seals.** As for B, a little larger:
  - **the bore:** 112.4 × 51.4 mm with R5 corners, by wire EDM in a 316L block. Its path is 12 % longer than B's;
  - **the wiper and scraper:** PTFE, cut to the shape;
  - **the plate mount:** a drawbar or two screws;
  - **the module:** a 20 mm stroke, on L75's rod.
- **Oxygen and pump-down: no change.** The port's seal grows to about 430 mm for the convex port, against ~302 today. That
  adds about 3 % to the machine's permeation (B's ~340 mm added about 1 %).
- **Powder and time.** Three bars: **152 g** dosed (smallest load 187 g) and **about 2.9 h**. Two bars: 101 g (125 g)
  and 2.2 h.
- **What breaks: the same as B.**
  - **Under the floor:** the zero-point clamps, since the body still reaches about x ±59–62.
  - **The robot:** the plate fingers grip the plate across its 51 mm, inside the 2F-85's ~77 mm opening (est.).
  - **No change:** the VLM tray and the machine's height.
- **Cost and schedule.** About **$6,500–11,500**, $500–1,500 over B. The extra covers the larger 316L block and plate
  stock, about an hour more of wire EDM, the L reservoir's insert and larger cover slides. **4–6 weeks,** as B.

### 10.4 Upright bars under C: three on the M50

- **The plate.** Three upright blanks fit on the **M50** (Ø50.5): one row along x, 3 mm apart, out to 16.3 mm from the
  axis. Six fit in two rows, out to 20.9 mm. Both are inside the r 22.5 mm that today's lid stack passes, so C needs
  neither the L75 nor B's lid stack.
- **Powder and time.**
  - **The M50:** a 107 mm build on it doses **517 g**, whether it carries three bars or six. Three take about 9.7 h,
    six about 11.2 h.
  - **The L75 (§3.3):** 1,165 g and 11.2 h for six.
  - **The overflow:** the M50's runs about 171 cm³, inside the bin's 221 cm³. The L75 fills the bin after 61 mm.
- **What changes, against C on the L75 (§3.3):**
  - **the module:** an M50 with a 110 mm stroke. Its honed bore is 70 mm longer (a 12 in. blank), and its rod 70 mm
    longer;
  - **Z:** the same longer actuator. THK's standard KR26 strokes are 60, 110, 160 and 210 mm, so 120 mm of travel is
    the stock **KR2602A-0160**. Its body is 50 mm longer than the KR2602A-0110's;
  - **height:** the machine rises the same 130–140 mm, because the actuator sets it;
  - **powder feed:** a side reservoir of about 500 cm³ with an auger covers a build (§3.3 sizes 500 cm³ or more for the
    L75's 1,165 g, which then needs refills). The other way is to refill the M reservoir about five times a build;
  - **heater and gas:** unchanged. The M50's 3 × 50 W heaters serve a sparse layout (16–28 % of each layer), and
    the gas over the M50 is today's. As §3.3 says for the L75, `thermal_module.py` has to be re-run for the losses at
    the deep end of a 110 mm stroke;
  - **piston and seals:** the M50's own, in the longer bore;
  - **the smallest load:** about 520 g (517 g dosed plus 2 g of leveling), plus whatever heel the auger leaves;
  - **the family:** the longer actuator serves every module, so the 40 mm-stroke S25, M50 and L75 and B's module run
    on it unchanged.
- **Cost and schedule.** About **$5,000–10,000** (C on the L75: $5,500–10,500), since the side reservoir is smaller.
  **4–7 weeks.**

### 10.5 Another way: three bars on edge, on the 112 × 34 plates

Three blanks on edge (XZ, 104 × 8 mm footprints, 13 mm tall on a base) fit side by side on the two-bar plates, with 2 mm
gaps:

| | Plate | Build | Dosed (smallest load) | Time | Holds it |
|---|---|---|---|---|---|
| Full machine B, on edge | 112 × 34 | 16 mm | 147 g (205 g) | 3.1 h | the L reservoir with a 45 mm insert |
| FT-1T, on edge | 112 × 34 | 15 mm | 138 g (147 g) | 3.9 h | a 109 cm³ hopper; the 2 mm base is cut by wire EDM, so 15 mm fits the X-VSR20A |

- **What it saves:** the wider plate, block, window stack and port, since everything stays at two bars' size.
- **What it costs:**
  - **a different orientation:** XZ bars aren't XY bars, so a study that mixes them compares two things;
  - **FT-1's stroke:** the full 15 mm, with no margin;
  - **more powder:** about the same as three flat bars, on a smaller plate.

  It is worth keeping in mind if three replicates in one build matter more than the orientation. It isn't the
  recommendation.

### 10.6 The smaller plates: swapping them in, and their smallest loads

**They still swap in.**
- **Full machine.**
  - **The port:** S25, M50 and L75 go in through the port's Ø96 insert, as today, and B's or B3's module goes in with
    the insert out.
  - **The field stop:** already a per-module insert (Ø36, Ø41 for the M50, a slot for B and B3).
  - **The reservoir:** each module takes its own: S, M, L, or L with an insert for B and B3.
  - **The swap:** module swaps are by hand between campaigns ([`modules.md`](modules.md) §2), so the robot's jobs don't
    change.
  - **C's longer actuator** serves every module.
- **FT-1.**
  - **The blocks:** the Ø40 well block and FT-1T's (or FT-1T3's) are separate blocks, each with its own nozzle and
    collector. They swap by hand together with the hopper (46 mm blade for the Ø40, 57 mm for FT-1T3).
  - **The rod and gland** stay at the Ø40's center, and the deck carries both blocks' standoff patterns.
  - **The X-LSM150B** serves both.
  - **A Ø25 sleeve** in the Ø40 well, with its own plate and an insert that shortens the hopper's outlet to about 30
    mm, would give FT-1 a smaller load. It is new: PR 294 has only the Ø40.

**Their smallest loads,** for a 10 mm build of density cubes. Each adds 0.5 mm of leveling doses and the dosing path's
heel (est.):

| Plate | Per mm of build | Smallest load | Fed from | Its 80 % fill | Build one fill covers |
|---|---|---|---|---|---|
| Full machine S25 (Ø25.2) | 1.20 g | **26 g** | S reservoir | 41 g | 22 mm |
| Full machine M50 (Ø50.5) | 4.83 g | **70 g** | M reservoir | 104 g | 17 mm |
| Full machine L75 (Ø75.8) | 10.88 g | **138 g** | L reservoir | 250 g | 20 mm |
| FT-1 Ø40 (Ø39.8) | 3.00 g | **36 g** | hopper | – | – |
| FT-1 Ø25 sleeve (Ø24.8), new | 1.17 g | **15 g** | hopper, outlet cut to 30 mm | – | – |

For a bar build, the smallest load is 110 g (FT-1T), 164 g (FT-1T3), 125 g (B) and 187 g (B3).

### 10.7 Standard parts

Three bars don't move either machine off a stocked part that two bars keep:

| Part | Two bars | Three bars | Stocked? |
|---|---|---|---|
| FT-1's recoat stage | X-LSM150B-E03 | the same | yes: Zaber, 1–5 days |
| FT-1's Z stage, scan head and lens | X-VSR20A; hurrySCAN 25, LINOS f = 254.4 | the same | unchanged |
| Full machine's scan head and lens | basiCube 20, f = 160 | the same | unchanged |
| Full machine's Z actuator, for C | THK KR2602A-0160 | the same | yes: a standard KR26 stroke |
| Windows, both machines | clear Ø76–79 mm | clear Ø80–83 mm | **not in a 1064 nm laser-line size, for either;** Edmund's Ø100 NIR II window (#29-606, 90 mm clear) covers both (below) |
| Cover slides | Ø3.5–4 in. or about 90 × 35 mm | Ø4 in. or about 90 × 45 mm | not checked against a catalog |
| Seals | the floor's 3.53 mm cord; PTFE wiper and scraper | the same, longer | stock cord; the PTFE is cut in-house |
| Plate stock | 6061 bar, 1-1/2 in. wide | 6061 bar, 2-1/4 in. wide | yes: common McMaster sizes (not re-read today) |
| Blocks, field stops, inserts, hoppers | made in-house | made in-house, larger | from stock bar and sheet |
| FT-1's heater supply | LRS-350-24, if the cartridges are sized from the losses | the same, at its limit; or a 24 V, 600 W unit (HRP-600-24 class) for headroom | yes: standard Mean Well sizes |

**The window is the one part outside a laser-line catalog, and two bars already need it.** Checked on Edmund's UK
pages on 2026-12-09 (its US pages refuse a direct read):
- **Edmund's 1064 nm λ/10 laser-line windows** come in Ø12.7, Ø25.4 and Ø50.8 mm, and Ø76.2 × 12.7 mm, the largest. I
  found no Ø101.6 mm (4 in.) one.
  - **Correction:** an earlier draft of this section named a Ø127 mm window in that line. It read the size from the
    product's address, which drops the decimal point: the part is Ø12.7 × 6.35 mm.
- **Too small:** the Ø76.2's clear aperture, 68.6 mm, is short of even two bars' 76 × 23 mm.
- **The nearest catalog part is Edmund's Ø100 × 5 mm NIR II λ/10 fused-silica window** (#29-606, Corning 7980, 90 mm
  clear, $905 list, so about $1,000). It covers two bars' Ø76–79 and three bars' Ø80–83.
  - **The coat** is broadband (750–1550 nm): up to 1.0 % reflected a surface at 1064 nm, against a laser-line coat's
    0.25 %. So about 2 % of the beam is lost at the window instead of 0.5 %, and the back reflection is about four
    times larger. That is still small: PR 294's process notes (`process/README.md` §1.5) put each V-coated window or
    slide face at 0.65–0.90 mW into the fiber's core, so at 1 % a face it is about 2.6–3.6 mW, against watts from
    the plate. Edmund doesn't list the coat's absorption, which sets the window's thermal lens (PR 294's
    `optics.py`).
  - **Damage:** Edmund gives 8 J/cm² at 1064 nm, 10 ns, a pulsed rating. The CW beam at the window is spread over
    several millimeters.
  - **Strength:** 5 mm across a Ø90–96 aperture under 1 bar keeps a safety factor of about 5 (§3.2).
  - **Fit:** it needs a Ø100 seat in the lid or door, and both have room. The full machine's lid covers a 280 ×
    190 mm chamber, and FT-1's door is about 394 × 295 mm.
- **Cheaper:** the same in 8 mm with 1λ flatness (#29-629, $625 list).
- **The other choices:** a Ø100 window with a 1064 nm V-coat made to order, or a rectangular window about 90 ×
  40–45 mm (custom).

### 10.8 Cost, schedule and the recommendation

| | FT-1T | FT-1T3 | B | B3 | C on the L75 | C on the M50 |
|---|---|---|---|---|---|---|
| Bars a build | 2 flat | 3 flat | 2 flat | 3 flat | 6 upright | 3 upright (6 for the same powder) |
| Plate | 112 × 34 | 112 × 51 | 112 × 34 | 112 × 51 | Ø75.8 | Ø50.5 |
| Dosed (smallest load) | 101 g (110 g) | 152 g (164 g) | 101 g (125 g) | 152 g (187 g) | 1,165 g | 517 g |
| Build time | 3.0 h | 4.1 h | 2.2 h | 2.9 h | 11.2 h | 9.7 h (11.2 h for six) |
| Gas over the bars, 3 mm up | 2.36 / 2.57 m/s nearest the collector / nozzle at 72 L/min; at 86 L/min, both ≥ 2.5 m/s over all their area (min 2.65) | 2.25 / 2.63 m/s nearest the collector / nozzle at 72 L/min; at 86 L/min, every blank ≥ 2.5 m/s over 99 % or more (min 2.39) | 100 % ≥ 2.5 m/s, min 2.55 | 100 % ≥ 2.5 m/s, min 2.50 | as today | as today |
| **Cost** | **$7,500–10,500** | **$8,000–11,500** | **$6,000–10,000** | **$6,500–11,500** | **$5,500–10,500** | **$5,000–10,000** |
| Cost on top of FT-1, with the X-LSM150B in FT-1's first order | $4,500–7,500 | $5,000–8,500 | | | | |
| Schedule from the go | 2–4 weeks | 2–4 weeks | 4–6 weeks | 4–6 weeks | 4–7 weeks | 4–7 weeks |

**Two bars and a second build, against three bars.** Take a set of six flat bars a condition, which also covers §5.1's
five. Turnaround between builds is about 1.5–2 h (cool, unload, clean, load, purge or pump down, heat up; est.).

| Six bars | Builds | Machine time | Powder dosed |
|---|---|---|---|
| FT-1T | 3 × 3.0 h | about 12–13 h | 303 g |
| FT-1T3 | 2 × 4.1 h | about 10 h | 303 g |
| B | 3 × 2.2 h | about 10–11 h | 303 g |
| B3 | 2 × 2.9 h | about 7–8 h | 303 g |

So three bars a build saves a fifth to a quarter of the machine time, and none of the powder. It also puts replicates under
one build's conditions (powder lot, oxygen, the plate's temperature history). That is good for comparing bars within a
build, but it isn't a substitute for repeat builds when the build-to-build spread is the question.

**The recommendation:**

- **Full machine: three bars (B3).**
  - **Gas:** today's flow holds all three blanks at 2.5 m/s or more on the fine mesh.
  - **No change to:** the chamber, the scan head, the recoater or the machine's height.
  - **Powder:** the L reservoir covers a build.
  - **Cost:** $500–1,500 more than two bars, in the same 4–6 weeks.
  - **The one thing to watch:** the downstream blank's far edge is at the 2.5 m/s criterion. Keep the layout centered,
    and look at the downstream bar's fume and spatter on the first builds, as §6.1 says for two bars.
- **FT-1: three bars (FT-1T3), if the plate is settled before the well block is cut.**
  - **Replicates:** each build gives one condition three replicates.
  - **It tests B3's plate first:** FT-1T3's plate is the full machine's 112 × 51. So FT-1 shows what that plate does to
    heat, dwell and recoat before the full machine's module is machined.
  - **Cost:** $500–1,000 more than FT-1T, in the same weeks, on the same X-LSM150B, nozzle, collector and window. With
    the stage in FT-1's first order, that is about $5,000–8,500 on top of FT-1.
  - **The gas doesn't decide it.** FT-1 wants 1.2× the flow (86 L/min) with two bars or three. At 72 L/min neither
    meets the full machine's 2.5 m/s over the blank nearest the collector; at 86 L/min both do. Two bars keep a
    little more margin there: their far blank is at 2.65 m/s at its slowest against three bars' 2.39 (1 % of that
    blank is under 2.5), and none of their plate passes the pick-up band's top (three bars: 0.3 % of it, outside
    the blanks).
  - **The work it adds:**
    - the recoat stage moves back about 12 mm, or the hose leaves the collector's end;
    - the hopper grows to about 120 cm³;
    - each build takes 4.1 h and about 17 m³ of argon at 86 L/min, against two bars' 3.0 h and about 11 m³ (per bar,
      about the same).
  - **If those don't suit FT-1's first months,** two bars and a second build cost about a quarter more machine time and
    nothing else, and the 112 × 34 plate's gas is the better-studied one, with a little more margin.
- **C: three upright bars on the M50, not the L75.**
  - **What it gives:** a 110 mm-stroke M50 holds three upright bars inside today's lid stack, or six for the same 517 g.
  - **Against the L75:** less than half its powder, and a side reservoir that covers a build. The actuator and the
    machine's height are the same.
  - **The L75 with a long stroke** is only worth it when more than six upright bars a build are wanted. That also needs
    B's lid stack to reach 16 bars.

## Sources

**This repository (PR 266's head unless noted):**
- [`decisions.md`](decisions.md) items 1 and 4;
- [`modules.md`](modules.md) §2–3 and [`cad/module_params.py`](cad/module_params.py) (module, recoat, reservoir and gas geometry);
- [`optics.md`](optics.md) §1.4, §8.3, §9.3 and `analysis/optics/beam_path.py` (the lid stack, k, the reach as drawn);
- [`gas-flow.md`](gas-flow.md) and `analysis/cfd/` (the CFD layout and post-processing re-used here);
- [`heat.md`](heat.md) §1 (laser heat in the modules and the cooling fix);
- [`hot-swap.md`](hot-swap.md) §3.2a (the zero-point clamps and the space under the floor);
- [`vacuum-and-purge.md`](vacuum-and-purge.md) (pump-down and moisture);
- [`requirements-later.md`](requirements-later.md) (larger modules);
- [`low-profile.md`](low-profile.md) (the VLM tray);
- [`robot-ops.md`](robot-ops.md) and [`assembly.md`](assembly.md) (the robot's jobs and the assembly steps);
- [`outsourcing.md`](outsourcing.md) (shop rates);
- `bom.csv` (prices).

**FT-1:** [PR 294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294), branch `claude/desktop-lpbf-fast-track`:
`desktop-lpbf/fast-track/README.md`, `process/README.md` (the optics, the back-reflection rule and the process window),
`cad/ft_model.py` (the geometry), and `analysis/cfd/` (the purge CFD re-used in §6.2 and §10.2). For §5.4:
`parts.csv` (M1c, M2, C5, H1), `cad/ft_vendor.py`, `cad/ft_checks.py`, `cad/ft_cassette.py`,
`control/ftctl/config.py`, `control/ftctl/hw/zaber.py` and `control/README.md` (the LRS-350-24 heater supply).

**Vendors (§5.4, §10):**
- Zaber, [X-LSM150B-E03](https://www.zaber.com/products/linear-stages/X-LSM-E/details/X-LSM150B-E03), read 2026-12-09:
  $3,004, 1–5 days, 152.4 mm, 104 mm/s, 25 N, 250 N, 0.43 kg, 350 mA at 24–48 V.
- THK KR26 standard strokes (60, 110, 160 and 210 mm, on 150–300 mm rails), from search results over THK's
  [KR catalog](https://tech.thk.com/upload/catalog_claim/pdf/209e_kr.pdf) and Oriental Motor's
  [KR26 listing](https://catalog.orientalmotor.com/en-us/printcompare/linear-actuators-linear-slides-only/thk-lm-guide-actuator-kr26).
- Edmund Optics' windows, read on its UK pages on 2026-12-09 (the US pages refuse a direct read):
  [50.8 × 9.53 mm, 1064 nm λ/10](https://www.edmundoptics.co.uk/p/508mm-dia-1064nm-10-fused-silica-window/39556)
  (45.72 mm clear), [76.2 × 12.7 mm, 1064 nm λ/10](https://www.edmundoptics.co.uk/p/762mm-dia-127mm-thick-1064nm-10-fused-silica-window/47983)
  (68.58 mm clear), [12.7 × 6.35 mm, 1064 nm λ/10](https://www.edmundoptics.co.uk/p/127mm-dia-1064nm-10-fused-silica-window/39554)
  (the part an earlier draft read as Ø127), and [#29-606, 100 × 5 mm NIR II λ/10](https://www.edmundoptics.co.uk/p/100mm-dia-5mm-thick-nir-ii-10-fused-silica-window/55525)
  (90 mm clear; Rabs ≤ 1.0 % at 800–1550 nm; 8 J/cm² at 1064 nm, 10 ns; Corning 7980). US prices from search
  results: #29-606 $905, #29-629 (100 × 8 mm NIR II, 1λ) $625.

**Standards.** I had no licensed copy of any ASTM or ISO standard. Figure values come from vendor copies and search
snippets, as §1 says.
- ASTM E8/E8M-25, *Standard Test Methods for Tension Testing of Metallic Materials*
  ([ASTM](https://store.astm.org/e0008_e0008m-25.html)). The Figure 1 and 8 values are as reproduced by
  [Universal Grip Co.](https://www.universalgripco.com/astm-e8) and ZwickRoell
  ([E8](https://www.zwickroell.com/industries/metals/metals-standards/metals-tensile-test-astm-e8/),
  [mini-tensile and ISO/TS 6892-5](https://www.zwickroell.com/industries/metals/metals-standards/mini-tensile-test-ts-iso-6892-5/)).
- Laboratory Testing Inc., round tensile sample sizes,
  [4D](https://labtesting.com/wp-content/uploads/2016/05/company_sample_sizes_4d_round_tensile.pdf) and
  [5D](https://www.labtesting.com/wp-content/uploads/2016/05/company_sample_sizes_5d_round_tensile.pdf).
- DIN 50125:2022-08, tensile test pieces (forms A, B, C); ASTM B557 for aluminum products
  ([ASTM](https://store.astm.org/standards/b557)); ASTM E1012 (load-train alignment).
- NASA-STD-6030, *Additive Manufacturing Requirements for Spaceflight Systems*, 2021-04-21
  ([PDF](https://standards.nasa.gov/sites/default/files/standards/NASA/Baseline/0/2021-04-21_nasa-std-6030-approveddocx.pdf)).
- NASA-STD-6033, *Additive Manufacturing Requirements for Equipment and Facility Control*, revalidated 2026-01-07
  ([PDF](https://standards.nasa.gov/system/files/tmp/2026-01-071%20NASA-STD-6033%20-%20Final%20revalidated.pdf)).
- NCAMP ND-ME 001, LPBF operational qualification, Wichita State University NIAR, 2025
  ([PDF](https://www.wichita.edu/industry_and_defense/NIAR/Documents/ND-ME-001-OQ-Spec_Issued.pdf)).
- ISO/ASTM 52927:2024, sold by ASTM as F3122-24 ([ASTM](https://store.astm.org/f3122-24.html)); ISO/ASTM 52909:2024
  ([ISO](https://committee.iso.org/standard/87956.html)); ISO/ASTM 52908:2023 (contents only).
- ISO/ASTM 52900:2021; ISO 17295:2023 ([ISO](https://committee.iso.org/standard/76471.html)); ISO/ASTM 52921:2013,
  withdrawn by ISO in 2023 ([ISO](https://committee.iso.org/standard/62794.html)).
- ASTM F3318-18, AlSi10Mg by PBF ([ASTM](https://store.astm.org/f3318.html)). Table 2 is as quoted on EPOC CRAFTER's
  AlSi10Mg data sheet (rev. 2026-05-28), and the ranges agree with Total Materia's. ASTM F3184, F3055 and F3001
  (previews only).
- ISO/TS 6892-5:2025 (miniature specimens); ISO 6892-1:2019.
- NIST IR 8234 (2019), on machining small LPBF tensile specimens ([doi:10.6028/NIST.IR.8234](https://doi.org/10.6028/NIST.IR.8234)).
- VTT-R-03160-16 (2016), on machining allowances for LPBF prints
  ([VTT](https://sarjaweb.vtt.fi/julkaisut/muut/2016/VTT-R-03160-16.pdf)); VDI 3405 Part 3.

**Literature.** Papers by national-lab authors are cited by institution, because this repository is public.
- Dzugan et al. 2024, Theor. Appl. Fract. Mech. 131, the F42 miniature-specimen interlaboratory study,
  [doi:10.1016/j.tafmec.2024.104410](https://doi.org/10.1016/j.tafmec.2024.104410).
- Dzugan et al. 2022, Materials 15, [doi:10.3390/ma15134724](https://doi.org/10.3390/ma15134724).
- Bass et al. 2022, ASME MSEC2022-85310, [doi:10.1115/MSEC2022-85310](https://doi.org/10.1115/MSEC2022-85310).
- Tradowsky et al. 2016, Mater. Des. 105, [doi:10.1016/j.matdes.2016.05.066](https://doi.org/10.1016/j.matdes.2016.05.066).
- Kempen et al. 2012, Phys. Procedia 39, [doi:10.1016/j.phpro.2012.10.059](https://doi.org/10.1016/j.phpro.2012.10.059).
- Hitzler et al. 2017, Materials 10, [doi:10.3390/ma10101136](https://doi.org/10.3390/ma10101136).
- Leicht et al. 2021, Adv. Ind. Manuf. Eng. 2, [doi:10.1016/j.aime.2021.100037](https://doi.org/10.1016/j.aime.2021.100037).
- Sert et al. 2020, Prog. Addit. Manuf., [doi:10.1007/s40964-020-00131-9](https://doi.org/10.1007/s40964-020-00131-9)
  (search snippet only).
- Sandia National Laboratories: Addit. Manuf. 32 (2020) 101090,
  [doi:10.1016/j.addma.2020.101090](https://doi.org/10.1016/j.addma.2020.101090); JOM 73 (2021),
  [doi:10.1007/s11837-021-04888-4](https://doi.org/10.1007/s11837-021-04888-4).
- National Research Council Canada: J. Manuf. Mater. Process. 8 (2024) 297,
  [doi:10.3390/jmmp8060297](https://doi.org/10.3390/jmmp8060297).
- Carnegie Mellon University and NIST: "Computational analysis and experiments of spatter transport in a laser powder bed
  fusion machine", Addit. Manuf. (2024) ([NIST](https://www.nist.gov/node/1845996)). Spatter travels mainly downstream,
  and parts side by side across the flow may trade less of it than parts one behind another (§10.1). Read from its
  abstract.

## Done and not done

**Added after Sterling's decisions of 2026-12-09 (PR #339):**
- **Done:**
  - **The decisions,** recorded in §5.3 and dated. §5.4 lists what the X-LSM150B changes in PR 294's BOM: the stage,
    the Zaber order, the deck, the shield, the bracket, the control config, the vendor model and the checks.
  - **Three bars a build (§10),** for FT-1T, the full machine's flat module and C. Each covers:
    - the layout and its spacing, and the scan field;
    - the lid or window stack, opening by opening;
    - the recoater, hopper or reservoir;
    - the gas, re-run in OpenFOAM on both machines: the full machine on both meshes, FT-1T3 at 72 and 86 L/min, and
      FT-1T's two bars at 86 L/min for a like-for-like check (which also showed that 86 L/min is FT-1T's fix, §6.2);
    - the heater and the plate's uniformity, the piston and seals;
    - powder and the smallest load, cost and schedule;
    - which parts are stocked;
    - two bars and a second build, against three bars;
    - a recommendation per machine.
  - **The smaller plates (§10.6):** checked that they still swap in beside the bar module, with each one's smallest load.
  - **The window (§10.7),** checked on Edmund's pages: its 1064 nm line stops at Ø76.2 mm, and the nearest catalog
    part is its Ø100 × 5 mm NIR II window (#29-606, about $1,000). Its broadband coat's back reflection, checked
    against PR 294's §1.5, stays at a few milliwatts.
  - **Five corrections to the earlier sections, found on the way:**
    - B's floor port (§3.2) can't hold a Ø96 insert as a 124 × 46 rectangle;
    - B's M reservoir is about 20 g short once the heel is counted;
    - §4.1's heater count for FT-1T (400–500 W) is more than FT-1's LRS-350-24 carries; sized from the losses, five
      to seven 50 W cartridges are enough;
    - FT-1T's cost (§4.1) includes the whole X-LSM150B, which FT-1's first order now buys, so FT-1T's own cost falls
      by about $3,000;
    - the Ø127 mm Edmund window this study first named (§10.7) is a Ø12.7 mm part.
- **Not done:**
  - **No CAD,** as before: B3, FT-1T3 and the M50 with a 110 mm stroke aren't modeled. PR 294's branch isn't edited.
  - **The CFD is still a first pass:**
    - FT-1T3 ran on PR 294's default mesh only. Its case is drawn about the plate, with the window stack and the stage
      where the model draws them;
    - B3 on the full machine is sampled over a flat floor, with the module's walls left out, as before;
    - PR 294's argon regulator and flow meter weren't checked against 86 L/min.
  - **Estimates, not checks:** the heels (from the CAD's dimensions), FT-1T3's heat losses, the turnaround between
    builds and the costs.
  - **Cover slides:** their sizes weren't checked against a catalog. The broadband window coat's absorption, which
    sets its thermal lens, isn't listed, and PR 294's thermal-lens check wasn't re-run for it.
  - **The spatter study** was read from its abstract only.

**Done in the first study (§1–§9):**
- **The specimen (§1).** This covers:
  - E8/E8M-25's sub-size flat bar and Figure 8's small rounds, with their tolerances;
  - the blanks, machining stock and footprints, laid flat, on edge and upright;
  - what NASA-STD-6030 and 6033, NCAMP, ISO/ASTM 52927 (which replaced F3122), 52909 and F3318 expect;
  - whether testing as built or machined matters. It does, by a few percent in strength and more in elongation, more as
    the bar shrinks.
- **Options for both machines (§3, §4).** A, B, C and C′ on the full machine; FT-1T, A and C on FT-1. Each covers what
  applies of:
  - the scan field, window, chamber and lid;
  - the recoater and reservoirs;
  - the gas;
  - the heater, piston, seals, oxygen and pump-down;
  - powder per build and cost, and shop hours and schedule for all but FT-1's A and C and the full machine's C′.
- **The gas, re-run (§6).** The full machine's cross-flow in OpenFOAM: for B at today's flow (on the coarse and the fine
  mesh) and with a 140 mm slot, and for Ø120. FT-1's own purge case with a 112 × 34 plate, four runs. The control cases
  reproduce the repo's results.
- **The optics, re-run (§7).** Scan angles and the clear apertures each opening needs, on both machines, and the lid
  stack's footprint for A and B. The re-implementation reproduces optics.md's reach for today's L75.
- **Sketches (§8):** top views of every candidate plate, side sections of B on both machines, and the CFD planes.
- **What breaks (§9).** A sweep of PR 266's model and notes: the robot's jobs, the VLM tray, the assembly steps, and the
  checks to re-run with their run times. It also found four numbers in the repo that are stale or disagree.
- **One path per machine (§5)**, with what each costs and buys, and the decisions for Sterling (§5.3).
- **Linked from the README,** in its status block and file table.
- **Checked:** a second reader went through the numbers against the outputs, the repo and PR 294, and the fixes are in.
  One of them moved FT-1's keep-off from the lens axis to PR 294's written 16 mm.

**Not done in the first study:**
- **No CAD.** B's module, floor port and lid stack aren't modeled, and nor is FT-1T's well block: PR 266's model is
  untouched, as the issue asked. So there is no interference check, FEA, drawing or BOM change yet; §9 lists what to
  re-run once a later run draws them.
- **The CFD is a first pass:**
  - the full machine's runs are over a flat plate, with the module's walls left out and the upper slot 4 mm higher than
    the model now draws it; only B's base case ran on the fine mesh, where its margin is 0.03 m/s;
  - Ø120 wasn't tried above 320 L/min;
  - FT-1T's nozzle and collector manifolds aren't modeled; the runs assume they spread the gas evenly.
- **Heat:** no 3D thermal model of B, since the module model is axisymmetric, and no thermal or dwell run for FT-1T.
- **Costs** are estimates built from the BOM's prices and the shop rate, not quotes.
- **Not re-run:** the robot jobs, the two-arm planner, the renders and the drawings. Nothing in the model changed, so
  their results still stand for today's design.
- **The standards:** I read no licensed text of E8/E8M or of the ISO standards. The figure notes and F3318's minima come
  from vendor copies and search snippets, and ISO/ASTM 52908 and F3318's specimen clauses weren't read.
- **FT-1's beam-tube heights** are estimated (§7.2).
- **Settled on 2026-12-09:** the specimen is the sub-size flat bar (§5.3). Whether the tester's grips take it is still to
  confirm with whoever tests.
