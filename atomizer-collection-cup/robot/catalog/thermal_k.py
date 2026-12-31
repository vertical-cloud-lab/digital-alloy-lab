"""Thermal check of the all-catalog cup with the folder's own FEA (analysis/thermal.py: CalculiX, axisymmetric; the
charge lands at t = 0; the pile radiates to the walls through Monte-Carlo view factors; an hour is simulated).

    python robot/catalog/thermal_k.py              # every K case, THERMAL_JOBS at a time (default 3)
    python robot/catalog/thermal_k.py K_shot_100   # one case
    python robot/catalog/thermal_k.py summary      # tables and plots from the results already run

Design "K", as modeled (sizes from params_k.py and cad_k.py's profiles, the same numbers as the CAD):
- the machine's cone outlet flange and the KF joint: the folder's joint_regions() (centering ring with its contact
  layers, the KF O-ring, the argon gap); the clamp left out, as in the folder's models;
- the P109688 adapter (304) from the vendor's drawing: KF-50 flange, 2 in tube, cone, 3 in tube and ferrule;
- the upper gasket between the adapter's and the spool's faces, 1.6 mm (the bead not drawn): FKM 5044K57 (74.17 ID,
  so a 0.64 mm pocket between the faces inside it, open to the bore) or PTFE 43315K57 (72.90 ID, flush with the bore);
- the 3 x 4 in spool (304), the lower gasket (PTFE or FKM; an FKM one's pocket is packed with the charge) and the
  4322K224 cap (304); the tri-clamps
  are left out, as the folder's B' leaves out its tri-clamp: a clamp would carry heat round the gasket between the
  two flanges, so the gasket's own temperature is bracketed by theirs either way;
- optionally B''s catch puck (304, 70 across, a height of 12 or 25 mm here, on a 0.5 mm contact layer) and liner
  (2-3/4 in x 0.065 304, standing on the puck, 1.5 mm of argon to the spool's wall);
- the charge: shot (the folder's C63000 pile: 60 % dense, 1050 C, 70 % liquid), or a full crucible of powder at
  400 C (bronze: the folder's POWDER; aluminum: ALPOWDER, 55 % dense), or powder with shot on top.
Seal limits as the folder's: FKM 200 C continuous / 250 short; PTFE 260 / 300.
"""

import json
import math
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROBOT = HERE.parent
ROOT = ROBOT.parent
for p_ in (ROOT, ROOT / "analysis", ROOT / "cad", ROBOT, HERE):
    sys.path.insert(0, str(p_))
import numpy as np  # noqa: E402
from shapely.geometry import Polygon, box  # noqa: E402

import axifea as F  # noqa: E402
import params as P  # noqa: E402
import params_k as K  # noqa: E402
import thermal as T  # noqa: E402

OUT = HERE / "out" / "thermal"
T.OUT = OUT
_cards = T.material_cards
AL_POWDER_FRAC = K.PACKING[0]
T_POWDER = 400.0


def material_cards(names, pile_k=5.0, ring_contact_h=1000.0, puck_contact_h=500.0):
    out = [_cards(names, pile_k=pile_k, ring_contact_h=ring_contact_h, puck_contact_h=puck_contact_h)]

    def add(name, Ts, k, cp, rho):
        out.append(f"*MATERIAL, NAME={name}\n*CONDUCTIVITY\n")
        out.extend(f"{kk:.5g}, {tt}\n" for kk, tt in zip(k, Ts))
        out.append(f"*DENSITY\n{rho * F.KG_M3:.5e}\n*SPECIFIC HEAT\n")
        out.extend(f"{cc * F.J_PER_KGK:.5e}, {tt}\n" for cc, tt in zip(cp, Ts))
    if "PTFE" in names:
        add("PTFE", [20, 600], [0.25, 0.25], [1050, 1050], 2200)
    if "ALPOWDER" in names:          # ~50-100 um Al in argon, as poured: gas-dominated like the folder's bronze powder
        add("ALPOWDER", [20, 300, 600], [0.25, 0.30, 0.36], [900, 1000, 1080], 2700 * AL_POWDER_FRAC)
    return "".join(out)


T.material_cards = material_cards


