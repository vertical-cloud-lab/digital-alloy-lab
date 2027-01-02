"""Wendelstein 7-X next-generation tungsten divertor: the small-scale LPBF CuCrZr heat sink (146 x 57 x 26 mm) that
carries the target module's cooling design and was high-heat-flux tested in JUDITH-2: no damage, below 370 C at
10 MW/m2 and 0.5 l/s, and taken to 24 MW/m2 without critical heat flux (S1). The full target module (about
0.4 x 0.6 m x 50 mm) is one printed CuCrZr heat sink with the manifold inside and one inlet and one outlet (S1).
Grade C: the envelope, the channel diameter (2.6-4 mm) and the 5 mm channel pitch are stated in S1's text; the channel
direction and the integrated manifold follow S1 fig. 1's sketch of the full module; header and port sizes are estimated.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Actively cooled plasma facing components design for W7-X and JT-60SA in support of the ITER divertor "
           "(IAEA FEC 2025 pre-print, IAEA-CN-316/3023)", "CEA IRFM, CEA LITEN, IPP, FZJ, F4E and partners", "2025",
           "https://conferences.iaea.org/event/392/contributions/35734/",
           "copyrighted, cited only",
           "sec. 2.1: single CuCrZr heat sink with integrated manifold, one inlet and one outlet; parallel circular "
           "channels, one every 5 mm toroidally, 2.6 to 4 mm diameter; 1 l/s per 100 mm toroidal length, 10 bar static, "
           "pressure drop under 15 bar; fig. 1 sketch of the module (about 0.4 x 0.6 m x 50 mm); sec. 2.3: small-scale "
           "LPBF CuCrZr heat sinks 146 x 57 x 26 mm tested in JUDITH-2 (below 370 C at 10 MW/m2 and 0.5 l/s; 24 MW/m2 "
           "without CHF; 1.6 bar measured vs 1.7 bar modeled at 0.5 l/s); fig. 2 printed samples and heat sinks"),
    Source("S2", "Technological developments for the W7-X and JT-60SA metallic actively cooled divertors (slides)",
           "CEA IRFM for EUROfusion WPDIV", "2024-10-15",
           "https://conferences.iaea.org/event/381/contributions/32162/attachments/18250/30759/2024_10_IAEA%20LONG%20pulse_WPDIV_final_share.pdf",
           "copyrighted, cited only", "LPBF CuCrZr mock-up 280 x 280 mm; 99.8 % dense"),
]
d = {
    "len": Dim(146.0, "S1 sec. 2.3: small-scale heat sink 146 x 57 x 26 mm (length taken along the channels)", "+-0"),
    "wid": Dim(57.0, "S1 sec. 2.3: 57 mm (taken as the toroidal width: 0.5 l/s matches S1's 1 l/s per 100 mm)", "+-0"),
    "hgt": Dim(26.0, "S1 sec. 2.3: 26 mm", "+-0"),
    "ch_d": Dim(3.0, "S1 sec. 2.1: circular channels of 2.6 to 4 mm diameter (3.0 taken)", "+-0.7"),
    "ch_pitch": Dim(5.0, "S1 sec. 2.1: one channel every 5 mm in the toroidal direction", "+-0"),
    "ch_n": Dim(11.0, "est.: as many 5 mm pitches as fit the 57 mm width with 3.5 mm side walls", "+-1", unit="count"),
    "skin": Dim(2.0, "est.: CuCrZr between the heated face and the channel crowns (a W armor up to 4 mm and a ~1 mm Cu "
                     "interlayer go on top in the module, S1)", "+-1"),
    "hdr_d": Dim(9.0, "est.: transverse header at each end of the channel field (S1 fig. 1 shows the manifold inside "
                      "the part)", "+-3"),
    "hdr_in": Dim(10.0, "est.: header center inset from each end face", "+-3"),
    "port_d": Dim(8.0, "est.: inlet and outlet bores from the back face into the headers", "+-2"),
    "stub_od": Dim(12.0, "est.: printed tube stubs, as on the samples in S1 fig. 2", "+-3"),
    "stub_len": Dim(20.0, "est.", "+-10"),
}
v = {k: x.value for k, x in d.items()}
L, W, H = v["len"], v["wid"], v["hgt"]
r = v["ch_d"] / 2
z_ch = H - v["skin"] - r                       # channel axis height
n = int(v["ch_n"])
ys = [(-(n - 1) / 2 + i) * v["ch_pitch"] for i in range(n)]
x_hdr = L / 2 - v["hdr_in"]
z_hdr = z_ch - 1.5                             # headers sit a little lower so every channel opens into them

body = cq.Workplane("XY").box(L, W, H, centered=(True, True, False)).edges("|Z").fillet(2.0)
voids = None
for y in ys:  # parallel channels along x, header to header
    c = cq.Workplane("YZ").workplane(offset=-x_hdr).center(y, z_ch).circle(r).extrude(2 * x_hdr)
    voids = c if voids is None else voids.union(c)
span = ys[-1] - ys[0] + v["ch_d"] + 2.0
for sx in (-1, 1):  # transverse headers (closed at both ends) and the ports from the back face
    hdr = cq.Workplane("XY").add(cq.Solid.makeCylinder(v["hdr_d"] / 2, span, cq.Vector(sx * x_hdr, -span / 2, z_hdr),
                                                       cq.Vector(0, 1, 0)))
    voids = voids.union(hdr)
    port = cq.Workplane("XY").workplane(offset=-v["stub_len"] - 1).center(sx * x_hdr, 0) \
        .circle(v["port_d"] / 2).extrude(v["stub_len"] + 1 + z_hdr)
    voids = voids.union(port)
    stub = cq.Workplane("XY").center(sx * x_hdr, 0).circle(v["stub_od"] / 2).extrude(-v["stub_len"])
    body = body.union(stub)
body = body.cut(voids)

part = Part(
    slug="w7x-lpbf-cucrzr-target-module-heat-sink",
    name="W7-X tungsten divertor: small-scale LPBF CuCrZr heat sink with the target module's cooling design "
         "(146 x 57 x 26 mm, JUDITH-2 tested)",
    catalog_id="w7x-lpbf-cucrzr-target-module-heat-sink", material="CuCrZr", process="LPBF", grade="C",
    grade_reason="the 146 x 57 x 26 mm envelope, the 2.6-4 mm channel diameter and the 5 mm channel pitch are stated in "
                 "S1's text; the channel direction and integrated manifold follow S1 fig. 1's sketch of the full module; "
                 "header, skin and port sizes are estimated.",
    sources=S, dims=d,
    plausible=["11 straight channels along the 146 mm length", "one transverse header at each end, fed from the back",
               "printed tube stubs on the back face", "flat heated face (the module's face is curved toward the "
               "pumping gap, S1 fig. 1)"],
    pins_down=["small-scale LPBF CuCrZr heat sinks 146 x 57 x 26 mm with the module's cooling design (S1)",
               "parallel circular channels, one every 5 mm toroidally, 2.6-4 mm diameter (S1)",
               "JUDITH-2: no damage, below 370 C at 10 MW/m2 and 0.5 l/s, 24 MW/m2 without critical heat flux; "
               "pressure drop 1.6 bar measured vs 1.7 bar modeled at 0.5 l/s (S1)"],
    still_guessed=["which way the channels run in the small sink", "header and port layout",
                   "the channel depth under the face"],
    min_wall=min(v["skin"], v["ch_pitch"] - v["ch_d"]), min_hole=v["ch_d"], section_axis="y", section_at=0.0,
    method="CuCrZr block 146 x 57 x 26 mm. Eleven 3 mm circular channels at 5 mm pitch run along the block, 2 mm under "
           "the heated face, between two transverse 9 mm headers near the ends. The inlet and the outlet are 8 mm bores "
           "from the back face into the headers, through printed tube stubs.",
    print_note="Fits FT-1's T3 plate only scaled (146 mm long). Print a full-size 11 mm slab of the top layer (the 2 mm "
               "skin over the 3 mm channels at 5 mm pitch), channels horizontal: it tests closed 3 mm channels and the "
               "thin skin over them without supports.",
    section_suggestion="a 100 x 45 x 11 mm slab of the top layer with the channel row",
    role="Test article for the water-cooled CuCrZr heat sink of W7-X's next tungsten divertor target, one printed part "
         "instead of many welded elements.",
    view=(1, -1, 0.8),
)
finish(part, body, HERE)
