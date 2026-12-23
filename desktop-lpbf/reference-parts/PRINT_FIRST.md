# Ten reference parts to print first on FT-1

Issue 430. These are the ten reconstructions in [`catalog.md`](catalog.md) that we'd print first on FT-1
(`desktop-lpbf/fast-track/` on the `claude/desktop-lpbf-fast-track` branch). Each one is a real aerospace part that has
flown, been qualified, or been tested (hot fire, engine run or antenna range). Its geometry comes from stated dimensions or scaled figures
(grade B or C, not a guessed envelope), and the piece fits an FT-1 bed (at full size, except the Bradford and F-22 brackets
at 0.55x and 0.6x). Most pieces carry one feature
near FT-1's limits: walls under 0.4 mm, channels under 0.8 mm, angled orifices, or closed internal passages.

The pieces are already cut out of the models by [`make_print_sections.py`](make_print_sections.py): each part's
`print/` folder has the STEP, the STL, a preview and a JSON record of the fit. The cut faces are flat and open
any channels they cross, which also lets the powder out.

**Materials.** FT-1's first powder is AlSi10Mg and its second is 316L. #1 was made in AlSi10Mg, and #2 and #3
in aluminum alloys their makers don't name; the others were Ti-6Al-4V, nickel alloys or copper alloys. Printed in
AlSi10Mg or 316L they test the geometry (resolution, overhangs, powder removal, distortion), not the real part's
strength or temperature capability.

**Beds** (from `refpart.py`, with a 2 mm margin at each edge): the T3 plate is 112 x 51 mm with 11 mm builds; the D40
plate is 39.8 mm across with 15 mm builds. The FT-1 thresholds used below are our estimates from the 76 um spot and
common LPBF practice, not FT-1 measurements: a wall under 0.4 mm is near the limit and under 0.2 mm is below it; a
channel under 0.8 mm is near the limit and under 0.4 mm is below it.