def design_K(mass_g, top="FKM", bot="PTFE", puck_h=0.0, liner=False, pile_mat="PILE", pile_T=None,
             powder_g=0.0, powder_mat="POWDER"):
    """mass_g of pile_mat at pile_T (default: shot at 1050 C) on the cap (or the puck). powder_g > 0: that much
    powder_mat at T_POWDER underneath it, filling the bore (a run that made powder, then shot before the stop).

    What lands first fills the floor: without a liner it runs round the puck (a 1.45 mm ring of the bore) and,
    with an FKM lower gasket, into the 0.64 mm pocket inside the gasket's bore. Both are modeled full (packed
    shot or powder, conservative for the gasket); left as argon, their nodes carry no heat capacity next to the
    1050 C pile and CalculiX diverges in the first increment. The upper FKM gasket's pocket is left open, as
    part of the cavity: the pile's radiation reaches the gasket's own inner face."""
    import cad_k as CK
    regs = T.joint_regions()
    rbt = K.SPOOL["bore"] / 2
    T0 = pile_T if pile_T is not None else T.T_SHOT
    regs.append(F.Region("vessel_upper", "S304", CK.adapter_profile(), 1.2))
    regs.append(F.Region("spool", "S304", CK.spool_profile(), 1.2))
    regs.append(F.Region("cap", "S304", CK.cap_profile(), 1.2))
    pockets = {}
    for name, mat, z_top in (("gasket_top", top, K.Z_FA), ("gasket_bot", bot, K.Z_SPOOL_BOT)):
        g = K.GASKETS[mat]
        regs.append(F.Region(name, mat, CK.gasket_profile(z_top, mat), 0.4))
        if g["id"] / 2 > rbt + 0.05:     # FKM: a pocket inside its bore, between the faces
            pockets[name] = T.rect(rbt, g["id"] / 2, z_top - K.TC_GAP, z_top)
    floor = K.Z_CAP_FACE
    zz = floor
    solids = []
    if puck_h > 0:
        Rk = K.PUCK["d"] / 2
        contact = T.rect(0, Rk, floor, floor + 0.5)
        pk = CK.puck_profile(puck_h, floor + 0.5)
        regs.append(F.Region("puck_contact", "CONTACT_PUCK", contact, 0.5))
        regs.append(F.Region("puck", "S304", pk, 2.0))
        solids = [Polygon(contact), Polygon(pk)]
        if liner:                         # the liner stands on the puck and keeps the charge off the ring round it
            gap = box(0, floor, rbt, floor + 0.5 + puck_h).difference(solids[1]).difference(solids[0])
            gap = max(getattr(gap, "geoms", [gap]), key=lambda q: q.area)
            regs.append(F.Region("puck_gap", "GAP15", [tuple(c) for c in list(gap.exterior.coords)[:-1]], 0.5))
            zz = floor + 0.5 + puck_h
    r_pile = rbt
    if liner:
        lo, li = K.LINER["od"] / 2, K.LINER["od"] / 2 - K.LINER["wall"]
        top_l = K.Z_SPOOL_TOP - K.LINER["gap_top"]
        regs.append(F.Region("liner_contact", "CONTACT_PUCK", T.rect(li, lo, zz, zz + 0.5), 0.4))
        regs.append(F.Region("liner", "S304", T.rect(li, lo, zz + 0.5, top_l), 1.0))
        regs.append(F.Region("liner_gap", "GAP15", T.rect(lo, rbt, zz, top_l), 0.6))
        r_pile = li

    def bulk(mat):                        # kg/m3 as packed
        return 2700.0 * AL_POWDER_FRAC if mat == "ALPOWDER" else P.SHOT["rho"] * T.PILE_FRAC

    def layer(name, mat, mass, z0, t_init):
        """mass (g) of mat, packed, from z0 up; on the floor without a liner it also fills round the puck."""
        vol = mass * 1e-3 / bulk(mat) * 1e9                               # mm3
        if solids and not liner and z0 == floor:
            def shape(z1):
                g_ = box(0, z0, r_pile, z1)
                for s_ in solids:
                    g_ = g_.difference(s_)
                return g_
            lo_, hi_ = z0, z0 + 400.0
            for _ in range(60):
                mid = (lo_ + hi_) / 2
                g_ = shape(mid)
                v = sum(2 * math.pi * q.centroid.x * q.area for q in getattr(g_, "geoms", [g_]))
                lo_, hi_ = (mid, hi_) if v < vol else (lo_, mid)
            g_ = shape(hi_)
            g_ = max(getattr(g_, "geoms", [g_]), key=lambda q: q.area)
            pts, z1 = [tuple(c) for c in list(g_.exterior.coords)[:-1]], hi_
        else:
            z1 = z0 + vol / (math.pi * r_pile ** 2)
            pts = T.rect(0, r_pile, z0, z1)
        regs.append(F.Region(name, mat, pts, 1.5 if z1 - z0 < 30 else 2.5, init_T=t_init))
        return z1

    first = (powder_mat, T_POWDER) if powder_g > 0 else (pile_mat, T0)
    open_pockets = []
    for name, pts in pockets.items():
        if name == "gasket_bot" and not liner:      # the charge packs into it
            regs.append(F.Region(name + "_pocket", first[0], pts, 0.3, init_T=first[1]))
        elif name == "gasket_bot":                  # closed off behind the liner's foot: argon
            regs.append(F.Region(name + "_pocket", "GAP15", pts, 0.3))
        else:                                       # open to the bore: part of the cavity, its faces see the pile
            open_pockets.append(Polygon(pts))
    if powder_g > 0:
        zz = layer("powder", powder_mat, powder_g, zz, T_POWDER)
    z_pile0 = zz
    zz = layer("pile", pile_mat, mass_g, zz, T0)
    info = dict(pile_top=zz, pile_r=r_pile, pile_h=zz - z_pile0)
    inner = CK.adapter_profile()
    (r_c, z_c), (r_n, z_n) = inner[-3], inner[-2]
    cavity = Polygon([(0, K.Z_CAP_BOT), (rbt + 0.01, K.Z_CAP_BOT), (rbt + 0.01, z_c), (r_n + 0.01, z_n)]
                     + T.joint_cavity_pts(r_n))
    for q in open_pockets:
        cavity = cavity.union(q.buffer(0.01, join_style=2))
    probes = {"TC_top": (K.CONE["neck_od"] / 2, K.Z_KF_FACE - 10.0),
              "TC_bottom": (K.SPOOL["od"] / 2, K.Z_SPOOL_BOT + 15.0),
              "flange_rim": (P.JOINT.flange_od / 2, -K.G - 1.0),
              "bottom_centre": (0.0, K.Z_CAP_BOT),
              "upper_flange_od": (K.TC.flange_od / 2, K.Z_SPOOL_TOP - 1.0),
              "lower_flange_od": (K.TC.flange_od / 2, K.Z_SPOOL_BOT + 1.0),
              "cap_rim": (K.TC.flange_od / 2, K.Z_CAP_FACE - 1.0),
              "spool_mid": (K.SPOOL["od"] / 2, (K.Z_SPOOL_TOP + K.Z_SPOOL_BOT) / 2)}
    return regs, cavity, probes, info


