"""Spinal Simplicity Patriot SI posterior SI joint fusion implant (additively manufactured Ti-6Al-4V ELI per ASTM F3001,
FDA 510(k) K232259, 2024-04-19; K250001; K261607).
Reconstruction for issue 579, grade C: the implant comes in one size; its 10 mm diameter, tri-lead thread and full
cannulation are stated in a CC BY paper (S4), and its length (about 30 mm) is scaled from the company's product photos
(S5) using that diameter. Thread depth, lead, drive, fenestrations and the internal lattice are estimates.
Plausible: three helical thread starts on a 6 mm root, a guidewire cannula, cross fenestrations into the lattice core.
Run with the CadQuery env: python ../_lib/runbuild.py <slug>
"""
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={
    "S1": "additively manufactured Ti-6Al-4V ELI per ASTM F3001, optional HA per F1185, one size",
    "S4": "10 mm diameter, tri-lead thread, fully cannulated, AM lattice and fenestrations",
    "S5": "product photos: deep three-start thread, about 3 diameters long (length scaled from the 10 mm diameter)",
    "S6": "AM titanium, one size, internal lattice",
})
d = {
    "major_d": Dim(10.0, "S4 (stated: 10 mm in diameter)", "exact"),
    "length": Dim(30.0, "S5 photos scaled from the stated 10 mm diameter: about 3.0 diameters long (est.)", "+-4"),
    "starts": Dim(3, "S4 (stated: tri-lead thread)", "exact", unit="count"),
    "pitch": Dim(5.0, "est.: crest-to-crest spacing in S5's photos, about half the diameter", "+-1.5"),
    "root_d": Dim(6.0, "est.: deep thread (the photos show grooves about a fifth of the diameter deep)", "+-1"),
    "crest_w": Dim(1.2, "est.: crest land width", "+-0.5"),
    "cannula_d": Dim(2.5, "est.: guidewire cannula (S4: fully cannulated; guidewire size not stated)", "+-0.5"),
    "drive_af": Dim(4.0, "est.: hex drive across flats", "+-1"),
    "drive_depth": Dim(5.0, "est.", "+-2"),
    "fen_d": Dim(2.2, "est.: fenestrations into the lattice core (S4 names fenestrations)", "+-0.5"),
    "fen_count": Dim(4, "est.", "+-2", unit="count"),
    "tip_chamfer": Dim(1.2, "est.: blunt leading end with a chamfer", "+-0.5"),
}
D = {k: float(v.value) for k, v in d.items()}
R, r = D["major_d"] / 2.0, D["root_d"] / 2.0
L = D["length"]
lead = D["pitch"] * D["starts"]


def helical_body():
    """A true three-start thread: the transverse section of the threaded body (a 6 mm root circle with three lobes out
    to the 10 mm major diameter, each lobe the axial thread profile wrapped by the lead) swept up the axis with a
    helical auxiliary spine, so the section turns once per lead. One sweep, no booleans between helical solids."""
    w_root = D["pitch"] * 0.62  # ridge width at the root (est.); the groove is the remaining 0.38 pitch

    def prof(u):  # thread radius at axial position u, a ridge centered on u = 0, repeating every pitch
        a = abs((u + D["pitch"] / 2) % D["pitch"] - D["pitch"] / 2)
        if a <= D["crest_w"] / 2:
            return R
        if a >= w_root / 2:
            return r
        return R - (R - r) * (a - D["crest_w"] / 2) / (w_root / 2 - D["crest_w"] / 2)

    n = 180
    pts = []
    for i in range(n):
        th = 2 * math.pi * i / n
        rho = prof(th * lead / (2 * math.pi))
        pts.append((rho * math.cos(th), rho * math.sin(th)))
    path = cq.Workplane("XZ").polyline([(0, 0), (0, L)])
    helix = cq.Wire.makeHelix(pitch=lead, height=L, radius=r)
    body = cq.Workplane("XY").polyline(pts).close().sweep(path, auxSpine=cq.Workplane("XY").add(helix))
    # chamfer the leading end (z = 0) and break the trailing edge; keep the untrimmed body if the boolean misbehaves
    c = D["tip_chamfer"]
    trim = (cq.Workplane("XZ").polyline([(0, 0), (R - c, 0), (R + 0.01, c), (R + 0.01, L - 0.5), (R - 0.5, L), (0, L)])
            .close().revolve(360, (0, 0, 0), (0, 1, 0)))
    v0 = body.val().Volume()
    trimmed = body.intersect(trim)
    if len(trimmed.solids().vals()) == 1 and trimmed.val().isValid() and 0.9 * v0 < trimmed.val().Volume() < v0:
        body = trimmed
    return body


