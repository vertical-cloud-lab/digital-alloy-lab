"""Metrics for one gas purge case: post_gas.py <case dir> <task> <lpm> -> one JSON line on stdout (and <case>/metrics.json).
Mole fraction from mass fractions as analysis/cfd/post.py (x_o2). Box average = volume average of the mass fractions."""
import sys, json, pathlib, math
import numpy as np
case = pathlib.Path(sys.argv[1]); task = sys.argv[2]; lpm = float(sys.argv[3])

def series(path):
    rows = [ln.split() for ln in pathlib.Path(path).read_text().splitlines() if ln.strip() and not ln.startswith("#")]
    return np.array([[float(x.strip("()")) for x in r] for r in rows])
def fo(name, f):
    d = case / "postProcessing" / name; parts = []
    for td in sorted(d.iterdir(), key=lambda p: float(p.name)):
        if (td / f).exists(): parts.append(series(td / f))
    a = np.concatenate(parts); _, i = np.unique(a[:, 0], return_index=True); return a[i]
def xo2(yo2, yar):
    yn2 = np.clip(1 - yo2 - yar, 0, 1); n = yo2 / 31.9988 + yn2 / 28.0134 + yar / 39.948
    return yo2 / 31.9988 / n
def cross(t, y, lvl):
    b = np.where(y <= lvl)[0]
    if not len(b): return None
    i = b[0]
    if i == 0: return float(t[0])
    return float(t[i-1] + (y[i-1] - lvl) / (y[i-1] - y[i]) * (t[i] - t[i-1]))
S = {}
b = fo("boxAvg", "volFieldValue.dat"); S["box"] = (b[:, 0], xo2(b[:, 1], b[:, 3]) * 1e6)
e = fo("exhaust", "surfaceFieldValue.dat"); S["exhaust"] = (e[:, 0], xo2(e[:, 1], e[:, 3]) * 1e6)
s = fo("bedslab", "volFieldValue.dat"); S["bedslab"] = (s[:, 0], xo2(s[:, 1], s[:, 3]) * 1e6)
po, pa = fo("probes", "O2"), fo("probes", "Ar"); n = min(len(po), len(pa))
S["bed3mm"] = (po[:n, 0], xo2(po[:n, 1], pa[:n, 1]) * 1e6); S["bed1mm"] = (po[:n, 0], xo2(po[:n, 2], pa[:n, 2]) * 1e6)
S["slide"] = (po[:n, 0], xo2(po[:n, 3], pa[:n, 3]) * 1e6)
meta = json.loads((case / "case_meta.json").read_text())
res = dict(task=task, lpm=lpm, t_end_s=float(b[-1, 0]), gas_L=meta["geom"].get("gas_L"), series={})
for k, (t, y) in S.items():
    res[k] = {f"t{l}_s": cross(t, y, l) for l in (10000, 1000, 500, 100, 10)}
    res[k]["ppm_end"] = float(y[-1])
    # tail fit for levels not reached: exponential over the last 25 % of the run
    m = (t >= 0.75 * t[-1]) & (y > 0)
    if m.sum() > 5:
        r = -np.polyfit(t[m], np.log(y[m]), 1)[0]; res[k]["tail_k_per_s"] = float(r)
        for l in (1000, 100):
            if res[k][f"t{l}_s"] is None and r > 0:
                res[k][f"t{l}_s_extrap"] = float(t[-1] + math.log(y[-1] / l) / r)
    step = max(1, len(t) // 400); res["series"][k] = dict(t=[round(float(x), 2) for x in t[::step]], ppm=[float(f"{v:.5g}") for v in y[::step]])
t100 = res["box"]["t100_s"] or res["box"].get("t100_s_extrap")
res["argon_L_to_100ppm_box"] = None if t100 is None else lpm * t100 / 60.0
# where the O2 sits: fields at written times
try:
    import pyvista as pv
    r = pv.OpenFOAMReader(str(case / "case.foam")); r.cell_to_point_creation = False
    tv = [t for t in r.time_values if t > 0]
    ztop = meta["ports"]["vent_high"][5]; zlo = meta["geom"]["enclosure"][4]; zhi = meta["geom"]["enclosure"][5]
    out = []
    for t in tv:
        r.set_active_time_value(t); m = r.read()["internalMesh"]
        vol = np.asarray(m.compute_cell_sizes(length=False, area=False, volume=True).cell_data["Volume"])
        c = np.asarray(m.cell_centers().points) * 1000.0
        x = xo2(np.asarray(m.cell_data["O2"]), np.asarray(m.cell_data["Ar"])) * 1e6
        w = x * vol; tot = w.sum(); i = int(np.argmax(x))
        top = c[:, 2] > ztop
        cen = (c * w[:, None]).sum(0) / tot
        # share of the O2 in the 10 % most-O2-rich volume, and its centroid
        o = np.argsort(-x); cv = np.cumsum(vol[o]); sel = o[cv <= 0.1 * vol.sum()]
        c10 = (c[sel] * w[sel, None]).sum(0) / w[sel].sum()
        out.append(dict(t_s=float(t), box_ppm=float(tot / vol.sum()), max_ppm=float(x[i]), max_at_mm=[round(float(v), 1) for v in c[i]],
                        centroid_mm=[round(float(v), 1) for v in cen], top10pct_vol_centroid_mm=[round(float(v), 1) for v in c10],
                        share_of_O2_above_wallvent_top=float(w[top].sum() / tot), above_vent_vol_L=float(vol[top].sum() * 1000),
                        z_range_mm=[float(zlo), float(zhi), float(ztop)],
                        share_of_O2_in_top_10pct_volume=float(w[sel].sum() / tot)))
    res["o2_location_by_time"] = out
except Exception as ex:
    res["o2_location_error"] = repr(ex)
(case / "metrics.json").write_text(json.dumps(res))
print(json.dumps({k: v for k, v in res.items() if k not in ("series", "o2_location_by_time")}, default=float))
