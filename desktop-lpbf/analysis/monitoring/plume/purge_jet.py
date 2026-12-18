"""The LW purge's sheet at the cover slide (decisions.md item 16, 2026-12-05): the straight tube feeding a channel on the clip,
against the bent tube it replaces, a slit-fan tip on the straight tube (considered, not drawn), and the slot plume.md's CFD
modelled (issue #260; monitoring/plume.md section 1.2, monitoring/mechanics.md).

Run: /tmp/venv/bin/python desktop-lpbf/analysis/monitoring/plume/purge_jet.py
Writes desktop-lpbf/analysis/out/monitoring/purge/purge_jet.{json,md}.

Geometry comes from the model (cad/monitoring_parts.py: REPORT["LW"] and PURGE), so the numbers follow the drawing.

Method (an estimate, not a CFD run):
  * Each nozzle issues a thin sheet straight down (-z), parallel to the slide's face. Its distance from the slide's face and the
    clip's face is read off the model; the sheet is not deflected (no cross-flow: plume.md found ~0.015 m/s 1 mm off the slide
    with the purge off).
  * Velocity along the sheet: Bickley's laminar plane jet (Schlichting, Boundary-Layer Theory, ch. 9: u_c = 0.4543 (K^2/(nu s))^(1/3),
    volume flux q = 3.3019 (K nu s)^(1/3) per unit span, half-width 3.203 s^(2/3) (nu^2/K)^(1/3)), with K = U0^2 b the kinematic
    momentum flux per unit span and a virtual origin that makes q equal the nozzle's own flow. A turbulent plane jet (Rajaratnam,
    Turbulent Jets, 1976: u_c/U0 = 2.47 (x/b)^(-1/2), half-width 0.1 x, q/q0 = 0.44 (x/b)^(1/2)) is given beside it as the other
    bound, since the slit's exit Reynolds number (~400-1,300) sits between the two.
  * Span: the slit fan spreads at ±30 deg; the bent tube's flattened tip, the channel's slot and the CFD's slot issue a parallel
    sheet that widens only by the jet's own lateral spread (taken as 0.25 per unit length each side, a 3-D wall jet's rate;
    generous to the narrow ones). Momentum per unit span falls as the span grows.
  * Jet-gas fraction: the nozzle's flow over the sheet's flow at that point (q0 L0 / (q L)); the rest is chamber gas the sheet
    has pulled in, which carries condensate. The sheet's own gas is clean (from the loop after its HEPA filter, plume.md 4.5).
  * Coverage: the sheet's span over the opening's chord at that height (the clip's Ø27 opening).
Not modelled: the clip's top edge and the opening's 0.5 mm step (the sheet passes 1.05 mm in front of the clip's face), the
wall jet the sheet may become if it attaches to the clip, the chamber flow, temperature (mechanics.md: warm the purge).
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "cad"))
OUT = ROOT / "analysis" / "out" / "monitoring" / "purge"

NU_AR = 1.40e-5          # argon, 25 C, 1 atm (m^2/s); 1.7e-5 at 60 C
RHO_AR = 1.62            # kg/m^3, 25 C


def bickley(U0, b, L0, x, fan_half_deg=None, spread=0.25):
    """laminar plane jet, quasi-local in its span: centreline speed (m/s), half-thickness (mm), span (mm), jet-gas fraction"""
    b_m, x_m = b * 1e-3, max(x, 1e-6) * 1e-3
    L = L0 + 2 * x * (math.tan(math.radians(fan_half_deg)) if fan_half_deg is not None else spread)
    K0 = U0 * U0 * b_m                              # per unit span at the exit
    K = K0 * L0 / L                                 # spread over the span
    q0 = U0 * b_m
    s0 = (q0 / 3.3019) ** 3 / (K0 * NU_AR)          # virtual origin: q(s0) = the nozzle's own flow
    s = s0 + x_m
    uc = 0.4543 * (K * K / (NU_AR * s)) ** (1 / 3)
    q = 3.3019 * (K * NU_AR * s) ** (1 / 3)
    half = 3.203 * s ** (2 / 3) * (NU_AR ** 2 / K) ** (1 / 3) * 1e3
    return dict(u=uc, half_mm=half, span_mm=L, jet_frac=min(1.0, q0 * L0 / (q * L)))


def turbulent(U0, b, L0, x, fan_half_deg=None, spread=0.25):
    L = L0 + 2 * x * (math.tan(math.radians(fan_half_deg)) if fan_half_deg is not None else spread)
    xb = max(x / b, 6.0)
    uc = min(U0, 2.47 * U0 / math.sqrt(xb)) * math.sqrt(L0 / L)      # momentum per span diluted by the fan
    q_ratio = max(1.0, 0.44 * math.sqrt(xb))
    return dict(u=uc, half_mm=0.1 * x, span_mm=L, jet_frac=min(1.0, L0 / (L * q_ratio) if fan_half_deg is not None else 1 / q_ratio))


def chord(d, dz):
    r = d / 2
    return 2 * math.sqrt(max(0.0, r * r - dz * dz))


def against_chamber_flow(rows):
    """The purge against the chamber's own gas flow (gas-flow.md), from plume.md's CFD (analysis/out/monitoring/plume/particles.json):
    gas-flow.md's recommended layout at 200 + 40 L/min with the LW purge off (p200) and on through the slot the drawn channel now
    matches (p200_lw1, p200_lw3). Its numbers are read here, not re-computed. Also each nozzle's momentum flux (rho Q U0) at its exit,
    which is what could disturb the chamber's flow."""
    src = ROOT / "analysis" / "out" / "monitoring" / "plume" / "particles.json"
    cfd = json.loads(src.read_text())
    cases = []
    for key in ("p200", "p200_lw1", "p200_lw3"):
        c = cfd[key]
        bed = c["bed"]
        cases.append(dict(case=key, lw_purge_lpm=c["lw_purge_lpm"], bed_lpm=c["q_lpm"], upper_lpm=c["upper_lpm"], iterations=c["iterations"],
                          z1=round(bed["z1_d75"]["mean"], 3), z3=round(bed["z3_d75"]["mean"], 3), z3_min=round(bed["z3_d75"]["min"], 3),
                          z3_max=round(bed["z3_d75"]["max"], 3), z10=round(bed["z10_d75"]["mean"], 3),
                          under_laser_slide=round(c["window_z121"]["mean_speed"], 3),
                          at_lw_slide=round(c["gas_at_windows"]["LW"]["mean_speed"], 3)))
    off = cases[0]
    for c in cases:
        for k in ("z1", "z3", "z10", "under_laser_slide"):
            c[f"{k}_vs_off_pct"] = round(100.0 * (c[k] / off[k] - 1.0), 2)
    mom = []
    for r in rows:
        Q = r["Q_lpm"] / 60000.0
        mom.append(dict(Q_lpm=r["Q_lpm"], nozzle=r["nozzle"], U0=r["U0"], momentum_flux_mN=round(1000.0 * RHO_AR * Q * r["U0"], 4)))
    return dict(source=str(src.relative_to(ROOT)), cases=cases, momentum=mom,
                share_of_chamber_flow_pct=[round(100.0 * q / (200.0 + 40.0), 2) for q in (1.0, 3.0)])


