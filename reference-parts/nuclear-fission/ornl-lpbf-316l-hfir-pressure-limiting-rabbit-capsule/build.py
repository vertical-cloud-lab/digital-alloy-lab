"""Pressure-limiting irradiation capsule (rabbit) with a printed rupture-wall end cap (pressure limiting structure, PLS) (Oak Ridge National Laboratory (DOE-NE AMMT program)). Issue 576 (nuclear fission reference parts). Run: python build.py (CadQuery env)."""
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
    Source('S4', 'Additively Manufactured Pressure Limiting Irradiation Capsule for the High Flux Isotope Reactor (ORNL/TM-2025/4179)', 'Oak Ridge National Laboratory, DOE-NE AMMT program', '2025-09',
           'https://www.osti.gov/biblio/3002136 (full text https://www.osti.gov/servlets/purl/3002136)',
           'US-gov public domain', 'Fig. 3 PLS schematic and wall variants; Table 1 PLS wall dimensions; Fig. 4 dilation of 40 capsules; Fig. 5 48 full-length capsules; Fig. 8 burst pressures; Fig. 9 20 component sets on one plate; Fig. 10 EB-welded caps; Fig. 12 prototypic capsule components'),
    Source('S1', 'Qualification of an Additively Manufactured Irradiation Capsule for the High Flux Isotope Reactor (ORNL/SPR-2025/3953)', 'Oak Ridge National Laboratory, DOE-NE AMMT program', '2025-07',
           'https://www.osti.gov/biblio/2588255 (full text https://www.osti.gov/servlets/purl/2588255)',
           'US-gov public domain', 'Fig. 1 schematic of a standard HFIR rabbit; Fig. 2 24 housings and 22 end caps after removal, counterbores; Fig. 3 assembled capsules and weld cross section; Fig. 4 capsule R2-13 after ~1 dpa; Appendix A irradiation fabrication file (bore, holder OD, gas gap, facility, fluence, component masses)'),
    Source('S7', 'Design and Demonstration of an Additively Manufactured Integrated Pressure Limiting Structure (Nuclear Technology)', 'Oak Ridge National Laboratory (American Nuclear Society journal)', '2025',
           'https://www.ornl.gov/publication/design-and-demonstration-additively-manufactured-integrated-pressure-limiting-structure (journal page https://wx1.ans.org/pubs/journals/nt/a_60490)',
           'copyrighted, cited only', 'peer-reviewed account of the 316L LPBF pressure limiting structure: rupture at about 5,270 psi monolithic and 4,764 psi welded, below housing yield'),
]
d = {
    # --- pressure limiting structure (PLS) end cap, tall cylindrical variant (the one qualified for HFIR) ---
    'pls_overall_height': Dim(9, 'S4 abstract (stated: 9 mm tall)', '+-0.5', unit='mm', note='PLS overall height (base to top disc)'),
    'pls_overall_diameter': Dim(10, 'S4 abstract (stated: 10 mm diameter); fits the 10.00 mm housing counterbore of S1', '+-0.1', unit='mm', note='PLS overall diameter (shield OD)'),
    'rupture_wall_thickness': Dim(0.16, 'S4 Table 1 (stated 160 um for all variants)', '+-0.02', unit='mm', note='rupture wall thickness'),
    'tall_cylindrical_rupture_wall_od': Dim(6.3, 'S4 Table 1 and Eq. (1) text (stated 6.30 mm)', '+-0.05', unit='mm', note='tall cylindrical rupture wall OD'),
    'tall_cylindrical_rupture_wall_length': Dim(8.17, 'S4 Table 1 (stated)', '+-0.05', unit='mm', note='tall cylindrical rupture wall length, modeled as free wall plus top disc (see method)'),
    'medium_cylindrical_rupture_wall_length': Dim(5.49, 'S4 Table 1 (stated)', '+-0.05', unit='mm', note='medium variant (recorded, not modeled)'),
    'conical_wall_max_od': Dim(8.72, 'S4 Table 1 (stated); S4 says it was limited by the shield inner diameter', '+-0.05', unit='mm', note='conical variant max OD (recorded; bounds the shield ID)'),
    'shield_id': Dim(8.95, 'est.: just above the 8.72 mm conical-wall OD that S4 says the shield ID limited; S4 Fig. 6 XCT shows a ~0.5 mm shield', '+-0.15', unit='mm', note='shield inner diameter'),
    'shield_drop': Dim(0.5, 'S4 Fig. 6 XCT section, scaled against the 6.30 mm wall OD (top disc stands ~0.5 mm above the shield rim); S4 Fig. 10 photo', '+-0.2', unit='mm', note='top disc protrusion above the shield rim'),
    'base_ring_t': Dim(0.83, 'S4: 9 mm overall height minus the 8.17 mm wall length (Table 1); S4 Fig. 6 XCT shows a 0.9-1.4 mm foot', '+-0.3', unit='mm', note='base ring (foot) thickness under the rupture wall'),
    'base_hole_d': Dim(5.4, 'S4 Fig. 6 XCT section, scaled against the 6.30 mm wall OD (foot inner edge ~0.45 mm inside the wall)', '+-0.3', unit='mm', note='base ring bore (gas reaches the inside of the rupture wall)'),
    'top_disc_t': Dim(1.1, 'S4 Fig. 6 XCT section, scaled against the 6.30 mm wall OD', '+-0.2', unit='mm', note='top disc thickness'),
    'top_disc_d': Dim(6.5, 'S4 Fig. 6 XCT (disc slightly wider than the wall) and Fig. 10 photo, scaled', '+-0.2', unit='mm', note='top disc diameter'),
    'fin_count': Dim(8, 'S4 Fig. 12 photo (star of internal supports seen through the base bore), counted approximately', '+-2', unit='count', note='internal support fins'),
    'fin_t': Dim(0.3, 'est.: thin printed supports; S4 Fig. 12 shows thin webs', '+-0.1', unit='mm', note='support fin thickness'),
    'fin_r_in': Dim(0.9, 'S4 Fig. 6 XCT (5,372 psi panel: ~1.8 mm gap between the two sectioned supports), scaled', '+-0.3', unit='mm', note='fin inner radius'),
    'fin_r_out': Dim(2.0, 'S4 Fig. 6 XCT (sectioned supports ~1.1 mm wide), scaled', '+-0.3', unit='mm', note='fin outer radius below the flare'),
    'fin_flare_h': Dim(1.5, 'S4 Fig. 6 XCT (supports flare to the disc edge over ~1.5 mm), scaled', '+-0.5', unit='mm', note='height of the flare under the disc'),
    'fin_gap': Dim(1.0, 'S4 Fig. 6 XCT (supports end ~1 mm above the foot), scaled', '+-0.4', unit='mm', note='gap between the fin bottoms and the base ring'),
    # --- housing and the short perforated cap (same concept as the standard AM rabbit, S1) ---
    'housing_od': Dim(11.0, "S4 Fig. 3a ('~11 mm'); S1 Sec. 2 ('around 11 mm')", '+-0.2', unit='mm', note='housing OD'),
    'housing_bore_id': Dim(9.52, 'S1 App. A (stated 9.520 mm for the standard AM rabbit; same housing concept, est.)', '+-0.05', unit='mm', note='housing bore'),
    'counterbore_id': Dim(10.0, 'S1 Sec. 2 (stated 10.00 mm); S4 says the housing ends were counterbored to the cap ODs', '+-0.01', unit='mm', note='housing end counterbores'),
    'housing_length': Dim(63.5, "S4 Fig. 3a schematic of the PLS rabbit ('~63.5 mm')", '+-3', unit='mm', note='housing length (caps flush at the ends; the PLS top disc stands proud)'),
    'short_cap_length': Dim(3.49, 'S1 Fig. 3b SEM of the standard cap, scaled from its 2 mm scale bar (S4 Fig. 12 shows the same short perforated cap)', '+-0.2', unit='mm', note='short perforated cap length'),
    'short_cap_base_t': Dim(1.95, 'S1 Fig. 3b SEM, scaled', '+-0.15', unit='mm', note='short cap base under its groove'),
    'short_cap_lip_w': Dim(0.49, 'S1 Fig. 3b SEM, scaled', '+-0.1', unit='mm', note='short cap rim width'),
    'short_cap_boss_d': Dim(6.3, 'S1 Fig. 3a-b, scaled; S4 Fig. 12 left', '+-0.4', unit='mm', note='short cap boss diameter'),
    'backfill_hole_d': Dim(0.5, 'est.: pin-size hole in S4 Fig. 12 (left) and S1 Fig. 3a', '+-0.2', unit='mm', note='backfill perforation (later sealed by a tungsten arc weld)'),
}
v = lambda k: float(d[k].value)
refpart.DENSITY.setdefault('316L', 7.95)

