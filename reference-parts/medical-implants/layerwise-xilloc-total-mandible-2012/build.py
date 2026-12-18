"""LayerWise / Xilloc total mandible (laser-melted titanium with bioceramic coating, custom made, Belgium, 2012).
Reconstruction for issue 579 (grade D). A press report gives the mass (107 g) and layer density (S1); the shape is a plausible adult mandible with a U-shaped body, two rami and condyles.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'case, mass 107 g, 33 layers per mm'})
d = {
    'half_span': Dim(47.0, 'est.: half the bigonial width; adult mandibles are about 90-105 mm across the angles', '+-6', unit='mm'),
    'arch_depth': Dim(72.0, 'est.: chin to the line between the angles; adults about 65-80 mm', '+-8', unit='mm'),
    'wall': Dim(10.0, 'est.: body thickness (cheek to tongue side)', '+-3', unit='mm'),
    'body_h': Dim(28.0, 'est.: body height; adults about 25-33 mm at the chin', '+-5', unit='mm'),
    'ramus_w': Dim(30.0, 'est.: minimum front-to-back breadth of the ramus; adults about 28-35 mm', '+-5', unit='mm'),
    'ramus_h': Dim(30.0, 'est.: condyle top above the body; ramus height from the angle about 55-60 mm', '+-6', unit='mm'),
    'ramus_t': Dim(7.0, 'est.: ramus thickness', '+-2', unit='mm'),
    'cond_r': Dim(5.0, 'est.: condyle head radius front to back', '+-1.5', unit='mm'),
    'cond_len': Dim(16.0, 'est.: condyle head length side to side', '+-3', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
X, Dp, w, h = D["half_span"], D["arch_depth"], D["wall"], D["body_h"]
H, rw, rt = D["ramus_h"], D["ramus_w"], D["ramus_t"]

# body: a parabolic arch (chin at y = -Dp, angles at (+-X, 0)) swept as a w-wide band and extruded to the body height
n = 48
cen = [(X * (2 * k / n - 1), -Dp * (1 - (2 * k / n - 1) ** 2)) for k in range(n + 1)]
def normal(k):
    a = cen[max(k - 1, 0)]; b = cen[min(k + 1, n)]
    tx, ty = b[0] - a[0], b[1] - a[1]; L = math.hypot(tx, ty)
    return (ty / L, -tx / L)  # points away from the arch's inside
outer = [(c[0] + normal(k)[0] * w / 2, c[1] + normal(k)[1] * w / 2) for k, c in enumerate(cen)]
inner = [(c[0] - normal(k)[0] * w / 2, c[1] - normal(k)[1] * w / 2) for k, c in enumerate(cen)]
body = cq.Workplane("XY").polyline(outer + inner[::-1]).close().extrude(h)

# rami: plates in the y-z plane at each end of the arch, rising up and back to the condyle, with the coronoid in front
# and the sigmoid notch between them; the base overlaps the end of the body
ramus_pts = [(-rw / 2 - 2, 0), (rw / 2 - 4, 0), (rw / 2 + 2, 6), (rw / 2 + 5, h + H - 10), (rw / 2 + 4, h + H - 3),
             (rw / 2 - 4, h + H - 4), (2, h + H - 14), (-rw / 2 + 4, h + H - 3), (-rw / 2, h + H - 6),
             (-rw / 2 - 2, h + 4), (-rw / 2 - 4, h)]
shape = body
for sgn in (1, -1):
    xr = sgn * (X + w / 2 - rt / 2)
    ramus = cq.Workplane("YZ").polyline(ramus_pts).close().extrude(rt / 2, both=True).translate((xr, 0, 0))
    cyl = cq.Workplane("YZ").circle(D["cond_r"]).extrude(D["cond_len"] / 2, both=True)
    caps = cq.Workplane("XY").sphere(D["cond_r"]).translate((D["cond_len"] / 2, 0, 0)).union(
        cq.Workplane("XY").sphere(D["cond_r"]).translate((-D["cond_len"] / 2, 0, 0)))
    condyle = cyl.union(caps).translate((xr - sgn * 2, rw / 2 + 1, h + H - 2))
    shape = shape.union(ramus).union(condyle)


part = Part(
    slug=SLUG, name='LayerWise / Xilloc custom total mandible, adult-size (representative envelope)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='LPBF (laser melting of titanium powder, 33 layers per mm per press)', grade='D',
    grade_reason="only the mass and layer density are published (S1); the shape is a typical adult mandible, not this patient's",
    sources=S, dims=d,
    plausible=['parabolic body arch of constant height', 'flat rami with a coronoid process, sigmoid notch and condylar neck', 'capsule-shaped condyles', 'no teeth sockets, nerve channels or ceramic coating', 'solid: the envelope would weigh about three times the stated 107 g in Ti-6Al-4V, so most of the real part must be hollow or porous'],
    pins_down=['mass 107 g, 33 layers per mm (S1)'],
    still_guessed=['every dimension', 'internal structure'],
    min_wall=1.0, min_hole=1.0, section_axis='x',
    method='Parabolic arch swept as a 10 mm band and extruded to the body height; flat rami with coronoid, sigmoid notch and condylar neck; capsule condyles. A typical adult envelope, not the patient.',
    print_note='Does not fit FT-1 at full size (about 120 mm across the condyles and 61 mm tall). Print the chin (`print/chin-slab-11mm.stl`: the front of the body, 11 mm of its height, flat) at full size, or the whole jaw at about 0.2x.',
    section_suggestion='an 11 mm slab of the chin and front body fits T3 at full size',
    role='Replaces the whole lower jaw: it carries the teeth (or dentures), connects to the skull at the condyles and is attached to muscle and soft tissue.',
    view=(1, -1.3, 0.8),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
