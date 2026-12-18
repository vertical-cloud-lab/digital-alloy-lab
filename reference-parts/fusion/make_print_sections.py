"""Cut the FT-1 print pieces for the parts in PRINT_FIRST.md out of their reconstructions.

Copied from vertical-cloud-lab/aerospace-am-reference-parts at commit 561a5fa (2026-12-14); the SECTIONS table is the fusion one.

    python make_print_sections.py <slug> [<slug> ...]     (CadQuery env; one part per call keeps memory bounded)

For each slug in SECTIONS this imports `<slug>/<slug>.step`, keeps the part inside a box or cylinder given in the
model's own coordinates (or the whole part), scales it if asked, and writes `<slug>/print/<name>.step`, `.stl`, a
preview `.png` and `<name>.json` (size, FT-1 bed and fit, fine features). The pieces are geometry for test prints:
cut faces are flat and open any internal channels they cross, which is what lets the powder out of a coupon.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import _vtk_render, ft1_fit  # noqa: E402

# name, kind ("whole" | "box" | "cyl"), params (model mm), scale, what it tests
SECTIONS = {
    "ipp-igcv-w-cu-lattice-composite-heat-sink-mockups": [
        ("armor-and-graded-lattice-11mm", "box", dict(x0=-31, x1=31, y0=-12, y1=12, z0=11.0, z1=22.5), 1.0,
         "the castellated armor (4 mm tiles, 0.25 mm gaps) and the top 6 mm of the honeycomb, walls stepping from 1.0 "
         "to 0.48 mm; built armor-down, as Fraunhofer IGCV built the tungsten preform"),
    ],
    "w7x-lpbf-cucrzr-gyroid-tpms-heat-sink-specimen": [
        ("gyroid-field-30x30-11mm", "hook", dict(x0=35, x1=65, y0=-15, y1=15, z0=-1.5, z1=9.5, angtol=0.6), 1.0,
         "a 30 x 30 mm field of the gyroid (3 x 3 cells of 10 x 10 x 5 mm, 1.2 mm walls) standing on the bottom shell, "
         "cut 0.5 mm under the roof so it is 11 mm tall and the powder can leave from the top and all four sides; "
         "print it shell-down"),
        ("closed-channel-20x20", "hook", dict(x0=40, x1=60, y0=-10, y1=10, z0=-1.5, z1=11.5, angtol=0.6), 1.0,
         "a 20 x 20 mm column through the whole channel, both shells included (13 mm tall, D40 plate): the roof "
         "printed over the gyroid without supports, open at the four cut faces for powder removal"),
    ],
    "ukaea-nottingham-lpbf-in718-gyroid-hive-test-structures": [
        ("roof-and-gyroid-11mm", "hook", dict(x0=-15, x1=15, y0=-25, y1=25, z0=9, z1=20, angtol=0.6), 1.0,
         "the full 30 x 50 mm body from 9 mm up to the tile line: the 3 mm roof, the top 8 mm of the 0.7 mm gyroid "
         "sheets in 10 mm cells, the 2.5 mm side walls and the tops of the four thermocouple sleeves; open at both "
         "ends and the bottom for powder removal; print it roof-down"),
    ],
    "csx-printed-alsi10mg-hts-coil-bobbin": [
        ("arc-20mm", "box", dict(x0=-10, x1=10, y0=80, y1=130, z0=-30, z1=30), 1.0,
         "a 20 mm arc of the bobbin at the loop's long side, full size: the 5 mm web, both 5 x 10 mm channels and the 3 mm "
         "separator; print it on its inner face so the channels open upward, in AlSi10Mg like the original"),
    ],
    "uiuc-limit-dmls-316l-ordered-foam-lithium-plate": [
        ("af-lattice-36mm-11mm", "box", dict(x0=20.5, x1=56.5, y0=-18, y1=18, z0=1.5, z1=12.5), 1.0,
         "a 36 x 36 mm piece of the Af zone, full size: 0.5 mm square struts at 3 mm pitch, three cells tall, on the top "
         "1.5 mm of the base plate (11 mm in all, T3); print it base down, same alloy as FT-1's 316L"),
    ],
    "uiuc-apollo-printed-tantalum-ordered-mesh-lithium-flow-plate": [
        ("mesh-corner-6mm", "box", dict(x0=39, x1=76, y0=1.5, y1=38.5, z0=-0.5, z1=6.5), 1.0,
         "a full-size 36 x 36 mm corner of the stand-in mesh with its 2 mm base: 1 mm struts bridging 2 mm pores, the "
         "open lattice a lithium flow plate needs (the strut and pitch are stand-ins, so it tests the form)"),
    ],
    "asipp-am-la-ips-rafm-blanket-first-wall-mockup": [
        ("fw-corner-slice-60x46-11mm", "box", dict(x0=0, x1=60.5, y0=-0.5, y1=45.5, z0=26, z1=37), 1.0,
         "a full-size 11 mm slice of one first-wall corner: the 20 mm wall turning its 25 mm corner, with one 8 mm "
         "square channel opened as a groove by the cut (316L on FT-1, not LA-IPS; the sizes are stand-ins)"),
    ],
    "iter-icrf-slm-316l-antenna-strap-prototype": [
        ("plate-slice-99x40-10mm", "box", dict(x0=-110, x1=-11, y0=-16.5, y1=24, z0=5, z1=15), 1.0,
         "a full-size 10 mm slice across the stand-in strap plate: one 40 mm edge bar and five 9 mm channels with 2 mm "
         "webs, printed with the channels vertical, in 316L like the prototype (the sizes are stand-ins)"),
    ],
    "w7x-lpbf-316l-endoscope-pinhole-head": [
        ("six-channel-band-26x80", "box", dict(x0=31, x1=57.5, y0=-40, y1=40, z0=0, z1=8), 1.0,
         "a 26.5 x 80 x 8 mm band of the front plate, full size: all six 3.45 mm channels at 5.5 mm pitch inside the "
         "8 mm plate (S1's wall and channel sizes), open at both ends for flushing; print it flat, in 316L like the original"),
        ("pinhole-flare-60x42", "box", dict(x0=-30, x1=30, y0=-21, y1=21, z0=0, z1=8), 1.0,
         "a 60 x 42 x 8 mm piece of the front plate around the 10 x 28 mm elliptical pinhole (S1), with its outward "
         "120 degree flare: a test of the thin edge and the 30 degree overhang when printed flat"),
    ],
    "fzj-ipt-lmdw-tungsten-deposit-pfc-mockups": [
        ("tile-with-crossed-beads", "box", dict(x0=81.5, x1=108.0, y0=-16, y1=16, z0=18.0, z1=29.0), 1.0,
         "one W double tile with its two crossed LMD-w bead layers and the 0.5 mm monoblock slot, on the top 4 mm of the "
         "copper bar, full size (26.5 x 32 mm, about 10 mm tall, T3); a fit and look model of a DED repair layer"),
    ],
    "sandia-mykonos-lpbf-316l-powerflow-cathode": [
        ("hollow-tube-flare-rod", "box", dict(x0=62.0, x1=111.0, y0=-4.5, y1=4.5, z0=-4.5, z1=4.5), 1.0,
         "the cone's apex, the hollow 2.9 mm tube with its 0.45 mm wall, the flare and the 8.4 mm rod with its screw "
         "hole, full size, lying along the bed (49 x 9 x 9 mm, T3); prints with supports under the round rod, in 316L "
         "like the original"),
    ],
    "kit-ebm-tungsten-armor-mockups": [
        ("roof-and-fins-11mm", "box", dict(x0=-29, x1=29, y0=-14, y1=14, z0=4.0, z1=15.0), 1.0,
         "the hypervapotron channel's roof with its 4 mm fins at 3 mm pitch and the channel side walls; print it "
         "roof-down so the fins grow up from the plate"),
    ],
    "amaze-ccfe-ebm-copper-divertor-element": [
        ("armor-half-11mm", "box", dict(x0=-26, x1=26, y0=-16, y1=16, z0=9.0, z1=20.5), 1.0,
         "the armor-side half of the block: the ligament over the 12 mm bore (opened as a half channel at the cut) and "
         "the braze seat; print it armor-face down"),
    ],
    "tue-differ-printed-tungsten-liquid-metal-target": [
        ("slot-profile-slab-11mm", "box", dict(x0=-14, x1=14, y0=-5.5, y1=5.5, z0=-0.5, z1=17.5), 1.0,
         "an 11 mm slab through the middle, brim and floor included, laid on its cut face: each layer holds the whole "
         "void profile inside the closed wall, from the 4 mm reservoir to the 0.1 mm gaps (below FT-1's resolution), so "
         "it shows where gaps close"),
    ],
    "kit-slm-dcll-flow-channel-insert": [
        ("open-end-double-wall-11mm", "box", dict(x0=-25, x1=25, y0=-15, y1=15, z0=-0.5, z1=11.0), 1.0,
         "the bottom 11 mm of both legs, built spacer-down: two 0.8 mm walls with a 0.8 mm gap all round, the feature KIT "
         "found at the limit of SLM, open at the top so the powder can come out"),
    ],
    "ornl-cfs-waam-vacuum-vessel-toroidal-segment": [
        ("lip-and-arm-slab-11mm", "box", dict(x0=-5.5, x1=5.5, y0=285, y1=341, z0=194, z1=242), 1.0,
         "an 11 mm slab of the half ring at 90 degrees: the end lip and the top of the 7.5 mm diagonal arm, full size; "
         "print it lying on the cut face"),
    ],
    "demo-divertor-wishbone-slm-ti6al4v-mockup": [
        ("head-slice-11mm", "box", dict(x0=-54, x1=54, y0=-23.5, y1=23.5, z0=109, z1=120.5), 1.0,
         "the head with both 30 mm pin bores, full size, trimmed to the middle 47 mm of its depth"),
    ],
    "epos-alsi10mg-nonplanar-coil-winding-frame": [
        ("twisting-arc-11mm", "box", dict(x0=-50, x1=-8, y0=22, y1=62, z0=3.0, z1=14.0), 1.0,
         "the upper flank's arc where the band twists and lifts, with its 3.2 x 5 mm trench, full size, in AlSi10Mg like "
         "the original"),
    ],
    "diii-d-am-tungsten-lithium-capillary-porous-structure": [
        ("top-10mm-half-disk", "box", dict(x0=-25.5, x1=25.5, y0=0, y1=25.5, z0=15.2, z1=25.2), 1.0,
         "the top 10 mm as a half disk, full size: the 1.5 mm cover (porous in the original, solid here), the 5 mm "
         "layer of tapered channels narrowing to 0.5 mm, the 0.4 mm reservoir and the 7 mm rim; the cut face opens "
         "one row of channels and the reservoir for powder removal; a steel surrogate for tungsten"),
        ("axial-slab-10mm", "box", dict(x0=-25.5, x1=25.5, y0=-5, y1=5, z0=-0.1, z1=25.3), 1.0,
         "a 10 mm slab through the axis, laid on a cut face: the whole outline (cove groove, neck, flange), the 45 "
         "degree seat for the steel cone, the tube bore and thermocouple hole, and a row of channels"),
    ],
    "woodruff-am-plasma-diagnostic-components": [
        ("ridge-top-11mm", "box", dict(x0=-15, x1=15, y0=-11, y1=11, z0=5.0, z1=16.5), 1.0,
         "the top 11 mm of the stand-in head: ridge, both slits, the analyzer cavities and the cooling channel 0.5 mm "
         "under the ridge"),
    ],
    "freemelt-ebpbf-tungsten-components-jt60sa": [
        ("whole-part", "whole", {}, 1.0,
         "the whole stand-in tile at full size: flatness and edge quality only, since the real JT-60SA part geometry "
         "isn't published"),
    ],
    "diii-d-dimes-lpbf-tungsten-samples": [
        ("whole-part", "whole", {}, 1.0,
         "both 6 mm top-hat samples (flush and 10-degree angled) at full size: small-feature accuracy only"),
    ],
    "jt60sa-lpbf-cucrzr-flat-tile-heat-sink": [
        ("heated-wall-and-chevrons-11mm", "box", dict(x0=-50, x1=50, y0=-16.5, y1=16.5, z0=2.0, z1=13.0), 1.0,
         "the middle 100 mm of the hypervapotron's heated side, full size: 7 mm of the heated wall, the 3 mm chevron "
         "fins with round-rooted grooves and the 1.5 mm side slots, heated face down as CEA built it"),
    ],
    "aug-slm-tungsten-liquid-tin-module": [
        ("porous-top-11mm", "box", dict(x0=-20.5, x1=20.5, y0=-8.5, y1=8.5, z0=14.0, z1=25.5), 1.0,
         "the top 11 mm of the 40 x 16 mm block: the plasma face (the 1.5 mm porous layer in the real part, solid "
         "here), the bulk and the heater bore opened at the end face; print it face-up, as the module was built"),
    ],
    "diii-d-hfs-lhcd-grcop84-launcher-module": [
        ("two-rows-grill-11mm", "box", dict(x0=0.0, x1=97.5, y0=-18.5, y1=18.5, z0=39.0, z1=50.5), 1.0,
         "two of the four poloidal rows, 11 mm deep from the grill face: twelve 5 x 47.56 mm apertures with 0.5 mm "
         "walls and two-wall septa; print it grill-face down"),
    ],
    "kit-slm-eurofer-stiffening-plate-flow-distributor": [
        ("inlet-corner-11mm", "box", dict(x0=0.0, x1=62.0, y0=-25.5, y1=21.0, z0=4.5, z1=15.5), 1.0,
         "the inlet corner of the manifold band at stub height: the three 8.5 mm stubs, the manifold behind them and "
         "the start of the parallel channels, all opened at the cut faces"),
    ],
    "ornl-lpbf-316l-helium-ribbed-channel-test-sections": [
        ("ribbed-ring-14p5mm", "box", dict(x0=235.0, x1=249.5, y0=-17.0, y1=17.0, z0=-17.0, z1=17.0), 1.0,
         "a 14.5 mm ring from the middle of the rifled length: the 26.3 mm bore, the five 1.9 x 3.0 mm helical ribs "
         "and the 1.6 mm trough; print it axis-vertical on D40 so the ribs grow as overhangs, as in the real build"),
    ],
    "panta-slm-copper-helical-waveguide-antenna": [
        ("boss-cap-9p5mm", "box", dict(x0=-23.0, x1=23.0, y0=55.0, y1=64.5, z0=-18.5, z1=55.5), 1.0,
         "the outer cap of the three-turn coil with the three 18 mm aperture bosses and their radiating slots; print "
         "it cap-down"),
    ],
    "w7x-lpbf-cucrzr-target-module-heat-sink": [
        ("skin-and-channels-11mm", "box", dict(x0=-50, x1=50, y0=-23.5, y1=23.5, z0=15.5, z1=26.5), 1.0,
         "the top 11 mm of the 146 x 57 x 26 mm heat sink, full size: eleven 3 mm channels at 5 mm pitch under a 2 mm "
         "skin, opened at both cut ends so the powder can come out; print it face up, channels horizontal"),
    ],
    "dtt-ecrh-lpbf-cucrzr-spiral-cooled-mirror": [
        ("center-slab", "box", dict(x0=-50, x1=50, y0=-22.5, y1=22.5, z0=-0.5, z1=7.5), 1.0,
         "a 100 x 45 mm slab of the 7.5 mm mirror plate across the center, full size: the spiral's half-circular 7 mm "
         "channel crossings 1.5 mm under the face and the central inlet; print it face down"),
    ],
    "diii-d-grcop84-reflectometer-horn-antennas": [
        ("center-slab-11mm", "box", dict(x0=-5.5, x1=5.5, y0=-12, y1=12, z0=-0.5, z1=42), 1.0,
         "an 11 mm slab through the horn's center, laid on its cut face: both exponential ridges, the 1.74 mm slot and "
         "the flare at full size; GRCop-84 in the original"),
    ],
    "diii-d-llama-am-inconel-septum-and-shutter": [
        ("loop-slab-11mm", "box", dict(x0=20, x1=120, y0=-23, y1=23, z0=-5.5, z1=5.5), 1.0,
         "a 100 mm slab of the septum's middle, full size: both 6 mm water-loop legs and the 4 mm rod channel inside "
         "12 mm of metal, cut open at both ends so the powder can come out"),
    ],
    "kstar-pppl-am-316-steady-state-ech-fixed-mirror": [
        ("face-and-channels-11mm", "box", dict(x0=-50, x1=50, y0=-23.5, y1=23.5, z0=8.0, z1=19.5), 1.0,
         "the face side of the printed block, full size: six 8 mm channels under a 2.4 mm web, opened at both cut "
         "ends; print it face down, in 316L like the original"),
    ],
    "kaeri-ded-al-bronze-divertor-cooling-mockups": [
        ("heated-side-11mm", "box", dict(x0=-50, x1=50, y0=-18.5, y1=18.5, z0=7.0, z1=18.5), 1.0,
         "the top 11 mm of the 100 x 36 mm block at full size, face up: the heated face over both 6 mm bores, which the "
         "cut opens along their lower edge and at both ends"),
    ],
    "eu-demo-lpbf-tungsten-lattice-limiter-targets": [
        ("whole-part", "whole", {}, 1.0,
         "the whole 11 mm lattice target at full size: 0.5 mm struts and 0.4 mm pores at FT-1's resolution limit"),
    ],
    "diii-d-helicon-am-inconel-stripline-inner-conductor": [
        ("split-11mm", "box", dict(x0=-55, x1=50, y0=-23.5, y1=23.5, z0=-7.0, z1=4.5), 1.0,
         "the split of the stand-in conductor with the top of the quarter-wave stub, flat; thin flat conductors only"),
    ],
    "diii-d-ebpbf-tungsten-divertor-tiles": [
        ("profile-slice-11mm", "box", dict(x0=0.2, x1=68.5, y0=-5.5, y1=5.5, z0=-0.1, z1=20.1), 1.0,
         "an 11 mm slice across one half, full size, laid on its cut face: the 11 mm plate, the 34 mm rail and the "
         "tunnel through it, which prints as a vertical through-hole (tungsten itself needs a heated EB-PBF bed; FT-1 "
         "prints a steel or aluminum surrogate)"),
        ("corner-coupon-11mm", "box", dict(x0=28.5, x1=68.5, y0=32.0, y1=72.0, z0=9.0, z1=20.1), 1.0,
         "a 40 x 40 x 11 mm corner of the plate, plasma face up, with its chamfered edges, full size: edge quality on a "
         "dense block"),
    ],
    "diii-d-dimes-ebpbf-tungsten-samples": [
        ("whole-part", "whole", {}, 1.0,
         "both 6 mm sample buttons (flush and 10-degree angled) at full size: small-feature accuracy only"),
    ],
    "diii-d-dimes-lpbf-w10ta-samples": [
        ("whole-part", "whole", {}, 1.0,
         "both 6 mm W-10Ta sample buttons (flush and 10-degree angled) at full size: small-feature accuracy only"),
    ],
    "dtt-nbi-am-acceleration-grid": [
        ("wet-column-24x90-front-11mm", "box", dict(x0=7, x1=31, y0=-45, y1=45, z0=0, z1=11), 1.0,
         "one cooled column, full size: five 13 mm apertures with the wavy 2 x 3 mm channel wrapped round them behind "
         "1 mm walls, the cell grooves on the front face, the front 11 mm of the 15 mm grid; the channel is open at "
         "both ends for flushing"),
        ("aperture-cell-24x21-full", "box", dict(x0=7, x1=31, y0=-10.5, y1=10.5, z0=0, z1=15), 1.0,
         "one aperture cell at the full 15 mm thickness on the 40 mm plate: the 13 mm bore, its flared back half and "
         "the ring channel round it, open at both cut faces"),
    ],
    "iter-first-wall-beam-slm-ebm-316ln-mockups": [
        ("nozzle-slice-32x73-11mm", "box", dict(x0=103, x1=135, y0=12, y1=85, z0=38, z1=49), 1.0,
         "the bottom 11 mm of the rectangular nozzle in the bottom pocket, full size: a 3 mm floor and two 3 mm walls "
         "60 mm long standing free in the pocket, joined to the block behind it, the bore open at both ends; built "
         "floor-down in 316L, FT-1's second powder, like the original"),
    ],
    "kit-hcpb-first-wall-cold-spray-slm-ribs": [
        ("rib-and-pin-cell", "box", dict(x0=-25, x1=0, y0=-10, y1=10, z0=-0.5, z1=8.0), 1.0,
         "one channel's rib-and-pin cell at full size: the V rib on its 2 mm pin with a 0.1 mm clearance to the heated "
         "wall, far below FT-1's resolution, so it shows where the gap fuses"),
    ],
    "epos-lpbf-steel-titanium-coil-frames": [
        ("twisting-arc-11mm", "box", dict(x0=-50, x1=-8, y0=22, y1=62, z0=3.0, z1=14.0), 1.0,
         "the upper flank's arc where the band twists and lifts, with its trench, full size, in 316L (one of the "
         "original alloys)"),
    ],
    "west-ornl-am-grcop42-actively-cooled-probe-head": [
        ("axial-slab-11mm", "box", dict(x0=-5.5, x1=5.5, y0=-21, y1=21, z0=-1, z1=101), 1.0,
         "an 11 mm slab through the axis, laid on its cut face: both 1.5 mm walls, the 11.5 mm edge radius and end "
         "face, and the central tube with its 4 mm impingement gap and two webs, full size; GRCop-42 in the original"),
    ],
    "dtt-ppr-dmls-maraging-steel-bistatic-hog-horn-antenna": [
        ("front-slab-11mm", "box", dict(x0=-0.6, x1=10.5, y0=-21, y1=21, z0=-77, z1=23.5), 1.0,
         "the front 11 mm of the block, laid face-down: both mouths, the 0.5 mm septum between them (near FT-1's "
         "limit) and the lower part of both 45-degree mirrors, with the flares opened as channels on the cut face; "
         "maraging steel in the original"),
    ],
    "jet-slm-inconel718-iter-like-first-mirror-aperture-cones": [
        ("funnel-a-slab-11mm", "box", dict(x0=-6, x1=100, y0=-5.5, y1=5.5, z0=36, z1=81), 1.0,
         "an 11 mm slab through funnel A's axis, laid flat: the 6 mm plate, the throat and the first 100 mm of the "
         "funnel's two 3 mm walls as they diverge; Inconel 718 in the original"),
    ],
    "scu-psi-3d-printed-tungsten-liquid-lithium-divertor-target": [
        ("whole-part", "whole", {}, 1.0,
         "the whole 25 mm stand-in at full size: where the 0.3 mm capillaries (below FT-1's resolution) stop "
         "clearing; tungsten in the original"),
    ],
    "type-one-hts-stellarator-coil-printed-radial-plates": [
        ("ring-slab-11mm", "box", dict(x0=-41, x1=41, y0=-5.5, y1=5.5, z0=13, z1=40.25), 1.0,
         "an 11 mm slab across the lower plate's ring at the middle of the straight side: both cable grooves, the "
         "3.5 mm land between them and one of the twelve M6 holes (drawn as the 5 mm tap drill), full size (the plate is wire DED 316L; FT-1 would print it by LPBF)"),
    ],
}


def cut_piece(slug, name, kind, p, scale):
    if kind == "hook":  # fusion change: the part folder's pieces.py builds the piece itself (layered TPMS parts, whose
        import importlib.util  # full-model booleans exceed the 3 GB cap)
        spec = importlib.util.spec_from_file_location(f"pieces_{slug.replace('-', '_')}", HERE / slug / "pieces.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        solid = mod.piece(name, p).val()
        return cq.Workplane("XY").add(solid.scale(scale) if abs(scale - 1.0) > 1e-9 else solid)
    shape = cq.importers.importStep(str(HERE / slug / f"{slug}.step"))
    if kind == "box":
        tool = cq.Workplane("XY").box(p["x1"] - p["x0"], p["y1"] - p["y0"], p["z1"] - p["z0"], centered=False) \
            .translate((p["x0"], p["y0"], p["z0"]))
        shape = shape.intersect(tool)
    elif kind == "cyl":
        tool = cq.Workplane("XY").workplane(offset=p["z0"]).circle(p["r"]).extrude(p["z1"] - p["z0"])
        shape = shape.intersect(tool)
    solid = shape.val()
    sols = solid.Solids()
    if len(sols) > 1:  # fusion change: glue touching solids (layered TPMS models) into one, so the mesh is watertight
        try:
            solid = sols[0].fuse(*sols[1:], glue=True)
        except Exception:
            pass
    if abs(scale - 1.0) > 1e-9:
        solid = solid.scale(scale)
    return cq.Workplane("XY").add(solid)


def main(slugs):
    import trimesh
    import yaml
    for slug in slugs:
        meta = yaml.safe_load((HERE / slug / "part.yaml").read_text())
        import re
        ff = " ".join(meta.get("ft1", {}).get("fine_features", []))
        mw = re.search(r"smallest wall ([0-9.]+) mm full size", ff)
        mh = re.search(r"smallest channel/hole ([0-9.]+) mm full size", ff)
        mw, mh = (float(mw.group(1)) if mw else None), (float(mh.group(1)) if mh else None)
        out = HERE / slug / "print"
        out.mkdir(exist_ok=True)
        for name, kind, p, scale, what in SECTIONS[slug]:
            piece = cut_piece(slug, name, kind, p, scale)
            step, stl, png = out / f"{name}.step", out / f"{name}.stl", out / f"{name}.png"
            cq.exporters.export(piece, str(step))
            bb = piece.val().BoundingBox()
            tol = max(0.01, max(bb.xlen, bb.ylen, bb.zlen) / 4000)
            cq.exporters.export(piece, str(stl), tolerance=tol, angularTolerance=p.get("angtol", 0.15))
            m = trimesh.load(stl, force="mesh")
            if not m.is_watertight:  # fillets meeting at a point can leave zero-area triangles; drop them
                m.merge_vertices()
                m.update_faces(m.nondegenerate_faces(height=1e-9))
                m.remove_unreferenced_vertices()
                m.merge_vertices()
                if m.is_watertight:
                    m.export(stl)
            fit = ft1_fit(m.vertices, mw * scale if mw else None, mh * scale if mh else None)
            img, _ = _vtk_render(stl, (1.0, -1.2, 0.9), size=(520, 420))
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
            fig, ax = plt.subplots(figsize=(5.2, 4.4), dpi=100)
            ax.imshow(img)
            ax.set_axis_off()
            ext = (m.bounds[1] - m.bounds[0]).round(1).tolist()
            ax.set_title(f"{slug}\n{name}: {ext[0]} x {ext[1]} x {ext[2]} mm; {fit['verdict'][:60]}", fontsize=7)
            fig.tight_layout()
            fig.savefig(png, facecolor="white")
            plt.close(fig)
            rec = {"slug": slug, "piece": name, "scale": scale, "tests": what, "extent_mm": ext,
                   "volume_mm3": round(float(piece.val().Volume()), 1), "watertight": bool(m.is_watertight),
                   "ft1_verdict": fit["verdict"], "ft1_best_bed": fit["best_bed"],
                   "fits_full_size_on": fit["fits_full_size_on"], "fine_features": fit["fine_features"],
                   "cut": {"kind": kind, **p}}
            (out / f"{name}.json").write_text(json.dumps(rec, indent=1))
            print(slug, name, ext, "watertight" if m.is_watertight else "NOT watertight", "|", fit["verdict"])


if __name__ == "__main__":
    main(sys.argv[1:] or list(SECTIONS))
