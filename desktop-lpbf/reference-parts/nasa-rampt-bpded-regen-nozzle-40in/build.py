"""NASA RAMPT large-scale blown-powder DED (LP-DED) integral-channel nozzle in NASA HR-1, 40 in (1,016 mm)
diameter by 38 in (965 mm) tall, deposited at RPM Innovations in about 30 days.
Reconstruction for issue 430 (upgraded 2026-12-13: outer profile scaled from the NASA photo on S1 slide 8, whose
caption gives the 40 in diameter and 38 in height; channel count from the channel ends visible under the inlet ring).
Every number is a Dim with its source. Build only through the repo's wrapper (see README).
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
# ---- helpers (copied from the first build; refpart.py is not edited) ----
def r_at(pts, z):
    for (za, ra), (zb, rb) in zip(pts, pts[1:]):
        if za <= z <= zb and zb > za:
            return ra + (rb - ra) * (z - za) / (zb - za)
    return pts[0][1] if z < pts[0][0] else pts[-1][1]


def clip(pts, z0, z1):
    """The part of a (z, r) polyline between z0 and z1, with interpolated end points."""
    inner = [p for p in pts if z0 < p[0] < z1]
    return [(z0, r_at(pts, z0))] + inner + [(z1, r_at(pts, z1))]


def offset(pts, d):
    """Offset a (z, r) wall polyline outward by a normal distance d (r + d / cos(local slope)); z is kept, so the
    result is still single-valued in z and never self-intersects."""
    out = []
    n = len(pts)
    for i, (z, r) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        dz, dr = b[0] - a[0], b[1] - a[1]
        c = abs(dz) / math.hypot(dz, dr) if (dz or dr) else 1.0
        out.append((z, r + d / max(c, 0.6)))
    return out


def band(inner, outer, angle=360.0, start=0.0):
    """Solid of revolution about Z between an inner and an outer (z, r) polyline."""
    loop = [(r, z) for z, r in inner] + [(r, z) for z, r in reversed(outer)]
    s = cq.Workplane("XZ").polyline(loop).close().revolve(angle, (0, 0, 0), (0, 1, 0)).val()
    if s.Volume() < 0:  # OCC can return an inside-out solid for this loop orientation; such a tool adds material
        s = cq.Workplane("XZ").polyline(list(reversed(loop))).close().revolve(angle, (0, 0, 0), (0, 1, 0)).val()
    if start:
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), start)
    return s


def ring(z0, z1, ri, ro):
    """Annular ring (or annular cavity tool) from z0 to z1 between radii ri and ro."""
    return cq.Workplane("XY").workplane(offset=z0).circle(ro).circle(ri).extrude(z1 - z0).val()


def channels(wall, z0, z1, hw, hc, width, r_ref, n, phase=0.0):
    """n axial coolant channels following the wall contour between z0 and z1: hot wall hw, height hc, and a
    constant angular width set so the channel is `width` wide at radius r_ref (so it narrows toward the throat,
    as real channels do). Returns a list of solids (tools for one boolean cut)."""
    seg = clip(wall, z0, z1)
    a, b = offset(seg, hw), offset(seg, hw + hc)
    ang = math.degrees(width / r_ref)
    one = band(a, b, ang, -ang / 2)
    return [one.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), phase + k * 360.0 / n) for k in range(n)]


def bolt_holes(z0, z1, rbc, dh, n, phase=0.0):
    out = []
    for k in range(n):
        a = math.radians(phase + k * 360.0 / n)
        out.append(cq.Workplane("XY").workplane(offset=z0).center(rbc * math.cos(a), rbc * math.sin(a))
                   .circle(dh / 2).extrude(z1 - z0).val())
    return out
# ---- end of helpers ----


# ---- end of helpers ----

S = [
    Source("S1", "Lightweight Thrust Chamber Assemblies using Multi-Alloy Additive Manufacturing and Composite Overwrap "
           "(RAMPT slides)", "NASA MSFC", "2020-08-24", "https://ntrs.nasa.gov/citations/20205005682",
           "US-gov public domain", "slide 8: '40 in dia and 38 in height' caption on a side photo of the nozzle "
           "standing on its exit (profile scaled from it) and a close-up of the inlet ring with the channel ends "
           "exposed below it (channel count); slide 7: 40K-lbf nozzle"),
    Source("S11", "Lightweight Thrust Chamber Assemblies using Multi-Alloy Additive Manufacturing and Composite "
           "Overwrap (AIAA paper, NTRS copy)", "NASA MSFC", "2020", "https://ntrs.nasa.gov/citations/20205004830",
           "US-gov public domain", "Fig. 10 and text: 40 in (1016 mm) x 38 in (965 mm), various channel sizes and "
           "transitions, about 30 days, deviations under 0.02 in; Fig. 7 40k-lbf JBK-75 nozzle; Fig. 28"),
    Source("S12", "Process Development and Hot-fire Testing of Additively Manufactured NASA HR-1 for Liquid Rocket "
           "Engine Applications", "NASA MSFC", "2021", "https://ntrs.nasa.gov/citations/20210018424",
           "US-gov public domain", "40 in / 38 in nozzle; LP-DED minimum wall 0.040 in (1 mm); bifurcated channels "
           "as the diameter grows; constant land with continuously varying channel width (65 % MTD)"),
]
d = {
    "od_max": Dim(40.0 * IN, "S1 slide 8, S11, S12: '40 in (1016 mm)' diameter (stated); on the photo it is the "
              "largest diameter, the bead ring at the exit end", "+-0.5 in"),
    "height": Dim(38.0 * IN, "S1, S11, S12: '38 in (965 mm)' (stated)", "+-0.5 in"),
    "px_od": Dim(567, "S1 slide 8 photo (606 x 702 px): exit bead ring 567 px across (measured)", "+-4 px", unit="px"),
    "px_h": Dim(521, "S1 slide 8 photo: inlet-ring center line (y 79) to the exit bead's widest line (y 600), "
                "521 px (measured)", "+-6 px", unit="px"),
    "mm_px_r": Dim(0.0, "derived: radial scale = 40 in / 567 px", "+-1 %", unit="mm/px"),
    "mm_px_z": Dim(0.0, "derived: axial scale = 38 in / 521 px (3 % larger than the radial scale: the camera is "
                   "above the nozzle and close to it)", "+-2 %", unit="mm/px"),
    "outer_profile": Dim("see build.py", "S1 slide 8 photo: half-widths (px) of the outer surface every 50 px down the "
                         "bell, measured on both edges and averaged, then scaled", "+-2 % (+-8 mm)", unit=""),
    "inlet_ring_od": Dim(0.0, "S1 slide 8 photo: inlet ring 189 px across (scaled)", "+-3 %"),
    "inlet_id": Dim(290.0, "S1 slide 8: inner edge of the inlet ring is 0.81 of its outer edge on the close-up and "
                    "0.89 on the side photo; 290 mm taken (scaled)", "+-15"),
    "ring_h": Dim(40.0, "S1 slide 8 photo: inlet ring side about 20 px plus its top face (scaled)", "+-8"),
    "groove_h": Dim(16.0, "S1 slide 8 close-up: open groove under the ring exposing the channel ends (scaled from the "
                    "ring)", "+-5"),
    "exit_id": Dim(0.0, "derived: the bell's inner wall extended through the exit bead at its last measured slope", "+-3 %"),
    "chan_count_inlet": Dim(216, "S1 slide 8 close-up: channel ends under the inlet ring at an 11.2 px pitch on a 381 px "
                            "ring radius, so 2 pi x 381 / 11.2 = 214; 216 drawn (counted/scaled)", "+-8 %",
                            unit="count"),
    "chan_count_exit": Dim(432, "S12: channels bifurcate as the diameter grows (stated); one bifurcation half way "
                           "down is plausible, not published", "unknown", unit="count"),
    "z_bifurcate": Dim(480.0, "plausible: where the inlet channels reach about 5.7 mm wide", "unknown"),
    "chan_w_inlet": Dim(2.3, "S1 slide 8 close-up: channel ends and lands about equal at the inlet (pitch 4.6 mm at "
                        "216 channels; scaled)", "+-0.6"),
    "hot_wall": Dim(1.0, "S12: LP-DED minimum wall 0.040 in (1 mm) (stated as typical; taken as the hot wall)", "+-0.3"),
    "chan_h": Dim(3.0, "est.", "unknown"), "outer_wall": Dim(1.5, "est.", "+-0.5"),
}
kr = d["od_max"].value / d["px_od"].value
kz = d["height"].value / d["px_h"].value
d["mm_px_r"].value, d["mm_px_z"].value = round(kr, 4), round(kz, 4)
H = d["height"].value
t_all = d["hot_wall"].value + d["chan_h"].value + d["outer_wall"].value
y_top = 79.0


def zr(y_px, half_px):
    """photo row and half-width (px) -> (z from the inlet plane, r) in mm"""
    return (round((y_px - y_top) * kz, 1), round(half_px * kr, 1))


# outer surface of the bell, measured on S1 slide 8 (row, half-width in px)
BELL_PX = [(120, 119.5), (150, 136.0), (200, 160.5), (250, 180.0), (300, 195.5), (350, 210.0), (400, 222.5),
           (450, 232.5), (500, 240.0), (530, 244.0)]
bell_out = [zr(y, h) for y, h in BELL_PX]
d["inlet_ring_od"].value = round(189 * kr, 0)
r_ring = d["inlet_ring_od"].value / 2
r_in0 = d["inlet_id"].value / 2
zg0, zg1 = d["ring_h"].value, d["ring_h"].value + d["groove_h"].value
# outer profile, inlet (z = 0) to exit (z = H)
outer = [(0.0, r_ring), (zg0, r_ring), (zg0, r_ring + 12.0), (zg1, r_ring + 12.0), (zg1 + 2.0, 200.0), (bell_out[0][0] - 8.0, 203.0)]
outer += bell_out
# exit bead ring (largest diameter = the stated 40 in), read from the photo
z_b = bell_out[-1][0]
outer += [(z_b + 45.0, 452.0), (z_b + 70.0, 485.0), (H - 37.0, d["od_max"].value / 2), (H - 15.0, d["od_max"].value / 2),
          (H, 500.0)]
# inner (hot-gas) wall: inlet ID, then a steep initial expansion inside the ring and shoulder, then the bell
# (outer surface less the wall stack), extended to the exit at the last slope
inner = [(0.0, r_in0), (20.0, r_in0 + 7.0), (50.0, r_in0 + 27.0), (85.0, r_in0 + 55.0)]
inner += [(z, r - t_all) for z, r in bell_out[1:]]
(za, ra), (zb_, rb) = inner[-2], inner[-1]
slope = (rb - ra) / (zb_ - za)
inner.append((H, round(rb + slope * (H - zb_), 1)))
d["exit_id"].value = round(2 * inner[-1][1], 0)


def revolve_rz(pts):
    """Closed (r, z) loop revolved about Z; the loop is reversed if OCC returns an inside-out solid."""
    s = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()
    if s.Volume() < 0:
        s = cq.Workplane("XZ").polyline(list(reversed(pts))).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()
    return s


noz = revolve_rz([(r, z) for z, r in inner] + [(r, z) for z, r in reversed(outer)])
hw, hc = d["hot_wall"].value, d["chan_h"].value
SECTOR = 45.0
n1, n2 = int(d["chan_count_inlet"].value), int(d["chan_count_exit"].value)
zbif = d["z_bifurcate"].value
w1 = d["chan_w_inlet"].value
r1 = r_at(inner, 50.0) + hw + hc / 2
ang1 = w1 / r1
r_bif = r_at(inner, zbif) + hw + hc / 2
land = 2 * math.pi * r1 / n1 - w1  # land between channels at the inlet
w2 = 2 * math.pi * r_bif / n2 - land  # after the split the land returns to the inlet value (S12: constant land)
d["chan_w_after_split"] = Dim(round(w2, 2), f"derived: {n2} channels with the inlet land ({land:.1f} mm) restored at the "
                              "split (S12: constant land, varying width; each set is drawn at constant angular width)",
                              "follows the plausible layout")


def resample(wall, z0, z1, n=9):
    return [(z0 + (z1 - z0) * i / n, r_at(wall, z0 + (z1 - z0) * i / n)) for i in range(n + 1)]


ch = channels(resample(inner, zg0 + 4.0, zbif + 2.0), zg0 + 4.0, zbif + 2.0, hw, hc, w1, r1, n1)
ch = ch[:int(round(n1 * SECTOR / 360.0))]
ch2 = channels(resample(inner, zbif - 2.0, H - 30.0), zbif - 2.0, H - 30.0, hw, hc, w2, r_bif, n2, phase=-180.0 / n2 * 0)
ch2 = [c for i, c in enumerate(ch2[:int(round(n2 * SECTOR / 360.0))])]
noz = cq.Workplane("XY").add(noz).cut(cq.Workplane("XY").add(cq.Compound.makeCompound(ch + ch2)))
# open groove under the inlet ring exposing the channel ends (as on the close-up), and the aft manifold in the bead
zm = H - 50.0
tools = [ring(zg0 + 1.0, zg1 - 1.0, r_at(inner, zg1) + hw + hc - 0.6, 400.0),
         ring(zm - 18.0, zm + 18.0, r_at(inner, zm + 18.0) + hw + 0.3, r_at(inner, zm) + 30.0)]
noz = noz.cut(cq.Workplane("XY").add(cq.Compound.makeCompound(tools)))
shape = noz
eps_ratio = (inner[-1][1] / r_in0) ** 2
part = Part(
    slug="nasa-rampt-bpded-regen-nozzle-40in",
    name="NASA RAMPT 40 in (1,016 mm) x 38 in (965 mm) blown-powder DED integral-channel nozzle, NASA HR-1",
    catalog_id="nasa-rampt-bpded-regen-nozzle-40in",
    material="NASA HR-1",
    process="DED-powder",
    grade="C",
    grade_reason="the outer profile (inlet ring, groove, shoulder, bell and exit bead ring) is scaled from NASA's side "
                 "photo on S1 slide 8, using the stated 40 in diameter (radial scale) and 38 in height (axial scale); "
                 "the channel count at the inlet is counted from the channel ends exposed under the inlet ring on the "
                 "same slide's close-up; the hot wall (1 mm) is S12's minimum LP-DED wall; the channel height, the "
                 "outer wall, the inner contour near the inlet ring, the bifurcation and the aft manifold are "
                 "estimates.",
    sources=S,
    dims=d,
    images=[("ref-ntrs-20205005682-slide8-nozzle.jpg", "S1", "US-gov public domain",
             "S1 slide 8: the nozzle standing on its exit (captioned 40 in dia and 38 in height); profile scaled from it"),
            ("ref-ntrs-20205005682-slide8-inlet-channels.jpg", "S1", "US-gov public domain",
             "S1 slide 8: inlet ring with the channel ends exposed in the groove below it; channel count from it")],
    plausible=[f"{n1} channels {w1} mm wide at the inlet (constant angular width, about {w1 * r_bif / r1:.1f} mm at "
               f"z = {zbif:.0f} mm), one bifurcation to {n2} channels {w2:.1f} mm wide; S12 says the real nozzles keep "
               "a constant land, vary the width and bifurcate as the diameter grows; channels drawn only on a "
               f"representative {SECTOR:.0f} deg sector to keep the 1 m model light",
               "inner contour inside the inlet ring and shoulder", "aft manifold cavity in the exit bead ring",
               "3 mm channel height and 1.5 mm outer wall"],
    pins_down=["40 in (1,016 mm) largest diameter and 38 in (965 mm) height (stated)",
               f"photo profile: inlet ring about {2 * r_ring:.0f} mm across, bell {2 * bell_out[0][1]:.0f} mm across "
               f"near the top to {2 * bell_out[-1][1]:.0f} mm above the exit bead; inner exit about "
               f"{d['exit_id'].value:.0f} mm; inlet-to-exit area ratio of this piece about {eps_ratio:.1f}",
               f"about {n1} channels at the inlet (counted from S1 slide 8's close-up, +-8 %)",
               "integral channels formed during deposition, no closeout; about 30 days of deposition; within 0.02 in "
               "(0.51 mm) of nominal after build (S11, S12)", "no bolt holes on the inlet ring (S1 slide 8 close-up)"],
    still_guessed=["inlet bore (+-15 mm) and the contour inside the ring", "channel height, outer wall and the "
                   "bifurcation", "manifold design"],
    min_wall=d["hot_wall"].value,
    min_hole=d["chan_w_inlet"].value,
    section_axis="y",
    view=(1.0, -1.2, 0.6),
    role="Manufacturing demonstrator for RAMPT: a 40K-lbf-class regeneratively cooled channel-wall nozzle whose liner, "
         "channels and closeout were deposited in one blown-powder DED operation in NASA HR-1 (hydrogen-resistant "
         "Fe-Ni superalloy), meant to attach to a GRCop-42 L-PBF chamber and replace brazed-tube or slotted-and-closed "
         "nozzles. Built at RPM Innovations in about 30 days (S11). Not hot-fired at this scale as of 2020-2021.",
    method="""