# ---- geometry: capsule axis z, short perforated cap at z=0, PLS cap at the top; laid along x at the end ----
Lh = v('housing_length')
R_o, R_b, R_cb = v('housing_od') / 2, v('housing_bore_id') / 2, v('counterbore_id') / 2
H_pls = v('pls_overall_height')
h_shield = H_pls - v('shield_drop')
hc = v('short_cap_length')

housing = cq.Workplane("XY").circle(R_o).circle(R_b).extrude(Lh)
housing = housing.cut(cq.Workplane("XY").circle(R_cb).extrude(hc))
housing = housing.cut(cq.Workplane("XY").workplane(offset=Lh - h_shield).circle(R_cb).extrude(h_shield + 1))

# short perforated cap, flat face toward the specimens, groove and boss facing out (-z); fused at the counterbore
tb = v('short_cap_base_t')
cap = (cq.Workplane("XY").circle(R_cb).extrude(tb)
       .union(cq.Workplane("XY").workplane(offset=tb).circle(R_cb).circle(R_cb - v('short_cap_lip_w')).extrude(hc - tb))
       .union(cq.Workplane("XY").workplane(offset=tb).circle(v('short_cap_boss_d') / 2).extrude(hc - tb))
       .cut(cq.Workplane("XY").workplane(offset=-1).circle(v('backfill_hole_d') / 2).extrude(hc + 2)))