T.DESIGNS["K"] = design_K
T.SEAL_SETS["K"] = ["oring", "gasket_top", "gasket_bot"]

AL, CU = K.CHARGE_G["Al"], K.CHARGE_G["bronze"]
CASES = {
    # a full crucible of powder at 400 C, the bare pot (the only way a full crucible fits)
    "K_Al_full": ("K", round(AL), {"pile_mat": "ALPOWDER", "pile_T": T_POWDER}),
    "K_Cu_full": ("K", round(CU), {"pile_mat": "POWDER", "pile_T": T_POWDER}),
    # shot (C63000, 1050 C) on the bare cap, the lower gasket PTFE
    "K_shot_25": ("K", 25, {}), "K_shot_50": ("K", 50, {}), "K_shot_100": ("K", 100, {}),
    "K_shot_200": ("K", 200, {}),
    # the lower gasket FKM instead
    "K_shot_50_fkm": ("K", 50, {"bot": "FKM"}), "K_shot_100_fkm": ("K", 100, {"bot": "FKM"}),
    # a puck, and a puck with a liner
    "K_shot_100_puck12": ("K", 100, {"puck_h": 12.0}), "K_shot_200_puck12": ("K", 200, {"puck_h": 12.0}),
    "K_shot_200_puck25_liner": ("K", 200, {"puck_h": 25.0, "liner": True}),
    # a run that made powder and then shot before the stop: the shot lands on the powder, near the upper gasket
    "K_Cu_full_shot100": ("K", 100, {"powder_g": round(CU) - 100, "powder_mat": "POWDER"}),
    "K_Al_full_shot100": ("K", 100, {"powder_g": round(AL) - 100, "powder_mat": "ALPOWDER"}),
    # the pile conducting less (2 W/m K): the bottom gasket sees a hotter contact
    "K_shot_100_k2": ("K", 100, {}, {"pile_k": 2.0}),
    # the liner alone, standing on the cap: 1.5 mm of argon between the charge and the lower gasket's bore
    "K_shot_100_liner": ("K", 100, {"liner": True}), "K_shot_200_liner": ("K", 200, {"liner": True}),
    # a 12 mm puck under the liner: between the bare pot's volume and B''s 25 mm puck
    "K_shot_100_puck12_liner": ("K", 100, {"puck_h": 12.0, "liner": True}),
    "K_shot_200_puck12_liner": ("K", 200, {"puck_h": 12.0, "liner": True}),
}


