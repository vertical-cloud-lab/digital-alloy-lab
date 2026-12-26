#!/usr/bin/env python3
"""Round 6 fresh board review, "the rest of the semiconductors": makers' package dimensions (typed in below from the
data sheet drawings named in SOURCES, mm) against the pads on the board (read from the board dump).

For each part: toe = how far the pad reaches past the lead tip, heel = how far the pad reaches inward past the inner
end of the lead's foot, side = pad width minus lead width, per side. Each is given as worst case .. best case over the
maker's tolerance. A negative number means the lead can overhang the pad.

usage: python3 -I package_vs_pads.py <board dump json> <out json>
"""
import json
import sys

# maker dimensions: span = overall tip-to-tip across the lead rows (min, max); foot = flat foot length (min, max);
# lead_w = lead width (min, max); pitch; body = (across the leads, along the leads) max; height max
PK = {
    "SMA (MDD SS210, SMAJ12A/15A)": dict(refs=["D1", "D10", "D11"], span=(4.70, 5.30), foot=(0.75, 1.55),
                                          lead_w=(1.30, 1.70), body=(4.50, 2.80), height=2.45),
    "SMB (Diodes SMBJ58A)": dict(refs=["D2"], span=(5.00, 5.59), foot=(0.76, 1.52), lead_w=(1.96, 2.21),
                                 body=(4.57, 3.94), height=2.50),
    "SOD-123 (JSCJ B5819W)": dict(refs=["D3"], span=(3.55, 3.85), foot=(0.25, 0.45), lead_w=(0.45, 0.65),
                                  body=(2.80, 1.70), height=1.25),
    "SOD-123 (Semtech 1N4148W)": dict(refs=["D51", "D52", "D53", "D54"], span=(3.55, 3.85), foot=(0.425, 0.625),
                                      lead_w=(0.50, 0.60), body=(2.70, 1.65), height=1.15,
                                      note="flat leads; foot = span/2 - body/2, not dimensioned by the maker"),
    "0603 LED (KENTO KT-0603G/R/Y)": dict(refs=["D4", "D7", "D8", "D41", "D42", "D43", "D60", "D61", "D62", "D5",
                                                 "D9", "D6"], span=(1.50, 1.70), foot=(0.41, 0.41),
                                          lead_w=(0.80, 0.80), body=(1.60, 0.80), height=0.60,
                                          note="span = body length 1.6 +/- 0.1; foot = bottom terminal 0.41"),
    "SOT-23 (ProTek PSM712)": dict(refs=["D20", "D21", "D22", "D23", "D25"], span=(2.10, 2.50), foot=(0.45, 0.60),
                                   lead_w=(0.37, 0.50), pitch=0.95, body=(1.40, 3.04), height=1.11),
    "SOT-23 (JSCJ 2N7002)": dict(refs=["Q1"], span=(2.25, 2.55), foot=(0.30, 0.50), lead_w=(0.30, 0.50), pitch=0.95,
                                 body=(1.40, 3.00), height=1.15),
    "SOT-23 DBZ (TI REF3025)": dict(refs=["U25"], span=(2.10, 2.64), foot=(0.20, 0.60), lead_w=(0.30, 0.50),
                                    pitch=0.95, body=(1.40, 3.04), height=1.12),
    "SOT-23-5 DBV (TI UCC27517, 1G08, 1G02)": dict(refs=["U27", "U11", "U13", "U54", "U50"], span=(2.60, 3.00),
                                                   foot=(0.30, 0.60), lead_w=(0.30, 0.50), pitch=0.95,
                                                   body=(1.75, 3.05), height=1.45),
    "SOT-23-6 DBV (TI 1G11, 1G175)": dict(refs=["U55", "U57", "U56"], span=(2.60, 3.00), foot=(0.30, 0.60),
                                          lead_w=(0.25, 0.50), pitch=0.95, body=(1.75, 3.05), height=1.45),
    "VSSOP-8 DGK (TI DAC8551)": dict(refs=["U24"], span=(4.75, 5.05), foot=(0.40, 0.70), lead_w=(0.25, 0.38),
                                     pitch=0.65, body=(3.10, 3.10), height=1.10),
    "SOIC-8 D (TI OPA197)": dict(refs=["U26"], span=(5.80, 6.19), foot=(0.41, 1.27), lead_w=(0.31, 0.51), pitch=1.27,
                                 body=(3.98, 5.00), height=1.75),
    "NSOIC-8 (MaxLinear SP3485EN)": dict(refs=["U33", "U34", "U35", "U36", "U38"], span=(5.80, 6.20),
                                         foot=(0.40, 1.27), lead_w=(0.31, 0.51), pitch=1.27, body=(3.90, 4.90),
                                         height=1.75, note="E is 6.00 BSC in the drawing; 5.80..6.20 is JEDEC MS-012"),
    "VSSOP8 SOT765-1 (Nexperia 74LVC1G123DC)": dict(refs=["U10", "U12", "U51", "U52"], span=(3.00, 3.20),
                                                    foot=(0.15, 0.40), lead_w=(0.17, 0.27), pitch=0.50,
                                                    body=(2.40, 2.10), height=1.00),
    "VSSOP-8 DCU (TI SN74LVC3G14)": dict(refs=["U53"], span=(3.00, 3.20), foot=(0.20, 0.35), lead_w=(0.17, 0.25),
                                         pitch=0.50, body=(2.40, 2.10), height=0.90),
}
# one-sided packages: x of the body center = 0 in KiCad's footprint; leads toward -x, tab toward +x
ONE_SIDED = {
    "SOT-89 (UMW 78L05)": dict(ref="U22", body_w=(2.30, 2.60), lead_len=(0.90, 1.20), overall=(3.90, 4.35),
                               lead_w=(0.32, 0.58), pitch=1.50, height=1.60),
    "SOT-223 (AMS1117-3.3)": dict(ref="U30", overall=(6.71, 7.29), body_w=(3.30, 3.71), foot_min=0.31,
                                  lead_w=(0.64, 0.84), tab_w=(2.95, 3.15), pitch=2.29, height=1.80,
                                  note="the drawing gives only a minimum foot length (0.31), so the heel has no "
                                       "upper bound; the pad's inner edge is compared with the body edge instead"),
}


