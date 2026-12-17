"""(c) Return paths across the isolation barriers of the routed scan controller board (issue 551).

1. The capacitance across each barrier: the domains' copper edges facing each other across the 3.5 mm bands (all four
   layers, from fieldsolve2d per mm of barrier, times each barrier's length), plus the parts that bridge it (the
   B05xxS modules, the digital isolators, the optocouplers; data-sheet values).
2. The common-mode current a fast step between two domains drives through that capacitance (I = C dV/dt) for 1, 5 and
   10 kV/us, where it flows (which part, which plane, which chassis tie), and the parts' CMTI against the same steps.
3. The checks on the routed copper (from routed_geometry.py): no track, via or pour in a barrier band, no net in two
   domains, and the smallest copper gap across each barrier.

    /tmp/venv312/bin/python barrier.py     # out/barrier.json, img/barrier_cm_current.png (+ img/video/)
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

import fieldsolve2d as fs
import vizstyle as vz

HERE = pathlib.Path(__file__).resolve().parent
SC = HERE.parents[1]
OUT, IMG = HERE / "out", HERE / "img"
sys.path.insert(0, str(SC / "kicad"))
import design as D  # noqa: E402

LAYERS = ["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"]
STEPS = (1e9, 5e9, 10e9)            # V/s: 1, 5, 10 kV/us
# parts across each barrier: (ref, what, C_io in F, source, CMTI V/s or None, CMTI source)
BRIDGES = {
    "LOGIC|HEAD": [("PS1", "B0505S-1WR3 module", 20e-12, "data sheet, 20 pF typ", None, "n/a (power)"),
                   ("U31", "CA-IS3741 isolator", 1.5e-12, "est. (capacitive isolators 1-2 pF)", 150e9,
                    "data sheet, +-150 kV/us typ"),
                   ("U32", "CA-IS3721 isolator", 1.5e-12, "est. (capacitive isolators 1-2 pF)", 150e9,
                    "data sheet, +-150 kV/us typ")],
    "LOGIC|LASER": [("PS2", "B0512S-1WR3 module", 20e-12, "data sheet, 20 pF typ", None, "n/a (power)"),
                    ("U23", "CA-IS3742 isolator", 1.5e-12, "est. (capacitive isolators 1-2 pF)", 150e9,
                     "data sheet, +-150 kV/us typ"),
                    ("U20", "6N137 gate opto", 0.6e-12, "data sheet class, 0.6 pF typ", 5e9,
                     "data sheet: 5 kV/us min in Everlight's 2009 sheet, no minimum for the plain 6N137 in the 2013 "
                     "one (EL2611: 10 kV/us min)"),
                    ("U21", "6N137 arm opto", 0.6e-12, "data sheet class, 0.6 pF typ", 5e9,
                     "as U20")],
    "LOGIC|FIELD": [(f"U4{k}", "EL357N status opto", 0.6e-12, "data sheet class, ~0.5-1 pF", None,
                     "not specified (phototransistor)") for k in (1, 2, 3, 4)],
    "HEAD|LASER": [],
    "LASER|FIELD": [],
}
CHASSIS_TIES = {"LOGIC": "R37 0 ohm, GND to CHASSIS_E at MH3 by the 24 V entry (DC bond)",
                "HEAD": "C32 4.7 nF 1 kV || R23 1 M, GND_H to CHASSIS at MH2 by the DB-25",
                "LASER": "none on the board (GND_L reaches the laser through J3)",
                "FIELD": "none on the board (0V_F reaches the field supply through J4)"}


def edge_capacitance(gap, side=12.0, fine=0.01):
    """C between two domains' copper (all four layers, as one conductor per side) facing across a gap, per mm."""
    S = fs.Section(-side - gap / 2, side + gap / 2, -6.0, 7.5)
    s = fs.STACK
    Y = fs.stack_y(s)
    x0, x1 = -side - gap / 2, side + gap / 2
    S.add_diel(x0, x1, 0.0, Y["In2.Cu"][1], s["er_pp"])
    S.add_diel(x0, x1, Y["In2.Cu"][1], Y["In1.Cu"][0], s["er_core"])
    S.add_diel(x0, x1, Y["In1.Cu"][0], Y["F.Cu"][0], s["er_pp"])
    S.add_diel(x0, x1, Y["F.Cu"][0], Y["F.Cu"][1] + s["sm_sub"], s["er_sm"])
    S.add_diel(x0, x1, Y["B.Cu"][0] - s["sm_sub"], Y["B.Cu"][1], s["er_sm"])
    S.top_bc = "neumann"
    S.side_bc = "neumann"
    for lay in LAYERS:
        S.add_cond(f"A_{lay}", x0, -gap / 2, *Y[lay])
        S.add_cond(f"B_{lay}", gap / 2, x1, *Y[lay])
    S.grid(fine=fine, coarse=0.25)
    C = S.capacitance()
    # each side's four layers are one conductor (pours stitched to the plane): C_AB = -(sum of the A-B block)
    names = [c[0] for c in S.cond]
    ia = [i for i, nm in enumerate(names) if nm.startswith("A_")]
    ib = [i for i, nm in enumerate(names) if nm.startswith("B_")]
    CAB = -C[np.ix_(ia, ib)].sum()
    return CAB * 1e9                                 # pF/mm (C is F/m -> pF/mm: x 1e12 / 1e3)