def main():
    import lpbf_low
    import monitoring_parts as MPp
    lpbf_low.build(module="M50", monitoring=True)
    lw = MPp.REPORT["LW"]
    pt = lw["purge_tube"]
    op = pt["opening"]
    zc, d = op["centre_yz"][1], op["d"]
    z_top, z_bot = zc + d / 2, zc - d / 2
    x_slide = pt["slide_face_x"]
    pg = MPp.PURGE
    r_o, r_i = pg["od"] / 2, pg["od"] / 2 - pg["wall"]          # 1/8 in. x 0.028 in. tube
    # drawn (2026-12-05): the straight tube's open end feeds the channel on the clip, which ends in a slot just above the opening
    chn = pt["channel"]
    new = dict(name="straight tube into the clip's channel (drawn)", b=chn["x"][1] - chn["x"][0], L0=chn["y"][1] - chn["y"][0], fan=None,
               z_exit=chn["exit_z"], x_sheet=(chn["x"][0] + chn["x"][1]) / 2,
               note=f"the tube's open end in the channel's plenum (z {chn['plenum_z'][0]:.0f}-{chn['plenum_z'][1]:.0f}); a "
                    f"{chn['x'][1] - chn['x'][0]:.1f} x {chn['y'][1] - chn['y'][0]:.0f} mm channel down the clip's face to a slot at z "
                    f"{chn['exit_z']:.2f}, 1 mm above the opening")
    # considered first and not drawn: the straight tube's tip welded shut, a 0.3 mm slit sawn across +-30 deg of its underside,
    # 1.05 mm in front of the clip; its fan starts at the tube's underside, 25 mm above the opening
    slit = dict(name="straight tube, slit fan (not drawn)", b=0.3, L0=r_i * math.radians(60.0), fan=30.0, z_exit=pt["axis_yz"][1] - r_o,
                x_sheet=pt["clip_face_x"] + 1.2,
                note="0.3 mm slit across ±30 deg of the bore, 1.05 mm in front of the clip, at the tube's underside; rejected: its sheet "
                     "reaches the slide mostly as chamber gas it has pulled in")
    # the bent tube (as drawn until 2026-12-05): tip flattened to 6 x 1.2 (outside) at x -137.0, 0.5 mm over the clip's top;
    # inside a 1/8 in. x 0.028 in. tube flattened that far leaves a slot about half the bore's perimeter wide and ~0.3 mm open
    old = dict(name="bent tube, flattened tip (old)", b=0.3, L0=math.pi * r_i, fan=None, z_exit=pt["clip_top_z"] + 0.5, x_sheet=-137.0,
               note="flattened 1/8 in. x 0.028 in. tube: slot ~2.75 x 0.3 mm inside, 0.5 mm over the clip's top, 0.4 mm in front of its face")
    cfd = dict(name="CFD's slot (plume.md 1.2)", b=1.5, L0=22.0, fan=None, z_exit=z_top, x_sheet=x_slide + 0.75,
               note="1.5 x 22 mm slot in the recess's top face, next to the slide, blowing down across it")
    rows = []
    for Q_lpm in (1.0, 3.0):
        Q = Q_lpm / 60000.0
        for nz in (old, slit, new, cfd):
            A = nz["b"] * nz["L0"] * 1e-6
            U0 = Q / A
            Re = U0 * nz["b"] * 1e-3 / NU_AR
            out = dict(Q_lpm=Q_lpm, nozzle=nz["name"], exit_mm2=round(A * 1e6, 3), U0=round(U0, 2), Re_exit=round(Re),
                       dp_exit_Pa=round(0.5 * RHO_AR * U0 * U0), z_exit=round(nz["z_exit"], 2),
                       sheet_off_slide_mm=round(nz["x_sheet"] - x_slide, 2),
                       sheet_off_clip_mm=round(nz["x_sheet"] - pt["clip_face_x"], 2), at={})
            for where, z in (("opening top", z_top), ("slide centre", zc), ("opening bottom", z_bot)):
                x = nz["z_exit"] - z
                lam = bickley(U0, nz["b"], nz["L0"], x, nz["fan"])
                tur = turbulent(U0, nz["b"], nz["L0"], x, nz["fan"])
                ch = chord(d, (z - zc) if where != "opening top" else d / 2 - 1.0)   # 1 mm inside the top edge
                cov = min(1.0, lam["span_mm"] / ch) if ch > 0 else 1.0
                out["at"][where] = dict(z=round(z, 2), drop_mm=round(x, 1), u_lam=round(lam["u"], 2), u_turb=round(tur["u"], 2),
                                        half_thick_lam_mm=round(lam["half_mm"], 2), span_mm=round(lam["span_mm"], 1),
                                        chord_mm=round(ch, 1), coverage=round(cov, 2), jet_gas_lam=round(lam["jet_frac"], 2),
                                        jet_gas_turb=round(tur["jet_frac"], 2))
            rows.append(out)
    OUT.mkdir(parents=True, exist_ok=True)
    meta = dict(opening=dict(centre_z=zc, d=d, top_z=round(z_top, 2), bottom_z=round(z_bot, 2)), slide_face_x=x_slide,
                clip_face_x=pt["clip_face_x"], tube_axis_yz=pt["axis_yz"], nu_argon=NU_AR,
                nozzles={k["name"]: k["note"] for k in (old, slit, new, cfd)},
                cfd_reference="plume.md 1.2: gas 1 mm off the slide 0.22 m/s at 1 L/min, 0.82 m/s at 3 L/min; condensate in front of the slide "
                              "13x lower at 1 L/min, 45x at 3 L/min")
    flow = against_chamber_flow(rows)
    (OUT / "purge_jet.json").write_text(json.dumps(dict(meta=meta, rows=rows, chamber_flow=flow), indent=1))
    L = ["# LW purge: the straight tube's channel against the bent tube, a slit fan and the CFD's slot", "",
         "Generated by `analysis/monitoring/plume/purge_jet.py` (decisions.md item 16, 2026-12-05). An estimate from plane-jet theory "
         "(laminar Bickley jet, turbulent plane jet beside it), not a CFD run; the method and its limits are in the script's docstring.", "",
         f"Opening: the clip's Ø{d:.0f} at z {zc:.1f} (top {z_top:.1f}, bottom {z_bot:.1f}); slide face x {x_slide}, clip face x "
         f"{pt['clip_face_x']}; tube axis y {pt['axis_yz'][0]}, z {pt['axis_yz'][1]}.", "",
         "| Flow | Nozzle | Exit (mm², m/s, Re) | Sheet off the slide / clip (mm) | Where | Drop from the exit (mm) | Speed, laminar / turbulent (m/s) | "
         "Half-thickness (mm) | Span / chord (mm) | Coverage | Jet gas, laminar / turbulent |",
         "|---:|---|---|---|---|---:|---|---:|---|---:|---|"]
    for r in rows:
        for where, a in r["at"].items():
            L.append(f"| {r['Q_lpm']:g} L/min | {r['nozzle']} | {r['exit_mm2']}, {r['U0']}, {r['Re_exit']} | {r['sheet_off_slide_mm']} / "
                     f"{r['sheet_off_clip_mm']} | {where} | {a['drop_mm']} | {a['u_lam']} / {a['u_turb']} | {a['half_thick_lam_mm']} | "
                     f"{a['span_mm']} / {a['chord_mm']} | {a['coverage']:.0%} | {a['jet_gas_lam']:.0%} / {a['jet_gas_turb']:.0%} |")
    L += ["", "Nozzles:", ""] + [f"- **{k}**: {v}" for k, v in meta["nozzles"].items()] + ["", f"CFD reference: {meta['cfd_reference']}.", ""]
    # the purge against the chamber's gas flow (gas-flow.md), from plume.md's CFD with and without the slot purge
    c0, c1, c3 = flow["cases"]
    m = {(x["Q_lpm"], x["nozzle"]): x["momentum_flux_mN"] for x in flow["momentum"]}
    L += ["## Against the chamber's gas flow (gas-flow.md)", "",
          "The aim is unchanged: like the bent tube, the drawn channel blows down across the slide, parallel to its face. Where it "
          "blows from is now, within a millimetre, the slot plume.md's CFD modelled (1.5 x 22 mm there, 1.5 x 23 mm drawn), and that "
          "CFD ran it inside gas-flow.md's recommended layout "
          f"({c0['bed_lpm']:g} + {c0['upper_lpm']:g} L/min, screens in both slots), with the purge off and on "
          f"(`{flow['source']}`; read here, not re-computed):", "",
          "| CFD case | LW purge | Over the Ø75 plate at 1 / 3 / 10 mm (m/s) | At 3 mm, min–max | Under the laser's slide, z 121 (m/s) | At the LW slide (m/s) |",
          "|---|---:|---|---|---:|---:|"]
    for c in flow["cases"]:
        L.append(f"| `{c['case']}` ({c['iterations']:g} iterations) | {c['lw_purge_lpm']:g} L/min | {c['z1']} / {c['z3']} / {c['z10']} "
                 f"({c['z1_vs_off_pct']:+.1f} / {c['z3_vs_off_pct']:+.1f} / {c['z10_vs_off_pct']:+.1f} %) | {c['z3_min']}–{c['z3_max']} | "
                 f"{c['under_laser_slide']} ({c['under_laser_slide_vs_off_pct']:+.0f} %) | {c['at_lw_slide']} |")
    ratio = m[(3.0, old["name"])] / m[(3.0, new["name"])]
    L += ["",
          f"- **Over the plate, which is what gas-flow.md is about, the purge changes nothing:** within {max(abs(c[k]) for c in (c1, c3) for k in ('z1_vs_off_pct', 'z3_vs_off_pct', 'z10_vs_off_pct')):.1f} % "
          "at 1, 3 and 10 mm, inside the 0.5 % the probe over the plate held over each case's last iterations (plume.md §1.1).",
          f"- **Under the laser's cover slide** the slow region moves {c1['under_laser_slide_vs_off_pct']:+.0f} % at 1 L/min and "
          f"{c3['under_laser_slide_vs_off_pct']:+.0f} % at 3 L/min: not monotonic in the purge, so it is the upper vortex wandering "
          "(gas-flow.md: ±25 % over a run's last iterations, §0.7; read it as ±20 % between re-runs, §8), not the purge.",
          f"- **The flow is {flow['share_of_chamber_flow_pct'][0]}–{flow['share_of_chamber_flow_pct'][1]} % of the chamber's 240 L/min**, "
          "taken from the loop after its HEPA filter (plume.md §4.5), so the blower (G4) and the outlet are sized as they were.",
          f"- **Momentum at the exit:** the drawn channel puts out {m[(1.0, new['name'])]:.3g} and {m[(3.0, new['name'])]:.3g} mN at 1 and 3 L/min, the CFD's "
          f"slot {m[(1.0, cfd['name'])]:.3g} and {m[(3.0, cfd['name'])]:.3g} mN; the bent tube's flattened tip put out {m[(1.0, old['name'])]:.3g} and "
          f"{m[(3.0, old['name'])]:.3g} mN, {ratio:.0f}x the channel's. So the change, if anything, disturbs the chamber less.",
          ""]
    (OUT / "purge_jet.md").write_text("\n".join(L))
    for r in rows:
        a = r["at"]
        print(f"{r['Q_lpm']:g} L/min {r['nozzle'][:34]:34s} U0 {r['U0']:6.2f} Re {r['Re_exit']:5d} | top u {a['opening top']['u_lam']:.2f}/"
              f"{a['opening top']['u_turb']:.2f} cov {a['opening top']['coverage']:.0%} jet {a['opening top']['jet_gas_lam']:.0%} | centre u "
              f"{a['slide centre']['u_lam']:.2f}/{a['slide centre']['u_turb']:.2f} cov {a['slide centre']['coverage']:.0%} jet "
              f"{a['slide centre']['jet_gas_lam']:.0%} | bottom u {a['opening bottom']['u_lam']:.2f} cov {a['opening bottom']['coverage']:.0%}")


if __name__ == "__main__":
    main()
