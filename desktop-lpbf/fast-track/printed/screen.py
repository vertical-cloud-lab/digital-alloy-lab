"""Screen every FT-1 made piece for 3D printing (PR 294, 2026-12-11).

For each fab piece that FT-1 uses (states S1, S2, FT-0, FT-1, FT-1T3 in ../fab/out/hours.csv): where it sits, what it
sees (heat, scattered 1070 nm light, Al powder, the sealed argon volume, the beam), what it must hold (load,
stiffness, fit, seal), and the verdict: keep metal, flat (cut or bent metal), or print (process and material).

The scattered-light column is computed here: the FT-1 model (cad/ft_model.py, T3 bed, hopper parked at x 76.5 while
lasing) is tessellated, and each face gets the Lambertian irradiance from the bed's reflected light (P_r = 280 W at
A 0.3, spread over the three blanks, laser on 83 % of a layer) plus the box's multi-bounce floor (fea_printed.py's
FLOOR_W_M2). No shadowing, so it is an upper bound on the first bounce. The Ø40 bed's sources are a Ø30 disc.

    /tmp/venv312/bin/python desktop-lpbf/fast-track/printed/screen.py

Writes out/screen.csv, out/screen.md and out/scatter_by_part.csv.
"""
from __future__ import annotations

import csv
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parent
sys.path.insert(0, str(FT / "cad"))
sys.path.insert(0, str(HERE))
OUT = HERE / "out"

FT1_STATES = ("S1", "S2", "FT-0", "FT-1", "FT-1T3")

