"""Shaft-locking collar (lock ring) for a pump motor, machined from an LPBF 316L near-net-shape pre-form (Oak Ridge National Laboratory with Electric Motor & Contracting Company, Inc. (EMC)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import nf_common  # noqa: E402
refpart = nf_common.setup()
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source('S1', 'Additively Manufactured Components for Nuclear Power Applications (ORNL/TM-2026/4722)', "Oak Ridge National Laboratory, DOE-NE AMMT program (work package 'Component Manufacturing and Demonstrations from AM 316 SS', FY26)", '2026-08',
           'https://www.osti.gov/biblio/3413706',
           'US-gov public domain', "Abstract and Sec. 1 (pre-forms for EMC, shaft-locking collar for a pump at the Surry Nuclear Power Plant); Sec. 3 'AM pre-forms for EMC' (lock ring on a motor powering a non-safety-critical pump, GE Concept M2 L-PBF, 134 h, ASTM A276/A276N-25 chemistry and tensile met, one ring machined and provided for installation, follow-on 450 lb thrust runner pre-form); Fig. 13a two as-printed 316L lock ring pre-forms and four mechanical test blanks; Fig. 13b one machined lock ring awaiting shipment for installation in a pump motor (report p. 14)"),
    Source('S2', 'Dominion Energy is 3D printing parts for Virginia nuclear plants', 'WHRO Public Media (also carried by WVTF)', '2026-03-05',
           'https://www.whro.org/environment/2026-03-05/dominion-energy-is-3d-printing-parts-for-virginia-nuclear-plants',
           'copyrighted, cited only', "Surry in-house printing program: plastic circuit breaker locking devices, wrench, labels, shields; no metal parts; 'does not include any parts that directly interact with nuclear reactors'"),
]
d = {
    'od': Dim(130.0, 'est.: S1 Fig. 13b, the ring is about 16 set-screw diameters across (684 px against about 44 px at the front, where the screw sits nearer the camera); with a 5/16 in (7.9 mm) socket set screw that is about 130 mm; S1 states no dimension', '+-15', note='machined ring outer diameter (lower band, the largest)'),
    'preform_od_bound': Dim(143.0, 'est.: two pre-forms and four test blanks shared one 134 h build [S1] on a GE Concept Laser M2 (245 x 245 mm plate, maker data), so each ring is at most 0.586 x 245 mm across (two circles on the plate diagonal)', 'bound', note='pre-form outer diameter, upper bound (record only)'),
    'set_screw_d': Dim(7.9, 'est.: 5/16 in socket set screw, the size that makes the photo scale agree with the plate bound (the research row assumed 3/8 in, giving a larger ring than the plate allows)', '+-1.6', note='set-screw thread diameter (the photo scale)'),
    'height': Dim(36.0, 'S1 Fig. 13b scaled: camera elevation 29 deg from the top-rim ellipse (0.49 height/width), front height then 0.28 of the outer diameter', '+-8', note='ring height (axial)'),
    'upper_od_ratio': Dim(0.94, 'S1 Fig. 13b: upper band 643 px against 684 px for the lower band', '+-0.02', unit='ratio', note='upper band outer diameter / lower band outer diameter'),
    'upper_h': Dim(11.0, 'S1 Fig. 13b: the step sits 0.30 of the height below the top (left silhouette and front edge)', '+-4', note='upper band height'),
    'bore_ratio': Dim(0.90, 'S1 Fig. 13b: plain bore 580 px across inside the 643 px upper band', '+-0.03', unit='ratio', note='bore diameter / upper band outer diameter'),
    'cbore_ratio': Dim(0.95, 'S1 Fig. 13b: the small internal step near the top, 610 px across', '+-0.02', unit='ratio', note='top counterbore diameter / upper band outer diameter'),
    'cbore_depth': Dim(4.0, 'S1 Fig. 13b: internal step a little below the top rim', '+-2', note='top counterbore depth'),
    'step_chamfer': Dim(2.0, 'est.: S1 Fig. 13b shows a rounded or chamfered shoulder at the step', '+-1', note='chamfer at the step shoulder'),
    'bottom_chamfer': Dim(1.0, 'est.: machined edge break', '+-0.5', note='chamfer on the bottom outer edge'),
    'screw_tap_d': Dim(6.6, 'est.: 5/16-18 UNC tap drill (6.6 mm)', '+-1', note='set-screw tapped hole (tap drill drawn)'),
    'screw_z': Dim(12.5, 'S1 Fig. 13b: set screw at mid-height of the lower band', '+-4', note='set-screw hole height above the bottom face'),
    'pin_hole_d': Dim(5.0, 'S1 Fig. 13b: a smaller radial hole in the upper band, about 90 deg from the set screw (scaled roughly)', '+-1.5', note='second radial hole diameter'),
}
v = lambda k: float(d[k].value)
refpart.DENSITY.setdefault('316L', 7.95)

# ---- geometry: machined ring, axis z, wide lower band at the bottom (as photographed in S1 Fig. 13b) ----
H, Ro2 = v('height'), v('od') / 2
Ro1 = Ro2 * v('upper_od_ratio')
Ri = Ro1 * v('bore_ratio')
Rcb = Ro1 * v('cbore_ratio')
h2 = H - v('upper_h')
c1, c2 = v('bottom_chamfer'), v('step_chamfer')
prof = [(Ri, 0), (Ro2 - c1, 0), (Ro2, c1), (Ro2, h2 - c2), (Ro2 - c2, h2), (Ro1, h2), (Ro1, H), (Rcb, H),
        (Rcb, H - v('cbore_depth')), (Ri, H - v('cbore_depth'))]
ring = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
# radial set-screw hole through the lower band, facing the isometric camera (-45 deg), and the second hole 90 deg away
a1 = math.radians(-45.0)


def radial_hole(angle, z, dia):
    cyl = cq.Workplane("YZ").circle(dia / 2).extrude(Ro2 + 5)  # along +x from the axis
    return cyl.translate((0, 0, z)).rotate((0, 0, 0), (0, 0, 1), math.degrees(angle))


ring = ring.cut(radial_hole(a1, v('screw_z'), v('screw_tap_d')))
ring = ring.cut(radial_hole(a1 + math.pi / 2, h2 + v('upper_h') / 2, v('pin_hole_d')))
SHAPE = cq.Workplane("XY").add(ring.val())

part = Part(
    slug='ornl-emc-lpbf-316l-pump-motor-lock-ring-surry', sources=S, dims=d,
    name='Shaft-locking collar (lock ring) for a pump motor, machined from an LPBF 316L near-net-shape pre-form (Surry)',
    catalog_id='ornl-emc-lpbf-316l-pump-motor-lock-ring-surry',
    material='316L',
    process='LPBF pre-form (GE Concept Laser M2), machined',
    grade='D',
    grade_reason='S1 gives no dimension. The form and proportions are read from S1 Fig. 13b (the machined ring) and Fig. 13a (the pre-forms), but the absolute size rests on an assumed 5/16 in set screw, checked only against an upper bound from the printer plate, so the scale is a guess (+-12 %).',
    plausible=['5/16 in set screw (sets the scale)', 'chamfers at the bottom edge and the step shoulder', 'the second radial hole drawn as a plain 5 mm hole'],
    pins_down=['thin ring with a narrower upper band, an outward step and a wider lower band; plain bore with a small counterbore at the top (S1 Fig. 13b)',
               'one radial tapped hole with a socket set screw in the lower band and a smaller radial hole in the upper band about 90 deg away (S1 Fig. 13b)',
               'proportions from the photo: height 0.28 and upper band 0.94 of the outer diameter, bore 0.90 of the upper band (camera elevation 29 deg)',
               'pre-form outer diameter at most about 143 mm (two rings and four blanks on one 245 mm plate, S1 and maker data)'],
    still_guessed=['absolute size: everything scales with the assumed set screw (3/8 in would make the ring about 155 mm, larger than the plate bound allows)',
                   'whether the lower band is cylindrical or slightly conical (the research row read a flared skirt; the photo silhouette looks nearly straight)',
                   'the as-printed pre-form (straight lower band plus a conical upper band and support stubs, S1 Fig. 13a) is not modeled; this is the machined ring'],
    min_wall=3.0,
    min_hole=5.0,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.8),
    role='Shaft-locking collar on the motor of a non-safety-critical pump at the Surry nuclear plant, held by a radial set screw; the demonstration stocks printed near-net pre-forms that a repair shop machines when a spare is ordered (S1)',
    method='Revolved profile of the machined ring in S1 Fig. 13b. The camera elevation (29 deg) comes from the top-rim ellipse; the height, the step position, the upper-band and bore diameters are then ratios to the outer diameter read off the photo. The absolute scale assumes a 5/16 in set screw (about 16 screw diameters across the ring), which keeps the ring inside the 143 mm bound set by printing two pre-forms and four test blanks on one Concept Laser M2 plate. The radial set-screw hole (tap drill) and the second, smaller radial hole are drilled 90 deg apart.',
    section_suggestion='a full-size 20-degree segment of the ring with the set-screw hole, laid on its outer face (36 x 23 mm, 11 mm tall) on T3',
    print_note='The ring is about 130 mm across and 36 mm tall, so FT-1 takes it whole only at about 0.3x (T3). A full-size 20-degree segment laid on its outer face (about 36 x 23 x 11 mm) fits T3 and keeps the real wall and step profile and the tapped hole. The real part is a pre-form with machining stock, so an FT-1 test of the pre-form route would print the stepped profile oversize and machine it.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