def barrier_lengths():
    """Length of each barrier band, mm (the horizontal band split at the vertical ones)."""
    hw = D.BAR_HW
    B1, B2, B3 = D.BAR_X["B1"], D.BAR_X["B2"], D.BAR_X["B3"]
    v = D.BOARD_H - (D.BAR_H + hw)
    return {"LOGIC|HEAD": B1 - hw, "LOGIC|LASER": (B2 - hw) - (B1 + hw), "LOGIC|FIELD": (B3 - hw) - (B2 + hw) + v,
            "HEAD|LASER": v, "LASER|FIELD": v}


def domain_to_box(dom, B=None):
    """A domain's copper to the box: the board's planes over the floor (8 mm) and under the lid (~40 mm), parallel
    plate, pF (estimate; fringing adds ~20-50 %)."""
    e = json.load(open(SC / "enclosure" / "out" / "enclosure.json"))
    gb = e["board"]["bottom_z"] - e["wall_mm"]["floor"]
    gt = e["thermal"]["lid_underside_z"] - e["board"]["top_z"]
    area = sum((x1 - x0) * (y1 - y0) for (x0, y0, x1, y1) in D.DOMAINS[dom]["rects"]) if isinstance(
        D.DOMAINS[dom], dict) else sum((x1 - x0) * (y1 - y0) for (x0, y0, x1, y1) in D.DOMAINS[dom][1])
    return area, fs.EPS0 * area * 1e-6 * (1 / (gb * 1e-3) + 1 / (gt * 1e-3)) * 1e12


def main():
    geo = json.load(open(OUT / "routed_geometry.json"))
    gaps = geo["domain_min_gaps"]
    c_mm = edge_capacitance(3.5)
    lens = barrier_lengths()
    res = {}
    for bar, L in lens.items():
        parts = BRIDGES[bar]
        c_edge = c_mm * L * 1e-12
        items = [dict(ref=r, what=w, C_pF=c * 1e12, C_source=src, CMTI_kV_per_us=None if m is None else m / 1e9,
                      CMTI_source=ms) for (r, w, c, src, m, ms) in parts]
        items.append(dict(ref="planes", what=f"copper edges facing across the band, {L:.0f} mm x {c_mm * 1e3:.1f} fF/mm",
                          C_pF=c_edge * 1e12, C_source="simulated (fieldsolve2d)", CMTI_kV_per_us=None,
                          CMTI_source=""))
        Ct = sum(i["C_pF"] for i in items) * 1e-12
        for i in items:
            i["share"] = i["C_pF"] * 1e-12 / Ct
        cur = {f"{s / 1e9:.0f} kV/us": dict(I_total_mA=Ct * s * 1e3,
                                             by_part_mA={i["ref"]: i["C_pF"] * 1e-12 * s * 1e3 for i in items})
               for s in STEPS}
        weak = [i for i in items if i["CMTI_kV_per_us"] is not None]
        mg = gaps.get(bar, {})
        res[bar] = dict(length_mm=L, C_total_pF=Ct * 1e12, bridges=items, currents=cur,
                        lowest_CMTI_kV_per_us=min((i["CMTI_kV_per_us"] for i in weak), default=None),
                        min_copper_gap_mm=mg.get("min_same_layer_mm"), closest_across_layers=mg.get(
                            "closest_across_layers"))
    # a fast step arriving on a cable's ground wire (laser supply, SSR): the share of it that lands across the barrier
    # to LOGIC (and so across the isolators) is the capacitive divider C_bar / (C_bar + C_box + C_Y), for edges fast
    # against the cable's inductance with these capacitances (estimate)
    ydiv = {}
    for dom, cy, cy_what in (("HEAD", 4.7e3, "C32 4.7 nF to CHASSIS (fitted)"), ("LASER", 0.0, "none"),
                             ("FIELD", 0.0, "none")):
        area, cbox = domain_to_box(dom)
        cbar = res[f"LOGIC|{dom}"]["C_total_pF"]
        k_now = cbar / (cbar + cbox + cy)
        k_y = cbar / (cbar + cbox + 4.7e3)
        ydiv[dom] = dict(plane_area_mm2=area, C_to_box_pF=cbox, C_to_LOGIC_pF=cbar, chassis_capacitor=cy_what,
                         share_of_step_across_barrier=k_now, share_with_4n7_to_chassis=k_y,
                         barrier_dVdt_for_5kV_per_us_step_kV_per_us=5 * k_now,
                         with_4n7_kV_per_us=5 * k_y)
    for dom, r in ydiv.items():
        print(f"{dom:6s} C_bar {r['C_to_LOGIC_pF']:5.1f} pF, C_box {r['C_to_box_pF']:4.1f} pF, Y {r['chassis_capacitor']}: "
              f"share {r['share_of_step_across_barrier'] * 100:5.1f} % (with 4.7 nF: "
              f"{r['share_with_4n7_to_chassis'] * 100:4.2f} %)")
    intr = [r for r in geo["band_intrusions"] if not r["pads_in_band"]]
    out = dict(label="C_io and CMTI: data sheet or estimate as marked; plane-edge capacitance simulated "
                     "(fieldsolve2d); gaps measured on the routed board",
               edge_C_fF_per_mm=c_mm * 1e3, barriers=res, chassis_ties=CHASSIS_TIES, step_division=ydiv,
               checks=dict(nets_in_two_domains=geo["nets_spilling_into_another_domain"],
                           copper_in_bands_not_pads=intr,
                           pads_in_bands=[(r["net"], r["layer"], r["band"], r["pads_in_band"])
                                          for r in geo["band_intrusions"] if r["pads_in_band"]]))
    (OUT / "barrier.json").write_text(json.dumps(out, indent=1))
    print(f"edge capacitance across a 3.5 mm band, 4 layers: {c_mm * 1e3:.2f} fF/mm (simulated)")
    for bar, r in res.items():
        print(f"{bar:12s} L {r['length_mm']:5.1f} mm, C {r['C_total_pF']:6.2f} pF, I at 5 kV/us "
              f"{r['currents']['5 kV/us']['I_total_mA']:6.1f} mA, lowest CMTI {r['lowest_CMTI_kV_per_us']}, "
              f"min gap {r['min_copper_gap_mm']}")
        for i in r["bridges"]:
            print(f"     {i['ref']:7s} {i['C_pF']:6.2f} pF ({i['share'] * 100:4.1f} %)")
    print("copper in bands (not pads):", intr)
    plot(out)


