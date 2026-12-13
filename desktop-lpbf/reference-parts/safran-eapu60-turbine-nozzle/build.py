"""Safran Power Units (Microturbo) eAPU60 turbine nozzle, SLM Hastelloy X, the first APU major part made by AM to be
certified by EASA (2017). Reconstruction for issue 430: topology and proportions read off the press photo (S1,
copyrighted, cited only); absolute scale is an estimate. Run through the build wrapper only.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Safran gains EASA certification for 3D-printed turbine component", "Aerospace Testing International",
           "2017-06-21",
           "https://www.aerospacetestinginternational.com/news/industry-news/safran-gains-easa-certification-for-3d-printed-turbine-component.html",
           "copyrighted, cited only (read through the lab network 2026-12-13)",
           "SLM, Hastelloy X, 4 components instead of 8, 35 % lighter than the Inconel casting, endurance tests at "
           "Toulouse; the article photo (3_-3d-part-Safran.jpg) shows the part: vane row, bands, center disc, lugs"),
    Source("S2", "More-electrical APU set to enter service on AW189", "Aviation International News", "2013-10-19",
           "https://backend.ainonline.com/aviation-news/business-aviation/2013-10-19/more-electrical-apu-set-enter-service-aw189",
           "copyrighted, cited only", "the eAPU60 application (Leonardo AW189); up to 60 kWe (via search summary)"),
]
# Proportions from S1's photo (702 x 468 px; perspective, view about 45 deg from the axis), as fractions of the
# outer band's rim diameter D (770 px across in a 2x zoom of the photo).
D0 = 180.0
d = {
    "rim_dia": Dim(D0, "est.: plausible for the nozzle of a 60 kWe-class APU turbine; S1 gives no dimension",
                   "+-30 %"),
    "vane_tip_r": Dim(0.94 * D0 / 2, "S1 photo, vane row outer edge 0.94 x the rim diameter", "+-3 % of D"),
    "vane_hub_r": Dim(0.60 * D0 / 2, "S1 photo, inner band 0.60 x the rim diameter", "+-3 % of D"),
    "hub_r": Dim(0.21 * D0 / 2, "S1 photo, central hub ring 0.21 x D", "+-3 % of D"),
    "bore_r": Dim(0.16 * D0 / 2, "S1 photo, central bore 0.16 x D", "+-3 % of D"),
    "vane_count": Dim(34, "S1 photo, about 20 vanes on the far half and 15 on the near half", "+-3", unit="count"),
    "vane_chord": Dim(20.0, "est.: solidity about 1.6 at mid span", "+-5"),
    "exit_angle": Dim(68.0, "est.: typical nozzle exit angle; S1 shows strongly turned vanes", "+-6 deg", unit="deg"),
    "vane_tmax": Dim(2.6, "est.: 13 % of chord", "+-1"),
    "vane_te": Dim(0.6, "est.: trailing edge thickness", "+-0.2"),
    "band_height": Dim(28.0, "S1 photo, outer band about 0.17 x D tall (corrected for the view angle)", "+-25 %"),
    "inner_band_t": Dim(3.5, "est.", "+-1.5"),
    "outer_band_t": Dim(3.5, "est.", "+-1.5"),
    "flare_r": Dim(4.0, "S1 photo, the outer band flares to a flange at its lower edge", "+-2"),
    "disc_t": Dim(2.0, "est.: center disc (heat shield, split in two halves in S1's photo)", "+-1"),
    "lug_count": Dim(6, "S1 photo, lugs at the rim (5 visible)", "+-1", unit="count"),
    "lug_w": Dim(14.0, "S1 photo, about 0.08 x D", "+-30 %"),
}
r_t = d["vane_tip_r"].value
r_h = d["vane_hub_r"].value
Hb = d["band_height"].value
N = int(d["vane_count"].value)
c = d["vane_chord"].value
th = math.radians(d["exit_angle"].value)  # camber turning from axial inflow to the exit angle
R = c / (2 * math.sin(th / 2))  # circular-arc camber radius
z_le = Hb - 4.0


def naca_t(s, tmax, te):
    """Half thickness at fraction s of the camber (NACA 4-digit shape plus a finite trailing edge)."""
    y = 5 * tmax * (0.2969 * math.sqrt(s) - 0.1260 * s - 0.3516 * s**2 + 0.2843 * s**3 - 0.1015 * s**4)
    return y + 0.5 * te * s


def vane(angle_deg):
    """One vane: a cambered airfoil in the (tangential, axial) plane, extruded radially between the bands."""
    up, lo = [], []
    u0 = R * (1 - math.cos(th)) / 2  # center the vane on its radial line
    for i in range(13):
        s = (i / 12) ** 1.6  # cluster points at the leading edge
        ph = s * th
        u = R * (1 - math.cos(ph)) - u0
        v = z_le - R * math.sin(ph)
        nu, nv = math.cos(ph), math.sin(ph)  # normal to the camber (tangent is (sin ph, -cos ph))
        t = naca_t(s, d["vane_tmax"].value, d["vane_te"].value)
        up.append((u + nu * t, v + nv * t))
        lo.append((u - nu * t, v - nv * t))
    pl = cq.Plane(origin=(r_h - 1.5, 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0))
    w = (cq.Workplane(pl).moveTo(*up[0]).spline(up[1:], includeCurrent=True).lineTo(*lo[-1])
         .spline(lo[::-1][1:], includeCurrent=True).close())
    return w.extrude(r_t - r_h + 3.0).rotate((0, 0, 0), (0, 0, 1), angle_deg)


def revolve_z(pts):
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


# bands, disc and hub
tb, to = d["inner_band_t"].value, d["outer_band_t"].value
fr = d["flare_r"].value
body = revolve_z([(r_t, 0), (r_t + to + fr, 0), (r_t + to + fr, 3.0), (r_t + to, 12.0), (r_t + to, Hb + 2.0),
                  (r_t, Hb + 2.0)])
body = body.union(revolve_z([(r_h - tb, 2.0), (r_h, 2.0), (r_h, Hb), (r_h - tb, Hb)]))
body = body.union(revolve_z([(d["bore_r"].value, Hb - 8.0), (d["hub_r"].value, Hb - 8.0),
                             (d["hub_r"].value, Hb - d["disc_t"].value), (r_h - tb + 0.5, Hb - d["disc_t"].value),
                             (r_h - tb + 0.5, Hb), (d["bore_r"].value, Hb)]))
# lugs on the rim
for i in range(int(d["lug_count"].value)):
    lug = (cq.Workplane("XY").box(5.0, d["lug_w"].value, 7.0)
           .translate((r_t + to + 2.0, 0, Hb + 2.0 - 3.5)).rotate((0, 0, 0), (0, 0, 1), 360.0 / d["lug_count"].value * i + 15))
    body = body.union(lug)
# vane row
for k in range(N):
    body = body.union(vane(360.0 / N * k))

part = Part(
    slug="safran-eapu60-turbine-nozzle",
    name="Safran Power Units eAPU60 turbine nozzle (SLM Hastelloy X, EASA-certified 2017)",
    catalog_id="safran-eapu60-turbine-nozzle",
    material="Hastelloy X",
    process="LPBF (SLM)",
    grade="D",
    grade_reason="topology and proportions (vane row between bands, center disc and hub, rim lugs, about 34 vanes) "
                 "read off one perspective press photo (S1, copyrighted); no dimension is published, so the 180 mm "
                 "rim diameter, the airfoil and all heights are estimates.",
    sources=S,
    dims=d,
    plausible=["the 180 mm rim diameter (scale)", "airfoil section: circular-arc camber turning 68 deg, NACA-like "
               "thickness, 20 mm chord, constant along the span", "band heights and thicknesses, the flange flare",
               "lug size and the sixth lug", "how the four components are split (S1's photo shows split lines across "
               "the center disc and the outer band)"],
    pins_down=["an annular axial nozzle: one row of about 34 thin, strongly turned vanes between an inner band at "
               "0.60 D and the outer band at 0.94 D (S1 photo)", "a center disc over the inner band with a hub ring and "
               "bore (0.21 D and 0.16 D)", "rim lugs on the outer band, which flares to a flange at its lower edge",
               "Hastelloy X by SLM; 4 parts replace 8; 35 % lighter than the cast Inconel nozzle (S1)"],
    still_guessed=["absolute size", "vane profile, twist and exact count", "cooling (none visible)",
                   "mounting features on the hidden face"],
    min_wall=d["vane_te"].value,
    min_hole=None,
    section_axis="y",
    view=(0.6, -1.0, 1.1),
    role="Turbine nozzle (stator) of the eAPU60, Safran Power Units' 60 kWe 'more electric' auxiliary power unit "
         "for the Leonardo AW189 helicopter (S2): it turns and accelerates the combustor gas onto the turbine wheel. "
         "The SLM Hastelloy X nozzle replaced an eight-piece Inconel casting assembly with four parts, 35 % lighter, "
         "and in 2017 was the first APU major part made by AM to be certified by EASA (S1).",
    method="""
