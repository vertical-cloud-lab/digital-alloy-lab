"""Full-scale intermediate heat exchanger liner, powder DED in 316L (feasibility build for MARVEL) (Pacific Northwest National Laboratory, printed by RPM Innovations). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', "Benchmark Study Matrix for Microreactor Geometries Relevant to Multiple Developers (PNNL-36686, M3CT-24PN1307031), Section 5.0 'Full Scale 316L SS Microreactor Heat Exchange Liner: Preliminary Results'", 'Pacific Northwest National Laboratory, DOE-NE AMMT program', '2024-09',
           'https://www.osti.gov/servlets/purl/2481593',
           'US-gov public domain', 'Section 1.1 and 5.0 text; Figs. 49-51 (build photos, finished liner, scan deviation map); Table 1 schedule (full-scale liner, 316L, December 2023)'),
    Source('S2', 'Fabrication of a Liner Assembly for the MARVEL Microreactor (ORNL/TM-2024/3332, M3CR-22OR0405011)', 'Oak Ridge National Laboratory, DOE-NE AMMT program', '2024-04',
           'https://info.ornl.gov/sites/publications/Files/Pub211575.pdf',
           'US-gov public domain', 'same component: overall length about 620 mm, 2 mm design wall, exploded view of the IHX liner assembly (Fig. 2)'),
]
d = {
    'wall': Dim(2.16, 'S1 sec. 5.0 (stated: wall increased from 0.063 to 0.085 in for DED)', '+-0.25', note='wall thickness as built (DED), tube and upper cylinder'),
    'wall_requested': Dim(1.6, 'S1 sec. 5.0 (stated 0.063 in)', '+-0.05', note='wall thickness MARVEL requested (record only)'),
    'wall_model_min': Dim(2.24, 'S1 Fig. 51 caption (stated 0.088 in nominal minimum wall of the scan-comparison model)', '+-0.05', note='model minimum wall (record only)'),
    'overall_length': Dim(620, 'S2 (stated ~620 mm for the full-height liner; same component), as used in ../ornl-am-316l-in718-marvel-ihx-liner', '+-30', note='overall length'),
    'tube_od': Dim(133, 'S2 photos scaled against the stated 620 mm length and the 0.75 in DED build stub, as established in ../ornl-am-316l-in718-marvel-ihx-liner (the research row estimated 110 mm from S1 Fig. 50 alone)', '+-8', note='lower tube outer diameter'),
    'upper_od': Dim(219, 'S2 Fig. 10 scaled, as in ../ornl-am-316l-in718-marvel-ihx-liner; S1 Fig. 50 gives a similar ratio (1.5-1.65 x the tube, oblique view)', '+-12', note='upper cylinder outer diameter'),
    'upper_h': Dim(133, 'S2 Fig. 10 scaled, as in ../ornl-am-316l-in718-marvel-ihx-liner', '+-10', note='upper cylinder height'),
    'cone_angle': Dim(55, 'S1 Fig. 50 scaled: along the tilted axis the funnel rises about 1.5 units per unit of radius (a lower bound, since the axis is foreshortened); steeper than the 33 deg ORNL design, as a DED build growing outward needs (S1 says the funnel was modified for DED)', '+-8', unit='deg', note='funnel angle from the plane normal to the axis'),
    'base_chamfer': Dim(16.5, 'S1 Fig. 50 and Fig. 51: 45 deg chamfer at the narrow end, about 0.12 of the tube diameter radially; the end face about 0.75 of the tube diameter', '+-5', note='radial size of the 45 deg base chamfer'),
}
d.update({
    'base_t': Dim(6.0, 'est.: S1 says the base was thickened to avoid warpage (no value); drawn about 3 walls thick and closed, as the ORNL design is closed at this end', '+-3', note='closed base thickness'),
    'funnel_t': Dim(4.0, 'est.: S1 says the funnel was thickened to avoid warpage (no value)', '+-1.5', note='funnel wall thickness (normal to the cone)'),
    'chamfer_t': Dim(4.0, 'est.: wall of the 45 deg base flare, thickened with the base', '+-1.5', note='base flare wall thickness (normal to the flare)'),
})
v = lambda k: float(d[k].value)

# ---- geometry: one revolved wall, axis z, closed narrow end on z = 0, open wide end at z = H (as built, narrow end down) ----
H, w = v('overall_length'), v('wall')
R1, R2 = v('tube_od') / 2, v('upper_od') / 2
th = math.radians(v('cone_angle'))
Rb = R1 - v('base_chamfer')
z2 = H - v('upper_h')
z1 = z2 - (R2 - R1) * math.tan(th)
wf, wc, tb = v('funnel_t'), v('chamfer_t'), v('base_t')
Ri1, Ri2 = R1 - w, R2 - w
# inner flare parallel to the outer 45 deg chamfer, offset wc; inner floor at z = tb
s2 = math.sqrt(2.0)
r_floor = Rb + tb - s2 * wc
z_flare_top = (Ri1 - Rb + wc / s2) + wc / s2
# inner funnel line parallel to the outer cone, offset wf
za = z1 + wf * math.cos(th) + (wf * math.sin(th) - w) * math.tan(th)
zb = z1 + wf * math.cos(th) + (R2 - R1 - w + wf * math.sin(th)) * math.tan(th)
outer = (cq.Workplane("XZ").polyline([(0, 0), (Rb, 0), (R1, R1 - Rb), (R1, z1), (R2, z2), (R2, H), (0, H)]).close()
         .revolve(360, (0, 0, 0), (0, 1, 0)))
inner = (cq.Workplane("XZ").polyline([(0, tb), (r_floor, tb), (Ri1, z_flare_top), (Ri1, za), (Ri2, zb), (Ri2, H + 1), (0, H + 1)]).close()
         .revolve(360, (0, 0, 0), (0, 1, 0)))
SHAPE = cq.Workplane("XY").add(outer.cut(inner).val())

part = Part(
    slug='pnnl-rpmi-ded-316l-marvel-full-scale-ihx-liner', sources=S, dims=d,
    name='Full-scale MARVEL intermediate heat exchanger liner, powder DED in 316L (RPMi for PNNL, feasibility build)',
    catalog_id='pnnl-rpmi-ded-316l-marvel-full-scale-ihx-liner',
    material='316L',
    process='powder DED (laser, 1070 W)',
    grade='C',
    grade_reason='The as-built wall (0.085 in) and the model minimum wall are stated in S1; the overall length is stated for the same component in S2, and the diameters and upper-cylinder height are the photo scalings already made for that component in ../ornl-am-316l-in718-marvel-ihx-liner. The DED-specific funnel angle and the chamfered base are scaled from S1 Fig. 50-51; the base and funnel thicknesses, which S1 says were increased, are estimates.',
    plausible=['closed flat base 6 mm thick (S1 says only that the base was thickened; the dark end face in Fig. 51 could also be read as an opening)',
               'funnel wall 4 mm and base-flare wall 4 mm (thickened, values not given)'],
    pins_down=['wall 0.085 in (2.16 mm) as built, raised from the requested 0.063 in; scan model minimum 0.088 in (S1)',
               'narrow tube with a 45 deg chamfered end, a funnel and a wider upper cylinder, open at the top (S1 Fig. 49-51)',
               'same component and envelope as the ORNL liner: about 620 mm long (S2)'],
    still_guessed=['diameters (+-6 %) and upper-cylinder height, carried over from the ORNL reconstruction of the same component',
                   'funnel angle (+-8 deg) and the size of the base chamfer, from an oblique photo',
                   'base and funnel thicknesses'],
    min_wall=2.16,
    min_hole=128.7,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.5),
    role='Thin-walled liner of a MARVEL intermediate heat exchanger, with the downcomer inside it (S2); this full-scale DED build was a feasibility demonstration, left unmachined and used for NDE (S1)',
    method='Revolved wall, axis vertical, closed narrow end down as it was built (S1 Fig. 49). The envelope (620 mm length, 133 mm tube, 219 mm upper cylinder 133 mm tall) is the one ../ornl-am-316l-in718-marvel-ihx-liner established for the same MARVEL liner from S2. What is specific to this DED build comes from S1: the 2.16 mm wall; a 45 deg chamfered closed base (Fig. 50, 51), drawn 6 mm thick; and a steeper funnel than the ORNL design (about 55 deg from the plane normal to the axis in Fig. 50), drawn 4 mm thick because S1 says base and funnel were thickened to avoid warpage.',
    section_suggestion='a full-size 35 mm arc of the funnel-to-tube junction (4 mm funnel, 2.16 mm tube wall) on D40, 15 mm tall',
    print_note='The 620 mm liner fits FT-1 only at about 0.05x, where the 2.16 mm wall would be about 0.1 mm, below FT-1\'s resolution. Print a full-size piece instead: a 35 mm arc of the wall where the tube meets the funnel, 15 mm tall on the D40 plate, or the 45 deg base flare. In LPBF the 55 deg funnel is self-supporting; the 2.16 mm DED wall is far thicker than FT-1 needs, so the same piece at the requested 1.6 mm wall is the more useful comparison.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