def rows(fp):
    """pads' extents along local x (the lead-span axis of every footprint used here), and pad size across it"""
    out = []
    for p in fp["pads"]:
        local_rot = (p["rot"] - fp["rot"]) % 180
        w, h = (p["w"], p["h"]) if abs(local_rot) < 1e-6 else (p["h"], p["w"])
        out.append(dict(num=p["num"], x0=p["lx"] - w / 2, x1=p["lx"] + w / 2, across=h, ly=p["ly"], shape=p["shape"],
                        prim=p.get("primitives")))
    return out


def main(dump, out):
    board = {f["ref"]: f for f in json.load(open(dump))["footprints"]}
    res = {}
    for name, k in PK.items():
        fp = board[k["refs"][0]]
        r = rows(fp)
        outer = max(max(abs(p["x0"]), abs(p["x1"])) for p in r)
        inner = min(min(abs(p["x0"]), abs(p["x1"])) for p in r)
        across = min(p["across"] for p in r)
        ys = sorted({round(p["ly"], 4) for p in r})
        pitch = min((b - a for a, b in zip(ys, ys[1:])), default=None)
        smin, smax = k["span"]
        fmin, fmax = k["foot"]
        toe = (outer - smax / 2, outer - smin / 2)
        heel = ((smin / 2 - fmax) - inner, (smax / 2 - fmin) - inner)
        side = ((across - k["lead_w"][1]) / 2, (across - k["lead_w"][0]) / 2)
        same = all(sorted((round(p["lx"], 4), round(p["ly"], 4), p["w"], p["h"]) for p in board[x]["pads"]) ==
                   sorted((round(p["lx"], 4), round(p["ly"], 4), p["w"], p["h"]) for p in fp["pads"])
                   for x in k["refs"])
        res[name] = dict(refs=k["refs"], footprint=fp["lib"], pad_outer=round(outer, 3), pad_inner=round(inner, 3),
                         pad_across=across, board_pitch=pitch, maker=k, toe=[round(v, 3) for v in toe],
                         heel=[round(v, 3) for v in heel], side=[round(v, 3) for v in side],
                         body_over_pad_inner=round(k["body"][0] / 2 - inner, 3), all_refs_same_pads=same)
    # SOT-89
    k = ONE_SIDED["SOT-89 (UMW 78L05)"]
    fp = board[k["ref"]]
    r = rows(fp)
    lead = [p for p in r if p["num"] in ("1", "3")]
    tab = [p for p in r if p["num"] == "2"][0]
    tab_x1 = tab["x1"]
    if tab["prim"]:
        anchor = (tab["x0"] + tab["x1"]) / 2
        tab_x1 = max(anchor + pt[0] for pr in tab["prim"] for pt in pr["pts"])
    tip = (-(k["body_w"][1] / 2 + k["lead_len"][1]), -(k["body_w"][0] / 2 + k["lead_len"][0]))   # farthest, nearest
    res["SOT-89 (UMW 78L05)"] = dict(
        refs=[k["ref"]], footprint=fp["lib"], lead_pad_x=[round(lead[0]["x0"], 3), round(lead[0]["x1"], 3)],
        tab_pad_x=[round(tab["x0"], 3), round(tab_x1, 3)], lead_pad_across=lead[0]["across"],
        maker=k, lead_tip_x=[round(v, 3) for v in tip],
        toe=[round(tip[0] - lead[0]["x0"], 3), round(tip[1] - lead[0]["x0"], 3)],
        lead_pad_inner_vs_body_edge=[round(-k["body_w"][1] / 2 - lead[0]["x1"], 3),
                                     round(-k["body_w"][0] / 2 - lead[0]["x1"], 3)],
        side=[round((lead[0]["across"] - k["lead_w"][1]) / 2, 3), round((lead[0]["across"] - k["lead_w"][0]) / 2, 3)],
        board_pitch=round(abs(lead[0]["ly"] - tab["ly"]), 3),
        tab_end_x_nominal=round(-(2.45 / 2 + 1.05) + 4.1, 3))
    # SOT-223
    k = ONE_SIDED["SOT-223 (AMS1117-3.3)"]
    fp = board[k["ref"]]
    r = rows(fp)
    lead = [p for p in r if p["x1"] < 0]
    tab = [p for p in r if p["x0"] > 0][0]
    omin, omax = k["overall"]
    res["SOT-223 (AMS1117-3.3)"] = dict(
        refs=[k["ref"]], footprint=fp["lib"], lead_pad_x=[round(lead[0]["x0"], 3), round(lead[0]["x1"], 3)],
        tab_pad_x=[round(tab["x0"], 3), round(tab["x1"], 3)], tab_pad_across=tab["across"],
        lead_pad_across=lead[0]["across"], maker=k,
        toe=[round(-lead[0]["x0"] - omax / 2, 3), round(-lead[0]["x0"] - omin / 2, 3)],
        heel_at_minimum_foot=round((omin / 2 - k["foot_min"]) + lead[0]["x1"], 3),
        pad_inner_edge_outside_body_edge=[round(-lead[0]["x1"] - k["body_w"][1] / 2, 3),
                                          round(-lead[0]["x1"] - k["body_w"][0] / 2, 3)],
        side=[round((lead[0]["across"] - k["lead_w"][1]) / 2, 3), round((lead[0]["across"] - k["lead_w"][0]) / 2, 3)],
        tab_side=[round((tab["across"] - k["tab_w"][1]) / 2, 3), round((tab["across"] - k["tab_w"][0]) / 2, 3)],
        board_pitch=round(sorted(p["ly"] for p in lead)[1] - sorted(p["ly"] for p in lead)[0], 3))
    json.dump(res, open(out, "w"), indent=1)
    for name, v in res.items():
        if "pad_outer" in v:
            print(f"{name:42s} {','.join(v['refs'])[:24]:24s} pads {v['pad_inner']:.3f}..{v['pad_outer']:.3f} x {v['pad_across']:.2f} "
                  f"toe {v['toe'][0]:+.3f}..{v['toe'][1]:+.3f} heel {v['heel'][0]:+.3f}..{v['heel'][1]:+.3f} "
                  f"side {v['side'][0]:+.3f}..{v['side'][1]:+.3f} pitch {v['board_pitch']} vs {v['maker'].get('pitch')} "
                  f"body past pad inner edge {v['body_over_pad_inner']:+.3f} same pads {v['all_refs_same_pads']}")
        else:
            print(name, json.dumps({a: b for a, b in v.items() if a != "maker"}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