| # | Part | Grade | Status | Piece (full size unless noted) | Bed | What it tests |
|---|---|---|---|---|---|---|
| 1 | [PolarCube 118.75 GHz corrugated feed horn](polarcube-corrugated-feed-horn-118ghz/RECONSTRUCTION.md) | B | RF-measured at NIST (2017) | [aperture end, 17 x 17 x 14 mm](polarcube-corrugated-feed-horn-118ghz/print/aperture-end-14mm.stl) | D40 | 0.28 mm corrugation teeth and 0.56 mm slots, built cone-up like the original; AlSi10Mg, as the original was printed |
| 2 | [Trident II D5 connector backshell](trident-ii-d5-connector-backshell/RECONSTRUCTION.md) | C | flown on three Trident II D5 test flights (March 2016) | [whole part, 25 x 8 x 12 mm](trident-ii-d5-connector-backshell/print/whole-part.stl) | D40 or T3 | a whole flown aluminum part: 1 mm hood walls, a 6 mm roof span over the open underside, the cable spout and 1.7 mm ear holes |
| 3 | [AH-1Z Viper weapons-pylon fitting (FRCE)](frce-ah1z-pylon-fitting/RECONSTRUCTION.md) | C | delivered 2025; the depot calls it flight-certified, another source non-flight-critical | [whole part, 50 x 17 x 6 mm](frce-ah1z-pylon-fitting/print/whole-part.stl) | T3 | a whole certified aluminum part: flatness, hole size and position |
| 4 | [Perseverance MOXIE heat exchanger](perseverance-moxie-heat-exchanger/RECONSTRUCTION.md) | C | flown to Mars (2021) | [channel field, 56 x 46 x 8 mm](perseverance-moxie-heat-exchanger/print/channel-field-56x46.stl) | T3 | about 46 closed horizontal channels 0.56 mm wide under a 3.25 mm roof; clearing powder from them |
| 5 | [NASA 1.2K LOX/GH2 shear-coax injector (PC020)](nasa-1-2k-shear-coax-injector-pc020/RECONSTRUCTION.md) | C | hot-fire tested (2012–2013) | [face core, 35.8 mm across, 15 mm tall](nasa-1-2k-shear-coax-injector-pc020/print/face-core-36mm.stl) | D40 | 12 coax elements: 2.2 mm posts, 1.0 mm bores, 0.35 mm annular fuel gaps (below the limit) |
| 6 | [SDL / Velo3D half-ESPA propellant tank](sdl-velo3d-half-espa-titanium-propellant-tank/RECONSTRUCTION.md) | C | qualified (2024) | [wall and vane coupon, 100 x 32 x 11 mm](sdl-velo3d-half-espa-titanium-propellant-tank/print/wall-vane-coupon-100x45x11.stl) | T3 | the 3.2 mm wall, a 2 mm PMD vane root and two exterior ribs, the joint where the tank yielded first in burst |
| 7 | [NASA LOX/CH4 gas-generator injector (PG056)](nasa-lox-ch4-gas-generator-injector-pg056/RECONSTRUCTION.md) | C | hot-fire tested (2017) | [face core, 35.8 mm across, 15 mm tall](nasa-lox-ch4-gas-generator-injector-pg056/print/face-core-36mm.stl) | D40 | triplet elements: small angled orifices meeting at an impingement point |
| 8 | [Siemens SGT-400 cooled turbine blade](siemens-sgt-400-am-turbine-blades/RECONSTRUCTION.md) | C | full-load engine test | [airfoil slice, 28 x 12 x 11 mm](siemens-sgt-400-am-turbine-blades/print/airfoil-slice-11mm.stl) | T3 | a cooled airfoil section: internal cavity walls and trailing-edge slots |
| 9 | [Bradford Space Comet propulsion bracket](bradford-comet-titanium-brackets/RECONSTRUCTION.md) | C | flown | [whole part at 0.55x, 55 x 11 x 13 mm](bradford-comet-titanium-brackets/print/whole-part-0.55x.stl) | T3 | a topology-optimized arm with thin webs and lugs, at reduced scale |
| 10 | [F-22 cockpit kick-panel bracket](f22-cockpit-kick-panel-bracket/RECONSTRUCTION.md) | C | installed on an operational F-22 (Dec 2018) | [whole part at 0.6x, 47 x 23 x 11 mm](f22-cockpit-kick-panel-bracket/print/whole-part-0.6x.stl) | T3 | a small titanium flight bracket, at reduced scale |

Also cut and ready: the [NASA Nanolaunch 100 lbf injector face core](nasa-nanolaunch-100lbf-injector/print/face-core-36mm.stl)
(hot-fired in 2013; element orifices, an igniter port and a ring of 0.5 mm film-cooling holes), the
[TF33 anti-ice gasket half ring](tf33-anti-ice-gasket/print/half-ring.stl) (US Air Force, tested), the [Delavan dual-fuel nozzle tip exit end](delavan-am-nozzle-tip-us20140367494/print/exit-end-15mm.stl)
(patent geometry: swirl vanes and 0.6 mm ports) and the [Optisys Ka-band array tube mouths](optisys-ka-band-4x4-monopulse-array/print/tube-mouths-3x3-11mm.stl)
(nine of the sixteen horn tubes at full size, 36.3 x 36.3 x 11 mm on T3: 0.8 mm walls and 0.6 mm slots, tested to 30 GHz).

## Why these ten

1. **PolarCube feed horn.** The best-documented small part in the catalog: the NIST/IEEE article gives a
   dimensioned drawing (13.91 mm aperture, 24.5 deg flare, 32 mm to the apex) and the corrugation design (0.28
   lambda deep at lambda/3 pitch), so the model is grade B. It was printed in AlSi10Mg, FT-1's own first powder,
   standing cone-up with no supports, then bead blasted from Ra 7.6 to 3.2 um. The aperture end is the hardest
   part to print: 0.28 mm teeth between 0.56 mm slots, built as horizontal rings. A corrugation count, a slot
   profile and a surface measurement compare directly with the published horn.