def plot(out):
    """One series: the common-mode current each barrier passes at 5 kV/us, labeled with what carries it."""
    bars = [b for b in out["barriers"] if out["barriers"][b]["C_total_pF"] > 0]
    bars.sort(key=lambda b: out["barriers"][b]["C_total_pF"])
    for video in (False, True):
        fsz = 24 if video else 9
        fig = vz.figure(video, w=7.8, h=3.6)
        ax = fig.add_axes([0.17, 0.15, 0.36, 0.66] if video else [0.17, 0.17, 0.38, 0.62])
        y = np.arange(len(bars))
        vals = [out["barriers"][b]["currents"]["5 kV/us"]["I_total_mA"] for b in bars]
        ax.barh(y, vals, color=vz.SERIES[0], height=0.5)
        for i, b in enumerate(bars):
            r = out["barriers"][b]
            mod = sum(x["C_pF"] for x in r["bridges"] if x["ref"].startswith("PS"))
            iso = sum(x["C_pF"] for x in r["bridges"] if x["ref"].startswith("U"))
            pl = sum(x["C_pF"] for x in r["bridges"] if x["ref"] == "planes")
            parts = ([f"module {mod:.0f} pF"] if mod else []) + ([f"isolators {iso:.1f} pF"] if iso else []) + \
                [f"planes {pl:.1f} pF"]
            ax.text(vals[i] + max(vals) * 0.03, i, f"{vals[i]:.0f} mA", va="bottom", color=vz.INK, fontsize=fsz,
                    clip_on=False)
            ax.text(vals[i] + max(vals) * 0.03, i, ", ".join(parts), va="top", color=vz.INK2, fontsize=fsz,
                    clip_on=False)
        ax.set_yticks(y)
        ax.set_yticklabels(bars)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="y", visible=False)
        ax.set_axisbelow(True)
        ax.set_xlim(0, max(vals) * 1.05)
        ax.set_xlabel("Current through the barrier at 5 kV/us, mA")
        fig.text(0.02, 0.93, "Common-mode current across each isolation barrier", fontsize=fsz + (4 if video else 3),
                 color=vz.INK)
        fig.text(0.02, 0.87 if video else 0.875, "C from data sheets (module, isolators) and the field solver "
                 "(copper edges); I = C dV/dt", fontsize=fsz, color=vz.INK2)
        vz.save(fig, IMG, "barrier_cm_current", video)


if __name__ == "__main__":
    main()
