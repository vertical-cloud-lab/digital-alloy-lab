"""Forschungszentrum Juelich + Fraunhofer IPT: tungsten plasma-facing mock-ups whose armor was rebuilt by wire-based
laser metal deposition (LMD-w, a DED process) and then tested in the JUDITH 2 electron-beam facility (S1, S2).
Six W "double tiles" (two monoblock faces of 28 x 12 mm2 each, split by a slot) sit in pockets of a copper cooling bar
that fits the JUDITH 2 clamp; one or two LMD-w W layers of about 0.65 mm each were deposited on the tiles' top faces,
some smoothed by laser remelting, and tested with 200 and 1000 steady-state cycles at surface temperatures equal to
10 and 15 MW/m2 on monoblocks, and with ELM-like transients (S1).
Grade C: tile faces, tile thickness and layer height are stated (S1 abstract, S2 slides 10-11); the copper bar, pockets,
bores and slot are scaled from S2's photos with the 28 mm tile width as the scale.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "High heat flux testing of wire-based laser metal deposition coated plasma-facing components (Nucl. "
           "Mater. Energy, 101983)", "Forschungszentrum Juelich, Fraunhofer IPT and RWTH Aachen", "2025-09",
           "https://doi.org/10.1016/j.nme.2025.101983", "CC BY 4.0",
           "abstract: one or two stacked LMD-w layers, each about 0.65 mm high, on the top faces of W double tiles of "
           "28 x 12 mm2 each (the plasma-facing face of a monoblock); some smoothed by laser remelting; JUDITH 2 tests "
           "with 200 and 1000 steady-state cycles at surface temperatures equal to 10 MW/m2 (about 1000 C) and 15 MW/m2 "
           "(about 1500 C) on monoblocks, and combined steady-state and transient loads (0.13-0.55 GW/m2, 1e3 to 1e5 "
           "pulses of 0.48 ms, 200-700 C base temperature); profiles and cross-sections before and after"),
    Source("S2", "ENR-MAT.01.FZJ progress report 2023 (slides), EUROfusion Enabling Research", "Forschungszentrum Juelich",
           "2023", "https://indico.euro-fusion.org/event/3001/contributions/11603/attachments/5374/9422/"
           "ENR%202021%20-%20FZJ-Report-2023-upload.pdf", "EUROfusion meeting slides, cited only",
           "slide 6: LMD-w at Fraunhofer IPT Aachen with a 4 kW IR laser in argon, W on steel, W and W-wire composite; "
           "slide 10: photos of the W 'monoblock pair' tiles (8 mm reference, 7 mm for deposition), the copper cooling "
           "structure fitting the JUDITH 2 clamp, and the assembled PFC; slide 11: aims for the same surface "
           "temperatures as a monoblock with elevated cooling-water temperature, two components planned (one layer with "
           "and without remelting; two layers at 0 and 90 degrees), 10, 15 and 20 MW/m2, at least 200 cycles each"),
    Source("S3", "Repair of heat load damaged plasma-facing material using the wire-based laser metal deposition process "
           "(Nucl. Mater. Energy, 101787)", "Forschungszentrum Juelich, Fraunhofer IPT and RWTH Aachen", "2024-10",
           "https://doi.org/10.1016/j.nme.2024.101787", "CC BY 4.0",
           "abstract: earlier step on 12 x 12 x 5 mm3 W samples brazed to a copper cooling structure, pre-damaged in "
           "JUDITH 2 by 1e5 thermal shocks of 0.5 ms at 0.55 GW/m2 and 700 C, then healed by LMD-w and laser remelting"),
    Source("S4", "Initial experiments to regenerate the surface of plasma-facing components by wire-based laser metal "
           "deposition (Nucl. Mater. Energy, 101577)", "Forschungszentrum Juelich, Fraunhofer IPT and RWTH Aachen",
           "2023-12", "https://doi.org/10.1016/j.nme.2023.101577", "CC BY 4.0",
           "abstract: LMD-w chosen as the most suitable AM process for in-situ regeneration; single beads, then layers "
           "of side-by-side beads, stacking and remelting; laser power, speed, wire feed, gas flow and wire position "
           "optimized against oxidation, balling, porosity, cracking and waviness"),
]
d = {
    "face_w": Dim(28.0, "S1 abstract: monoblock face 28 x 12 mm2", "+-0"),
    "face_l": Dim(12.0, "S1 abstract: monoblock face 28 x 12 mm2 (two per double tile)", "+-0"),
    "tile_t": Dim(7.0, "S2 slide 10: 7 mm thick for deposition (8 mm reference)", "+-0"),
    "layer_h": Dim(0.65, "S1 abstract: each layer about 0.65 mm high", "+-0.1"),
    "n_tiles": Dim(6.0, "S2 slide 10 photos: six double tiles in six pockets", "+-0", unit="count"),
    "slot_w": Dim(0.5, "est.: slot between the two monoblock faces, from the photos", "+-0.3"),
    "slot_d": Dim(5.0, "est.: slot depth, leaving 2 mm of tile joined at the bottom", "+-2"),
    "bar_w": Dim(32.0, "est.: copper bar width, a 2 mm rim each side of the 28 mm tiles (S2 photos)", "+-3"),
    "bar_h": Dim(22.0, "est.: copper bar height from the end-face photo (S2)", "+-4"),
    "rib": Dim(2.0, "est.: copper rib between pockets (S2 photos)", "+-1"),
    "end": Dim(3.0, "est.: end wall of the bar", "+-2"),
    "pocket_d": Dim(2.0, "est.: pocket depth", "+-1"),
    "bore": Dim(10.0, "est.: two coolant bores side by side in the end face (S2 photos)", "+-2"),
    "bead_w": Dim(2.8, "est.: LMD-w bead width (S2 slide 6: width set by power and speed)", "+-1"),
}
v = {k: x.value for k, x in d.items()}
tl = 2 * v["face_l"] + v["slot_w"]                      # tile length along the bar
n = int(v["n_tiles"])
Lb = 2 * v["end"] + n * tl + (n - 1) * v["rib"]
Wb, Hb = v["bar_w"], v["bar_h"]
z_tile0 = Hb - v["pocket_d"]
z_top = z_tile0 + v["tile_t"]

bar = cq.Workplane("XY").box(Lb, Wb, Hb, centered=(False, True, False))
xs = [v["end"] + i * (tl + v["rib"]) for i in range(n)]  # tile start positions
for x in xs:
    bar = bar.cut(cq.Workplane("XY").box(tl, v["face_w"], v["pocket_d"] + 1, centered=(False, True, False))
                  .translate((x, 0, z_tile0)))
# two coolant bores from the near end, joined by a cross bore near the far end (the U-turn is an estimate)
zb, yb, xe = 9.0, 7.5, Lb - v["end"] - 6.0
for y in (-yb, yb):
    bar = bar.cut(cq.Workplane("YZ").center(y, zb).circle(v["bore"] / 2).extrude(xe))
bar = bar.cut(cq.Workplane("XZ", origin=(0, yb, 0)).center(xe - v["bore"] / 2, zb).circle(v["bore"] / 2)
              .extrude(2 * yb))

# circular-segment bead: chord bead_w, height layer_h
import math  # noqa: E402
c, h = v["bead_w"], v["layer_h"]
r = (c * c / 4 + h * h) / (2 * h)


def beads_layer(x0, x1, y0, y1, z0, along_y, pitch):
    """Side-by-side beads on the rectangle [x0,x1] x [y0,y1] at height z0, clipped to the rectangle."""
    span = (x1 - x0) if along_y else (y1 - y0)
    k = max(1, int(round((span - c) / pitch)) + 1)
    p = (span - c) / (k - 1) if k > 1 else 0
    sols = None
    for i in range(k):
        if along_y:
            xc = x0 + c / 2 + i * p
            cyl = cq.Workplane("XZ", origin=(0, y1 + 1, 0)).center(xc, z0 - (r - h)).circle(r).extrude(y1 - y0 + 2)
        else:
            yc = y0 + c / 2 + i * p
            cyl = cq.Workplane("YZ", origin=(x0 - 1, 0, 0)).center(yc, z0 - (r - h)).circle(r).extrude(x1 - x0 + 2)
        sols = cyl if sols is None else sols.union(cyl)
    clip = cq.Workplane("XY").box(x1 - x0, y1 - y0, h * 1.01, centered=False).translate((x0, y0, z0))
    return sols.intersect(clip)


body = bar
for i, x in enumerate(xs):
    tile = cq.Workplane("XY").box(tl, v["face_w"], v["tile_t"], centered=(False, True, False)).translate((x, 0, z_tile0))
    tile = tile.cut(cq.Workplane("XY").box(v["slot_w"], v["face_w"] + 2, v["slot_d"] + 1, centered=(False, True, False))
                    .translate((x + v["face_l"], 0, z_top - v["slot_d"])))
    two = i >= n // 2  # est. layout: three tiles with one layer, three with two layers at 0 and 90 degrees (S2 slide 11)
    for hx in (x, x + v["face_l"] + v["slot_w"]):
        y0, y1 = -v["face_w"] / 2, v["face_w"] / 2
        tile = tile.union(beads_layer(hx, hx + v["face_l"], y0, y1, z_top, True, 2.3))
        if two:
            tile = tile.union(beads_layer(hx, hx + v["face_l"], y0, y1, z_top + h * 0.85, False, 2.3))
    body = body.union(tile)

part = Part(
    slug="fzj-ipt-lmdw-tungsten-deposit-pfc-mockups",
    name="FZJ / Fraunhofer IPT W plasma-facing mock-up with LMD-w (wire laser DED) tungsten armor layers, JUDITH 2 tested",
    catalog_id="fzj-ipt-lmdw-tungsten-deposit-pfc-mockups", material="W (LMD-w deposit) on W tiles, Cu cooling bar",
    process="DED (wire-based laser metal deposition, LMD-w)", grade="C",
    grade_reason="tile faces (28 x 12 mm2 per monoblock), tile thickness (7 mm) and layer height (0.65 mm) are stated "
                 "(S1, S2); the copper bar, pockets, bores, slot and bead pitch are scaled from S2's photos.",
    sources=S, dims=d,
    plausible=["a 163 x 32 x 22 mm copper bar with six pockets and two 10 mm bores joined at the far end",
               "beads 2.8 mm wide at 2.3 mm pitch", "three tiles with one layer and three with two crossed layers"],
    pins_down=["W double tiles, two 28 x 12 mm2 monoblock faces each (S1)", "7 mm tiles for deposition (S2)",
               "one or two LMD-w layers of about 0.65 mm (S1)", "six tiles on a copper bar for the JUDITH 2 clamp (S2)"],
    still_guessed=["bar size, bores and pockets", "slot depth", "which tiles carry one or two layers",
                   "bead width and pitch; remelted layers are smooth, not beaded"],
    min_wall=0.5, min_hole=v["slot_w"], section_axis="x", section_at=xs[n - 1] + v["face_l"] / 2,
    method="A copper bar 163 x 32 x 22 mm (est.) with six pockets 2 mm deep holds six 7 mm W double tiles (two 28 x 12 "
           "mm faces split by a 0.5 mm slot). Two 10 mm bores run from the near end and join near the far end. Each "
           "monoblock face carries LMD-w beads 0.65 mm high: one layer along the 28 mm direction on three tiles, and "
           "a second layer at 90 degrees on the other three.",
    print_note="Does not fit FT-1 whole (163 mm). A full-size piece of one double tile with its crossed bead layers "
               "and 4 mm of the copper bar below is cut (print/), 26.5 x 32 mm and about 10 mm tall: it shows the bead "
               "texture of a DED repair layer and the monoblock slot, printed in 316L as a fit and look model.",
    section_suggestion="one double tile with its two crossed bead layers on a slice of the bar",
    role="Electron-beam test mock-up of a W divertor armor rebuilt in place by wire-fed laser deposition.",
    view=(1, -1.4, 0.9),
)
finish(part, body, HERE)
