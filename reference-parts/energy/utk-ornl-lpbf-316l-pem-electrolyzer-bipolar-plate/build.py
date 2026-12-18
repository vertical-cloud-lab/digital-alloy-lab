"""UTK/ORNL LPBF 316L PEM-electrolyzer cathode bipolar plate with a parallel flow field over a 5 cm2 active area.
Reconstruction for issue 578 (grade B): the 2017 paper (S1) states the plate's 60.7 x 60.7 x 5.4 mm size and 147.5 g
mass and the 5 cm2 active area, and the 2018 papers (S2, S3) state 1 mm wide, 1 mm deep channels. The flow-field layout
(14 channels at about 1.57 mm pitch, Z-type edge slots) and the four edge holes are measured from photos of the plates
in S2 and S3, scaled to the stated plate width; the photographed pitch is finer than the stated land widths allow.
Run through the build wrapper only.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Additive manufactured bipolar plate for high-efficiency hydrogen production in proton exchange membrane "
           "electrolyzer cells (Yang et al.)", "Int. J. Hydrogen Energy 42:14734-14740 (accepted manuscript OSTI 1361233)",
           "2017", "https://doi.org/10.1016/j.ijhydene.2017.04.100", "copyrighted, cited only",
           "polished AM plate 147.5 g and 5.4 x 60.7 x 60.7 mm, against 21.0 x 76.2 x 76.2 mm for the graphite plate and "
           "copper distributor it replaces; 5 cm2 active area; cell clamped by eight 1/4-20 bolts through the end plates, "
           "not the AM plate; 316L on a Renishaw AM250 (200 W, 50 um layers); 2.0 A/cm2 at 1.779 V, 83.4 % at 80 C"),
    Source("S2", "Fully printed and integrated electrolyzer cells with additive manufacturing for high-efficiency water "
           "splitting (Yang et al.)", "Applied Energy 215 (accepted manuscript OSTI 1424892)", "2018",
           "https://doi.org/10.1016/j.apenergy.2018.02.001", "copyrighted, cited only",
           "plates 0.5 x 6.0 x 6.0 cm with a 5 cm2 active area; parallel channels 1 mm wide, lands 1.5 mm wide and 1 mm "
           "high; pin and integrated pin + LGDL variants, about 148 g each, three plates in about 1.6 h; Fig. 3 photos of "
           "the polished plates (20 mm scale bar)"),
    Source("S3", "Bipolar plate development with additive manufacturing and protective coating for durable and "
           "high-efficiency hydrogen production (Yang et al.)", "Journal of Power Sources (accepted manuscript OSTI 1458817)",
           "2018", "https://doi.org/10.1016/j.jpowsour.2018.06.078", "copyrighted, cited only",
           "the same 0.5 x 6.0 x 6.0 cm plate, 5 cm2; channels 1 mm wide, lands 1 mm wide and 1 mm high; Fig. 3 photos "
           "of the as-printed, polished and gold-coated plate (1 cm scale bars)"),
    Source("S4", "Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers",
           "this repository, edison/hydrogen-fuelcells-csp-hx/answer.md", "2026-12-17",
           "edison/hydrogen-fuelcells-csp-hx/answer.md", "search summary (ours)", "summary"),
]
d = {
    "plate_w": Dim(60.7, "S1 (stated: 5.4 x 60.7 x 60.7 mm; S2 and S3 round it to 6.0 cm)", "+-0.3"),
    "plate_t": Dim(5.4, "S1 (stated; S2 and S3 give 0.5 cm)", "+-0.2"),
    "mass": Dim(147.5, "S1 (stated, polished plate)", "+-1", unit="g"),
    "active_area": Dim(5.0, "S1, S2, S3 (stated)", "0", unit="cm2"),
    "chan_w": Dim(1.0, "S2, S3 (stated: channels 1 mm wide)", "+-0.2"),
    "chan_d": Dim(1.0, "S2, S3 (stated: lands 1 mm high)", "+-0.1"),
    "n_chan": Dim(14, "S2 Fig. 3d and S3 Fig. 3b (13-14 channels counted in photos of the parallel plate); the stated 1.5 "
                      "mm lands (S2) would allow only about 9 in the field", "+-1", unit="count"),
    "chan_pitch": Dim(1.57, "S3 Fig. 3b (14 channels and 13 lands over 161 px, scaled to the 60.7 mm plate; the 1 cm bar "
                            "gives 1.80 mm); S2 Fig. 3d gives 1.5-1.6 mm. The stated widths give 2.0-2.5 mm", "+-0.15"),
    "field": Dim(21.5, "S2 Fig. 3, S3 Fig. 3 (field about 21-22 mm square, scaled to the 60.7 mm plate; 5 cm2)", "+-1"),
    "slot_w": Dim(1.3, "S2 Fig. 3 (inlet and outlet distribution slots along two edges of the field)", "+-0.3"),
    "slot_ext": Dim(5.0, "S2 Fig. 3 (each slot runs about 5 mm past the field, one down and one up: a Z layout)", "+-1.5"),
    "hole_d": Dim(3.0, "S2 Fig. 3e (four holes at the edge midpoints, about 3.0 mm; S3 gives about 3.3 mm)", "+-0.4"),
    "hole_in": Dim(5.0, "S2 Fig. 3e (hole centers about 5 mm in from the edges, a 50 mm diamond)", "+-1"),
    "port_d": Dim(1.3, "plausible: a through-hole at the far end of each slot; the papers show no port", "unknown"),
}
W, T = d["plate_w"].value, d["plate_t"].value
cw, cd, n, cp = d["chan_w"].value, d["chan_d"].value, int(d["n_chan"].value), d["chan_pitch"].value
F, sw, se = d["field"].value, d["slot_w"].value, d["slot_ext"].value
plate = cq.Workplane("XY").box(W, W, T, centered=(True, True, False))
z0 = T - cd  # groove floor; grooves open on the +z face
# channels run along x between the two slots, arrayed along y
xl, xr = -F / 2, F / 2  # inner edges of the slots
cut = [cq.Solid.makeBox(xr - xl, cw, cd + 0.5, cq.Vector(xl, (i - (n - 1) / 2) * cp - cw / 2, z0)) for i in range(n)]
yb, yt = -((n - 1) / 2) * cp - cw / 2, ((n - 1) / 2) * cp + cw / 2  # field extent in y
cut.append(cq.Solid.makeBox(sw, (yt - yb) + se, cd + 0.5, cq.Vector(xl - sw, yb - se, z0)))  # inlet slot, runs down
cut.append(cq.Solid.makeBox(sw, (yt - yb) + se, cd + 0.5, cq.Vector(xr, yb, z0)))  # outlet slot, runs up
plate = plate.cut(cq.Workplane().add(cq.Compound.makeCompound(cut[:n])))
for s in cut[n:]:
    plate = plate.cut(cq.Workplane().add(s))
# ports at the far ends of the slots (plausible) and the four edge-midpoint holes
pts = [(xl - sw / 2, yb - se + d["port_d"].value / 2 + 0.2), (xr + sw / 2, yt + se - d["port_d"].value / 2 - 0.2)]
for p in pts:
    plate = plate.cut(cq.Workplane("XY").center(*p).circle(d["port_d"].value / 2).extrude(T + 1).translate((0, 0, -0.5)))
r = W / 2 - d["hole_in"].value
for p in ((r, 0), (-r, 0), (0, r), (0, -r)):
    plate = plate.cut(cq.Workplane("XY").center(*p).circle(d["hole_d"].value / 2).extrude(T + 1).translate((0, 0, -0.5)))
d["model_mass"] = Dim(round(plate.val().Volume() * 7.99e-3, 1), "computed: the model in 316L at 7.99 g/cm3 (S1 states "
                      "147.5 g for the polished plate)", "-", unit="g")

part = Part(
    slug="utk-ornl-lpbf-316l-pem-electrolyzer-bipolar-plate",
    name="UTK/ORNL LPBF 316L PEM-electrolyzer cathode bipolar plate, parallel flow field, 5 cm2 active area",
    catalog_id="utk-ornl-lpbf-316l-pem-electrolyzer-bipolar-plate",
    material="316L",
    process="LPBF (Renishaw AM250)",
    grade="B",
    grade_reason="S1 states the plate's size (60.7 x 60.7 x 5.4 mm), its 147.5 g and the 5 cm2 active area; S2 and S3 "
                 "state 1 mm wide, 1 mm deep channels. The flow-field layout and the four holes are measured from the "
                 "plate photos in S2 and S3, scaled to the stated plate width. The photos show 13-14 channels at about "
                 "1.57 mm pitch, finer than the stated land widths (1.5 mm in S2, 1 mm in S3) allow; the model follows "
                 "the photos for the count and pitch and the text for the channel width, so its lands are 0.57 mm.",
    sources=S,
    dims=d,
    plausible=["a 1.3 mm through-port at the far end of each slot (the papers show none)",
               "square field and slots with sharp corners"],
    pins_down=["60.7 x 60.7 x 5.4 mm and 147.5 g polished, replacing a 21.0 x 76.2 x 76.2 mm graphite plate and copper "
               "distributor (S1)", "5 cm2 active area; channels 1 mm wide and 1 mm deep (S1, S2, S3)",
               "about 14 parallel channels at about 1.57 mm pitch in a field about 21.5 mm square, fed by Z-type edge "
               "slots; four holes of about 3 mm at the edge midpoints, 5 mm in (S2, S3 photos)",
               "316L on a Renishaw AM250, 200 W, 50 um layers; 2.0 A/cm2 at 1.779 V, 83.4 % at 80 C (S1)"],
    still_guessed=["the split between channel and land at the photographed pitch", "the ports", "the back face"],
    min_wall=round(cp - cw, 2),
    min_hole=d["port_d"].value,
    section_axis="x",
    section_at=0.0,
    view=(0.6, -1.2, 1.1),
    role="Cathode bipolar plate of a 5 cm2 PEM water-electrolyzer test cell: it feeds water and carries away hydrogen and "
         "current. The LPBF plate replaced a graphite plate and copper distributor nearly four times as thick and "
         "reached 83.4 % efficiency at 2 A/cm2 (S1).",
    method="""