1. Stated: 40 in diameter and 38 in height (S1 slide 8 caption, S11, S12).
2. S1 slide 8's side photo (nozzle standing on its exit on a black background) was measured in pixels: the exit bead
   ring is the widest feature (567 px = 40 in), and the inlet ring's center line to the bead's widest line is 521 px
   (= 38 in). The bell's outer half-width was read every 50 px on both edges and scaled.
3. The inner wall is the outer surface less a 5.5 mm wall stack (1 mm hot wall from S12, 3 mm channel and 1.5 mm
   closeout, estimates), with a steeper expansion inside the inlet ring and shoulder, to an inlet bore of about
   290 mm read from the ring's inner edge.
4. The close-up on the same slide shows the channel ends in an open groove under the inlet ring: 11.2 px pitch near
   the middle on a ring of about 381 px radius gives about 214 channels (216 drawn), about as wide as their lands.
5. One bifurcation half way down (S12: channels bifurcate as the diameter grows) is plausible; channels are drawn
   on a 45 deg sector only. The open groove under the inlet ring exposes their ends as on the close-up; the aft
   manifold cavity in the exit bead is plausible.
""",
    section_suggestion="a 10 mm-tall ring sector of the inlet wall (about 100 mm of arc, 2.3 mm channels) on the T3 plate",
    print_note="""
A 1 m nozzle: nothing close to whole on FT-1. A full-size 11 mm-tall, 100 mm arc of the wall with its channels on the
T3 plate shows the integral-channel cross section (FT-1 is a powder-bed machine, so this checks geometry, not the
DED process). NASA HR-1 is not an FT-1 alloy; 316L is the nearest stand-in.
""",
    notes="Channels are drawn on a 45 deg sector only; the rest of the wall is solid.",
)

if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.4, angtol=0.25)