# --------------------------------------------------------------------------------------------------------------------
# verdicts, one per FT-1 piece. zone: where it is; env: what decides it; verdict; how (process, material, changes)
# --------------------------------------------------------------------------------------------------------------------
KM, FL, PR, BY = "keep metal", "flat (metal)", "print", "buy"
V = {
    "MK-01": (FL, "deck inside the box", "carries the X-LSM150B (its mounting face sets the recoater's straightness), "
              "the block's standoffs and the overflow cups; 306 x 245, 0.07 m2 of surface in the argon; a printed "
              "plate this size warps and holds water",
              "waterjet or laser-cut 10 mm 6061, tap and counterbore by hand (the flat-parts request)"),
    "MK-02a": (KM, "window stack, beam enclosure", "window seat and O-ring seal; part of the Class 1 beam enclosure; "
               "a polished plate's specular return lands on the stack (process README: holder 36-39 %, clamp ring "
               "22-29 %, ring and flange 13-17 %, up to ~340 W)", "6061, black-anodized as the process README suggests"),
    "MK-02b": (KM, "window stack, beam enclosure", "closes the light path at the tube (2.1 mm beam margin); catches "
               "returns and ghosts", "6061"),
    "MK-02c": (KM, "window stack, inside the box", "takes 22-29 % of a polished plate's return (up to ~340 W, "
               "kW/cm2 at the 5 mm beam)", "6061, black-anodized"),
    "MK-02d": (KM, "cover-slide holder, inside the box", "takes 36-39 % of a polished plate's return; 2.2 mm from the "
               "beam's 2w envelope; fume and spatter", "6061, black-anodized"),
    "MK-02e": (KM, "cover-slide holder, inside the box", "as MK-02d", "6061, black-anodized"),
    "MK-03": (KM, "200 C well block", "200 C, H7 bore, heater holes", "6061"),
    "MK-03s": (KM, "under the 200 C block", "an M3 clamps the block down through each standoff: ~25 MPa at the hot "
               "end; a polymer above its Tg creeps and loosens", "Macor (or a bought ceramic spacer)"),
    "MK-04": (KM, "200 C heater plate", "200 C, cartridge bores, rod socket", "6061"),
    "MK-05": (KM, "substrate", "the alloy is melted onto it", "6061"),
    "MK-06a": (KM, "piston rod", "sliding O-ring seal, carries 2.5 W from the plate, straightness", "304 tube"),
    "MK-06c": (KM, "piston rod", "as MK-06a", "304 tube"),
    "MK-06d": (KM, "piston rod", "as MK-06a", "304 tube"),
    "MK-07": (KM, "rod gland under the box", "two O-ring glands on a sliding rod, rated for rough vacuum so it "
              "moves to FT-1V unchanged; printed FDM leaks, SLA outgasses in vacuum", "6061"),
    "MK-08a": (FL, "Ø40 hopper (powder)", "already bent 304 sheet; holds Al powder (conductive and grounded, "
               "NFPA 484)", "bent sheet as drawn"),
    "MK-08b": (FL, "Ø40 hopper (powder)", "as MK-08a", "bent sheet as drawn"),
    "MK-08c": (KM, "Ø40 cord clamp, on the hopper's bed-facing wall", "touches powder; holds the blade cord; faces "
               "the scan field", "6061 (or a bent 304 strip)"),
    "MK-08d": (FL, "Ø40 hopper arm", "FEA on the T3 pair (MK-28d/e, the same section): printed, the blade moves 8-104x as far "
               "as in 6061 for the same drag (Rigid 10K 8x, PPA-CF 18x, PC 38x, MJF PA12 104x) and the first mode "
               "falls from 78 Hz to 8-27 Hz; parked beside the bed, black printed grades average 76-100 C",
               "laser-cut 6061 (8 mm plate), or keep milled"),
    "MK-08e": (FL, "Ø40 carriage bracket", "as MK-08d: the 8 mm upright is the soft spot even in 6061",
               "laser-cut 6061 upright and foot, screwed, or keep milled"),
    "MK-09a": (FL, "scan-head flange plate (gantry)", "the gantry's first mode is 61.6 Hz against a 60 Hz minimum; "
               "the head weighs 5.8 kg; next to the beam's entrance", "waterjet 12 mm 6061 (the flat-parts request)"),
    "MK-09c": (KM, "gantry angle brackets", "joint stiffness sets the 61.6 Hz", "6061 angle"),
    "MK-09d": (FL, "gantry top flange", "as MK-09a", "waterjet 6061"),
    "MK-09e": (FL, "gantry gussets", "as MK-09a", "waterjet 6061"),
    "MK-09f": (FL, "gantry far-side plate", "as MK-09a", "waterjet 6061"),
    "MK-10a": (KM, "beam tube (interlocked guard)", "the beam enclosure; the slide's ghosts focus on its wall (44 "
               "kW/cm2 per watt of ghost); 9-10 % of a polished plate's return; carries the stray-beam thermostats",
               "6061 tube"),
    "MK-10c": (KM, "lens collar", "clamps the lens; ghosts at the lens's nose; beam enclosure", "6061"),
    "MK-11a": (KM, "Ø40 slot nozzle, on the 200 C block", "on the 200 C block 10 mm from the build area: scatter, "
               "spatter, plume; the slot's 4 mm sets the gas sheet", "6061 as drawn; or DMLS AlSi10Mg from a service, $60-82 and 7-17 business "
               "days (Craftcloud, 2026-12-11), leaving ~1 h of shop (face the base, ream, tap; estimate), but FT-0 "
               "needs it by working day 9: only the fastest offer, ordered on day 0, makes it"),
    "MK-11b": (KM, "Ø40 exhaust collector, on the 200 C block", "as MK-11a, and it swallows the fume and spatter",
               "6061 as drawn; or DMLS AlSi10Mg, as MK-11a"),
    "MK-12": (FL, "stage shield", "already bent 304; powder falls on it", "bent sheet as drawn"),
    "MK-15a": (FL, "piston-stage bracket plate (under the box)", "a 180 x 297 x 10 plate: as a flat part it is a cut "
               "profile; printed it is ~530 cm3 and 1-2 days", "waterjet 10 mm 6061"),
    "MK-15b": (KM, "piston-stage riser (under the box)", "FEA: printed plate and riser move 6-33 um under 10 N on the riser, "
               "against 0.8 um in 6061 (7.5-40x softer); the rod's O-ring friction (estimated 5-20 N) would move "
               "the plate by a fifth of a 30 um layer to more than one, and the screws' preload creeps out of a "
               "polymer", "6061 (or a stack of waterjet plates)"),
    "MK-15c": (KM, "rod-end block", "the acoustic-emission sensor needs a metal path; rod clamp square to 0.02 mm",
               "6061"),
    "MK-16": (FL, "Ø40 overflow cup", "hot powder and spatter from the recoater; Al powder (conductive)",
              "bent 304 or 6061 sheet"),
    "MK-17": (BY, "FT-0 rod collar", "bought", "bought collar"),
    "MK-17b": (PR, "FT-0 lead terminal bracket, under the box", "outside the box, holds the heater leads' terminal "
               "block; ~41-50 C beside the gland; light load; FT-0 only",
               "PC (or PETG), 3 walls, heat-set M3 inserts; in-house"),
    "MK-18a": (PR, "S1 guide-laser target stand", "S1 has only the guide laser (no full power, no box); holds the "
               "target plate at the focal plane to ~0.2 mm", "PETG or PC, in-house; a ribbed shell, not the solid "
               "block; label it 'guide laser only'"),
    "MK-18b": (KM, "S1 target plate", "the anodized target itself", "6061 sheet, black-anodized (laser-cut)"),
    "MK-19": (FL, "camera and light port rings, in the box walls", "window seat and seal in the enclosure wall; "
              "diffuse 1070 nm on the inner face; little to gain (4.7 h for 3)", "laser-cut 6061 ring and a flat "
              "gasket, or keep milled; SLA would work but adds the outgassing and laser-guard questions"),
    "MK-20a": (PR, "camera post foot, outside on the door", "outside the box; ~40 C; holds a 12 mm post (camera "
               "~0.2-0.3 kg); bonded with epoxy", "PC or PETG with an M6 heat-set insert (or a printed M6 boss "
               "and a bought insert); in-house"),
    "MK-20c": (PR, "Scheimpflug wedges (C-mount), outside", "outside the box, behind the lens; light load; needs to "
               "be opaque and hold 1.42 / 2.87 / 2.48 deg to +-0.2 deg (fab MK-20c)", "black PC or PETG on a 0.2 mm nozzle with the "
               "C-mount threads printed and chased, or SLA black resin; saves the lathe and the outside anodizing"),
    "MK-22a": (KM, "coaxial branch plate on the head", "the dichroic leaks some 1070 nm into this branch; alignment "
               "of the photodiode on the head", "6061 (Thorlabs cage parts bought)"),
    "MK-22b": (KM, "collimator clamp", "holds the 400 W collimator: pointing stability and heat", "6061"),
    "MK-24": (KM, "T3 200 C well block", "200 C, the bore by wire EDM", "6061"),
    "MK-24s": (KM, "under the T3 block", "as MK-03s", "Macor"),
    "MK-25": (KM, "T3 heater plate", "200 C", "6061"),
    "MK-26": (KM, "T3 substrates", "the alloy is melted onto them", "6061"),
    "MK-27a": (KM, "T3 slot nozzle, on the 200 C block", "FEA: a printed body's exit face, 10 mm from the near blank, reaches 131-187 C "
               "against 54 C in 6061 (150-222 C in the bounding case), and its lowest 2 mm about 74 C; spatter lands "
               "on that face, what it outgasses crosses the melt pool next, and FDM won't hold the 30 Ø1.5 holes", "6061 as drawn; or DMLS AlSi10Mg from a service, $60-84 and 7-17 business days (Craftcloud, 2026-12-11), "
               "well before the T3 bars in weeks 6-7, leaving ~1 h of shop (face the base that seals on the PEEK, ream "
               "the 30 holes, tap; estimate) instead of 7.0 h. Print an SLA or FDM copy for a cold-flow anemometer check"),
    "MK-27c": (KM, "T3 exhaust collector, on the 200 C block", "as MK-27a, and it takes the fume and spatter",
               "6061 as drawn; or DMLS AlSi10Mg, as MK-27a (8.1 h machined); a printed copy "
               "for the cold-flow check"),
    "MK-27b": (KM, "PEEK base plate under the nozzle", "already a polymer: 197-199 C on the block; a 2 mm "
               "printed plate is porous and not flat enough", "PEEK sheet, milled (or waterjet)"),
    "MK-27d": (KM, "PEEK base plate under the collector", "as MK-27b", "PEEK sheet"),
    "MK-27e": (BY, "screen pack", "woven wire cloth, cut by hand", "bought cloth"),
    "MK-27f": (BY, "deflector pin", "a dowel", "bought"),
    "MK-28a": (FL, "T3 hopper wall A (powder)", "bent 304; Al powder", "bent sheet as drawn"),
    "MK-28b": (FL, "T3 hopper wall B (powder)", "bent 304; Al powder", "bent sheet as drawn"),
    "MK-28c": (KM, "T3 cord clamp, 5.5 mm from the blanks' ends", "the brightest scatter of any recoater part (the "
               "first bounce at grazing range); touches powder; holds the blade cord", "6061 (or a bent 304 strip)"),
    "MK-28d": (FL, "T3 hopper arm", "FEA: printed, the blade moves 8-104x as far as in 6061 for the same drag, 12-157 "
               "um per newton against 1.5, and the first mode falls from 78 Hz to 8-27 Hz; black printed grades "
               "average 76-100 C parked beside the bed", "laser-cut 8 mm 6061, or keep milled"),
    "MK-28e": (FL, "T3 carriage bracket", "as MK-28d", "laser-cut 6061 upright and foot, or keep milled"),
    "MK-29a": (KM, "Ø25 sleeve in the 200 C well", "200 C, H7 fits both ways", "6061"),
    "MK-29b": (KM, "Ø25 substrates", "the alloy is melted onto them", "6061"),
    "MK-29c": (KM, "Ø25 heater plate", "200 C", "6061"),
    "MK-29d": (KM, "Ø40 hopper outlet inserts (powder)", "inside the hopper in the powder: conductive and grounded "
               "(NFPA 484); set the 30 mm dose width", "6061 (or bent 304)"),
    "MK-30": (FL, "T3 overflow cup", "hot powder and spatter; Al powder", "bent 304 or 6061 sheet"),
}


