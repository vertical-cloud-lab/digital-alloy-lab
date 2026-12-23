"""Five WAAM 316L spent-fuel canister test vessels (machined, capped and helium leak tested) (Oak Ridge National Laboratory (DOE spent fuel and waste disposition R&D)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S1', '316L Stainless Steel Wire Arc Additive Manufacturing and Characterization for Potential SNF Canister Production', 'Oak Ridge National Laboratory (DOE-sponsored conference paper, OSTI 1906628)', '2022-11',
           'https://www.osti.gov/biblio/1906628',
           'DOE-funded manuscript hosted by OSTI; cited only', 'text: vessel, cap, pipe and wall dimensions, leak-test pressures and criterion; Fig. 1 wall specimen layout'),
]
d = {
    'vessel_height': Dim(305.0, 'S1 (machined to 305 mm, 12 in, stated)', '+-0.5', unit='mm', note='vessel height'),
    'vessel_outer_diameter': Dim(102.0, 'S1 (4 in, stated)', '+-0.5', unit='mm', note='vessel outer diameter'),
    'wall_thicknesses': Dim(3.2, 'S1 (3.2, 6.4, 9.5, 12.7, 15.9 mm, stated)', '+-0.1', unit='mm', note='wall thicknesses'),
    'top_cap_thickness': Dim(12.7, 'S1 (0.5 in, stated)', '+-0.2', unit='mm', note='top cap thickness'),
    'pressurizing_pipe_diameter': Dim(9.5, 'S1 (0.375 in, stated)', '+-0.2', unit='mm', note='pressurizing pipe diameter'),
    'walls_2': Dim(6.4, 'S1 (0.25 in, stated)', '+-0.1', unit='mm', note='second vessel wall'),
    'walls_3': Dim(9.5, 'S1 (0.375 in, stated)', '+-0.1', unit='mm', note='third vessel wall'),
    'walls_4': Dim(12.7, 'S1 (0.5 in, stated)', '+-0.1', unit='mm', note='fourth vessel wall'),
    'walls_5': Dim(15.9, 'S1 (0.625 in, stated)', '+-0.1', unit='mm', note='fifth vessel wall'),
    'bottom_t': Dim(12.7, 'est.: closed bottom, taken equal to the 12.7 mm top cap (the paper does not describe the bottom closure)', '+-6', unit='mm', note='bottom closure thickness'),
    'pipe_len': Dim(40.0, 'est.: pressurizing pipe stub above the cap (length not stated)', '+-20', unit='mm', note='pipe stub height'),
    'pipe_wall': Dim(1.2, 'est.: 3/8 in stainless tubing, typical wall', '+-0.5', unit='mm', note='pipe wall'),
    'gap': Dim(25.0, 'modeling choice: spacing between the five vessels set side by side', 'n/a', unit='mm', note='spacing between vessels'),
}
v = lambda k: float(d[k].value)

# ---- geometry: the five vessels side by side along x, axis z, bottom at z = 0 ----
H, OD = v('vessel_height'), v('vessel_outer_diameter')
walls = [v('wall_thicknesses'), v('walls_2'), v('walls_3'), v('walls_4'), v('walls_5')]
tc, tb = v('top_cap_thickness'), v('bottom_t')
pd_, pl, pw = v('pressurizing_pipe_diameter'), v('pipe_len'), v('pipe_wall')
body = None
for i, t in enumerate(walls):
    x = i * (OD + v('gap'))
    shell = cq.Workplane("XY").circle(OD / 2).extrude(H).cut(
        cq.Workplane("XY").workplane(offset=tb).circle(OD / 2 - t).extrude(H - tb + 1))
    cap = cq.Workplane("XY").workplane(offset=H).circle(OD / 2).extrude(tc)
    pipe = cq.Workplane("XY").workplane(offset=H - 2).circle(pd_ / 2).extrude(tc + pl + 2)
    v_ = shell.union(cap).union(pipe).cut(
        cq.Workplane("XY").workplane(offset=H - 3).circle(pd_ / 2 - pw).extrude(tc + pl + 4))
    v_ = v_.translate((x, 0, 0))
    body = v_ if body is None else body.union(v_)
SHAPE = body

part = Part(
    slug='ornl-waam-316l-snf-canister-leak-test-vessels', sources=S, dims=d,
    name='Five WAAM 316L spent-fuel canister test vessels (machined, capped and helium leak tested)',
    catalog_id='ornl-waam-316l-snf-canister-leak-test-vessels',
    material='316L',
    process='WAAM (wire-arc DED)',
    grade='B',
    grade_reason=('Every dimension of the vessels is stated in the text of S1: 305 mm tall after machining, 102 mm OD, walls of '
                  '3.2, 6.4, 9.5, 12.7 and 15.9 mm, a 12.7 mm welded top cap and a 9.5 mm pressurizing pipe. Only the bottom '
                  'closure and the pipe stub length are assumed.'),
    plausible=['closed bottom, 12.7 mm thick (the paper does not say how the bottom was closed)', 'pipe stub 40 mm above the cap with a 1.2 mm wall'],
    pins_down=['height, OD and the five machined wall thicknesses (S1 text)', 'cap thickness and pipe diameter (S1 text)'],
    still_guessed=['bottom closure', 'pipe stub length and wall', 'the as-printed (unmachined) surfaces, which were slightly taller and thicker'],
    min_wall=1.2,
    min_hole=7.1,
    section_axis='y',
    section_at=0.0,
    view=(1, -1, 0.8),
    role='Test whether a wire-arc printed 316L shell, machined to wall thicknesses from 3.2 to 15.9 mm, is leak-tight like a welded canister shell; WAAM avoids the long vertical and circumferential welds whose residual stresses drive chloride-induced stress corrosion cracking in welded canisters [S1]',
    method=('The five vessels are drawn side by side along x, in order of wall thickness, as machined: plain cylinders 102 mm OD '
            'and 305 mm tall with a closed bottom (assumed), each with a 12.7 mm top cap welded on and a 9.5 mm pressurizing pipe '
            'through it (S1). The cap weld is not drawn. The as-printed vessels were slightly taller and thicker before machining.'),
    section_suggestion='a full-size ring cut from the 3.2 mm wall vessel, 102 mm OD, 11 mm tall: does not fit T3 (51 mm wide); a 90 degree arc segment of it does',
    print_note=('Too large for FT-1, and WAAM rather than powder bed. A quarter-ring segment of the 3.2 mm wall at full size fits T3 '
                'and compares a laser powder-bed wall with the machined WAAM wall.'),
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