def _one(name):
    try:
        return name, T.run_case(name, CASES[name])
    except Exception as ex:  # noqa: BLE001
        return name, repr(ex)[:600]


def first_above(series, limit):
    t, v = np.array(series["t"]), np.array(series["T"])
    k = np.where(v >= limit)[0]
    return round(float(t[k[0]]), 1) if len(k) else None


def _nodes(inp):
    """Node coordinates (r, z) from a deck's first *NODE block."""
    out, on = {}, False
    for ln in Path(inp).read_text().splitlines():
        if ln.startswith("*"):
            if on:
                break
            u = ln.upper().replace(" ", "")
            on = (u == "*NODE" or u.startswith("*NODE,")) and "PRINT" not in u and "FILE" not in u
            continue
        if on:
            a = ln.split(",")
            out[int(a[0])] = (float(a[1]), float(a[2]))
    return out


def gasket_depth(name, setname, kind):
    """How far into a gasket the heat gets: for its continuous and short limits and 400 C (PTFE starts to decompose,
    FKM well before): the deepest point (mm from the gasket's inner edge) that passed it, and the first time
    (s) its middle (the mid-radius of its face, where the bead seals) passed its continuous limit; the peak there."""
    d = OUT / name
    if not (d / "pass2.dat").exists():
        return None
    xy = _nodes(d / "pass2.inp")
    blocks = F.read_dat_blocks(d / "pass2.dat")
    key = next((k for k in blocks if k[1] == setname), None)
    if key is None:
        return None
    g = K.GASKETS[kind]
    r_in, r_mid = g["id"] / 2, (g["id"] + g["od"]) / 4
    lims = dict(cont=g["limit"][0], short=g["limit"][1], decomp=400.0)
    depth = {k: 0.0 for k in lims}
    t_mid, mid_pk, mid_t = None, 0.0, None
    for t, vals in blocks[key]:
        mid = [v[0] for n, v in vals.items() if abs(xy[n][0] - r_mid) < 0.9]
        if mid:
            m_ = max(mid)
            if m_ > mid_pk:
                mid_pk, mid_t = m_, t
            if t_mid is None and m_ >= lims["cont"]:
                t_mid = t
        for k, lim in lims.items():
            hot = [xy[n][0] - r_in for n, v in vals.items() if v[0] >= lim]
            if hot:
                depth[k] = max(depth[k], max(hot))
    width = g["od"] / 2 - r_in
    return dict(depth_mm={k: round(v, 1) for k, v in depth.items()}, width_mm=round(width, 2),
                mid_peak=round(mid_pk, 1), mid_peak_t=mid_t, mid_first_limit_s=t_mid)