1. S1's only geometry is its photo (perspective, about 45 deg from the axis). Diameters were measured as horizontal
   spans of the ellipses in a 2x zoom (rim 770 px): vane row 0.94, inner band 0.60, hub 0.21, bore 0.16 x D.
2. Vanes counted on the photo: about 20 on the far half and 15 on the near half, taken as 34.
3. Scale is an estimate: 180 mm rim diameter for a 60 kWe-class APU turbine (+-30 %). Heights come from the band
   height in the photo corrected for the view angle (about 0.17 D).
4. Each vane is a circular-arc camber airfoil (axial inflow, 68 deg exit, 20 mm chord, 13 % thickness, 0.6 mm
   trailing edge) drawn with splines and extruded radially between the bands.
""",
    section_suggestion="a six-vane sector of the vane row cut as an 11 mm axial slice through the throats, on the T3 plate",
    print_note="""
At about 195 mm across the nozzle is far beyond FT-1 (0.2x would leave 0.12 mm trailing edges). Print a six-vane
sector full size as an 11 mm axial slice through the throat region on the T3 plate: it keeps the 0.6 mm trailing
edges (near FT-1's limit), the 2.6 mm thick vanes and both bands. Build with the axis vertical so each vane
grows as a leaning wall; at a 68 deg exit angle the pressure side overhangs, so check the slice orientation.
Hastelloy X is the real alloy; 316L or IN625 are closer stand-ins than AlSi10Mg.
""",
)

if __name__ == "__main__":
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