def scatter_by_part(bed="t3"):
    """max and area-weighted mean irradiance (W/m2) on each MK part's faces in FT-1, hopper parked"""
    import ft_model as M
    from fea_printed import FLOOR_W_M2, DUTY, LASER_W, lambert_flux, scatter_sources
    parts = M.build("FT-1", bed=bed)
    if bed == "t3":
        src = scatter_sources()
    else:
        rr, th = np.meshgrid(np.linspace(1, 15, 5), np.linspace(0, 2 * math.pi, 16, endpoint=False))
        src = np.column_stack([(rr * np.cos(th)).ravel(), (rr * np.sin(th)).ravel(), np.zeros(rr.size)])
    P_r = LASER_W * (1 - 0.3)
    out = {}
    for p in parts:
        if not p.pid.startswith("MK"):
            continue
        try:
            vs, tris = p.shape.tessellate(1.0, 0.5)
        except Exception:  # noqa: BLE001
            continue
        if not tris:
            continue
        v = np.array([[q.x, q.y, q.z] for q in vs])
        t = np.array(tris)
        a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
        n = np.cross(b - a, c - a)
        ar = 0.5 * np.linalg.norm(n, axis=1)
        ok = ar > 1e-6
        n = n[ok] / (2 * ar[ok, None])
        cen = ((a + b + c) / 3)[ok]
        ar = ar[ok]
        inside = cen[:, 2] < 150.0                     # under the box's roof (the door's outside sees none)
        E = np.zeros(len(cen))
        if inside.any():
            E[inside] = (lambert_flux(cen[inside], n[inside], P_r, src) + FLOOR_W_M2) * DUTY["no_dwell"]
        key = (p.pid, p.name)
        out[key] = dict(max=float(E.max()), mean=float(np.average(E, weights=ar)), z=(float(cen[:, 2].min()),
                                                                                       float(cen[:, 2].max())))
    return out


