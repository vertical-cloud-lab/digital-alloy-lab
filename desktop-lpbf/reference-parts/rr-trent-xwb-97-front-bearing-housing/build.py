"""Rolls-Royce Trent XWB-97 front bearing housing, titanium, EBM-built: 1.5 m diameter, 0.5 m thick, 48 aerofoils. B/D-grade. Reconstruction for issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

EST = "est.: plausible for this part type, not published"


AERO_WALL = 2.5  # mm, hollow aerofoil wall (est.)


def frame(r_ring, t_ring, len_ring, r_hub, t_hub, len_hub, n, chord, thk, z0=0.0):
    """Hub, outer ring and n lens-section radial struts; axis Z."""
    ring = cq.Workplane("XY").workplane(offset=z0).circle(r_ring).circle(r_ring - t_ring).extrude(len_ring)
    hub = cq.Workplane("XY").workplane(offset=z0 + (len_ring - len_hub) / 2).circle(r_hub).circle(r_hub - t_hub).extrude(len_hub)
    out = ring.union(hub)
    span = r_ring - t_ring - r_hub + 2
    def lens(c, t):
        return [(0, -c / 2), (t / 2, -c / 4), (t / 2, c / 4), (0, c / 2), (-t / 2, c / 4), (-t / 2, -c / 4)]

    def prof(c, t, off, ext):
        return cq.Workplane("YZ").workplane(offset=off).center(0, z0 + len_ring / 2).polyline(lens(c, t)).close().extrude(ext)
    w = AERO_WALL
    strut = prof(chord, thk, r_hub - 1, span).cut(prof(chord - 2 * w, thk - 2 * w, r_hub - 1, span))
    for i in range(n):
        out = out.union(strut.rotate((0, 0, 0), (0, 0, 1), 360.0 * i / n))
    return out

S = [
    Source("S1", "Rolls-Royce to fly largest 3D printed part ever flown", "3D Printing Industry", "2015-02-19",
           "https://3dprintingindustry.com/news/rolls-royce-to-fly-largest-3d-printed-part-ever-flown-42795/",
           "copyrighted, cited only", "1.5 m across, 0.5 m thick, 48 aerofoils (stated); photo (not committed)"),
]
d = {
    "ring_od": Dim(1500.0, "S1 (stated 1.5 m across)", "+-50 mm"),
    "depth": Dim(500.0, "S1 (stated 0.5 m thick)", "+-25 mm", note="taken as the axial depth of the whole housing, hub included"),
    "n_aerofoils": Dim(48, "S1 (stated 48 aerofoils)", "exact", unit="count"),
    "ring_wall": Dim(12.0, EST, "+-5 mm"),
    "ring_len": Dim(300.0, EST, "+-100 mm", note="outer ring shorter than the hub's full 500 mm depth"),
    "hub_od": Dim(520.0, EST, "+-100 mm"),
    "hub_wall": Dim(10.0, EST, "+-5 mm"),
    "chord": Dim(140.0, EST, "+-60 mm"),
    "thk": Dim(16.0, EST, "+-6 mm"),
}
shape = frame(d["ring_od"].value / 2, d["ring_wall"].value, d["ring_len"].value, d["hub_od"].value / 2, d["hub_wall"].value,
              d["depth"].value, int(d["n_aerofoils"].value), d["chord"].value, d["thk"].value)
part = Part(
    slug="rr-trent-xwb-97-front-bearing-housing", name="Rolls-Royce Trent XWB-97 front bearing housing (envelope with 48 aerofoils)",
    catalog_id="rr-trent-xwb-97-front-bearing-housing", material="titanium (Ti-6Al-4V not confirmed)", process="EBM",
    grade="D", grade_reason="outer diameter, depth and aerofoil count are stated (S1), but the ring, hub and aerofoil sizes "
                            "are plausible; no drawing or scaled photo is committed. B for the envelope, D for the rest.",
    sources=S, dims=d,
    plausible=["hub diameter, ring length and wall thicknesses", "hollow aerofoils (2.5 mm wall), chord, thickness and lens section (the real ones are "
                                                                 "cambered and may vary in section)"],
    pins_down=["1.5 m outer diameter, 0.5 m depth, 48 aerofoils (stated)"],
    still_guessed=["hub and ring dimensions", "aerofoil sections", "bosses, flanges, oil and service passages"],
    min_wall=AERO_WALL, min_hole=None, section_axis="y", view=(1, -1, 0.8),
    role="Front bearing housing of the Trent XWB-97 (A350-1000): 48 aerofoils carry the load from the front bearing out "
         "through the airflow to the case; the largest AM part flown on a Rolls-Royce engine at the time (S1).",
    method="Outer diameter, depth and the 48 aerofoils are stated in S1. Ring and hub proportions and the lens-shaped "
           "aerofoil sections are plausible stand-ins (grade D); copyrighted photos are not committed.",
    section_suggestion="a single aerofoil with 15 mm of hub and ring wall on the T3 plate at full size",
    print_note="At 1.5 m across the housing is about 70x beyond FT-1's plate; a whole-part model would need a scale of about "
               "0.03. Print one aerofoil (22 mm x 180 mm chord, shortened) with stubs of the hub and ring walls at full size.",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=1.5, angtol=0.5)