cap = cap.mirror("XY").translate((0, 0, hc))


def pls_cap():
    """PLS end cap, base at z=0: foot ring, shield, 160 um rupture wall closed by a top disc, internal support fins."""
    tf = v('base_ring_t')
    r_wo = v('tall_cylindrical_rupture_wall_od') / 2
    r_wi = r_wo - v('rupture_wall_thickness')
    t_disc = v('top_disc_t')
    z_disc = H_pls - t_disc
    foot = cq.Workplane("XY").circle(R_cb).circle(v('base_hole_d') / 2).extrude(tf)
    shield = cq.Workplane("XY").circle(R_cb).circle(v('shield_id') / 2).extrude(h_shield)
    wall = cq.Workplane("XY").workplane(offset=tf - 0.01).circle(r_wo).circle(r_wi).extrude(z_disc - tf + 0.02)
    disc = cq.Workplane("XY").workplane(offset=z_disc).circle(v('top_disc_d') / 2).extrude(t_disc)
    c = foot.union(shield).union(wall).union(disc)
    z0 = tf + v('fin_gap')
    zf = z_disc - v('fin_flare_h')
    prof = [(v('fin_r_in'), z0), (v('fin_r_out'), z0), (v('fin_r_out'), zf), (r_wi - 0.2, z_disc + 0.01), (v('fin_r_in'), z_disc + 0.01)]
    fin = cq.Workplane("XZ").polyline(prof).close().extrude(v('fin_t') / 2, both=True)
    n = int(v('fin_count'))
    for k in range(n):
        c = c.union(fin.rotate((0, 0, 0), (0, 0, 1), 360.0 * k / n))
    return c


PLS = pls_cap()
SHAPE = housing.union(cap).union(PLS.translate((0, 0, Lh - h_shield)))
SHAPE = SHAPE.rotate((0, 0, 0), (0, 1, 0), 90)  # lay along x for the render (printed upright)
vol_pls = PLS.val().Volume()

