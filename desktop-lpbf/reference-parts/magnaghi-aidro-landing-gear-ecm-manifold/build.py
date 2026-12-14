"""Landing-gear Emergency Control Module (ECM) hydraulic manifold, LPBF AlSi10Mg (Magnaghi Aeronautica with Aidro,
MANUELA H2020 project). Reconstruction for issue 430 from the CC BY figures of Arena et al., Aerospace 10:69 (2023),
scaled from the stated 7 mm channel and 5 mm skin. Every number is a Dim with its source.
Run with the CadQuery env: python build.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Design and qualification of an additively manufactured manifold for aircraft landing gears "
           "applications (M. Arena, P. Ambrogiani, V. Raiola, F. Bocchetto, T. Tirelli, M. Castaldo)",
           "Aerospace 10(1):69 (MDPI)", "2023", "https://doi.org/10.3390/aerospace10010069", "CC BY 4.0",
           "duct redesign (fig. 1), FE model of the AM manifold (fig. 5a), inner channels (fig. 6b); 7 mm maximum "
           "channel, 5 mm initial skin, self-supporting circular channels up to 10 mm; EOS M290 AlSi10Mg; 207 bar "
           "operating, 310.5 bar proof, 517.5 bar burst; > 40 % lighter than the 2024-billet manifold"),
    Source("S2", "Novel aluminum alloy tailored for additive manufacturing: structural characterization and "
           "qualification perspectives", "Applied Sciences 14:4647 (MDPI)", "2024", "https://doi.org/10.3390/app14114647",
           "CC BY 4.0 (text only used)", "the follow-on in a high-strength AM aluminum alloy (catalog row)"),
]
FIG = "S1 fig. 5a, scaled from the 17 mm tube OD (7 mm channel + 2 x 5 mm skin) at about 0.21 mm/px"
d = {
    "chan_dia": Dim(7.0, "S1 sec. 2 (stated): maximum internal channel diameter", ""),
    "skin": Dim(5.0, "S1 sec. 2 (stated): typical initial metal thickness around the channels", "+0/+40 %",
                note="S1: thickened by up to about 40 % or ribbed where needed"),
    "tube_od": Dim(17.0, "S1: 7 mm channel + 2 x 5 mm skin (derived)", "+-2"),
    "boss_od": Dim(25.0, FIG, "+-20 %", note="fitting-port bosses"),
    "port_bore": Dim(14.3, "est.: 9/16-18 UNJF (AS5202 -6) port minor size; S1 fig. 5a shows threaded port bores",
                     "+-3"),
    "port_depth": Dim(18.0, "est.: typical -6 port depth", "+-4"),
    "valve_od": Dim(44.0, FIG + "; the large valve housing", "+-20 %"),
    "valve_bore": Dim(32.0, FIG, "+-20 %"),
    "valve_len": Dim(46.0, FIG, "+-20 %"),
    "flange_w": Dim(40.0, FIG + "; four-bolt flanged port", "+-20 %"),
    "flange_t": Dim(7.0, FIG, "+-30 %"),
    "flange_bolt": Dim(5.0, "est.: four bolts of a small flanged port (fig. 5a shows four holes)", "+-1"),
    "lug_hole": Dim(5.0, "est.: mounting tabs (fig. 5a shows small tabs with holes)", "+-1.5"),
    "p_op": Dim(207, "S1 sec. 4 (stated): DOP", "", unit="bar"),
    "p_proof": Dim(310.5, "S1 (stated): 1.5 x DOP, 2 min", "", unit="bar"),
    "p_burst": Dim(517.5, "S1 (stated): 2.5 x DOP, 3 s", "", unit="bar"),
}
v = lambda k: float(d[k].value)


def cyl(p, q, r):
    p = cq.Vector(*p)
    q = cq.Vector(*q)
    return cq.Solid.makeCylinder(r, (q - p).Length, p, q - p)


# node layout (mm), read from S1 fig. 5a / fig. 6b and placed in 3D; x right, y back, z up
V0, V1 = (-23.0, 0.0, 34.0), (23.0, 0.0, 34.0)  # valve housing axis (front-left large cylinder)
VC = (0.0, 0.0, 34.0)
F = (34.0, -30.0, 30.0)  # four-bolt flanged port, facing -y
ports = {  # name: (node inside the cavity, axis direction of the port opening)
    "P1": ((-12.0, 48.0, 62.0), (0, 0, 1)),   # top left boss
    "P2": ((52.0, 52.0, 76.0), (0, 0, 1)),    # tall top boss
    "P3": ((70.0, -6.0, 52.0), (0, 0, 1)),    # boss right of the flange
    "P4": ((26.0, 18.0, 6.0), (0, 0, -1)),    # bottom port, opening down
    "P5": ((138.0, 36.0, 40.0), (1, 0, 0)),   # far right port, opening +x
    "P6": ((-36.0, 52.0, 30.0), (-1, 0, 0)),  # left port on the upper tube, opening -x
}
links = [("V", "P1"), ("P1", "P2"), ("P2", "P5"), ("V", "P3"), ("P3", "P5"), ("V", "P4"), ("P1", "P6"),
         ("F", "V"), ("P4", "P3")]
node = {k: p for k, (p, _) in ports.items()}
node["V"], node["F"] = VC, F

ro_t, rc = v("tube_od") / 2, v("chan_dia") / 2
rb, pb, pd = v("boss_od") / 2, v("port_bore") / 2, v("port_depth")
solids = []
for a, b in links:
    solids.append(cyl(node[a], node[b], ro_t))
# valve housing
solids.append(cyl(V0, V1, v("valve_od") / 2))
# port bosses: a cylinder along the opening axis, from 8 mm behind the node to the face
faces = {}
for k, (p, ax) in ports.items():
    face = tuple(p[i] + ax[i] * (pd - 4.0) for i in range(3))
    back = tuple(p[i] - ax[i] * 8.0 for i in range(3))
    faces[k] = face
    solids.append(cyl(back, face, rb))
# flanged port: square pad on a short neck
fw, ft = v("flange_w"), v("flange_t")
solids.append(cyl((F[0], F[1] + 14, F[2]), (F[0], F[1], F[2]), ro_t + 3))
pad = cq.Solid.makeBox(fw, ft, fw, cq.Vector(F[0] - fw / 2, F[1] - ft, F[2] - fw / 2))
solids.append(pad)
# mounting tabs (three), each a 22 x 6 x 18 mm tab with a hole, hanging under a tube or the valve housing; (x, y,
# z_top) with the top 4 to 6 mm inside the parent so the tab is fused to it
def mid(a, b):
    return tuple((node[a][i] + node[b][i]) / 2 for i in range(3))


m35, m12 = mid("P3", "P5"), mid("P1", "P2")
tabs = [(-8.0, 0.0, 34.0 - 22.0 + 6.0), (m35[0], m35[1], m35[2] - 4.0), (m12[0], m12[1], m12[2] - 4.0)]
for x, y, z in tabs:
    solids.append(cq.Solid.makeBox(22, 6, 18, cq.Vector(x - 11, y - 3, z - 18)))

body = cq.Workplane("XY").add(solids[0])
for s_ in solids[1:]:
    body = body.union(cq.Workplane("XY").add(s_))

# internal passages: 7 mm channels along every link, the valve bore, the port cavities, the flange port
cuts = [cyl(node[a], node[b], rc) for a, b in links]
cuts.append(cyl((V0[0] - 1, 0, V0[2]), (V0[0] + v("valve_len") - 6, 0, V0[2]), v("valve_bore") / 2))
for k, (p, ax) in ports.items():
    face = faces[k]
    bottom = tuple(face[i] - ax[i] * pd for i in range(3))
    out = tuple(face[i] + ax[i] * 1.0 for i in range(3))
    cuts.append(cyl(bottom, out, pb))
cuts.append(cyl((F[0], F[1] + 10, F[2]), (F[0], F[1] - ft - 1, F[2]), 8.0))
for dx in (-1, 1):
    for dz in (-1, 1):
        cuts.append(cyl((F[0] + dx * 14, F[1] + 1, F[2] + dz * 14), (F[0] + dx * 14, F[1] - ft - 1, F[2] + dz * 14),
                        v("flange_bolt") / 2))
for x, y, z in tabs:
    cuts.append(cyl((x, y - 4, z - 13), (x, y + 4, z - 13), v("lug_hole") / 2))
for c in cuts:
    body = body.cut(cq.Workplane("XY").add(c))

part = Part(
    slug="magnaghi-aidro-landing-gear-ecm-manifold",
    name="Landing-gear Emergency Control Module hydraulic manifold, LPBF AlSi10Mg (Magnaghi Aeronautica / Aidro, "
         "MANUELA)",
    catalog_id="magnaghi-aidro-landing-gear-ecm-manifold",
    material="AlSi10Mg",
    process="LPBF",
    grade="C",
    grade_reason="topology (a valve housing, a four-bolt flanged port, six fitting ports joined by tubular channel "
                 "walls, mounting tabs) from the CC BY figures of S1 (figs. 1, 5a, 6b), scaled from the stated 7 mm "
                 "channel and 5 mm skin; node positions are read from an isometric view, about +-20 %.",
    sources=S,
    dims=d,
    plausible=["the 3D node positions: read from one isometric view (fig. 5a) and the inner-channel plot (fig. 6b); "
               "straight channel runs stand in for the smooth curved ducts of fig. 1c",
               "port thread size (-6 / 9/16-18) and depth", "the flange's bolt pattern and the mounting tabs"],
    pins_down=["7 mm maximum channel bore and 5 mm initial skin, i.e. 17 mm tube walls (S1)",
               "the topology: tubular conformal channel walls between port bosses, one large valve housing and a "
               "four-bolt flanged port (S1 fig. 5a); auxiliary drillings and plugs of the billet design removed "
               "(S1 fig. 1)", "pressures: 207 bar operating, 310.5 bar proof, 517.5 bar burst (S1)"],
    still_guessed=["overall size within about +-20 %", "which ports are pressure, return and actuator lines",
                   "valve cartridge internals"],
    min_wall=v("skin"), min_hole=v("lug_hole"),
    section_axis="y", section_at=0.0, view=(1.0, -1.2, 0.9),
    images=[("ref-fig5a-manifold-fe-model.jpg", "S1", "CC BY 4.0 (Arena et al., Aerospace 2023, 10, 69, fig. 5a)",
             "FE model of the AM manifold: valve housing, flanged port, port bosses and tubular channel walls"),
            ("ref-fig1-duct-redesign.jpg", "S1", "CC BY 4.0 (Arena et al., Aerospace 2023, 10, 69, fig. 1a-b)",
             "duct network of the billet manifold and the plugs/drillings removed in the AM redesign")],
    role="The hydraulic manifold of a military aircraft's landing-gear Emergency Control Module: it routes hydraulic "
         "pressure to extend or retract the gear in an emergency. Magnaghi Aeronautica and Aidro redesigned the "
         "certified 2024-aluminum billet manifold (drilled passages closed by plugs) for LPBF in AlSi10Mg on an EOS "
         "M290, with smooth self-supporting channels (7 mm maximum) and a conformal 5 mm skin, more than 40 % lighter; "
         "the full-scale part passed proof, endurance, impulse-fatigue and burst tests and fluorescent penetrant "
         "inspection with no indications (S1).",
    method="""