def main():
    OUT.mkdir(exist_ok=True)
    hours = {r["pid"]: r for r in csv.DictReader(open(FT / "fab" / "out" / "hours.csv"))}
    ft1 = [r for r in hours.values() if r["state"] in FT1_STATES]
    sc = {}
    for bed in ("t3", "d40"):
        for (pid, name), d in scatter_by_part(bed).items():
            cur = sc.setdefault(pid, [])
            cur.append((name, bed, d))
    with open(OUT / "scatter_by_part.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["mk", "part", "bed", "max_W_cm2", "mean_W_cm2", "z_min", "z_max"])
        for pid, lst in sorted(sc.items()):
            for name, bed, d in lst:
                w.writerow([pid, name, bed, round(d["max"] / 1e4, 3), round(d["mean"] / 1e4, 3), round(d["z"][0], 1),
                            round(d["z"][1], 1)])
    rows = []
    for r in ft1:
        pid = r["pid"]
        mk = r["mk"]
        verdict, zone, why, how = V.get(pid, ("?", "?", "?", "?"))
        s = [d for (name, bed, d) in sc.get(mk, [])]
        smax = max((d["max"] for d in s), default=0.0) / 1e4
        rows.append(dict(piece=pid, name=r["name"], state=r["state"], qty=r["qty"], route_now=r["route"],
                         shop_h=float(r["total_h"]), shop_h_low=float(r["low_h"]), shop_h_high=float(r["high_h"]),
                         verdict=verdict, zone=zone, scatter_max_W_cm2_mk=round(smax, 3), why=why, how=how))
    order = {KM: 0, FL: 1, PR: 2, BY: 3}
    rows.sort(key=lambda x: (x["piece"]))
    with open(OUT / "screen.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    # summary by verdict
    tot = {}
    for x in rows:
        t = tot.setdefault(x["verdict"], [0, 0.0, 0.0, 0.0])
        t[0] += 1
        t[1] += x["shop_h_low"]
        t[2] += x["shop_h"]
        t[3] += x["shop_h_high"]
    md = ["| Piece | State | Now | Shop h (exp.) | Scatter, MK's max (W/cm²) | Verdict | Why | How |",
          "|---|---|---|---:|---:|---|---|---|"]
    for x in rows:
        md.append(f"| {x['piece']} | {x['state']} | {x['route_now']} | {x['shop_h']:.1f} | "
                  f"{x['scatter_max_W_cm2_mk']:.2f} | **{x['verdict']}** | {x['why']} | {x['how']} |")
    md.append("")
    md.append("| Verdict | Pieces | Shop h now, low / expected / high |")
    md.append("|---|---:|---|")
    for k in sorted(tot, key=lambda k: order.get(k, 9)):
        t = tot[k]
        md.append(f"| {k} | {t[0]} | {t[1]:.1f} / {t[2]:.1f} / {t[3]:.1f} |")
    (OUT / "screen.md").write_text("\n".join(md) + "\n")
    print("\n".join(md[-8:]))
    for k in sorted(sc):
        print(k, [(n[:30], b, round(d["max"] / 1e4, 3)) for n, b, d in sc[k]][:3])


if __name__ == "__main__":
    main()
