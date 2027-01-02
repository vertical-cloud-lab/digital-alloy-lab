"""Custom weightlifting adapter (Walter Reed National Military Medical Center; Liacouras et al. 2017, 3D Print Med
3:15, CC BY 4.0): a titanium socket overlay and lifting hook printed as one piece on an Arcam A1 electron beam melting
machine, then laminated into a partial-hand amputee's carbon-fiber socket. Reconstruction for digital-alloy-lab issue
580. The paper describes the design steps (CT of the socket, overlay on the reconstruction, hook in SolidWorks, merged)
without dimensions, so the overlay is a curved shell and the hook a J of round bar sized for a barbell (grade D).
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Using computed tomography and 3D printing to construct custom prosthetics attachments and devices "
           "(3D Print Med 3:15)", "Liacouras P, et al., Walter Reed National Military Medical Center", "2017",
           "https://doi.org/10.1186/s41205-017-0016-1", "CC BY 4.0 (cited only; no figure reproduced)",
           "example 1 and fig. 2a-g: the carbon-fiber socket CT scanned at 1 mm slices and reconstructed; the overlay "
           "made by extruding the socket surface; the hook designed in SolidWorks 'with the anatomy of a human hand "
           "in mind', centered on the residual limb at the height that keeps proper biomechanics, to mimic the "
           "barbell position for pushing and pulling; the two merged into one piece; fit checked in SLA resin, then "
           "made on an Arcam A1 EBM machine from titanium alloy; laminated into the socket with carbon fiber; a "
           "ratchet strap around the elbow holds the socket on. No dimensions"),
]
d = {
    "sock_r": Dim(38.0, "est.: radius of the socket's outer surface under the overlay (a partial-hand socket around "
                        "the palm)", "+-10 mm"),
    "ov_t": Dim(2.5, "est.: overlay shell thickness ('the surface of the socket was extruded', S1)", "+-1 mm"),
    "ov_l": Dim(70.0, "est.: overlay length along the socket", "+-20 mm"),
    "ov_half_ang": Dim(42.0, "est.: overlay wraps +-42 deg around the socket (about 56 mm of arc)", "+-10 deg",
                       unit="deg"),
    "bar_d": Dim(10.0, "est.: hook bar diameter", "+-3 mm"),
    "stem": Dim(16.0, "est.: straight stem from the overlay to the start of the hook's curve", "+-8 mm"),
    "open_d": Dim(32.0, "est.: hook's inner opening, for a 25-30 mm barbell or dumbbell handle", "+-5 mm"),
    "sweep": Dim(215.0, "est.: angle the hook wraps around the bar", "+-30 deg", unit="deg"),
}
v = lambda k: float(d[k].value)
Rs, t, Lo, ang = v("sock_r"), v("ov_t"), v("ov_l"), math.radians(v("ov_half_ang"))

# overlay: a cylindrical shell segment around the socket's long axis (y), centered on its underside (palm, -z)
shell = (cq.Workplane("XZ").circle(Rs + t).circle(Rs).extrude(Lo / 2, both=True))
wedge = (cq.Workplane("XZ").polyline([(0, 0), (2 * (Rs + t) * math.sin(ang), -2 * (Rs + t) * math.cos(ang)),
                                      (-2 * (Rs + t) * math.sin(ang), -2 * (Rs + t) * math.cos(ang))]).close()
         .extrude(Lo / 2, both=True))
overlay = shell.intersect(wedge)
overlay = overlay.edges("|Y").fillet(1.0)

# hook: a round bar swept along a stem and a tangent arc that curls toward the fingers (+y), in the YZ plane
rb = v("bar_d") / 2
rc = v("open_d") / 2 + rb  # centerline radius
z0 = -(Rs + t) + 2.0  # start 2 mm inside the overlay
z1 = -(Rs + t) - v("stem")
sw = math.radians(v("sweep"))
th0 = math.pi
mid = th0 + sw / 2
end = th0 + sw
C = (rc, z1)
path = (cq.Workplane("YZ").moveTo(0, z0).lineTo(0, z1)
        .threePointArc((C[0] + rc * math.cos(mid), C[1] + rc * math.sin(mid)),
                       (C[0] + rc * math.cos(end), C[1] + rc * math.sin(end))))
prof = cq.Workplane(cq.Plane(origin=(0, 0, z0), xDir=(1, 0, 0), normal=(0, 0, -1))).circle(rb)
hook = prof.sweep(path, transition="round")
tip = (0.0, C[0] + rc * math.cos(end), C[1] + rc * math.sin(end))
hook = hook.union(cq.Workplane("XY").add(cq.Solid.makeSphere(rb, cq.Vector(*tip), angleDegrees1=-90,
                                                             angleDegrees2=90)))
# fillet-like collar where the stem meets the overlay
collar = (cq.Workplane("XY").workplane(offset=-(Rs + t) - 4.0).circle(rb + 3.0).workplane(offset=4.5).circle(rb + 6.0)
          .loft())
body = overlay.union(hook).union(collar.cut(cq.Workplane("XZ").circle(Rs).extrude(Lo / 2, both=True)))
sols = body.solids().vals()
assert len(sols) == 1, len(sols)
shape = cq.Workplane("XY").add(sols[0])

part = Part(
    slug="walter-reed-ebm-ti-weightlifting-hook-socket-overlay",
    name="Weightlifting adapter: EBM titanium socket overlay and lifting hook in one piece (Walter Reed; laminated "
         "into a partial-hand socket)",
    catalog_id="walter-reed-ebm-ti-weightlifting-hook-socket-overlay", material="Ti-6Al-4V", process="EBM (Arcam A1)",
    grade="D",
    grade_reason="S1 describes the design (an overlay extruded from the CT-reconstructed socket surface, a hook "
                 "designed for the barbell position, merged into one piece) and the build (Arcam A1, titanium alloy), "
                 "with photos and no dimensions. The overlay is drawn as a cylindrical shell segment and the hook as "
                 "a J of round bar sized for a barbell; all sizes are estimates.",
    sources=S, dims=d,
    plausible=["a cylindrical overlay in place of the patient's socket surface", "a round-bar J hook in the plane of "
               "the forearm, curling toward the fingers", "the collar at the hook's root", "all sizes"],
    pins_down=["one titanium piece: an overlay shaped to the socket's CT surface and a hook, laminated into the "
               "carbon-fiber socket (S1)", "built on an Arcam A1 EBM machine after an SLA fit check (S1)",
               "the hook is centered on the residual limb, placed for pushing and pulling barbell exercises (S1)"],
    still_guessed=["every dimension", "the hook's real profile and plane", "the titanium grade (S1: titanium alloy)"],
    min_wall=t, min_hole=None, section_axis="x", section_at=0.0, view=(1.1, -1.0, 0.6),
    role="A terminal device for weight training: the overlay is laminated into a partial-hand amputee's carbon-fiber "
         "socket, and the hook takes a barbell or dumbbell handle for both pushing and pulling, centered under the "
         "residual limb so the lift keeps normal biomechanics.",
    method=f"""
1. S1 gives the design steps and the machine, no sizes.
2. The overlay is a {t:.1f} mm shell on a {Rs:.0f} mm radius, {Lo:.0f} mm long, wrapping +-{v("ov_half_ang"):.0f} deg
   around the socket's palm side.
3. The hook is a {v("bar_d"):.0f} mm round bar: a {v("stem"):.0f} mm stem, then a tangent arc wrapping
   {v("sweep"):.0f} deg around a {v("open_d"):.0f} mm opening, curling toward the fingers, with a rounded tip and a
   flared collar at its root.
""",
    section_suggestion="the hook alone (about 52 x 10 x 52 mm) at 0.75 scale on D40, or the overlay flat on T3",
    print_note="""
The adapter is about 70 x 60 x 75 mm and exceeds FT-1's beds. The overlay alone is a curved 2.5 mm shell that fits T3
lying on its edge only as a strip; the hook is a solid round bar that FT-1 can print at reduced scale. Ti-6Al-4V EBM is
the real route; FT-1 stand-ins are 316L or 17-4PH.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.05, angtol=0.3)