1. Topology from S1 (CC BY 4.0): fig. 1 (the billet ducts, the plugs and drillings removed, the final AM ducts),
   fig. 5a (the FE model of the AM manifold: one large valve housing, a four-bolt flanged port, about six threaded
   fitting ports on bosses, tubular channel walls and small tabs) and fig. 6b (the inner channel network).
2. Scale: S1 states a 7 mm maximum channel and a typical 5 mm initial skin, so the channel tubes are 17 mm OD. In
   fig. 5a the right-hand tube is about 80 px across, i.e. about 0.21 mm/px; boss, valve and flange sizes follow.
3. The node positions are read from fig. 5a and placed in 3D (one isometric view, so about +-20 %). Channels run
   straight between nodes (the real ducts are smooth curves), each 7 mm bore inside a 17 mm tube.
4. Port bores (14.3 mm, 18 mm deep) are an estimate for 9/16-18 fitting ports; the threads are not modeled.
""",
    section_suggestion="one port boss with its 17 mm channel tube and a 7 mm channel, full size, lying along the tube "
                       "(about 60 x 25 x 17 mm), fits the T3 plate's 11 mm builds only as a half-tube; use the D40 "
                       "plate for a full-round 17 mm tube stub",
    print_note="""
At about 200 x 100 x 100 mm the manifold is far larger than FT-1's beds. The useful full-size test is a channel
stub: a 17 mm OD tube with a 7 mm self-supporting channel and one boss, printed vertically on the D40 plate (15 mm
builds) or as a horizontal half-tube on the T3 plate, to check that a 7 mm round channel builds clean without
supports in AlSi10Mg, as S1 reports for channels up to 10 mm.
""",
)

if __name__ == "__main__":
    print("solids in body:", len(body.solids().vals()))
    finish(part, cq.Workplane("XY").add(body.val()), HERE, tol=0.05, angtol=0.2)