part = Part(
    slug='ornl-lpbf-316l-hfir-pressure-limiting-rabbit-capsule', sources=S, dims=d,
    name='HFIR pressure-limiting irradiation capsule (rabbit): LPBF 316L housing, short perforated cap and an end cap with a printed 160 um rupture wall (PLS)',
    catalog_id='ornl-lpbf-316l-hfir-pressure-limiting-rabbit-capsule',
    material='316L',
    process='LPBF',
    grade='B',
    grade_reason=('The PLS envelope (9 mm tall, 10 mm across), the 160 um rupture wall, its 6.30 mm OD and 8.17 mm length are stated '
                  '(S4 abstract, Table 1), and the capsule is ~11 mm x ~63.5 mm (S4 Fig. 3a). The shield, foot, top disc and '
                  'internal support fins are scaled from the XCT sections (S4 Fig. 6) against the stated wall OD, so those details are grade C.'),
    plausible=['eight radial support fins inside the rupture wall, 0.3 mm thick, hanging from the top disc (S4 Fig. 6 and 12 show the supports; count and thickness estimated)',
               'the 0.5 mm backfill hole in the short cap'],
    pins_down=['PLS 9 mm tall x 10 mm diameter (S4 abstract)', 'rupture wall 160 um thick, 6.30 mm OD, 8.17 mm long for the tall cylindrical variant qualified for HFIR (S4 Table 1)',
               'shield around the wall, foot ring under it and a top disc closing it (S4 Fig. 6 XCT, labeled)', 'capsule ~11 mm OD, ~63.5 mm long (S4 Fig. 3a)',
               'counterbored housing ends, the PLS cap seated in one end and a short perforated cap in the other, electron-beam welded (S4 Fig. 10, 12)'],
    still_guessed=['the shield inner diameter (8.95 mm; bounded below by the 8.72 mm conical-wall OD)', 'how the 8.17 mm wall length is measured (taken here as free wall plus top disc, so the cap is 9 mm overall)',
                   'the housing bore (9.520 mm from the standard AM rabbit, S1)', 'weld beads (caps modeled fused flush)'],
    min_wall=0.16,
    min_hole=0.5,
    section_axis='y',
    section_at=0.0,
    view=(1, -1.6, 0.9),
    role='Same containment role as the standard AM rabbit, plus a thin printed cylindrical rupture wall inside one end cap that bursts before the housing yields, so the capsule fails at a predictable pressure (5,270 +-120 psi monolithic, 4,764 +-36 psi welded) rather than by random housing rupture [S4]',
    method=(f'Axisymmetric capsule built along z and laid along x for the render (it is printed upright). The housing is the standard AM '
            f'rabbit tube (11.0 mm OD over a 9.520 mm bore, S1) counterbored to 10.00 mm at both ends: {hc:.2f} mm deep for the short '
            f'perforated cap (profile from the S1 SEM section) and {h_shield:.1f} mm deep for the PLS cap. The PLS cap is drawn from S4: a '
            f'foot ring carrying a 160 um rupture wall (6.30 mm OD) that is closed by a top disc, inside a shield of the 10 mm cap OD whose '
            f'rim sits flush with the housing end while the disc stands 0.5 mm proud (S4 Fig. 6, 10). Table 1\'s 8.17 mm wall length is '
            f'taken as free wall plus disc, which with the 0.83 mm foot gives the stated 9 mm height. Eight radial support fins hang from '
            f'the disc inside the wall, clear of the foot, as the XCT shows. Gas reaches the inside of the rupture wall through the foot '
            f'bore; the annulus between wall and shield opens to the outside under the shield rim. Caps are modeled at the counterbore '
            f'diameter and fused, as after electron-beam welding. Modeled PLS cap: {vol_pls:.0f} mm3 ({vol_pls / 1000 * 7.95:.2f} g in 316L).'),
    section_suggestion='the PLS end cap alone, full size (10 mm across, 9 mm tall), upright on the D25 plate; its 160 um wall is below FT-1\'s resolution, so thicken it to ~0.4 mm for a fit test',
    print_note=('The whole capsule (11 x 11 x 64 mm) fits the T3 plate only lying down. The part worth printing is the PLS end cap: '
                '10 mm across and 9 mm tall, upright on D25 with the wall axis along the build direction as ORNL printed it. The 160 um '
                'rupture wall is about two FT-1 laser spots wide and below its resolution (S4 used a double-pass 50 um contour on a '
                'Concept Laser M2); a 0.4 mm wall would print but burst far higher. The fins are the printing supports for the top disc.'),
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.01, angtol=0.2)
