# Independent quasi-static check of where a slow laser-side ramp can turn the gate on,
# if both dark 6N137 outputs conduct in an unspecified V_CC band. Data: UCC27517 SLUSAY4D
# (VON 3.70-4.65 V over temp, VOFF 3.45-4.35, VIN_H <= 2.4 typ 2.2, VIN_L >= 1.0 typ 1.2).
import itertools, json
def run(d, von, voff, vih, vil, band, vth_q2=1.2, kin=0.958):
    out = {"up": [], "down": []}
    for direction in ("up", "down"):
        n = 4000
        seq = [13.0 * i / n for i in range(n + 1)]
        if direction == "down":
            seq = seq[::-1]
        inp_hi = False; inn_hi = True; uv = True
        if direction == "down":
            uv = False; inp_hi = False; inn_hi = True
        for v12 in seq:
            v5 = min(5.0, max(0.0, v12 - d))
            cond = band[0] <= v5 < band[1]
            # U21 conducting -> NARM low -> Q2 off -> ARM_L follows V5 via R33
            if cond:
                armL = kin * v5
            else:
                armL = kin * v5 if v5 < vth_q2 else 0.05
            ngate = 0.3 if cond else v5 + 0.06
            # UVLO with hysteresis
            if uv and v12 >= von: uv = False
            if (not uv) and v12 < voff: uv = True
            # input hysteresis
            if inp_hi: inp_hi = armL > vil
            else: inp_hi = armL > vih
            if inn_hi: inn_hi = ngate > vil
            else: inn_hi = ngate > vih
            on = (not uv) and inp_hi and (not inn_hi)
            if on:
                out[direction].append((round(v12, 3), round(v5, 3)))
    return out
res = {}
for band_name, band in (("below_2V7", (0.0, 2.7)), ("gap_3V6_4V5", (3.6, 4.5))):
    rows = []
    for d, (von, voff), (vih, vil) in itertools.product((1.0, 1.7, 2.0), ((3.70, 3.45), (4.20, 3.90), (4.65, 4.35)),
                                                        ((1.6, 1.0), (2.2, 1.2), (2.4, 1.2))):
        o = run(d, von, voff, vih, vil, band)
        w = {}
        for k in ("up", "down"):
            if o[k]:
                v5s = [p[1] for p in o[k]]
                w[k] = (min(v5s), max(v5s))
            else:
                w[k] = None
        stall2 = any(abs(p[1] - 2.0) < 0.05 for k in o for p in o[k])
        stall25 = any(abs(p[1] - 2.5) < 0.05 for k in o for p in o[k])
        stall4 = any(abs(p[1] - 4.0) < 0.05 for k in o for p in o[k])
        rows.append(dict(d=d, von=von, voff=voff, vih=vih, vil=vil, win_up=w["up"], win_down=w["down"],
                         gate_at_stall_2V0=stall2, gate_at_stall_2V5=stall25, gate_at_stall_4V0=stall4))
    res[band_name] = rows
for b, rows in res.items():
    n = len(rows); g = sum(1 for r in rows if r["win_up"] or r["win_down"])
    print(f"{b}: corners with a gate window {g}/{n}; window contains V5=2.0 V: {sum(r['gate_at_stall_2V0'] for r in rows)}; "
          f"2.5 V: {sum(r['gate_at_stall_2V5'] for r in rows)}; 4.0 V: {sum(r['gate_at_stall_4V0'] for r in rows)}")
    for r in rows:
        if r["vih"] == 2.2 and r["von"] == 4.20:
            print("   typ UCC, dropout", r["d"], "up", r["win_up"], "down", r["win_down"])
json.dump(res, open("/tmp/pass3/d/windows.json", "w"), indent=1)
