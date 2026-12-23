"""Builds abl_fixture.py from analysis/fea/ft_fixture.py (issue 558, structure stream) by text patches, so the
ablation variants reuse the repo's model unchanged except for the flagged edits. Run: python make_abl_fixture.py <src> <dst>"""
import sys
src, dst = sys.argv[1], sys.argv[2]
t = open(src).read()

def rep(old, new, count=1):
    global t
    assert t.count(old) == count, (t.count(old), old[:80])
    t = t.replace(old, new)

# paths: the FEA modules from the code clone, results to ABL_OUT
rep('HERE = pathlib.Path(__file__).resolve().parent\nsys.path.insert(0, str(HERE))',
    'HERE = pathlib.Path(os.environ["ABL_FEA"])\nsys.path.insert(0, str(HERE))')
rep('import ft_joints as J  # noqa: E402\n',
    'S.OUT = pathlib.Path(os.environ["ABL_OUT"]); S.OUT.mkdir(parents=True, exist_ok=True)\nimport ft_joints as J  # noqa: E402\n')
rep('import ft_struct as S  # noqa: E402\n', 'import ft_struct as S  # noqa: E402\n', 1) if False else None

# 1. new cases
rep('''CASES = {''', '''BASE = dict(variant="front_lower_back_g4b", tie="plate", floor="anchor", braces="stiff", base="mid", backpost="mid",
            basebrace="mid", mk09=True)
STEEL = dict(variant="front_lower_back_g4b", tie="plate", floor="anchor", braces="stiff", base="stiff", backpost="stiff",
             basebrace="stiff", joints="rigid", mat="steel", mk09=True)
ABL_CASES = {
    "baseline": dict(BASE),
    "baseline_714kg": dict(BASE, mk09=False),
    "S1_no_braces": dict(BASE, basebrace=None, no_front_knee=True),
    "S1a_no_base_knee": dict(BASE, basebrace=None),
    "S1b_no_front_knee": dict(BASE, no_front_knee=True),
    "S2_no_foot_plates": dict(BASE, no_plates=True),
    "S4ref_welded_steel_rigid_base": dict(STEEL, floor="rigid_top"),
    "S6_generic_bench": dict(BASE, soft_top=True),
    "S6b_generic_bench_unanchored": dict(BASE, soft_top=True, floor="level"),
    "F1_half_screws": dict(BASE, kscale=0.5),
    "F1b_quarter_stiffness": dict(BASE, kscale=0.25),
    "F2_welded_steel_2in_plate": dict(STEEL, mplate=50.8, mplate_mat="steel"),
    "F2b_welded_steel_no_plate": dict(STEEL),
}
CASES = {''')
rep('''    "g4b_rigid_bench_steel_mk09": dict(''', '''    **ABL_CASES,
    "g4b_rigid_bench_steel_mk09": dict(''')

# 2. geometry: remove front knee braces; posts down to the bench top without foot plates
rep('''    geo = J.g3_geometry(extra)
''', '''    geo = J.g3_geometry(extra)
    if case.get("no_front_knee"):
        # BOM row 3 (B0002): ten 30-2565 45-degree supports = B10's eight base knee braces + the two front gantry knee braces
        kn = [g_ for g_ in geo["G"] if g_["kind"] == "brace" and g_["name"].startswith("knee brace")]
        drop = [g_["name"] for g_ in kn[-2:]]      # the two front knee braces are the last brace solids g3_geometry appends
        print("  front knee braces removed:", drop, [0.5 * (g_["env"][1][0][1] + g_["env"][1][1][1]) for g_ in kn[-2:]], flush=True)
        assert all(0.5 * (g_["env"][1][0][1] + g_["env"][1][1][1]) < 0 for g_ in kn[-2:])
        keep = [g_ for g_ in geo["G"] if g_["name"] not in drop]
        geo["G"] = keep
    if case.get("no_plates"):
        eq45 = S.equivalent_tube(S.I_TSLOT45, S.A_TSLOT45, s=45.0)
        for g_ in geo["G"]:
            if g_["kind"] == "post" and g_["env"][1][2] < 0:          # the front posts
                bb = list(g_["env"][1])
                print(f"  {g_['name']}: z0 {bb[4]:.2f} -> {zb:.2f} (bench top)", flush=True)
                bb[4] = zb
                g_["bodies"] = [(g_["bodies"][0][0], S.tube_box(*bb, eq45["t"], "z"))]
                g_["env"] = ("box", tuple(bb))
''')

