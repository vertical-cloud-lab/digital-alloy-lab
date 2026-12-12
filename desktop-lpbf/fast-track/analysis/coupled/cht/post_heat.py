"""Numbers from a heated gas case (gas_case.py): heat the bed gives the gas, its film coefficients, the shear on the
powder (Pa), the gas under the cover slide, the outlet's temperature and the chamber walls' temperatures.

The model is half the chamber (symmetry at x = 0), so areas and heat flows are doubled for the whole bed.
Regions on the floor (mm, gcfd's frame: plate center at the origin, flow along +y):
  plate  |x| <= 56, |y| <= 25.5          build  the three 104 x 13 bars
  block  the well block's top under the jet: |x| <= 68, |y| <= 45.5, outside the plate
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import foam_io as fio  # noqa: E402
import gas_case as GC  # noqa: E402

BARS = ((-52.0, 52.0, -22.5, -9.5), (-52.0, 52.0, -6.5, 6.5), (-52.0, 52.0, 9.5, 22.5))
TAU_LO, TAU_HI = 0.0525, 0.1179     # 63 um pick-up band (pareto gas-cfd: Shao & Lu 2000 via analysis/out/cfd/ft1t3.json)


def read_cells(case, t):
    C = None
    txt = (t / "C").read_text()
    m = re.search(r"internalField\s+nonuniform\s+List<vector>\s*(\d+)\s*\(", txt)
    n = int(m.group(1))
    body = txt[m.end():]
    arr = np.array(re.findall(r"[-+0-9.eE]+", body[: body.find(")\n;")]), dtype=float)
    C = arr[: 3 * n].reshape(-1, 3)
    return C


def read_internal_scalar(path):
    txt = pathlib.Path(path).read_text()
    m = re.search(r"internalField\s+nonuniform\s+List<scalar>\s*(\d+)\s*\(", txt)
    if not m:
        v = float(re.search(r"internalField\s+uniform\s+([-+0-9.eE]+)", txt).group(1))
        return v
    n = int(m.group(1))
    body = txt[m.end():]
    return np.array(re.findall(r"[-+0-9.eE]+", body[: body.find(")")]), dtype=float)[:n]


def masks(x, y):
    plate = (np.abs(x) <= 56.0) & (np.abs(y) <= 25.5)
    build = np.zeros_like(plate)
    for x0, x1, y0, y1 in BARS:
        build |= (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1)
    block = (np.abs(x) <= GC.BED_X) & (np.abs(y) <= GC.BED_Y) & ~plate
    return plate, build, block


def wall_groups(o, tl, zt=148.0, near_mm=12.0):
    """The walls patch by face of the box (the lid z = zt, the x side, the nozzle side y-, the collector side y+): area
    (whole box, doubled), the heat into the gas (W), the wall's and the nearby gas's mean temperatures, and h."""
    Cw, Sw = fio.patch_geometry(o, "walls")
    Aw = np.linalg.norm(Sw, axis=1)
    q = fio.read_patch_scalar(tl / ("wallHeatFluxMean" if (tl / "wallHeatFluxMean").exists() else "wallHeatFlux"), "walls")
    Tw = np.broadcast_to(fio.read_patch_scalar(tl / "T", "walls"), Aw.shape)
    c = Cw * 1e3
    xmax, ymax = c[:, 0].max(), np.abs(c[:, 1]).max()
    grp = {"lid": c[:, 2] > zt - 0.5, "x_side": (c[:, 0] > xmax - 0.5) & (c[:, 2] <= zt - 0.5),
           "y_noz": (c[:, 1] < -ymax + 0.5) & (c[:, 2] <= zt - 0.5), "y_col": (c[:, 1] > ymax - 0.5) & (c[:, 2] <= zt - 0.5)}
    C = read_cells(o, tl) * 1e3
    Tc = read_internal_scalar(tl / ("TMean" if (tl / "TMean").exists() else "T"))
    near = {"lid": C[:, 2] > zt - near_mm, "x_side": C[:, 0] > xmax - near_mm,
            "y_noz": C[:, 1] < -ymax + near_mm, "y_col": C[:, 1] > ymax - near_mm}
    res = {}
    for k, m in grp.items():
        if not m.any():
            continue
        A = 2 * Aw[m].sum()
        Q = 2 * float((np.broadcast_to(q, Aw.shape)[m] * Aw[m]).sum())
        T_wall = float((Tw[m] * Aw[m]).sum() / Aw[m].sum()) - 273.15
        T_gas = float(np.mean(Tc[near[k]])) - 273.15
        res[k] = dict(area_m2=round(A, 4), Q_into_gas_W=round(Q, 2), T_wall_C=round(T_wall, 2), T_gas_near_C=round(T_gas, 2),
                      h=round(-Q / (A * (T_gas - T_wall)), 2) if abs(T_gas - T_wall) > 0.5 else None)
    return res


def summarize(case, T_ref_C=None, slide_xy=(0.0, -6.5), slide_dz=15.0, zt=148.0):
    o = pathlib.Path(case)
    info = json.loads((o / "heat.json").read_text())
    fr = GC.floor_results(o)
    x, y, A, T, q, tau = fr["x"], fr["y"], fr["A"], fr["T"], fr["q"], fr["tau"]
    plate, build, block = masks(x, y)
    T_in = info["T_in"]
    T_ref = (T_ref_C + 273.15) if T_ref_C is not None else T_in
    out = dict(case=str(o), res=info["res"], ncells=info["ncells"], lpm=info["spec_lpm"], gravity=info["gravity"],
               T_in_C=round(T_in - 273.15, 2))
    for name, mk in (("plate", plate), ("block_top", block), ("build", build)):
        a = 2 * A[mk].sum()
        Q = 2 * (q[mk] * A[mk]).sum()
        Tw = (T[mk] * A[mk]).sum() / A[mk].sum()
        out[name] = dict(area_mm2=round(a * 1e6, 1), Q_W=round(float(Q), 3), T_wall_C=round(float(Tw) - 273.15, 2),
                         h_vs_inlet=round(float(Q / (a * (Tw - T_ref))), 3) if abs(Tw - T_ref) > 1 else None,
                         tau_mean_Pa=round(float((tau[mk] * A[mk]).sum() / A[mk].sum()), 4),
                         tau_max_Pa=round(float(tau[mk].max()), 4),
                         share_over_hi=round(float(A[mk][tau[mk] > TAU_HI].sum() / A[mk].sum()), 4),
                         share_over_lo=round(float(A[mk][tau[mk] > TAU_LO].sum() / A[mk].sum()), 4))
    tl = fio.latest_time(o)
    # walls: temperatures and heat out through them
    try:
        Twall = fio.read_patch_scalar(tl / "T", "walls")
        out["walls_T_C"] = dict(max=round(float(np.max(Twall)) - 273.15, 2), mean=round(float(np.mean(Twall)) - 273.15, 2))
    except Exception as e:  # noqa: BLE001
        out["walls_T_C"] = str(e)
    # gas: under the slide (a few mm under the roof over the window's center), at the outlet, and the box mean
    if (tl / "C").exists():
        C = read_cells(o, tl) * 1e3
        Tc = read_internal_scalar(tl / ("TMean" if (tl / "TMean").exists() else "T"))
        sx, sy = slide_xy
        near = (np.abs(C[:, 0] - sx) < 15) & (np.abs(C[:, 1] - sy) < 15) & (C[:, 2] > zt - slide_dz) & (C[:, 2] < zt)
        out["gas_under_slide_C"] = round(float(np.mean(Tc[near])) - 273.15, 2) if near.any() else None
        out["gas_box_mean_C"] = round(float(np.mean(Tc)) - 273.15, 2)
        hot = Tc > T_in + 5
        out["gas_over_inlet_plus5K_share"] = round(float(hot.mean()), 4)
    try:
        out["wall_groups"] = wall_groups(o, tl, zt)
    except Exception as e:  # noqa: BLE001
        out["wall_groups"] = repr(e)
    try:
        To = fio.read_patch_scalar(tl / "T", "outlet")
        out["outlet_T_C"] = round(float(np.mean(To)) - 273.15, 2)
    except Exception:  # noqa: BLE001
        pass
    return out


if __name__ == "__main__":
    for c in sys.argv[1:]:
        print(json.dumps(summarize(c), indent=1))