try:
    body = helical_body()
    v = body.val()
    core_v = math.pi * r * r * L
    ok = (v.isValid() and len(body.solids().vals()) == 1 and abs(v.BoundingBox().zlen - L) < 0.05
          and 1.3 * core_v < v.Volume() < math.pi * R * R * L)
    method = ("a true three-start thread: the transverse section (6 mm root circle with three lobes to the 10 mm major "
              "diameter) swept up the axis with a helical auxiliary spine of lead 3 x pitch")
except Exception:  # noqa: BLE001
    ok = False
if not ok:  # fallback: ring teeth (the stand-in other SI builds use)
    body = medlib.threaded_si_screw(D["major_d"], L, thread_depth=R - r, pitch=D["pitch"], tip_len=3.0, cannula_d=0.0,
                                    drive_af=0.0, fen_d=0.0, fen_count=0)
    method = "ring teeth (medlib.threaded_si_screw) standing in for the three-start thread"
body = body.cut(cq.Workplane("XY").circle(D["cannula_d"] / 2).extrude(L + 2).translate((0, 0, -1)))
body = body.cut(cq.Workplane("XY").polygon(6, D["drive_af"] / math.cos(math.pi / 6)).extrude(D["drive_depth"] + 1)
                .translate((0, 0, L - D["drive_depth"])))
z0, z1 = 5.0, L - D["drive_depth"] - 2.5
n = int(D["fen_count"])
for i in range(n):
    zc = z0 + (z1 - z0) * (i + 0.5) / n
    cyl = cq.Workplane("YZ").circle(D["fen_d"] / 2).extrude(R * 3, both=True).translate((0, 0, zc))
    body = body.cut(cyl.rotate((0, 0, 0), (0, 0, 1), 60.0 * i))

part = Part(
    slug=SLUG,
    name="Spinal Simplicity Patriot SI implant, 10 mm diameter, about 30 mm long (AM Ti-6Al-4V ELI, K232259)",
    catalog_id=SLUG, material="Ti-6Al-4V ELI", process="powder bed fusion (AM; ASTM F3001 material)", grade="C",
    grade_reason="the 10 mm diameter and tri-lead thread are stated (S4) and the length is scaled from the company's photos with that diameter (S5); thread form, drive and fenestrations are estimates",
    sources=S, dims=d,
    plausible=["a three-start thread with deep grooves", "a 2.5 mm guidewire cannula and a hex drive",
               "four cross fenestrations into the core", "the internal lattice (S4, S6) is drawn solid"],
    pins_down=["10 mm diameter (S4)", "three thread starts (S4)", "fully cannulated (S4)", "one size (S1)"],
    still_guessed=["length (scaled from photos)", "thread lead, depth and crest width", "drive type", "the lattice core and fenestration layout"],
    min_wall=0.7, min_hole=2.2, section_axis="x",
    method="Built as " + method + "; a cannula, a hex recess and alternating cross fenestrations are cut.",
    print_note="{fit} Lay it on its side, since standing up it is taller than either build height; the downward thread crests then need light supports, and the crests, cannula and fenestrations are the features to check.",
    section_suggestion="the whole implant fits FT-1; print it whole",
    role="Driven from the back of the pelvis into the sacroiliac joint along the joint line, over a guidewire, so its threads grip both the sacrum and the ilium and hold the joint still while bone grows into its lattice and the joint fuses.",
    view=(1, -1.3, 0.8),
)
medlib.finish_implant(part, body, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