# 3. bench bodies: plates optional, soft top
rep('''    wood = dict(E=w["E_L"], nu=0.3, rho=w["rho"], ortho=(w["E_L"], w["E_T"], w["E_R"], w["nu_LT"], w["nu_LR"], 0.349,
                                                         w["G_LT"], w["G_LR"], w["G_RT"]))''',
'''    wood = dict(E=w["E_L"], nu=0.3, rho=w["rho"], ortho=(w["E_L"], w["E_T"], w["E_R"], w["nu_LT"], w["nu_LR"], 0.349,
                                                         w["G_LT"], w["G_LR"], w["G_RT"]))
    if SOFT_TOP:      # generic lab bench: 1 in. laminated particleboard, isotropic E 3.5 GPa (est.), 700 kg/m3
        wood = dict(E=3.5e3, nu=0.25, rho=700.0)''')
rep('''    for k, s_ in enumerate(S.part(parts, "Front-post foot plates").shape.Solids()):
        bodies.append((f"foot plate {k}", s_))
        mats.append(al)''', '''    for k, s_ in enumerate(S.part(parts, "Front-post foot plates").shape.Solids() if not NO_PLATES else []):
        bodies.append((f"foot plate {k}", s_))
        mats.append(al)''')
rep('''FIX = M.FIX\n''', '''FIX = M.FIX
SOFT_TOP = False       # set per case in run_case, before anything is built
NO_PLATES = False
NMODES = int(os.environ.get("ABL_NMODES", "30"))
MASS_K = 1.0e7        # N/mm: spring holding each lumped mass to its rigid body (5 kHz or more against 7-15 kg)
''')

# 4. mesh cache key
rep('FIX.BENCH.get("top_t"), FIX.BENCH.get("low"), FIX.FOOT, hmax, hbench]',
    'FIX.BENCH.get("top_t"), FIX.BENCH.get("low"), FIX.FOOT, hmax, hbench, bool(case.get("no_front_knee")), bool(case.get("no_plates")), bool(case.get("soft_top"))]')

# 5. joint stiffness: foot without a plate, and the F1 scale
rep('''        elif cls == "foot":
            kr, kt = KR_STIFF, KT_STIFF''', '''        elif cls == "foot":
            kr, kt = (KR_MID, KT_MID) if case.get("no_plates") else (KR_STIFF, KT_STIFF)''')
rep('''        jt["k"] = (kr, kt)''', '''        if cls != "holddown":
            kr, kt = kr * case.get("kscale", 1.0), kt * case.get("kscale", 1.0)
        jt["k"] = (kr, kt)''')
MODAL_CODE = '''
def modal_data(m, blk, refs):
    """Mass-normalized (lumped mass) base-excitation data for one mode: participation Gamma_xyz = phi^T M e_xyz and the
    spot's relative displacement (head minus bed, at the build plate's center) per unit modal coordinate. Units: mm, tonne."""
    ne = len(m["tets"])
    # lumped mass: each tet's mass in quarters on its 4 corner nodes (C3D10: nodes 1-4)
    xyz = m["xyz"]
    tets = np.asarray(m["tets"])
    c = xyz[m["idx"][tets[:, :4]]]
    vol = np.abs(np.einsum("ij,ij->i", c[:, 1] - c[:, 0], np.cross(c[:, 2] - c[:, 0], c[:, 3] - c[:, 0]))) / 6.0
    rho = np.asarray(refs["mat_rho"])[np.asarray(m["body"]).astype(int)] * 1e-12
    me = rho * vol
    nm = np.zeros(len(m["ntags"]))
    for k in range(4):
        np.add.at(nm, m["idx"][tets[:, k]], me / 4.0)
    U = S.field(m, blk, 3)
    pos = {int(i): k for k, i in enumerate(blk["ids"])}
    num_phi = U.T @ nm            # sum m phi (3,)
    den = float(np.einsum("i,ij,ij->", nm, U, U))
    mtot = float(nm.sum())
    miss = 0.0
    for n_, kg in refs["mass_list"]:
        mt = kg * 1e-3
        mtot += mt
        k = pos.get(int(n_))
        if int(n_) in refs["eq_refs"]:
            continue                      # equipment REF nodes are not in the .frd: fitted from their footprints below
        if k is None:
            miss += mt
            continue
        u = blk["vals"][k][:3]
        num_phi = num_phi + mt * u
        den += mt * float(u @ u)
    for kg, c_, mem in refs["eq_members"]:
        mt = kg * 1e-3
        mtot += mt
        u, _t = ref_motion(blk, mem, c_)
        num_phi = num_phi + mt * u
        den += mt * float(u @ u)
    sc = 1.0 / math.sqrt(den)
    uh, th = ref_motion(blk, refs["head_members"], refs["head_cm"])
    ub, tb = ref_motion(blk, refs["box_members"], refs["box_c"])
    spot = np.zeros(3)
    dh = uh + np.cross(th, spot - np.asarray(refs["head_cm"]))
    db = ub + np.cross(tb, spot - np.asarray(refs["box_c"]))
    return dict(gamma=(num_phi * sc).tolist(), rel=((dh - db) * sc).tolist(), m_total_t=mtot, m_missing_t=miss)
'''
# ccx 2.24 stops with "add_bo_st: coefficient should be 0" when *MASS elements (or any element) sit on the extra
# dependent nodes of a rigid body (found by dropping blocks from the .inp: masses on the REF nodes alone run). So the head
# and the box are each ONE point mass on their rigid body's REF node, at the center of mass of the original 8-point
# sets; their own rotary inertia (about 1 % of m r^2 at the levers that matter) is dropped.
rep('''    htags = []
    for p_, kg in hpts:
        n_ = node(p_)
        htags.append(n_)
        mass_el(n_, kg)
    head_ref = rigid("HEAD", list(foot) + htags, cm)''', '''    htags = []
    mt_h = sum(kg for _, kg in hpts)
    cm = sum(np.asarray(p_, float) * kg for p_, kg in hpts) / mt_h
    head_ref = rigid("HEAD", list(foot), cm)
    nm_h = node(cm)
    mass_el(nm_h, mt_h)
    for d_ in (1, 2, 3):
        add_spring("MH", d_, MASS_K, head_ref[0], nm_h)''')
