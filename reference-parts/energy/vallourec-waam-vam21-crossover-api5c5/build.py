"""Vallourec WAAM cross-over, 9 5/8 in 53.5 ppf VAM 21 x 7 in 32 ppf 125 ksi VAM 21, tested to API 5C5:2017 CAL-IV (about
1,000 bar internal, 600 bar external, about 500 t tension and compression), September 2024. Reconstruction for issue 578
(grade C): the two pipe sizes and weights come from the part name and API 5CT; the box OD and the box and pin lengths
from the VAM 21 data sheet (S4); the big section and cone from S1's photos, scaled from the box OD. Threads are drawn as annular saw-teeth (not helical). Run through the build wrapper only.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Vallourec 3D Prints WAAM Downhole Part to American Petroleum Institute Standards", "3DPrint.com",
           "2024-09-23", "https://3dprint.com/313061/vallourec-3d-prints-waam-downhole-part-to-american-petroleum-institute-standards/",
           "copyrighted, cited only",
           "9 5/8 in 53.5 ppf VAM 21 x 7 in 32 ppf 125 ksi VAM 21 cross-over by WAAM, mostly carbon steel, ultrasonic inspection, API 5C5:2017 CAL-IV tests: about 1,000 bar internal, 600 bar external, about 500 t combined tension and compression at 95% of actual yield; passed per Vallourec; photos of the as-deposited blank on a welding table and of the machined part in a lathe (read for proportions only, no scale in either)"),
    Source("S2", "API Specification 5CT, Casing and Tubing (pipe sizes: 9 5/8 in 53.5 ppf wall 13.84 mm; 7 in 32 ppf wall 11.51 mm)",
           "American Petroleum Institute", "2018", "https://www.api.org/products-and-services/standards/important-standards-announcements/api-5ct",
           "copyrighted, cited only", "OD, wall and drift of the two pipe sizes"),
    Source("S3", "VAM 21 premium connection (Vallourec)", "Vallourec", "n.d.", "https://www.vallourec.com/en/products-and-solutions/oil-and-gas/vam-premium-connections",
           "copyrighted, cited only", "VAM 21 is a premium threaded and coupled/integral connection with a metal-to-metal seal and torque shoulder"),
    Source("S4", "VAM 21 connection data sheet", "Nippon Steel (VAM licensee), data sheet", "n.d.",
           "https://bo.tubular.nipponsteel.com/sites/default/files/media/document/2023-04/VAM21_sumitomo_0612_0.pdf", "data sheet, cited only",
           "9 5/8 in 53.5 ppf: wall 0.545 in, special drift 8.525 in, make-up loss 5.378 in, coupling OD 10.541 in, coupling length "
           "11.772 in, make-up torque 38,300-42,550 ft-lb; 7 in 32 ppf: wall 0.453 in, API drift 6.000 in, make-up loss 4.866 in, "
           "coupling OD 7.742 in, coupling length 10.709 in, make-up torque 16,600-17,950 ft-lb"),
]
d = {
    "big_od": Dim(244.5, "S2 (9 5/8 in = 244.48 mm)", "+-0.5"),
    "big_wall": Dim(13.84, "S2 (53.5 ppf: 0.545 in)", "+-0.3"),
    "small_od": Dim(177.8, "S2 (7 in)", "+-0.5"),
    "small_wall": Dim(11.51, "S2 (32 ppf: 0.453 in)", "+-0.3"),
    "length": Dim(1300.0, "est.: S1's photo of the as-deposited blank shows at least about 1.3 m (its top is out of frame, scaled from its big section); the machined length is not stated", "+-200"),
    "box_od": Dim(267.7, "S4: VAM 21 coupling OD for 9 5/8 in 53.5 ppf, 10.541 in; the integral box is taken at the coupling OD", "+-3"),
    "big_len": Dim(562.0, "S1 photos: the big section is about 2.1 of its diameters long on both the as-deposited blank (305 of 148 px) and the machined part in the lathe, scaled from the 267.7 mm box OD (S4)", "+-60"),
    "box_thread_len": Dim(149.5, "S4: half the 11.772 in VAM 21 coupling length for 9 5/8 in, the depth of one box", "+-10"),
    "pin_thread_len": Dim(123.6, "S4: the 7 in 32 ppf make-up loss, 4.866 in, the length of pin made up into a box", "+-10"),
    "thread_pitch": Dim(5.08, "est.: 5 TPI, a typical premium casing thread", "+-1"),
    "thread_depth": Dim(1.7, "est.", "+-0.5"),
    "pin_nose_wall": Dim(6.5, "est.: pin nose (lip) wall", "+-2"),
    "cone_len": Dim(120.0, "S1 photos: a short cone, about 18 deg half angle on the blank (23 px over 70 px) and about 22 deg on the machined part, from the 7 in body to the big section", "+-30"),
}
RB, TB = d["big_od"].value / 2, d["big_wall"].value
RS, TS = d["small_od"].value / 2, d["small_wall"].value
L, RBX, LBIG = d["length"].value, d["box_od"].value / 2, d["big_len"].value
LBT, LPT, P, TD = d["box_thread_len"].value, d["pin_thread_len"].value, d["thread_pitch"].value, d["thread_depth"].value
NW, CL = d["pin_nose_wall"].value, d["cone_len"].value
IDS, IDB = RS - TS, RB - TB  # inner radii of the small and large pipe
z_cone1 = L - LBIG
z_cone0 = z_cone1 - CL
# outer profile (r, z), pin end at z=0, box end at z=L
r_nose = IDS + NW
outer = [(r_nose, 0.0)]
# pin thread: saw teeth on a taper from r_nose+1 to RS (1:16 would be too gentle for the tooth to read; use r_nose..RS)
n = int(LPT / P)
for i in range(n):
    z = i * P
    r = r_nose + 1.0 + (RS - r_nose - 1.0) * (i + 0.5) / n
    outer += [(r - TD, z + 0.15 * P), (r, z + 0.5 * P), (r, z + 0.65 * P), (r - TD, z + P)] if False else [(r - TD, z + 0.1 * P), (r, z + 0.4 * P), (r, z + 0.6 * P), (r - TD, z + 0.9 * P)]
outer += [(RS, LPT + 5), (RS, z_cone0), (RBX, z_cone1), (RBX, L - 6), (RBX - 6, L)]  # the photos show one big OD from the cone to the box end
# inner profile from the box end down to the pin nose
zt = L - LBT  # start of box thread zone
inner = [(IDB + 14, L), (IDB + 14, L - 6)]
n2 = int(LBT / P)
for i in range(n2):
    z = L - 6 - i * P
    r = IDB + 14 - 4.0 * (i + 0.5) / n2
    inner += [(r, z - 0.1 * P), (r + TD, z - 0.4 * P), (r + TD, z - 0.6 * P), (r, z - 0.9 * P)]
inner += [(IDB + 2, zt - 6), (IDB, zt - 12), (IDB, z_cone1), (IDS, z_cone0), (IDS, 6), (IDS + 3, 0)]
body = cq.Workplane("XZ").polyline(outer + inner).close().revolve(360, (0, 0, 0), (0, 1, 0))
# internal seal grooves (metal-to-metal seal stand-ins) just inside the box thread zone and the pin
body = body.cut(cq.Workplane("XZ").polyline([(IDB - 0.1, zt - 40), (IDB + 2.0, zt - 40), (IDB + 2.0, zt - 32), (IDB - 0.1, zt - 32)]).close().revolve(360, (0, 0, 0), (0, 1, 0)))

part = Part(
    slug="vallourec-waam-vam21-crossover-api5c5",
    name="Vallourec WAAM cross-over, 9 5/8 in 53.5 ppf VAM 21 x 7 in 32 ppf 125 ksi VAM 21 (API 5C5 CAL-IV test)",
    catalog_id="vallourec-waam-vam21-crossover-api5c5",
    material="Steel (grade not stated)",
    process="WAAM (wire arc additive manufacturing) with ultrasonic inspection",
    grade="C",
    grade_reason="The part name fixes the two pipe sizes and weights, and API 5CT (S2) gives their OD and wall. The VAM 21 data "
                 "sheet (S4) gives the 9 5/8 in coupling OD, taken for the integral box, and the box and pin lengths. S1's two "
                 "photos give the big section (about 2.1 diameters long) and the short 20 deg cone, scaled from that box OD. The "
                 "overall length, the thread form (annular saw-teeth here), the seals and the alloy grade are not public.",
    sources=S,
    dims=d,
    plausible=["1.3 m overall length (the 7 in body's length)", "the inside bored straight down to the small-pipe ID through the cone",
               "threads as annular saw-teeth (5 TPI, 1.7 mm deep), not helical, with no torque shoulder or metal-to-metal seal geometry",
               "a seal-groove stand-in inside the box"],
    pins_down=["pipe sizes and weights: 9 5/8 in 53.5 ppf and 7 in 32 ppf 125 ksi, both VAM 21 (part name, S1)", "OD 244.5 mm and wall 13.84 mm; OD 177.8 mm and wall 11.51 mm (S2)", "WAAM, tested to API 5C5:2017 CAL-IV at about 1,000 bar internal and 600 bar external with about 500 t of tension and compression at 95% of yield (S1)"],
    still_guessed=["length", "thread form and taper, torque shoulder and seals", "wall profile through the transition", "alloy grade and heat treatment"],
    min_wall=round(NW, 1),
    min_hole=round(2 * IDS, 1),
    section_axis="y",
    section_at=0.5,
    view=(1.0, -1.3, 0.5),
    role="Casing cross-over joining a 9 5/8 in string to a 7 in string with VAM 21 premium connections; Vallourec printed it by WAAM and qualified it to API 5C5 CAL-IV, passing pressure, load and thermal tests (S1).",
    method="""