1. S1 states the polished plate's size (60.7 x 60.7 x 5.4 mm) and mass (147.5 g) and the 5 cm2 active area; S2 and S3
   state channels 1 mm wide and lands 1 mm high (1.5 mm wide in S2, 1 mm in S3).
2. Photos of the parallel plate in S2 (Fig. 3) and S3 (Fig. 3) show a field about 21.5 mm square with 13-14
   channels at about 1.57 mm pitch (scaled to the 60.7 mm plate; the papers' scale bars read 7-14 % larger), two
   1.3 mm distribution slots along opposite edges that run 5 mm past the field in opposite directions, and four
   holes of about 3 mm at the edge midpoints.
3. The model takes 14 channels of the stated 1 mm width at the photographed pitch, 1 mm deep, between the slots; a
   1.3 mm through-port at each slot's far end is a guess. Its mass is in the dimension table.
""",
    section_suggestion="a 46 mm square of the plate through the flow field and slots, full size on T3 (5.4 mm tall)",
    print_note="""
The plate is 60.7 x 60.7 x 5.4 mm, wider than T3's usable 47 mm, so print a 46 mm square through the flow field (the
four edge holes fall outside it) or the whole plate at about 0.77x. 1 mm channels with 0.57 mm lands, 1 mm deep, are
within FT-1's resolution; print flat with the grooves up. 316L is the original's alloy and an FT-1 powder.
""",
)
if __name__ == "__main__":
    print(f"model mass {d['model_mass'].value} g (S1: 147.5 g)", file=sys.stderr)
    finish(part, cq.Workplane("XY").add(plate.val()), HERE, tol=0.03, angtol=0.2)