rep('''    btags = []
    for p_, kg in bpts:
        n_ = node(p_)
        btags.append(n_)
        mass_el(n_, kg)''', '    btags = []')
rep('''    box_ref = rigid("BOX", btags, bc)''', '''    box_ref = rigid("BOX", btags, bc)
    nm_b = node(bc)
    mass_el(nm_b, BOX_KG)
    for d_ in (1, 2, 3):
        add_spring("MB", d_, MASS_K, box_ref[0], nm_b)''')
rep('''            r1, _ = rigid(f"EQ{k}", ids, c)
            mass_el(r1, kg)''', '''            r1, _ = rigid(f"EQ{k}", ids, c)
            mass_el(r1, kg)
            eq_list.append((kg, c, [int(i_) for i_ in ids], r1))''')
rep('''    L_nodes, L_extra, L_bc = [], [], []
''', '''    L_nodes, L_extra, L_bc = [], [], []
    eq_list = []
''')
# more modes
rep('f.write("*STEP\\n*FREQUENCY, SOLVER=SPOOLES\\n12, 1.0\\n*NODE FILE\\nU\\n*END STEP\\n")',
    'f.write(f"*STEP\\n*FREQUENCY, SOLVER=SPOOLES\\n{NMODES}, 1.0\\n*NODE FILE\\nU\\n*END STEP\\n")')
# mass bookkeeping for the modal participation
rep('''    def mass_el(n, kg):
        nonlocal el\n''', '''    mass_list = []

    def mass_el(n, kg):
        nonlocal el
        mass_list.append((int(n), float(kg)))\n''')
rep('return dict(head_ref=head_ref,', 'return dict(eq_members=[(kg, c, members(ids)) for kg, c, ids, r1 in eq_list], eq_refs=[int(r1) for _, _, _, r1 in eq_list], mass_list=mass_list, mat_rho=[mt["rho"] for mt in mats], head_ref=head_ref,')
rep('for k, blk in enumerate(blocks[:12]):', 'for k, blk in enumerate(blocks[:NMODES]):')
rep('''    case = CASES[name]
    zb = P["bench_z"]
    t0 = time.time()\n''', '''    global SOFT_TOP, NO_PLATES
    case = CASES[name]
    SOFT_TOP, NO_PLATES = bool(case.get("soft_top")), bool(case.get("no_plates"))
    if SOFT_TOP:
        FIX.BENCH["top_t"] = 25.4          # a 1 in. top (the maple one is 1-3/4 in.); the underside rises, the surface stays
    zb = P["bench_z"]
    t0 = time.time()\n''')
rep('''        modes.append(md)
        print(f"  mode {k + 1}''', '''        md["modal"] = modal_data(m, blk, refs)
        modes.append(md)
        print(f"  mode {k + 1}''')
rep('def run_case(name,', MODAL_CODE + '\n\ndef run_case(name,')
open(dst, "w").write(t)