def summary():
    rows = {}
    for name in CASES:
        f = OUT / name / "result.json"
        if not f.exists():
            continue
        r = json.loads(f.read_text())
        pk, se = r["peaks"], r["series"]
        bot_mat = CASES[name][2].get("bot", "PTFE")
        lim = K.GASKETS[bot_mat]["limit"][0]
        row = dict(kf_oring=pk.get("N_ORING", {}).get("T_max"), top_gasket=pk.get("N_GASKET_TOP", {}).get("T_max"),
                   bot_gasket=pk.get("N_GASKET_BOT", {}).get("T_max"),
                   bot_gasket_t=pk.get("N_GASKET_BOT", {}).get("t_at_max_s"),
                   bot_gasket_mat=bot_mat, bot_limit=lim,
                   bot_first_limit_s=first_above(se["N_GASKET_BOT"], lim) if "N_GASKET_BOT" in se else None,
                   bot_first_150_s=first_above(se["N_GASKET_BOT"], 150.0) if "N_GASKET_BOT" in se else None,
                   tc_top=pk.get("TC_TOP", {}).get("T_max"), tc_bottom=pk.get("TC_BOTTOM", {}).get("T_max"),
                   tc_bottom_60s=pk.get("TC_BOTTOM", {}).get("T_at_60s"),
                   tc_bottom_300s=pk.get("TC_BOTTOM", {}).get("T_at_300s"),
                   tc_bottom_1h=pk.get("TC_BOTTOM", {}).get("T_at_3600s"),
                   bottom_centre=pk.get("BOTTOM_CENTRE", {}).get("T_max"),
                   lower_flange=pk.get("LOWER_FLANGE_OD", {}).get("T_max"),
                   upper_flange=pk.get("UPPER_FLANGE_OD", {}).get("T_max"),
                   pile_h_mm=r["pile_h_mm"], pile_top_below_joint=r["pile_top_mm_below_joint"], runtime_s=r["runtime_s"])
        if "TC_BOTTOM" in se:
            row["tc_bottom_first_100_s"] = first_above(se["TC_BOTTOM"], 100.0)
            row["tc_bottom_first_150_s"] = first_above(se["TC_BOTTOM"], 150.0)
        row["bot_depth"] = gasket_depth(name, "N_GASKET_BOT", bot_mat)
        row["top_depth"] = gasket_depth(name, "N_GASKET_TOP", CASES[name][2].get("top", "FKM"))
        rows[name] = row
    (OUT / "summary.json").write_text(json.dumps(rows, indent=1) + "\n")
    f = lambda x: "–" if x is None else f"{x:.0f}"     # noqa: E731
    L = ["# All-catalog cup: thermal FEA", "",
         "Written by `robot/catalog/thermal_k.py` with `analysis/thermal.py` (CalculiX, axisymmetric, the charge "
         "landing at t = 0, an hour simulated). Shot: C63000 at 1050 °C. Powder: 400 °C. Peak temperatures, °C; "
         "times in s after the charge lands.", "",
         "| Case | Pile (mm tall) | KF O-ring | Upper gasket (FKM) | Lower gasket: hottest point [at s] | "
         "its limit first passed at s | mid-face peak | mm in from its bore past: limit, 400 °C | "
         "TC bottom: peak, at 60 s, at 5 min, at 1 h | TC top | Cap center |",
         "|---|---:|---:|---:|---:|---:|---:|---|---|---:|---:|"]
    for n, r in rows.items():
        bd = r.get("bot_depth") or {}
        dd = bd.get("depth_mm", {})
        L.append(f"| {n} | {r['pile_h_mm']} | {f(r['kf_oring'])} | {f(r['top_gasket'])} | {f(r['bot_gasket'])} "
                 f"{r['bot_gasket_mat']} [{f(r['bot_gasket_t'])}] | {f(r['bot_first_limit_s'])} ({r['bot_limit']} °C) | "
                 f"{f(bd.get('mid_peak'))} | {dd.get('cont', '–')}, {dd.get('decomp', '–')} of {bd.get('width_mm', '–')} | "
                 f"{f(r['tc_bottom'])}, {f(r['tc_bottom_60s'])}, {f(r['tc_bottom_300s'])}, {f(r['tc_bottom_1h'])} | "
                 f"{f(r['tc_top'])} | {f(r['bottom_centre'])} |")
    L += ["", "Limits: FKM 200 °C continuous, 250 °C short; PTFE 260 / 300 °C. Mid-face: the gasket's mid-radius, "
          "where its bead seals. Fields: each case's `field.png`.", ""]
    (OUT / "summary.md").write_text("\n".join(L))
    print("\n".join(L))


def main(argv):
    if argv[:1] == ["summary"]:
        summary()
        return
    names = [a for a in argv if a in CASES] or list(CASES)
    OUT.mkdir(parents=True, exist_ok=True)
    from multiprocessing import Pool
    with Pool(int(os.environ.get("THERMAL_JOBS", "3"))) as pool:
        for name, res in pool.imap_unordered(_one, names):
            if isinstance(res, dict):
                print(time.strftime("%H:%M:%S"), name, {k: v["T_max"] for k, v in res["peaks"].items() if "T_max" in v},
                      flush=True)
            else:
                print(time.strftime("%H:%M:%S"), "FAILED", name, res, flush=True)
    summary()


if __name__ == "__main__":
    main(sys.argv[1:])