2. **Trident II D5 backshell.** Lockheed Martin's first 3D-printed part on a US Navy fleet ballistic missile: an
   aluminum connector backshell, about an inch across, that flew on three Trident II D5 test flights in March
   2016 and was designed and made in about half the usual time. The model is scaled from Lockheed Martin's press
   photo (+-25 %), and the whole part fits either bed at full size. Built base-down, its hood roof spans about
   6 mm over the open underside, so it tests how far FT-1 can bridge, along with 1 mm walls and small holes.
3. **AH-1Z pylon fitting.** Fleet Readiness Center East calls it its first flight-certified metal AM part (another
   source says it is not flight-critical); delivered to the H-1 fleet support team in early 2025. With the Trident
   backshell, it is one of two whole flight parts in the catalog that fit FT-1 at full size. It is simple (a plate, a raised boss, two holes), so it
   is a clean check of flatness, hole size and position. The scale comes from a hand in a public-domain DVIDS
   photo (+-15 %).
4. **MOXIE heat exchanger.** It flew to Mars, and its makers X-rayed it to check that no powder was left in the
   channels. The coupon holds about 46 horizontal channels 0.56 mm wide and 1.5 mm tall, under a roof printed
   with no supports, so it tests whether FT-1 can close small channels and whether the powder comes back out.
   The plate length is an estimate ("palm-size"), so the channel size is plausible rather than measured.
5. **NASA 1.2K injector.** NASA's 2013 one-piece printed subscale injector: first fired in June 2013, two printed
   units ran 11 mainstage tests with no performance difference from conventional injectors, and these injectors
   have more than 7,000 s of firing between them. The face core holds the 12-element inner ring: 2.2 mm posts, 1.0 mm bores and 0.35 mm annular fuel gaps. The gap is below our powder-clearing
   estimate, so this one tells us where FT-1's limit really is.
6. **SDL tank coupon.** The tank passed proof (600 psi), burst (800 psi held, 1,875 psi to failure with leak before
   burst), 1,005 pressure cycles and 14.1 Grms random vibration. The coupon is the 3.2 mm wall with one 2 mm vane
   root and two exterior ribs, 11 mm tall. The paper says the peak stress sat on the fillet where a vane meets the
   sidewall, so this is the joint to look at in a cross-section or a bend test.
7. **NASA PG056 gas-generator injector.** LOX/methane, hot-fired in 2017. Its triplet elements put small orifices at
   an angle to the build direction, which a coaxial face does not test.
8. **Siemens SGT-400 blade.** Passed a full-load engine test. The 11 mm slice of the airfoil has internal cavity
   walls and trailing-edge slots, the features a cooled blade depends on. The scale comes from the stated 180 g
   mass.
9. **Bradford Comet bracket.** Flown. A topology-optimized titanium arm, sized from the M3 counterbores in two
   product photos, printed here at 0.55x so the whole part fits the T3 plate.
10. **F-22 kick-panel bracket.** A titanium bracket installed on an operational F-22 during depot maintenance at
    Hill Air Force Base in December 2018, to be watched in service and fitted fleet-wide if it held up. Drawn from a
    public-domain Air Force photo, and printed at 0.6x so the whole part fits.

## How the list was chosen

[`rank_print_candidates.py`](rank_print_candidates.py) scores every reconstruction on geometry grade, flight or
qualification status, FT-1 fit (whole part, scale or section), features near FT-1's limits, and alloy (AlSi10Mg
first); [`make_print_sections.py`](make_print_sections.py) holds the cuts. The ten above are the top of that ranking, picked so the list doesn't repeat
one kind of part: one RF part, two whole parts at full size, a heat exchanger, two injector faces, a tank wall,
a turbine airfoil and a scaled bracket pair. Grade-D parts (envelopes) were left out even when they fit, because a print
of a guessed shape tells us about FT-1 but not about the real part.