1. The part name gives the pipe sizes (9 5/8 in 53.5 ppf and 7 in 32 ppf); API 5CT gives OD and wall.
2. A revolved profile: the 7 in pin end with a nose and a saw-tooth thread zone 123.6 mm long (the 7 in make-up loss, S4), a 7 in body, a short 120 mm cone (about 20 deg, as on the blank and the machined part in S1's photos) up to a 267.7 mm big section (the 9 5/8 in VAM 21 coupling OD, S4) 562 mm long (2.1 diameters, as in both photos) that holds the box end, with an internal tapered saw-tooth thread zone 149.5 mm deep (half the 9 5/8 in coupling length, S4) and a seal groove.
3. The inside bore follows the pipe IDs (154.8 mm and 216.8 mm), so the model keeps the full pipe bore.
""",
    section_suggestion="print/box-wall-slab-11mm, an axial-plane slab 11 mm thick through the box wall (seal groove and "
                       "thread zone), 108 x 11 x 25.6 mm on T3 at full size",
    print_note="""
The cross-over is about 1.3 m long and 268 mm across. The full-size slab through the box wall shows the thread teeth (1.7 mm deep,
5 mm pitch) and seal groove: those are above FT-1's resolution, so it checks the thread form, not the limit. WAAM is a
very different process (millimeter beads) from FT-1's LPBF.
""",
)

if __name__ == "__main__":
    # lay the cross-over along x so its whole length fits the render
    finish(part, cq.Workplane("XY").add(body.val().rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90)), HERE, tol=0.05, angtol=0.2)
